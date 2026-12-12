import csv
import io
import json
import tkinter as tk
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import arayuz
import entegrasyon
import menu
import veri_topla
from veri import _CSV_BASLIKLARI, _YILLAR, veri_oku, veri_raporlu_oku
from veri_kaydet import _csv_icerigi, _dosyalar, _islem_dizini, veri_cifti_oku, verileri_kaydet
from test_entegrasyon import bilesen, sec


def tam_kayit():
    return {
        "universite": "Örnek Üniversitesi", "bolum": "Bilgisayar Mühendisliği",
        "ulke": "Türkiye", "unvan": "Dr.", "openalex_id": "A123",
        "profil_alanlari": ["Machine Learning"], "yayin_alanlari": ["Data Mining"],
        "kaynaklar": {"resmi_profil": "https://example.edu/akademik", "openalex_yazar": "https://openalex.org/A123"},
        "uretkenlik": {"donem": "2021–2025", "yillik_makale_sayilari": dict.fromkeys(_YILLAR, 0),
                        "yillik_ortalama": 0},
    }


class VeriRaporuTesti(unittest.TestCase):
    def setUp(self):
        dizin = self.enterContext(TemporaryDirectory())
        self.json_yolu = Path(dizin) / "ornek.json"
        self.csv_yolu = self.json_yolu.with_suffix(".csv")

    def json_yaz(self, veri):
        self.json_yolu.write_text(json.dumps(veri, ensure_ascii=False), encoding="utf-8")
        return self.json_yolu

    def csv_yaz(self, satirlar, basliklar=_CSV_BASLIKLARI):
        with self.csv_yolu.open("w", encoding="utf-8", newline="") as dosya:
            yazici = csv.writer(dosya)
            yazici.writerow(basliklar)
            yazici.writerows(satirlar)
        return self.csv_yolu

    def cli(self, yol, girdiler, kod):
        cikti = io.StringIO()
        with patch("builtins.input", side_effect=girdiler), redirect_stdout(cikti):
            self.assertEqual(menu.menuyu_calistir(yol), kod)
        return cikti.getvalue()

    def test_json_bir_kayitta_birden_cok_hata_ve_sonraki_gecerli_kayit(self):
        eksik = tam_kayit()
        del eksik["bolum"], eksik["unvan"], eksik["profil_alanlari"]
        eksik["kaynaklar"].pop("resmi_profil")
        eksik["uretkenlik"]["yillik_makale_sayilari"].pop("2024")
        bozuk = tam_kayit()
        bozuk.update(universite=123, ulke=False, profil_alanlari="NLP", yayin_alanlari=["NLP", 2], kaynaklar=[])
        bozuk["uretkenlik"]["yillik_makale_sayilari"].update({"2021": -1, "2022": 1.5, "2023": True})
        bozuk["uretkenlik"]["yillik_ortalama"] = float("inf")
        yol = self.json_yaz({"Önce": tam_kayit(), "Bozuk": bozuk, "": tam_kayit(), "Dizi": [], "Sonra": eksik})
        rapor = veri_raporlu_oku(yol)
        self.assertEqual((rapor.toplam_kayit, rapor.reddedilen_kayit, rapor.uyarili_kayit), (5, 3, 1))
        self.assertEqual(list(rapor.kayitlar), ["Önce", "Sonra"])
        self.assertEqual({h.alan for h in rapor.hatalar if h.ad == "Bozuk"},
                         {"universite", "ulke", "profil_alanlari", "yayin_alanlari", "kaynaklar",
                          "makale_2021", "makale_2022", "makale_2023", "yillik_ortalama"})
        self.assertTrue(any(h.konum == "JSON kaydı 2" and "'Bozuk'" in str(h) for h in rapor.hatalar))
        self.assertEqual({u.alan for u in rapor.uyarilar},
                         {"bolum", "unvan", "resmi_profil", "profil_alanlari", "yillik_makale_sayilari"})
        sayilar = rapor.kayitlar["Sonra"]["uretkenlik"]["yillik_makale_sayilari"]
        self.assertIsNone(sayilar["2024"])
        self.assertEqual(sayilar["2025"], 0)
        self.assertEqual(rapor.kayitlar["Sonra"]["alanlar"], {"Data Mining"})
        with self.assertRaisesRegex(ValueError, "Bozuk"):
            veri_oku(yol)

    def test_json_yinelenen_adlar_ve_ic_nesne_anahtarlari(self):
        tam = json.dumps(tam_kayit())
        icerik = f'{{"Ada":{tam},"Ada":{{"unvan":"farklı"}},"Bozuk":{{"kaynaklar":{{"resmi_profil":"a","resmi_profil":"b"}}}},"Son":{tam}}}'
        self.json_yolu.write_text(icerik, encoding="utf-8")
        rapor = veri_raporlu_oku(self.json_yolu)
        self.assertEqual((rapor.toplam_kayit, rapor.reddedilen_kayit), (4, 2))
        self.assertEqual(list(rapor.kayitlar), ["Ada", "Son"])
        self.assertEqual(rapor.kayitlar["Ada"]["unvan"], "Dr.")
        self.assertEqual([(h.konum, h.ad, h.alan) for h in rapor.hatalar],
                         [("JSON kaydı 2", "Ada", "ad_soyad"), ("JSON kaydı 3", "Bozuk", "kaynaklar.resmi_profil")])
        with self.assertRaisesRegex(ValueError, "Yinelenen"):
            veri_oku(self.json_yolu)

    def test_csv_satir_numaralari_ve_coklu_hatadan_sonra_devam(self):
        icerik = _csv_icerigi({"Önce": tam_kayit()}, b"").decode()
        ilk = list(csv.reader(io.StringIO(icerik)))[1]
        ilk[_CSV_BASLIKLARI.index("bolum")] = "Birinci\nikinci"
        bozuk = ["Bozuk", *ilk[1:]]
        bozuk[_CSV_BASLIKLARI.index("bolum")] = "Bölüm"
        for alan, deger in {"profil_alanlari": "[", "yayin_alanlari": "[1]", "makale_2021": "-3",
                            "makale_2022": "0.5", "makale_2023": "true", "yillik_ortalama": "-1"}.items():
            bozuk[_CSV_BASLIKLARI.index(alan)] = deger
        eksik = ["Son", *ilk[1:]]
        eksik[_CSV_BASLIKLARI.index("bolum")] = "Bölüm"
        eksik[_CSV_BASLIKLARI.index("makale_2024")] = ""
        yol = self.csv_yaz([ilk, [], bozuk, ["Kısa"], ["Önce", *eksik[1:]], eksik])
        rapor = veri_raporlu_oku(yol)
        self.assertEqual((rapor.toplam_kayit, rapor.reddedilen_kayit, rapor.uyarili_kayit), (5, 3, 1))
        self.assertEqual(list(rapor.kayitlar), ["Önce", "Son"])
        self.assertEqual({h.konum for h in rapor.hatalar if h.ad == "Bozuk"}, {"CSV satırı 5"})
        self.assertEqual({h.alan for h in rapor.hatalar if h.ad == "Bozuk"},
                         {"profil_alanlari", "yayin_alanlari", "makale_2021", "makale_2022", "makale_2023", "yillik_ortalama"})
        self.assertTrue(any(h.ad == "Kısa" and h.konum == "CSV satırı 6" and h.alan == "universite" for h in rapor.hatalar))
        self.assertTrue(any(h.ad == "Önce" and h.konum == "CSV satırı 7" and h.alan == "ad_soyad" for h in rapor.hatalar))
        self.assertEqual(rapor.uyarilar[0].konum, "CSV satırı 8")
        sayilar = rapor.kayitlar["Son"]["uretkenlik"]["yillik_makale_sayilari"]
        self.assertEqual((sayilar["2024"], sayilar["2025"]), (None, 0))
        with self.assertRaisesRegex(ValueError, "CSV satırı 5"):
            veri_oku(yol)

    def test_ortalama_farki_kaydi_reddetmez_ve_degeri_degistirmez(self):
        kayit = tam_kayit()
        kayit["uretkenlik"]["yillik_ortalama"] = 2
        yol = self.json_yaz({"Ada": kayit, "Bora": tam_kayit()})
        self.csv_yolu.write_bytes(_csv_icerigi({"Ada": kayit, "Bora": tam_kayit()}, b""))
        for dosya in (yol, self.csv_yolu):
            with self.subTest(dosya=dosya.suffix):
                rapor = veri_raporlu_oku(dosya)
                self.assertEqual((rapor.reddedilen_kayit, rapor.uyarili_kayit), (0, 1))
                self.assertEqual([(u.ad, u.alan) for u in rapor.uyarilar], [("Ada", "yillik_ortalama")])
                self.assertEqual(rapor.kayitlar["Ada"]["uretkenlik"]["yillik_ortalama"], 2)
                self.assertEqual(veri_oku(dosya), rapor.kayitlar)
        self.assertEqual(veri_raporlu_oku(yol).kayitlar, veri_raporlu_oku(self.csv_yolu).kayitlar)

    def test_yapisal_dosya_hatalari_kismi_sonuc_vermez(self):
        for icerik, mesaj in ((b"{", "Geçersiz JSON"), (b"[]", "JSON kökü"), (b'{"Ada": "\xff"}', "UTF-8")):
            with self.subTest(icerik=icerik):
                self.json_yolu.write_bytes(icerik)
                with self.assertRaisesRegex(ValueError, mesaj):
                    veri_raporlu_oku(self.json_yolu)
        for baslik in (_CSV_BASLIKLARI[:-1], (*_CSV_BASLIKLARI[:-1], _CSV_BASLIKLARI[0])):
            self.csv_yaz([], baslik)
            with self.assertRaisesRegex(ValueError, "Geçersiz CSV başlığı"):
                veri_raporlu_oku(self.csv_yolu)
        self.csv_yolu.write_bytes(_csv_icerigi({"Ada": tam_kayit()}, b"") + b'"yarim')
        with self.assertRaisesRegex(ValueError, "Geçersiz CSV yapısı"):
            veri_raporlu_oku(self.csv_yolu)
        with self.assertRaisesRegex(ValueError, "Desteklenmeyen"):
            veri_raporlu_oku(self.json_yolu.with_suffix(".txt"))
        with self.assertRaises(FileNotFoundError):
            veri_raporlu_oku(self.json_yolu.with_name("yok.json"))
        with patch.object(Path, "open", side_effect=PermissionError):
            with self.assertRaises(PermissionError):
                veri_raporlu_oku(self.json_yolu)

    def test_bos_ve_tumu_hatali_dosyalarda_graf_kurulmaz(self):
        self.csv_yaz([])
        for yol in (self.json_yaz({}), self.csv_yolu):
            rapor = veri_raporlu_oku(yol)
            self.assertEqual((rapor.toplam_kayit, rapor.kayitlar), (0, {}))
            with patch.object(entegrasyon.akademisyen_alan, "veriden_graf_kur") as kur:
                self.assertIn("Kullanılabilir akademisyen kaydı bulunamadı", self.cli(yol, [], 1))
                kur.assert_not_called()
        yol = self.json_yaz({"Ada": None})
        metin = self.cli(yol, [], 1)
        self.assertIn("Kullanılabilir akademisyen kaydı bulunamadı", metin)
        self.assertIn("JSON kaydı 1 ('Ada')", metin)

    def test_gecerli_kayitlarla_sorgu_ve_eksik_kurum_dugumu(self):
        yol = self.json_yaz({"Ada": {"profil_alanlari": ["Data Mining"]}, "Bozuk": [], "Bora": tam_kayit()})
        oturum = entegrasyon.oturumu_yukle(yol)
        self.assertEqual(list(oturum["veri"]), ["Ada", "Bora"])
        self.assertEqual(list(oturum["universiteler"]), ["Örnek Üniversitesi"])
        self.assertEqual(oturum["graflar"][3].dugumler("universite"), [("universite", "Örnek Üniversitesi")])
        metin = self.cli(yol, ["4", "13", "0"], 0)
        self.assertIn("2 akademisyen ile devam ediliyor", metin)
        self.assertIn("Bileşen sayısı", metin)
        self.assertIn("Veri yönetimi kapalı", metin)

    def test_tk_hatalari_gosterirken_gecerli_veriyle_sorgu_calistirir(self):
        try:
            pencere = tk.Tk()
        except tk.TclError as hata:
            self.skipTest(str(hata))
        self.addCleanup(pencere.destroy)
        yol = self.json_yaz({"Red": [], "Ada": tam_kayit()})
        arayuz.arayuzu_kur(pencere, yol)
        self.assertEqual(bilesen(pencere, "veri_durumu")["text"], "Veri seti hazır")
        self.assertIn("JSON kaydı 1 ('Red')", bilesen(pencere, "ana_uyari")["text"])
        bilesen(pencere, "nav_sorgular").invoke()
        sec(bilesen(pencere, "sorgu"), 3)
        bilesen(pencere, "calistir").invoke()
        tablo = bilesen(pencere, "sorgu_tablosu")
        self.assertTrue(any("1" in tablo.item(satir, "values") for satir in tablo.get_children()))

    def test_acilista_bekleyen_islem_dosyaya_yazmaz(self):
        temiz = {"Ada": tam_kayit()}
        self.json_yaz(temiz)
        self.csv_yolu.write_bytes(_csv_icerigi(temiz, b""))
        once_json, once_csv = self.json_yolu.read_bytes(), self.csv_yolu.read_bytes()
        islem = _islem_dizini(_dosyalar(self.json_yolu)) / "islem-deneme"
        islem.mkdir(parents=True)
        (islem / "once.json").write_bytes(once_json)
        (islem / "once.csv").write_bytes(once_csv)
        (islem.parent / "bekleyen").write_text(islem.name, encoding="ascii")
        self.json_yaz({**temiz, "Bora": tam_kayit()})
        yarim_json = self.json_yolu.read_bytes()
        self.cli(self.json_yolu, ["0"], 0)
        self.assertEqual((self.json_yolu.read_bytes(), self.csv_yolu.read_bytes()), (yarim_json, once_csv))
        self.assertTrue((islem.parent / "bekleyen").exists())
        self.assertEqual(veri_cifti_oku(self.json_yolu)[1], (once_json, once_csv))

    def test_hatali_dosya_cifti_yazma_sirasinda_kirpilmaz(self):
        temiz = {"Ada": tam_kayit()}
        self.json_yaz(temiz)
        self.csv_yolu.write_bytes(_csv_icerigi(temiz, b""))
        _, once = veri_cifti_oku(self.json_yolu)
        for bozulan in (self.json_yolu, self.csv_yolu):
            with self.subTest(bozulan=bozulan.suffix):
                bozuk = tam_kayit()
                bozuk["uretkenlik"]["yillik_makale_sayilari"]["2023"] = -1
                sorunlu = {**temiz, "Bozuk": bozuk}
                if bozulan == self.json_yolu:
                    self.json_yaz(sorunlu)
                else:
                    self.csv_yolu.write_bytes(_csv_icerigi(sorunlu, b""))
                kopyalar = (self.json_yolu.read_bytes(), self.csv_yolu.read_bytes())
                with patch.object(veri_topla, "akademisyen_ekle") as ekle:
                    self.cli(bozulan, ["13", "0"], 0)
                    ekle.assert_not_called()
                with self.assertRaisesRegex(ValueError, "makale_2023"):
                    veri_cifti_oku(self.json_yolu)
                with self.assertRaisesRegex(ValueError, "makale_2023"):
                    verileri_kaydet(self.json_yolu, once, "Yeni", tam_kayit())
                self.assertEqual((self.json_yolu.read_bytes(), self.csv_yolu.read_bytes()), kopyalar)
                self.json_yolu.write_bytes(once[0])
                self.csv_yolu.write_bytes(once[1])
