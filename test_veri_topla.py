import csv
import io
import json
import os
import shutil
import socket
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import MagicMock,patch

import requests

import menu
import veri_kaydet as kaydet
import veri_kaynaklari as kaynak
import veri_topla as topla
from danisman import danisman_oner
from entegrasyon import ekip_sorgusu,oturumu_yukle
from veri import veri_oku


SAYILAR={"2021":2,"2022":0,"2023":3,"2024":4,"2025":2}
YAZAR={"id":"A123","ad":"Ayşe Kaya","kurumlar":["Örnek Üniversitesi"],"orcid":"","yayin_sayisi":11}
HTML="""
<script type="application/ld+json">
{"@graph":[{"@type":"Person","name":"Ayşe Kaya","jobTitle":"Doçent",
"worksFor":{"name":"Örnek Üniversitesi","address":{"addressCountry":"Türkiye"}}}]}
</script>
<nav><h2>Research Areas</h2><ul><li>Navigation</li></ul></nav>
<main><h1>Ayşe Kaya</h1><dl><dt>Bölüm</dt><dd>Bilgisayar Mühendisliği</dd></dl>
<h2>Araştırma Alanları</h2>
<ul><li>Makine Öğrenmesi</li><li>IoT Security</li><li>Deep Learning</li></ul>
<h2>Biography</h2><p>This should never become a research field.</p></main>
"""
BTU_HTML = """
<meta charset="utf-8"><main>
<h2 class="after-effect">Dr. Öğr. Üyesi<!-- --> <!-- -->Öykü<!-- --> <!-- -->ÖZTÜRK</h2>
<div class="grid">
  <div><div>
    <h3>Mühendislik Fakültesi &gt; Elektrik-Elektronik Mühendisliği Bölümü</h3>
    <h3>Çalışma Alanları</h3>
    <div class="grid">
      <div class="about-box bg-color1"><div><p>Bilgisayarlı Görü</p></div></div>
      <div class="about-box bg-color2"><div><p>Derin Öğrenme</p></div></div>
      <div class="about-box bg-color3"><div><p>Yapay Zekâ</p></div></div>
      <div class="about-box bg-color4"><div><p>Akıllı Sistemler</p></div></div>
    </div>
  </div><div><h3>İletişim</h3><div class="about-box"><p>Adres</p></div></div></div>
</div>
</main>
"""


def _kayit(kimlik="A123"):
    return {"universite":"Örnek Üniversitesi","ulke":"Türkiye","bolum":"Bilgisayar Mühendisliği",
            "unvan":"Doçent","openalex_id":kimlik,"profil_alanlari":["Machine Learning"],
            "yayin_alanlari":["IoT"],"uretkenlik":kaynak.uretkenlik_hesapla(SAYILAR),
            "kaynaklar":{"resmi_profil":"https://example.edu/academic","openalex_yazar":f"https://openalex.org/{kimlik}"}}


