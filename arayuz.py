"""Kişi 4 sorumluluğu: Noesis'in Tkinter arayüzü.

Akademisyen, alan veya üniversite aramayı ve on ekip sorgusunu çalıştırmayı sağlar.
Alt grafı ayrı bir pencerede, sorgu sonuçlarını kaydırılabilir alanda gösterir.
"""

import sys
import tkinter as tk
from pathlib import Path
from tkinter import ttk

from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

from akademisyen_alan import dugum_adi
from alt_graf import alt_graf_ciz
from arayuz_arama import akademik_aramayi_kur
from arayuz_duzeni import (
    ARKA_PLAN, HATA, HAZIR, IKINCIL, KART, KENARLIK, METIN, SECILI, VURGU, YAN_MENU,
    ana_sayfayi_kur, etiket, pencere_duzenini_kur,
)
from arayuz_sorgu import sorgu_ekranini_kur
from arayuz_tablo import JACCARD_ACIKLAMASI, satira_sigdir
from entegrasyon import (
    GRAF_ADLARI, GRAF_TURLERI, TUR_ADLARI, dugumu_bul,
    eksik_veri_raporu, graf_aramasi, oturumu_yukle,
)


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
    calisma = ttk.Frame(icerik)
    akademik_arama = tk.Frame(icerik, bg=ARKA_PLAN)
    sorgu_sayfasi = tk.Frame(icerik, bg=ARKA_PLAN)
    rehber = tk.Frame(icerik, bg=ARKA_PLAN)
    for bilgi in (
        "Akademik Arama’da grafı ve arama türünü seçip ad girin.",
        "Graf Yapıları’nda bir düğümün bağlantılarını arayın veya alt grafını çizin.",
        "Sorgular’da bir analiz seçin ve görünen alanları doldurun.",
    ):
        etiket(rehber, bilgi, renk=METIN, wraplength=440, justify="left").pack(fill="x", pady=(0, 12))

    arama_grubu = ttk.Frame(calisma)
    arama_grubu.pack(fill="x", pady=(0, 10))
    arama = ttk.Frame(arama_grubu)
    arama.pack(fill="x", pady=(10, 4))
    arama_girisi = ttk.Entry(arama, name="arama", font=("Segoe UI", 13))
    arama_girisi.pack(side="left", fill="x", expand=True, ipady=5)
    secenekler = ttk.Frame(arama_grubu)
    secenekler.pack(fill="x", pady=(4, 10))
    for sutun, baslik, agirlik in ((0, "Çalışma alanı", 2), (1, "Arama türü", 1), (2, "Graf", 2)):
        ttk.Label(secenekler, text=baslik).grid(row=0, column=sutun, sticky="w", padx=(0, 6))
        secenekler.columnconfigure(sutun, weight=agirlik)
    alan_secimi = ttk.Combobox(secenekler, name="alan", state="readonly", width=1)
    alan_secimi.grid(row=1, column=0, sticky="ew", padx=(0, 8))
    tur_secimi = ttk.Combobox(secenekler, name="tur", state="readonly", width=1)
    tur_secimi.grid(row=1, column=1, sticky="ew", padx=(0, 8))
    graf_secimi = ttk.Combobox(secenekler, name="graf", state="readonly", values=GRAF_ADLARI, width=1)
    graf_secimi.grid(row=1, column=2, sticky="ew")
    graf_secimi.current(0)
    graf_aciklamasi = etiket(arama_grubu, "", renk=IKINCIL, boyut=10, justify="left")
    satira_sigdir(graf_aciklamasi)

    sonuc_cercevesi = ttk.Frame(calisma)
    sonuc_cercevesi.pack(fill="both", expand=True)
    ttk.Label(sonuc_cercevesi, text="Sonuçlar").pack(anchor="w", pady=(2, 5))
    sonuc_alani = tk.Text(
        sonuc_cercevesi, name="sonuc", height=13, width=1, wrap="word", state="disabled",
        bg=KART, fg=METIN, selectbackground=SECILI, selectforeground=VURGU,
        relief="flat", highlightthickness=1, highlightbackground=KENARLIK,
        padx=10, pady=8, font=("Segoe UI", 10),
    )
    sonuc_kaydirma = ttk.Scrollbar(sonuc_cercevesi, orient="vertical", command=sonuc_alani.yview)
    sonuc_alani.configure(yscrollcommand=sonuc_kaydirma.set)
    sonuc_kaydirma.pack(side="right", fill="y")
    sonuc_alani.pack(fill="both", expand=True)
    dugmeler = ttk.Frame(arama_grubu)
    dugmeler.pack(fill="x", pady=(2, 0))

    ilk_uyari = ""
    etkin_sayfa = None

    def sayfayi_ac(kod):
        nonlocal etkin_sayfa
        if etkin_sayfa == kod:
            return
        etkin_sayfa = kod
        basliklar = {
            "ana": ("Akademik araştırmaları keşfet", "Akademisyenler, üniversiteler ve çalışma alanları arasındaki ilişkileri keşfedin."),
            "arama": ("Akademik Arama", "İsim veya araştırma alanına göre akademik kayıtları bulun."),
            "graflar": ("Graf Yapıları", "Graf türünü seçin, bir düğüm arayın ve bağlantılarını inceleyin."),
            "sorgular": ("Akademik Sorgular", "10 farklı analiz seçeneğiyle akademik verileri inceleyin."),
            "benzerlik": ("Benzerlik Sonuçları", "Üniversitelerin ve akademisyenlerin çalışma alanlarını karşılaştırın."),
            "danisman": ("Danışman Önerisi", "İlgi alanlarınıza uygun akademisyenleri bulun."),
            "rehber": ("Kullanım Rehberi", "Noesis’te arama, sorgu ve alt graf çizimini kullanın."),
        }
        baslik, bilgi = basliklar[kod]
        sayfa_basligi.configure(text=baslik)
        sayfa_bilgisi.configure(text=bilgi)
        for ad, dugme in gezinme.items():
            dugme.configure(bg=SECILI if ad == kod else YAN_MENU, fg=VURGU if ad == kod else METIN,
                            font=("Segoe UI", 10, "bold" if ad == kod else "normal"))
        for panel in (ana, akademik_arama, calisma, rehber, sorgu_sayfasi):
            panel.pack_forget()
        if kod == "ana":
            ana.pack(fill="x")
        elif kod == "arama":
            akademik_arama.pack(fill="x")
        elif kod == "rehber":
            rehber.pack(fill="x")
        elif kod == "graflar":
            calisma.pack(fill="x")
            sonucu_yaz(ilk_uyari)
        else:
            sorgu_sayfasi.pack(fill="x")
            sorgu_gorunumu_sec(kod)
        sayfa_tuvali.yview_moveto(0)

    def sonucu_yaz(metin):
        sonuc_alani.configure(state="normal")
        sonuc_alani.delete("1.0", "end")
        sonuc_alani.insert("1.0", metin)
        sonuc_alani.yview_moveto(0)
        sonuc_alani.configure(state="disabled")

    def arama_turlerini_goster(olay=None):
        graf_no = graf_secimi.current()
        turler = GRAF_TURLERI[graf_no]
        tur_secimi.configure(values=[TUR_ADLARI[tur] for tur in turler])
        tur_secimi.current(0)
        aciklamalar = {
            1: JACCARD_ACIKLAMASI,
            2: "Alan–Alan ağırlığı, iki alanı birlikte çalışan akademisyen sayısıdır.",
            3: "Üniversite–Alan ağırlığı, ilgili alanda çalışan akademisyen sayısıdır.",
        }
        if graf_no in aciklamalar:
            graf_aciklamasi.configure(text=aciklamalar[graf_no])
            graf_aciklamasi.pack(fill="x", before=dugmeler, pady=(0, 5))
        else:
            graf_aciklamasi.pack_forget()

    def aramayi_goster(olay=None):
        graf_no = graf_secimi.current()
        tur = etiket_turleri[tur_secimi.get()]
        alan = alan_secimi.get() if alan_secimi.current() > 0 else ""
        try:
            satirlar = graf_aramasi(oturum, graf_no, tur, arama_girisi.get().strip(), alan)
            sonucu_yaz("\n".join(satirlar))
        except ValueError as hata:
            sonucu_yaz(str(hata))

    def aramadan_grafa_git(graf_no, tur, ad):
        sayfayi_ac("graflar")
        graf_secimi.current(graf_no)
        arama_turlerini_goster()
        tur_secimi.set(TUR_ADLARI[tur])
        alan_secimi.current(0)
        arama_girisi.delete(0, "end")
        arama_girisi.insert(0, ad)
        aramayi_goster()

    def alt_grafi_goster():
        graf_no = graf_secimi.current()
        tur = etiket_turleri[tur_secimi.get()]
        graf = oturum["graflar"][graf_no]
        ad = arama_girisi.get().strip()
        if not ad and tur == "alan" and alan_secimi.current() > 0:
            ad = alan_secimi.get()

        cizim_penceresi = None
        try:
            dugum = dugumu_bul(graf, tur, ad)
            figur = alt_graf_ciz(graf, dugum, agirliklari_goster=graf_no != 0)
            figur.set_figwidth(10)
            cizim_penceresi = tk.Toplevel(pencere)
            cizim_penceresi.title(f"Alt graf · {dugum_adi(dugum)}")
            cizim_penceresi.geometry("1020x720")
            # Büyük grafı sıkıştırmadan, tuvali kaydırılabilir alana yerleştir.
            gorunum = tk.Canvas(cizim_penceresi, name="graf_gorunumu", highlightthickness=0, bg="white")
            dikey = ttk.Scrollbar(cizim_penceresi, orient="vertical", command=gorunum.yview)
            yatay = ttk.Scrollbar(cizim_penceresi, orient="horizontal", command=gorunum.xview)
            gorunum.configure(yscrollcommand=dikey.set, xscrollcommand=yatay.set)
            dikey.pack(side="right", fill="y")
            yatay.pack(side="bottom", fill="x")
            gorunum.pack(fill="both", expand=True)
            tuval = FigureCanvasTkAgg(figur, master=gorunum)
            tuval.draw()
            cizim = tuval.get_tk_widget()
            gorunum.create_window(0, 0, window=cizim, anchor="nw")
            gorunum.configure(scrollregion=gorunum.bbox("all"))
            cizim_penceresi.update_idletasks()
            yukseklik = cizim.winfo_height()
            fark = yukseklik - gorunum.winfo_height()
            if fark > 0:
                gorunum.yview_moveto(fark / (2 * yukseklik))
        except (tk.TclError, ValueError, RuntimeError) as hata:
            if cizim_penceresi is not None:
                cizim_penceresi.destroy()
            sonucu_yaz(f"Alt graf çizilemedi: {hata}")

    ara = ttk.Button(arama, name="ara", text="Ara", style="Birincil.TButton", command=aramayi_goster)
    ara.pack(side="left", padx=(8, 0))
    alt_graf = ttk.Button(dugmeler, name="alt_graf", text="Alt grafı çiz", command=alt_grafi_goster)
    alt_graf.pack(side="left")
    etiket_turleri = {etiket: tur for tur, etiket in TUR_ADLARI.items()}
    graf_secimi.bind("<<ComboboxSelected>>", arama_turlerini_goster)
    arama_turlerini_goster()
    sayfayi_ac("ana")

    oturum = None
    try:
        oturum = oturumu_yukle(dosya_yolu)
        alanlar = sorted(oturum["graflar"][2].dugumler("alan"))
        alan_secimi.configure(values=["Tüm alanlar"] + alanlar)
        alan_secimi.current(0)
        arama_girisi.bind("<Return>", aramayi_goster)
        akademik_aramayi_kur(akademik_arama, oturum, aramadan_grafa_git)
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
        for dugme in (ara, alt_graf):
            dugme.state(["disabled"])
        etiket(akademik_arama, "Aramak için veri setini yükleyin.", renk=HATA).pack(anchor="w")
    if ilk_uyari:
        sonucu_yaz(ilk_uyari)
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
