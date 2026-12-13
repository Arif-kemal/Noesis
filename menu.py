"""kişi 4 sorumluluğu komut satırı menüsü ve sorgular

on sorguyu ve alt graf çizimini menüye bağlar
hatalı girişlerde veya dosya hatalarında mesaj gösterir"""

import sys
from io import BytesIO
from pathlib import Path

from danisman import danisman_oner
from entegrasyon import (
    GRAF_ADLARI, GRAF_TURLERI, TUR_ADLARI, dugumu_bul, ekip_sorgusu,
    eksik_veri_raporu, oturumu_yukle,
)
from gelismis_danisman import gelismis_danisman_oner
from universite_alan import sorgu_6, sorgu_7, sorgu_9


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
13. Akademisyen veri yönetimi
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


def danisman_onerilerini_yaz(akademisyenler):
    print("1. Klasik danışman önerisi\n2. Gelişmiş danışman önerisi\n0. Geri dön")
    yontem = input("Seçiminiz: ").strip()
    if yontem == "0":
        return
    if yontem not in ("1", "2"):
        print("Geçersiz seçim. 1, 2 veya 0 girin.")
        return
    gelismis = yontem == "2"
    alanlar = input("İlgi alanları (virgülle ayırın): ").split(",")
    universite = input("Üniversite adı (tümü için Enter): ")
    try:
        oner = gelismis_danisman_oner if gelismis else danisman_oner
        sonuclar = oner(akademisyenler, alanlar, universite)
    except (OSError, ValueError) as hata:
        print(hata)
        return
    if not sonuclar:
        print("Eşleşen danışman bulunamadı.")
        return

    for ad, kurum, skor, eslesen_alanlar in sonuclar:
        kurum = kurum or "Üniversite bilgisi yok"
        alan_metni = ", ".join(eslesen_alanlar)
        if gelismis:
            print(f"{ad} · {kurum} · puan {skor:.2f}/100 · eşleşen alanlar: {alan_metni}")
        else:
            print(f"{ad} · {kurum} · skor {skor:.4f} · ortak alanlar: {alan_metni}")


def listeden_sec(secenekler, istem):
    for i, ad in enumerate(secenekler, start=1):
        print(f"{i}. {ad}")
    secim = input(istem).strip()
    if not secim.isdecimal() or not 1 <= int(secim) <= len(secenekler):
        raise ValueError("Geçersiz seçim.")
    return int(secim) - 1


def ekip_sorgusunu_yaz(oturum, numara):
    tur, ad, ikinci = "", "", ""
    if numara in (1, 3):
        turler = ("alan", "akademisyen", "universite")
        if numara == 3:
            turler = ("akademisyen", "alan")
        etiketler = [TUR_ADLARI[tur] for tur in turler]
        tur = turler[listeden_sec(etiketler, "Tür: ")]
        if numara == 1:
            ad = input(f"{TUR_ADLARI[tur]} adı: ").strip()
        else:
            ad = input("Sonuç sayısı (Enter = 10): ").strip()
    elif numara == 2:
        ad = input("Başlangıç akademisyeni: ").strip()
        ikinci = input("Hedef akademisyen: ").strip()
    elif numara == 5:
        ad = input("Akademisyen adı: ").strip()
    satirlar = ekip_sorgusu(oturum, numara, ad, ikinci, tur)
    if numara == 8 and len(satirlar) > 1:
        print(satirlar[0])
        satirlar = gosterilecek_sonuclar(satirlar[1:])
    for satir in satirlar:
        print(satir)


def alt_grafi_pencerede_goster(graf, dugum, agirlikli):
    figur = None
    try:
        from matplotlib import pyplot

        from alt_graf import alt_graf_ciz

        figur, eksen = pyplot.subplots(figsize=(13, 8), layout="constrained")
        if figur.canvas.required_interactive_framework is None:
            print("Bu ortamda pencere açılamıyor. PNG olarak kaydedebilirsiniz.")
            return
        alt_graf_ciz(graf, dugum, agirliklari_goster=agirlikli, eksen=eksen)
        pyplot.show()
    except Exception as hata:
        # pencere açılamazsa kullanıcı menüye dönebiliyor
        print(f"Pencere açılamadı: {hata}")
    finally:
        if figur is not None:
            pyplot.close(figur)


