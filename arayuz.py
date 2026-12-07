"""Noesis sorguları için basit Tkinter arayüzü."""

import sys
import tkinter as tk
from pathlib import Path
from tkinter import ttk
from tkinter.scrolledtext import ScrolledText

from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

from alt_graf import alt_graf_ciz
from universite_alan import grafi_kur, sorgu_6, sorgu_7, sorgu_9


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


def sorgu_sonucu(graf, numara, ad):
    """Sorgu dönüşünü sonuç alanında gösterilecek metne çevirir."""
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
    else:
        return f"Sorgu {numara} henüz entegre edilmedi."
    return "\n".join(satirlar)


def arayuzu_kur(pencere, dosya_yolu=VARSAYILAN_VERI):
    """Pencereyi hazırlar ve Üniversite–Alan grafını bir kez yükler."""
    pencere.title("Noesis")
    pencere.geometry("860x540")
    pencere.minsize(650, 420)

    icerik = ttk.Frame(pencere, padding=16)
    icerik.pack(fill="both", expand=True)
    ttk.Label(icerik, text="Noesis", font=("Segoe UI", 16, "bold")).pack(anchor="w")

    form = ttk.Frame(icerik)
    form.pack(fill="x", pady=(12, 10))
    form.columnconfigure(1, weight=1)
    ttk.Label(form, text="Sorgu").grid(row=0, column=0, sticky="w", padx=(0, 10))
    sorgu_secimi = ttk.Combobox(form, name="sorgu", values=SORGU_ADLARI, state="readonly")
    sorgu_secimi.grid(row=0, column=1, sticky="ew")
    sorgu_secimi.current(5)

    ttk.Label(form, text="Üniversite veya alan adı").grid(row=1, column=0, sticky="w", padx=(0, 10))
    ad_girisi = ttk.Entry(form, name="ad")
    ad_girisi.grid(row=1, column=1, columnspan=2, sticky="ew", pady=(8, 3))
    ttk.Label(form, text="Sorgu 6'da boş ad tüm üniversiteleri gösterir.").grid(
        row=2, column=1, columnspan=2, sticky="w",
    )

    ttk.Label(icerik, text="Sonuçlar").pack(anchor="w", pady=(2, 4))
    sonuc_alani = ScrolledText(icerik, name="sonuc", height=12, wrap="word", state="disabled")
    sonuc_alani.pack(fill="both", expand=True)

    dugmeler = ttk.Frame(icerik)
    dugmeler.pack(fill="x", pady=(10, 0))
    ttk.Label(dugmeler, text="Alt graf merkezi").pack(side="left", padx=(0, 8))
    tur_secimi = ttk.Combobox(
        dugmeler, name="tur", values=("Üniversite", "Alan"), state="readonly", width=12,
    )
    tur_secimi.pack(side="left", padx=(0, 8))
    tur_secimi.current(0)
    ttk.Button(dugmeler, name="cikis", text="Çıkış", command=pencere.destroy).pack(side="right")

    def sonucu_yaz(metin):
        sonuc_alani.configure(state="normal")
        sonuc_alani.delete("1.0", "end")
        sonuc_alani.insert("1.0", metin)
        sonuc_alani.yview_moveto(0)
        sonuc_alani.configure(state="disabled")

    def sorguyu_goster():
        numara = sorgu_secimi.current() + 1
        if numara == 0:
            sonucu_yaz("Bir sorgu seçin.")
            return
        sonucu_yaz(sorgu_sonucu(graf, numara, ad_girisi.get().strip()))

    def alt_grafi_goster():
        ad = ad_girisi.get().strip()
        if not ad:
            sonucu_yaz("Düğüm adı boş olamaz.")
            return
        secim = tur_secimi.current()
        if secim == 0:
            tur, etiket = "universite", "Üniversite"
        elif secim == 1:
            tur, etiket = "alan", "Alan"
        else:
            sonucu_yaz("Merkez türü seçin.")
            return
        dugum = (tur, ad)
        if dugum not in graf:
            sonucu_yaz(f"{etiket} bulunamadı: {ad}")
            return

        cizim_penceresi = None
        try:
            figur = alt_graf_ciz(graf, dugum, agirliklari_goster=True)
            cizim_penceresi = tk.Toplevel(pencere)
            cizim_penceresi.title(f"Alt graf · {ad}")
            cizim_penceresi.geometry("1100x760")
            tuval = FigureCanvasTkAgg(figur, master=cizim_penceresi)
            tuval.draw()
            tuval.get_tk_widget().pack(fill="both", expand=True)
        except (tk.TclError, ValueError, RuntimeError) as hata:
            if cizim_penceresi is not None:
                cizim_penceresi.destroy()
            sonucu_yaz(f"Alt graf çizilemedi: {hata}")

    calistir = ttk.Button(form, name="calistir", text="Sorguyu çalıştır", command=sorguyu_goster)
    calistir.grid(row=0, column=2, padx=(8, 0))
    alt_graf = ttk.Button(dugmeler, name="alt_graf", text="Alt grafı çiz", command=alt_grafi_goster)
    alt_graf.pack(side="left")

    try:
        graf = grafi_kur(dosya_yolu)
        return
    except FileNotFoundError:
        sonucu_yaz(f"Veri dosyası bulunamadı: {dosya_yolu}")
    except (OSError, ValueError) as hata:
        sonucu_yaz(f"Veri dosyası okunamadı: {dosya_yolu}\n{hata}")

    calistir.state(["disabled"])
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
