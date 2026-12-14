"""Brute force ve inverted index yöntemlerinin adil karşılaştırması."""
from collections import Counter, defaultdict
from itertools import combinations
from statistics import median
from time import perf_counter

from akademisyen_benzerlik import jaccard


def _tekil_alanlar(alanlar):
    """Hazır kümeyi kullan, diğer girdileri bir kez tekilleştir."""
    return alanlar if isinstance(alanlar, (set, frozenset)) else set(alanlar)


def brute_force(alanlar):
    """Tüm çiftleri karşılaştır; yalnızca pozitif skorları sakla."""
    alanlar = {ad: _tekil_alanlar(liste) for ad, liste in alanlar.items()}
    sonuc = {}
    for a, b in combinations(sorted(alanlar), 2):
        skor = jaccard(alanlar[a], alanlar[b])
        if skor:
            sonuc[a, b] = skor
    return sonuc


def inverted_index(alanlar):
    """Alan -> akademisyen indeksi ile ortak alanları say."""
    indeks = defaultdict(list)
    alan_sayilari = {}
    for hoca in sorted(alanlar):
        tekil_alanlar = _tekil_alanlar(alanlar[hoca])
        alan_sayilari[hoca] = len(tekil_alanlar)
        for alan in tekil_alanlar:
            indeks[alan].append(hoca)
    ortak = Counter()
    for hocalar in indeks.values():
        ortak.update(combinations(hocalar, 2))
    return {
        (a, b): sayi / (alan_sayilari[a] + alan_sayilari[b] - sayi)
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
            del sonuc
    n = len(alanlar)
    frekanslar = Counter(alan for liste in alanlar.values() for alan in liste)
    brute_saniye = median(sureler[brute_force])
    indeks_saniye = median(sureler[inverted_index])
    return {
        "akademisyen_sayisi": n,
        "tum_ciftler": n * (n - 1) // 2,
        "ortak_alanli_ciftler": len(beklenen),
        "tekrar": tekrar,
        "indeks_cift_ziyaretleri": sum(n * (n - 1) // 2 for n in frekanslar.values()),
        "brute_force_saniye": brute_saniye,
        "inverted_index_saniye": indeks_saniye,
        "hizlanma": brute_saniye / indeks_saniye if indeks_saniye else None,
        "sure_azalmasi_yuzde": 100 * (1 - indeks_saniye / brute_saniye) if brute_saniye else None,
    }


def performans_karsilastirmasini_yaz(graf):
    from platform import platform, python_version
    from graph import Graph

    hocalar = sorted(graf.dugumler("akademisyen"))
    senaryolar = {}
    for ad, n in (("Küçük", 25), ("Orta", 100)):
        alt_graf = Graph()
        for hoca in hocalar[:n]:
            alt_graf.dugum_ekle(hoca, "akademisyen")
            for alan in graf.komsular(hoca):
                alt_graf.dugum_ekle(alan, "alan")
                alt_graf.kenar_ekle(hoca, alan)
        senaryolar[ad] = alt_graf
    senaryolar["Gerçek"] = graf

    yogun = Graph()
    for i in range(100):
        hoca = f"H{i:03}"
        yogun.dugum_ekle(hoca, "akademisyen")
        for j in range(20):
            alan = f"A{j:02}"
            yogun.dugum_ekle(alan, "alan")
            yogun.kenar_ekle(hoca, alan)
    senaryolar["Yoğun"] = yogun

    print(f"Python {python_version()} · {platform()}")
    print("Tam tarama (Brute Force) ve ters indeks (Inverted Index)")
    print("Süreler milisaniye cinsinden medyandır (1 ısınma, 7 tekrar).")
    print("Veri   | Kişi | Tüm çift | Ortak alanlı | İndeks ziyareti | Tam tarama | Ters indeks | Katsayı | Azalma %")
    for ad,kaynak in senaryolar.items():
        sonuc=performans_olc(kaynak)
        hizlanma,azalma=sonuc["hizlanma"],sonuc["sure_azalmasi_yuzde"]
        hiz_metni=f"{hizlanma:.2f}" if hizlanma is not None else "—"
        azalma_metni=f"{azalma:.2f}" if azalma is not None else "—"
        print(f"{ad:<6} | {sonuc['akademisyen_sayisi']:>4} | {sonuc['tum_ciftler']:>8} | "
              f"{sonuc['ortak_alanli_ciftler']:>12} | {sonuc['indeks_cift_ziyaretleri']:>15} | "
              f"{sonuc['brute_force_saniye']*1000:>10.3f} | {sonuc['inverted_index_saniye']*1000:>11.3f} | "
              f"{hiz_metni:>7} | {azalma_metni:>8}")
    print("İki yöntem de aynı benzerlik sonuçlarını üretti.")


def ana():
    from pathlib import Path
    from akademisyen_alan import grafi_kur

    graf=grafi_kur(Path(__file__).with_name("akademisyenler.json"),tur_anahtarlari=True)
    performans_karsilastirmasini_yaz(graf)


if __name__ == "__main__":
    ana()
