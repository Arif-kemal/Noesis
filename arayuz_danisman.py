"""kişi 4 sorumluluğu danışman önerisi arayüzü

ilgi alanı seçimini üniversite filtresini ve danışman sonuçlarını gösterir"""

import tkinter as tk
from functools import partial
from tkinter import ttk

from akademisyen_alan import karsilastirma_anahtari
from arayuz_arama import alan_cubugu, alan_filtresini_bul, ayir, kart_metni, panel_kur
from arayuz_duzeni import HATA, IKINCIL, KART, SECILI, VURGU, etiket
from arayuz_sorgu import onerili_girdi
from arayuz_tablo import satira_sigdir, sayiyi_goster
from danisman import danisman_oner, danisman_universitesini_bul
from gelismis_danisman import gelismis_danisman_oner


def danisman_kartini_yaz(govde, sira, ad, kurum, skor, eslesen_alanlar, grafi_ac, *, gelismis=False):
    satir = tk.Frame(govde, bg=KART)
    satir.pack(fill="x")
    puan = tk.Frame(satir, bg=KART)
    puan.pack(side="right", padx=(8, 0), anchor="n")
    puan_metni = f"{skor:.2f}/100".replace(".", ",") if gelismis else sayiyi_goster(skor, "skor")
    etiket(puan, puan_metni, KART, VURGU, 15, True,
           name=f"danisman_skor_{sira}").pack(anchor="e")
    if not gelismis:
        etiket(puan, f'{sayiyi_goster(skor, "oran")} ortaklık', KART, IKINCIL, 10).pack(anchor="e")
    etiket(satir, str(sira), KART, IKINCIL, 11).pack(side="left", padx=(0, 8), anchor="n")
    bilgi = tk.Frame(satir, bg=KART)
    bilgi.pack(side="left", fill="x", expand=True)
    alan_basligi = "Eşleşen alanlar" if gelismis else "Ortak alanlar"
    for metin, etiket_adi, kalin in (
        (ad, f"danisman_ad_{sira}", True),
        (kurum or "Üniversite bilgisi bulunmuyor", f"danisman_kurum_{sira}", False),
        (f"{alan_basligi} · " + ", ".join(eslesen_alanlar), f"danisman_ortak_{sira}", False),
    ):
        yazi = etiket(bilgi, metin, KART, boyut=11 if kalin else 10, kalin=kalin,
                      name=etiket_adi, justify="left")
        yazi.pack(fill="x", pady=(0, 3))
        satira_sigdir(yazi)
    ttk.Button(bilgi, text="Graf bağlantılarını incele", name=f"danisman_graf_{sira}",
               command=partial(grafi_ac, 0, "akademisyen", ad)).pack(anchor="w", pady=(1, 6))
    alan_cubugu(govde, skor / 100 if gelismis else skor)
    ayir(govde)


def danisman_ekranini_kur(sayfa, oturum, grafi_ac):
    alanlar = sorted(oturum["graflar"][2].dugumler("alan"))
    universiteler = sorted(oturum["universiteler"])
    secilenler = []
    form, govde = panel_kur(sayfa)
    form.pack(fill="x", pady=(0, 11))
    yontem = ttk.Combobox(govde, name="danisman_yontem", state="readonly",
                          values=("Klasik danışman önerisi", "Gelişmiş danışman önerisi"))
    yontem.current(0)
    yontem.pack(fill="x", pady=(0, 9))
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
    klasik_aciklama = ("Jaccard skoru, ortak alanların birleşik alanlara oranıdır. 0,06 = %6 ortaklık. "
                       "Bu skor akademik başarı veya danışmanlık kalitesi puanı değildir.")
    yazi = etiket(aciklama, klasik_aciklama, SECILI, justify="left")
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

    def onerileri_goster(olay=None):
        sonuc.pack_forget()
        mesaj_yaz("")
        if alan_girisi.get().strip() and not yazilan_alani_ekle():
            return "break"
        if not secilenler:
            mesaj_yaz("Öneri almak için en az bir çalışma alanı seçin.")
            return "break"
        try:
            kurum = danisman_universitesini_bul(universite_girisi.get(), universiteler)
        except ValueError as hata:
            mesaj_yaz(f"Üniversite bulunamadı veya seçim belirsiz.\n{hata}")
            return "break"
        if kurum:
            universite_girisi.delete(0, "end")
            universite_girisi.insert(0, kurum)
        universite_onerilerini_gizle()
        gelismis = yontem.current() == 1
        oner = gelismis_danisman_oner if gelismis else danisman_oner
        try:
            satirlar = oner(oturum["veri"], secilenler, kurum)
        except (OSError, ValueError) as hata:
            mesaj_yaz(str(hata))
            return "break"
        if not satirlar:
            mesaj_yaz("Bu seçimlerle öneri bulunamadı. Çalışma alanlarını veya üniversiteyi değiştirin.", IKINCIL)
            return "break"
        for bilesen in sonuc_govdesi.winfo_children():
            bilesen.destroy()
        kart_metni(sonuc_govdesi, "Önerilen danışmanlar", kalin=True, boyut=14)
        etiket(sonuc_govdesi, f"{len(satirlar)} öneri · Skora göre sıralı", KART, IKINCIL,
               name="danisman_sonuc_sayisi").pack(fill="x")
        ayir(sonuc_govdesi)
        for sira, (ad, kurum, skor, eslesen_alanlar) in enumerate(satirlar, 1):
            danisman_kartini_yaz(sonuc_govdesi, sira, ad, kurum, skor, eslesen_alanlar, grafi_ac, gelismis=gelismis)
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

    def girdi_degisti():
        sonuc.pack_forget()
        mesaj_yaz("")

    def yontem_degisti(olay=None):
        girdi_degisti()
        aciklama_metni = "Gelişmiş puan alan uyumunu ve mevcut yayın verisini özetler."
        yazi.configure(text=aciklama_metni if yontem.current() == 1 else klasik_aciklama)

    yontem.bind("<<ComboboxSelected>>", yontem_degisti)
    _, alan_girisi, alan_adlarini_ayarla, _ = onerili_girdi(
        alan_formu, "danisman_alan", alan_enter, secilince=alani_ekle, degisince=girdi_degisti,
    )
    alan_adlarini_ayarla("İlgi alanlarınız · Çalışma alanı ara", alanlar, "alan")
    _, universite_girisi, universiteleri_ayarla, universite_onerilerini_gizle = onerili_girdi(
        universite_formu, "danisman_universite", onerileri_goster, degisince=girdi_degisti,
    )
    universiteleri_ayarla("Üniversite tercihi · İsteğe bağlı", universiteler, "universite",
                         anahtar_islevi=karsilastirma_anahtari)
    kart_metni(govde, "Üniversite boş bırakılırsa tüm üniversiteler değerlendirilir.", IKINCIL, 10)
    etiketler.bind("<Configure>", etiketleri_yerlestir)
    etiketleri_yenile()

    ttk.Button(govde, text="Uygun danışmanları bul", name="danisman_bul", style="Birincil.TButton",
               command=onerileri_goster).pack(fill="x")
    ttk.Button(govde, text="Tüm seçimleri temizle", name="danisman_temizle",
               command=temizle).pack(anchor="e", pady=(5, 0))
