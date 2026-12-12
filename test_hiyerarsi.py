import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

from hiyerarsi import alan_envanteri,hiyerarsi_kur,hiyerarsi_oku
from veri import veri_oku

_KOK=Path(__file__).resolve().parent

class HiyerarsiTesti(unittest.TestCase):
    def dosya_yaz(self,icerik):
        dizin=self.enterContext(TemporaryDirectory())
        yol=Path(dizin)/"hiyerarsi.json"
        yol.write_text(icerik,encoding="utf-8")
        return yol

    def test_gecerli_utf8_json_yukleme(self):
        yol=self.dosya_yaz('{"Öğrenme":["Örneklerle Öğrenme"]}')
        graf=hiyerarsi_oku(yol,alanlar=["Öğrenme","Örneklerle Öğrenme"])
        self.assertEqual(graf.alt_alanlar("Öğrenme"),("Örneklerle Öğrenme",))
        self.assertFalse(graf.dongu_var_mi())

    def test_ustten_alta_dogrudan_baglanti(self):
        graf=hiyerarsi_kur({"A":["B"],"B":["C"]})
        self.assertEqual(graf.alt_alanlar("A"),("B",))
        self.assertEqual(graf.tum_alt_alanlar("A"),("B","C"))

    def test_alttan_uste_dogrudan_baglanti(self):
        graf=hiyerarsi_kur({"A":["B"],"B":["C"]})
        self.assertEqual(graf.ust_alanlar("C"),("B",))
        self.assertEqual(graf.tum_ust_alanlar("C"),("B","A"))

    def test_birden_fazla_ust_alan(self):
        graf=hiyerarsi_kur({"Deep Learning":["Deep Reinforcement Learning"],
                            "Reinforcement Learning":["Deep Reinforcement Learning"]})
        self.assertEqual(graf.ust_alanlar("Deep Reinforcement Learning"),
                         ("Deep Learning","Reinforcement Learning"))

    def test_birden_fazla_alt_alan(self):
        graf=hiyerarsi_kur({"A":["D","C","B"]})
        self.assertEqual(graf.alt_alanlar("A"),("B","C","D"))

    def test_birden_fazla_yolda_ortak_dugum_bir_kez_gezilir(self):
        graf=hiyerarsi_kur({"A":["B","C"],"B":["D"],"C":["D"],"D":["E"]})
        self.assertEqual(graf.tum_alt_alanlar("A"),("B","C","D","E"))
        self.assertEqual(graf.tum_ust_alanlar("D"),("B","C","A"))

    def test_en_kisa_yol_ve_en_uzun_derinlik_farklidir(self):
        graf=hiyerarsi_kur({"A":["B","E"],"B":["C"],"C":["D"],"E":["D"]})
        self.assertEqual(graf.alan_uzakligi("A","D"),2)
        self.assertEqual(graf.alan_uzakligi("D","A",yon="ust"),2)
        self.assertEqual(graf.maksimum_derinlik(),3)

    def test_ayni_bilinen_alanin_uzakligi_sifirdir(self):
        graf=hiyerarsi_kur({"Machine Learning":["Deep Learning"]})
        self.assertEqual(graf.alan_uzakligi("ML","Machine Learning"),0)
        self.assertEqual(graf.alan_uzakligi("DEEP LEARNING","Deep Learning",yon="ust"),0)

    def test_farkli_bilesenler_arasinda_yol_yoktur(self):
        graf=hiyerarsi_kur({"A":["B"],"X":["Y"]})
        self.assertIsNone(graf.alan_uzakligi("A","Y"))
        self.assertIsNone(graf.alan_uzakligi("A","Y",yon="ust"))

    def test_envanterden_yalitilmis_dugum_eklenir(self):
        graf=hiyerarsi_kur({"A":["B"]},alanlar=["A","B","C"])
        self.assertEqual(graf.alanlar(),("A","B","C"))
        self.assertEqual(graf.alt_alanlar("C"),())
        self.assertEqual(graf.ust_alanlar("C"),())
        self.assertEqual(graf.alan_uzakligi("C","C"),0)

    def test_kardes_alanlar_birbirine_yonlu_olarak_bagli_degil(self):
        graf=hiyerarsi_kur({"Machine Learning":["Deep Learning","Reinforcement Learning"]})
        for yon in ("ust","alt"):
            self.assertIsNone(graf.alan_uzakligi("Deep Learning","Reinforcement Learning",yon=yon))

    def test_yonler_bagimsizdir_ve_yanlis_yon_reddedilir(self):
        graf=hiyerarsi_kur({"A":["B"],"B":["C"]})
        self.assertIsNone(graf.alan_uzakligi("C","A"))
        self.assertIsNone(graf.alan_uzakligi("A","C",yon="ust"))
        self.assertEqual(graf.alan_uzakligi("C","A",yon="ust"),2)
        with self.assertRaisesRegex(ValueError,"Arama yönü|arama yönü"):
            graf.alan_uzakligi("A","B",yon="yönsüz")

    def test_bilinmeyen_alan_uzaklik_ve_komsuluk_dondurmez(self):
        graf=hiyerarsi_kur({"A":["B"]})
        self.assertIsNone(graf.alan_uzakligi("A","X"))
        self.assertIsNone(graf.alan_uzakligi("X","X"))
        self.assertEqual(graf.alt_alanlar("X"),())
        self.assertEqual(graf.ust_alanlar("X"),())
        self.assertEqual(graf.tum_ust_alanlar("X"),())

    def test_bos_hiyerarsi_ve_yalniz_envanter(self):
        yol=self.dosya_yaz("{}")
        bos=hiyerarsi_oku(yol,alanlar=[])
        self.assertEqual(bos.alanlar(),())
        self.assertEqual(bos.maksimum_derinlik(),0)
        self.assertFalse(bos.dongu_var_mi())
        graf=hiyerarsi_oku(yol,alanlar=["Machine Learning"])
        self.assertEqual(graf.alanlar(),("Machine Learning",))
        self.assertEqual(graf.maksimum_derinlik(),0)

    def test_iki_dugumlu_dongu_raporlanir(self):
        with self.assertRaisesRegex(ValueError,r"döngü.*A → B → A"):
            hiyerarsi_kur({"A":["B"],"B":["A"]})

    def test_dolayli_dongude_yalniz_dongu_yolu_raporlanir(self):
        with self.assertRaisesRegex(ValueError,r"döngü.*A → B → C → A$"):
            hiyerarsi_kur({"A":["B"],"B":["C"],"C":["A","Son Alan"]})

    def test_kendine_baglanti_reddedilir(self):
        for cocuk in ("Machine Learning","ML"):
            with self.subTest(cocuk=cocuk),self.assertRaisesRegex(ValueError,"kendisine bağlanamaz"):
                hiyerarsi_kur({"Machine Learning":[cocuk]})

    def test_yinelenen_kenar_reddedilir(self):
        with self.assertRaisesRegex(ValueError,"Yinelenen alan bağlantısı"):
            hiyerarsi_kur({"A":["B","B"]})

    def test_yinelenen_json_anahtari_reddedilir(self):
        yol=self.dosya_yaz('{"A":["B"],"A":["C"]}')
        with self.assertRaisesRegex(ValueError,"yinelenen"):
            hiyerarsi_oku(yol,alanlar=["A","B","C"])

    def test_gecersiz_json_sozdizimi_ve_kok_yapisi(self):
        for icerik,mesaj in (("{","Geçersiz hiyerarşi JSON"),("[]","nesne olmalı"),("null","nesne olmalı")):
            with self.subTest(icerik=icerik):
                yol=self.dosya_yaz(icerik)
                with self.assertRaisesRegex(ValueError,mesaj):
                    hiyerarsi_oku(yol,alanlar=[])

    def test_gecersiz_ebeveyn_cocuk_ve_liste_tipleri(self):
        for iliski in ({1:["A"]},{"A":[1]},{"A":[None]},{"A":["   "]},{" ":["A"]},
                       {"A":"B"},{"A":{"B":[]}}):
            with self.subTest(iliski=iliski),self.assertRaisesRegex(ValueError,"metin olmalı|liste olmalı"):
                hiyerarsi_kur(iliski)

    def test_mevcut_es_adlar_ve_ozgun_yazim(self):
        graf=hiyerarsi_kur({"ML":["time-series analysis"],"High-Performance Computing":["Paralel"]},
                            alanlar=["Machine Learning","Time Series Analysis","High Performance Computing","Paralel"])
        self.assertEqual(graf.alt_alanlar("  ml  "),("Time Series Analysis",))
        self.assertEqual(graf.ust_alanlar("TIME SERIES ANALYSIS"),("Machine Learning",))
        self.assertEqual(graf.alt_alanlar("high-performance computing"),("Paralel",))
        self.assertEqual(graf.yapisal_alanlar,frozenset())

    def test_normalizasyon_cakismalari_reddedilir(self):
        for iliski in ({"ML":["A"],"Machine Learning":["B"]},{"A":["B"," b "]},{"A":["TIME SERIES ANALYSIS","Time-Series Analysis"]}):
            with self.subTest(iliski=iliski),self.assertRaisesRegex(ValueError,"Normalizasyon çakışması"):
                hiyerarsi_kur(iliski)
        with self.assertRaisesRegex(ValueError,"Normalizasyon çakışması"):
            hiyerarsi_kur({},alanlar=["Machine Learning","ML"])

    def test_yapisal_alan_ust_alan_olmali_ve_ayri_kalir(self):
        graf=hiyerarsi_kur({"Algorithms":["Graph Algorithms"]},alanlar=["Graph Algorithms"])
        self.assertEqual(graf.ozgun_alanlar,{"Graph Algorithms"})
        self.assertEqual(graf.yapisal_alanlar,{"Algorithms"})
        with self.assertRaisesRegex(ValueError,"yapısal üst alan"):
            hiyerarsi_kur({"Graph Algorithms":["Bilinmeyen Etiket"]},alanlar=["Graph Algorithms"])

    def test_farkli_calisma_dizininden_varsayilan_dosyalar_yuklenir(self):
        dizin=self.enterContext(TemporaryDirectory())
        sonuc=subprocess.run([sys.executable,"-c","from hiyerarsi import hiyerarsi_oku; print(len(hiyerarsi_oku().ozgun_alanlar))"],
                             cwd=dizin,env={**os.environ,"PYTHONPATH":str(_KOK)},capture_output=True,text=True,
                             timeout=8,check=True)
        self.assertEqual(sonuc.stdout.strip(),str(len(alan_envanteri())))

    def test_ekleme_sirasi_sonuclari_degistirmez(self):
        ilk=hiyerarsi_kur({"Z":["C","B"],"C":["F"],"B":["D"],"F":["G"],"D":["G"]})
        ikinci=hiyerarsi_kur({"D":["G"],"F":["G"],"Z":["B","C"],"B":["D"],"C":["F"]})
        self.assertEqual(ilk.alanlar(),ikinci.alanlar())
        self.assertEqual(ilk.tum_alt_alanlar("Z"),ikinci.tum_alt_alanlar("Z"))
        self.assertEqual(ilk.tum_ust_alanlar("G"),ikinci.tum_ust_alanlar("G"))
        self.assertEqual(ilk.alan_uzakligi("Z","G"),ikinci.alan_uzakligi("Z","G"))

