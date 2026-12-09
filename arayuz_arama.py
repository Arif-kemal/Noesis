"""Kişi 4 sorumluluğu: Akademik arama sistemi.

Akademisyen, üniversite ve çalışma alanı aramalarını, önerileri, filtreleri ve sonuç kartlarını yönetir.
"""

import tkinter as tk
from functools import partial
from operator import itemgetter
from tkinter import ttk

from akademisyen_benzerlik import sorgu_5
from arayuz_duzeni import ARKA_PLAN, IKINCIL, KART, KENARLIK, METIN, SECILI, VURGU, etiket, kart_kur, kart_simgesi
from arayuz_tablo import JACCARD_ACIKLAMASI, sonuc_tablosu
from entegrasyon import TUR_ADLARI, ad_anahtari
from universite_alan import sorgu_6


TURLER = ("akademisyen", "universite", "alan")
GRAF_NUMARALARI = {"akademisyen": 0, "universite": 3, "alan": 2}
TUM_ALANLAR = "Tüm çalışma alanları"
ARAMA_IPUCU = "Aramak için bir isim yazın veya çalışma alanı seçin."


def alan_filtresini_bul(alanlar, girilen):
    if not girilen or girilen == TUM_ALANLAR:
        return ""
    anahtar = ad_anahtari(girilen, "alan")
    eslesenler = []
    for alan in alanlar:
        ad = ad_anahtari(alan, "alan")
        if anahtar == ad:
            return alan
        if anahtar and anahtar in ad:
            eslesenler.append(alan)
    if len(eslesenler) == 1:
        return eslesenler[0]
    raise ValueError("Çalışma alanı filtresi için listeden bir alan seçin.")


def kayitlari_ara(oturum, adlar, tur, girilen, filtre):
    kaynak, _, _, universite_grafi = oturum["graflar"]
    aranan = ad_anahtari(girilen, tur)
    sonuc = []
    for ad in adlar:
        if aranan not in ad_anahtari(ad, tur):
            continue
        if filtre:
            alan_dugumu = ("alan", filtre)
            if tur == "akademisyen" and alan_dugumu not in kaynak.komsular((tur, ad)):
                continue
            if tur == "universite" and alan_dugumu not in universite_grafi.komsular((tur, ad)):
                continue
            if tur == "alan" and ad != filtre:
                continue
        sonuc.append(ad)
    return sonuc


def panel_kur(ust):
    kart, govde = kart_kur(ust, 45, KART)

    def boyutu_ayarla(olay):
        kart.configure(height=olay.height + 23)

    govde.bind("<Configure>", boyutu_ayarla)
    return kart, govde


def kart_metni(ust, metin, renk=METIN, boyut=11, kalin=False):
    yazi = etiket(ust, metin, KART, renk, boyut, kalin, justify="left")
    yazi.pack(fill="x", pady=(0, 5))

    def satira_sigdir(olay):
        yazi.configure(wraplength=max(1, olay.width - 2))

    yazi.bind("<Configure>", satira_sigdir)


def ayir(ust):
    tk.Frame(ust, bg=KENARLIK, height=1).pack(fill="x", pady=(6, 11))


def liste_kur(ust, ad, yukseklik):
    cerceve = tk.Frame(ust, bg=KART)
    liste = tk.Listbox(
        cerceve, name=ad, height=yukseklik, width=1, bg=ARKA_PLAN, fg=METIN,
        selectbackground=SECILI, selectforeground=VURGU, exportselection=False,
        relief="flat", highlightthickness=1, highlightbackground=KENARLIK,
        highlightcolor=VURGU, font=("Segoe UI", 11),
    )
    kaydirma = ttk.Scrollbar(cerceve, orient="vertical", command=liste.yview)
    liste.pack(side="left", fill="both", expand=True)

    def kaydirmayi_goster(ilk, son):
        kaydirma.set(ilk, son)
        if (float(ilk) > 0 or float(son) < 1) and not kaydirma.winfo_manager():
            kaydirma.pack(side="right", fill="y", before=liste)
        elif float(ilk) == 0 and float(son) == 1:
            kaydirma.pack_forget()

    liste.configure(yscrollcommand=kaydirmayi_goster)
    return cerceve, liste


