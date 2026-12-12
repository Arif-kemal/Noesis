"""kişi 4 sorumluluğu akademik sorgu ve sıralama testleri

sorgu formlarını bütün sonuçları hatalı girişleri ve sayısal sıralamayı kontrol eder"""

import tkinter as tk
import unittest

import arayuz
from test_entegrasyon import HOCA, JSON, bilesen, sec, yaz


class SorguArayuzuTesti(unittest.TestCase):
    def setUp(self):
        try:
            self.pencere = tk.Tk()
        except tk.TclError as hata:
            self.skipTest(str(hata))
        self.addCleanup(self.pencere.destroy)
        arayuz.arayuzu_kur(self.pencere, JSON)
        self.pencere.update()

    def b(self, ad):
        return bilesen(self.pencere, ad)

    def test_benzerlik_secimleri_tam_sonuclar_ve_kaydirma(self):
        self.b("nav_benzerlik").invoke()
        self.pencere.update()
        secim = self.b("sorgu")
        self.assertEqual([ad.split(".")[0] for ad in secim["values"]], ["5", "7", "8"])
        sec(secim, 0)
        yaz(self.b("ad"), HOCA)
        self.b("calistir").invoke()
        tablo = self.b("sorgu_tablosu")
        self.assertEqual(len(tablo.get_children()), 5)
        self.assertIn("0,2857", tablo.item(tablo.get_children()[0], "values"))
        sec(secim, 1)
        self.b("calistir").invoke()
        self.assertEqual(len(self.b("sorgu_tablosu").get_children()), 903)
        sec(secim, 2)
        self.b("calistir").invoke()
        tablo = self.b("sorgu_tablosu")
        self.assertEqual(len(tablo.get_children()), 2616)
        ilk = tablo.item(tablo.get_children()[0], "values")
        self.assertIn("0,5833", ilk)
        self.assertIn("%58,33", ilk)
        self.pencere.geometry("740x500")
        self.pencere.update()
        x, _, genislik, _ = tablo.bbox(tablo.get_children()[0], "3")
        self.assertLessEqual(x + genislik, tablo.winfo_width())
        tablo.yview_moveto(1)
        self.assertAlmostEqual(tablo.yview()[1], 1)

    def test_sorgu_girdileri_oneriler_ve_hatalar(self):
        self.b("nav_sorgular").invoke()
        self.pencere.update()
        sec(self.b("sorgu"), 1)
        self.b("calistir").invoke()
        self.assertIn("zorunlu", self.b("sorgu_mesaji")["text"].lower())
        yaz(self.b("ad"), "haydar öz")
        self.pencere.update()
        self.assertIn(HOCA, self.b("ad_onerileri").get(0, "end"))
        sec(self.b("sorgu"), 2)
        yaz(self.b("ad"), "abc")
        self.b("calistir").invoke()
        self.assertIn("tam sayı", self.b("sorgu_mesaji")["text"])
        sec(self.b("sorgu_turu"), 1)
        self.assertEqual(self.b("sorgu_mesaji")["text"], "")
        self.b("calistir").invoke()
        self.pencere.update()
        self.assertTrue(self.b("sorgu_tablosu").winfo_ismapped())
        yaz(self.b("ad"), "3")
        self.pencere.update()
        self.assertFalse(self.b("sorgu_tablosu").winfo_ismapped())
        self.b("calistir").invoke()
        self.pencere.update()
        self.assertEqual(len(self.b("sorgu_tablosu").get_children()), 3)
        sec(self.b("sorgu_turu"), 0)
        self.pencere.update()
        self.assertFalse(self.b("sorgu_tablosu").winfo_ismapped())
        sec(self.b("sorgu"), 3)
        self.pencere.update()
        self.assertFalse(self.b("ad").winfo_ismapped())
        self.assertFalse(self.b("ikinci").winfo_ismapped())

    def test_ham_skor_siralama_esitlik_ve_bicim(self):
        from arayuz_tablo import sonuc_tablosu

        tablo = sonuc_tablosu(self.pencere, (("Ad", 160, "metin"), ("Jaccard", 85, "skor"),
                                            ("Ortaklık", 85, "oran")),
                              [("Düşük", .06003, .06003), ("Yüksek", .06004, .06004),
                               ("Eşit", .06004, .06004), ("Çok yüksek", .10, .10)], skor_sutunu=1)
        def satirlar():
            return [tablo.item(kayit, "values") for kayit in tablo.get_children()]
        self.assertEqual([satir[1] for satir in satirlar()], ["Çok yüksek", "Yüksek", "Eşit", "Düşük"])
        self.assertEqual(satirlar()[-1][2:], ("0,0600", "%6"))
        komut = tablo.heading("2", "command")
        tablo.tk.call(komut)
        self.assertEqual([satir[1] for satir in satirlar()], ["Düşük", "Yüksek", "Eşit", "Çok yüksek"])

    def test_sorgu_6_alansiz_universiteyi_korur(self):
        from arayuz_sorgu import sorgu_verisini_hazirla
        from graph import Graph

        graf = Graph()
        graf.dugum_ekle(("universite", "Alanı olmayan kurum"), "universite")
        oturum = {"graflar": (None, None, None, graf), "veri": {}}
        _, satirlar, _, _ = sorgu_verisini_hazirla(oturum, 6, "", "", "")
        self.assertEqual(satirlar, [("Alanı olmayan kurum", "Çalışma alanı bulunamadı.", 0)])
