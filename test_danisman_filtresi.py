import io
import json
import tkinter as tk
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import arayuz
import menu
from danisman import danisman_oner, danisman_universitesini_bul
from test_entegrasyon import bilesen, sec, yaz


BTU = "Bursa Teknik Üniversitesi"
ITU = "İstanbul Teknik Üniversitesi"


def onerilecek_kayitlar():
    return {
        "Ada": {"universite": BTU, "alanlar": {"Machine Learning", "Data Mining"}},
        "Bora": {"universite": BTU, "alanlar": {"Machine Learning"}},
        "Deniz": {"universite": ITU, "alanlar": {"Machine Learning"}},
        "Ece": {"universite": "Işık Üniversitesi", "alanlar": {"Machine Learning"}},
    }


def ornek_veriyi_yaz(yol):
    kayitlar = {ad: {"universite": kayit["universite"], "profil_alanlari": sorted(kayit["alanlar"])}
                for ad, kayit in onerilecek_kayitlar().items()}
    yol.write_text(json.dumps(kayitlar, ensure_ascii=False), encoding="utf-8")


class DanismanFiltresiTesti(unittest.TestCase):
    def test_tam_ascii_buyuk_kucuk_ve_bosluklu_adlar_ayni_skoru_verir(self):
        kayitlar = onerilecek_kayitlar()
        beklenen = [("Bora", BTU, 1.0, ["Machine Learning"]), ("Ada", BTU, 0.5, ["Machine Learning"])]
        for ad in (BTU, "bursa teknik üniversitesi", "Bursa Teknik Universitesi",
                   "BURSA TEKNIK UNIVERSITESI", "  Bursa   Teknik\tÜniversitesi  ", "Bursa Tek"):
            with self.subTest(ad=ad):
                self.assertEqual(danisman_oner(kayitlar, ["ML"], ad), beklenen)

    def test_noktali_noktasiz_i_ve_diger_turkce_harfler(self):
        universiteler = ["Işık Üniversitesi", "İstanbul Teknik Üniversitesi", "Çağ Üniversitesi", "Gölcük Öğretim Üniversitesi"]
        for girdi, beklenen in (("ışık üniversitesi", universiteler[0]), ("ISIK UNIVERSITESI", universiteler[0]),
                                ("ıstanbul teknık unıversıtesı", universiteler[1]), ("cag universitesi", universiteler[2]),
                                ("golcuk ogretim", universiteler[3])):
            with self.subTest(girdi=girdi):
                self.assertEqual(danisman_universitesini_bul(girdi, universiteler), beklenen)

    def test_tam_ve_harf_duyarsiz_eslesme_ascii_eslesmeden_oncelikli(self):
        universiteler = ["Çağ Üniversitesi", "Cag Üniversitesi"]
        self.assertEqual(danisman_universitesini_bul("Çağ Üniversitesi", universiteler), universiteler[0])
        self.assertEqual(danisman_universitesini_bul("Cag Üniversitesi", universiteler), universiteler[1])
        self.assertEqual(danisman_universitesini_bul("  ÇAĞ   ÜNİVERSİTESİ  ", universiteler), universiteler[0])
        with self.assertRaisesRegex(ValueError, "Birden fazla kayıt"):
            danisman_universitesini_bul("cag universitesi", universiteler)

    def test_bos_belirsiz_ve_bilinmeyen_filtre(self):
        kayitlar = onerilecek_kayitlar()
        tumu = danisman_oner(kayitlar, ["ML"])
        self.assertEqual(len(tumu), 4)
        self.assertEqual(danisman_oner(kayitlar, ["ML"], ""), tumu)
        self.assertEqual(danisman_oner(kayitlar, ["ML"], "  \t"), tumu)
        with self.assertRaisesRegex(ValueError, f"Birden fazla kayıt.*{BTU}.*{ITU}"):
            danisman_oner(kayitlar, ["ML"], "Teknik")
        with self.assertRaisesRegex(ValueError, "üniversite bulunamadı"):
            danisman_oner(kayitlar, ["ML"], "Olmayan kurum")

    def test_cli_sorgu_on_normalizasyon_ve_belirsizlik(self):
        with TemporaryDirectory() as dizin:
            yol = Path(dizin) / "ornek.json"
            ornek_veriyi_yaz(yol)
            cikti = io.StringIO()
            girdiler = ["10", "1", "ML", "BURSA TEKNIK UNIVERSITESI", "10", "1", "ML", "Teknik", "0"]
            with patch("builtins.input", side_effect=girdiler), redirect_stdout(cikti):
                self.assertEqual(menu.menuyu_calistir(yol), 0)
        metin = cikti.getvalue()
        self.assertIn(f"Ada · {BTU} · skor 0.5000", metin)
        self.assertIn(f"Bora · {BTU} · skor 1.0000", metin)
        self.assertIn("Birden fazla kayıt", metin)
        self.assertIn(ITU, metin)
        self.assertNotIn(f"Deniz · {ITU} · skor", metin)

    def test_tk_danisman_ve_sorgu_on_ayni_universiteyi_cozer(self):
        try:
            pencere = tk.Tk()
        except tk.TclError as hata:
            self.skipTest(str(hata))
        self.addCleanup(pencere.destroy)
        dizin = self.enterContext(TemporaryDirectory())
        yol = Path(dizin) / "ornek.json"
        ornek_veriyi_yaz(yol)
        arayuz.arayuzu_kur(pencere, yol)

        def b(ad):
            return bilesen(pencere, ad)

        b("nav_danisman").invoke()
        pencere.update()
        yaz(b("danisman_alan"), "Machine Learning")
        universite = b("danisman_universite")
        yaz(universite, "BURSA TEKNIK UNIVERSITESI")
        self.assertIn(BTU, b("danisman_universite_onerileri").get(0, "end"))
        b("danisman_bul").invoke()
        self.assertEqual(universite.get(), BTU)
        self.assertEqual(b("danisman_ad_1")["text"], "Bora")
        yaz(universite, "Teknik")
        b("danisman_bul").invoke()
        self.assertIn(BTU, b("danisman_mesaj")["text"])
        self.assertIn(ITU, b("danisman_mesaj")["text"])

        b("nav_sorgular").invoke()
        sec(b("sorgu"), 9)
        yaz(b("ad"), "ML")
        yaz(b("ikinci"), "bursa teknik universitesi")
        self.assertIn(BTU, b("ikinci_onerileri").get(0, "end"))
        b("calistir").invoke()
        tablo = b("sorgu_tablosu")
        self.assertEqual(len(tablo.get_children()), 2)
        self.assertIn("Bora", tablo.item(tablo.get_children()[0], "values"))
