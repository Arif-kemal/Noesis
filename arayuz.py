"""Kişi 4 sorumluluğu: Noesis'in Tkinter arayüzü.

Akademisyen, alan veya üniversite aramayı ve on ekip sorgusunu çalıştırmayı sağlar.
Alt grafı ayrı bir pencerede, sorgu sonuçlarını kaydırılabilir alanda gösterir.
"""

import sys
import tkinter as tk
from pathlib import Path

from arayuz_arama import akademik_aramayi_kur
from arayuz_danisman import danisman_ekranini_kur
from arayuz_duzeni import (
    ARKA_PLAN, HATA, HAZIR, IKINCIL, METIN, SECILI, VURGU, YAN_MENU,
    ana_sayfayi_kur, etiket, pencere_duzenini_kur,
)
from arayuz_graf import graf_ekranini_kur
from arayuz_rehber import rehberi_kur
from arayuz_sorgu import sorgu_ekranini_kur
from entegrasyon import eksik_veri_raporu, oturumu_yukle


VARSAYILAN_VERI = Path(__file__).with_name("akademisyenler.json")


def arayuzu_kur(pencere, dosya_yolu=VARSAYILAN_VERI):
    """Pencereyi hazırlar, veriyi ve dört grafı bir kez yükler."""
    pencere.title("Noesis")
    pencere.geometry("980x810")
    pencere.minsize(730, 490)

    def sayfa_sec(kod):
        sayfayi_ac(kod)

    icerik, sayfa_tuvali, gezinme, veri_durumu, durum_noktasi = pencere_duzenini_kur(pencere, sayfa_sec)
    sayfa_basligi = etiket(icerik, "", boyut=18, kalin=True, name="sayfa_basligi")
    sayfa_basligi.pack(fill="x", pady=(0, 12))
    sayfa_bilgisi = etiket(icerik, "", renk=IKINCIL, boyut=12, justify="left")
    sayfa_bilgisi.pack(fill="x", pady=(0, 13))

    def bilginin_genisligini_ayarla(olay):
        sayfa_bilgisi.configure(wraplength=max(1, olay.width - 32))

    icerik.bind("<Configure>", bilginin_genisligini_ayarla, add="+")
    ana, sayilar = ana_sayfayi_kur(icerik, sayfa_sec)
    ana_uyari = etiket(ana, "", renk=VURGU, name="ana_uyari", justify="left", wraplength=440)
    graf_sayfasi = tk.Frame(icerik, bg=ARKA_PLAN)
    akademik_arama = tk.Frame(icerik, bg=ARKA_PLAN)
    sorgu_sayfasi = tk.Frame(icerik, bg=ARKA_PLAN)
    rehber = tk.Frame(icerik, bg=ARKA_PLAN)
    rehberi_kur(rehber)
    danisman = tk.Frame(icerik, bg=ARKA_PLAN)

    ilk_uyari = ""
    etkin_sayfa = None
    graf_kartlarini_goster = None

    def sayfayi_ac(kod):
        nonlocal etkin_sayfa
        if etkin_sayfa == kod:
            return
        etkin_sayfa = kod
        basliklar = {
            "ana": ("Akademik araştırmaları keşfet", "Akademisyenler, üniversiteler ve çalışma alanları arasındaki ilişkileri keşfedin."),
            "arama": ("Akademik Arama", "İsim veya araştırma alanına göre akademik kayıtları bulun."),
            "graflar": ("Graf Yapıları", "İncelemek istediğiniz akademik ilişkiyi seçin."),
            "sorgular": ("Akademik Sorgular", "10 farklı analiz seçeneğiyle akademik verileri inceleyin."),
            "benzerlik": ("Benzerlik Sonuçları", "Üniversitelerin ve akademisyenlerin çalışma alanlarını karşılaştırın."),
            "danisman": ("Danışman Önerisi", "İlgilendiğiniz araştırma alanlarına göre akademisyenleri karşılaştırın."),
            "rehber": ("Kullanım Rehberi", "Noesis’teki kavramları ve analiz sonuçlarını anlayın."),
        }
        baslik, bilgi = basliklar[kod]
        sayfa_basligi.configure(text=baslik)
        sayfa_bilgisi.configure(text=bilgi)
        for ad, dugme in gezinme.items():
            dugme.configure(bg=SECILI if ad == kod else YAN_MENU, fg=VURGU if ad == kod else METIN,
                            font=("Segoe UI", 10, "bold" if ad == kod else "normal"))
        for panel in (ana, akademik_arama, graf_sayfasi, rehber, sorgu_sayfasi, danisman):
            panel.pack_forget()
        if kod == "ana":
            ana.pack(fill="x")
        elif kod == "arama":
            akademik_arama.pack(fill="x")
        elif kod == "danisman":
            danisman.pack(fill="x")
        elif kod == "rehber":
            rehber.pack(fill="x")
        elif kod == "graflar":
            graf_sayfasi.pack(fill="x")
            if graf_kartlarini_goster is not None:
                graf_kartlarini_goster()
        else:
            sorgu_sayfasi.pack(fill="x")
            sorgu_gorunumu_sec(kod)
        sayfa_tuvali.yview_moveto(0)

    def sayfanin_ustune_git():
        sayfa_tuvali.yview_moveto(0)

    def aramadan_grafa_git(graf_no, tur, ad):
        sayfayi_ac("graflar")
        grafi_incele(graf_no, tur, ad)

    sayfayi_ac("ana")

    oturum = None
    try:
        oturum = oturumu_yukle(dosya_yolu)
        alanlar = sorted(oturum["graflar"][2].dugumler("alan"))
        graf_kartlarini_goster, grafi_incele = graf_ekranini_kur(graf_sayfasi, oturum, sayfanin_ustune_git)
        akademik_aramayi_kur(akademik_arama, oturum, aramadan_grafa_git)
        danisman_ekranini_kur(danisman, oturum, aramadan_grafa_git)
        ilk_uyari = eksik_veri_raporu(oturum["veri"])
        degerler = (len(oturum["veri"]), len(oturum["universiteler"]), len(alanlar), len(oturum["graflar"]))
        for etiket_bileseni, deger in zip(sayilar, degerler):
            etiket_bileseni.configure(text=str(deger))
        veri_durumu.configure(text="Veri seti hazır")
        durum_noktasi.itemconfigure("nokta", fill=HAZIR)
    except FileNotFoundError:
        ilk_uyari = f"Veri dosyası bulunamadı: {dosya_yolu}"
    except (OSError, ValueError) as hata:
        ilk_uyari = f"Veri dosyası okunamadı: {dosya_yolu}\n{hata}"
    if veri_durumu["text"] != "Veri seti hazır":
        veri_durumu.configure(text="Veri yüklenemedi")
        durum_noktasi.itemconfigure("nokta", fill=HATA)
        etiket(graf_sayfasi, ilk_uyari, renk=HATA, wraplength=420).pack(anchor="w")
        etiket(danisman, "Danışman önerileri için veri setini yükleyin.", renk=HATA).pack(anchor="w")
        etiket(akademik_arama, "Aramak için veri setini yükleyin.", renk=HATA).pack(anchor="w")
    if ilk_uyari:
        ana_uyari.configure(text=ilk_uyari)
        ana_uyari.pack(fill="x", before=ana.winfo_children()[0], pady=(0, 12))

    sorgu_gorunumu_sec = sorgu_ekranini_kur(sorgu_sayfasi, oturum, ilk_uyari)

def arayuzu_baslat(dosya_yolu=VARSAYILAN_VERI):
    try:
        pencere = tk.Tk()
    except tk.TclError as hata:
        print(f"Noesis penceresi açılamadı: {hata}")
        return 1
    arayuzu_kur(pencere, dosya_yolu)
    pencere.mainloop()
    return 0


if __name__ == "__main__":
    if len(sys.argv) > 2:
        print("Kullanım: python arayuz.py [veri_dosyası]")
        sys.exit(2)
    yol = sys.argv[1] if len(sys.argv) == 2 else VARSAYILAN_VERI
    sys.exit(arayuzu_baslat(yol))
