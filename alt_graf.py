"""Kişi 4 sorumluluğu: Alt graf görselleştirmesi.

Ortak Graph yapısında seçilen düğümü ve doğrudan komşularını çizer.
Düğüm türlerini renklerle, istenirse kenar ağırlıklarını sayılarla gösterir.
"""

from textwrap import fill

import networkx as nx
from matplotlib.figure import Figure

from graph import Graph


_TUR_RENKLERI = {
    "akademisyen": ("Akademisyen", "#2563ab"),
    "alan": ("Alan", "#087e69"),
    "universite": ("Üniversite", "#a84e18"),
    None: ("Türü belirtilmemiş", "#64748b"),
}


def _dugum_adi(dugum):
    if isinstance(dugum, tuple) and len(dugum) == 2:
        return str(dugum[1])
    return str(dugum)


def alt_graf_ciz(graf: Graph, merkez_dugum, agirliklari_goster=None, eksen=None) -> Figure:
    """Merkez ve doğrudan komşularını çizer, pencere açmadan Figure döndürür.

    Merkez grafın özgün anahtarıdır. Bulunamazsa ValueError oluşur.
    Ağırlık seçimi None ise grafın 1'den farklı ağırlığı olup olmadığına bakılır.
    """
    if merkez_dugum not in graf:
        raise ValueError(f"Graf içinde düğüm bulunamadı: {merkez_dugum!r}")

    komsular = sorted(graf.komsular(merkez_dugum), key=_dugum_adi)
    dugumler = [merkez_dugum] + komsular
    ag = graf.to_networkx()
    alt_ag = ag.subgraph(dugumler)

    # Komşuları iki sütuna yayarak adlara yer aç.
    konumlar = {merkez_dugum: (0, 0)}
    for x, sutun in ((-1, komsular[::2]), (1, komsular[1::2])):
        for sira, dugum in enumerate(sutun):
            konumlar[dugum] = (x, (len(sutun) - 1) / 2 - sira)

    adlar = {}
    en_cok_satir = 1
    for dugum in dugumler:
        adlar[dugum] = fill(_dugum_adi(dugum), width=32)
        en_cok_satir = max(en_cok_satir, adlar[dugum].count("\n") + 1)

    satir_sayisi = len(komsular[::2])
    if eksen is None:
        yukseklik = max(4, 1.8 + satir_sayisi * (0.20 + 0.16 * en_cok_satir))
        figur = Figure(figsize=(13, yukseklik))
        figur.subplots_adjust(left=0.03, right=0.97, bottom=0.10, top=0.92)
        eksen = figur.subplots()
    else:
        figur = eksen.figure
        eksen.clear()

    nx.draw_networkx_edges(alt_ag, konumlar, ax=eksen, edge_color="#a5b4c4")

    tur_gruplari = {tur: [] for tur in _TUR_RENKLERI}
    for dugum in dugumler:
        tur = graf.tur(dugum)
        if tur is None and isinstance(dugum, tuple) and len(dugum) == 2:
            tur = dugum[0]
        if tur not in _TUR_RENKLERI:
            tur = None
        tur_gruplari[tur].append(dugum)

    for tur, grup in tur_gruplari.items():
        if grup:
            etiket, renk = _TUR_RENKLERI[tur]
            boyutlar = [370 if dugum == merkez_dugum else 100 for dugum in grup]
            nx.draw_networkx_nodes(
                alt_ag, konumlar, nodelist=grup, node_size=boyutlar, node_color=renk,
                edgecolors="white", linewidths=1, label=etiket, ax=eksen,
            )

    if agirliklari_goster is None:
        agirliklari_goster = any(agirlik != 1 for _, _, agirlik in ag.edges(data="weight"))
    if agirliklari_goster:
        merkez_kenarlari = {}
        diger_kenarlar = {}
        for baslangic, bitis, agirlik in alt_ag.edges(data="weight"):
            if baslangic == merkez_dugum:
                merkez_kenarlari[baslangic, bitis] = agirlik
            elif bitis == merkez_dugum:
                merkez_kenarlari[bitis, baslangic] = agirlik
            else:
                diger_kenarlar[baslangic, bitis] = agirlik

        # Merkez kenarlarının ağırlıklarını komşuya yakın yaz.
        for etiketler, konum in ((merkez_kenarlari, 0.83), (diger_kenarlar, 0.5)):
            if etiketler:
                nx.draw_networkx_edge_labels(
                    alt_ag, konumlar, edge_labels=etiketler, label_pos=konum,
                    rotate=False, font_size=8, font_color="#475569", ax=eksen,
                )

    for dugum, (x, y) in konumlar.items():
        if dugum == merkez_dugum:
            eksen.annotate(
                adlar[dugum], (x, y), xytext=(0, 13), textcoords="offset points",
                ha="center", va="bottom", fontsize=12, fontweight="bold",
                bbox={"facecolor": "white", "edgecolor": "none", "pad": 2},
            )
        else:
            hizalama = "right" if x < 0 else "left"
            eksen.annotate(
                adlar[dugum], (x, y), xytext=(9 * x, 0), textcoords="offset points",
                ha=hizalama, va="center", fontsize=9,
            )

    eksen.set_xlim(-2.25, 2.25)
    eksen.set_ylim(-satir_sayisi / 2 - 0.8, satir_sayisi / 2 + 0.8)
    eksen.set_title(f"{graf.ad or 'Alt graf'} · {len(komsular)} doğrudan komşu", fontsize=15)
    eksen.legend(loc="upper center", bbox_to_anchor=(0.5, 0), ncols=4, frameon=False)
    eksen.set_axis_off()
    return figur
