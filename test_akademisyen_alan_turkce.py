"""
Sorgu 1 ve 2'de Türkçe karakterli arama testleri (Kişi 2).

"İ".lower() Python'da "i" + birleşen nokta verdiği için küçük harfle
yazılan "istanbul" gibi adlar eskiden bulunamıyordu. Bu testler o hatanın
geri gelmemesini sağlar.

Ayrıca: Graph sınıfı, küçük örnek veriyle Sorgu 1-3, kısmi isimle arama,
yazım hatasında öneri ve boş/None girişte programın çökmemesi test edilir.

Çalıştırma:  py -m unittest test_akademisyen_alan_turkce -v
"""

import os
import subprocess
import sys
import tempfile
import unittest

from akademisyen_alan import (
    KayitBulunamadi,
    akademisyenleri_yukle,
    alandaki_hocalar,
    en_cok_alanli_hocalar,
    en_kalabalik_alanlar,
    en_kisa_yol,
    grafi_kur,
    hocanin_alanlari,
    ismi_bul,
    universitedeki_hocalar,
)
from graph import Graph
from models import Akademisyen, universiteleri_olustur

KLASOR = os.path.dirname(os.path.abspath(__file__))
VERI = os.path.join(KLASOR, "akademisyenler.json")


class IsmiBulTesti(unittest.TestCase):
    """ismi_bul'un küçük, elle hazırlanmış listelerle denenmesi."""

    def test_kucuk_harfli_turkce_i(self):
        isimler = ["İstanbul Teknik Üniversitesi", "Bursa Teknik Üniversitesi"]
        self.assertEqual(
            ismi_bul("istanbul teknik üniversitesi", isimler),
            "İstanbul Teknik Üniversitesi",
        )

    def test_buyuk_harfli_giris(self):
        isimler = ["İsmail Hakkı Toroslu"]
        self.assertEqual(ismi_bul("İSMAİL HAKKI TOROSLU", isimler), "İsmail Hakkı Toroslu")

    def test_turkce_karaktersiz_yazim(self):
        isimler = ["İsmail Hakkı Toroslu"]
        self.assertEqual(ismi_bul("ismail hakki toroslu", isimler), "İsmail Hakkı Toroslu")

    def test_bosluklar_ve_karisik_harf(self):
        isimler = ["İsmail Hakkı Toroslu"]
        self.assertEqual(ismi_bul("  iSmail hakkı TOROSLU ", isimler), "İsmail Hakkı Toroslu")

    def test_turlu_dugumler(self):
        # tur_anahtarlari=True ile kurulan graftaki ("tür", ad) ikilileri
        isimler = [("akademisyen", "İsmail Hakkı Toroslu")]
        self.assertEqual(
            ismi_bul("ismail hakkı toroslu", isimler),
            ("akademisyen", "İsmail Hakkı Toroslu"),
        )

    def test_olmayan_isim(self):
        self.assertIsNone(ismi_bul("istanbul", ["İstanbul Teknik Üniversitesi"]))


class GercekVeriTesti(unittest.TestCase):
    """Sorgu 1 ve 2'nin gerçek veriyle, küçük harfli Türkçe girdilerle çalışması."""

    @classmethod
    def setUpClass(cls):
        cls.graf = grafi_kur(VERI)
        cls.universiteler = universiteleri_olustur(akademisyenleri_yukle(VERI))

    def test_sorgu1_universite(self):
        beklenen = universitedeki_hocalar(self.universiteler, "İstanbul Teknik Üniversitesi")
        sonuc = universitedeki_hocalar(self.universiteler, "istanbul teknik üniversitesi")
        self.assertEqual(sonuc, beklenen)
        self.assertEqual(len(sonuc), 7)

    def test_sorgu1_akademisyen(self):
        beklenen = hocanin_alanlari(self.graf, "İsmail Hakkı Toroslu")
        self.assertEqual(hocanin_alanlari(self.graf, "ismail hakkı toroslu"), beklenen)
        self.assertGreater(len(beklenen), 0)

    def test_sorgu1_alan(self):
        self.assertEqual(
            alandaki_hocalar(self.graf, "MACHINE LEARNING"),
            alandaki_hocalar(self.graf, "machine learning"),
        )

    def test_sorgu2_bfs(self):
        yol = en_kisa_yol(self.graf, "ismail hakkı toroslu", "İsmail Hakkı Toroslu")
        self.assertEqual(yol, ["İsmail Hakkı Toroslu"])

    def test_bulunamayan_hala_hata_verir(self):
        with self.assertRaises(ValueError):
            hocanin_alanlari(self.graf, "Olmayan Hoca")


class GraphTesti(unittest.TestCase):
    """Ortak Graph sınıfının temel davranışları."""

    def test_yonsuz_kenar(self):
        g = Graph()
        g.kenar_ekle("a", "b")
        self.assertIn("b", g.komsular("a"))
        self.assertIn("a", g.komsular("b"))
        self.assertEqual(g.kenar_sayisi(), 1)

    def test_agirlik_artir(self):
        g = Graph()
        g.agirlik_artir("x", "y")
        g.agirlik_artir("y", "x", 2)
        self.assertEqual(g.agirlik("x", "y"), 3)
        self.assertEqual(g.agirlik("y", "x"), 3)

    def test_olmayan_dugum(self):
        g = Graph()
        self.assertEqual(g.komsular("yok"), {})
        self.assertEqual(g.derece("yok"), 0)

    def test_self_loop_eklenmez(self):
        g = Graph()
        g.kenar_ekle("a", "a")
        self.assertEqual(g.kenar_sayisi(), 0)


