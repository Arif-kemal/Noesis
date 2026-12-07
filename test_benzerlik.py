"""python -m unittest -v test_benzerlik ile çalıştırılır."""
import json 
import unittest
from importlib.util import find_spec
from pathlib import Path
from random import Random
from tempfile import TemporaryDirectory

from akademisyen_alan import grafi_kur as kaynak_kur
from graph import Graph
from akademisyen_benzerlik import (
    baglantili_bilesenler, jaccard, grafi_kur, sorgu_4, sorgu_5, sorgu_8,
)
from performans import brute_force, inverted_index, performans_olc
from topluluk import topluluklari_bul
from veri import veri_oku


def kaynak_graf(alanlar):
    graf = Graph()
    for hoca, liste in alanlar.items():
        graf.dugum_ekle(hoca, "akademisyen")
        for alan in liste:
            graf.dugum_ekle(alan, "alan")
            graf.kenar_ekle(hoca, alan)
    return graf


def kenar_skorlari(graf):
    return {tuple(sorted((a, b))): w for a, b, w in graf.kenarlar()}


class BenzerlikTest(unittest.TestCase):
    def setUp(self):
        self.alanlar = {
            "A": {"ML", "NLP"},
            "B": {"ML", "NLP", "CV"},
            "C": {"CV"},
            "D": set(),
        }
        self.kaynak = kaynak_graf(self.alanlar)
        self.graf = grafi_kur(self.kaynak)

    def test_jaccard(self):
        self.assertEqual(jaccard([], []), 0)
        self.assertEqual(jaccard([], ["ML"]), 0)
        self.assertEqual(jaccard(["ML", "ML"], ["ML"]), 1)
        self.assertEqual(jaccard(["ML"], ["CV"]), 0)
        self.assertAlmostEqual(jaccard(self.alanlar["A"], self.alanlar["B"]), 2/3)
        for a in self.alanlar.values():
            for b in self.alanlar.values():
                skor = jaccard(a, b)
                self.assertEqual(skor, jaccard(b, a))
                self.assertLessEqual(0, skor)
                self.assertLessEqual(skor, 1)

    def test_graf(self):
        self.assertEqual(len(self.graf), 4)
        self.assertEqual(self.graf.kenar_sayisi(), 2)
        self.assertAlmostEqual(self.graf.agirlik("A", "B"), 2/3)
        self.assertEqual(self.graf.agirlik("A", "B"), self.graf.agirlik("B", "A"))
        self.assertEqual(self.graf.derece("D"), 0)
        self.assertEqual(self.graf.agirlik("A", "C"), 0)
        self.assertFalse(any(a == b for a, b, _ in self.graf.kenarlar()))
        self.assertEqual(len(list(self.graf.kenarlar())), len(kenar_skorlari(self.graf)))

    def test_ayni_adli_akademisyen_ve_alan(self):
        kayitlar = {
            "Robotics": {"profil_alanlari": ["Robotics"]},
            "B": {"profil_alanlari": ["Robotics", "Robotics"]},
            "C": {},
        }
        with TemporaryDirectory() as dizin:
            yol = Path(dizin) / "veri.json"
            yol.write_text(json.dumps(kayitlar), encoding="utf-8")
            kaynak = kaynak_kur(yol, tur_anahtarlari=True)
        self.assertIn(("akademisyen", "Robotics"), kaynak)
        self.assertIn(("alan", "Robotics"), kaynak)
        graf = grafi_kur(kaynak)
        self.assertEqual(sorgu_5(graf, "Robotics"), [("B", 1.0)])
        self.assertEqual(sorgu_4(graf), (2, 2))

    def test_sorgu_4(self):
        self.assertEqual(sorgu_4(self.graf), (2, 3))
        self.assertEqual(sorgu_4(Graph()), (0, 0))
        self.assertEqual(sorgu_4(grafi_kur(kaynak_graf({"A": []}))), (1, 1))
        alanlar = {"A": ["X"], "B": ["X"], "C": ["X"], "D": ["Y"], "E": ["Y"]}
        graf = grafi_kur(kaynak_graf(alanlar))
        gruplar = baglantili_bilesenler(graf)
        self.assertEqual(gruplar, [["A", "B", "C"], ["D", "E"]])
        self.assertEqual(sum(map(len, gruplar)), len(graf))
        self.assertEqual(len({ad for grup in gruplar for ad in grup}), len(graf))
        self.assertEqual(sorgu_4(grafi_kur(kaynak_graf(dict.fromkeys("ABC", ["X"])))), (1, 3))

    def test_sorgu_5(self):
        self.assertEqual(sorgu_5(self.graf, "B"), [("A", 2/3), ("C", 1/3)])
        self.assertEqual(sorgu_5(self.graf, "D"), [])
        for ad in ("Yok", " ", "", None):
            with self.assertRaises(ValueError):
                sorgu_5(self.graf, ad)
        graf = grafi_kur(kaynak_graf(dict.fromkeys("HGFEDCBA", ["X"])))
        self.assertEqual(sorgu_5(graf, "  A  "), [(ad, 1.0) for ad in "BCDEF"])
        self.graf.kenar_ekle("A", "D", 0)
        self.assertEqual(sorgu_5(self.graf, "A"), [("B", 2/3)])

    def test_sorgu_8(self):
        veri = {a: {"universite": u} for a, u in zip("ABCD", ("U1", "U2", "U2", "U3"))}
        self.assertEqual(sorgu_8(self.graf, veri), [("A", "B", 2/3)])
        self.assertEqual(sorgu_8(self.graf, {}), [])

    def test_sorgu_8_yazim_ve_esit_skor(self):
        graf = grafi_kur(kaynak_graf(dict.fromkeys("EDCBA", ["X"])))
        veri = {
            "A": {"universite": "  Teknik  Ünİversİtesİ "},
            "B": {"universite": "teknik üniversitesi"},
            "C": {"universite": "Ü2"},
            "D": {"universite": None},
        }
        self.assertEqual(sorgu_8(graf, veri), [("A", "C", 1), ("B", "C", 1)])

    def test_yontemler(self):
        beklenen = {("A", "B"): 2/3, ("B", "C"): 1/3}
        self.assertEqual(brute_force(self.alanlar), beklenen)
        self.assertEqual(inverted_index(self.alanlar), beklenen)
        sonuc = performans_olc(self.kaynak, tekrar=2)
        self.assertEqual(sonuc["tum_ciftler"], 6)
        self.assertEqual(sonuc["ortak_alanli_ciftler"], 2)
        self.assertEqual(sonuc["indeks_cift_ziyaretleri"], 3)
        with self.assertRaises(ValueError):
            performans_olc(self.kaynak, tekrar=0)

    def test_tekrarli_ve_rastgele_alanlar(self):
        rng = Random(314)
        for n in range(12):
            alanlar = {str(i): rng.choices("XYZUVW", k=rng.randrange(10)) for i in range(n)}
            beklenen = brute_force(alanlar)
            graf = grafi_kur(kaynak_graf(alanlar))
            self.assertEqual(inverted_index(alanlar), beklenen)
            self.assertEqual(kenar_skorlari(graf), beklenen)
            self.assertEqual(len(graf), n)

    def test_gercek_veri(self):
        yol = Path(__file__).with_name("akademisyenler.json")
        veri = veri_oku(yol)
        csv_yolu = yol.with_suffix(".csv")
        self.assertEqual(veri, veri_oku(csv_yolu))
        kaynak = kaynak_kur(yol, tur_anahtarlari=True)
        graf = grafi_kur(kaynak)
        csv_graf = grafi_kur(kaynak_kur(csv_yolu, tur_anahtarlari=True))
        eski_kaynak = kaynak_kur(yol)
        self.assertIn("Machine Learning", eski_kaynak.dugumler("alan"))
        self.assertIn("Turgay Tugay Bilgin", eski_kaynak.komsular("Machine Learning"))
        self.assertEqual(set(graf.dugumler()), set(veri))
        self.assertEqual(sorgu_4(graf), sorgu_4(csv_graf))
        self.assertEqual(sorgu_8(graf, veri), sorgu_8(csv_graf, veri))
        for ad in veri:
            self.assertEqual(sorgu_5(graf, ad), sorgu_5(csv_graf, ad))
        alanlar = {ad: bilgi["alanlar"] for ad, bilgi in veri.items()}
        beklenen = brute_force(alanlar)
        self.assertEqual(beklenen, inverted_index(alanlar))
        self.assertEqual(beklenen, kenar_skorlari(graf))
        self.assertEqual(beklenen, kenar_skorlari(csv_graf))
        self.assertEqual(beklenen, kenar_skorlari(grafi_kur(eski_kaynak)))

    @unittest.skipUnless(find_spec("networkx"), "Bonus için NetworkX gerekli")
    def test_topluluk(self):
        self.assertEqual(topluluklari_bul(Graph(), {}), [])
        izole_graf = grafi_kur(kaynak_graf({"A": [], "B": []}))
        self.assertEqual([g["uyeler"] for g in topluluklari_bul(izole_graf, {})], [["A"], ["B"]])
        veri = {
            "A": {"universite": "Ü1"}, "B": {"universite": "ü1"}, "C": {"universite": "Ü2"},
        }
        sonuc = topluluklari_bul(self.graf, veri)
        self.assertEqual(sonuc, [
            {"uyeler": ["A", "B", "C"], "universiteler": ["Ü1", "Ü2"], "universiteler_arasi": True},
            {"uyeler": ["D"], "universiteler": [], "universiteler_arasi": False},
        ])
        ters_graf = grafi_kur(kaynak_graf(dict(reversed(list(self.alanlar.items())))))
        self.assertEqual(sonuc, topluluklari_bul(ters_graf, veri))


if __name__ == "__main__":
    unittest.main()
