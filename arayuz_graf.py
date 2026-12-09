"""Kişi 4 sorumluluğu: Graf inceleme ekranı.

Dört graf türünün kartlarını, düğüm seçimini ve bağlantı tablolarını yönetir.
"""

import tkinter as tk
from functools import partial
from tkinter import ttk

from akademisyen_alan import dugum_adi
from arayuz_arama import TUM_ALANLAR, alan_filtresini_bul, kart_metni, kayitlari_ara, liste_kur, panel_kur
from arayuz_duzeni import ARKA_PLAN, HATA, IKINCIL, KART, VURGU, etiket, kart_simgesi
from arayuz_graf_cizim import alt_graf_penceresi_ac
from arayuz_sorgu import onerili_girdi
from arayuz_tablo import jaccard_bilgisi, satira_sigdir, sonuc_tablosu
from entegrasyon import GRAF_ADLARI, GRAF_TURLERI, TUR_ADLARI, ad_anahtari, dugumu_bul


GRAF_BILGILERI = (
    ("Bir akademisyenin hangi çalışma alanlarında araştırma yaptığını gösterir.",
     "Akademisyen ve çalışma alanı", "Akademisyenin çalıştığı alan", "Kenarlar ağırlıksızdır."),
    ("İki akademisyenin çalışma alanlarının benzerliğini gösterir.",
     "Akademisyenler", "Ortak çalışma alanı olan iki akademisyen",
     "Kenar ağırlığı Jaccard skorudur. 0,06, birleşik alanların %6’sının ortak olduğunu ifade eder."),
    ("Birlikte çalışılan araştırma alanlarını gösterir.",
     "Çalışma alanları", "Aynı akademisyenin çalıştığı iki alan",
     "Kenar ağırlığı, iki alanda da çalışan akademisyen sayısıdır."),
    ("Üniversitelerin çalışma alanlarını gösterir.",
     "Üniversite ve çalışma alanı", "Üniversitede çalışılan alan",
     "Kenar ağırlığı, ilgili üniversitede o alanda çalışan akademisyen sayısıdır."),
)


def binlik(sayi):
    return f"{sayi:,}".replace(",", ".")


def baglanti_satirlari(graf, merkez, graf_no):
    """Merkezin tüm bağlantılarını tür veya ham kenar ağırlığıyla verir."""
    komsular = graf.komsular(merkez)
    dugumler = sorted(komsular, key=dugum_adi)
    if graf_no != 0:
        dugumler.sort(key=komsular.get, reverse=True)
    if graf_no == 1:
        sutunlar = (("Akademisyen", 205, "metin"), ("Jaccard", 86, "skor"), ("Ortaklık", 82, "oran"))
        satirlar = [(dugum_adi(d), komsular[d], komsular[d]) for d in dugumler]
    elif graf_no == 0:
        sutunlar = (("Bağlı kayıt", 250, "metin"), ("Düğüm türü", 120, "metin"))
        satirlar = [(dugum_adi(d), TUR_ADLARI[graf.tur(d)]) for d in dugumler]
    else:
        sutunlar = (("Bağlı kayıt", 210, "metin"), ("Akademisyen sayısı", 137, "sayi"))
        satirlar = [(dugum_adi(d), komsular[d]) for d in dugumler]
    return sutunlar, satirlar


