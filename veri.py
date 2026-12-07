"""Noesis akademisyen verilerini JSON veya CSV dosyasından okur."""

import csv
import json
import math
from pathlib import Path

__all__ = ["alan_etiketini_duzenle", "veri_oku"]

_METIN_ALANLARI = ("universite", "ulke", "bolum", "unvan", "openalex_id")
_ALAN_LISTELERI = ("profil_alanlari", "yayin_alanlari")
_YILLAR = ("2021", "2022", "2023", "2024", "2025")
_KAYNAK_ALANLARI = ("resmi_profil", "openalex_yazar")
_CSV_BASLIKLARI = (
    "ad_soyad", *_METIN_ALANLARI, *_ALAN_LISTELERI, "donem",
    *(f"makale_{yil}" for yil in _YILLAR), "yillik_ortalama", *_KAYNAK_ALANLARI,
)
_ALAN_ES_ADLARI = {
    "ml": "Machine Learning",
    "machine learning": "Machine Learning",
    "high performance computing": "High Performance Computing",
    "high-performance computing": "High Performance Computing",
    "time series analysis": "Time Series Analysis",
    "time-series analysis": "Time Series Analysis",
}


def _json_nesnesi(ciftler):
    nesne = {}
    for anahtar, deger in ciftler:
        if anahtar in nesne:
            raise ValueError(f"JSON dosyasında yinelenen ad veya alan: {anahtar!r}")
        nesne[anahtar] = deger
    return nesne


def _json_kayitlari(dosya):
    kayitlar = json.load(dosya, object_pairs_hook=_json_nesnesi)
    if not isinstance(kayitlar, dict):
        raise ValueError("JSON kökü, akademisyen adlarıyla anahtarlanan bir nesne olmalı.")
    for ad, kayit in kayitlar.items():
        yield ad, kayit, repr(ad)


def _csv_degeri(satir, alan, konum):
    hucre = satir[alan]
    try:
        return json.loads(hucre)
    except json.JSONDecodeError as hata:
        raise ValueError(f"{konum}, {alan}: geçersiz değer {hucre!r}.") from hata


def _csv_sayisi(satir, alan, konum):
    if not satir[alan].strip():
        return None
    deger = _csv_degeri(satir, alan, konum)
    if deger is None:
        raise ValueError(f"{konum}, {alan}: eksik değer için hücre boş olmalı.")
    return deger


def _csv_kayitlari(dosya):
    okuyucu = csv.DictReader(dosya, strict=True)
    try:
        basliklar = okuyucu.fieldnames or []
        if len(basliklar) != len(_CSV_BASLIKLARI) or set(basliklar) != set(_CSV_BASLIKLARI):
            raise ValueError(f"Geçersiz CSV başlığı. Beklenen sütunlar: {', '.join(_CSV_BASLIKLARI)}.")

        for satir in okuyucu:
            konum = f"CSV satırı {okuyucu.line_num}"
            ad = satir["ad_soyad"]
            if ad and ad.strip():
                konum = f"{konum} ({ad!r})"
            if None in satir:
                raise ValueError(f"{konum}: başlıkta karşılığı olmayan ek hücre var.")
            for alan in _CSV_BASLIKLARI:
                if satir[alan] is None:
                    raise ValueError(f"{konum}, {alan}: hücre eksik.")

            kayit = {alan: satir[alan] for alan in _METIN_ALANLARI}
            kayit.update({alan: _csv_degeri(satir, alan, konum) for alan in _ALAN_LISTELERI})
            kayit["uretkenlik"] = {
                "donem": satir["donem"],
                "yillik_makale_sayilari": {
                    yil: _csv_sayisi(satir, f"makale_{yil}", konum) for yil in _YILLAR
                },
                "yillik_ortalama": _csv_sayisi(satir, "yillik_ortalama", konum),
            }
            kayit["kaynaklar"] = {alan: satir[alan] for alan in _KAYNAK_ALANLARI}
            yield ad, kayit, konum
    except csv.Error as hata:
        satir_no = max(okuyucu.line_num, okuyucu.reader.line_num)
        raise ValueError(f"Geçersiz CSV, satır {satir_no}: {hata}") from hata


def _nesne(deger, konum, alan):
    if deger is None:
        return {}
    if not isinstance(deger, dict):
        raise ValueError(f"{konum}, {alan}: nesne olmalı.")
    return deger


def _metin(deger, konum, alan):
    if deger is None or deger == "":
        return None
    if not isinstance(deger, str):
        raise ValueError(f"{konum}, {alan}: metin olmalı.")
    return deger


def _alan_listesi(deger, konum, alan):
    if not isinstance(deger, list) or not all(isinstance(etiket, str) for etiket in deger):
        raise ValueError(f"{konum}, {alan}: metinlerden oluşan bir liste olmalı.")
    return deger


