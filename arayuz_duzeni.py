"""Kişi 4 sorumluluğu: Arayüz teması ve pencere düzeni.

Koyu temayı, ortak bileşenleri, ana sayfayı ve gezinme düzenini oluşturur.
"""

import tkinter as tk
from functools import partial
from tkinter import ttk


ARKA_PLAN = "#1a1a1a"
YAN_MENU = "#222222"
KART = "#282828"
KENARLIK = "#383838"
VURGU = "#ffa116"
METIN = "#efefef"
IKINCIL = "#a3a3a3"
HAZIR = "#2cbb5d"
HATA = "#ff847e"
SECILI = "#383126"

SAYFALAR = (
    ("ana", "⌂", "Ana Sayfa"),
    ("arama", "⌕", "Akademik Arama"),
    ("graflar", "♧", "Graf Yapıları"),
    ("sorgular", "≡", "Sorgular"),
    ("benzerlik", "▥", "Benzerlik Sonuçları"),
    ("danisman", "◇", "Danışman Önerisi"),
    ("rehber", "▤", "Kullanım Rehberi"),
)


def etiket(ust, metin, zemin=ARKA_PLAN, renk=METIN, boyut=11, kalin=False, **secenekler):
    yazi = ("Segoe UI", boyut, "bold" if kalin else "normal")
    return tk.Label(ust, text=metin, bg=zemin, fg=renk, font=yazi, anchor="w", **secenekler)


def koyu_tema_kur(pencere):
    pencere.configure(bg=ARKA_PLAN)
    stil = ttk.Style(pencere)
    stil.theme_use("clam")
    stil.configure(".", background=ARKA_PLAN, foreground=METIN, font=("Segoe UI", 10))
    stil.configure("TEntry", fieldbackground=KART, foreground=METIN, insertcolor=METIN,
                   bordercolor=KENARLIK, lightcolor=KENARLIK, darkcolor=KENARLIK, padding=5)
    stil.configure("TCombobox", background=KART, fieldbackground=KART, arrowcolor=METIN,
                   foreground=METIN, bordercolor=KENARLIK, lightcolor=KENARLIK, darkcolor=KENARLIK, padding=5)
    stil.map("TCombobox", fieldbackground=[("readonly", KART)], foreground=[("readonly", METIN)],
             selectbackground=[("readonly", KART)], selectforeground=[("readonly", METIN)])
    stil.configure("TButton", background=KART, bordercolor=KENARLIK, lightcolor=KART,
                   darkcolor=KART, foreground=METIN, padding=(10, 5))
    stil.map("TButton", background=[("active", KENARLIK)], foreground=[("disabled", IKINCIL)])
    stil.configure("Birincil.TButton", background=VURGU, foreground=ARKA_PLAN,
                   bordercolor=VURGU, lightcolor=VURGU, darkcolor=VURGU, padding=(10, 7))
    stil.map("Birincil.TButton", background=[("disabled", KART), ("active", "#ffb347")],
             foreground=[("disabled", IKINCIL)], bordercolor=[("disabled", KENARLIK)],
             lightcolor=[("disabled", KART)], darkcolor=[("disabled", KART)])
    stil.configure("Vertical.TScrollbar", background=KENARLIK, troughcolor=ARKA_PLAN,
                   arrowcolor=IKINCIL, bordercolor=ARKA_PLAN, lightcolor=KENARLIK, darkcolor=KENARLIK, width=10)
    pencere.option_add("*TCombobox*Listbox.background", KART)
    pencere.option_add("*TCombobox*Listbox.foreground", METIN)
    pencere.option_add("*TCombobox*Listbox.selectBackground", SECILI)
    pencere.option_add("*TCombobox*Listbox.selectForeground", VURGU)