def alan_cubugu(ust, oran):
    cubuk = tk.Canvas(ust, bg=KENARLIK, height=2, highlightthickness=0)
    cubuk.pack(fill="x", pady=(0, 7))
    cizgi = cubuk.create_rectangle(0, 0, 0, 2, fill=VURGU, outline="")

    def olceklendir(olay):
        cubuk.coords(cizgi, 0, 0, olay.width * oran, 2)

    cubuk.bind("<Configure>", olceklendir)


def kayit_kartini_yaz(govde, oturum, tur, ad, universite_alanlari, grafi_ac):
    kaynak, benzerlik, _, universite_grafi = oturum["graflar"]
    ust = tk.Frame(govde, bg=KART)
    ust.pack(fill="x")
    ttk.Button(ust, name="arama_grafina_git", text="Graf bağlantılarını incele",
               command=partial(grafi_ac, GRAF_NUMARALARI[tur], tur, ad)).pack(
                   side="right", anchor="n", padx=(7, 0),
               )
    kart_simgesi(ust, tur).pack(side="left", anchor="n", padx=(0, 8), pady=(3, 0))
    kimlik = tk.Frame(ust, bg=KART)
    kimlik.pack(side="left", fill="x", expand=True)
    kart_metni(kimlik, ad, boyut=14, kalin=True)
    kart_metni(kimlik, "Çalışma alanı" if tur == "alan" else TUR_ADLARI[tur], IKINCIL)
    ayir(govde)
    if tur == "universite":
        kart_metni(govde, "Öne çıkan çalışma alanları", IKINCIL, kalin=True)
        alanlar = universite_alanlari.get(ad, [])
        if not alanlar:
            kart_metni(govde, "Çalışma alanı kaydı bulunamadı.", IKINCIL)
        for alan, sayi in alanlar:
            satir = tk.Frame(govde, bg=KART)
            satir.pack(fill="x", pady=(2, 4))
            etiket(satir, f"{sayi} akademisyen", KART, VURGU).pack(side="right", padx=(6, 0))
            kart_metni(satir, alan)
            alan_cubugu(govde, sayi / alanlar[0][1])
        kart_metni(govde, "Sayı, üniversitede ilgili alanda çalışan akademisyenleri gösterir.", IKINCIL, 10)
    elif tur == "akademisyen":
        kayit = oturum["veri"][ad]
        kart_metni(govde, f"Üniversite · {kayit['universite'] or 'Bilgi yok'}")
        kart_metni(govde, "Çalışma alanları", IKINCIL, kalin=True)
        kart_metni(govde, ", ".join(sorted(kayit["alanlar"])) or "Çalışma alanı kaydı bulunamadı.")
        benzerler = sorted(sorgu_5(benzerlik, ad), key=itemgetter(1), reverse=True)
        if benzerler:
            ayir(govde)
            kart_metni(govde, "En benzer akademisyenler · Jaccard", kalin=True)
            sutunlar = (("Akademisyen", 175, "metin"), ("Jaccard", 85, "skor"), ("Ortaklık", 85, "oran"))
            satirlar = [(isim, skor, skor) for isim, skor in benzerler]
            sonuc_tablosu(govde, sutunlar, satirlar, skor_sutunu=1, ad="arama_benzerlik", yukseklik=5)
            kart_metni(govde, JACCARD_ACIKLAMASI, IKINCIL, 10)
    else:
        dugum = ("alan", ad)
        akademisyenler = sorted(isim for _, isim in kaynak.komsular(dugum))
        universiteler = sorted(universite_grafi.komsular(dugum).items(), key=itemgetter(1), reverse=True)
        kart_metni(govde, f"Üniversiteler · {len(universiteler)} kayıt", IKINCIL, kalin=True)
        for (_, kurum), sayi in universiteler:
            kart_metni(govde, f"{kurum} · {sayi} akademisyen")
        kart_metni(govde, f"Akademisyenler · {len(akademisyenler)} kayıt", IKINCIL, kalin=True)
        for isim in akademisyenler:
            kart_metni(govde, isim)


