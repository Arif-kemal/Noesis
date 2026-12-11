"""
Sorgu 1 ve 2'de Türkçe karakterli arama testleri (Kişi 2).

"İ".lower() Python'da "i" + birleşen nokta verdiği için küçük harfle
yazılan "istanbul" gibi adlar eskiden bulunamıyordu. Bu testler o hatanın
geri gelmemesini sağlar.

Çalıştırma:  py -m unittest test_akademisyen_alan_turkce -v
"""

import os
import subprocess
import sys
import tempfile
import unittest

from akademisyen_alan import (
    akademisyenleri_yukle,
    alandaki_hocalar,
    en_kisa_yol,
    grafi_kur,
    hocanin_alanlari,
    ismi_bul,
    universitedeki_hocalar,
)
from models import universiteleri_olustur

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
