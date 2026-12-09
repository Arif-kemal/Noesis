"""Kişi 4 sorumluluğu: Sonuç tabloları ve sayısal sıralama.

Sonuç tablolarını oluşturur ve ham sayısal değerlerle sıralama yapar.
"""

import tkinter as tk
from functools import partial
from operator import itemgetter
from tkinter import ttk

from arayuz_duzeni import IKINCIL, KART, KENARLIK, METIN, SECILI, VURGU, etiket


JACCARD_ACIKLAMASI = (
    "Jaccard skoru, ortak çalışma alanlarının birleşik çalışma alanlarına oranıdır. 0 ile 1 arasında "
    "değişir. Örneğin 0,06 skoru, birleşik çalışma alanlarının %6'sının ortak olduğunu gösterir. "
    "Skor yükseldikçe benzerlik artar. Bu skor akademisyenin akademik başarısını veya üniversitenin "
    "kalitesini göstermez."
)


def sayiyi_goster(deger, tur):
    if tur == "skor":
        return f"{deger:.4f}".replace(".", ",")
    if tur == "oran":
        yuzde = f"{100 * deger:.2f}".rstrip("0").rstrip(".").replace(".", ",")
        return f"%{yuzde}"
    return deger


def satira_sigdir(yazi):
    def genisligi_ayarla(olay):
        yazi.configure(wraplength=max(1, olay.width - 2))
    yazi.bind("<Configure>", genisligi_ayarla)


def jaccard_bilgisi(ust):
    alan = tk.Frame(ust, bg=SECILI, padx=11, pady=9)
    etiket(alan, "Jaccard benzerlik skoru", SECILI, VURGU, 12, True).pack(fill="x", pady=(0, 5))
    metin = etiket(alan, JACCARD_ACIKLAMASI, SECILI, METIN, 10, justify="left")
    metin.pack(fill="x")
    satira_sigdir(metin)
    olcek = tk.Frame(alan, bg=SECILI)
    olcek.pack(fill="x", pady=(6, 0))
    etiket(olcek, "0 · Ortak alan yok", SECILI, IKINCIL, 9).pack(side="left")
    etiket(olcek, "1 · Aynı alanlar", SECILI, IKINCIL, 9).pack(side="right")
    tk.Frame(alan, bg=VURGU, height=2).pack(fill="x", pady=(4, 0))
    return alan


