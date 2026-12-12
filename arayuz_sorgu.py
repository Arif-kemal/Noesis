"""kişi 4 sorumluluğu akademik sorgu ekranları

on sorgunun girişlerini açıklamalarını ve sonuçlarını yönetir"""

import tkinter as tk
from functools import partial
from tkinter import ttk

import akademisyen_alan as akademisyen
import akademisyen_benzerlik as benzerlik
from arayuz_arama import kart_metni, liste_kur, panel_kur
from arayuz_duzeni import HATA, IKINCIL, KART, SECILI, VURGU, etiket
from arayuz_tablo import jaccard_bilgisi, satira_sigdir, sonuc_tablosu
from danisman import danisman_oner
from entegrasyon import ad_anahtari, dugumu_bul
from universite_alan import sorgu_6, sorgu_7, sorgu_9


SORGULAR = (
    ("Akademisyen ve çalışma alanı listelemeleri", "Akademisyenin alanlarını ya da bir alandaki veya üniversitedeki akademisyenleri listeler. Türü seçip ad girin."),
    ("BFS ile en kısa bağlantı", "İki akademisyen arasındaki en az kenarlı yolu bulur. Başlangıç ve hedef akademisyeni seçin."),
    ("Derece merkeziliği", "Akademisyenleri veya alanları bağlantı sayısına göre sıralar. Türü ve isterseniz sonuç sayısını seçin."),
    ("Bağlantılı bileşenler", "Benzerlik grafında kaç grup olduğunu ve en büyük grubun boyutunu gösterir. Giriş gerekmez."),
    ("En benzer 5 akademisyen", "Seçilen akademisyene çalışma alanları en çok benzeyen beş kişiyi gösterir. Bir akademisyen seçin."),
    ("Üniversitelerin en güçlü 5 alanı", "Bir üniversitede en fazla akademisyenin çalıştığı beş alanı listeler. Tüm üniversiteler için adı boş bırakın."),
    ("En benzer üniversite çiftleri", "Üniversiteleri çalışma alanlarının ortaklığına göre karşılaştırır. Giriş gerekmez."),
    ("Farklı üniversitelerdeki benzer akademisyenler", "Farklı kurumlarda çalışıp ortak araştırma alanları olan akademisyen çiftlerini gösterir. Giriş gerekmez."),
    ("Nadir çalışma alanları", "Yalnızca bir veya iki üniversitede bulunan çalışma alanlarını listeler. Giriş gerekmez."),
    ("Danışman önerisi", "İlgi alanlarınıza uyan akademisyenleri sıralar. Birden çok alanı virgülle ayırabilir ve üniversite seçebilirsiniz."),
)
TUR_MENUSU = {"Akademisyen": "akademisyen", "Çalışma alanı": "alan", "Üniversite": "universite"}
SKOR_SUTUNLARI = (("Jaccard", 86, "skor"), ("Ortaklık", 82, "oran"))
ORTAK_ALANLAR = ("Ortak çalışma alanları", 185, "metin")
UNIVERSITE = ("Üniversite", 160, "metin")
ANLAMLAR = {
    2: "BFS mesafesi, en kısa bağlantıdaki kenar sayısıdır.",
    3: "Derece, bir düğümün doğrudan bağlantı sayısıdır.",
    4: "Bağlantılı bileşen, birbirine ulaşabilen düğümlerin oluşturduğu gruptur.",
    6: "Üniversite–Alan ağırlığı, ilgili alanda çalışan akademisyen sayısıdır.",
    9: "Nadir alan, yalnızca bir veya iki üniversitede bulunan çalışma alanıdır.",
}


