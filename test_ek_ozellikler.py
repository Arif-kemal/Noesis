import io
import json
import re
import unittest
from contextlib import redirect_stdout
from importlib.util import find_spec
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import menu
from entegrasyon import oturumu_yukle
from hiyerarsi import hiyerarsi_kur


class EkOzelliklerTesti(unittest.TestCase):
    def setUp(self):
        dizin=self.enterContext(TemporaryDirectory())
        self.yol=Path(dizin)/"veri.json"
        kayitlar={
            "Şule Kaya":{"universite":"Çağ Üniversitesi","profil_alanlari":["ML","Deep Learning"]},
            "Ada Demir":{"universite":"Çağ Üniversitesi","profil_alanlari":["Machine Learning","Deep Learning"]},
            "İsmail Özkan":{"profil_alanlari":["Noesis Test Area"]},
        }
        self.yol.write_text(json.dumps(kayitlar,ensure_ascii=False),encoding="utf-8")

    def cli(self,girdiler):
        cikti=io.StringIO()
        with patch("builtins.input",side_effect=girdiler),redirect_stdout(cikti):
            self.assertEqual(menu.menuyu_calistir(self.yol),0)
        return cikti.getvalue()

    def test_ana_menuye_donus_gecersiz_secimler_ve_cikis(self):
        with patch("menu.oturumu_yukle",wraps=oturumu_yukle) as yukle:
            metin=self.cli(["99","12","yanlış","0","4","0"])
        yukle.assert_called_once_with(self.yol)
        self.assertEqual(metin.count("\nNoesis\n"),4)
        self.assertEqual(metin.count("\nEk özellikler\n"),2)
        self.assertEqual(metin.count("Geçersiz seçim."),2)
        self.assertIn("Bileşen sayısı",metin)
        self.assertTrue(metin.endswith("Menü kapatıldı.\n"))
        with patch("menu.ek_ozellikler_menusu") as ek_menu:
            self.assertNotIn("\nEk özellikler\n",self.cli(["0"]))
        ek_menu.assert_not_called()

    def test_performans_tablosu_gercek_oturum_sonuclarini_gosterir(self):
        metin=self.cli(["12","1","0","0"])
        self.assertIn("Tam tarama (Brute Force) ve ters indeks (Inverted Index)",metin)
        self.assertIn("medyandır",metin)
        self.assertRegex(metin,r"Gerçek\s*\|\s*3\s*\|\s*3\s*\|\s*1\s*\|\s*2\s*\|")
        self.assertIn("İki yöntem de aynı benzerlik sonuçlarını üretti.",metin)

    def test_topluluk_uyeleri_ve_boyutlari(self):
        metin=self.cli(["12","2","0","0"])
        self.assertIn("Topluluk sayısı: 2",metin)
        self.assertIn("1. topluluk · 2 akademisyen · Ada Demir, Şule Kaya",metin)
        self.assertIn("2. topluluk · 1 akademisyen · İsmail Özkan",metin)

    @unittest.skipUnless(find_spec("pyvis"),"HTML üretimi için Pyvis gerekli")
    def test_etkilesimli_graf_kaydedilir_ve_okunur_dugum_kimlikleri_ayrilir(self):
        from bonus_etkilesimli_graf import etkilesimli_ciz
        from graph import Graph

        ciktilar=self.yol.parent/"ciktilar"
        with patch("menu.CIKTI_KLASORU",ciktilar):
            metin=self.cli(["12","3","9","3","1","3","2","0","0"])
        yol=ciktilar/"akademisyen_alan_etkilesimli.html"
        self.assertIn(str(yol),metin)
        self.assertIn("Geçersiz seçim.",metin)
        html=yol.read_text(encoding="utf-8")
        self.assertIn("Machine Learning",html)
        self.assertIn(r"B\u00f6l\u00fcm:",html)
        benzerlik=(ciktilar/"akademisyen_benzerlik_etkilesimli.html").read_text(encoding="utf-8")
        self.assertIn("Ada Demir",benzerlik)

        graf=Graph()
        a,b=("akademisyen","Aynı ad"),("alan","Aynı ad")
        graf.dugum_ekle(a,"akademisyen")
        graf.dugum_ekle(b,"alan")
        graf.kenar_ekle(a,b,3)
        etkilesimli_ciz(graf,yol,etiket_esigi=0)
        html=yol.read_text(encoding="utf-8")
        dugumler=json.loads(re.search(r"nodes = new vis.DataSet\((\[.*?\])\);",html)[1])
        kenarlar=json.loads(re.search(r"edges = new vis.DataSet\((\[.*?\])\);",html)[1])
        self.assertEqual([dugum["label"] for dugum in dugumler],["Aynı ad","Aynı ad"])
        self.assertNotEqual(dugumler[0]["id"],dugumler[1]["id"])
        self.assertEqual((kenarlar[0]["width"],kenarlar[0]["title"]),(3,"Ağırlık: 3"))

    def test_eksik_gorsellestirme_paketi_menuye_doner(self):
        with patch.dict("sys.modules",{"bonus_etkilesimli_graf":None}):
            metin=self.cli(["12","3","0","4","0"])
        self.assertIn("gerekli bir Python paketi yüklenemedi",metin)
        self.assertIn("Bileşen sayısı",metin)

    def test_hiyerarsi_iliskileri_yonlu_yol_ve_belirsiz_giris(self):
        girdiler=["12","4","ML","deep reinforcement lear","4","Deep Reinforcement Learning","ML",
                  "4","noesis test","","4","Olamayan Alan","4","learning","0","0"]
        metin=self.cli(girdiler)
        self.assertIn("Doğrudan üst alanlar: Artificial Intelligence",metin)
        self.assertRegex(metin,r"Doğrudan alt alanlar: .*Deep Learning")
        self.assertRegex(metin,r"Tüm alt alanlar: .*Deep Reinforcement Learning")
        self.assertIn("Machine Learning → Deep Learning → Deep Reinforcement Learning",metin)
        self.assertIn("Deep Reinforcement Learning → Machine Learning yönünde yol bulunamadı.",metin)
        self.assertIn("Noesis Test Area\nDoğrudan üst alanlar: Yok\nDoğrudan alt alanlar: Yok",metin)
        self.assertIn("alan bulunamadı",metin)
        self.assertIn("Birden fazla kayıt",metin)

    def test_hiyerarside_iki_yol_arasindan_kisa_olan_secilir(self):
        hiyerarsi=hiyerarsi_kur({"A":["B","E"],"B":["C"],"C":["D"],"E":["D"],"F":[]})
        self.assertEqual(hiyerarsi.en_kisa_yol("A","D"),("A","E","D"))
        self.assertEqual(hiyerarsi.en_kisa_yol("D","A"),())
        self.assertEqual(hiyerarsi.en_kisa_yol("F","F"),("F",))
