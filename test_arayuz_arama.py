"""Kişi 4 sorumluluğu: Akademik arama testleri.

Gerçek veri ve Tkinter olaylarıyla arama, filtre ve gezinme işlevlerini sınar.
"""

import tkinter as tk
import unittest
from unittest.mock import patch

import arayuz
from test_entegrasyon import BTU, HOCA, JSON, ML, bilesen, sec, yaz


class AkademikAramaTesti(unittest.TestCase):
    def setUp(self):
        try:
            self.pencere = tk.Tk()
        except tk.TclError as hata:
            self.skipTest(str(hata))
        self.addCleanup(self.pencere.destroy)
        self.yukle = self.enterContext(patch.object(arayuz, "oturumu_yukle", wraps=arayuz.oturumu_yukle))
        arayuz.arayuzu_kur(self.pencere, JSON)
        self.pencere.update()
        self.b("nav_arama").invoke()
        self.pencere.update()

    def b(self, ad):
        return bilesen(self.pencere, ad)

    def ara(self, tur, ad):
        sec(self.b("arama_turu"), tur)
        yaz(self.b("arama_adi"), ad)
        self.b("arama_calistir").invoke()
        self.pencere.update()

    def metinler(self):
        ust = self.b("arama_ayrinti")
        def topla(widget):
            sonuc = []
            for cocuk in widget.winfo_children():
                if isinstance(cocuk, tk.Label):
                    sonuc.append(cocuk["text"])
                sonuc.extend(topla(cocuk))
            return sonuc
        return "\n".join(topla(ust))

    def test_uc_tur_filtre_ve_grafa_gecis(self):
        self.ara(1, "bURSa teknik")
        self.assertEqual(self.b("arama_sayisi")["text"], "1 eşleşme")
        self.assertIn(BTU, self.metinler())
        self.assertIn("4 akademisyen", self.metinler())
        self.b("arama_grafina_git").invoke()
        self.pencere.update()
        self.assertEqual(self.b("graf").current(), 3)
        self.assertEqual(self.b("graf_arama").get(), BTU)
        self.assertIn("38 doğrudan bağlantı", self.b("graf_mesaji")["text"])
        self.b("nav_arama").invoke()
        self.ara(0, "haydar özkan")
        metin = self.metinler()
        self.assertIn(BTU, metin)
        self.assertIn(ML, metin)
        tablo = self.b("arama_benzerlik")
        satirlar = [tablo.item(satir, "values") for satir in tablo.get_children()]
        self.assertEqual(satirlar[0], ("1", "Habil Kalkan", "0,2857", "%28,57"))
        self.assertIn("akademik başarısını veya üniversitenin kalitesini göstermez", metin.casefold())
        self.assertIn("0,06 skoru", metin)
        self.assertEqual(satirlar[1][2], "0,1765")
        self.ara(2, "Biosensors")
        self.assertIn(HOCA, self.metinler())
        self.assertIn("Akademisyenler", self.metinler())
        self.assertIn("Üniversiteler", self.metinler())
        filtre = self.b("arama_alan_filtresi")
        filtre.set("Machine Learning")
        self.pencere.update()
        self.assertEqual(self.b("arama_sayisi")["text"], "")
        self.assertFalse(self.b("arama_ayrinti").winfo_ismapped())
        self.b("arama_calistir").invoke()
        self.assertIn("Eşleşen kayıt bulunamadı", self.b("arama_mesaji")["text"])
        self.b("arama_temizle").invoke()
        self.assertEqual(filtre.get(), "Tüm çalışma alanları")
        self.assertEqual(self.b("arama_adi").get(), "")
        self.assertEqual(self.b("arama_sayisi")["text"], "")
        sec(self.b("arama_turu"), 1)
        filtre.set("machine learning")
        self.b("arama_calistir").invoke()
        self.assertEqual(self.b("arama_sayisi")["text"], "22 eşleşme")
        self.assertEqual(self.b("arama_kayitlari").size(), 22)
        sec(self.b("arama_turu"), 0)
        self.pencere.update()
        self.assertEqual(self.b("arama_sayisi")["text"], "")
        self.assertFalse(self.b("arama_kayitlari").winfo_ismapped())
        self.yukle.assert_called_once_with(JSON)

    def test_oneri_klavye_fare_enter_ve_kucuk_pencere(self):
        sec(self.b("arama_turu"), 1)
        giris = self.b("arama_adi")
        giris.focus_force()
        yaz(giris, "bursa tek")
        self.pencere.update()
        oneriler = self.b("arama_onerileri")
        self.assertIn(BTU, oneriler.get(0, "end"))
        giris.event_generate("<Down>")
        self.pencere.update()
        self.assertIs(self.pencere.focus_get(), oneriler)
        oneriler.event_generate("<Return>")
        self.pencere.update()
        self.assertEqual(giris.get(), BTU)
        self.assertIn("4 akademisyen", self.metinler())

        sec(self.b("arama_turu"), 0)
        yaz(giris, "haydar öz")
        self.pencere.update()
        x, y, _, h = oneriler.bbox(0)
        oneriler.event_generate("<ButtonPress-1>", x=x + 2, y=y + h // 2)
        oneriler.event_generate("<ButtonRelease-1>", x=x + 2, y=y + h // 2)
        self.pencere.update()
        self.assertEqual(giris.get(), HOCA)

        giris.focus_force()
        yaz(giris, "olmayan kayıt")
        giris.event_generate("<Return>")
        self.pencere.update()
        self.assertEqual(self.b("arama_sayisi")["text"], "0 eşleşme")
        self.pencere.geometry("740x500")
        self.ara(1, "Bursa Teknik")
        tuval = self.b("sayfa_tuvali")
        tuval.yview_moveto(1)
        self.assertGreater(tuval.yview()[0], 0)
        self.assertAlmostEqual(tuval.yview()[1], 1)