def sorgu_verisini_hazirla(oturum, no, ad, ikinci, tur):
    """sorgudan gelen sonuçları tablo başlıklarına ve sıralamaya uygun ham satırlara çevirir"""
    kaynak, benzerlik_grafi, _, kurum_grafi = oturum["graflar"]
    veri = oturum["veri"]
    ek = ""
    skor_sutunu = None
    if no == 1:
        if tur == "universite":
            ad = akademisyen.dugum_adi(dugumu_bul(kurum_grafi, tur, ad))
            sonuc = akademisyen.universitedeki_hocalar(oturum["universiteler"], ad)
        else:
            ad = akademisyen.dugum_adi(dugumu_bul(kaynak, tur, ad))
            if tur == "alan":
                sonuc = akademisyen.alandaki_hocalar(kaynak, ad)
            else:
                sonuc = akademisyen.hocanin_alanlari(kaynak, ad)
        sutunlar = (("Çalışma alanı" if tur == "akademisyen" else "Akademisyen", 285, "metin"),)
        satirlar = [(isim,) for isim in sonuc]
    elif no == 2:
        baslangic = akademisyen.dugum_adi(dugumu_bul(kaynak, "akademisyen", ad))
        hedef = akademisyen.dugum_adi(dugumu_bul(kaynak, "akademisyen", ikinci))
        yol = akademisyen.en_kisa_yol(kaynak, baslangic, hedef)
        sutunlar = (("Düğüm", 260, "metin"), ("Başlangıçtan uzaklık", 155, "sayi"))
        satirlar = [(isim, i) for i, isim in enumerate(yol)]
        ek = f"BFS mesafesi · {len(yol)-1} kenar" if yol else "Bu iki akademisyen arasında bağlantı yok."
    elif no == 3:
        try:
            adet = int(ad or "10")
        except ValueError:
            raise ValueError("Sonuç sayısı bir tam sayı olmalı.") from None
        fonksiyon = akademisyen.en_kalabalik_alanlar if tur == "alan" else akademisyen.en_cok_alanli_hocalar
        sutunlar = (("Akademisyen / çalışma alanı", 260, "metin"), ("Derece", 85, "sayi"))
        satirlar = fonksiyon(kaynak, adet)
    elif no == 4:
        adet, en_buyuk = benzerlik.sorgu_4(benzerlik_grafi)
        sutunlar = (("Ölçüm", 295, "metin"), ("Sayı", 85, "sayi"))
        satirlar = [("Bileşen sayısı", adet), ("En büyük bileşendeki akademisyenler", en_buyuk)]
    elif no == 5:
        dugum = dugumu_bul(benzerlik_grafi, "akademisyen", ad)
        sutunlar = (("Akademisyen", 190, "metin"),) + SKOR_SUTUNLARI + (UNIVERSITE, ORTAK_ALANLAR)
        skor_sutunu = 1
        satirlar = []
        for isim, skor in benzerlik.sorgu_5(benzerlik_grafi, dugum):
            ortak = veri[dugum]["alanlar"] & veri[isim]["alanlar"]
            satirlar.append((isim, skor, skor, veri[isim]["universite"] or "Bilgi yok", ", ".join(sorted(ortak))))
    elif no == 6:
        universite_alanlari = sorgu_6(kurum_grafi)
        if ad:
            ad = akademisyen.dugum_adi(dugumu_bul(kurum_grafi, "universite", ad))
            sutunlar = (("Çalışma alanı", 290, "metin"), ("Akademisyen sayısı", 145, "sayi"))
            satirlar = universite_alanlari[ad]
            ek = ad if satirlar else f"{ad} · Çalışma alanı bulunamadı."
        else:
            sutunlar = (UNIVERSITE, ("Çalışma alanı", 190, "metin"), ("Akademisyen sayısı", 145, "sayi"))
            satirlar = []
            for kurum, alanlar in universite_alanlari.items():
                if not alanlar:
                    satirlar.append((kurum, "Çalışma alanı bulunamadı.", 0))
                for alan, sayi in alanlar:
                    satirlar.append((kurum, alan, sayi))
    elif no == 7:
        sutunlar = (("Üniversite çifti", 355, "metin"),) + SKOR_SUTUNLARI + (ORTAK_ALANLAR,)
        skor_sutunu = 1
        satirlar = []
        for a, b, skor in sorgu_7(kurum_grafi):
            ortak = kurum_grafi.komsular(("universite", a)).keys() & kurum_grafi.komsular(("universite", b)).keys()
            satirlar.append((f"{a} / {b}", skor, skor, ", ".join(sorted(alan for _, alan in ortak)) or "—"))
    elif no == 8:
        sutunlar = (("Akademisyen çifti", 270, "metin"),) + SKOR_SUTUNLARI + (("Üniversiteler", 240, "metin"), ORTAK_ALANLAR)
        skor_sutunu = 1
        satirlar = []
        for a, b, skor in benzerlik.sorgu_8(benzerlik_grafi, veri):
            ortak = veri[a]["alanlar"] & veri[b]["alanlar"]
            kurumlar = f"{veri[a]['universite']} / {veri[b]['universite']}"
            satirlar.append((f"{a} / {b}", skor, skor, kurumlar, ", ".join(sorted(ortak))))
    elif no == 9:
        sutunlar = (("Çalışma alanı", 210, "metin"), ("Üniversite sayısı", 135, "sayi"), ("Üniversiteler", 245, "metin"))
        satirlar = [(alan, sayi, ", ".join(kurumlar)) for alan, sayi, kurumlar in sorgu_9(kurum_grafi)]
    else:
        alanlar = [alan.strip() for alan in ad.split(",") if alan.strip()]
        if not alanlar:
            raise ValueError("En az bir ilgi alanı girin.")
        sutunlar = (("Akademisyen", 185, "metin"),) + SKOR_SUTUNLARI + (UNIVERSITE, ORTAK_ALANLAR)
        skor_sutunu = 1
        satirlar = [(isim, skor, skor, kurum or "Bilgi yok", ", ".join(ortak))
                    for isim, kurum, skor, ortak in danisman_oner(veri, alanlar, ikinci)]
        if not satirlar:
            ek = "Eşleşen danışman bulunamadı."
    return sutunlar, satirlar, skor_sutunu, ek


