"""Sorgu 10 için akademik danışman önerileri."""

from akademisyen_benzerlik import jaccard, universite_anahtari
from veri import alan_etiketini_duzenle


def danisman_oner(akademisyenler, ilgi_alanlari, universite=None, limit=10):
    """Alan seçimine göre en fazla 10 (ad, üniversite, skor, ortak alanlar) satırı döndürür."""
    ilgi_anahtarlari = {alan_etiketini_duzenle(alan)[0] for alan in ilgi_alanlari}
    ilgi_anahtarlari.discard("")
    if not ilgi_anahtarlari or limit <= 0:
        return []

    universite_filtresi = universite_anahtari(universite)
    sonuclar = []
    for ad, kayit in akademisyenler.items():
        aday_universite = kayit["universite"]
        if (
            universite_filtresi
            and universite_anahtari(aday_universite) != universite_filtresi
        ):
            continue

        alan_yazimlari = {alan_etiketini_duzenle(alan)[0]: alan for alan in kayit["alanlar"]}
        skor = jaccard(ilgi_anahtarlari, set(alan_yazimlari))
        if skor > 0:
            ortak_anahtarlar = ilgi_anahtarlari & alan_yazimlari.keys()
            ortak_alanlar = sorted(alan_yazimlari[anahtar] for anahtar in ortak_anahtarlar)
            sonuclar.append((ad, aday_universite, skor, ortak_alanlar))

    sonuclar.sort(key=lambda satir: (-satir[2], satir[0]))
    return sonuclar[:min(limit, 10)]
