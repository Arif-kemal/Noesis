"""Kişi 4 sorumluluğu: Dört grafın ve on sorgunun entegrasyonu.

Veriyi bir kez okuyup dört grafı mevcut ekip kurucularıyla hazırlar.
Komut satırı ve Tkinter için graf aramasını ve ekip sorgularının bağlantılarını sağlar.
"""

import akademisyen_alan as akademisyen_alan
import akademisyen_benzerlik as benzerlik
from alan_grafi import veriden_alan_grafi_kur
from models import universiteleri_olustur
from universite_alan import veriden_graf_kur as universite_grafi_kur
from veri import alan_etiketini_duzenle, veri_oku


GRAF_ADLARI = ("Akademisyen–Alan", "Akademisyen Benzerlik", "Alan–Alan", "Üniversite–Alan")
TUR_ADLARI = {"akademisyen": "Akademisyen", "alan": "Alan", "universite": "Üniversite"}
GRAF_TURLERI = (("akademisyen", "alan"), ("akademisyen",), ("alan",), ("universite", "alan"))


def oturumu_yukle(dosya_yolu):
    veri = veri_oku(dosya_yolu)
    kaynak = akademisyen_alan.veriden_graf_kur(veri, tur_anahtarlari=True)
    akademisyenler = akademisyen_alan.veriden_akademisyenleri_yukle(veri)
    graflar = (
        kaynak, benzerlik.grafi_kur(kaynak), veriden_alan_grafi_kur(veri), universite_grafi_kur(veri),
    )
    return {"veri": veri, "graflar": graflar, "universiteler": universiteleri_olustur(akademisyenler)}


def eksik_veri_raporu(veri):
    alanlar = {
        "universite": "üniversite", "alanlar": "çalışma alanı",
        "bolum": "bölüm", "unvan": "unvan", "ulke": "ülke",
    }
    satirlar = []
    for anahtar, etiket in alanlar.items():
        eksik = 0
        for kayit in veri.values():
            deger = kayit.get(anahtar)
            if not deger or (isinstance(deger, str) and not deger.strip()):
                eksik += 1
        if eksik:
            satirlar.append(f"{etiket}: {eksik}")
    if satirlar:
        return "Eksik veri (kayıt sayısı) · " + ", ".join(satirlar)
    return ""


def ad_anahtari(ad, tur):
    if tur == "alan":
        return alan_etiketini_duzenle(ad)[0]
    return benzerlik.universite_anahtari(ad)


def dugumu_bul(graf, tur, ad):
    if not ad.strip():
        raise ValueError("Düğüm adı boş olamaz.")
    anahtar = ad_anahtari(ad, tur)
    for dugum in graf.dugumler(tur):
        if ad_anahtari(akademisyen_alan.dugum_adi(dugum), tur) == anahtar:
            return dugum
    raise ValueError(f"{TUR_ADLARI[tur]} bulunamadı: {ad}")


