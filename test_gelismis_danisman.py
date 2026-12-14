import io
import json
import tkinter as tk
import unittest
from contextlib import redirect_stdout
from math import expm1,log
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import arayuz
import menu
from danisman import danisman_oner
from gelismis_danisman import gelismis_danisman_oner
from hiyerarsi import hiyerarsi_kur
from test_entegrasyon import bilesen,sec,yaz
from veri import _YILLAR,veri_oku

BTU="Bursa Teknik Üniversitesi"
ITU="İstanbul Teknik Üniversitesi"
ML="Machine Learning"
BOS_GRAF=hiyerarsi_kur({})

def kayit(alanlar,ortalama=None,kurum=BTU):
    return {"alanlar":set(alanlar),"universite":kurum,"uretkenlik":{"yillik_ortalama":ortalama}}

class GelismisDanismanTesti(unittest.TestCase):
    def test_tam_eslesme_yalitilmis_ve_hiyerarsi_disindaki_alanlarda_calisir(self):
        graf=hiyerarsi_kur({},alanlar=["Topic Modeling"])
        veri={"Ada":kayit(["Topic Modeling"]),"Bora":kayit(["Yeni Alan"])}
        for giris,ad,alan in (("topic modelling","Ada","Topic Modeling"),("Yeni Alan","Bora","Yeni Alan")):
            with self.subTest(giris=giris):
                sonuc=gelismis_danisman_oner(veri,[giris],hiyerarsi=graf)
                self.assertEqual(len(sonuc),1)
                self.assertEqual((sonuc[0][0],sonuc[0][3]),(ad,[alan]))
                self.assertAlmostEqual(sonuc[0][2],100)

    def test_alt_alan_agirliklari_ve_uzaklik_siniri(self):
        graf=hiyerarsi_kur(dict(zip("ABCDE",(["B"],["C"],["D"],["E"],["F"]))))
        veri={alan:kayit([alan]) for alan in "BCDEF"}
        sonuc=gelismis_danisman_oner(veri,["A"],hiyerarsi=graf)
        self.assertEqual([satir[0] for satir in sonuc],list("BCDE"))
        for satir,kapsama in zip(sonuc,(0.75,0.50,0.30,0.15)):
            self.assertAlmostEqual(satir[2],100*0.875*kapsama)

    def test_ust_alan_agirliklari_alt_alanlardan_farklidir(self):
        graf=hiyerarsi_kur({"A":["B"],"B":["C"],"C":["D"]})
        veri={alan:kayit([alan]) for alan in "ABC"}
        sonuc=gelismis_danisman_oner(veri,["D"],hiyerarsi=graf)
        self.assertEqual([satir[0] for satir in sonuc],["C","B"])
        for satir,kapsama in zip(sonuc,(0.40,0.20)):
            self.assertAlmostEqual(satir[2],100*0.875*kapsama)

    def test_coklu_yolda_en_kisa_uzaklik_ve_her_istek_icin_tek_eslesme(self):
        graf=hiyerarsi_kur({"A":["B","E"],"B":["C"],"C":["D"],"E":["D"]})
        veri={"Cok":kayit(["B","D","E"]),"Tek":kayit(["D"])}
        cok,tek=gelismis_danisman_oner(veri,["A"],hiyerarsi=graf)
        self.assertEqual(cok[3],["B"])
        self.assertAlmostEqual(cok[2],100*0.875*0.75)
        self.assertEqual(tek[3],["D"])
        self.assertAlmostEqual(tek[2],100*0.875*0.50)

    def test_kardes_ve_ilgisiz_alanlar_yuksek_yayin_bilgisiyle_onerilmez(self):
        graf=hiyerarsi_kur({"Üst":["A","B"]})
        veri={"Kardeş":kayit(["B"],1000),"İlgisiz":kayit(["X"],1000),"Üst":kayit(["Üst"])}
        sonuc=gelismis_danisman_oner(veri,["A"],hiyerarsi=graf)
        self.assertEqual([satir[0] for satir in sonuc],["Üst"])

    def test_idf_tum_veriden_ve_yalnizca_dogrudan_eslesmelerden_hesaplanir(self):
        graf=hiyerarsi_kur({"ML":["Deep Learning"]})
        veri={"Ada":kayit(["Topic Modeling","Topic Modelling"]),
              "Bora":kayit(["Topic Modeling","Deep Learning"],kurum=ITU),
              "Cem":kayit(["Topic Modeling","Machine Learning"],kurum=ITU),
              "Deniz":kayit(["Graph Algorithms"],kurum=ITU)}
        (sonuc,)=gelismis_danisman_oner(veri,["Topic Modeling","ML"],BTU,hiyerarsi=graf)
        konu_idf=1+log(5/4)
        ml_idf=1+log(5/2)
        kapsama=konu_idf/(konu_idf+ml_idf)
        self.assertEqual(sonuc[0],"Ada")
        self.assertAlmostEqual(sonuc[2],100*(0.70*kapsama+0.10*0.5)/0.80)

    def test_uretkenlik_logaritmik_ve_tam_veri_kumesine_gore_normalize_edilir(self):
        veri={"Ada":kayit([ML],3),"Bora":kayit(["Graph Algorithms"],15,ITU)}
        (sonuc,)=gelismis_danisman_oner(veri,[ML],BTU,hiyerarsi=BOS_GRAF)
        self.assertAlmostEqual(sonuc[2],90.0)

    def test_bilinmeyen_uretkenlik_ve_dogrulanmis_sifir_ayri_tutulur(self):
        veri={"Eksik":kayit([ML]),"Sıfır":kayit([ML],0),
              "Hatalı":kayit([ML],float("nan")),"Boole":kayit([ML],True),
              "Negatif":kayit([ML],-1),"Sonsuz":kayit([ML],float("inf"))}
        puanlar={ad:puan for ad,_,puan,_ in gelismis_danisman_oner(veri,[ML],hiyerarsi=BOS_GRAF)}
        self.assertAlmostEqual(puanlar["Sıfır"],80)
        for ad in ("Eksik","Hatalı","Boole","Negatif","Sonsuz"):
            self.assertAlmostEqual(puanlar[ad],100)

    def test_bes_yilla_uyusmayan_ortalama_ust_sinira_katilmaz(self):
        veri={"Ada":kayit([ML],3),"Bora":kayit([ML],100),"Cem":kayit([ML],0)}
        veri["Bora"]["uretkenlik"]["yillik_makale_sayilari"]=dict.fromkeys(_YILLAR,1)
        veri["Ada"]["uretkenlik"]["yillik_makale_sayilari"]=dict.fromkeys(_YILLAR,3)
        puanlar={ad:puan for ad,_,puan,_ in gelismis_danisman_oner(veri,[ML],hiyerarsi=BOS_GRAF)}
        self.assertAlmostEqual(puanlar["Ada"],100)
        self.assertAlmostEqual(puanlar["Bora"],100)
        self.assertAlmostEqual(puanlar["Cem"],80)

    def test_bos_ilgi_bos_veri_ve_sifir_limit(self):
        veri={"Ada":kayit([ML])}
        for alanlar in ([],None,["","  "]):
            with self.subTest(alanlar=alanlar):
                self.assertEqual(gelismis_danisman_oner(veri,alanlar),[])
        self.assertEqual(gelismis_danisman_oner({},[ML]),[])
        self.assertEqual(gelismis_danisman_oner(veri,[ML],limit=0),[])

    def test_es_adlar_tek_istege_indirilir_ve_uzaklik_aday_basina_hesaplanmaz(self):
        graf=hiyerarsi_kur({"Topic Modeling":["Text Classification"]})
        veri={f"Aday {sira}":kayit(["Text Classification"]) for sira in range(5)}
        beklenen=gelismis_danisman_oner(veri,["Topic Modeling"],hiyerarsi=graf)
        with patch.object(graf,"alan_uzakliklari",wraps=graf.alan_uzakliklari) as uzakliklar:
            sonuc=gelismis_danisman_oner(veri,["Topic Modelling","  TOPIC MODELING  "],hiyerarsi=graf)
        self.assertEqual(sonuc,beklenen)
        self.assertEqual(uzakliklar.call_count,2)

    def test_universite_filtresi_turkce_kismi_ve_belirsiz_girdiler(self):
        veri={"Ada":kayit([ML]),"Bora":kayit([ML],kurum=ITU)}
        for kurum in (BTU,"BURSA TEKNIK UNIVERSITESI","Bursa Tek","   bursa teknik üniversitesi "):
            with self.subTest(kurum=kurum):
                sonuc=gelismis_danisman_oner(veri,[ML],kurum,hiyerarsi=BOS_GRAF)
                self.assertEqual([(satir[0],satir[1]) for satir in sonuc],[("Ada",BTU)])
        with self.assertRaisesRegex(ValueError,"Birden fazla kayıt"):
            gelismis_danisman_oner(veri,[ML],"Teknik",hiyerarsi=BOS_GRAF)

    def test_tam_kapsama_fazladan_alanlar_yuzunden_fazla_cezalandirilmaz(self):
        hedef=[ML,"Computer Vision"]
        veri={"Dar":kayit(hedef,15),
              "Geniş":kayit(hedef+[f"Ek {sira}" for sira in range(8)],15)}
        dar,genis=gelismis_danisman_oner(veri,hedef,hiyerarsi=BOS_GRAF)
        self.assertAlmostEqual(dar[2],100)
        self.assertAlmostEqual(genis[2],92)
        self.assertTrue(all(0<=satir[2]<=100 for satir in (dar,genis)))

    def test_esit_puanda_kapsama_ada_gore_onceliklidir(self):
        graf=hiyerarsi_kur({"Üst":["Hedef"],"Hedef":["Ara"],"Ara":["Alt"]})
        veri={"Ada":kayit(["Üst"],expm1(20)),"Zeynep":kayit(["Alt"],expm1(13))}
        sonuc=gelismis_danisman_oner(veri,["Hedef"],hiyerarsi=graf)
        self.assertEqual(sonuc[0][2],sonuc[1][2])
        self.assertEqual([satir[0] for satir in sonuc],["Zeynep","Ada"])

    def test_esit_adaylarin_sirasi_belirli_ve_en_fazla_on_sonuc_var(self):
        adlar=[f"Aday {sira:02}" for sira in range(12)]
        veri={ad:kayit([ML]) for ad in reversed(adlar)}
        sonuc=gelismis_danisman_oner(veri,[ML],limit=25,hiyerarsi=BOS_GRAF)
        self.assertEqual([satir[0] for satir in sonuc],adlar[:10])
        self.assertEqual(gelismis_danisman_oner(veri,[ML],limit=2,hiyerarsi=BOS_GRAF),sonuc[:2])

    def test_gercek_veri_ve_klasik_oneriler_korunuyor(self):
        veri=veri_oku(Path(__file__).with_name("akademisyenler.json"))
        klasik=danisman_oner(veri,[ML],BTU)
        self.assertEqual(klasik[0],("Erdem Yavuz",BTU,0.2,[ML]))
        gelismis=gelismis_danisman_oner(veri,[ML,"Deep Learning","Computer Vision"],BTU)
        self.assertTrue(gelismis)
        self.assertTrue(all(satir[1]==BTU and 0<satir[2]<=100 and satir[3] for satir in gelismis))
        self.assertEqual(danisman_oner(veri,[ML],BTU),klasik)