def alt_grafi_png_kaydet(graf, dugum, agirlikli):
    ad = input("PNG yolu (Enter = alt_graf.png): ").strip()
    yol = Path(ad or "alt_graf.png")
    if yol.suffix.lower() != ".png":
        print("Dosya adı .png ile bitmeli.")
        return
    try:
        from alt_graf import alt_graf_ciz

        figur = alt_graf_ciz(graf, dugum, agirliklari_goster=agirlikli)
        with BytesIO() as resim:
            figur.savefig(resim, format="png", dpi=140)
            # mevcut dosyanın üstüne yazmıyoruz
            with yol.open("xb") as dosya:
                dosya.write(resim.getbuffer())
        print(f"PNG kaydedildi: {yol.resolve()}")
    except FileExistsError:
        print(f"PNG dosyası zaten var: {yol}")
    except (ImportError, OSError, ValueError, RuntimeError) as hata:
        print(f"Çizim kaydedilemedi: {hata}")


def alt_graf_menusu(graflar):
    graf_no = listeden_sec(GRAF_ADLARI, "Graf: ")
    graf = graflar[graf_no]
    turler = GRAF_TURLERI[graf_no]
    etiketler = [TUR_ADLARI[tur] for tur in turler]
    tur = turler[listeden_sec(etiketler, "Merkez türü: ")]
    ad = input(f"{TUR_ADLARI[tur]} adı: ").strip()
    dugum = dugumu_bul(graf, tur, ad)
    agirlikli = graf_no != 0

    bicim = input("Çizim biçimi (Enter = PNG, 1 = pencere): ").strip()
    if bicim == "":
        alt_grafi_png_kaydet(graf, dugum, agirlikli)
    elif bicim == "1":
        alt_grafi_pencerede_goster(graf, dugum, agirlikli)
    else:
        print("Geçersiz çizim biçimi.")


def menuyu_calistir(dosya_yolu=VARSAYILAN_VERI):
    """veriyi bir kere yükler ve çıkış seçilene kadar menüyü çalıştırır"""
    try:
        oturum = oturumu_yukle(dosya_yolu)
        graf = oturum["graflar"][3]
    except FileNotFoundError:
        print(f"Veri dosyası bulunamadı: {dosya_yolu}")
        return 1
    except (OSError, ValueError) as hata:
        print(f"Veri dosyası okunamadı: {dosya_yolu}. {hata}")
        return 1

    rapor = oturum["veri_raporu"]
    uyari = eksik_veri_raporu(rapor, ayrinti_siniri=20 if rapor.hatalar else 0)
    if uyari:
        print(uyari)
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
            elif secim == "10":
                danisman_onerilerini_yaz(oturum["veri"])
            elif secim == "13":
                if oturum["veri_raporu"].reddedilen_kayit:
                    print("Veri yönetimi kapalı. Önce dosyadaki hatalı kayıtları düzeltip menüyü yeniden başlatın.")
                    continue
                from veri_topla import veri_yonetimi_menusu

                if veri_yonetimi_menusu(dosya_yolu):
                    oturum = oturumu_yukle(dosya_yolu)
                    graf = oturum["graflar"][3]
                    print("Veriler ve dört graf yeniden yüklendi.")
            elif secim in ("1", "2", "3", "4", "5", "8", "11"):
                try:
                    if secim == "11":
                        alt_graf_menusu(oturum["graflar"])
                    else:
                        ekip_sorgusunu_yaz(oturum, int(secim))
                except ValueError as hata:
                    print(hata)
            else:
                print("Geçersiz seçim. 1–13 arasında bir seçenek veya 0 girin.")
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
