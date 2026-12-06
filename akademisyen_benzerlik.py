"""Akademisyen benzerlik grafı ve 4, 5, 8 numaralı sorgular."""
from collections import Counter, deque
from itertools import combinations

from graph import Graph


def jaccard(alanlar_a, alanlar_b):
    """İki alan kümesinin ortak / toplam tekrarsız alan oranı."""
    a, b = set(alanlar_a), set(alanlar_b)
    toplam = len(a | b)
    return len(a & b) / toplam if toplam else 0.0


def grafi_kur(akademisyen_alan_grafi):
    """Akademisyen–Alan grafından ağırlıklı benzerlik grafı üretir."""
    kaynak = akademisyen_alan_grafi
    graf = Graph("Akademisyen benzerlik")
    hocalar = kaynak.dugumler("akademisyen")
    alan_sayilari = {}
    for hoca in hocalar:
        graf.dugum_ekle(hoca, "akademisyen")
        alan_sayilari[hoca] = sum(
            kaynak.tur(alan) == "alan" for alan in kaynak.komsular(hoca)
        )

    # Her alanın komşularından yalnızca ortak alanı olan çiftleri üret.
    ortak = Counter()
    for alan in kaynak.dugumler("alan"):
        komsular = sorted(
            hoca for hoca in kaynak.komsular(alan)
            if kaynak.tur(hoca) == "akademisyen"
        )
        ortak.update(combinations(komsular, 2))

    for (a, b), sayi in ortak.items():
        toplam = alan_sayilari[a] + alan_sayilari[b] - sayi
        graf.kenar_ekle(a, b, sayi / toplam)
    return graf


def baglantili_bilesenler(graf):
    """BFS ile tüm bileşenleri bulur; izole düğümler de dahil."""
    gorulen = set()
    bilesenler = []
    for baslangic in sorted(graf.dugumler()):
        if baslangic in gorulen:
            continue
        kuyruk = deque([baslangic])
        gorulen.add(baslangic)
        grup = []
        while kuyruk:
            dugum = kuyruk.popleft()
            grup.append(dugum)
            for komsu in sorted(graf.komsular(dugum)):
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
    """En benzer, pozitif skorlu en fazla beş (ad, skor) çifti."""
    if akademisyen_adi not in graf:
        raise ValueError(f"Akademisyen bulunamadı: {akademisyen_adi}")
    return sorted(
        graf.komsular(akademisyen_adi).items(),
        key=lambda kayit: (-kayit[1], kayit[0]),
    )[:5]


def sorgu_8(graf, veri):
    """Farklı üniversitelerdeki (ad, ad, skor) çiftlerini sıralar."""
    sonuclar = []
    for a, b, skor in graf.kenarlar():
        uni_a = (veri.get(a, {}).get("universite") or "").strip()
        uni_b = (veri.get(b, {}).get("universite") or "").strip()
        if uni_a and uni_b and uni_a != uni_b:
            birinci, ikinci = sorted((a, b))
            sonuclar.append((birinci, ikinci, skor))
    return sorted(sonuclar, key=lambda kayit: (-kayit[2], kayit[0], kayit[1]))