class GelismisDanismanArayuzTesti(unittest.TestCase):
    def ornek_veri(self):
        dizin=self.enterContext(TemporaryDirectory())
        yol=Path(dizin)/"veri.json"
        yol.write_text(json.dumps({"Ada":{"universite":BTU,"profil_alanlari":["Deep Learning"]}}),encoding="utf-8")
        return yol

    def test_cli_geri_don_klasik_ve_gelismis_yontem(self):
        yol=self.ornek_veri()
        girdiler=["10","0","10","1",ML,"","10","2",ML,"BURSA TEKNIK UNIVERSITESI","0"]
        cikti=io.StringIO()
        with patch("builtins.input",side_effect=girdiler),redirect_stdout(cikti):
            self.assertEqual(menu.menuyu_calistir(yol),0)
        metin=cikti.getvalue()
        self.assertIn("0. Ana menüye dön",metin)
        self.assertEqual(metin.count("Eşleşen danışman bulunamadı."),1)
        self.assertIn(f"Ada · {BTU} · puan ",metin)
        self.assertIn("/100 · eşleşen alanlar: Deep Learning",metin)

    def test_tk_gelismis_yontem_puani_ve_eslesen_alani_gosterir(self):
        try:
            pencere=tk.Tk()
        except tk.TclError as hata:
            self.skipTest(str(hata))
        self.addCleanup(pencere.destroy)
        arayuz.arayuzu_kur(pencere,self.ornek_veri())
        bilesen(pencere,"nav_danisman").invoke()
        pencere.update()
        yontem=bilesen(pencere,"danisman_yontem")
        self.assertEqual(yontem.current(),0)
        yaz(bilesen(pencere,"danisman_alan"),"Deep Learning")
        sec(yontem,1)
        bilesen(pencere,"danisman_bul").invoke()
        self.assertEqual(bilesen(pencere,"danisman_ad_1")["text"],"Ada")
        self.assertIn("/100",bilesen(pencere,"danisman_skor_1")["text"])
        self.assertEqual(bilesen(pencere,"danisman_ortak_1")["text"],"Eşleşen alanlar · Deep Learning")
        sec(yontem,0)
        bilesen(pencere,"danisman_bul").invoke()
        self.assertEqual(bilesen(pencere,"danisman_skor_1")["text"],"1,0000")
