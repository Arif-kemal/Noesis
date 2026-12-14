import io
import json
import tkinter as tk
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import arayuz
import menu
from arayuz_sorgu import sorgu_verisini_hazirla
from entegrasyon import dugumu_bul, graf_aramasi, oturumu_yukle
from test_entegrasyon import bilesen, yaz


class OrtakAramaTesti(unittest.TestCase):
    def setUp(self):
        dizin=self.enterContext(TemporaryDirectory())
        self.yol=Path(dizin)/"veri.json"
        kayitlar={
            "Şule Kaya":{"universite":"Çağ Üniversitesi","profil_alanlari":["ML","Derin Öğrenme"]},
            "Süle Kaya":{"universite":"Işık Üniversitesi","profil_alanlari":["Machine Learning","Data Mining"]},
            "İsmail Özkan":{"universite":"Çağ Üniversitesi",
                            "profil_alanlari":["Derin Öğrenme","High Performance Computing"]},
        }
        self.yol.write_text(json.dumps(kayitlar,ensure_ascii=False),encoding="utf-8")
        self.oturum=oturumu_yukle(self.yol)

    def test_graf_aramasi_en_iyi_eslesmeleri_ve_ozgun_dugumleri_korur(self):
        kaynak=self.oturum["graflar"][0]
        for ad in ("Şule Kaya","ŞULE KAYA"):
            self.assertEqual(dugumu_bul(kaynak,"akademisyen",ad),("akademisyen","Şule Kaya"))
        self.assertEqual(dugumu_bul(kaynak,"akademisyen","ozkan"),("akademisyen","İsmail Özkan"))
        self.assertEqual(dugumu_bul(kaynak,"alan","derin ogren"),("alan","Derin Öğrenme"))
        self.assertEqual(dugumu_bul(kaynak,"alan","ML"),("alan","Machine Learning"))
        self.assertEqual(dugumu_bul(kaynak,"alan","HIGH-PERFORMANCE   COMPUTING"),
                         ("alan","High Performance Computing"))
        with self.assertRaisesRegex(ValueError,"Birden fazla.*Süle Kaya.*Şule Kaya"):
            dugumu_bul(kaynak,"akademisyen","sule kaya")
        self.assertEqual(graf_aramasi(self.oturum,0,"akademisyen","sule kaya")[1:],
                         ["Süle Kaya","Şule Kaya"])
        sonuc=graf_aramasi(self.oturum,0,"akademisyen","sule kaya","derin ogren")
        self.assertEqual(sonuc[0],"Şule Kaya · 2 doğrudan bağlantı")

    def test_cli_ve_tk_sorgulari_kismi_alan_ve_universite_aramasini_paylasir(self):
        for no,ad,ikinci,tur,tam,tam_ikinci in (
            (1,"derin ogren","","alan","Derin Öğrenme",""),
            (2,"özkan","ŞULE KAYA","","İsmail Özkan","Şule Kaya"),
            (5,"ozkan","","","İsmail Özkan",""),
            (6,"cag uni","","","Çağ Üniversitesi",""),
            (10,"machine lear","cag uni","","ML","Çağ Üniversitesi"),
        ):
            with self.subTest(sorgu=no):
                sonuc=sorgu_verisini_hazirla(self.oturum,no,ad,ikinci,tur)
                self.assertTrue(sonuc[1])
                self.assertEqual(sonuc,sorgu_verisini_hazirla(self.oturum,no,tam,tam_ikinci,tur))
        cikti=io.StringIO()
        girdiler=["6","cag uni","6","universitesi","10","1","machine lear","cag uni",
                  "5","sule kaya","0"]
        with patch("builtins.input",side_effect=girdiler),redirect_stdout(cikti):
            self.assertEqual(menu.menuyu_calistir(self.yol),0)
        metin=cikti.getvalue()
        self.assertIn("Çağ Üniversitesi\n  Derin Öğrenme",metin)
        self.assertIn("Şule Kaya · Çağ Üniversitesi · skor 0.5000",metin)
        self.assertIn("Işık Üniversitesi",metin)
        self.assertIn("Süle Kaya, Şule Kaya",metin)

    def test_tk_belirsiz_adlarda_kullanici_secimini_bekler(self):
        try:
            pencere=tk.Tk()
        except tk.TclError as hata:
            self.skipTest(str(hata))
        self.addCleanup(pencere.destroy)
        arayuz.arayuzu_kur(pencere,self.yol)

        def b(ad):
            return bilesen(pencere,ad)

        b("nav_arama").invoke()
        pencere.update()
        yaz(b("arama_adi"),"sule kaya")
        b("arama_calistir").invoke()
        pencere.update()
        self.assertEqual(b("arama_kayitlari").get(0,"end"),("Süle Kaya","Şule Kaya"))
        self.assertFalse(b("arama_ayrinti").winfo_ismapped())

        b("nav_graflar").invoke()
        b("grafi_kesfet_0").invoke()
        pencere.update()
        yaz(b("graf_arama"),"sule kaya")
        b("ara").invoke()
        self.assertEqual(b("graf_eslesmeleri").get(0,"end"),("Süle Kaya","Şule Kaya"))
        self.assertTrue(b("alt_graf").instate(["disabled"]))
        yaz(b("graf_arama"),"Şule Kaya")
        b("ara").invoke()
        self.assertIn("Şule Kaya · 2",b("graf_mesaji")["text"])
        self.assertFalse(b("alt_graf").instate(["disabled"]))
