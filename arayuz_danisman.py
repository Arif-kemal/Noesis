"""Kişi 4 sorumluluğu: İlgi alanı seçimi ve danışman önerisi ekranı."""

import tkinter as tk
from functools import partial
from tkinter import ttk

from arayuz_arama import alan_cubugu, alan_filtresini_bul, ayir, kart_metni, panel_kur
from arayuz_duzeni import HATA, IKINCIL, KART, SECILI, VURGU, etiket
from arayuz_sorgu import onerili_girdi
from arayuz_tablo import satira_sigdir, sayiyi_goster
from danisman import danisman_oner
from entegrasyon import ad_anahtari


def danisman_kartini_yaz(govde, sira, ad, kurum, skor, ortak_alanlar, grafi_ac):
    satir = tk.Frame(govde, bg=KART)
    satir.pack(fill="x")
    puan = tk.Frame(satir, bg=KART)
    puan.pack(side="right", padx=(8, 0), anchor="n")
    etiket(puan, sayiyi_goster(skor, "skor"), KART, VURGU, 15, True,
           name=f"danisman_skor_{sira}").pack(anchor="e")
    etiket(puan, f'{sayiyi_goster(skor, "oran")} ortaklık', KART, IKINCIL, 10).pack(anchor="e")
    etiket(satir, str(sira), KART, IKINCIL, 11).pack(side="left", padx=(0, 8), anchor="n")
    bilgi = tk.Frame(satir, bg=KART)
    bilgi.pack(side="left", fill="x", expand=True)
    for metin, etiket_adi, kalin in (
        (ad, f"danisman_ad_{sira}", True),
        (kurum or "Üniversite bilgisi bulunmuyor", f"danisman_kurum_{sira}", False),
        ("Ortak alanlar · " + ", ".join(ortak_alanlar), f"danisman_ortak_{sira}", False),
    ):
        yazi = etiket(bilgi, metin, KART, boyut=11 if kalin else 10, kalin=kalin,
                      name=etiket_adi, justify="left")
        yazi.pack(fill="x", pady=(0, 3))
        satira_sigdir(yazi)
    ttk.Button(bilgi, text="Graf bağlantılarını incele", name=f"danisman_graf_{sira}",
               command=partial(grafi_ac, 0, "akademisyen", ad)).pack(anchor="w", pady=(1, 6))
    alan_cubugu(govde, skor)
    ayir(govde)