class ProfilTesti(unittest.TestCase):
    def test_profili_ayiklar(self):
        profil=kaynak.profil_bilgilerini_ayikla(HTML,"https://example.edu/academic","Ayşe Kaya")
        self.assertEqual(profil["ad"],"Ayşe Kaya")
        self.assertEqual(profil["universite"],"Örnek Üniversitesi")
        self.assertEqual(profil["ulke"],"Türkiye")
        self.assertEqual(profil["bolum"],"Bilgisayar Mühendisliği")
        self.assertEqual(profil["unvan"],"Doçent")

    def test_btu_statik_profilini_ayiklar(self):
        url = "https://sayfam.btu.edu.tr/ornek.profil"
        self.assertEqual(kaynak.profil_bilgilerini_ayikla(BTU_HTML.encode("utf-8"), url), {
            "ad": "Öykü ÖZTÜRK",
            "universite": "Bursa Teknik Üniversitesi",
            "ulke": "Türkiye",
            "bolum": "Elektrik-Elektronik Mühendisliği",
            "unvan": "Dr. Öğr. Üyesi",
            "profil_alanlari": ["Computer Vision", "Deep Learning", "Artificial Intelligence", "Intelligent Systems"],
            "resmi_profil": url,
        })

    def test_btu_kurumu_yalnizca_resmi_profilde_atanir(self):
        baska_sunucu = kaynak.profil_bilgilerini_ayikla(BTU_HTML, "https://example.edu/ornek.profil")
        btu_ana_sayfa = kaynak.profil_bilgilerini_ayikla(
            '<main><h2 class="after-effect">Akademik Profiller</h2><div></div></main>',
            "https://sayfam.btu.edu.tr/",
        )
        self.assertEqual(baska_sunucu["universite"], "")
        self.assertEqual(btu_ana_sayfa["universite"], "")

    def test_btu_yonlendirmesinde_son_sunucuya_gore_ayiklar(self):
        ilk_url = "https://btu.edu.tr/ornek.profil"
        son_url = "https://sayfam.btu.edu.tr/ornek.profil"
        yonlendirme, profil_yaniti = MagicMock(), MagicMock()
        yonlendirme.__enter__.return_value.status_code = 302
        yonlendirme.__enter__.return_value.headers = {"Location": son_url}
        yanit = profil_yaniti.__enter__.return_value
        yanit.status_code = 200
        yanit.headers = {"Content-Type": "text/html; charset=utf-8"}
        yanit.iter_content.return_value = [BTU_HTML.encode("utf-8")]
        with patch("requests.Session") as oturum, patch("veri_kaynaklari._genel_adres", return_value="8.8.8.8"):
            with patch("veri_kaynaklari.time.sleep"):
                oturum.return_value.__enter__.return_value.get.side_effect = [yonlendirme, profil_yaniti]
                profil = kaynak.profil_bilgilerini_cek(ilk_url)
        self.assertEqual(profil["universite"], "Bursa Teknik Üniversitesi")
        self.assertEqual(profil["resmi_profil"], ilk_url)

    def test_turkce_ceviri(self):
        self.assertEqual(kaynak.alanlari_duzenle(["Yapay Zekâ","Bilişsel Hesaplama"]),
                         ["Artificial Intelligence","Cognitive Computing"])

    def test_ingilizce_ve_es_adlar(self):
        self.assertEqual(kaynak.alanlari_duzenle(["IoT","ML","Machine Learning","Deep Learning",
                                                "High-Performance Computing","Time-Series Analysis"]),
                         ["IoT","Machine Learning","Deep Learning","High Performance Computing","Time Series Analysis"])

    def test_eksik_bilgi_ve_alakasiz_metin(self):
        profil=kaynak.profil_bilgilerini_ayikla(HTML,"https://example.edu/academic")
        self.assertEqual(profil["profil_alanlari"],["Machine Learning","IoT Security","Deep Learning"])
        profil=kaynak.profil_bilgilerini_ayikla("<main><p>A long biography.</p></main>","https://example.edu/")
        self.assertEqual(profil["universite"],"")
        self.assertEqual(profil["profil_alanlari"],[])

    def test_etiketli_tablo(self):
        profil=kaynak.profil_bilgilerini_ayikla(
            "<table><tr><th>Department</th><td>Computer Science</td></tr>"
            "<tr><th>Research Areas</th><td>SQL; NLP</td></tr></table>","https://example.edu/")
        self.assertEqual(profil["bolum"],"Computer Science")
        self.assertEqual(profil["profil_alanlari"],["SQL","NLP"])

    def test_bilinmeyen_etiket_elle_duzeltilir(self):
        with patch("builtins.input",side_effect=["Formal Verification"]),redirect_stdout(io.StringIO()):
            self.assertEqual(topla._ingilizce_alanlar(["Biçimsel Doğrulama"]),["Formal Verification"])

    def test_uygunsuz_adresler(self):
        for url in ("file:///tmp/test","http://localhost","http://127.0.0.1/",
                    "http://[::1]/","https://user@example.edu/","https://example.edu/?token=opaque"):
            with self.subTest(url=url),self.assertRaises(kaynak.KaynakHatasi):
                kaynak.profil_adresini_dogrula(url)

    def test_ozel_dns_engellenir(self):
        with patch("veri_kaynaklari.socket.getaddrinfo",return_value=[
            (socket.AF_INET,socket.SOCK_STREAM,6,"",("192.168.1.2",443))
        ]),self.assertRaisesRegex(kaynak.KaynakHatasi,"özel"):
            kaynak.profil_bilgilerini_cek("https://example.edu/academic")

    def test_yonlendirme_yeniden_denetlenir(self):
        oturum=MagicMock()
        yanit=oturum.__enter__.return_value.get.return_value.__enter__.return_value
        yanit.status_code=302
        yanit.headers={"Location":"http://127.0.0.1/"}
        with patch("requests.Session",return_value=oturum),patch("veri_kaynaklari._genel_adres",return_value="8.8.8.8"):
            with self.assertRaisesRegex(kaynak.KaynakHatasi,"özel"):
                kaynak.profil_bilgilerini_cek("https://example.edu/academic")
        self.assertEqual(oturum.__enter__.return_value.get.call_count,1)


