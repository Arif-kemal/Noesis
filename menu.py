"""kişi 4 sorumluluğu komut satırı menüsü ve sorgular

on sorguyu ve alt graf çizimini menüye bağlar
hatalı girişlerde veya dosya hatalarında mesaj gösterir"""

import sys
from io import BytesIO
from pathlib import Path

from danisman import danisman_oner
from entegrasyon import (
    GRAF_ADLARI, GRAF_TURLERI, TUR_ADLARI, adi_coz, danisman_alanlarini_coz, dugumu_bul, ekip_sorgusu,
    eksik_veri_raporu, oturumu_yukle,
)
from gelismis_danisman import gelismis_danisman_oner
from hiyerarsi import hiyerarsi_oku
from performans import performans_karsilastirmasini_yaz
from topluluk import topluluklari_bul
from universite_alan import sorgu_6, sorgu_7, sorgu_9


VARSAYILAN_VERI = Path(__file__).with_name("akademisyenler.json")
CIKTI_KLASORU=Path(__file__).with_name("ciktilar")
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
12. Ek özellikler
13. Akademisyen veri yönetimi
0. Çıkış
"""
EK_MENU="""
Ek özellikler
1. Performans karşılaştırması
2. Topluluk tespiti
3. Etkileşimli graf görselleştirme
4. Araştırma alanı hiyerarşisi
0. Ana menüye dön
"""


def universitelerin_alanlarini_yaz(graf):
    sonuclar = sorgu_6(graf)
    ad = input("Üniversite adı (tümü için Enter): ").strip()
    if ad:
        try:
            universiteler=[adi_coz(ad,sonuclar,"universite")]
        except ValueError as hata:
            print(hata)
            return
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


def danisman_onerilerini_yaz(oturum):
    print("1. Klasik danışman önerisi\n2. Gelişmiş danışman önerisi\n0. Ana menüye dön")
    yontem = input("Seçiminiz: ").strip()
    if yontem == "0":
        return
    if yontem not in ("1", "2"):
        print("Geçersiz seçim. 1, 2 veya 0 girin.")
        return
    gelismis = yontem == "2"
    metin=input("İlgi alanları (virgülle ayırın): ")
    universite = input("Üniversite adı (tümü için Enter): ")
    try:
        adaylar=oturum["graflar"][2].dugumler("alan")
        if gelismis:
            hiyerarsi=hiyerarsi_oku(ek_alanlar=adaylar)
            alanlar=danisman_alanlarini_coz(metin,hiyerarsi.alanlar())
            sonuclar=gelismis_danisman_oner(oturum["veri"],alanlar,universite,hiyerarsi=hiyerarsi)
        else:
            alanlar=danisman_alanlarini_coz(metin,adaylar)
            sonuclar=danisman_oner(oturum["veri"],alanlar,universite)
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


def topluluklari_yaz(oturum):
    sonuclar=topluluklari_bul(oturum["graflar"][1],oturum["veri"])
    print(f"Topluluk sayısı: {len(sonuclar)}")
    gosterilenler=gosterilecek_sonuclar(sonuclar) if len(sonuclar)>10 else sonuclar
    for i,topluluk in enumerate(gosterilenler,start=1):
        uyeler=topluluk["uyeler"]
        ornekler=", ".join(uyeler[:3])
        print(f"{i}. topluluk · {len(uyeler)} akademisyen · {ornekler}")


def etkilesimli_grafi_kaydet(oturum):
    from bonus_etkilesimli_graf import etkilesimli_ciz, veriden_hoca_bilgileri

    graf_no=listeden_sec(GRAF_ADLARI,"Graf: ")
    adlar=("akademisyen_alan","akademisyen_benzerlik","alan_alan","universite_alan")
    yol=CIKTI_KLASORU/f"{adlar[graf_no]}_etkilesimli.html"
    bilgiler=veriden_hoca_bilgileri(oturum["veri"]) if graf_no in (0,1) else None
    etkilesimli_ciz(oturum["graflar"][graf_no],yol,bilgiler)
    print(f"Etkileşimli graf kaydedildi: {yol.resolve()}")


def hiyerarsiyi_yaz(hiyerarsi):
    alanlar=hiyerarsi.alanlar()
    alan=adi_coz(input("Araştırma alanı: "),alanlar,"alan")
    print(alan)
    for baslik,sonuc in (
        ("Doğrudan üst alanlar",hiyerarsi.ust_alanlar(alan)),
        ("Doğrudan alt alanlar",hiyerarsi.alt_alanlar(alan)),
        ("Tüm üst alanlar",hiyerarsi.tum_ust_alanlar(alan)),
        ("Tüm alt alanlar",hiyerarsi.tum_alt_alanlar(alan)),
    ):
        print(f"{baslik}: {', '.join(sonuc) or 'Yok'}")
    hedef=input("Yönlü yol için hedef alan (dönmek için Enter): ").strip()
    if hedef:
        hedef=adi_coz(hedef,alanlar,"alan")
        yol=hiyerarsi.en_kisa_yol(alan,hedef)
        if yol:
            print(f"En kısa yönlü yol ({len(yol)-1} kenar): {' → '.join(yol)}")
        else:
            print(f"{alan} → {hedef} yönünde yol bulunamadı.")


def ek_ozellikler_menusu(oturum):
    hiyerarsi=None
    while True:
        print(EK_MENU)
        secim=input("Seçiminiz: ").strip()
        try:
            if secim=="0":
                return
            if secim=="1":
                performans_karsilastirmasini_yaz(oturum["graflar"][0])
            elif secim=="2":
                topluluklari_yaz(oturum)
            elif secim=="3":
                etkilesimli_grafi_kaydet(oturum)
            elif secim=="4":
                if hiyerarsi is None:
                    hiyerarsi=hiyerarsi_oku(ek_alanlar=oturum["graflar"][2].dugumler("alan"))
                hiyerarsiyi_yaz(hiyerarsi)
            else:
                print("Geçersiz seçim. 1–4 arasında bir seçenek veya 0 girin.")
        except ImportError as hata:
            print(f"Bu özellik için gerekli bir Python paketi yüklenemedi ({hata}). "
                  "Bağımlılıkları requirements.txt dosyasından kurun.")
        except (OSError,ValueError,RuntimeError,AssertionError) as hata:
            print(hata)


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
            if secim=="0":
                break
            elif secim == "6":
                universitelerin_alanlarini_yaz(graf)
            elif secim == "7":
                benzer_universiteleri_yaz(graf)
            elif secim == "9":
                nadir_alanlari_yaz(graf)
            elif secim == "10":
                danisman_onerilerini_yaz(oturum)
            elif secim=="12":
                ek_ozellikler_menusu(oturum)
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
