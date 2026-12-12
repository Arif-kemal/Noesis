import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from akademisyen_alan import ismi_coz
from alan_grafi import alan_grafi_kur
from danisman import danisman_oner
from hiyerarsi import hiyerarsi_kur,hiyerarsi_oku
from veri import alan_etiketini_duzenle,veri_oku

class AlanEtiketleriTest(unittest.TestCase):
    def test_tireli_es_adlar(self):
        for alan,tireli in (
            ("High Performance Computing","High-Performance Computing"),
            ("Time Series Analysis","Time-Series Analysis"),
        ):
            with self.subTest(alan=alan):
                #cem aynı alanı iki listede verse de kenar ağırlığına bir kez katkı yapmalı
                ham_kayitlar={
                    "Ada":{"profil_alanlari":[alan.lower(),"ML"]},
                    "Bora":{"yayin_alanlari":[tireli,"Machine Learning"]},
                    "Cem":{"profil_alanlari":[tireli,"ML"],"yayin_alanlari":[alan]},
                }
                with TemporaryDirectory() as dizin:
                    yol=Path(dizin)/"akademisyenler.json"
                    yol.write_text(json.dumps(ham_kayitlar),encoding="utf-8")
                    kayitlar=veri_oku(yol)
                    graf=alan_grafi_kur(yol)
                beklenen_alanlar={alan,"Machine Learning"}
                self.assertEqual(set(graf.dugumler("alan")),beklenen_alanlar)
                self.assertEqual(graf.kenar_sayisi(),1)
                self.assertEqual(graf.agirlik(alan,"Machine Learning"),3)
                for ad,kayit in kayitlar.items():
                    self.assertEqual(kayit["alanlar"],beklenen_alanlar)
                    #birleştirme yaparken kaynak listelerin yazımı korunmalı
                    for liste in ("profil_alanlari","yayin_alanlari"):
                        self.assertEqual(kayit[liste],ham_kayitlar[ad].get(liste,[]))
                for yazim in (alan.lower(),f" {tireli.upper()} "):
                    self.assertEqual(alan_etiketini_duzenle(yazim),(alan.casefold(),alan))
                beklenen_oneriler=[(ad,None,0.5,[alan]) for ad in ("Ada","Bora","Cem")]
                #iki yazım birlikte seçilse de aynı önerileri ve puanları bekliyoruz
                for ilgiler in ([alan],[tireli],[alan,tireli]):
                    self.assertEqual(danisman_oner(kayitlar,ilgiler),beklenen_oneriler)

    def test_yeni_es_adlar_graf_hiyerarsi_ve_danisman_sonucunu_birlestirir(self):
        for alan,es_ad in (
            ("Topic Modeling","Topic Modelling"),
            ("Performance Modeling","Performance Modelling"),
            ("Data Visualization","Data Visualisation"),
            ("Human–Computer Interaction","Human-Computer Interaction"),
        ):
            with self.subTest(alan=alan),TemporaryDirectory() as dizin:
                kayit_yolu=Path(dizin)/"veri.json"
                ham={"Ada":{"profil_alanlari":[es_ad,"ML"],"yayin_alanlari":[alan]}}
                kayit_yolu.write_text(json.dumps(ham,ensure_ascii=False),encoding="utf-8")
                kayitlar=veri_oku(kayit_yolu)
                graf=alan_grafi_kur(kayit_yolu)
                self.assertEqual(set(graf.dugumler("alan")),{alan,"Machine Learning"})
                self.assertEqual(graf.kenar_sayisi(),1)
                self.assertEqual(graf.agirlik(alan,"Machine Learning"),1)
                self.assertEqual(kayitlar["Ada"]["profil_alanlari"],[es_ad,"ML"])
                self.assertEqual(kayitlar["Ada"]["yayin_alanlari"],[alan])
                self.assertEqual(ismi_coz(es_ad,graf.dugumler("alan"),"alan"),alan)

                hiyerarsi_yolu=Path(dizin)/"hiyerarsi.json"
                hiyerarsi_yolu.write_text(json.dumps({"Örnek Üst Alan":[es_ad]},ensure_ascii=False),encoding="utf-8")
                hiyerarsi=hiyerarsi_oku(hiyerarsi_yolu,alanlar=kayitlar["Ada"]["alanlar"])
                self.assertEqual(hiyerarsi.alt_alanlar("Örnek Üst Alan"),(alan,))
                beklenen=[("Ada",None,0.5,[alan])]
                for yazim in (alan,es_ad,f" {es_ad.upper()} "):
                    self.assertEqual(alan_etiketini_duzenle(yazim),(alan.casefold(),alan))
                    self.assertEqual(hiyerarsi.alan_uzakligi(alan,yazim),0)
                    self.assertEqual(hiyerarsi.ust_alanlar(yazim),("Örnek Üst Alan",))
                    self.assertEqual(danisman_oner(kayitlar,[yazim]),beklenen)
                self.assertEqual(danisman_oner(kayitlar,[alan,es_ad]),beklenen)
                with self.assertRaisesRegex(ValueError,"Normalizasyon çakışması"):
                    hiyerarsi_kur({"Örnek Üst Alan":[alan,es_ad]})
