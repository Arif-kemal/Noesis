import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from alan_grafi import alan_grafi_kur
from danisman import danisman_oner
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