def pencere_duzenini_kur(pencere, sayfayi_ac):
    koyu_tema_kur(pencere)
    ust = tk.Frame(pencere, bg=KART, padx=15, height=65)
    ust.pack(fill="x")
    ust.pack_propagate(False)
    logo = tk.Canvas(ust, width=23, height=26, bg=KART, highlightthickness=0)
    logo.pack(side="left", padx=(0, 8))
    logo.create_line(11, 7, 11, 13, 5, 13, 5, 20, fill=VURGU, width=2)
    logo.create_line(11, 13, 17, 13, 17, 20, fill=VURGU, width=2)
    for x, y in ((11, 6), (5, 20), (17, 20)):
        logo.create_oval(x - 2, y - 2, x + 2, y + 2, outline=VURGU, fill=KART, width=2)
    etiket(ust, "Noesis", KART, VURGU, 19, True).pack(side="left")
    etiket(ust, "Akademik Araştırma Ağı", KART, IKINCIL, 10).pack(side="left", padx=(9, 0))
    durum = etiket(ust, "Veri yükleniyor", KART, IKINCIL, 10, name="veri_durumu")
    durum.pack(side="right")
    nokta = tk.Canvas(ust, width=15, height=14, bg=KART, highlightthickness=0)
    nokta.pack(side="right", padx=(0, 4))
    nokta.create_oval(3, 3, 12, 12, outline="", fill=IKINCIL, tags="nokta")
    tk.Frame(pencere, bg=KENARLIK, height=1).pack(fill="x")

    govde = tk.Frame(pencere, bg=ARKA_PLAN)
    govde.pack(fill="both", expand=True, pady=(10, 0))
    sol = tk.Frame(govde, bg=YAN_MENU, width=238, padx=9, pady=10)
    sol.pack(side="left", fill="y")
    sol.pack_propagate(False)
    etiket(sol, "KEŞFET", YAN_MENU, IKINCIL).pack(fill="x", pady=(1, 7))
    gezinme = {}
    for kod, simge, ad in SAYFALAR:
        dugme = tk.Button(sol, name=f"nav_{kod}", text=f"{simge}  {ad}", anchor="w",
                          bg=YAN_MENU, fg=METIN, activebackground=SECILI, activeforeground=VURGU,
                          relief="flat", bd=0, padx=11, pady=14, font=("Segoe UI", 10),
                          command=partial(sayfayi_ac, kod))
        dugme.pack(fill="x", pady=(0, 4))
        gezinme[kod] = dugme

    alt = tk.Frame(sol, bg=YAN_MENU)
    alt.pack(side="bottom", fill="x")
    ttk.Button(alt, name="cikis", text="Çıkış", command=pencere.destroy).pack(anchor="w", pady=(0, 8))
    tk.Frame(alt, height=1, bg=KENARLIK).pack(fill="x", pady=(0, 9))
    etiket(alt, "NOESIS v1.0", YAN_MENU, IKINCIL, 10).pack(anchor="w")
    etiket(alt, "Python Dönem Projesi", YAN_MENU, IKINCIL, 10).pack(anchor="w", pady=(4, 0))

    def menu_araliklarini_ayarla(olay):
        bosluk = 5 if olay.height < 510 else 14
        for dugme in gezinme.values():
            if int(dugme["pady"]) != bosluk:
                dugme.configure(pady=bosluk)

    sol.bind("<Configure>", menu_araliklarini_ayarla)

    tuval = tk.Canvas(govde, name="sayfa_tuvali", bg=ARKA_PLAN, highlightthickness=0)
    kaydirma = ttk.Scrollbar(govde, orient="vertical", command=tuval.yview)
    tuval.pack(fill="both", expand=True)

    def kaydirma_cubugunu_goster(ilk, son):
        kaydirma.set(ilk, son)
        gerekiyorsa = float(ilk) > 0 or float(son) < 1
        if gerekiyorsa and not kaydirma.winfo_manager():
            kaydirma.pack(side="right", fill="y", before=tuval)
        elif not gerekiyorsa and kaydirma.winfo_manager():
            kaydirma.pack_forget()

    tuval.configure(yscrollcommand=kaydirma_cubugunu_goster)
    icerik = tk.Frame(tuval, bg=ARKA_PLAN, padx=15, pady=13)
    pencere_id = tuval.create_window(0, 0, window=icerik, anchor="nw")

    def genisligi_ayarla(olay):
        tuval.itemconfigure(pencere_id, width=olay.width)

    def kaydirma_alanini_ayarla(olay):
        tuval.configure(scrollregion=tuval.bbox("all"))

    def tekerlekle_kaydir(olay):
        if not isinstance(olay.widget, (tk.Text, tk.Listbox, ttk.Combobox, ttk.Treeview)):
            tuval.yview_scroll(-olay.delta // 120, "units")

    tuval.bind("<Configure>", genisligi_ayarla)
    icerik.bind("<Configure>", kaydirma_alanini_ayarla)
    pencere.bind("<MouseWheel>", tekerlekle_kaydir, add="+")
    return icerik, tuval, gezinme, durum, nokta


def kart_kur(ust, yukseklik, kenarlik=KENARLIK):
    kart = tk.Canvas(ust, bg=ARKA_PLAN, height=yukseklik, highlightthickness=0)
    govde = tk.Frame(kart, bg=KART)
    govde_id = kart.create_window(15, 10, window=govde, anchor="nw")

    def cerceveyi_ciz(olay):
        en, boy, r = olay.width - 1, olay.height - 1, 20
        kart.delete("cerceve")
        kart.create_polygon(
            1, r, 1, 1, r, 1, en-r, 1, en, 1, en, r, en, boy-r, en, boy,
            en-r, boy, r, boy, 1, boy, 1, boy-r, smooth=True,
            fill=KART, outline=kenarlik, tags="cerceve",
        )
        kart.tag_lower("cerceve")
        kart.itemconfigure(govde_id, width=max(1, olay.width - 30))

    kart.bind("<Configure>", cerceveyi_ciz)
    return kart, govde


def kart_simgesi(ust, tur):
    simge = tk.Canvas(ust, width=23, height=23, bg=KART, highlightthickness=0)
    cizgi = {"fill": VURGU, "width": 2}
    if tur == "arama":
        simge.create_oval(3, 3, 16, 16, outline=VURGU, width=2)
        simge.create_line(14, 14, 21, 21, **cizgi)
    elif tur == "akademisyen":
        simge.create_line(2, 8, 11, 4, 21, 8, 11, 12, 2, 8, **cizgi)
        simge.create_line(6, 11, 6, 16, 11, 18, 17, 16, 17, 11, **cizgi)
        simge.create_line(21, 8, 21, 15, **cizgi)
    elif tur == "universite":
        simge.create_line(2, 19, 21, 19, **cizgi)
        simge.create_line(5, 19, 5, 5, 12, 5, 12, 19, 12, 9, 18, 9, 18, 19, **cizgi)
    elif tur == "alan":
        simge.create_line(11, 7, 3, 5, 3, 17, 11, 19, 19, 17, 19, 5, 11, 7, 11, 19, **cizgi)
    elif tur == "sorgular":
        for y in (6, 12, 18):
            simge.create_line(3, y, 5, y, **cizgi)
            simge.create_line(8, y, 20, y, **cizgi)
    else:
        simge.create_line(11, 6, 4, 16, **cizgi)
        simge.create_line(11, 6, 18, 16, **cizgi)
        for x, y in ((11, 5), (4, 17), (18, 17)):
            simge.create_oval(x-2, y-2, x+2, y+2, outline=VURGU, fill=KART, width=2)
    return simge


def ana_sayfayi_kur(ust, sayfayi_ac):
    ana = tk.Frame(ust, bg=ARKA_PLAN)
    istatistikler = tk.Frame(ana, bg=ARKA_PLAN)
    istatistikler.pack(fill="x")
    istatistikler.grid_columnconfigure((0, 1), weight=1, uniform="istatistik")
    sayilar = []
    for i, (tur, ad) in enumerate((("akademisyen", "Akademisyen"), ("universite", "Üniversite"),
                                  ("alan", "Çalışma alanı"), ("graflar", "Graf türü"))):
        kart, govde = kart_kur(istatistikler, 122)
        kart.grid(row=i // 2, column=i % 2, sticky="ew", padx=(0, 5) if i % 2 == 0 else (5, 0), pady=(0, 9))
        kart_simgesi(govde, tur).pack(anchor="w")
        sayi = etiket(govde, "—", KART, METIN, 22, True, name=f"istatistik_{i}")
        sayi.pack(anchor="w", pady=(1, 0))
        sayilar.append(sayi)
        etiket(govde, ad, KART, IKINCIL, 12).pack(anchor="w")

    etiket(ana, "Hızlı erişim", boyut=14, kalin=True).pack(anchor="w", pady=(6, 12))
    for kod, ad, aciklama in (
        ("arama", "Akademik Arama", "Akademisyenleri ve çalışma alanlarını bulun."),
        ("graflar", "Graf Yapıları", "Akademik ilişkileri görsel olarak inceleyin."),
        ("sorgular", "Sorgular", "Hazır analiz araçlarını kullanın."),
    ):
        kart, govde = kart_kur(ana, 80, KART)
        kart.pack(fill="x", pady=(0, 12))
        komut = partial(sayfayi_ac, kod)
        dugme = tk.Button(govde, name=f"hizli_{kod}", text="›", command=komut,
                          bg=KART, fg=IKINCIL, activebackground=SECILI, activeforeground=VURGU,
                          font=("Segoe UI", 17), bd=0, padx=11, pady=0, relief="flat")
        dugme.pack(side="right", pady=(7, 0))
        isaret = kart_simgesi(govde, kod)
        isaret.pack(side="left", padx=(0, 8), pady=(7, 0))
        satirlar = tk.Frame(govde, bg=KART)
        satirlar.pack(side="left", fill="x", expand=True, pady=(3, 0))
        baslik = etiket(satirlar, ad, KART, METIN, 12, True)
        baslik.pack(anchor="w")
        bilgi = etiket(satirlar, aciklama, KART, IKINCIL, 11)
        bilgi.pack(anchor="w")

        def tikla(olay, calistir=komut):
            calistir()

        for bilesen in (kart, govde, isaret, satirlar, baslik, bilgi):
            bilesen.configure(cursor="hand2")
            bilesen.bind("<Button-1>", tikla)
    return ana, sayilar