def sonuc_tablosu(ust, sutunlar, satirlar, skor_sutunu=None, ad="sorgu_tablosu", yukseklik=7, ayrinti=False):
    """Sütun tanımı başlık, genişlik ve değer türünden oluşur."""
    cerceve = tk.Frame(ust, bg=KART)
    cerceve.pack(fill="x")
    stil = ttk.Style(ust)
    stil.configure("Sonuc.Treeview", background=KART, fieldbackground=KART,
                   foreground=METIN, bordercolor=KENARLIK, lightcolor=KENARLIK, darkcolor=KENARLIK, rowheight=28)
    stil.configure("Sonuc.Treeview.Heading", background=KENARLIK, foreground=METIN,
                   bordercolor=KENARLIK, lightcolor=KENARLIK, darkcolor=KENARLIK)
    stil.configure("Sonuc.Horizontal.TScrollbar", background=KENARLIK, troughcolor=KART,
                   bordercolor=KART, arrowcolor=IKINCIL, lightcolor=KENARLIK, darkcolor=KENARLIK)
    stil.map("Sonuc.Treeview", background=[("selected", SECILI)], foreground=[("selected", VURGU)])
    stil.map("Sonuc.Treeview.Heading", background=[("active", SECILI)])
    sutunlar = (("Sıra", 47, "sayi"),) + sutunlar
    tablo = ttk.Treeview(cerceve, name=ad, columns=tuple(str(i) for i in range(len(sutunlar))),
                         show="headings", height=max(1, min(yukseklik, len(satirlar))), style="Sonuc.Treeview")
    tablo.grid(row=0, column=0, sticky="nsew")
    cerceve.columnconfigure(0, weight=1)
    yatay = ttk.Scrollbar(cerceve, orient="horizontal", style="Sonuc.Horizontal.TScrollbar", command=tablo.xview)
    dikey = ttk.Scrollbar(cerceve, orient="vertical", command=tablo.yview)
    yatay.grid(row=1, column=0, sticky="ew")
    def yatay_kaydirma(ilk, son):
        yatay.set(ilk, son)
        if float(ilk) > 0 or float(son) < 1:
            yatay.grid()
        else:
            yatay.grid_remove()
    tablo.configure(xscrollcommand=yatay_kaydirma, yscrollcommand=dikey.set)
    if len(satirlar) > yukseklik:
        dikey.grid(row=0, column=1, sticky="ns")
    tablo.tag_configure("cift", background="#252525")
    if skor_sutunu is not None:
        satirlar = sorted(satirlar, key=itemgetter(skor_sutunu), reverse=True)
    duzen = list(enumerate(satirlar, start=1))
    son_sutun = skor_sutunu + 1 if skor_sutunu is not None else None
    azalan = skor_sutunu is not None

    def basliklari_yaz():
        for i, (baslik, _, _) in enumerate(sutunlar):
            isaret = (" ↓" if azalan else " ↑") if i == son_sutun else ""
            tablo.heading(str(i), text=baslik + isaret, command=partial(sirala, i))

    def sirala(sutun):
        nonlocal son_sutun, azalan
        azalan = not azalan if son_sutun == sutun else sutunlar[sutun][2] in ("skor", "oran", "sayi") and sutun != 0
        son_sutun = sutun
        if sutun == 0:
            sirali = sorted(duzen, key=itemgetter(0), reverse=azalan)
        else:
            def anahtar(kayit):
                deger = kayit[1][sutun - 1]
                return deger.casefold() if isinstance(deger, str) else deger
            sirali = sorted(duzen, key=anahtar, reverse=azalan)
        for i, (sira, _) in enumerate(sirali):
            tablo.move(str(sira), "", i)
            tablo.item(str(sira), tags=("cift",) if i % 2 else ())
        tablo.yview_moveto(0)
        basliklari_yaz()

    for i, (_, genislik, tur) in enumerate(sutunlar):
        tablo.column(str(i), width=genislik, minwidth=genislik, stretch=tur == "metin",
                     anchor="w" if tur == "metin" else "e")
    if skor_sutunu == 1:
        tablo.column("1", stretch=False, minwidth=120)
        sayisal_genislik = sum(sutunlar[i][1] for i in (0, 2, 3))

        def skorlara_yer_ac(olay):
            alan = max(120, olay.width - sayisal_genislik - 6)
            tablo.column("1", width=min(sutunlar[1][1], alan))
        tablo.bind("<Configure>", skorlara_yer_ac)
    for sira, satir in duzen:
        gorunen = [sira]
        for deger, (_, _, tur) in zip(satir, sutunlar[1:]):
            gorunen.append(sayiyi_goster(deger, tur))
        tablo.insert("", "end", iid=str(sira), values=gorunen, tags=("cift",) if sira % 2 == 0 else ())
    basliklari_yaz()

    if ayrinti:
        yazi = etiket(ust, "Uzun değerlerin tamamını görmek için bir satır seçin.", KART, IKINCIL, 10, justify="left")
        yazi.pack(fill="x", pady=(6, 0))
        satira_sigdir(yazi)

        def ayrintiyi_yaz(olay):
            secim = tablo.selection()
            if secim:
                degerler = satirlar[int(secim[0]) - 1]
                yazi.configure(text="\n".join(f"{baslik} · {deger}" for (baslik, _, tur), deger in
                                              zip(sutunlar[1:], degerler) if tur == "metin"))
        tablo.bind("<<TreeviewSelect>>", ayrintiyi_yaz)
    return tablo
