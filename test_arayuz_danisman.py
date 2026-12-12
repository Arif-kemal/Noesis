"""kişi 4 sorumluluğu danışman önerisi ve rehber testleri

danışman seçimini filtreleri sonuçları ve rehberde gezinmeyi kontrol eder"""

import tkinter as tk
import unittest

import arayuz
from test_entegrasyon import BTU, JSON, ML, bilesen, sec, yaz
from veri import veri_oku


class DanismanArayuzuTesti(unittest.TestCase):
    def setUp(self):
        try:
            self.pencere = tk.Tk()
        except tk.TclError as hata:
            self.skipTest(str(hata))
        self.addCleanup(self.pencere.destroy)
        arayuz.arayuzu_kur(self.pencere, JSON)
        self.b("nav_danisman").invoke()
        self.pencere.update()

    def b(self, ad):
        return bilesen(self.pencere, ad)

    def gir(self, ad, metin):
        giris = self.b(ad)
        giris.focus_force()
        yaz(giris, metin)
        self.pencere.update()
        return giris

    def test_alani_klavye_fare_ile_sec_tekrar_kaldir_ve_temizle(self):
        alan = self.gir("danisman_alan", "machine learn")
        oneriler = self.b("danisman_alan_onerileri")
        self.assertIn(ML, oneriler.get(0, "end"))
        alan.event_generate("<Down>")
        self.pencere.update()
        self.assertIs(self.pencere.focus_get(), oneriler)
        for _ in range(oneriler.get(0, "end").index(ML)):
            oneriler.event_generate("<Down>")
        oneriler.event_generate("<Return>")
        self.pencere.update()
        self.assertEqual(self.b("danisman_alan_sayisi")["text"], "1 çalışma alanı seçildi")
        self.gir("danisman_alan", "Data Mining")
        x, y, _, h = oneriler.bbox(0)
        oneriler.event_generate("<ButtonRelease-1>", x=x + 2, y=y + h // 2)
        self.pencere.update()
        self.assertEqual(self.b("danisman_alan_sayisi")["text"], "2 çalışma alanı seçildi")
        self.assertEqual(self.b("danisman_alan_0")["text"], f"{ML}  ×")
        self.assertEqual(self.b("danisman_alan_1")["text"], "Data Mining  ×")
        self.gir("danisman_alan", "machine learning")
        self.b("danisman_bul").invoke()
        self.pencere.update()
        self.assertIn("zaten", self.b("danisman_mesaj")["text"])
        self.b("danisman_alan_0").invoke()
        self.assertEqual(self.b("danisman_alan_sayisi")["text"], "1 çalışma alanı seçildi")
        self.b("danisman_temizle").invoke()
        self.assertEqual(self.b("danisman_alan_sayisi")["text"], "0 çalışma alanı seçildi")
        self.b("danisman_bul").invoke()
        self.assertIn("en az bir", self.b("danisman_mesaj")["text"])
        self.gir("danisman_alan", "Tüm çalışma alanları")
        self.b("danisman_bul").invoke()
        self.assertIn("Çalışma alanı bulunamadı", self.b("danisman_mesaj")["text"])

    def test_skor_filtre_grafa_gecis_ve_bos_sonuc(self):
        self.gir("danisman_alan", ML).event_generate("<Return>")
        self.gir("danisman_alan", "Data Mining").event_generate("<Return>")
        self.b("danisman_bul").invoke()
        ilgi = {ML, "Data Mining"}
        beklenen = []
        for ad, kayit in veri_oku(JSON).items():
            alanlar = set(kayit["alanlar"])
            if ilgi & alanlar:
                skor = len(ilgi & alanlar) / len(ilgi | alanlar)
                beklenen.append((-skor, ad, kayit["universite"]))
        beklenen.sort()
        self.assertEqual(self.b("danisman_sonuc_sayisi")["text"], "10 öneri · Skora göre sıralı")
        for sira, (skor, ad, kurum) in enumerate(beklenen[:10], 1):
            self.assertEqual(self.b(f"danisman_ad_{sira}")["text"], ad)
            self.assertEqual(self.b(f"danisman_kurum_{sira}")["text"], kurum)
            self.assertEqual(self.b(f"danisman_skor_{sira}")["text"], f"{-skor:.4f}".replace(".", ","))
        universite = self.gir("danisman_universite", "Bursa Tek")
        self.assertFalse(self.b("danisman_sonuc_sayisi").winfo_ismapped())
        self.assertIn(BTU, self.b("danisman_universite_onerileri").get(0, "end"))
        self.b("danisman_bul").invoke()
        self.assertEqual(universite.get(), BTU)
        sadece_btu = [satir for satir in beklenen if satir[2] == BTU]
        self.assertEqual(self.b("danisman_sonuc_sayisi")["text"], f"{len(sadece_btu)} öneri · Skora göre sıralı")
        self.b("danisman_graf_1").invoke()
        self.pencere.update()
        self.assertEqual(self.b("graf_arama").get(), sadece_btu[0][1])
        self.assertTrue(self.b("graf_tablosu").get_children())
        self.b("nav_danisman").invoke()
        self.gir("danisman_universite", "Olmayan kurum")
        self.b("danisman_bul").invoke()
        self.assertIn("Üniversite bulunamadı", self.b("danisman_mesaj")["text"])
        self.b("danisman_temizle").invoke()
        self.gir("danisman_alan", "3D Generative Models").event_generate("<Return>")
        self.gir("danisman_universite", BTU)
        self.b("danisman_bul").invoke()
        self.assertIn("öneri bulunamadı", self.b("danisman_mesaj")["text"])

    def test_rehber_kucuk_pencere_ve_sorgu_on(self):
        self.pencere.geometry("740x500")
        self.b("nav_rehber").invoke()
        self.pencere.update()
        self.assertTrue(self.b("rehber_icerigi").winfo_ismapped())
        tuval = self.b("sayfa_tuvali")
        tuval.yview_moveto(1)
        self.assertAlmostEqual(tuval.yview()[1], 1)
        self.assertGreater(tuval.yview()[0], 0)
        self.b("nav_sorgular").invoke()
        sec(self.b("sorgu"), 9)
        self.assertTrue(self.b("sorgu").get().startswith("10."))
