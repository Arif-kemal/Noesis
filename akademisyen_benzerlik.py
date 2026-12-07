"""Akademisyen benzerlik grafı ve 4, 5, 8 numaralı sorgular."""
from collections import Counter, deque
from itertools import combinations 
from unicodedata import normalize

from graph import Graph


def jaccard(alanlar_a, alanlar_b):
    """İki alan kümesinin ortak / toplam tekrarsız alan oranı."""
    a = alanlar_a if isinstance(alanlar_a, (set, frozenset)) else set(alanlar_a)
    b = alanlar_b if isinstance(alanlar_b, (set, frozenset)) else set(alanlar_b)
    ortak = len(a & b)
    return ortak / (len(a) + len(b) - ortak) if ortak else 0.0


def grafi_kur(akademisyen_alan_grafi):
    """Düz veya (tür, ad) anahtarlı kaynak graftan ad anahtarlı graf üretir."""
    kaynak = akademisyen_alan_grafi
    graf = Graph("Akademisyen benzerlik")
    hocalar = kaynak.dugumler("akademisyen")
    adlar = {hoca: hoca[1] if isinstance(hoca, tuple) else hoca for hoca in hocalar}
    for ad in adlar.values():
        graf.dugum_ekle(ad, "akademisyen")

    # Her alanın komşularından yalnızca ortak alanı olan çiftleri üret.
    alan_sayilari = Counter()
    ortak = Counter()
    for alan in kaynak.dugumler("alan"):
        komsular = sorted(
            adlar[hoca] for hoca in kaynak.komsular(alan) if hoca in adlar
        )
        alan_sayilari.update(komsular)
        ortak.update(combinations(komsular, 2))

    for (a, b), sayi in ortak.items():
        toplam = alan_sayilari[a] + alan_sayilari[b] - sayi
        graf.kenar_ekle(a, b, sayi / toplam)
    return graf


def baglantili_bilesenler(graf):
    """BFS ile tüm bileşenleri bulur; izole düğümler de dahil."""
    gorulen = set()
    bilesenler = []
    for baslangic in graf.dugumler():
        if baslangic in gorulen:
            continue
        kuyruk = deque([baslangic])
        gorulen.add(baslangic)
        grup = []
        while kuyruk:
            dugum = kuyruk.popleft()
            grup.append(dugum)
            for komsu in graf.komsular(dugum):
                if komsu not in gorulen:
                    gorulen.add(komsu)
                    kuyruk.append(komsu)
        bilesenler.append(sorted(grup))
    return sorted(bilesenler, key=lambda grup: (-len(grup), grup))


def sorgu_4(graf):
    """Bileşen sayısı ve en büyük bileşenin boyutu."""
    gruplar = baglantili_bilesenler(graf)
    return len(gruplar), len(gruplar[0]) if gruplar else 0


def sorgu_5(graf, akademisyen_adi):
    """En fazla beş pozitif (ad, skor) çifti. Bilinmeyen ad ValueError verir."""
    if not isinstance(akademisyen_adi, str) or not akademisyen_adi.strip():
        raise ValueError("Akademisyen adı boş veya geçersiz.")
    if akademisyen_adi not in graf:
        akademisyen_adi = akademisyen_adi.strip()
    if akademisyen_adi not in graf:
        raise ValueError(f"Akademisyen bulunamadı: {akademisyen_adi}")
    return sorted(
        ((ad, skor) for ad, skor in graf.komsular(akademisyen_adi).items() if skor > 0),
        key=lambda kayit: (-kayit[1], kayit[0]),
    )[:5]


def universite_anahtari(ad):
    """Kurumları karşılaştırmak için boşluk ve harf biçimini birleştirir."""
    metin = normalize("NFC", " ".join((ad or "").split()))
    return metin.casefold().replace("i\u0307", "i")


def sorgu_8(graf, veri):
    """Farklı üniversitelerdeki (ad, ad, skor) çiftlerini sıralar."""
    universiteler = {
        ad: universite_anahtari(veri.get(ad, {}).get("universite"))
        for ad in graf.dugumler()
    }
    sonuclar = []
    for a, b, skor in graf.kenarlar():
        uni_a, uni_b = universiteler[a], universiteler[b]
        if uni_a and uni_b and uni_a != uni_b:
            birinci, ikinci = sorted((a, b))
            sonuclar.append((birinci, ikinci, skor))
    return sorted(sonuclar, key=lambda kayit: (-kayit[2], kayit[0], kayit[1]))
