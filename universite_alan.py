"""Kişi 4 sorumluluğu: Üniversite–Alan grafı ve Sorgu 6, 7, 9.

Kenar ağırlığı, üniversitede o alanda çalışan akademisyen sayısıdır.
Sorgular öne çıkan alanları, benzer üniversiteleri ve nadir alanları bulur.
"""

from operator import itemgetter

from graph import Graph
from models import Akademisyen
from veri import veri_oku


def akademisyenlerden_graf_kur(akademisyenler) -> Graph:
    """Akademisyen nesnelerinden yönsüz, ağırlıklı bir Graph döndürür."""
    graf = Graph("Üniversite–Alan")
    sayilanlar = set()

    for akademisyen in akademisyenler:
        universite = (akademisyen.universite or "").strip()
        if not universite:
            continue

        # Tür, aynı adlı üniversite ve alanın düğümlerini ayırır.
        universite_dugumu = ("universite", universite)
        graf.dugum_ekle(universite_dugumu, "universite")

        for alan in akademisyen.alanlar or ():
            alan = (alan or "").strip()
            if not alan:
                continue

            # Her akademisyen, üniversitedeki bir alana bir kez katkı verir.
            kayit = (universite, akademisyen.ad, alan)
            if kayit in sayilanlar:
                continue
            sayilanlar.add(kayit)

            alan_dugumu = ("alan", alan)
            graf.dugum_ekle(alan_dugumu, "alan")
            graf.agirlik_artir(universite_dugumu, alan_dugumu)

    return graf


def veriden_graf_kur(veri) -> Graph:
    """Yüklenmiş kayıtlardan Üniversite–Alan grafı kurar."""
    akademisyenler = []
    for ad, bilgiler in veri.items():
        akademisyen = Akademisyen(
            ad=ad,
            unvan=bilgiler["unvan"],
            universite=bilgiler["universite"],
            bolum=bilgiler["bolum"],
            ulke=bilgiler["ulke"],
            alanlar=bilgiler["alanlar"],
            openalex_id=bilgiler["openalex_id"],
        )
        akademisyenler.append(akademisyen)

    return akademisyenlerden_graf_kur(akademisyenler)


def grafi_kur(dosya_yolu) -> Graph:
    """JSON veya CSV dosyasını okuyup Üniversite–Alan grafı döndürür."""
    return veriden_graf_kur(veri_oku(dosya_yolu))


def sorgu_6(graf: Graph) -> dict:
    """Her üniversite için en çok akademisyeni olan beş (alan, sayı) çiftini döndürür."""
    sonuclar = {}
    for universite_dugumu in sorted(graf.dugumler("universite")):
        alanlar = []
        for alan_dugumu, sayi in graf.komsular(universite_dugumu).items():
            alanlar.append((alan_dugumu[1], sayi))

        # İkinci sıralama, eşit sayılarda önceki ad sırasını korur.
        alanlar.sort()
        alanlar.sort(key=itemgetter(1), reverse=True)
        sonuclar[universite_dugumu[1]] = alanlar[:5]

    return sonuclar


def sorgu_7(graf: Graph) -> list:
    """(Üniversite, üniversite, Jaccard skoru) üçlülerini döndürür."""
    alan_kumeleri = {}
    for universite_dugumu in graf.dugumler("universite"):
        alan_kumeleri[universite_dugumu[1]] = set(graf.komsular(universite_dugumu))

    universiteler = sorted(alan_kumeleri)
    sonuclar = []
    for i in range(len(universiteler)):
        birinci = universiteler[i]
        for j in range(i + 1, len(universiteler)):
            ikinci = universiteler[j]
            ortak_alanlar = alan_kumeleri[birinci] & alan_kumeleri[ikinci]
            tum_alanlar = alan_kumeleri[birinci] | alan_kumeleri[ikinci]
            skor = 0.0
            if tum_alanlar:
                skor = len(ortak_alanlar) / len(tum_alanlar)
            sonuclar.append((birinci, ikinci, skor))

    # Eşit skorlarda üniversite çiftlerinin ad sırası korunur.
    sonuclar.sort(key=itemgetter(2), reverse=True)
    return sonuclar


def sorgu_9(graf: Graph) -> list:
    """Nadir alanlar için (alan, üniversite sayısı, üniversite adları) döndürür."""
    sonuclar = []
    for alan_dugumu in sorted(graf.dugumler("alan")):
        komsular = graf.komsular(alan_dugumu)
        universite_sayisi = len(komsular)
        if universite_sayisi not in (1, 2):
            continue

        universite_adlari = []
        for universite_dugumu in sorted(komsular):
            universite_adlari.append(universite_dugumu[1])
        sonuclar.append((alan_dugumu[1], universite_sayisi, universite_adlari))

    return sonuclar