def onerili_girdi(ust, ad, calistir, adaylari_ele=None, *, secilince=None, degisince=None):
    alan = tk.Frame(ust, bg=KART)
    baslik = etiket(alan, "", KART, IKINCIL, kalin=True)
    baslik.pack(fill="x", pady=(0, 4))
    deger = tk.StringVar(alan)
    giris = ttk.Entry(alan, name=ad, textvariable=deger)
    giris.pack(fill="x", ipady=2)
    cerceve, oneriler = liste_kur(alan, ad + "_onerileri", 4)
    adaylar, tur, coklu, ozel_anahtar = [], "", False, None

    def gizle():
        cerceve.pack_forget()

    def onerileri_yaz(*_):
        gizle()
        metin = deger.get().rsplit(",", 1)[-1].strip() if coklu else deger.get().strip()
        if not adaylar or not metin:
            return
        anahtari_al = ozel_anahtar or partial(ad_anahtari, tur=tur)
        anahtar = anahtari_al(metin)
        eslesenler = [isim for isim in adaylar if anahtar and anahtar in anahtari_al(isim)]
        if adaylari_ele is not None:
            eslesenler = adaylari_ele(eslesenler)
        if eslesenler:
            oneriler.delete(0, "end")
            oneriler.insert("end", *eslesenler)
            oneriler.configure(height=min(4, len(eslesenler)))
            cerceve.pack(fill="x", pady=(3, 0))

    def listeye_gec(olay):
        if cerceve.winfo_ismapped():
            oneriler.selection_clear(0, "end")
            oneriler.selection_set(0)
            oneriler.activate(0)
            oneriler.focus_set()
        return "break"

    def oneriyi_al(olay):
        if olay.type == tk.EventType.ButtonRelease:
            secim = oneriler.nearest(olay.y)
        elif oneriler.curselection():
            secim = oneriler.curselection()[0]
        else:
            return "break"
        secilen = oneriler.get(secim)
        onceki = deger.get()
        if coklu and "," in onceki:
            secilen = onceki.rsplit(",", 1)[0] + ", " + secilen
        deger.set(secilen)
        if secilince is not None:
            secilince(secilen)
        giris.icursor("end")
        giris.focus_set()
        gizle()
        return "break"

    def ayarla(etiket_metni, isimler=(), kayit_turu="", coklu_alan=False, *, anahtar_islevi=None):
        nonlocal adaylar, tur, coklu, ozel_anahtar
        adaylar, tur, coklu = isimler, kayit_turu, coklu_alan
        ozel_anahtar = anahtar_islevi
        deger.set("")
        baslik.configure(text=etiket_metni)
        if etiket_metni:
            alan.pack(fill="x", pady=(0, 9))

    def girdi_degisti(*_):
        if degisince is not None:
            degisince()
        onerileri_yaz()

    deger.trace_add("write", girdi_degisti)
    giris.bind("<Down>", listeye_gec)
    giris.bind("<Return>", calistir)
    oneriler.bind("<Return>", oneriyi_al)
    oneriler.bind("<ButtonRelease-1>", oneriyi_al)
    return alan, giris, ayarla, gizle


