import json
import subprocess
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from akademisyen_alan import KayitBulunamadi, en_kisa_yol, ismi_bul, ismi_coz, veriden_graf_kur


class IsimEslesmeleriTesti(unittest.TestCase):
    def test_birebir_ad_onceligi(self):
        adlar = ("Şule Kaya", "Sule Kaya")
        for adaylar in (adlar, adlar[::-1]):
            for ad in adlar:
                with self.subTest(ad=ad, adaylar=adaylar):
                    self.assertEqual(ismi_bul(f"  {ad}  ", adaylar), ad)
                    self.assertEqual(ismi_coz(ad, iter(adaylar), "akademisyen"), ad)

    def test_kucuk_harf_turkce_ayrimi(self):
        adlar = ("Şule Kaya", "Sule Kaya", "Işık Demir", "İşık Demir")
        for aranan, beklenen in (
            ("şule kaya", "Şule Kaya"),
            ("sule kaya", "Sule Kaya"),
            ("ışık demir", "Işık Demir"),
            ("işık demir", "İşık Demir"),
        ):
            with self.subTest(aranan=aranan):
                self.assertEqual(ismi_bul(aranan, adlar), beklenen)

    def test_turkce_karaktersiz_ve_tek_kismi_eslesme(self):
        adlar = ["Ergün Gümüş", "Can Demir"]
        for aranan in ("ergün gümüş", "ergun gumus", "  ergün   gümüş  ", "Gümüş"):
            with self.subTest(aranan=aranan):
                self.assertEqual(ismi_coz(aranan, iter(adlar), "akademisyen"), "Ergün Gümüş")

    def test_harf_bicimi_eslesmesinde_belirsizlik(self):
        adlar = ("Sule Kaya", "sule kaya")
        self.assertEqual(ismi_bul("sule kaya", adlar), "sule kaya")
        with self.assertRaisesRegex(KayitBulunamadi, "Sule Kaya, sule kaya"):
            ismi_bul("sULE kAYA", adlar)

    def test_turkce_karaktersiz_eslesmede_belirsizlik(self):
        adlar = ("Şule Kaya", "Sule Kaya")
        for adaylar in (adlar, adlar[::-1]):
            with self.subTest(adaylar=adaylar):
                with self.assertRaisesRegex(KayitBulunamadi, "Daha belirgin bir ad girin.*Sule Kaya, Şule Kaya"):
                    ismi_bul("süle kaya", adaylar)
                with self.assertRaisesRegex(KayitBulunamadi, "Daha belirgin bir ad girin.*Sule Kaya, Şule Kaya"):
                    ismi_coz("süle kaya", adaylar, "akademisyen")

    def test_kismi_eslesmede_belirsizlik(self):
        adlar = ("Şule Kaya", "Sule Kaya", "Tuna Demir")
        for adaylar in (adlar, adlar[::-1]):
            with self.subTest(adaylar=adaylar):
                with self.assertRaisesRegex(KayitBulunamadi, "Daha belirgin bir ad girin.*Sule Kaya, Şule Kaya"):
                    ismi_coz("Kaya", adaylar, "akademisyen")

    def test_bos_girdi(self):
        for aranan in ("", " \t ", None):
            with self.subTest(aranan=aranan):
                self.assertIsNone(ismi_bul(aranan, ["Şule Kaya"]))
                with self.assertRaisesRegex(KayitBulunamadi, "Lütfen bir akademisyen adı girin"):
                    ismi_coz(aranan, ["Şule Kaya"], "akademisyen")

    def test_yazim_hatasinda_ozgun_adlar_onerilir(self):
        adlar = ("Şule Kaya", "Sule Kaya")
        for adaylar in (adlar, adlar[::-1]):
            with self.subTest(adaylar=adaylar):
                with self.assertRaisesRegex(KayitBulunamadi, "Bunu mu demek istediniz: Sule Kaya, Şule Kaya"):
                    ismi_coz("Sule Kyaa", adaylar, "akademisyen")

    def test_ayni_arama_anahtarina_sahip_iki_kisi_arasinda_yol(self):
        adlar = ("Şule Kaya", "Sule Kaya")
        #aynı arama anahtarına düşen iki kişinin graf kimliği ayrı kalmalı
        for adaylar in (adlar, adlar[::-1]):
            for tur_anahtarlari in (False, True):
                with self.subTest(adaylar=adaylar, tur_anahtarlari=tur_anahtarlari):
                    veri = {ad: {"alanlar": {"Robotics"}} for ad in adaylar}
                    graf = veriden_graf_kur(veri, tur_anahtarlari=tur_anahtarlari)
                    self.assertEqual(en_kisa_yol(graf, *adlar), ["Şule Kaya", "Robotics", "Sule Kaya"])


class AlanSorgusuMenuTesti(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        dizin = TemporaryDirectory()
        cls.addClassCleanup(dizin.cleanup)
        cls.veri_yolu = Path(dizin.name) / "akademisyenler.json"
        veri = {
            "Ali Ada": {"profil_alanlari": ["Machine Learning"]},
            "Banu Ada": {"profil_alanlari": ["Deep Learning"]},
            "Can Işık": {"profil_alanlari": ["High Performance Computing"]},
            "Deniz Şen": {"profil_alanlari": ["Time Series Analysis"]},
            "Eylül Akar": {"profil_alanlari": ["3D Generative Models"]},
        }
        cls.veri_yolu.write_text(json.dumps(veri, ensure_ascii=False), encoding="utf-8")

    def alan_sorgusu(self, alan):
        menu = Path(__file__).with_name("menu.py")
        sonuc = subprocess.run(
            [sys.executable, "-B", str(menu), str(self.veri_yolu)],
            input=f"1\n1\n{alan}\n12\n",
            encoding="utf-8",
            capture_output=True,
            check=True,
            timeout=15,
        )
        self.assertTrue(sonuc.stdout.endswith("Menü kapatıldı.\n"))
        return sonuc.stdout

    def test_tam_ve_kismi_alan_adi(self):
        for ad in ("3D Generative Models", "3d generative models", "Generative Model"):
            with self.subTest(ad=ad):
                self.assertIn("Alan adı: Eylül Akar\n", self.alan_sorgusu(ad))

    def test_belirsiz_alan_adi_onerileri(self):
        cikti = self.alan_sorgusu("Learning")
        self.assertIn("Daha belirgin bir ad girin", cikti)
        self.assertIn("Deep Learning, Machine Learning", cikti)
        self.assertNotIn("Ali Ada", cikti)
        self.assertNotIn("Banu Ada", cikti)

    def test_alan_es_adlari(self):
        for ad, akademisyen in (
            ("ML", "Ali Ada"),
            ("Machine Learning", "Ali Ada"),
            ("High-Performance Computing", "Can Işık"),
            ("High Performance Computing", "Can Işık"),
            ("Time-Series Analysis", "Deniz Şen"),
            ("Time Series Analysis", "Deniz Şen"),
        ):
            with self.subTest(ad=ad):
                self.assertIn(f"Alan adı: {akademisyen}\n", self.alan_sorgusu(ad))

    def test_yazim_hatasinda_alan_onerisi(self):
        cikti = self.alan_sorgusu("Machin Lerning")
        self.assertIn("Bunu mu demek istediniz: Machine Learning", cikti)
        self.assertNotIn("Ali Ada", cikti)

    def test_bos_alan_adi(self):
        for ad in ("", "   "):
            with self.subTest(ad=ad):
                self.assertIn("Alan adı boş olamaz.", self.alan_sorgusu(ad))
