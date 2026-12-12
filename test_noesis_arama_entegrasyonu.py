"""kişi 4 sorumluluğu ortak aramanın cli ve tkinter entegrasyon testleri"""

import io
import tkinter as tk
import unittest
from contextlib import redirect_stdout
from unittest.mock import patch

import arayuz
import menu
from arayuz_sorgu import sorgu_verisini_hazirla
from entegrasyon import dugumu_bul, graf_aramasi, oturumu_yukle
from graph import Graph
from test_entegrasyon import BTU, HOCA, JSON, ML, bilesen, sec, yaz


class AramaEntegrasyonuTesti(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.oturum = oturumu_yukle(JSON)

    def test_turkce_adlar_kismi_eslesme_ve_alan_es_adlari(self):
        kaynak, _, alanlar, kurumlar = self.oturum["graflar"]
        for ad in ("İsmail Hakkı Toroslu", "ismail hakki toroslu", "İSMAİL HAKKI TOROSLU",
                   "  ismail   hakki   toroslu  ", "Toroslu"):
            self.assertEqual(dugumu_bul(kaynak, "akademisyen", ad),
                             ("akademisyen", "İsmail Hakkı Toroslu"))
        for ad in ("İstanbul Teknik Üniversitesi", "istanbul teknik universitesi"):
            self.assertEqual(dugumu_bul(kurumlar, "universite", ad),
                             ("universite", "İstanbul Teknik Üniversitesi"))
        for ad, beklenen in ((ML, ML), ("ML", ML), ("High-Performance Computing", "High Performance Computing"),
                             ("High Performance Computing", "High Performance Computing"),
                             ("  High-Performance   Computing  ", "High Performance Computing")):
            self.assertEqual(dugumu_bul(alanlar, "alan", ad), beklenen)
        with self.assertRaisesRegex(ValueError, "Birden fazla"):
            dugumu_bul(kaynak, "akademisyen", "Mehmet")
        with self.assertRaisesRegex(ValueError, "Bunu mu demek"):
            dugumu_bul(alanlar, "alan", "Machin Lerning")
        for ad in ("", "   ", "ZZZ üniversite"):
            with self.assertRaises(ValueError):
                dugumu_bul(kurumlar, "universite", ad)

    def test_ayni_arama_anahtarinda_kimlikler_ve_graf_adaylari(self):
        graf = Graph()
        for ad in ("José", "Jóse"):
            graf.dugum_ekle(("akademisyen", ad), "akademisyen")
            self.assertEqual(dugumu_bul(graf, "akademisyen", ad), ("akademisyen", ad))
        with self.assertRaisesRegex(ValueError, "Birden fazla"):
            dugumu_bul(graf, "akademisyen", "jose")
        sonuc = graf_aramasi({"graflar": (graf, None, None, None)}, 0, "akademisyen", "jose")
        self.assertEqual(sonuc[1:], ["José", "Jóse"])
        self.assertEqual(graf_aramasi(self.oturum, 3, "universite", "bursa teknik", "ML")[0],
                         f"{BTU} · 38 doğrudan bağlantı")

    def test_sorgular_ve_cli_ozgun_adlari_kullanir(self):
        for no, ad, hedef, tur, ozgun_ad, ozgun_hedef in (
            (1, "ML", "", "alan", ML, ""),
            (1, "istanbul teknik universitesi", "", "universite", "İstanbul Teknik Üniversitesi", ""),
            (2, "Toroslu", "haydar ozkan", "", "İsmail Hakkı Toroslu", HOCA),
            (5, "ismail hakki toroslu", "", "", "İsmail Hakkı Toroslu", ""),
            (6, "istanbul teknik", "", "", "İstanbul Teknik Üniversitesi", ""),
            (10, "ML", "bursa teknik universitesi", "", ML, BTU),
        ):
            with self.subTest(sorgu=no, ad=ad):
                sonuc = sorgu_verisini_hazirla(self.oturum, no, ad, hedef, tur)
                self.assertTrue(sonuc[1])
                self.assertEqual(sonuc, sorgu_verisini_hazirla(self.oturum, no, ozgun_ad, ozgun_hedef, tur))
        ekran = io.StringIO()
        girdiler = ["6", "istanbul teknik", "10", "ML", "bursa teknik universitesi", "6", "university", "0"]
        with patch("builtins.input", side_effect=girdiler), redirect_stdout(ekran):
            self.assertEqual(menu.menuyu_calistir(JSON), 0)
        self.assertIn("İstanbul Teknik Üniversitesi", ekran.getvalue())
        self.assertIn(f"Erdem Yavuz · {BTU}", ekran.getvalue())
        self.assertIn("Birden fazla", ekran.getvalue())

    def test_gercek_tk_oneriler_filtre_ve_graf_adaylari(self):
        try:
            pencere = tk.Tk()
        except tk.TclError as hata:
            self.skipTest(str(hata))
        self.addCleanup(pencere.destroy)
        arayuz.arayuzu_kur(pencere, JSON)
        pencere.update()

        def b(ad):
            return bilesen(pencere, ad)

        b("nav_arama").invoke()
        pencere.update()
        yaz(b("arama_adi"), "ismail hakki")
        self.assertIn("İsmail Hakkı Toroslu", b("arama_onerileri").get(0, "end"))
        b("arama_calistir").invoke()
        self.assertEqual(b("arama_sayisi")["text"], "1 eşleşme")

        b("nav_graflar").invoke()
        b("grafi_kesfet_0").invoke()
        pencere.update()
        yaz(b("graf_arama"), "mehmet")
        b("ara").invoke()
        self.assertGreater(b("graf_eslesmeleri").size(), 1)
        self.assertTrue(b("alt_graf").instate(["disabled"]))
        adaylar = b("graf_eslesmeleri")
        adaylar.selection_set(1)
        adaylar.focus_force()
        pencere.update()
        secilen = adaylar.get(1)
        adaylar.event_generate("<Return>")
        self.assertTrue(b("graf_mesaji")["text"].startswith(secilen))
        self.assertFalse(b("alt_graf").instate(["disabled"]))

        b("nav_danisman").invoke()
        pencere.update()
        yaz(b("danisman_alan"), "ML")
        self.assertIn(ML, b("danisman_alan_onerileri").get(0, "end"))
        yaz(b("danisman_universite"), "bursa teknik universitesi")
        self.assertIn(BTU, b("danisman_universite_onerileri").get(0, "end"))
        b("danisman_bul").invoke()
        self.assertEqual(b("danisman_kurum_1")["text"], BTU)

        b("nav_sorgular").invoke()
        pencere.update()
        sec(b("sorgu"), 4)
        yaz(b("ad"), "ismail hakki")
        self.assertIn("İsmail Hakkı Toroslu", b("ad_onerileri").get(0, "end"))