class OpenAlexTesti(unittest.TestCase):
    def test_kimlik_normalizasyonu(self):
        self.assertEqual(kaynak.openalex_kimligi(" https://openalex.org/a123 "), "A123")
        self.assertEqual(kaynak.openalex_kimligi("A123"),"A123")
        with self.assertRaises(kaynak.KaynakHatasi):
            kaynak.openalex_kimligi("https://example.edu/A123")

    def test_birden_cok_aday_secimi(self):
        cevap={"results":[{"id":"https://openalex.org/A124","display_name":"Ayşe Kaya","works_count":100},
                         {"id":"https://openalex.org/A123","display_name":"Ayşe Kaya","works_count":11}]}
        with patch("veri_kaynaklari._openalex_istek",return_value=cevap):
            with patch("builtins.input",side_effect=["2","e"]),redirect_stdout(io.StringIO()):
                self.assertEqual(topla._yazari_sec("Ayşe Kaya","",{})["id"],"A123")

    def test_aday_secimi_iptal(self):
        with patch("veri_topla.openalex_yazar_ara",return_value=[YAZAR]),patch("builtins.input",return_value="0"):
            with redirect_stdout(io.StringIO()):
                self.assertIsNone(topla._yazari_sec("Ayşe Kaya","",{}))

    def test_yillik_sayilar(self):
        cevap={"meta":{"count":11},"group_by":[{"key":y,"count":s} for y,s in SAYILAR.items() if s]}
        with patch("veri_kaynaklari._openalex_istek",return_value=cevap) as istek:
            self.assertEqual(kaynak.yayin_sayilarini_getir("A123"),SAYILAR)
            self.assertIn("publication_year:2021-2025",istek.call_args.args[1]["filter"])

    def test_bes_yillik_ortalama(self):
        self.assertEqual(kaynak.uretkenlik_hesapla(SAYILAR)["yillik_ortalama"],2.2)

    def test_tum_yillar_sifir(self):
        with patch("veri_kaynaklari._openalex_istek",return_value={"meta":{"count":0},"group_by":[]}):
            self.assertEqual(kaynak.yayin_sayilarini_getir("A123"),dict.fromkeys(SAYILAR,0))

    def test_eksik_cevap_sifir_olmaz(self):
        with patch("veri_kaynaklari._openalex_istek",return_value={"meta":{"count":5},"group_by":[]}):
            with self.assertRaisesRegex(kaynak.KaynakHatasi,"eksik"):
                kaynak.yayin_sayilarini_getir("A123")

    def test_gecersiz_yayin_cevaplari(self):
        for cevap in ({},{"meta":{"count":1},"group_by":[{"key":"2021","count":True}]},
                      {"meta":{"count":1},"group_by":[{"key":"2026","count":1}]}):
            with self.subTest(cevap=cevap),patch("veri_kaynaklari._openalex_istek",return_value=cevap):
                with self.assertRaises(kaynak.KaynakHatasi):
                    kaynak.yayin_sayilarini_getir("A123")

    def test_konu_siralama_ve_sayfalama(self):
        cevaplar=[
            {"meta":{"count":6,"next_cursor":"devam"},"group_by":[{"key":"T1","count":2,"key_display_name":"IoT"}]},
            {"meta":{"count":6,"next_cursor":None},"group_by":[
                {"key":"T2","count":3,"key_display_name":"Machine Learning"},{"key":"unknown","count":1}]}]
        with patch("veri_kaynaklari._openalex_istek",side_effect=cevaplar) as istek,patch("veri_kaynaklari.time.sleep"):
            self.assertEqual(kaynak.yayin_alanlarini_getir("A123"),[("Machine Learning",3),("IoT",2)])
            self.assertEqual(istek.call_args.args[1]["cursor"],"devam")

    def test_eksik_api_anahtari(self):
        with patch.dict(os.environ,{"OPENALEX_API_KEY":""}),patch("requests.Session") as oturum:
            with self.assertRaisesRegex(kaynak.KaynakHatasi,"OPENALEX_API_KEY"):
                kaynak.openalex_yazar_getir("A123")
            oturum.assert_not_called()

    def test_zaman_asimi_ve_gizli_istisna(self):
        oturum=MagicMock()
        oturum.__enter__.return_value.get.side_effect=requests.exceptions.Timeout("gizli-anahtar")
        with patch.dict(os.environ,{"OPENALEX_API_KEY":"gizli-anahtar"}),patch("requests.Session",return_value=oturum):
            with self.assertRaisesRegex(kaynak.KaynakHatasi,"zaman aşımı") as hata:
                kaynak.yayin_sayilarini_getir("A123")
        self.assertNotIn("gizli-anahtar",str(hata.exception))

    def test_http_hatalari(self):
        for durum,mesaj in ((403,"kimlik doğrulama"),(404,"kimliği bulunamadı"),(429,"istek sınırı")):
            oturum=MagicMock()
            oturum.__enter__.return_value.get.return_value.__enter__.return_value.status_code=durum
            with self.subTest(durum=durum),patch.dict(os.environ,{"OPENALEX_API_KEY":"test"}):
                with patch("requests.Session",return_value=oturum),self.assertRaisesRegex(kaynak.KaynakHatasi,mesaj):
                    kaynak.openalex_yazar_getir("A123")


