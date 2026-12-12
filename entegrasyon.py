"""kişi 4 sorumluluğu dört grafın ve on sorgunun entegrasyonu

veriyi bir kere okuyup ekipteki graf kurucularıyla dört grafı oluşturur
menü ve tkinter için graf aramasını ve sorgu bağlantılarını sağlar"""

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
        _, ad = alan_etiketini_duzenle(" ".join(ad.split()))
    return akademisyen_alan.karsilastirma_anahtari(ad)


def adi_coz(ad, adaylar, tur):
    """ekibin aramasıyla özgün adı veya düğüm anahtarını döndürür"""
    if tur == "alan":
        ad = " ".join(ad.split())
    arama_turu = "üniversite" if tur == "universite" else tur
    return akademisyen_alan.ismi_coz(ad, adaylar, arama_turu)


def ad_eslesmeleri(ad, adaylar, tur):
    """tek tam eşleşmeyi öne alır ve belirsizlikte özgün adayları listeler"""
    adaylar = list(adaylar)
    aranan = ad_anahtari(ad, tur)
    if not aranan:
        return adaylar
    try:
        tam = akademisyen_alan.ismi_bul(ad, adaylar)
    except akademisyen_alan.KayitBulunamadi:
        tam = None
    if tam is not None:
        return [tam]
    ayni, kismi = [], []
    for aday in adaylar:
        anahtar = ad_anahtari(akademisyen_alan.dugum_adi(aday), tur)
        if anahtar == aranan:
            ayni.append(aday)
        elif aranan in anahtar:
            kismi.append(aday)
    return ayni or kismi


def dugumu_bul(graf, tur, ad):
    if not ad.strip():
        raise ValueError("Düğüm adı boş olamaz.")
    return adi_coz(ad, graf.dugumler(tur), tur)


def danisman_girdilerini_coz(oturum, metin, universite):
    """danışman sorgusu için veri setindeki alan ve kurum adlarını döndürür"""
    alanlar = [alan.strip() for alan in metin.split(",") if alan.strip()]
    if not alanlar:
        raise ValueError("En az bir ilgi alanı girin.")
    adaylar = oturum["graflar"][0].dugumler("alan")
    alanlar = [akademisyen_alan.dugum_adi(adi_coz(alan, adaylar, "alan")) for alan in alanlar]
    kurum = adi_coz(universite, oturum["universiteler"], "universite") if universite.strip() else None
    return alanlar, kurum


def graf_aramasi(oturum, graf_no, tur, ad, alan=""):
    """seçilen grafta düğüm arar tek sonuç varsa bağlantılarını gösterir"""
    if tur not in GRAF_TURLERI[graf_no]:
        raise ValueError("Bu graf seçilen arama türünü desteklemiyor.")
    if not ad.strip() and not alan.strip():
        raise ValueError("Aramak için bir ad veya çalışma alanı girin.")
    kaynak, _, alan_grafi, universite_grafi = oturum["graflar"]
    graf = oturum["graflar"][graf_no]
    alan_dugumu = None
    if alan.strip():
        alan_dugumu = dugumu_bul(alan_grafi, "alan", alan)
    adaylar = []
    for dugum in sorted(graf.dugumler(tur), key=akademisyen_alan.dugum_adi):
        isim = akademisyen_alan.dugum_adi(dugum)
        if alan_dugumu is not None:
            if tur == "akademisyen" and ("alan", alan_dugumu) not in kaynak.komsular(("akademisyen", isim)):
                continue
            if tur == "universite" and ("alan", alan_dugumu) not in universite_grafi.komsular(("universite", isim)):
                continue
            if tur == "alan" and isim != alan_dugumu:
                continue
        adaylar.append(dugum)

    eslesenler = ad_eslesmeleri(ad, adaylar, tur)
    if not eslesenler:
        return ["Eşleşen düğüm bulunamadı."]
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
    """sorgu 1 2 3 4 5 ve 8 için ekip fonksiyonlarını çağırıp sonuçları metin olarak verir"""
    kaynak, benzerlik_grafi, _, _ = oturum["graflar"]
    satirlar = []
    if numara == 1:
        if tur in TUR_ADLARI and not ad.strip():
            raise ValueError(f"{TUR_ADLARI[tur]} adı boş olamaz.")
        if tur == "alan":
            satirlar = akademisyen_alan.alandaki_hocalar(kaynak, ad)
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
