"""kişi 4 sorumluluğu dört grafın ve on sorgunun entegrasyonu

veriyi bir kere okuyup ekipteki graf kurucularıyla dört grafı oluşturur
menü ve tkinter için graf aramasını ve sorgu bağlantılarını sağlar"""

from collections import Counter
from itertools import chain, islice

import akademisyen_alan as akademisyen_alan
import akademisyen_benzerlik as benzerlik
from alan_grafi import veriden_alan_grafi_kur
from models import universiteleri_olustur
from universite_alan import veriden_graf_kur as universite_grafi_kur
from veri import alan_etiketini_duzenle, veri_raporlu_oku


GRAF_ADLARI = ("Akademisyen–Alan", "Akademisyen Benzerlik", "Alan–Alan", "Üniversite–Alan")
TUR_ADLARI = {"akademisyen": "Akademisyen", "alan": "Alan", "universite": "Üniversite"}
GRAF_TURLERI = (("akademisyen", "alan"), ("akademisyen",), ("alan",), ("universite", "alan"))


def oturumu_yukle(dosya_yolu):
    rapor = veri_raporlu_oku(dosya_yolu)
    veri = rapor.kayitlar
    if not veri:
        ayrinti = eksik_veri_raporu(rapor)
        mesaj = "Kullanılabilir akademisyen kaydı bulunamadı."
        raise ValueError(f"{mesaj}\n{ayrinti}" if ayrinti else mesaj)
    kaynak = akademisyen_alan.veriden_graf_kur(veri, tur_anahtarlari=True)
    akademisyenler = akademisyen_alan.veriden_akademisyenleri_yukle(veri)
    graflar = (
        kaynak, benzerlik.grafi_kur(kaynak), veriden_alan_grafi_kur(veri), universite_grafi_kur(veri),
    )
    universiteler = universiteleri_olustur(a for a in akademisyenler if a.universite.strip())
    return {"veri": veri, "graflar": graflar, "universiteler": universiteler, "veri_raporu": rapor}


def eksik_veri_raporu(rapor, ayrinti_siniri=20):
    if not (rapor.hatalar or rapor.uyarilar):
        return ""
    satirlar = ["Veri okuma sonucu",
               f"Toplam kayıt: {rapor.toplam_kayit} · Başarıyla okunan: {len(rapor.kayitlar)}",
               f"Hatalı kayıt: {rapor.reddedilen_kayit} · Uyarılı kayıt: {rapor.uyarili_kayit}"]
    alanlar = {
        "universite": "üniversite", "alanlar": "çalışma alanı",
        "bolum": "bölüm", "unvan": "unvan", "ulke": "ülke",
        "openalex_id": "OpenAlex kimliği", "resmi_profil": "resmî profil",
        "openalex_yazar": "OpenAlex bağlantısı", "profil_alanlari": "profil alanları",
        "yayin_alanlari": "yayın alanları", "donem": "yayın dönemi",
        "yillik_makale_sayilari": "yıllık yayın sayıları", "yillik_ortalama": "yıllık ortalama",
    }
    eksikler = Counter(sorun.alan for sorun in rapor.uyarilar)
    ozet = [f"{etiket}: {eksikler[alan]}" for alan, etiket in alanlar.items() if eksikler[alan]]
    if ozet:
        satirlar.append("Eksik veri ve tutarlılık uyarıları (kayıt sayısı) · " + ", ".join(ozet))
    if ayrinti_siniri:
        sorunlar = chain((("Hata", sorun) for sorun in rapor.hatalar),
                         (("Uyarı", sorun) for sorun in rapor.uyarilar))
        satirlar.extend(f"{tur} · {sorun}" for tur, sorun in islice(sorunlar, ayrinti_siniri))
        kalan = len(rapor.hatalar) + len(rapor.uyarilar) - ayrinti_siniri
        if kalan > 0:
            satirlar.append(f"{kalan} ayrıntı daha var.")
    if rapor.kayitlar:
        satirlar.append(f"{len(rapor.kayitlar)} akademisyen ile devam ediliyor.")
    return "\n".join(satirlar)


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
    """seçilen grafta düğüm arar tek sonuç varsa bağlantılarını gösterir"""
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
