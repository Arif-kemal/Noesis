"""kişi 4 sorumluluğu üniversite alan grafı ve sorgu 6 7 9

kenar ağırlığı o üniversitede ilgili alanda çalışan akademisyen sayısı
bu sorgular öne çıkan alanları benzer üniversiteleri ve nadir alanları bulur"""

from operator import itemgetter

from graph import Graph
from models import Akademisyen
from veri import veri_oku


def akademisyenlerden_graf_kur(akademisyenler) -> Graph:
    """akademisyenlerden yönsüz ve ağırlıklı graf oluşturur"""
    graf = Graph("Üniversite–Alan")
    sayilanlar = set()

    for akademisyen in akademisyenler:
        universite = (akademisyen.universite or "").strip()
        if not universite:
            continue

        # aynı isimdeki üniversite ve alan düğümlerini tür bilgisiyle ayırıyoruz
        universite_dugumu = ("universite", universite)
        graf.dugum_ekle(universite_dugumu, "universite")

        for alan in akademisyen.alanlar or ():
            alan = (alan or "").strip()
            if not alan:
                continue

            # aynı akademisyeni aynı üniversite ve alan için bir kere sayıyoruz
            kayit = (universite, akademisyen.ad, alan)
            if kayit in sayilanlar:
                continue
            sayilanlar.add(kayit)

            alan_dugumu = ("alan", alan)
            graf.dugum_ekle(alan_dugumu, "alan")
            graf.agirlik_artir(universite_dugumu, alan_dugumu)

    return graf


def veriden_graf_kur(veri) -> Graph:
    """hazır veriden üniversite alan grafını oluşturur"""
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
    """json veya csv dosyasından üniversite alan grafını oluşturur"""
    return veriden_graf_kur(veri_oku(dosya_yolu))


def sorgu_6(graf: Graph) -> dict:
    """her üniversitenin en çok akademisyeni olan beş alanını ve sayılarını verir"""
    sonuclar = {}
    for universite_dugumu in sorted(graf.dugumler("universite")):
        alanlar = []
        for alan_dugumu, sayi in graf.komsular(universite_dugumu).items():
            alanlar.append((alan_dugumu[1], sayi))

        # sayılar eşitse alanların isim sırası bozulmuyor
        alanlar.sort()
        alanlar.sort(key=itemgetter(1), reverse=True)
        sonuclar[universite_dugumu[1]] = alanlar[:5]

    return sonuclar


def sorgu_7(graf: Graph) -> list:
    """üniversite çiftlerini jaccard skoruyla birlikte verir"""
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

    # skorlar eşitse üniversite çiftlerinin isim sırası bozulmuyor
    sonuclar.sort(key=itemgetter(2), reverse=True)
    return sonuclar


def sorgu_9(graf: Graph) -> list:
    """nadir alanları üniversite sayıları ve isimleriyle verir"""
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
