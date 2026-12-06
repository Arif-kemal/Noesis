"""Akademisyenlerin çalışma alanlarından Üniversite–Alan grafını kurar."""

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


def grafi_kur(dosya_yolu) -> Graph:
    """JSON veya CSV dosyasını okuyup Üniversite–Alan grafı döndürür."""
    veri = veri_oku(dosya_yolu)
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
