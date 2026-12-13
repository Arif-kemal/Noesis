"""kişi 4 sorumluluğu entegrasyon ve doğruluk testleri

dört grafın kenar ağırlıklarını ve json ile csv sonuçlarının aynı olup olmadığını kontrol eder
on sorguyu alt graf çizimini komut satırını ve tkinter arayüzünü test eder"""

import io
import json
import tkinter as tk
import unittest
from collections import Counter
from contextlib import redirect_stdout
from itertools import combinations
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import akademisyen_alan as aa
import arayuz
import entegrasyon as e
import menu
from alt_graf import alt_graf_ciz
from graph import Graph
from models import Akademisyen, Universite
from universite_alan import sorgu_6, sorgu_7, sorgu_9


DIZIN = Path(__file__).resolve().parent
JSON = DIZIN / "akademisyenler.json"
CSV = DIZIN / "akademisyenler.csv"
BTU = "Bursa Teknik Üniversitesi"
ML = "Machine Learning"
HOCA = "Haydar Özkan"
HEDEF = "Kubilay Demir"


def bilesen(pencere, ad):
    for cocuk in pencere.winfo_children():
        if cocuk.winfo_name() == ad:
            return cocuk
        alt = bilesen(cocuk, ad)
        if alt is not None:
            return alt
    return None


def yaz(giris, metin):
    giris.delete(0, "end")
    giris.insert(0, metin)


def sec(kutu, sira):
    kutu.current(sira)
    kutu.event_generate("<<ComboboxSelected>>")