def _sayi(deger, konum, alan, *, tam_sayi):
    if deger is None:
        return deger
    if type(deger) is int and deger >= 0:
        return deger
    if not tam_sayi and type(deger) is float and math.isfinite(deger) and deger >= 0:
        return deger
    beklenen = "negatif olmayan bir tam sayı" if tam_sayi else "negatif olmayan sonlu bir sayı"
    raise ValueError(f"{konum}, {alan}: {beklenen} olmalı.")


def _kaydi_duzenle(kayit, konum):
    if not isinstance(kayit, dict):
        raise ValueError(f"{konum}: akademisyen kaydı bir nesne olmalı.")
    uretkenlik = _nesne(kayit.get("uretkenlik"), konum, "uretkenlik")
    kaynak_makale_sayilari = _nesne(
        uretkenlik.get("yillik_makale_sayilari"), konum, "yillik_makale_sayilari"
    )
    kaynaklar = _nesne(kayit.get("kaynaklar"), konum, "kaynaklar")

    duzenlenmis_kayit = {
        alan: _metin(kayit.get(alan), konum, alan) for alan in _METIN_ALANLARI
    }
    for alan in _ALAN_LISTELERI:
        duzenlenmis_kayit[alan] = _alan_listesi(kayit.get(alan, []), konum, alan)

    donem = _metin(uretkenlik.get("donem"), konum, "donem")
    makale_sayilari = {
        yil: _sayi(kaynak_makale_sayilari.get(yil), konum, f"makale_{yil}", tam_sayi=True)
        for yil in _YILLAR
    }
    yillik_ortalama = _sayi(
        uretkenlik.get("yillik_ortalama"), konum, "yillik_ortalama", tam_sayi=False
    )
    duzenlenmis_kayit["uretkenlik"] = {
        "donem": donem,
        "yillik_makale_sayilari": makale_sayilari,
        "yillik_ortalama": yillik_ortalama,
    }
    duzenlenmis_kayit["kaynaklar"] = {
        alan: _metin(kaynaklar.get(alan), konum, alan) for alan in _KAYNAK_ALANLARI
    }
    return duzenlenmis_kayit


def alan_etiketini_duzenle(etiket):
    """Bir alan etiketinin karşılaştırma anahtarını ve yazımını döndürür."""
    etiket = etiket.strip()
    # Türkçedeki büyük İ, casefold sonrasında i ve birleşen nokta olur.
    anahtar = etiket.casefold().replace("i\u0307", "i")
    if anahtar in _ALAN_ES_ADLARI:
        etiket = _ALAN_ES_ADLARI[anahtar]
        anahtar = etiket.casefold()
    return anahtar, etiket


def _alanlari_birlestir(kayitlar):
    yazimlar = {}
    for kayit in kayitlar.values():
        anahtarlar = set()
        for liste in _ALAN_LISTELERI:
            for etiket in kayit[liste]:
                anahtar, etiket = alan_etiketini_duzenle(etiket)
                if not anahtar:
                    continue
                # Kayıt sırası değişse de aynı yazımı seç.
                yazimlar[anahtar] = min(yazimlar.get(anahtar, etiket), etiket)
                anahtarlar.add(anahtar)
        kayit["alanlar"] = anahtarlar

    for kayit in kayitlar.values():
        kayit["alanlar"] = {yazimlar[anahtar] for anahtar in kayit["alanlar"]}


def veri_oku(dosya_yolu):
    """JSON veya CSV dosyasını okuyup akademisyen adına göre bir sözlük döndürür."""
    yol = Path(dosya_yolu)
    okuyucular = {".json": _json_kayitlari, ".csv": _csv_kayitlari}
    uzanti = yol.suffix.lower()
    if uzanti not in okuyucular:
        raise ValueError(f"Desteklenmeyen dosya uzantısı: {yol.name!r}. JSON veya CSV bekleniyor.")

    kayitlar = {}
    try:
        with yol.open(encoding="utf-8-sig", newline="") as dosya:
            for ad, kayit, konum in okuyucular[uzanti](dosya):
                if not ad.strip():
                    raise ValueError(f"{konum}, ad_soyad: akademisyen adı boş olamaz.")
                if ad in kayitlar:
                    raise ValueError(f"{konum}, ad_soyad: yinelenen akademisyen adı {ad!r}.")
                kayitlar[ad] = _kaydi_duzenle(kayit, konum)
    except json.JSONDecodeError as hata:
        raise ValueError(f"Geçersiz JSON, {yol.name}: {hata}") from hata
    except UnicodeDecodeError as hata:
        raise ValueError(f"{yol.name}: geçersiz UTF-8 verisi.") from hata

    _alanlari_birlestir(kayitlar)
    return kayitlar
