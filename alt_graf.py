"""Kişi 4 sorumluluğu: Alt graf görselleştirmesi.

Ortak Graph yapısında seçilen düğümü ve doğrudan komşularını çizer.
Düğüm türlerini renklerle, istenirse kenar ağırlıklarını sayılarla gösterir.
"""

from math import cos, pi, sin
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
KOMSU_KENAR_ISARETI = "komsular-arasi-kenar"
KOYU_TUR_RENKLERI = {
    "akademisyen": ("Akademisyen", "#2cbb5d"),
    "alan": ("Çalışma alanı", "#63a6f0"),
    "universite": ("Üniversite", "#ffa116"),
    None: ("Türü belirtilmemiş", "#a3a3a3"),
}


def _dugum_adi(dugum):
    if isinstance(dugum, tuple) and len(dugum) == 2:
        return str(dugum[1])
    return str(dugum)


def alt_graf_ciz(graf: Graph, merkez_dugum, agirliklari_goster=None, eksen=None, *, koyu=False) -> Figure:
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

    # Küçük koyu graflar merkez etrafında, büyük graflar iki sütunda çizilir.
    dairesel = koyu and 0 < len(komsular) <= 8
    konumlar = {merkez_dugum: (0, 0)}
    if dairesel:
        for sira, dugum in enumerate(komsular):
            aci = pi / 2 - 2 * pi * sira / len(komsular)
            konumlar[dugum] = (1.3 * cos(aci), sin(aci))
    else:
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
        if koyu:
            yukseklik = 4.7 if dairesel else max(4.3, yukseklik)
        figur = Figure(figsize=(13, yukseklik))
        figur.subplots_adjust(left=0.03, right=0.97, bottom=0.10, top=0.92)
        eksen = figur.subplots()
    else:
        figur = eksen.figure
        eksen.clear()

    zemin = "#282828" if koyu else "white"
    metin = "#efefef" if koyu else "black"
    renkler = KOYU_TUR_RENKLERI if koyu else _TUR_RENKLERI
    if koyu:
        figur.set_facecolor(zemin)
        eksen.set_facecolor(zemin)
        merkez_cizgileri, komsu_cizgileri = [], []
        for a, b in alt_ag.edges:
            if merkez_dugum in (a, b):
                merkez_cizgileri.append((a, b))
            else:
                komsu_cizgileri.append((a, b))
        if komsu_cizgileri:
            cizgiler = nx.draw_networkx_edges(alt_ag, konumlar, edgelist=komsu_cizgileri, ax=eksen,
                                              edge_color="#8b8b8b", width=0.7, alpha=0.38)
            cizgiler.set_gid(KOMSU_KENAR_ISARETI)
        nx.draw_networkx_edges(alt_ag, konumlar, edgelist=merkez_cizgileri, ax=eksen,
                               edge_color="#a3a3a3", width=1.5, alpha=0.86)
    else:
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
            etiket, renk = renkler[tur]
            boyutlar = [370 if dugum == merkez_dugum else 100 for dugum in grup]
            if koyu:
                boyutlar = [860 if dugum == merkez_dugum else 220 if dairesel else 105 for dugum in grup]
            nx.draw_networkx_nodes(
                alt_ag, konumlar, nodelist=grup, node_size=boyutlar, node_color=renk,
                edgecolors=zemin, linewidths=1, label=etiket, ax=eksen,
            )

    if agirliklari_goster is None:
        agirliklari_goster = any(agirlik != 1 for _, _, agirlik in ag.edges(data="weight"))
    if agirliklari_goster:
        merkez_kenarlari = {}
        diger_kenarlar = {}
        for baslangic, bitis, agirlik in alt_ag.edges(data="weight"):
            if koyu and isinstance(agirlik, float):
                agirlik = f"{agirlik:.4f}".replace(".", ",")
            if baslangic == merkez_dugum:
                merkez_kenarlari[baslangic, bitis] = agirlik
            elif bitis == merkez_dugum:
                merkez_kenarlari[bitis, baslangic] = agirlik
            else:
                diger_kenarlar[baslangic, bitis] = agirlik

        # Yoğun çizimde komşular arası ağırlıklar Kenar listesi üzerinden okunur.
        if koyu and alt_ag.number_of_edges() > 100:
            diger_kenarlar = {}
        for etiketler, konum in ((merkez_kenarlari, 0.60 if dairesel else 0.83), (diger_kenarlar, 0.5)):
            if etiketler:
                agirlik_yazilari = nx.draw_networkx_edge_labels(
                    alt_ag, konumlar, edge_labels=etiketler, label_pos=konum,
                    rotate=False, font_size=8, font_color="#ffa116" if koyu else "#475569",
                    bbox=dict(facecolor=zemin, edgecolor="none", pad=0.15) if koyu else None, ax=eksen,
                )
                if koyu and etiketler is diger_kenarlar:
                    for yazi in agirlik_yazilari.values():
                        yazi.set_gid(KOMSU_KENAR_ISARETI)

    for dugum, (x, y) in konumlar.items():
        if dugum == merkez_dugum:
            eksen.annotate(
                adlar[dugum], (x, y), xytext=(0, 20 if koyu else 13), textcoords="offset points",
                ha="center", va="bottom", fontsize=12, fontweight="bold",
                color=metin, bbox={"facecolor": zemin, "edgecolor": "none", "pad": 2},
            )
        elif dairesel:
            eksen.annotate(adlar[dugum], (x, y), xytext=(0, 10), textcoords="offset points",
                           ha="center", va="bottom", fontsize=10, color=metin,
                           bbox={"facecolor": zemin, "edgecolor": "none", "pad": 1})
        else:
            hizalama = "right" if x < 0 else "left"
            eksen.annotate(
                adlar[dugum], (x, y), xytext=(9 * x, 0), textcoords="offset points",
                ha=hizalama, va="center", fontsize=9, color=metin,
            )

    eksen.set_xlim(-2.25, 2.25)
    sinir = 1.65 if dairesel else satir_sayisi / 2 + 0.8
    eksen.set_ylim(-sinir, sinir)
    eksen.set_title(f"{graf.ad or 'Alt graf'} · {len(komsular)} doğrudan komşu", fontsize=15, color=metin)
    eksen.legend(loc="upper center", bbox_to_anchor=(0.5, 0), ncols=4, frameon=False, labelcolor=metin)
    eksen.set_axis_off()
    return figur