class VeriYonetimiTesti(unittest.TestCase):
    def setUp(self):
        dizin=TemporaryDirectory()
        self.addCleanup(dizin.cleanup)
        self.json=Path(dizin.name)/"deneme.json"
        self.csv=self.json.with_suffix(".csv")
        self.ham={"Ayşe Kaya":_kayit()}
        self.json.write_text(json.dumps(self.ham,ensure_ascii=False,indent=2),encoding="utf-8")
        self.csv.write_bytes(kaydet._csv_icerigi(self.ham,b"\r\n"))
        _,self.once=kaydet.veri_cifti_oku(self.json)

    def test_ayni_ad(self):
        with redirect_stdout(io.StringIO()) as cikti:
            self.assertTrue(topla._ad_cakismasi("Ayşe Kaya",self.ham))
        self.assertIn("ikinci kayıt",cikti.getvalue())

    def test_benzer_ad_kullaniciya_sorulur(self):
        with patch("builtins.input",return_value="h"),redirect_stdout(io.StringIO()):
            self.assertTrue(topla._ad_cakismasi("Ayse Kaya",self.ham))

    def test_ayni_kimlik_dogrulamaya_yonlendirir(self):
        with patch("builtins.input",return_value="e"),redirect_stdout(io.StringIO()):
            with patch("veri_topla.akademisyen_kontrol_et",return_value=False) as dogrula:
                self.assertEqual(topla._kimlik_cakismasi(self.json,self.ham,self.once,"A123"),(True,False))
                dogrula.assert_called_once_with(self.json,self.ham,self.once,"Ayşe Kaya")

    def test_json_ekleme_ve_sira(self):
        yeni=_kayit("A124")
        self.assertTrue(kaydet.verileri_kaydet(self.json,self.once,"Öykü Öztürk",yeni))
        icerik=self.json.read_text(encoding="utf-8")
        self.assertIn('  "Öykü Öztürk": {',icerik)
        self.assertEqual(list(json.loads(icerik)),["Ayşe Kaya","Öykü Öztürk"])
        self.assertEqual(list(json.loads(icerik)["Öykü Öztürk"]),list(yeni))
        self.assertEqual(json.loads(icerik)["Ayşe Kaya"],self.ham["Ayşe Kaya"])

    def test_csv_listeleri_ve_eksik_deger(self):
        veri=_kayit("A124")
        veri["uretkenlik"]["yillik_makale_sayilari"]["2024"]=None
        veri["uretkenlik"]["yillik_ortalama"]=None
        kaydet.verileri_kaydet(self.csv,self.once,"Öykü Öztürk",veri)
        with self.csv.open(encoding="utf-8",newline="") as dosya:
            satir=list(csv.DictReader(dosya))[-1]
        self.assertEqual(json.loads(satir["yayin_alanlari"]),["IoT"])
        self.assertEqual(satir["makale_2024"],"")
        self.assertEqual(veri_oku(self.json),veri_oku(self.csv))

    def test_ayrilan_dosyalara_yazmaz(self):
        self.csv.write_bytes(kaydet._csv_icerigi({"Başka Kişi":_kayit()},b"\n"))
        degisen=self.csv.read_bytes()
        with self.assertRaisesRegex(ValueError,"farklı"):
            kaydet.verileri_kaydet(self.json,self.once,"Yeni Kişi",_kayit("A124"))
        self.assertEqual(self.json.read_bytes(),self.once[0])
        self.assertEqual(self.csv.read_bytes(),degisen)

    def test_inceleme_sirasinda_degisen_veriye_yazmaz(self):
        self.json.write_bytes(self.once[0]+b"\n")
        with self.assertRaisesRegex(ValueError,"inceleme sırasında"):
            kaydet.verileri_kaydet(self.json,self.once,"Yeni Kişi",_kayit("A124"))

    def test_ikinci_yazma_hatasinda_geri_alir(self):
        gercek=os.replace
        def ikinci_hata(bas,son):
            if Path(bas).name=="aday.csv":
                raise OSError("yazma hatası")
            gercek(bas,son)
        with patch("veri_kaydet.os.replace",side_effect=ikinci_hata),self.assertRaises(OSError):
            kaydet.verileri_kaydet(self.json,self.once,"Yeni Kişi",_kayit("A124"))
        self.assertEqual((self.json.read_bytes(),self.csv.read_bytes()),self.once)

    def test_kesintiden_kurtarma(self):
        dizin=kaydet._islem_dizini(kaydet._dosyalar(self.json))
        islem=dizin/"islem-deneme"
        islem.mkdir(parents=True)
        (islem/"once.json").write_bytes(self.once[0])
        (islem/"once.csv").write_bytes(self.once[1])
        (dizin/"bekleyen").write_text(islem.name,encoding="ascii")
        self.json.write_text("{}",encoding="utf-8")
        kaydet.bekleyen_kaydi_kurtar(self.csv)
        self.assertEqual((self.json.read_bytes(),self.csv.read_bytes()),self.once)
        self.assertFalse((dizin/"bekleyen").exists())

    def test_onay_iptalinde_dosyalara_dokunmaz(self):
        with patch("builtins.input",return_value="h"),redirect_stdout(io.StringIO()):
            self.assertFalse(topla._kaydi_onayla(self.json,self.once,"Yeni Kişi",_kayit("A124")))
        self.assertEqual((self.json.read_bytes(),self.csv.read_bytes()),self.once)

    def test_karsilastirma_eksigi_ve_farki_gosterir(self):
        with redirect_stdout(io.StringIO()) as cikti:
            topla.bilgileri_karsilastir(_kayit(),{"ulke":"Italy"},{**SAYILAR,"2024":8})
        self.assertIn("Italy",cikti.getvalue())
        self.assertIn("kaynakta bulunamadı",cikti.getvalue())
        self.assertIn("farklı",cikti.getvalue())

    def test_dogrulama_varsayilan_salt_okunur(self):
        with patch("veri_topla.profil_bilgilerini_cek",return_value={"ad":"Ayşe Kaya","bolum":"Yeni Bölüm"}):
            with patch("veri_topla.openalex_yazar_getir",return_value=YAZAR),patch("veri_topla.yayin_sayilarini_getir",return_value=SAYILAR):
                with patch("veri_topla.yayin_alanlarini_getir",return_value=[]),patch("builtins.input",return_value="h"):
                    with redirect_stdout(io.StringIO()):
                        self.assertFalse(topla.akademisyen_kontrol_et(self.json,self.ham,self.once,"Ayşe Kaya"))
        self.assertEqual((self.json.read_bytes(),self.csv.read_bytes()),self.once)

    def test_yalniz_yayin_guncellemesi_profil_korur(self):
        sayilar={**SAYILAR,"2021":9}
        with patch("veri_topla.yayin_sayilarini_getir",return_value=sayilar):
            with patch("veri_topla.yayin_alanlarini_getir",return_value=[]),patch("veri_topla.profil_bilgilerini_cek") as profil:
                with patch("builtins.input",side_effect=["A123","e","e"]),redirect_stdout(io.StringIO()):
                    self.assertTrue(topla.yayinlari_guncelle(self.csv,self.ham,self.once))
                profil.assert_not_called()
        son=json.loads(self.json.read_bytes())["Ayşe Kaya"]
        self.assertEqual(son.pop("uretkenlik"),kaynak.uretkenlik_hesapla(sayilar))
        self.assertEqual(son,{k:v for k,v in self.ham["Ayşe Kaya"].items() if k!="uretkenlik"})

    def test_fark_yoksa_yeniden_yazmaz(self):
        with patch("veri_topla.yayin_sayilarini_getir",return_value=SAYILAR):
            with patch("veri_topla.yayin_alanlarini_getir",return_value=[]):
                with patch("builtins.input",return_value="A123"),redirect_stdout(io.StringIO()) as cikti:
                    self.assertFalse(topla.yayinlari_guncelle(self.json,self.ham,self.once))
        self.assertIn("Güncellenecek bir bilgi bulunamadı.",cikti.getvalue())
        self.assertEqual((self.json.read_bytes(),self.csv.read_bytes()),self.once)

    def test_menu_13_ve_ana_menuye_donus(self):
        for cikis in ("4","0"):
            with self.subTest(cikis=cikis),patch("builtins.input",side_effect=["12","0","13",cikis,"4","0"]):
                with redirect_stdout(io.StringIO()) as cikti:
                    self.assertEqual(menu.menuyu_calistir(self.csv),0)
                self.assertIn("1. Yeni akademisyen ekle",cikti.getvalue())
                self.assertIn("2. Akademisyen bilgilerini kontrol et",cikti.getvalue())
                self.assertIn("3. Yayın bilgilerini güncelle",cikti.getvalue())
                self.assertIn("4. Ana menüye dön",cikti.getvalue())
                self.assertIn("Bileşen sayısı",cikti.getvalue())