def ornek_hocalar():
    """Sonuçları elle hesaplanabilen küçük örnek veri."""
    return [
        Akademisyen("Ayşe Yılmaz", "Prof. Dr.", "A Üni", "CENG", alanlar={"ML", "CV"}),
        Akademisyen("John Smith", "Professor", "B Uni", "CS", alanlar={"ML", "Robotics"}),
        Akademisyen("Can Demir", "Doç. Dr.", "A Üni", "CENG", alanlar={"Robotics"}),
        Akademisyen("Yalnız Kişi", "Dr.", "C Uni", "CS", alanlar={"Quantum"}),
    ]


def ornek_graf(hocalar):
    """grafi_kur ile aynı yapıyı dosya okumadan kurar."""
    graf = Graph("Akademisyen–Alan")
    for hoca in hocalar:
        graf.dugum_ekle(hoca.ad, "akademisyen")
        for alan in hoca.alanlar:
            graf.dugum_ekle(alan, "alan")
            graf.kenar_ekle(hoca.ad, alan)
    return graf


class OrnekVeriTesti(unittest.TestCase):
    """Sorgu 1-3 ve hatalı girişlerin küçük örnek veriyle denenmesi."""

    def setUp(self):
        hocalar = ornek_hocalar()
        self.graf = ornek_graf(hocalar)
        self.universiteler = universiteleri_olustur(hocalar)

    def test_sorgu1(self):
        self.assertEqual(alandaki_hocalar(self.graf, "ml"), ["Ayşe Yılmaz", "John Smith"])
        self.assertEqual(hocanin_alanlari(self.graf, "ayse yilmaz"), ["CV", "ML"])
        self.assertEqual(universitedeki_hocalar(self.universiteler, "a üni"),
                         ["Ayşe Yılmaz", "Can Demir"])

    def test_sorgu2_bfs(self):
        self.assertEqual(en_kisa_yol(self.graf, "Ayşe Yılmaz", "Can Demir"),
                         ["Ayşe Yılmaz", "ML", "John Smith", "Robotics", "Can Demir"])

    def test_sorgu2_baglantisiz(self):
        self.assertEqual(en_kisa_yol(self.graf, "Ayşe Yılmaz", "Yalnız Kişi"), [])

    def test_sorgu2_kendisiyle(self):
        self.assertEqual(en_kisa_yol(self.graf, "Can Demir", "Can Demir"), ["Can Demir"])

    def test_sorgu3_derece(self):
        self.assertEqual(en_kalabalik_alanlar(self.graf, 1), [("ML", 2)])
        self.assertEqual(en_cok_alanli_hocalar(self.graf, 1), [("Ayşe Yılmaz", 2)])

    def test_turkce_karaktersiz_ve_fazla_bosluk(self):
        # ş/ğ/ü/ö/ç farkları ve kelime arası fazla boşluk yok sayılır
        self.assertEqual(hocanin_alanlari(self.graf, "AYSE   yilmaz"), ["CV", "ML"])
        self.assertEqual(hocanin_alanlari(self.graf, "yalniz kisi"), ["Quantum"])

    def test_kismi_isim_tek_eslesme(self):
        # "robot" yalnızca "Robotics" içinde geçiyor -> kabul edilir
        self.assertEqual(alandaki_hocalar(self.graf, "robot"), ["Can Demir", "John Smith"])
        self.assertEqual(universitedeki_hocalar(self.universiteler, "b"), ["John Smith"])

    def test_kismi_isim_birden_fazla_eslesme(self):
        # "uni" birden fazla üniversitede geçiyor -> tahmin edilmez, öneri verilir
        with self.assertRaises(KayitBulunamadi) as hata:
            universitedeki_hocalar(self.universiteler, "uni")
        self.assertIn("Bunu mu demek istediniz", str(hata.exception))

    def test_yazim_hatasinda_oneri(self):
        with self.assertRaises(KayitBulunamadi) as hata:
            hocanin_alanlari(self.graf, "Ayse Yilmas")
        self.assertIn("Ayşe Yılmaz", str(hata.exception))

    def test_hatali_giris_cokmez(self):
        with self.assertRaises(KayitBulunamadi):
            hocanin_alanlari(self.graf, "Olmayan Kişi")
        with self.assertRaises(KayitBulunamadi):
            alandaki_hocalar(self.graf, "")
        with self.assertRaises(KayitBulunamadi):
            alandaki_hocalar(self.graf, "   ")
        with self.assertRaises(KayitBulunamadi):
            en_kisa_yol(self.graf, None, "Can Demir")

    def test_bos_giris_mesaji(self):
        with self.assertRaises(KayitBulunamadi) as hata:
            hocanin_alanlari(self.graf, "")
        self.assertEqual(str(hata.exception), "Lütfen bir akademisyen adı girin.")

    def test_hata_valueerror_olarak_da_yakalanir(self):
        # Menüde "except ValueError" yazan eski kodlar bozulmasın
        self.assertTrue(issubclass(KayitBulunamadi, ValueError))


class BaskaKlasordenCalistirmaTesti(unittest.TestCase):
    """Betikler başka bir klasörden çalıştırılınca veri dosyasını bulmalı."""

    def test_akademisyen_alan_baska_klasorden(self):
        with tempfile.TemporaryDirectory() as gecici:
            sonuc = subprocess.run(
                [sys.executable, os.path.join(KLASOR, "akademisyen_alan.py")],
                cwd=gecici,
                capture_output=True,
                text=True,
                encoding="utf-8",
                env={**os.environ, "PYTHONIOENCODING": "utf-8"},
            )
        self.assertEqual(sonuc.returncode, 0, sonuc.stderr)


if __name__ == "__main__":
    unittest.main()