def sorgu_ekranini_kur(sayfa, oturum, uyari=""):
    """sorgu ve benzerlik sayfaları aynı ekranı kullanır"""
    graf = oturum["graflar"][3] if oturum is not None else None
    adlar = {
        "akademisyen": sorted(oturum["veri"]) if oturum is not None else [],
        "universite": sorted(ad for _, ad in graf.dugumler("universite")) if graf is not None else [],
        "alan": sorted(ad for _, ad in graf.dugumler("alan")) if graf is not None else [],
    }
    bilgi = jaccard_bilgisi(sayfa)
    form, govde = panel_kur(sayfa)
    form.pack(fill="x", pady=(0, 13))
    kart_metni(govde, "Analiz seçimi", IKINCIL, kalin=True)
    secim = ttk.Combobox(govde, name="sorgu", state="readonly")
    secim.pack(fill="x", pady=(0, 8))
    aciklama = tk.Frame(govde, bg=SECILI, padx=9, pady=7)
    aciklama.pack(fill="x", pady=(0, 9))
    etiket(aciklama, "Bu sorgu ne işe yarar?", SECILI, VURGU, 10, True).pack(fill="x")
    ipucu = etiket(aciklama, "", SECILI, IKINCIL, 10, justify="left")
    ipucu.pack(fill="x", pady=(4, 0))
    satira_sigdir(ipucu)
    tur_alani = tk.Frame(govde, bg=KART)
    etiket(tur_alani, "Kayıt türü · zorunlu", KART, IKINCIL, kalin=True).pack(fill="x", pady=(0, 4))
    tur_secimi = ttk.Combobox(tur_alani, name="sorgu_turu", state="readonly")
    tur_secimi.pack(fill="x")
    girdi_alani = tk.Frame(govde, bg=KART)
    girdi_alani.pack(fill="x")

    def enter_ile_calistir(olay):
        return calistir(olay)

    def girdiyi_guncelle():
        sonuc.pack_forget()
        mesaj_yaz(uyari)

    ad_alani, ad, adi_ayarla, ad_onerilerini_gizle = onerili_girdi(
        girdi_alani, "ad", enter_ile_calistir, degisince=girdiyi_guncelle,
    )
    ikinci_alani, ikinci, ikinciyi_ayarla, ikinci_onerileri_gizle = onerili_girdi(
        girdi_alani, "ikinci", enter_ile_calistir, degisince=girdiyi_guncelle,
    )
    mesaj = etiket(sayfa, uyari, renk=HATA, name="sorgu_mesaji", justify="left")
    satira_sigdir(mesaj)
    sonuc, sonuc_govdesi = panel_kur(sayfa)

    def mesaj_yaz(metin):
        mesaj.configure(text=metin)
        if metin:
            mesaj.pack(fill="x")
        else:
            mesaj.pack_forget()

    def sorgu_no():
        return int(secim.get().split(".", 1)[0])

    def girdileri_ayarla(olay=None):
        no = sorgu_no()
        ad_alani.pack_forget()
        ikinci_alani.pack_forget()
        girdi_alani.pack_forget()
        tur = TUR_MENUSU.get(tur_secimi.get(), "")
        alan = {1: tur, 2: "akademisyen", 5: "akademisyen", 6: "universite", 10: "alan"}.get(no, "")
        basliklar = {
            1: ("Ad · zorunlu", ""), 2: ("Başlangıç akademisyeni · zorunlu", "Hedef akademisyen · zorunlu"),
            3: ("Sonuç sayısı · isteğe bağlı (varsayılan 10)", ""), 5: ("Akademisyen · zorunlu", ""),
            6: ("Üniversite · isteğe bağlı", ""), 10: ("İlgi alanları · zorunlu", "Üniversite · isteğe bağlı"),
        }
        birinci_baslik, ikinci_baslik = basliklar.get(no, ("", ""))
        if birinci_baslik:
            girdi_alani.pack(fill="x", before=dugme)
        adi_ayarla(birinci_baslik, adlar.get(alan, []), alan, no == 10)
        ikinci_tur = "universite" if no == 10 else "akademisyen"
        ikinciyi_ayarla(ikinci_baslik, adlar[ikinci_tur], ikinci_tur,
                        anahtar_islevi=akademisyen.karsilastirma_anahtari if no == 10 else None)

    def calistir(olay=None):
        if oturum is None:
            return "break"
        no = sorgu_no()
        sonuc.pack_forget()
        mesaj_yaz("")
        ad_onerilerini_gizle()
        ikinci_onerileri_gizle()
        birinci, hedef = ad.get().strip(), ikinci.get().strip()
        if (no in (1, 2, 5, 10) and not birinci) or (no == 2 and not hedef):
            mesaj_yaz("Zorunlu giriş alanlarını doldurun.")
            return "break"
        try:
            sutunlar, satirlar, skor_sutunu, ek = sorgu_verisini_hazirla(
                oturum, no, birinci, hedef, TUR_MENUSU.get(tur_secimi.get(), ""),
            )
        except ValueError as hata:
            mesaj_yaz(str(hata))
            return "break"
        for bilesen in sonuc_govdesi.winfo_children():
            bilesen.destroy()
        kart_metni(sonuc_govdesi, f"Sonuçlar · {len(satirlar)} kayıt", kalin=True, boyut=14)
        if ek:
            kart_metni(sonuc_govdesi, ek, IKINCIL)
        if no in ANLAMLAR:
            kart_metni(sonuc_govdesi, ANLAMLAR[no], IKINCIL, 10)
        if satirlar:
            sonuc_tablosu(sonuc_govdesi, sutunlar, satirlar, skor_sutunu, ayrinti=True)
        else:
            kart_metni(sonuc_govdesi, "Gösterilecek sonuç bulunamadı.", IKINCIL)
        sonuc.pack(fill="x", pady=(6, 10))
        return "break"

    def sorgu_degisti(olay=None):
        no = sorgu_no()
        sonuc.pack_forget()
        mesaj_yaz(uyari)
        ipucu.configure(text=SORGULAR[no-1][1])
        tur_alani.pack_forget()
        if no in (1, 3):
            turler = tuple(TUR_MENUSU) if no == 1 else tuple(TUR_MENUSU)[:2]
            tur_secimi.configure(values=turler)
            tur_secimi.current(0)
            tur_alani.pack(fill="x", pady=(0, 8), before=girdi_alani)
        bilgi.pack_forget()
        if no in (5, 7, 8, 10):
            bilgi.pack(fill="x", pady=(0, 12), before=form)
        girdileri_ayarla()

    def kayit_turu_degisti(olay):
        sonuc.pack_forget()
        mesaj_yaz(uyari)
        girdileri_ayarla()

    dugme = ttk.Button(govde, name="calistir", text="Sorguyu çalıştır",
                       style="Birincil.TButton", command=calistir)
    dugme.pack(fill="x")
    if oturum is None:
        dugme.state(["disabled"])
    secim.bind("<<ComboboxSelected>>", sorgu_degisti)
    tur_secimi.bind("<<ComboboxSelected>>", kayit_turu_degisti)

    def gorunumu_sec(sayfa_adi):
        numaralar, varsayilan = tuple(range(1, 11)), 6
        if sayfa_adi == "benzerlik":
            numaralar, varsayilan = (5, 7, 8), 7
        secim.configure(values=[f"{no}. {SORGULAR[no-1][0]}" for no in numaralar])
        secim.current(numaralar.index(varsayilan))
        sorgu_degisti()
        if sayfa_adi == "benzerlik" and oturum is not None:
            calistir()

    gorunumu_sec("sorgular")
    return gorunumu_sec