def graf_aramasi(oturum, graf_no, tur, ad, alan=""):
    """Seçilen grafın düğümlerinde ara, tek sonuçta ilişkilerini göster."""
    if tur not in GRAF_TURLERI[graf_no]:
        raise ValueError("Bu graf seçilen arama türünü desteklemiyor.")
    if not ad and not alan:
        raise ValueError("Aramak için bir ad veya çalışma alanı girin.")
    kaynak, _, alan_grafi, universite_grafi = oturum["graflar"]
    graf = oturum["graflar"][graf_no]
    alan_dugumu = None
    if alan:
        alan_dugumu = dugumu_bul(alan_grafi, "alan", alan)
    aranan = ad_anahtari(ad, tur)
    eslesenler = []
    for dugum in sorted(graf.dugumler(tur), key=akademisyen_alan.dugum_adi):
        isim = akademisyen_alan.dugum_adi(dugum)
        if aranan not in ad_anahtari(isim, tur):
            continue
        if alan_dugumu is not None:
            if tur == "akademisyen" and ("alan", alan_dugumu) not in kaynak.komsular(("akademisyen", isim)):
                continue
            if tur == "universite" and ("alan", alan_dugumu) not in universite_grafi.komsular(("universite", isim)):
                continue
            if tur == "alan" and isim != alan_dugumu:
                continue
        eslesenler.append(dugum)

    if not eslesenler:
        return ["Eşleşen düğüm bulunamadı."]
    for dugum in eslesenler:
        if aranan == ad_anahtari(akademisyen_alan.dugum_adi(dugum), tur):
            eslesenler = [dugum]
            break
    if len(eslesenler) > 1:
        satirlar = [f"{len(eslesenler)} sonuç · İlişkileri görmek için tam adı arayın."]
        for dugum in eslesenler:
            satirlar.append(akademisyen_alan.dugum_adi(dugum))
        return satirlar

    dugum = eslesenler[0]
    komsular = graf.komsular(dugum)
    satirlar = [f"{akademisyen_alan.dugum_adi(dugum)} · {len(komsular)} doğrudan bağlantı"]
    for komsu in sorted(komsular, key=akademisyen_alan.dugum_adi):
        satir = f"{TUR_ADLARI[graf.tur(komsu)]}: {akademisyen_alan.dugum_adi(komsu)}"
        if graf_no == 1:
            satir += f" · benzerlik {komsular[komsu]:.4f}"
        elif graf_no in (2, 3):
            satir += f" · {komsular[komsu]} akademisyen"
        satirlar.append(satir)
    return satirlar


def ekip_sorgusu(oturum, numara, ad="", ikinci="", tur=""):
    """Sorgu 1–5 ve 8'in ekip fonksiyonlarını çağırıp metin satırları döndürür."""
    kaynak, benzerlik_grafi, _, _ = oturum["graflar"]
    satirlar = []
    if numara == 1:
        if tur in TUR_ADLARI and not ad.strip():
            raise ValueError(f"{TUR_ADLARI[tur]} adı boş olamaz.")
        if tur == "alan":
            alan = dugumu_bul(kaynak, tur, ad)
            satirlar = akademisyen_alan.alandaki_hocalar(kaynak, akademisyen_alan.dugum_adi(alan))
        elif tur == "akademisyen":
            satirlar = akademisyen_alan.hocanin_alanlari(kaynak, ad)
        elif tur == "universite":
            satirlar = akademisyen_alan.universitedeki_hocalar(oturum["universiteler"], ad)
        else:
            raise ValueError("Listeleme türünü seçin.")
    elif numara == 2:
        yol = akademisyen_alan.en_kisa_yol(kaynak, ad, ikinci)
        satirlar = [akademisyen_alan.yol_metni(yol)]
    elif numara == 3:
        try:
            sayi = int(ad or "10")
        except ValueError:
            raise ValueError("Sonuç sayısı bir tam sayı olmalı.") from None
        if tur == "akademisyen":
            dereceler = akademisyen_alan.en_cok_alanli_hocalar(kaynak, sayi)
        elif tur == "alan":
            dereceler = akademisyen_alan.en_kalabalik_alanlar(kaynak, sayi)
        else:
            raise ValueError("Akademisyen veya alan seçin.")
        for isim, derece in dereceler:
            satirlar.append(f"{isim} · derece {derece}")
    elif numara == 4:
        adet, en_buyuk = benzerlik.sorgu_4(benzerlik_grafi)
        satirlar = [f"Bileşen sayısı: {adet}", f"En büyük bileşen: {en_buyuk} akademisyen"]
    elif numara == 5:
        dugum = dugumu_bul(benzerlik_grafi, "akademisyen", ad)
        for isim, skor in benzerlik.sorgu_5(benzerlik_grafi, dugum):
            satirlar.append(f"{isim} · skor {skor:.4f}")
    elif numara == 8:
        sonuclar = benzerlik.sorgu_8(benzerlik_grafi, oturum["veri"])
        satirlar = [f"Farklı üniversitelerdeki benzer akademisyenler · {len(sonuclar)} çift"]
        for birinci, ikinci, skor in sonuclar:
            satirlar.append(f"{birinci} / {ikinci} · skor {skor:.4f}")
    return satirlar or ["Sonuç bulunamadı."]