class EntegrasyonTesti(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with patch.object(e, "veri_raporlu_oku", wraps=e.veri_raporlu_oku) as oku:
            cls.oturum = e.oturumu_yukle(JSON)
            oku.assert_called_once_with(JSON)
        cls.graflar = cls.oturum["graflar"]
        cls.veri = cls.oturum["veri"]
        cls.az_komsulu = min(
            (ad for ad in cls.graflar[1].dugumler() if cls.graflar[1].derece(ad) > 1),
            key=cls.graflar[1].derece,
        )

    def test_dort_graf_ve_agirliklar(self):
        kaynak, benzerlik, alanlar, kurumlar = self.graflar
        self.assertTrue(all(isinstance(graf, Graph) for graf in self.graflar))
        self.assertEqual([graf.dugum_sayisi() for graf in self.graflar], [1033, 202, 831, 874])
        kurum_nesnesi = self.oturum["universiteler"][BTU]
        self.assertIsInstance(kurum_nesnesi, Universite)
        self.assertIsInstance(kurum_nesnesi.akademisyenler[0], Akademisyen)
        self.assertEqual(len(kurumlar.dugumler("universite")), 43)

        beklenen_kurumlar = Counter()
        beklenen_alanlar = Counter()
        beklenen_kaynak = {}
        for ad, bilgi in self.veri.items():
            for alan in bilgi["alanlar"]:
                beklenen_kurumlar[frozenset((("universite", bilgi["universite"]), ("alan", alan)))] += 1
                beklenen_kaynak[frozenset((("akademisyen", ad), ("alan", alan)))] = 1
            for a, b in combinations(bilgi["alanlar"], 2):
                beklenen_alanlar[frozenset((a, b))] += 1
        beklenen_benzerlik = {}
        for a, b in combinations(self.veri, 2):
            alan_a, alan_b = self.veri[a]["alanlar"], self.veri[b]["alanlar"]
            ortak = len(alan_a & alan_b)
            if ortak:
                beklenen_benzerlik[frozenset((a, b))] = ortak / len(alan_a | alan_b)
        for graf, beklenen in zip(self.graflar, (
            beklenen_kaynak, beklenen_benzerlik, beklenen_alanlar, beklenen_kurumlar,
        )):
            with self.subTest(graf=graf.ad):
                self.assertEqual({frozenset((a, b)): w for a, b, w in graf.kenarlar()}, beklenen)
                for a, b, w in graf.kenarlar():
                    self.assertEqual(graf.agirlik(b, a), w)

    def test_csv_json_ve_yasirin_dugum_uyumu(self):
        csv = e.oturumu_yukle(CSV)
        self.assertEqual(csv["veri"], self.veri)
        for g1, g2 in zip(self.graflar, csv["graflar"]):
            self.assertEqual(set(g1.dugumler()), set(g2.dugumler()))
            self.assertEqual({frozenset((a, b)): w for a, b, w in g1.kenarlar()},
                             {frozenset((a, b)): w for a, b, w in g2.kenarlar()})
        duz = aa.veriden_graf_kur(self.veri)
        for fonksiyon, args in ((aa.alandaki_hocalar, (ML,)), (aa.hocanin_alanlari, (HOCA,)),
                                (aa.en_kisa_yol, (HOCA, HEDEF)), (aa.en_kalabalik_alanlar, ())):
            self.assertEqual(fonksiyon(duz, *args), fonksiyon(self.graflar[0], *args))

    def test_universite_sorgulari(self):
        graf = self.graflar[3]
        kurum_alanlari = {}
        for kayit in self.veri.values():
            kurum = kayit["universite"]
            kurum_alanlari.setdefault(kurum, Counter()).update(kayit["alanlar"])
        beklenen_6 = {}
        for kurum, alanlar in kurum_alanlari.items():
            satirlar = sorted(alanlar.items())
            satirlar.sort(key=ikinci_deger, reverse=True)
            beklenen_6[kurum] = satirlar[:5]
        self.assertEqual(sorgu_6(graf), beklenen_6)
        self.assertEqual(sorgu_6(graf)[BTU][0], (ML, 4))
        sonuclar = sorgu_7(graf)
        self.assertEqual(len(sonuclar), 903)
        self.assertEqual(len({(a, b) for a, b, _ in sonuclar if a < b}), 903)
        for a, b, skor in sonuclar:
            alan_a, alan_b = set(kurum_alanlari[a]), set(kurum_alanlari[b])
            self.assertAlmostEqual(skor, len(alan_a & alan_b) / len(alan_a | alan_b))
        self.assertEqual(sonuclar[0][:2], ("Shanghai Jiao Tong University", "University of Science and Technology of China"))
        alan_kurumlari = {}
        for kurum, alanlar in kurum_alanlari.items():
            for alan in alanlar:
                alan_kurumlari.setdefault(alan, []).append(kurum)
        beklenen_9 = [(alan, len(adlar), sorted(adlar)) for alan, adlar in sorted(alan_kurumlari.items())
                     if len(adlar) in (1, 2)]
        self.assertEqual(sorgu_9(graf), beklenen_9)
        self.assertEqual(sorgu_6(Graph()), {})
        self.assertEqual(sorgu_7(Graph()), [])
        self.assertEqual(sorgu_9(Graph()), [])
        bos_kumeler = Graph()
        bos_kumeler.dugum_ekle(("universite", "A"), "universite")
        bos_kumeler.dugum_ekle(("universite", "B"), "universite")
        self.assertEqual(sorgu_7(bos_kumeler), [("A", "B", 0.0)])

    def test_dort_alt_graf(self):
        for graf, tur, ad in zip(self.graflar,
                                  ("akademisyen", "akademisyen", "alan", "universite"),
                                  (HOCA, self.az_komsulu, "Biosensors", BTU)):
            with self.subTest(graf=graf.ad):
                merkez = e.dugumu_bul(graf, tur, ad)
                figur = alt_graf_ciz(graf, merkez)
                self.assertIn(f"{graf.derece(merkez)} doğrudan komşu", figur.axes[0].get_title())
                with io.BytesIO() as tampon:
                    figur.savefig(tampon, format="png", dpi=60)
                    self.assertTrue(tampon.getvalue().startswith(b"\x89PNG"))

    def test_cli_on_sorgu_ve_hatalar(self):
        girdiler = [
            "abc", "1", "1", ML, "1", "2", HOCA, "1", "3", BTU,
            "2", HOCA, HEDEF, "3", "1", "3", "4", "5", HOCA,
            "6", BTU, "7", "", "8", "", "9", "", "10", "1", ML, BTU, "0",
        ]
        metin = self.cli(girdiler)
        self.assertIn("Geçersiz seçim", metin)
        self.assertIn("Haydar Özkan\n", metin)
        self.assertIn("Biomedical Technologies", metin)
        for parca in SORGU_ORNEKLERI.values():
            self.assertIn(parca, metin)
        self.assertIn("Erdem Yavuz · Bursa Teknik Üniversitesi · skor 0.2000 · ortak alanlar: Machine Learning", metin)
        with TemporaryDirectory() as dizin:
            yol = Path(dizin) / "yok.json"
            self.assertIn("Veri dosyası bulunamadı", self.cli([], yol, 1))
            yol.write_text("{", encoding="utf-8")
            self.assertIn("Veri dosyası okunamadı", self.cli([], yol, 1))

    def test_eksik_kayit_raporu_ve_bos_sonuc(self):
        with TemporaryDirectory() as dizin:
            yol = Path(dizin) / "eksik.json"
            yol.write_text(json.dumps({"Ayşe": {}}), encoding="utf-8")
            metin = self.cli(["1", "3", "", "10", "1", "Olmayan alan", "", "0"], yol)
        self.assertEqual(metin.count("Eksik veri"), 1)
        self.assertIn("üniversite: 1", metin)
        self.assertIn("çalışma alanı: 1", metin)
        self.assertIn("Üniversite adı boş olamaz", metin)
        self.assertIn("Eşleşen danışman bulunamadı", metin)

    def cli(self, girdiler, yol=JSON, kod=0):
        ekran = io.StringIO()
        with patch("builtins.input", side_effect=girdiler), redirect_stdout(ekran):
            self.assertEqual(menu.menuyu_calistir(yol), kod)
        return ekran.getvalue()

    def test_gercek_tk_on_sorgu_arama_ve_alt_graf(self):
        try:
            pencere = tk.Tk()
        except tk.TclError as hata:
            self.skipTest(f"Tk penceresi açılamadı: {hata}")
        try:
            arayuz.arayuzu_kur(pencere, CSV)
            pencere.update()
            self.assertTrue(pencere.winfo_ismapped())
            bilesen(pencere, "nav_sorgular").invoke()
            pencere.update()
            sorgu = bilesen(pencere, "sorgu")
            self.assertTrue(sorgu.winfo_ismapped())
            mesaj = bilesen(pencere, "graf_mesaji")
            self.assertEqual(len(sorgu["values"]), 10)
            girdiler = {1: (HOCA, ""), 2: (HOCA, HEDEF), 3: ("3", ""),
                        5: (HOCA, ""), 6: (BTU, ""), 10: (ML, BTU)}
            tablo_ornekleri = {
                1: (("Biomedical Technologies",),),
                2: ((HOCA, "0"), ("Image Processing", "1"), (HEDEF, "2")),
                3: (("Cem Ersoy", "11"),),
                4: (("En büyük bileşendeki akademisyenler", "202"),),
                5: (("Habil Kalkan", "0,2857"),),
                6: (("Machine Learning", "4"),),
                7: (("Shanghai Jiao Tong University / University of Science and Technology of China", "0,2292"),),
                8: (("Cem Ersoy / Ertan Onur", "0,5833"),),
                9: (("3D Generative Models", "1", "University College London"),),
                10: (("Erdem Yavuz", "0,2000", "%20", BTU, ML),),
            }
            for no, beklenenler in tablo_ornekleri.items():
                with self.subTest(sorgu=no):
                    sec(sorgu, no - 1)
                    ad, ikinci = girdiler.get(no, ("", ""))
                    yaz(bilesen(pencere, "ad"), ad)
                    yaz(bilesen(pencere, "ikinci"), ikinci)
                    bilesen(pencere, "calistir").invoke()
                    tablo = bilesen(pencere, "sorgu_tablosu")
                    satirlar = [tuple(map(str, tablo.item(satir, "values")[1:])) for satir in tablo.get_children()]
                    for beklenen in beklenenler:
                        self.assertTrue(any(all(deger in satir for deger in beklenen) for satir in satirlar))
                    if no == 2:
                        self.assertEqual(satirlar, list(beklenenler))
                    if no == 10:
                        self.assertTrue(all(BTU in satir for satir in satirlar))

            bilesen(pencere, "nav_graflar").invoke()
            pencere.update()
            bilesen(pencere, "grafi_kesfet_0").invoke()
            pencere.update()
            self.assertTrue(bilesen(pencere, "ara").winfo_ismapped())
            for no, ad, sutun in ((0, HOCA, "Düğüm türü"), (1, self.az_komsulu, "Jaccard"),
                                  (2, ML, "Akademisyen sayısı"), (3, BTU, "Akademisyen sayısı")):
                sec(bilesen(pencere, "graf"), no)
                yaz(bilesen(pencere, "graf_arama"), ad)
                bilesen(pencere, "ara").invoke()
                tablo = bilesen(pencere, "graf_tablosu")
                self.assertIn(sutun, [tablo.heading(kolon)["text"].removesuffix(" ↓") for kolon in tablo["columns"]])
                self.assertTrue(tablo.get_children())
                if no == 3:
                    self.assertIn("38 doğrudan bağlantı", mesaj["text"])
                bilesen(pencere, "alt_graf").invoke()
                pencere.update()
                alt = next(w for w in pencere.winfo_children() if isinstance(w, tk.Toplevel))
                self.assertTrue(alt.winfo_ismapped())
                self.assertIn(ad, alt.title())
                if no == 2:
                    gorunum = bilesen(alt, "graf_gorunumu")
                    self.assertIsNotNone(gorunum)
                    cizim = next(w for w in gorunum.winfo_children() if isinstance(w, tk.Canvas))
                    self.assertGreater(cizim.winfo_height(), gorunum.winfo_height())
                    baslangic = gorunum.yview()
                    gorunum.yview_moveto(1)
                    self.assertNotEqual(gorunum.yview(), baslangic)
                    self.assertAlmostEqual(gorunum.yview()[1], 1.0)
                alt.destroy()
            alan = bilesen(pencere, "alan")
            alan.current(list(alan["values"]).index(ML))
            yaz(bilesen(pencere, "graf_arama"), "Cambridge")
            bilesen(pencere, "ara").invoke()
            self.assertIn("University of Cambridge", mesaj["text"])
            yaz(bilesen(pencere, "graf_arama"), "Olmayan")
            bilesen(pencere, "ara").invoke()
            self.assertIn("Eşleşen düğüm bulunamadı", mesaj["text"])
            bilesen(pencere, "cikis").invoke()
            with self.assertRaises(tk.TclError):
                pencere.winfo_exists()
        finally:
            try:
                pencere.destroy()
            except tk.TclError:
                pass

    def test_tk_veri_hatasi_ve_eksik_veri_uyarisi(self):
        with TemporaryDirectory() as dizin:
            yol = Path(dizin) / "eksik.json"
            for icerik, beklenen in ((None, "Veri dosyası bulunamadı"), ('{"Ayşe": {}}', "Eksik veri")):
                if icerik is not None:
                    yol.write_text(icerik, encoding="utf-8")
                try:
                    pencere = tk.Tk()
                except tk.TclError as hata:
                    self.skipTest(f"Tk penceresi açılamadı: {hata}")
                try:
                    arayuz.arayuzu_kur(pencere, yol)
                    self.assertIn(beklenen, bilesen(pencere, "ana_uyari")["text"])
                    self.assertEqual(bilesen(pencere, "calistir").instate(["disabled"]), icerik is None)
                    durum = bilesen(pencere, "veri_durumu")
                    self.assertEqual(durum["text"], "Veri yüklenemedi" if icerik is None else "Veri seti hazır")
                finally:
                    pencere.destroy()

    def test_tk_ana_sayfa_ve_gezinme(self):
        try:
            pencere = tk.Tk()
        except tk.TclError as hata:
            self.skipTest(f"Tk penceresi açılamadı: {hata}")
        try:
            with patch.object(arayuz, "oturumu_yukle", wraps=arayuz.oturumu_yukle) as yukle:
                arayuz.arayuzu_kur(pencere, JSON)
                pencere.update()
                self.assertEqual([bilesen(pencere, f"istatistik_{i}")["text"] for i in range(4)],
                                 ["202", "43", "831", "4"])
                self.assertEqual(bilesen(pencere, "veri_durumu")["text"], "Veri seti hazır")
                for sayfa, baslik in (("arama", "Akademik Arama"), ("graflar", "Graf Yapıları"),
                                      ("sorgular", "Akademik Sorgular"), ("benzerlik", "Benzerlik Sonuçları"),
                                      ("danisman", "Danışman Önerisi"), ("rehber", "Kullanım Rehberi"),
                                      ("ana", "Akademik araştırmaları keşfet")):
                    with self.subTest(sayfa=sayfa):
                        dugme = bilesen(pencere, f"nav_{sayfa}")
                        dugme.invoke()
                        self.assertEqual(dugme["fg"], "#ffa116")
                        self.assertEqual(bilesen(pencere, "sayfa_basligi")["text"], baslik)
                        if sayfa == "benzerlik":
                            self.assertTrue(bilesen(pencere, "sorgu").get().startswith("7."))
                        if sayfa == "danisman":
                            pencere.update()
                            self.assertTrue(bilesen(pencere, "danisman_bul").winfo_ismapped())
                pencere.geometry("740x500")
                pencere.update()
                cikis = bilesen(pencere, "cikis")
                self.assertTrue(cikis.winfo_ismapped())
                self.assertGreaterEqual(cikis.winfo_height(), cikis.winfo_reqheight())
                alan = bilesen(pencere, "sayfa_tuvali")
                alan.yview_moveto(1)
                self.assertGreater(alan.yview()[0], 0)
                self.assertAlmostEqual(alan.yview()[1], 1.0)
                bilesen(pencere, "hizli_arama").invoke()
                pencere.update()
                self.assertTrue(bilesen(pencere, "arama_calistir").winfo_ismapped())
                yukle.assert_called_once_with(JSON)
        finally:
            pencere.destroy()


def ikinci_deger(cift):
    return cift[1]


SORGU_ORNEKLERI = {
    1: "Biomedical Technologies",
    2: "Haydar Özkan → Image Processing → Kubilay Demir",
    3: "Cem Ersoy · derece 11",
    4: "En büyük bileşen: 202 akademisyen",
    5: "Habil Kalkan · skor 0.2857",
    6: "Machine Learning · 4 akademisyen",
    7: "Shanghai Jiao Tong University / University of Science and Technology of China",
    8: "Cem Ersoy / Ertan Onur · skor 0.5833",
    9: "3D Generative Models · 1 üniversite · University College London",
    10: "Erdem Yavuz · Bursa Teknik Üniversitesi · skor 0.2000",
}
