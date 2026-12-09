"""Kişi 4 sorumluluğu: Graf inceleme ve çizim testleri.

Graf keşfini, görünüm seçeneklerini, yakınlaştırmayı ve PNG kaydını sınar.
"""

import tkinter as tk
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from matplotlib.collections import LineCollection
from PIL import Image

import arayuz
import arayuz_graf_cizim
from test_entegrasyon import BTU, HOCA, JSON, ML, bilesen, yaz


class GrafArayuzuTesti(unittest.TestCase):
    def setUp(self):
        try:
            self.pencere = tk.Tk()
        except tk.TclError as hata:
            self.skipTest(str(hata))
        self.addCleanup(self.pencere.destroy)
        self.yukle = self.enterContext(patch.object(arayuz, "oturumu_yukle", wraps=arayuz.oturumu_yukle))
        arayuz.arayuzu_kur(self.pencere, JSON)
        self.pencere.update()
        self.b("nav_graflar").invoke()
        self.pencere.update()

    def b(self, ad):
        return bilesen(self.pencere, ad)

    def incele(self, no, ad):
        self.b(f"grafi_kesfet_{no}").invoke()
        self.pencere.update()
        yaz(self.b("graf_arama"), ad[:8])
        self.assertIn(ad, self.b("graf_arama_onerileri").get(0, "end"))
        yaz(self.b("graf_arama"), ad)
        self.b("ara").invoke()
        self.pencere.update()
        return self.b("graf_tablosu")

    def test_dort_kart_tablo_agirlik_ve_benzerlik_siralama(self):
        sayilar = ("1.037 düğüm · 1.639 kenar", "202 düğüm · 2.681 kenar",
                   "835 düğüm · 5.203 kenar", "878 düğüm · 1.520 kenar")
        for no, ad in enumerate((HOCA, HOCA, ML, BTU)):
            self.assertIn(sayilar[no], self.b(f"graf_sayilari_{no}")["text"])
            tablo = self.incele(no, ad)
            ilk = tablo.item(tablo.get_children()[0], "values")
            if no == 0:
                self.assertEqual(len(tablo.get_children()), 9)
            elif no == 1:
                self.assertEqual(len(tablo.get_children()), 48)
                self.assertIn("0,2857", ilk)
                self.assertIn("%28,57", ilk)
            elif no == 2:
                self.assertEqual(len(tablo.get_children()), 170)
                agirliklar = [int(tablo.item(satir, "values")[-1]) for satir in tablo.get_children()]
                self.assertEqual(agirliklar, sorted(agirliklar, reverse=True))
            else:
                self.assertEqual(len(tablo.get_children()), 38)
                self.assertIn(ML, ilk)
                self.assertEqual(int(ilk[-1]), 4)
            self.b("graf_kartlarina_don").invoke()
            self.pencere.update()
        self.yukle.assert_called_once_with(JSON)

    def test_gercek_png_yakinlastirma_sifirlama_ve_yogun_graf(self):
        self.incele(2, ML)
        self.b("alt_graf").invoke()
        self.pencere.update()
        alt = next(w for w in self.pencere.winfo_children() if isinstance(w, tk.Toplevel))
        gorunum = bilesen(alt, "graf_gorunumu")
        ilk = tuple(map(int, gorunum["scrollregion"].split()))
        self.assertGreater(ilk[3], gorunum.winfo_height())
        bilesen(alt, "graf_yakinlastir").invoke()
        self.pencere.update()
        buyuk = tuple(map(int, gorunum["scrollregion"].split()))
        self.assertGreater(buyuk[2], ilk[2])
        self.assertGreater(buyuk[3], ilk[3])
        bilesen(alt, "graf_uzaklastir").invoke()
        self.pencere.update()
        self.assertLess(tuple(map(int, gorunum["scrollregion"].split()))[3], buyuk[3])
        bilesen(alt, "graf_sifirla").invoke()
        self.pencere.update()
        self.assertEqual(tuple(map(int, gorunum["scrollregion"].split())), ilk)
        with TemporaryDirectory() as dizin:
            png = Path(dizin) / "alt-graf.png"
            with patch("arayuz_graf_cizim.filedialog.asksaveasfilename", return_value=str(png)):
                bilesen(alt, "graf_png_kaydet").invoke()
            self.assertTrue(png.read_bytes().startswith(b"\x89PNG\r\n\x1a\n"))
        bilesen(alt, "graf_kenarlari").invoke()
        tablo = bilesen(alt, "graf_kenar_tablosu")
        # Alt graftaki komşular arası kenarların da eksiksiz listelendiğini doğrula.
        self.assertEqual(len(tablo.get_children()), 1190)
        alt.destroy()


    def test_kenar_gorunumu_cizimi_pngyi_ve_tam_listeyi_korur(self):
        self.incele(2, ML)
        with patch.object(arayuz_graf_cizim, "FigureCanvasTkAgg", wraps=arayuz_graf_cizim.FigureCanvasTkAgg) as tuval:
            self.b("alt_graf").invoke()
        self.pencere.update()
        alt = next(w for w in self.pencere.winfo_children() if isinstance(w, tk.Toplevel))
        figur = tuval.call_args.args[0]
        gorunum = bilesen(alt, "graf_gorunumu")

        def gorunen_kenar_sayisi():
            return sum(len(cizgi.get_segments()) for cizgi in figur.axes[0].collections
                       if isinstance(cizgi, LineCollection) and cizgi.get_visible())

        self.assertEqual(gorunen_kenar_sayisi(), 1190)
        bilesen(alt, "graf_yakinlastir").invoke()
        self.pencere.update()
        bolge, x, y = gorunum["scrollregion"], gorunum.xview(), gorunum.yview()
        with TemporaryDirectory() as dizin:
            for dugme, sayi, baslik in (("graf_sadece_merkez", 170, "Merkez bağlantıları"),
                                        ("graf_tum_kenarlar", 1190, "Tüm kenarlar")):
                bilesen(alt, dugme).invoke()
                self.pencere.update()
                self.assertEqual(gorunen_kenar_sayisi(), sayi)
                self.assertEqual((gorunum["scrollregion"], gorunum.xview(), gorunum.yview()), (bolge, x, y))
                png = Path(dizin) / f"{dugme}.png"
                with patch("arayuz_graf_cizim.filedialog.asksaveasfilename", return_value=str(png)):
                    bilesen(alt, "graf_png_kaydet").invoke()
                with Image.open(png) as resim:
                    self.assertEqual(resim.info.get("Title"), f"{ML} · {baslik}")
        bilesen(alt, "graf_sadece_merkez").invoke()
        bilesen(alt, "graf_kenarlari").invoke()
        self.assertEqual(len(bilesen(alt, "graf_kenar_tablosu").get_children()), 1190)
        hatalar = []
        self.pencere.tk.createcommand("bgerror", hatalar.append)
        bilesen(alt, "graf_yakinlastir").invoke()
        alt.destroy()
        self.pencere.update()
        self.assertEqual(hatalar, [])

    def test_merkez_degistiginde_eski_tablo_ve_cizim_dugmesi_kapanir(self):
        tablo = self.incele(3, BTU)
        self.assertTrue(tablo.winfo_ismapped())
        yaz(self.b("graf_arama"), "Bursa")
        self.pencere.update()
        self.assertFalse(tablo.winfo_ismapped())
        self.assertTrue(self.b("alt_graf").instate(["disabled"]))
        yaz(self.b("graf_arama"), BTU)
        self.b("ara").invoke()
        self.pencere.update()
        tablo = self.b("graf_tablosu")
        self.assertTrue(tablo.winfo_ismapped())
        self.b("alan").set("Olmayan alan")
        self.pencere.update()
        self.assertFalse(tablo.winfo_ismapped())
        self.assertTrue(self.b("alt_graf").instate(["disabled"]))