def graf_ekranini_kur(sayfa, oturum, sayfanin_ustune_git):
    graflar = oturum["graflar"]
    alanlar = sorted(graflar[2].dugumler("alan"))
    kartlar = tk.Frame(sayfa, bg=ARKA_PLAN)
    inceleme = tk.Frame(sayfa, bg=ARKA_PLAN)
    form, govde = panel_kur(inceleme)
    form.pack(fill="x", pady=(0, 11))

    def kartlara_don():
        inceleme.pack_forget()
        kartlar.pack(fill="x")
        sayfanin_ustune_git()

    ust = tk.Frame(govde, bg=KART)
    ust.pack(fill="x", pady=(0, 5))
    etiket(ust, "Graf inceleme", KART, boyut=14, kalin=True).pack(side="left")
    ttk.Button(ust, name="graf_kartlarina_don", text="← Graf kartları", command=kartlara_don).pack(side="right")
    kart_metni(govde, "Graf türü", IKINCIL, kalin=True)
    graf_secimi = ttk.Combobox(govde, name="graf", state="readonly", values=GRAF_ADLARI)
    graf_secimi.pack(fill="x", pady=(0, 7))
    aciklama = etiket(govde, "", KART, IKINCIL, 10, justify="left")
    aciklama.pack(fill="x", pady=(0, 7))
    satira_sigdir(aciklama)
    secenekler = tk.Frame(govde, bg=KART)
    secenekler.pack(fill="x", pady=(0, 8))
    secenekler.columnconfigure((0, 1), weight=1, uniform="graf_formu")
    etiket(secenekler, "Düğüm türü", KART, IKINCIL, kalin=True).grid(row=0, column=0, sticky="w")
    etiket(secenekler, "Çalışma alanı filtresi", KART, IKINCIL, kalin=True).grid(row=0, column=1, sticky="w")
    tur_secimi = ttk.Combobox(secenekler, name="tur", width=12, state="readonly")
    tur_secimi.grid(row=1, column=0, sticky="ew", padx=(0, 8))
    filtre_metni = tk.StringVar(secenekler)
    filtre = ttk.Combobox(secenekler, name="alan", width=12, textvariable=filtre_metni,
                          values=[TUM_ALANLAR] + alanlar)
    filtre.current(0)
    filtre.grid(row=1, column=1, sticky="ew")

    def turu_al():
        no = graf_secimi.current()
        return GRAF_TURLERI[no][tur_secimi.current()]

    def adaylari_ele(adlar):
        try:
            alan = alan_filtresini_bul(alanlar, filtre_metni.get().strip())
        except ValueError:
            return []
        return kayitlari_ara(oturum, adlar, turu_al(), "", alan)

    def enter_ile_ara(olay):
        ara()
        return "break"

    def merkez_adayi_degisti():
        sonucu_temizle()
        mesaj_yaz("Bağlantıları görmek için bir düğüm seçin.")

    girdi_koku = tk.Frame(govde, bg=KART)
    girdi_koku.pack(fill="x")
    _, giris, girisi_ayarla, onerileri_gizle = onerili_girdi(
        girdi_koku, "graf_arama", enter_ile_ara, adaylari_ele, degisince=merkez_adayi_degisti,
    )
    dugmeler = tk.Frame(govde, bg=KART)
    dugmeler.pack(fill="x")
    bilgi = jaccard_bilgisi(inceleme)
    mesaj = etiket(inceleme, "", renk=IKINCIL, name="graf_mesaji", justify="left")
    mesaj.pack(fill="x", pady=(0, 7))
    satira_sigdir(mesaj)
    aday_cercevesi, aday_listesi = liste_kur(inceleme, "graf_eslesmeleri", 5)
    sonuc, sonuc_govdesi = panel_kur(inceleme)
    merkez = None

    def mesaj_yaz(metin, renk=IKINCIL):
        mesaj.configure(text=metin, fg=renk)

    def sonucu_temizle():
        nonlocal merkez
        merkez = None
        alt_dugmesi.state(["disabled"])
        sonuc.pack_forget()
        aday_cercevesi.pack_forget()

    def baglantilari_goster(dugum):
        nonlocal merkez
        merkez = dugum
        no = graf_secimi.current()
        graf = graflar[no]
        sutunlar, satirlar = baglanti_satirlari(graf, dugum, no)
        mesaj_yaz(f"{dugum_adi(dugum)} · {len(satirlar)} doğrudan bağlantı")
        for bilesen in sonuc_govdesi.winfo_children():
            bilesen.destroy()
        kart_metni(sonuc_govdesi, "Bağlantılar", kalin=True, boyut=14)
        if satirlar:
            sonuc_tablosu(sonuc_govdesi, sutunlar, satirlar, skor_sutunu=1 if no == 1 else None,
                          ad="graf_tablosu", ayrinti=True)
        else:
            kart_metni(sonuc_govdesi, "Bu düğümün doğrudan bağlantısı bulunamadı.", IKINCIL)
        sonuc.pack(fill="x", pady=(0, 8))
        alt_dugmesi.state(["!disabled"])

    def ara():
        onerileri_gizle()
        sonucu_temizle()
        graf = graflar[graf_secimi.current()]
        tur = turu_al()
        try:
            alan = alan_filtresini_bul(alanlar, filtre_metni.get().strip())
            aranan = giris.get().strip()
            if not aranan and not alan:
                raise ValueError("Bir düğüm adı yazın veya çalışma alanı filtresi seçin.")
            adlar = sorted(dugum_adi(dugum) for dugum in graf.dugumler(tur))
            eslesenler = kayitlari_ara(oturum, adlar, tur, aranan, alan)
            anahtar = ad_anahtari(aranan, tur)
            for ad in eslesenler:
                if ad_anahtari(ad, tur) == anahtar:
                    baglantilari_goster(dugumu_bul(graf, tur, ad))
                    return
            if len(eslesenler) == 1:
                baglantilari_goster(dugumu_bul(graf, tur, eslesenler[0]))
            elif eslesenler:
                mesaj_yaz(f"{len(eslesenler)} kayıt eşleşti. Bağlantılarını görmek için birini seçin.")
                aday_listesi.delete(0, "end")
                aday_listesi.insert("end", *eslesenler)
                aday_cercevesi.pack(fill="x", pady=(0, 7))
            else:
                mesaj_yaz("Eşleşen düğüm bulunamadı. Adı veya filtreyi kontrol edin.", HATA)
        except ValueError as hata:
            mesaj_yaz(str(hata), HATA)

    def aday_sec(olay):
        secilen = aday_listesi.curselection()
        if secilen:
            ad = aday_listesi.get(secilen[0])
            giris.delete(0, "end")
            giris.insert(0, ad)
            ara()

    def alt_grafi_ac():
        if merkez is not None:
            no = graf_secimi.current()
            try:
                alt_graf_penceresi_ac(sayfa.winfo_toplevel(), graflar[no], merkez, no, GRAF_ADLARI[no], GRAF_BILGILERI[no][3])
            except (tk.TclError, ValueError, RuntimeError) as hata:
                mesaj_yaz(f"Alt graf çizilemedi: {hata}", HATA)

    ttk.Button(dugmeler, name="ara", text="Bağlantıları göster", style="Birincil.TButton", command=ara).pack(side="left")
    alt_dugmesi = ttk.Button(dugmeler, name="alt_graf", text="Alt grafı çiz", command=alt_grafi_ac)
    alt_dugmesi.pack(side="right")

    def dugum_turu_degisti(olay=None):
        sonucu_temizle()
        no = graf_secimi.current()
        tur = turu_al()
        adlar = sorted(dugum_adi(d) for d in graflar[no].dugumler(tur))
        girisi_ayarla(f"{TUR_ADLARI[tur]} adı", adlar, tur)
        mesaj_yaz("Filtre, merkez seçiminde kullanılır. Seçilen düğümün tüm bağlantıları gösterilir.")

    def graf_degisti(olay=None):
        no = graf_secimi.current()
        amac, _, _, anlam = GRAF_BILGILERI[no]
        aciklama.configure(text=amac + " " + anlam)
        tur_secimi.configure(values=[TUR_ADLARI[tur] for tur in GRAF_TURLERI[no]])
        tur_secimi.current(0)
        bilgi.pack_forget()
        if no == 1:
            bilgi.pack(fill="x", pady=(0, 8), before=mesaj)
        dugum_turu_degisti()

    def incelemeyi_ac(no, tur=None, ad=""):
        kartlar.pack_forget()
        inceleme.pack(fill="x")
        graf_secimi.current(no)
        filtre.current(0)
        graf_degisti()
        if tur in GRAF_TURLERI[no]:
            tur_secimi.current(GRAF_TURLERI[no].index(tur))
            dugum_turu_degisti()
        if ad:
            giris.insert(0, ad)
            ara()
        sayfanin_ustune_git()

    def filtre_yazildi(*_):
        onerileri_gizle()
        merkez_adayi_degisti()

    def filtre_secildi(olay):
        if giris.get().strip() or filtre.current() > 0:
            ara()

    graf_secimi.bind("<<ComboboxSelected>>", graf_degisti)
    tur_secimi.bind("<<ComboboxSelected>>", dugum_turu_degisti)
    filtre_metni.trace_add("write", filtre_yazildi)
    filtre.bind("<<ComboboxSelected>>", filtre_secildi)
    filtre.bind("<Return>", enter_ile_ara)
    aday_listesi.bind("<Return>", aday_sec)
    aday_listesi.bind("<Double-Button-1>", aday_sec)
    for no, (ad, graf, graf_bilgisi) in enumerate(zip(GRAF_ADLARI, graflar, GRAF_BILGILERI)):
        amac, dugumler, kenar, anlam = graf_bilgisi
        kart, govde_kart = panel_kur(kartlar)
        kart.pack(fill="x", pady=(0, 12))
        baslik = tk.Frame(govde_kart, bg=KART)
        baslik.pack(fill="x")
        kart_simgesi(baslik, "graflar").pack(side="left", padx=(0, 7))
        etiket(baslik, ad, KART, boyut=14, kalin=True).pack(side="left")
        metin = f"{binlik(graf.dugum_sayisi())} düğüm · {binlik(graf.kenar_sayisi())} kenar"
        etiket(baslik, metin, KART, VURGU, 10, True, name=f"graf_sayilari_{no}").pack(side="right")
        kart_metni(govde_kart, amac, IKINCIL)
        kart_metni(govde_kart, f"Düğümler · {dugumler}", IKINCIL, 10)
        kart_metni(govde_kart, f"Kenar · {kenar}. {anlam}", IKINCIL, 10)
        ttk.Button(govde_kart, name=f"grafi_kesfet_{no}", text="Grafı keşfet →",
                   command=partial(incelemeyi_ac, no)).pack(fill="x")
    kartlara_don()
    return kartlara_don, incelemeyi_ac