def akademik_aramayi_kur(sayfa, oturum, grafi_ac):
    """Aramayı hazır oturum üzerinden yapar."""
    kayit_adlari = {
        "akademisyen": sorted(oturum["veri"]),
        "universite": sorted(ad for _, ad in oturum["graflar"][3].dugumler("universite")),
        "alan": sorted(oturum["graflar"][2].dugumler("alan")),
    }
    alanlar = kayit_adlari["alan"]
    universite_alanlari = sorgu_6(oturum["graflar"][3])
    form, govde = panel_kur(sayfa)
    form.pack(fill="x", pady=(0, 13))
    kart_metni(govde, "Arama türü", IKINCIL, kalin=True)
    tur_secimi = ttk.Combobox(govde, name="arama_turu", state="readonly",
                             values=("Akademisyen", "Üniversite", "Çalışma alanı"))
    tur_secimi.current(0)
    tur_secimi.pack(fill="x", pady=(0, 10))
    kart_metni(govde, "İsim", IKINCIL, kalin=True)
    ad_satiri = tk.Frame(govde, bg=KART)
    ad_satiri.pack(fill="x", pady=(0, 9))
    ad = tk.StringVar(govde)
    giris = ttk.Entry(ad_satiri, name="arama_adi", textvariable=ad, font=("Segoe UI", 12))
    giris.pack(side="left", fill="x", expand=True, ipady=4)
    oneri_cercevesi, oneriler = liste_kur(govde, "arama_onerileri", 4)
    filtre_etiketi = etiket(govde, "Çalışma alanı filtresi", KART, IKINCIL, kalin=True)
    filtre_etiketi.pack(anchor="w", pady=(2, 5))
    filtre_metni = tk.StringVar(govde)
    alan_filtresi = ttk.Combobox(govde, name="arama_alan_filtresi", textvariable=filtre_metni,
                                values=[TUM_ALANLAR] + alanlar)
    alan_filtresi.current(0)
    alan_filtresi.pack(fill="x")
    alt = tk.Frame(govde, bg=KART)
    alt.pack(fill="x", pady=(8, 0))
    etiket(alt, "İsim yazarken eşleşen kayıtlar önerilir.", KART, IKINCIL, 10).pack(side="left")

    sonuc_basligi = tk.Frame(sayfa, bg=ARKA_PLAN)
    sonuc_basligi.pack(fill="x", pady=(0, 9))
    etiket(sonuc_basligi, "Arama sonuçları", boyut=14, kalin=True).pack(side="left")
    sayi = etiket(sonuc_basligi, "", renk=IKINCIL, name="arama_sayisi")
    sayi.pack(side="right")
    mesaj = etiket(sayfa, ARAMA_IPUCU, renk=IKINCIL, name="arama_mesaji", wraplength=420, justify="left")
    mesaj.pack(fill="x", pady=(0, 6))
    liste_cercevesi, liste = liste_kur(sayfa, "arama_kayitlari", 7)
    kart, ayrinti = panel_kur(sayfa)
    kayit_govdesi = tk.Frame(ayrinti, name="arama_ayrinti", bg=KART)
    kayit_govdesi.pack(fill="x")

    def sonucu_gizle():
        sayi.configure(text="")
        liste_cercevesi.pack_forget()
        liste.selection_clear(0, "end")
        kart.pack_forget()
        mesaj.pack(fill="x", pady=(0, 6))

    def ayrintiyi_goster(olay=None, secilen=None):
        if secilen is None:
            if not liste.curselection():
                return
            secilen = liste.get(liste.curselection()[0])
        for bilesen in kayit_govdesi.winfo_children():
            bilesen.destroy()
        tur = TURLER[tur_secimi.current()]
        kayit_kartini_yaz(kayit_govdesi, oturum, tur, secilen, universite_alanlari, grafi_ac)
        kart.pack(fill="x", pady=(0, 12))

    def ara(olay=None, secilen=None):
        oneri_cercevesi.pack_forget()
        sonucu_gizle()
        tur = TURLER[tur_secimi.current()]
        girilen = ad.get().strip()
        try:
            filtre = alan_filtresini_bul(alanlar, filtre_metni.get().strip())
        except ValueError as hata:
            mesaj.configure(text=str(hata))
            return "break"
        if not girilen and not filtre:
            mesaj.configure(text=ARAMA_IPUCU)
            return "break"
        adaylar = [secilen] if secilen else kayit_adlari[tur]
        sonuclar = kayitlari_ara(oturum, adaylar, tur, girilen, filtre)
        sayi.configure(text=f"{len(sonuclar)} eşleşme")
        if not sonuclar:
            mesaj.configure(text="Eşleşen kayıt bulunamadı. İsmi veya çalışma alanı filtresini kontrol edin.")
            return "break"
        if len(sonuclar) == 1:
            mesaj.pack_forget()
            ayrintiyi_goster(secilen=sonuclar[0])
        else:
            mesaj.configure(text="Ayrıntıları görmek için bir kayıt seçin.")
            liste.delete(0, "end")
            liste.insert("end", *sonuclar)
            liste_cercevesi.pack(fill="x", pady=(0, 10))
            liste.selection_set(0)
            ayrintiyi_goster()
        return "break"

    def onerileri_guncelle(*_):
        girilen = ad.get().strip()
        oneri_cercevesi.pack_forget()
        if not girilen:
            return
        try:
            filtre = alan_filtresini_bul(alanlar, filtre_metni.get().strip())
        except ValueError:
            return
        tur = TURLER[tur_secimi.current()]
        eslesenler = kayitlari_ara(oturum, kayit_adlari[tur], tur, girilen, filtre)
        if eslesenler:
            oneriler.delete(0, "end")
            oneriler.insert("end", *eslesenler)
            oneriler.configure(height=min(len(eslesenler), 5))
            oneri_cercevesi.pack(fill="x", before=filtre_etiketi, pady=(0, 6))

    def oneriye_gec(olay):
        if oneri_cercevesi.winfo_ismapped():
            oneriler.selection_clear(0, "end")
            oneriler.selection_set(0)
            oneriler.activate(0)
            oneriler.focus_set()
        return "break"

    def oneriyi_sec(olay):
        if olay.type == tk.EventType.ButtonRelease:
            secim = oneriler.nearest(olay.y)
        elif oneriler.curselection():
            secim = oneriler.curselection()[0]
        else:
            return "break"
        secilen = oneriler.get(secim)
        ad.set(secilen)
        giris.focus_set()
        return ara(secilen=secilen)

    def oneriyi_kapat(olay):
        oneri_cercevesi.pack_forget()
        giris.focus_set()
        return "break"

    def filtreyi_daralt(olay):
        if olay.keysym in ("Return", "Escape", "Up", "Down", "Tab"):
            return
        girilen = filtre_metni.get().strip()
        if not girilen or girilen == TUM_ALANLAR:
            eslesenler = alanlar
        else:
            anahtar = ad_anahtari(girilen, "alan")
            eslesenler = [alan for alan in alanlar if anahtar in ad_anahtari(alan, "alan")]
        alan_filtresi.configure(values=[TUM_ALANLAR] + eslesenler)

    def temizle():
        alan_filtresi.configure(values=[TUM_ALANLAR] + alanlar)
        alan_filtresi.current(0)
        ad.set("")
        sonucu_gizle()
        mesaj.configure(text=ARAMA_IPUCU)
        giris.focus_set()

    def arama_secimi_degisti(*_):
        sonucu_gizle()
        mesaj.configure(text=ARAMA_IPUCU)
        onerileri_guncelle()

    ad.trace_add("write", arama_secimi_degisti)
    filtre_metni.trace_add("write", arama_secimi_degisti)
    tur_secimi.bind("<<ComboboxSelected>>", arama_secimi_degisti)
    alan_filtresi.bind("<KeyRelease>", filtreyi_daralt)
    alan_filtresi.bind("<Return>", ara)
    giris.bind("<Return>", ara)
    giris.bind("<Down>", oneriye_gec)
    giris.bind("<Escape>", oneriyi_kapat)
    oneriler.bind("<Return>", oneriyi_sec)
    oneriler.bind("<ButtonRelease-1>", oneriyi_sec)
    oneriler.bind("<Escape>", oneriyi_kapat)
    liste.bind("<<ListboxSelect>>", ayrintiyi_goster)
    ttk.Button(ad_satiri, name="arama_calistir", text="Ara", style="Birincil.TButton",
               command=ara).pack(side="right", padx=(8, 0))
    ttk.Button(alt, name="arama_temizle", text="Temizle", command=temizle).pack(side="right")
