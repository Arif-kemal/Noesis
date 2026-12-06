"""Brute force ve inverted index yöntemlerinin adil karşılaştırması."""
from collections import Counter, defaultdict
from itertools import combinations
from statistics import median
from time import perf_counter

from akademisyen_benzerlik import jaccard


def brute_force(alanlar):
    """Tüm çiftleri karşılaştır; yalnızca pozitif skorları sakla."""
    sonuc = {}
    for a, b in combinations(sorted(alanlar), 2):
        skor = jaccard(alanlar[a], alanlar[b])
        if skor:
            sonuc[a, b] = skor
    return sonuc


def inverted_index(alanlar):
    """Alan -> akademisyen indeksi ile ortak alanları say."""
    indeks = defaultdict(list)
    for hoca in sorted(alanlar):
        for alan in alanlar[hoca]:
            indeks[alan].append(hoca)
    ortak = Counter()
    for hocalar in indeks.values():
        ortak.update(combinations(hocalar, 2))
    return {
        (a, b): sayi / (len(alanlar[a]) + len(alanlar[b]) - sayi)
        for (a, b), sayi in ortak.items()
    }


def performans_olc(akademisyen_alan_grafi, tekrar=7):
    """Aynı girdi ve çıktı biçimiyle medyan süreleri saniye cinsinden ölç."""
    if tekrar < 1:
        raise ValueError("Tekrar sayısı pozitif olmalı.")
    graf = akademisyen_alan_grafi
    alanlar = {
        hoca: {a for a in graf.komsular(hoca) if graf.tur(a) == "alan"}
        for hoca in graf.dugumler("akademisyen")
    }
    # Isınma ve doğruluk kontrolü ölçüm dışında.
    beklenen = brute_force(alanlar)
    if beklenen != inverted_index(alanlar):
        raise AssertionError("İki yöntem farklı sonuç üretti.")
    sureler = {brute_force: [], inverted_index: []}
    for i in range(tekrar):
        # Ölçüm sırasından kaynaklanan yanlılığı azalt.
        yontemler = (brute_force, inverted_index)
        if i % 2:
            yontemler = yontemler[::-1]
        for yontem in yontemler:
            baslangic = perf_counter()
            sonuc = yontem(alanlar)
            sureler[yontem].append(perf_counter() - baslangic)
            if sonuc != beklenen:
                raise AssertionError("Benzerlik sonuçları değişti.")
    n = len(alanlar)
    return {
        "akademisyen_sayisi": n,
        "tum_ciftler": n * (n - 1) // 2,
        "ortak_alanli_ciftler": len(beklenen),
        "tekrar": tekrar,
        "brute_force_saniye": median(sureler[brute_force]),
        "inverted_index_saniye": median(sureler[inverted_index]),
    }


if __name__ == "__main__":
    from pathlib import Path
    from akademisyen_alan import grafi_kur

    graf = grafi_kur(Path(__file__).with_name("akademisyenler.json"))
    sonuc = performans_olc(graf)
    print("Akademisyen:", sonuc["akademisyen_sayisi"])
    print("Tüm çiftler:", sonuc["tum_ciftler"])
    print("Ortak alanlı çiftler:", sonuc["ortak_alanli_ciftler"])
    print(f"{'Yöntem':<20} {'Medyan (ms)':>15}")
    for ad in ("brute_force", "inverted_index"):
        print(f"{ad:<20} {sonuc[ad + '_saniye'] * 1000:15.3f}")
