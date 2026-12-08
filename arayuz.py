"""Kişi 4 sorumluluğu: Noesis'in Tkinter arayüzü.

Akademisyen, alan veya üniversite aramayı ve on ekip sorgusunu çalıştırmayı sağlar.
Alt grafı ayrı bir pencerede, sorgu sonuçlarını kaydırılabilir alanda gösterir.
"""

import sys
import tkinter as tk
from pathlib import Path
from tkinter import ttk
from tkinter.scrolledtext import ScrolledText

from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

from akademisyen_alan import dugum_adi
from alt_graf import alt_graf_ciz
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
    pencere.geometry("990x640")
    pencere.minsize(800, 490)

    icerik = ttk.Frame(pencere, padding=16)
    icerik.pack(fill="both", expand=True)
    ttk.Label(icerik, text="Noesis", font=("Segoe UI", 16, "bold")).pack(anchor="w")

    arama = ttk.Frame(icerik)
    arama.pack(fill="x", pady=(10, 4))
    arama_girisi = ttk.Entry(arama, name="arama", font=("Segoe UI", 13))
    arama_girisi.pack(side="left", fill="x", expand=True, ipady=5)
    secenekler = ttk.Frame(icerik)
    secenekler.pack(fill="x", pady=(4, 10))

    ttk.Label(secenekler, text="Çalışma alanı").pack(side="left", padx=(0, 6))
    alan_secimi = ttk.Combobox(secenekler, name="alan", state="readonly", width=25)
    alan_secimi.pack(side="left", padx=(0, 12))
    ttk.Label(secenekler, text="Arama türü").pack(side="left", padx=(0, 6))
    tur_secimi = ttk.Combobox(secenekler, name="tur", state="readonly", width=15)
    tur_secimi.pack(side="left", padx=(0, 12))
    ttk.Label(secenekler, text="Graf").pack(side="left", padx=(0, 6))
    graf_secimi = ttk.Combobox(secenekler, name="graf", state="readonly", values=GRAF_ADLARI, width=22)
    graf_secimi.pack(side="left")
    graf_secimi.current(0)

    form = ttk.Frame(icerik)
    form.pack(fill="x", pady=(6, 10))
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

    ttk.Label(icerik, text="Sonuçlar").pack(anchor="w", pady=(2, 4))
    sonuc_alani = ScrolledText(icerik, name="sonuc", height=12, wrap="word", state="disabled")
    sonuc_alani.pack(fill="both", expand=True)

    dugmeler = ttk.Frame(icerik)
    dugmeler.pack(fill="x", pady=(10, 0))
    ttk.Button(dugmeler, name="cikis", text="Çıkış", command=pencere.destroy).pack(side="right")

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

    calistir = ttk.Button(form, name="calistir", text="Sorguyu çalıştır", command=sorguyu_goster)
    calistir.grid(row=0, column=2, padx=(8, 0))
    ara = ttk.Button(arama, name="ara", text="Ara", command=aramayi_goster)
    ara.pack(side="left", padx=(8, 0))
    alt_graf = ttk.Button(dugmeler, name="alt_graf", text="Alt grafı çiz", command=alt_grafi_goster)
    alt_graf.pack(side="left")
    etiket_turleri = {etiket: tur for tur, etiket in TUR_ADLARI.items()}
    graf_secimi.bind("<<ComboboxSelected>>", arama_turlerini_goster)
    sorgu_secimi.bind("<<ComboboxSelected>>", sorgu_girislerini_goster)
    arama_turlerini_goster()
    sorgu_girislerini_goster()

    try:
        oturum = oturumu_yukle(dosya_yolu)
        alanlar = sorted(oturum["graflar"][2].dugumler("alan"))
        alan_secimi.configure(values=["Tüm alanlar"] + alanlar)
        alan_secimi.current(0)
        arama_girisi.bind("<Return>", aramayi_goster)
        uyari = eksik_veri_raporu(oturum["veri"])
        if uyari:
            sonucu_yaz(uyari)
        return
    except FileNotFoundError:
        sonucu_yaz(f"Veri dosyası bulunamadı: {dosya_yolu}")
    except (OSError, ValueError) as hata:
        sonucu_yaz(f"Veri dosyası okunamadı: {dosya_yolu}\n{hata}")

    calistir.state(["disabled"])
    ara.state(["disabled"])
    alt_graf.state(["disabled"])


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