def danisman_ekranini_kur(sayfa, oturum, grafi_ac):
    alanlar = sorted(oturum["graflar"][2].dugumler("alan"))
    universiteler = sorted(oturum["universiteler"])
    secilenler = []
    form, govde = panel_kur(sayfa)
    form.pack(fill="x", pady=(0, 11))
    alan_formu = tk.Frame(govde, bg=KART)
    alan_formu.pack(fill="x")
    etiketler = tk.Frame(govde, bg=KART)
    etiketler.pack(fill="x")
    sayac = etiket(govde, "", KART, IKINCIL, name="danisman_alan_sayisi")
    sayac.pack(fill="x", pady=(0, 8))
    universite_formu = tk.Frame(govde, bg=KART)
    universite_formu.pack(fill="x")
    mesaj = etiket(sayfa, "", renk=HATA, name="danisman_mesaj", justify="left")
    satira_sigdir(mesaj)
    sonuc, sonuc_govdesi = panel_kur(sayfa)

    aciklama = tk.Frame(sayfa, bg=SECILI, padx=13, pady=10)
    aciklama.pack(fill="x", pady=(0, 10))
    etiket(aciklama, "Sonuçları nasıl yorumlamalıyım?", SECILI, VURGU, 12, True).pack(fill="x")
    yazi = etiket(aciklama,
                  "Jaccard skoru, ortak alanların birleşik alanlara oranıdır. 0,06 = %6 ortaklık. "
                  "Bu skor akademik başarı veya danışmanlık kalitesi puanı değildir.",
                  SECILI, justify="left")
    yazi.pack(fill="x", pady=(5, 0))
    satira_sigdir(yazi)

    def mesaj_yaz(metin, renk=HATA):
        mesaj.configure(text=metin, fg=renk)
        if metin:
            mesaj.pack(fill="x", pady=(0, 8), before=aciklama)
        else:
            mesaj.pack_forget()

    def etiketleri_yerlestir(olay=None):
        genislik = max(100, etiketler.winfo_width())
        x, y, satir_yuksekligi = 0, 0, 0
        for dugme in etiketler.winfo_children():
            dugme.configure(wraplength=genislik - 24)
            en = min(dugme.winfo_reqwidth() + 6, genislik)
            boy = dugme.winfo_reqheight() + 5
            if x and x + en > genislik:
                x, y, satir_yuksekligi = 0, y + satir_yuksekligi, 0
            dugme.place(x=x, y=y)
            x += en
            satir_yuksekligi = max(satir_yuksekligi, boy)
        etiketler.configure(height=max(1, y + satir_yuksekligi))

    def etiketleri_yenile():
        for dugme in etiketler.winfo_children():
            dugme.destroy()
        for i, alan in enumerate(secilenler):
            tk.Button(etiketler, name=f"danisman_alan_{i}", text=f"{alan}  ×",
                      bg=SECILI, fg=VURGU, activebackground=SECILI, activeforeground=VURGU,
                      relief="flat", bd=0, padx=9, pady=4, command=partial(alani_kaldir, alan))
        etiketleri_yerlestir()
        sayac.configure(text=f"{len(secilenler)} çalışma alanı seçildi")

    def alani_kaldir(alan):
        secilenler.remove(alan)
        etiketleri_yenile()
        sonuc.pack_forget()
        mesaj_yaz("")

    def alani_ekle(alan):
        if alan in secilenler:
            alan_girisi.delete(0, "end")
            mesaj_yaz("Bu çalışma alanı zaten seçildi.")
            return False
        secilenler.append(alan)
        alan_girisi.delete(0, "end")
        etiketleri_yenile()
        sonuc.pack_forget()
        mesaj_yaz("")
        return True

    def yazilan_alani_ekle():
        try:
            alan = alan_filtresini_bul(alanlar, alan_girisi.get().strip())
        except ValueError:
            alan = ""
        if alan:
            return alani_ekle(alan)
        mesaj_yaz("Çalışma alanı bulunamadı. Önerilerden bir alan seçin.")
        return False

    def alan_enter(olay):
        if alan_girisi.get().strip():
            yazilan_alani_ekle()
        return "break"

    def universiteyi_bul(metin):
        if not metin:
            return None
        anahtar = ad_anahtari(metin, "universite")
        eslesenler = []
        for ad in universiteler:
            kurum = ad_anahtari(ad, "universite")
            if anahtar == kurum:
                return ad
            if anahtar and anahtar in kurum:
                eslesenler.append(ad)
        if len(eslesenler) == 1:
            return eslesenler[0]
        raise ValueError("Üniversite bulunamadı veya birden fazla eşleşme var. Önerilerden bir üniversite seçin.")

    def onerileri_goster(olay=None):
        sonuc.pack_forget()
        mesaj_yaz("")
        if alan_girisi.get().strip() and not yazilan_alani_ekle():
            return "break"
        if not secilenler:
            mesaj_yaz("Öneri almak için en az bir çalışma alanı seçin.")
            return "break"
        try:
            kurum = universiteyi_bul(universite_girisi.get().strip())
        except ValueError as hata:
            mesaj_yaz(str(hata))
            return "break"
        if kurum:
            universite_girisi.delete(0, "end")
            universite_girisi.insert(0, kurum)
        universite_onerilerini_gizle()
        satirlar = danisman_oner(oturum["veri"], secilenler, kurum)
        if not satirlar:
            mesaj_yaz("Bu seçimlerle öneri bulunamadı. Çalışma alanlarını veya üniversiteyi değiştirin.", IKINCIL)
            return "break"
        for bilesen in sonuc_govdesi.winfo_children():
            bilesen.destroy()
        kart_metni(sonuc_govdesi, "Önerilen danışmanlar", kalin=True, boyut=14)
        etiket(sonuc_govdesi, f"{len(satirlar)} öneri · Skora göre sıralı", KART, IKINCIL,
               name="danisman_sonuc_sayisi").pack(fill="x")
        ayir(sonuc_govdesi)
        # Algoritmanın ham Jaccard skoruna göre verdiği sıra korunur.
        for sira, (ad, kurum, skor, ortak_alanlar) in enumerate(satirlar, 1):
            danisman_kartini_yaz(sonuc_govdesi, sira, ad, kurum, skor, ortak_alanlar, grafi_ac)
        sonuc.pack(fill="x", pady=(0, 11), before=aciklama)
        return "break"

    def temizle():
        secilenler.clear()
        alan_girisi.delete(0, "end")
        universite_girisi.delete(0, "end")
        etiketleri_yenile()
        sonuc.pack_forget()
        mesaj_yaz("")
        alan_girisi.focus_set()

    _, alan_girisi, alan_adlarini_ayarla, _ = onerili_girdi(
        alan_formu, "danisman_alan", alan_enter, secilince=alani_ekle,
    )
    alan_adlarini_ayarla("İlgi alanlarınız · Çalışma alanı ara", alanlar, "alan")
    _, universite_girisi, universiteleri_ayarla, universite_onerilerini_gizle = onerili_girdi(
        universite_formu, "danisman_universite", onerileri_goster,
    )
    universiteleri_ayarla("Üniversite tercihi · İsteğe bağlı", universiteler, "universite")
    kart_metni(govde, "Üniversite boş bırakılırsa tüm üniversiteler değerlendirilir.", IKINCIL, 10)
    etiketler.bind("<Configure>", etiketleri_yerlestir)
    etiketleri_yenile()

    ttk.Style(sayfa).configure("Danisman.TButton", background=VURGU, foreground=KART,
                              bordercolor=VURGU, lightcolor=VURGU, darkcolor=VURGU, padding=9)
    ttk.Style(sayfa).map("Danisman.TButton", background=[("active", "#ffb347")], foreground=[("active", KART)])
    ttk.Button(govde, text="Uygun danışmanları bul", name="danisman_bul", style="Danisman.TButton",
               command=onerileri_goster).pack(fill="x")
    ttk.Button(govde, text="Tüm seçimleri temizle", name="danisman_temizle",
               command=temizle).pack(anchor="e", pady=(5, 0))
