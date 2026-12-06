"""Noesis sorgularını ve alt graf çizimini komut satırından çalıştırır."""

import sys
from io import BytesIO
from pathlib import Path

from alt_graf import alt_graf_ciz
from universite_alan import grafi_kur, sorgu_6, sorgu_7, sorgu_9


VARSAYILAN_VERI = Path(__file__).with_name("akademisyenler.json")
MENU = """
Noesis
1. Akademisyen ve çalışma alanı listelemeleri
2. BFS ile en kısa bağlantı
3. Derece merkeziliği
4. Bağlantılı bileşenler
5. En benzer 5 akademisyen
6. Üniversitelerin en güçlü 5 çalışma alanı
7. En benzer üniversite çiftleri
8. Farklı üniversitelerdeki benzer akademisyenler
9. Nadir çalışma alanları
10. Danışman önerisi
11. Alt graf çizimi
12. Çıkış (0 da kullanılabilir)
"""


def universitelerin_alanlarini_yaz(graf):
    sonuclar = sorgu_6(graf)
    ad = input("Üniversite adı (tümü için Enter): ").strip()
    if ad:
        if ad not in sonuclar:
            print(f"Üniversite bulunamadı: {ad}")
            return
        universiteler = [ad]
    else:
        universiteler = list(sonuclar)

    if not universiteler:
        print("Gösterilecek üniversite yok.")
    for universite in universiteler:
        print(f"\n{universite}")
        if not sonuclar[universite]:
            print("  Çalışma alanı bulunamadı.")
        for alan, sayi in sonuclar[universite]:
            print(f"  {alan} · {sayi} akademisyen")


def gosterilecek_sonuclar(sonuclar):
    secim = input("Tüm sonuçlar için E, ilk 10 sonuç için Enter: ").strip().lower()
    if secim in ("e", "evet"):
        return sonuclar
    if secim not in ("", "h", "hayır"):
        print("Geçersiz seçim. İlk 10 sonuç gösteriliyor.")
    return sonuclar[:10]


def benzer_universiteleri_yaz(graf):
    sonuclar = sorgu_7(graf)
    gosterilenler = gosterilecek_sonuclar(sonuclar)
    print(f"\nBenzer üniversite çiftleri ({len(gosterilenler)} / {len(sonuclar)})")
    for birinci, ikinci, skor in gosterilenler:
        print(f"{birinci} / {ikinci} · skor {skor:.4f}")


def nadir_alanlari_yaz(graf):
    sonuclar = sorgu_9(graf)
    gosterilenler = gosterilecek_sonuclar(sonuclar)
    print(f"\nNadir çalışma alanları ({len(gosterilenler)} / {len(sonuclar)})")
    for alan, sayi, universiteler in gosterilenler:
        print(f"{alan} · {sayi} üniversite · {', '.join(universiteler)}")


def alt_grafi_pencerede_goster(graf, dugum):
    from matplotlib import pyplot

    figur = None
    try:
        figur, eksen = pyplot.subplots(figsize=(13, 8), layout="constrained")
        if figur.canvas.required_interactive_framework is None:
            print("Bu ortamda pencere açılamıyor. PNG olarak kaydedebilirsiniz.")
            return
        alt_graf_ciz(graf, dugum, agirliklari_goster=True, eksen=eksen)
        pyplot.show()
    except Exception as hata:
        # Pencere altyapısı çalışmazsa kullanıcı menüye dönebilir.
        print(f"Pencere açılamadı: {hata}")
    finally:
        if figur is not None:
            pyplot.close(figur)


def alt_grafi_png_kaydet(graf, dugum):
    ad = input("PNG yolu (Enter = alt_graf.png): ").strip()
    yol = Path(ad or "alt_graf.png")
    if yol.suffix.lower() != ".png":
        print("Dosya adı .png ile bitmeli.")
        return
    try:
        figur = alt_graf_ciz(graf, dugum, agirliklari_goster=True)
        with BytesIO() as resim:
            figur.savefig(resim, format="png", dpi=140)
            # Var olan bir dosyanın üzerine yazma.
            with yol.open("xb") as dosya:
                dosya.write(resim.getbuffer())
        print(f"PNG kaydedildi: {yol.resolve()}")
    except FileExistsError:
        print(f"PNG dosyası zaten var: {yol}")
    except (OSError, ValueError, RuntimeError) as hata:
        print(f"Çizim kaydedilemedi: {hata}")


def alt_graf_menusu(graf):
    secim = input("Merkez türü (1 = üniversite, 2 = alan): ").strip()
    if secim == "1":
        tur, etiket = "universite", "Üniversite"
    elif secim == "2":
        tur, etiket = "alan", "Alan"
    else:
        print("Geçersiz düğüm türü.")
        return

    ad = input(f"{etiket} adı: ").strip()
    if not ad:
        print("Düğüm adı boş olamaz.")
        return
    dugum = (tur, ad)
    if dugum not in graf:
        print(f"{etiket} bulunamadı: {ad}")
        return

    bicim = input("Çizim biçimi (Enter = PNG, 1 = pencere): ").strip()
    if bicim == "":
        alt_grafi_png_kaydet(graf, dugum)
    elif bicim == "1":
        alt_grafi_pencerede_goster(graf, dugum)
    else:
        print("Geçersiz çizim biçimi.")


def menuyu_calistir(dosya_yolu=VARSAYILAN_VERI):
    """Veriyi bir kez yükler ve menüyü çıkışa kadar çalıştırır."""
    try:
        graf = grafi_kur(dosya_yolu)
    except FileNotFoundError:
        print(f"Veri dosyası bulunamadı: {dosya_yolu}")
        return 1
    except (OSError, ValueError) as hata:
        print(f"Veri dosyası okunamadı: {dosya_yolu}. {hata}")
        return 1

    try:
        while True:
            print(MENU)
            secim = input("Seçiminiz: ").strip()
            if secim in ("0", "12"):
                break
            elif secim == "6":
                universitelerin_alanlarini_yaz(graf)
            elif secim == "7":
                benzer_universiteleri_yaz(graf)
            elif secim == "9":
                nadir_alanlari_yaz(graf)
            elif secim == "11":
                alt_graf_menusu(graf)
            elif secim in ("1", "2", "3", "4", "5", "8", "10"):
                print(f"Sorgu {secim} henüz entegre edilmedi.")
            else:
                print("Geçersiz seçim. 1–12 arasında bir seçenek veya 0 girin.")
    except (EOFError, KeyboardInterrupt):
        print()
    print("Menü kapatıldı.")
    return 0


if __name__ == "__main__":
    if len(sys.argv) > 2:
        print("Kullanım: python menu.py [veri_dosyası]")
        sys.exit(2)
    yol = sys.argv[1] if len(sys.argv) == 2 else VARSAYILAN_VERI
    sys.exit(menuyu_calistir(yol))