class TamAkisTesti(unittest.TestCase):
    def test_kopyada_203_kayit_ve_aninda_graf_yenileme(self):
        with TemporaryDirectory() as dizin:
            dizin=Path(dizin)
            for uzanti in (".json",".csv"):
                kaynak_yolu=Path(__file__).with_name(f"akademisyenler{uzanti}")
                shutil.copyfile(kaynak_yolu,dizin/f"ozel{uzanti}")
            json_yolu=dizin/"ozel.json"
            csv_yolu=dizin/"ozel.csv"
            once=veri_oku(json_yolu)
            ad="Örnek Noesis Akademisyeni"
            profil={"ad":ad,"universite":"Örnek Noesis Üniversitesi","ulke":"Türkiye",
                    "bolum":"Computer Science","unvan":"Professor","profil_alanlari":["ML","Noesis Test Area"]}
            yazar={**YAZAR,"ad":ad,"id":"A99999999999","kurumlar":[profil["universite"]]}
            girdiler=["13","1",ad,"https://example.edu/profile",yazar["id"],"e","1","",
                      "1","1","2",ad,"6",profil["universite"],"0"]
            with patch("veri_topla.profil_bilgilerini_cek",return_value=profil):
                with patch("veri_topla.openalex_yazar_getir",return_value=yazar):
                    with patch("veri_topla.yayin_sayilarini_getir",return_value=SAYILAR):
                        with patch("veri_topla.yayin_alanlarini_getir",return_value=[("Machine Learning",9)]):
                            with patch("builtins.input",side_effect=girdiler),redirect_stdout(io.StringIO()) as cikti:
                                self.assertEqual(menu.menuyu_calistir(csv_yolu),0)
            self.assertIn("Veriler ve dört graf yeniden yüklendi.",cikti.getvalue())
            self.assertIn("1 akademisyen",cikti.getvalue())
            self.assertGreaterEqual(cikti.getvalue().count("Noesis Test Area"),3)
            son=veri_oku(json_yolu)
            self.assertEqual(len(son),203)
            self.assertEqual(veri_oku(csv_yolu),son)
            for isim,kayit in once.items():
                for alan,deger in kayit.items():
                    #var olan dosya verisinin yanında hesaplanan alanları da karşılaştırıyoruz
                    self.assertEqual(deger,son[isim][alan])
            oturum=oturumu_yukle(csv_yolu)
            bilesenler=oturum["graflar"]
            self.assertIn(("akademisyen",ad),bilesenler[0])
            self.assertIn(ad,bilesenler[1])
            self.assertIn("Noesis Test Area",bilesenler[2])
            self.assertIn(("universite",profil["universite"]),bilesenler[3])
            self.assertIn(ad,ekip_sorgusu(oturum,1,"Noesis Test Area",tur="alan"))
            self.assertEqual(danisman_oner(son,["Noesis Test Area"])[0][0],ad)