class GercekHiyerarsiTesti(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.dosyalar=[_KOK/"akademisyenler.json",_KOK/"akademisyenler.csv"]
        cls.ozetler=[hashlib.sha256(yol.read_bytes()).digest() for yol in cls.dosyalar]
        cls.envanter=alan_envanteri()
        cls.graf=hiyerarsi_oku()

    def test_dosyanin_bicimi_ve_gercek_hiyerarsi(self):
        ham=(_KOK/"alan_hiyerarsisi.json").read_text(encoding="utf-8")
        iliski=json.loads(ham)
        self.assertEqual(ham,json.dumps(iliski,ensure_ascii=False,indent=2)+"\n")
        self.assertEqual(list(iliski),sorted(iliski,key=str.casefold))
        for ust,cocuklar in iliski.items():
            self.assertEqual(cocuklar,sorted(set(cocuklar),key=str.casefold))
            for cocuk in cocuklar:
                self.assertFalse(set(cocuklar)&set(self.graf.tum_alt_alanlar(cocuk)),ust)
        self.assertFalse(self.graf.dongu_var_mi())
        self.assertEqual(self.graf.yapisal_alanlar,{"Algorithms","Control Theory","Mathematical Optimization","Wireless Networks"})
        self.assertEqual(self.graf.alan_uzakligi("Artificial Intelligence","Deep Reinforcement Learning"),3)
        self.assertEqual(self.graf.ust_alanlar("Parallel Graph Algorithms"),("Graph Algorithms","Parallel Algorithms"))
        self.assertEqual(self.graf.alt_alanlar("Scala"),())
        self.assertEqual(self.graf.ust_alanlar("Scala"),())

    def test_ozgun_alanlar_kayitlar_ve_veri_dosyalari_korunur(self):
        kayitlar=veri_oku(self.dosyalar[0])
        self.assertEqual(len(kayitlar),202)
        self.assertEqual(len({kayit["universite"] for kayit in kayitlar.values()}),43)
        self.assertEqual(len(self.envanter),831)
        self.assertEqual(self.graf.ozgun_alanlar,set(self.envanter))
        self.assertEqual(self.envanter["Machine Learning"],sum("Machine Learning" in r["alanlar"] for r in kayitlar.values()))
        self.assertEqual(set(self.graf.alanlar()),self.graf.ozgun_alanlar|self.graf.yapisal_alanlar)
        self.assertEqual([hashlib.sha256(yol.read_bytes()).digest() for yol in self.dosyalar],self.ozetler)

    def test_gozden_gecirilen_iliski_ve_uzakliklar(self):
        for ust,alt in (
            ("Network Analysis","Social Network Analysis"),
            ("Computer Vision","Human Action Recognition"),
            ("Graph Representation Learning","Graph Neural Networks"),
        ):
            with self.subTest(ust=ust,alt=alt):
                self.assertEqual(self.graf.alan_uzakligi(ust,alt),1)
                self.assertEqual(self.graf.alan_uzakligi(alt,ust,yon="ust"),1)
        self.assertEqual(self.graf.ust_alanlar("Graph Neural Networks"),
                         ("Graph Representation Learning","Neural Network Architectures"))
        self.assertEqual(self.graf.alan_uzakligi("Machine Learning","Graph Neural Networks"),3)
        for ust,alt in (
            ("Computer Vision","Human Activity Recognition"),
            ("Artificial Intelligence","Constraint Satisfaction"),
            ("Data Mining","Social Network Analysis"),
        ):
            self.assertIsNone(self.graf.alan_uzakligi(ust,alt))
