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
from danisman import danisman_oner
from entegrasyon import (
    GRAF_ADLARI, GRAF_TURLERI, TUR_ADLARI, dugumu_bul, ekip_sorgusu,
    eksik_veri_raporu, graf_aramasi, oturumu_yukle,
)
from universite_alan import sorgu_6, sorgu_7, sorgu_9


VARSAYILAN_VERI = Path(__file__).with_name("akademisyenler.json")
SORGU_ADLARI = (
    "1. Akademisyen ve çalışma alanı listelemeleri",
    "2. BFS ile en kısa bağlantı",
    "3. Derece merkeziliği",
    "4. Bağlantılı bileşenler",
    "5. En benzer 5 akademisyen",
    "6. Üniversitelerin en güçlü 5 çalışma alanı",
    "7. En benzer üniversite çiftleri",
    "8. Farklı üniversitelerdeki benzer akademisyenler",
    "9. Nadir çalışma alanları",
    "10. Danışman önerisi",
)


def sorgu_sonucu(oturum, numara, ad="", ikinci="", tur=""):
    """Sorgu dönüşünü sonuç alanında gösterilecek metne çevirir."""
    graf = oturum["graflar"][3]
    satirlar = []
    if numara == 6:
        sonuclar = sorgu_6(graf)
        if ad:
            if ad not in sonuclar:
                return f"Üniversite bulunamadı: {ad}"
            universiteler = [ad]
        else:
            universiteler = list(sonuclar)
        if not universiteler:
            return "Gösterilecek üniversite yok."

        for universite in universiteler:
            satirlar.append(universite)
            if not sonuclar[universite]:
                satirlar.append("  Çalışma alanı bulunamadı.")
            for alan, sayi in sonuclar[universite]:
                satirlar.append(f"  {alan} · {sayi} akademisyen")
            satirlar.append("")
    elif numara == 7:
        sonuclar = sorgu_7(graf)
        satirlar.append(f"Benzer üniversiteler · {len(sonuclar)} çift\n")
        for birinci, ikinci, skor in sonuclar:
            satirlar.append(f"{birinci} / {ikinci} · {skor:.4f}")
    elif numara == 9:
        sonuclar = sorgu_9(graf)
        satirlar.append(f"Nadir çalışma alanları · {len(sonuclar)} alan\n")
        for alan, sayi, universiteler in sonuclar:
            satirlar.append(f"{alan} · {sayi} üniversite · {', '.join(universiteler)}")
    elif numara == 10:
        alanlar = [alan.strip() for alan in ad.split(",") if alan.strip()]
        if not alanlar:
            return "En az bir ilgi alanı girin."
        sonuclar = danisman_oner(oturum["veri"], alanlar, ikinci)
        if not sonuclar:
            return "Eşleşen danışman bulunamadı."
        for isim, kurum, skor, ortak in sonuclar:
            kurum = kurum or "Üniversite bilgisi yok"
            satirlar.append(f"{isim} · {kurum} · skor {skor:.4f} · ortak alanlar: {', '.join(ortak)}")
    else:
        satirlar = ekip_sorgusu(oturum, numara, ad, ikinci, tur)
    return "\n".join(satirlar)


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
    rehber = tk.Frame(icerik, bg=ARKA_PLAN)
    for bilgi in (
        "Akademik Arama’da grafı ve arama türünü seçip ad girin.",
        "Graf Yapıları’nda bir düğümün bağlantılarını arayın veya alt grafını çizin.",
        "Sorgular’da bir analiz seçin ve görünen alanları doldurun.",
    ):
        etiket(rehber, bilgi, renk=METIN, wraplength=440, justify="left").pack(fill="x", pady=(0, 12))

    arama_grubu = ttk.Frame(calisma)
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

    form = ttk.Frame(calisma)
    form.columnconfigure(1, weight=1)
    ttk.Label(form, text="Sorgu").grid(row=0, column=0, sticky="w", padx=(0, 10))
    sorgu_secimi = ttk.Combobox(form, name="sorgu", values=SORGU_ADLARI, state="readonly")
    sorgu_secimi.grid(row=0, column=1, sticky="ew")
    sorgu_secimi.current(5)

    sorgu_turu_etiketi = ttk.Label(form, text="Sorgu türü")
    sorgu_turu_etiketi.grid(row=1, column=0, sticky="w")
    sorgu_turu = ttk.Combobox(form, name="sorgu_turu", state="readonly")
    sorgu_turu.grid(row=1, column=1, sticky="ew", pady=(5, 0))
    ad_etiketi = ttk.Label(form)
    ad_etiketi.grid(row=2, column=0, sticky="w", padx=(0, 10))
    ad_girisi = ttk.Entry(form, name="ad")
    ad_girisi.grid(row=2, column=1, columnspan=2, sticky="ew", pady=(5, 0))
    ikinci_etiket = ttk.Label(form)
    ikinci_etiket.grid(row=3, column=0, sticky="w", padx=(0, 10))
    ikinci_giris = ttk.Entry(form, name="ikinci")
    ikinci_giris.grid(row=3, column=1, columnspan=2, sticky="ew", pady=(5, 0))

    sonuc_cercevesi = ttk.Frame(calisma)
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
        for panel in (ana, akademik_arama, calisma, rehber, arama_grubu, form, sonuc_cercevesi):
            panel.pack_forget()
        if kod == "ana":
            ana.pack(fill="x")
        elif kod == "arama":
            akademik_arama.pack(fill="x")
        elif kod == "rehber":
            rehber.pack(fill="x")
        else:
            calisma.pack(fill="x")
            if kod == "graflar":
                arama_grubu.pack(fill="x", pady=(0, 10))
            else:
                form.pack(fill="x", pady=(0, 10))
                if kod == "benzerlik":
                    sorgu_secimi.current(6)
                elif kod == "danisman":
                    sorgu_secimi.current(9)
                sorgu_girislerini_goster()
            sonuc_cercevesi.pack(fill="both", expand=True)
            sonucu_yaz(ilk_uyari)
        sayfa_tuvali.yview_moveto(0)

    def sonucu_yaz(metin):
        sonuc_alani.configure(state="normal")
        sonuc_alani.delete("1.0", "end")
        sonuc_alani.insert("1.0", metin)
        sonuc_alani.yview_moveto(0)
        sonuc_alani.configure(state="disabled")

    def sorgu_girislerini_goster(olay=None):
        numara = sorgu_secimi.current() + 1
        for bilesen in (sorgu_turu_etiketi, sorgu_turu, ad_etiketi, ad_girisi, ikinci_etiket, ikinci_giris):
            bilesen.grid_remove()
        ad_girisi.delete(0, "end")
        ikinci_giris.delete(0, "end")
        adlar = {
            1: ("Ad", ""), 2: ("Başlangıç akademisyeni", "Hedef akademisyen"),
            3: ("Sonuç sayısı (boş: 10)", ""), 5: ("Akademisyen adı", ""),
            6: ("Üniversite (boş: tümü)", ""),
            10: ("İlgi alanları (virgülle)", "Üniversite (isteğe bağlı)"),
        }
        if numara in (1, 3):
            turler = ("Akademisyen", "Alan", "Üniversite") if numara == 1 else ("Akademisyen", "Alan")
            sorgu_turu.configure(values=turler)
            sorgu_turu.current(0)
            sorgu_turu_etiketi.grid()
            sorgu_turu.grid()
        if numara in adlar:
            birinci, ikinci = adlar[numara]
            ad_etiketi.configure(text=birinci)
            ad_etiketi.grid()
            ad_girisi.grid()
            if ikinci:
                ikinci_etiket.configure(text=ikinci)
                ikinci_etiket.grid()
                ikinci_giris.grid()

    def sorguyu_goster():
        numara = sorgu_secimi.current() + 1
        if not 1 <= numara <= 10:
            sonucu_yaz("Bir sorgu seçin.")
            return
        try:
            tur = etiket_turleri.get(sorgu_turu.get(), "")
            metin = sorgu_sonucu(oturum, numara, ad_girisi.get().strip(), ikinci_giris.get().strip(), tur)
            sonucu_yaz(metin)
        except ValueError as hata:
            sonucu_yaz(str(hata))

    def arama_turlerini_goster(olay=None):
        turler = GRAF_TURLERI[graf_secimi.current()]
        tur_secimi.configure(values=[TUR_ADLARI[tur] for tur in turler])
        tur_secimi.current(0)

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

    calistir = ttk.Button(form, name="calistir", text="Sorguyu çalıştır", style="Birincil.TButton", command=sorguyu_goster)
    calistir.grid(row=0, column=2, padx=(8, 0))
    ara = ttk.Button(arama, name="ara", text="Ara", style="Birincil.TButton", command=aramayi_goster)
    ara.pack(side="left", padx=(8, 0))
    alt_graf = ttk.Button(dugmeler, name="alt_graf", text="Alt grafı çiz", command=alt_grafi_goster)
    alt_graf.pack(side="left")
    etiket_turleri = {etiket: tur for tur, etiket in TUR_ADLARI.items()}
    graf_secimi.bind("<<ComboboxSelected>>", arama_turlerini_goster)
    sorgu_secimi.bind("<<ComboboxSelected>>", sorgu_girislerini_goster)
    arama_turlerini_goster()
    sorgu_girislerini_goster()
    sayfayi_ac("ana")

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
        for dugme in (calistir, ara, alt_graf):
            dugme.state(["disabled"])
        etiket(akademik_arama, "Aramak için veri setini yükleyin.", renk=HATA).pack(anchor="w")
    if ilk_uyari:
        sonucu_yaz(ilk_uyari)
        ana_uyari.configure(text=ilk_uyari)
        ana_uyari.pack(fill="x", before=ana.winfo_children()[0], pady=(0, 12))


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
