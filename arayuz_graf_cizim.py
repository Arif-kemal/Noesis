"""Kişi 4 sorumluluğu: Graf çizimi ve görüntüleme araçları.

Alt graf penceresini, görünüm seçimini, yakınlaştırmayı, kaydırmayı ve PNG kaydını yönetir.
"""

import tkinter as tk
from functools import partial
from tkinter import filedialog, ttk

from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

from akademisyen_alan import dugum_adi
from alt_graf import KOMSU_KENAR_ISARETI, KOYU_TUR_RENKLERI, alt_graf_ciz
from arayuz_duzeni import ARKA_PLAN, HATA, HAZIR, IKINCIL, KART, KENARLIK, METIN, SECILI, VURGU, etiket
from arayuz_tablo import satira_sigdir, sonuc_tablosu


def alt_graf_penceresi_ac(pencere, graf, merkez, graf_no, graf_adi, anlam):
    figur = alt_graf_ciz(graf, merkez, agirliklari_goster=graf_no != 0, koyu=True)
    figur.set_figwidth(9.3)
    eksen = figur.axes[0]
    figur_gostergesi = eksen.get_legend()
    komsu_cizimleri = [oge for oge in eksen.get_children() if oge.get_gid() == KOMSU_KENAR_ISARETI]
    figur_gostergesi.set_visible(False)
    ad = dugum_adi(merkez)
    komsular = set(graf.komsular(merkez))
    dugumler = komsular | {merkez}
    kenarlar = [(a, b, w) for a, b, w in graf.kenarlar() if a in dugumler and b in dugumler]
    ust = tk.Toplevel(pencere, bg=ARKA_PLAN)
    ust.title(f"Alt graf · {ad}")
    ust.geometry("980x810")
    ust.minsize(615, 460)

    baslik = tk.Frame(ust, bg=ARKA_PLAN, padx=14, pady=8)
    baslik.pack(fill="x")
    etiket(baslik, "Noesis", renk=VURGU, boyut=18, kalin=True).pack(side="left")
    etiket(baslik, "Graf İnceleme", renk=IKINCIL).pack(side="right")
    tk.Frame(ust, bg=KENARLIK, height=1).pack(fill="x", padx=14)

    bilgi = tk.Frame(ust, bg=ARKA_PLAN, padx=14, pady=8)
    bilgi.pack(fill="x")
    etiket(bilgi, f"{graf_adi} grafı", boyut=15, kalin=True).pack(fill="x")
    merkez_etiketi = etiket(bilgi, f"{ad} · Alt graf", renk=IKINCIL, justify="left")
    merkez_etiketi.pack(fill="x")
    satira_sigdir(merkez_etiketi)
    gorunum_secimi = tk.Frame(bilgi, bg=ARKA_PLAN)
    gorunum_secimi.pack(fill="x", pady=(5, 0))
    secim = tk.StringVar(ust, "tum")
    gorunum_adlari = {"tum": "Tüm kenarlar", "merkez": "Merkez bağlantıları"}

    yorum = tk.Frame(ust, bg=KART, padx=10, pady=6)
    yorum.pack(side="bottom", fill="x", padx=14, pady=(5, 9))
    etiket(yorum, "Bu graf nasıl yorumlanır?", KART, VURGU, 11, True).pack(fill="x")
    aciklama = etiket(yorum, anlam + " Alt graf, merkezi ve doğrudan komşularını gösterir. "
                     "Tüm bağlantıları ve ağırlıklarını Kenar listesi’nde okuyabilirsiniz.",
                     KART, IKINCIL, 10, justify="left")
    aciklama.pack(fill="x", pady=(4, 0))
    satira_sigdir(aciklama)

    panel = tk.Frame(ust, bg=KART)
    panel.pack(fill="both", expand=True, padx=14)
    araclar = tk.Frame(panel, bg=KART, padx=7, pady=6)
    araclar.pack(fill="x")
    durum = etiket(panel, "", KART, HAZIR, 9, name="graf_kayit_durumu")
    durum.pack(side="bottom", fill="x", padx=7)
    tam_gorunum_notu = f"{len(kenarlar)} kenar · Merkez ve komşular arasındaki tüm kenarlar görünür."
    gorunum_notu = etiket(panel, tam_gorunum_notu, KART, IKINCIL, 9)
    gorunum_notu.pack(side="bottom", fill="x", padx=7, pady=(0, 3))

    gosterge = tk.Frame(panel, bg=KART, padx=7, pady=4)
    gosterge.pack(side="bottom", fill="x")
    turler = {graf.tur(dugum) for dugum in [merkez] + list(graf.komsular(merkez))}
    for tur, (tur_adi, renk) in KOYU_TUR_RENKLERI.items():
        if tur in turler:
            etiket(gosterge, "●", KART, renk, 10).pack(side="left", padx=(0, 4))
            etiket(gosterge, tur_adi, KART, IKINCIL, 10).pack(side="left", padx=(0, 12))

    alan = tk.Frame(panel, bg=KART)
    alan.pack(fill="both", expand=True)
    gorunum = tk.Canvas(alan, name="graf_gorunumu", bg=KART, highlightthickness=0)
    dikey = ttk.Scrollbar(alan, orient="vertical", command=gorunum.yview)
    yatay = ttk.Scrollbar(alan, orient="horizontal", style="Sonuc.Horizontal.TScrollbar", command=gorunum.xview)
    def kaydirmayi_goster(cubuk, ilk, son):
        cubuk.set(ilk, son)
        if float(ilk) > 0 or float(son) < 1:
            cubuk.grid()
        else:
            cubuk.grid_remove()

    gorunum.configure(yscrollcommand=partial(kaydirmayi_goster, dikey),
                      xscrollcommand=partial(kaydirmayi_goster, yatay))
    gorunum.grid(row=0, column=0, sticky="nsew")
    dikey.grid(row=0, column=1, sticky="ns")
    yatay.grid(row=1, column=0, sticky="ew")
    alan.rowconfigure(0, weight=1)
    alan.columnconfigure(0, weight=1)
    tuval = FigureCanvasTkAgg(figur, master=gorunum)
    cizim = tuval.get_tk_widget()
    cizim.configure(bg=KART)
    kimlik = gorunum.create_window(0, 0, window=cizim, anchor="nw")
    ilk_dpi = figur.dpi
    en, boy = figur.get_size_inches()
    oran = 1.0
    olcek = etiket(araclar, "%100", KART, IKINCIL, 9)

    def olcegi_ayarla(yeni):
        nonlocal oran
        oran = min(1.75, max(0.55, yeni))
        dpi = ilk_dpi * oran
        figur.set_dpi(dpi)
        genislik, yukseklik = round(en * dpi), round(boy * dpi)
        gorunum.itemconfigure(kimlik, width=genislik, height=yukseklik)
        gorunum.configure(scrollregion=(0, 0, genislik, yukseklik))
        olcek.configure(text=f"%{round(100 * oran)}")
        gorunum.update_idletasks()

    def yakinlastir(katsayi):
        x = sum(gorunum.xview()) / 2
        y = sum(gorunum.yview()) / 2
        olcegi_ayarla(oran * katsayi)
        gorunum.xview_moveto(x - (gorunum.xview()[1] - gorunum.xview()[0]) / 2)
        gorunum.yview_moveto(y - (gorunum.yview()[1] - gorunum.yview()[0]) / 2)

    def sifirla():
        olcegi_ayarla(1.0)
        gorunum.xview_moveto(0)
        gorunen_oran = gorunum.winfo_height() / (boy * ilk_dpi)
        gorunum.yview_moveto(max(0, (1 - gorunen_oran) / 2))

    def gorunumu_degistir():
        tumu = secim.get() == "tum"
        for oge in komsu_cizimleri:
            oge.set_visible(tumu)
        metin = (tam_gorunum_notu if tumu
                 else f"{len(komsular)} doğrudan bağlantı · Tüm kenarlar Kenar listesi’nde.")
        gorunum_notu.configure(text=metin)
        durum.configure(text="")
        tuval.draw()

    for kod, deger in (("graf_tum_kenarlar", "tum"), ("graf_sadece_merkez", "merkez")):
        tk.Radiobutton(gorunum_secimi, name=kod, text=gorunum_adlari[deger],
                       variable=secim, value=deger, indicatoron=False, command=gorunumu_degistir,
                       bg=KART, fg=METIN, selectcolor=SECILI, activebackground=KENARLIK,
                       activeforeground=VURGU, relief="flat", offrelief="flat", bd=0, padx=10, pady=4,
                       font=("Segoe UI", 10, "bold")).pack(side="left", padx=(0, 5))

    def png_kaydet():
        gorunum_adi = gorunum_adlari[secim.get()]
        yol = filedialog.asksaveasfilename(parent=ust, defaultextension=".png",
                                         filetypes=[("PNG görseli", "*.png")],
                                         initialfile=f"noesis-alt-graf-{secim.get()}.png")
        if not yol:
            return
        baslik = eksen.get_title()
        figur_gostergesi.set_visible(True)
        eksen.title.set_text(f"{graf.ad or 'Alt graf'} · {gorunum_adi}")
        try:
            figur.savefig(yol, format="png", dpi=ilk_dpi, metadata={"Title": f"{ad} · {gorunum_adi}"})
            durum.configure(text=f"PNG kaydedildi · {gorunum_adi}", fg=HAZIR)
        except (OSError, ValueError) as hata:
            durum.configure(text=f"PNG kaydedilemedi: {hata}", fg=HATA)
        finally:
            eksen.title.set_text(baslik)
            figur_gostergesi.set_visible(False)

    def kenarlari_goster():
        pencere2 = tk.Toplevel(ust, bg=ARKA_PLAN)
        pencere2.title("Alt grafın kenarları")
        pencere2.geometry("740x475")
        govde = tk.Frame(pencere2, bg=KART, padx=12, pady=12)
        govde.pack(fill="both", expand=True, padx=10, pady=10)
        satirlar = []
        for a, b, w in kenarlar:
            satir = (dugum_adi(a), dugum_adi(b))
            satirlar.append(satir if graf_no == 0 else satir + (w,))
        sutunlar = (("Birinci düğüm", 210, "metin"), ("İkinci düğüm", 210, "metin"))
        if graf_no == 1:
            sutunlar += (("Jaccard", 86, "skor"),)
        elif graf_no != 0:
            sutunlar += (("Akademisyen sayısı", 134, "sayi"),)
        etiket(govde, f"Alt graf · {len(satirlar)} kenar", KART, METIN, 12, True).pack(fill="x", pady=(0, 7))
        sonuc_tablosu(govde, sutunlar, satirlar, skor_sutunu=2 if graf_no == 1 else None,
                      ad="graf_kenar_tablosu", yukseklik=9, ayrinti=True)

    for kod, metin, komut in (
        ("graf_yakinlastir", "Yakınlaştır +", partial(yakinlastir, 1.25)),
        ("graf_uzaklastir", "Uzaklaştır −", partial(yakinlastir, 0.8)),
        ("graf_sifirla", "Sıfırla", sifirla),
    ):
        ttk.Button(araclar, name=kod, text=metin, command=komut).pack(side="left", padx=(0, 5))
    olcek.pack(side="left", padx=(3, 0))
    ttk.Button(araclar, name="graf_png_kaydet", text="PNG kaydet", style="Birincil.TButton",
               command=png_kaydet).pack(side="right")
    ttk.Button(araclar, name="graf_kenarlari", text="Kenar listesi",
               command=kenarlari_goster).pack(side="right", padx=(0, 5))

    def tekerlek(olay):
        gorunum.yview_scroll(-olay.delta // 120, "units")
        return "break"

    def yatay_tekerlek(olay):
        gorunum.xview_scroll(-olay.delta // 120, "units")
        return "break"

    for bilesen in (gorunum, cizim):
        bilesen.bind("<MouseWheel>", tekerlek)
        bilesen.bind("<Shift-MouseWheel>", yatay_tekerlek)
    def ilk_gorunumu_ortala(olay):
        gorunum.unbind("<Configure>")
        gorunum.yview_moveto(max(0, (1 - olay.height / (boy * ilk_dpi)) / 2))

    gorunum.bind("<Configure>", ilk_gorunumu_ortala)
    olcegi_ayarla(1.0)
    return ust
