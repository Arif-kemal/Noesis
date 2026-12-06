"""python -m unittest -v test_benzerlik ile çalıştırılır."""
import unittest
from pathlib import Path

from graph import Graph
from akademisyen_benzerlik import (
    jaccard, grafi_kur, sorgu_4, sorgu_5, sorgu_8,
)
from performans import brute_force, inverted_index, performans_olc


class BenzerlikTest(unittest.TestCase):
    def setUp(self):
        self.alanlar = {
            "A": {"ML", "NLP"},
            "B": {"ML", "NLP", "CV"},
            "C": {"CV"},
            "D": set(),
        }
        self.kaynak = Graph()
        for hoca, alanlar in self.alanlar.items():
            self.kaynak.dugum_ekle(hoca, "akademisyen")
            for alan in alanlar:
                self.kaynak.dugum_ekle(alan, "alan")
                self.kaynak.kenar_ekle(hoca, alan)
        self.graf = grafi_kur(self.kaynak)

    def test_jaccard(self):
        self.assertEqual(jaccard([], []), 0)
        self.assertEqual(jaccard(["ML", "ML"], ["ML"]), 1)
        self.assertEqual(jaccard(["ML"], ["CV"]), 0)
        self.assertAlmostEqual(jaccard(self.alanlar["A"], self.alanlar["B"]), 2/3)

    def test_graf(self):
        self.assertEqual(len(self.graf), 4)
        self.assertEqual(self.graf.kenar_sayisi(), 2)
        self.assertAlmostEqual(self.graf.agirlik("A", "B"), 2/3)
        self.assertEqual(self.graf.agirlik("A", "B"), self.graf.agirlik("B", "A"))
        self.assertEqual(self.graf.derece("D"), 0)

    def test_sorgu_4(self):
        self.assertEqual(sorgu_4(self.graf), (2, 3))
        self.assertEqual(sorgu_4(Graph()), (0, 0))

    def test_sorgu_5(self):
        self.assertEqual(sorgu_5(self.graf, "B"), [("A", 2/3), ("C", 1/3)])
        self.assertEqual(sorgu_5(self.graf, "D"), [])
        with self.assertRaises(ValueError):
            sorgu_5(self.graf, "Yok")

    def test_sorgu_8(self):
        veri = {a: {"universite": u} for a, u in zip("ABCD", ("U1", "U2", "U2", "U3"))}
        self.assertEqual(sorgu_8(self.graf, veri), [("A", "B", 2/3)])
        self.assertEqual(sorgu_8(self.graf, {}), [])

    def test_yontemler(self):
        beklenen = {("A", "B"): 2/3, ("B", "C"): 1/3}
        self.assertEqual(brute_force(self.alanlar), beklenen)
        self.assertEqual(inverted_index(self.alanlar), beklenen)
        sonuc = performans_olc(self.kaynak, tekrar=2)
        self.assertEqual(sonuc["tum_ciftler"], 6)
        self.assertEqual(sonuc["ortak_alanli_ciftler"], 2)

    def test_gercek_veri(self):
        from akademisyen_alan import grafi_kur as kaynak_kur
        from veri import veri_oku
        yol = Path(__file__).with_name("akademisyenler.json")
        veri = veri_oku(yol)
        kaynak = kaynak_kur(yol)
        graf = grafi_kur(kaynak)
        self.assertEqual(len(graf), len(veri))
        alanlar = {ad: bilgi["alanlar"] for ad, bilgi in veri.items()}
        beklenen = brute_force(alanlar)
        self.assertEqual(beklenen, inverted_index(alanlar))
        gercek = {tuple(sorted((a, b))): w for a, b, w in graf.kenarlar()}
        self.assertEqual(beklenen, gercek)


if __name__ == "__main__":
    unittest.main()
