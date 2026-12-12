"""Noesis veri yönetimi menüsü ve kullanıcı onaylı toplama işlemleri."""

import re
from copy import deepcopy

from akademisyen_alan import ismi_coz,karsilastirma_anahtari
from veri import _YILLAR
from veri_kaydet import veri_cifti_oku,verileri_kaydet
from veri_kaynaklari import (
    DONEM,KaynakHatasi,alanlari_duzenle,ingilizce_gerekli,openalex_kimligi,
    openalex_yazar_ara,openalex_yazar_getir,profil_adresini_dogrula,profil_bilgilerini_cek,
    temiz_metin,uretkenlik_hesapla,yayin_alanlarini_getir,yayin_sayilarini_getir,
)

PROFIL_ALANLARI={"universite":"Üniversite","ulke":"Ülke","bolum":"Bölüm","unvan":"Unvan"}

def _evet(istem):
    return input(f"{istem} (e/h): ").strip().lower() in ("e","evet")

def _metni_dogrula(metin):
    if len(metin)>300 or re.search(r"@|https?://|(?:\+?\d[\d ().-]{7,}\d)",metin,re.I):
        raise ValueError("Kişisel iletişim bilgileri ve bağlantılar bu alana yazılamaz.")
    return metin

def _ingilizce_alanlar(alanlar):
    sonuclar=[]
    for alan in alanlari_duzenle(alanlar):
        #eş adı belli olmayan alanlarda tahmin yürütmek yerine yazımı kullanıcıya doğrulatıyoruz
        while ingilizce_gerekli(alan):
            print(f"İngilizce karşılığı doğrulanmalı: {alan}")
            giris=input("İngilizce etiket (boş = bu alanı atla): ").strip()
            if not giris:
                alan=""
                break
            secenekler=alanlari_duzenle([giris])
            alan=secenekler[0] if secenekler else ""
        if alan:
            sonuclar.append(alan)
    return alanlari_duzenle(sonuclar)

def _elle_alanlar():
    giris=input("Doğrulanmış İngilizce alanlar, noktalı virgülle ayırın (boş = yok): ")
    return _ingilizce_alanlar(giris.split(";"))

def _kayitli_kimlikler(kayitlar):
    sonuc={}
    for ad,kayit in kayitlar.items():
        try:
            kimlik=openalex_kimligi(kayit.get("openalex_id") or "")
        except KaynakHatasi:
            continue
        sonuc.setdefault(kimlik,[]).append(ad)
    return sonuc

def _akademisyeni_sec(kayitlar):
    girdi=input("Akademisyen adı veya OpenAlex kimliği (boş = iptal): ").strip()
    if not girdi:
        return None
    if re.match(r"^(?:A\d|https?://openalex\.org/)",girdi,re.I):
        adlar=_kayitli_kimlikler(kayitlar).get(openalex_kimligi(girdi),[])
        if not adlar:
            print("Bu OpenAlex kimliğine ait bir kayıt bulunamadı.")
            return None
        if len(adlar)>1:
            print("Aynı kimlikle birden fazla kayıt var: "+", ".join(adlar))
            return None
        return adlar[0]
    return ismi_coz(girdi,kayitlar,"akademisyen")

def _profil_al(url,ad):
    try:
        return profil_bilgilerini_cek(url,ad)
    except KaynakHatasi as hata:
        print(hata)
        return {}

def _yazari_yaz(yazar):
    kurum=", ".join(yazar["kurumlar"]) or "kurum bilgisi yok"
    orcid=yazar["orcid"] or "ORCID yok"
    sayi=yazar["yayin_sayisi"] if yazar["yayin_sayisi"] is not None else "bilinmiyor"
    print(f'{yazar["ad"]} · {yazar["id"]} · {kurum} · {orcid} · toplam eser {sayi}')

def _yazari_sec(ad,kimlik,profil):
    #verilen kimlik doğrudan sorgulanabilir, ada göre aramada seçimi kullanıcıya bırakıyoruz
    if kimlik:
        yazar=openalex_yazar_getir(kimlik)
    else:
        adaylar=openalex_yazar_ara(ad)
        if not adaylar:
            print("OpenAlex yazar adayı bulunamadı.")
            return None
        for sira,aday in enumerate(adaylar,start=1):
            print(f"{sira}. ",end="")
            _yazari_yaz(aday)
        secim=input("Doğruladığınız yazar numarası (0 veya boş = iptal): ").strip()
        if not secim or secim=="0":
            return None
        if not re.fullmatch(r"[1-8]",secim) or int(secim)>len(adaylar):
            raise ValueError("Geçerli bir yazar numarası seçin.")
        yazar=adaylar[int(secim)-1]
    _yazari_yaz(yazar)
    kurum=profil.get("universite")
    print(f"Profil adı: {profil.get('ad') or ad} · profil kurumu: {kurum or 'bilgi bulunamadı'}")
    if karsilastirma_anahtari(ad)!=karsilastirma_anahtari(yazar["ad"]):
        print("Profildeki ad ve OpenAlex adı farklı görünüyor. Kimliği kaynak üzerinden kontrol edin.")
    if kurum and not any(karsilastirma_anahtari(kurum)==karsilastirma_anahtari(bilgi) for bilgi in yazar["kurumlar"]):
        print("Profil kurumu OpenAlex’in son kurumlarıyla eşleşmedi. Kurum veya kimlik farklı olabilir.")
    return yazar if _evet("Resmî profil ve OpenAlex kaydı aynı kişiye mi ait?") else None

def _konulari_al(kimlik):
    try:
        return yayin_alanlarini_getir(kimlik)
    except KaynakHatasi as hata:
        print(f"Yayın konusu alınamadı. {hata}")
        return None

def _yayin_alanlarini_sec(konular,mevcut=None):
    if konular:
        print("OpenAlex birincil konuları")
        for sira,(ad,sayi) in enumerate(konular,start=1):
            print(f"{sira}. {ad} · {sayi} makale")
    elif konular==[]:
        print("Adı belirtilmiş yayın konusu bulunamadı.")
    if mevcut is not None:
        print(f"Kayıtlı yayın alanları: {', '.join(mevcut) or 'yok'}")
    giris=input("Alan numaraları (virgülle ayırın), e = elle gir, Enter = alanları koru: ").strip()
    if not giris:
        return mevcut if mevcut is not None else []
    if giris.lower()=="e":
        return _elle_alanlar()
    numaralar=[oge.strip() for oge in giris.split(",")]
    if not konular or any(not re.fullmatch(r"[1-9]|10",n) or int(n)>len(konular) for n in numaralar):
        raise ValueError("Geçerli araştırma alanı numaraları girin.")
    secilen=[]
    for n in dict.fromkeys(numaralar):
        ad=konular[int(n)-1][0]
        duzeltme=input(f"{ad} (Enter = kabul et, yeni İngilizce etiket = düzelt): ").strip()
        secilen.append(duzeltme or ad)
    return _ingilizce_alanlar(secilen)

def _gorunum(deger):
    if isinstance(deger,list):
        return ", ".join(deger) or "yok"
    return temiz_metin(str(deger)) if deger not in (None,"") else "bilgi yok"

def _onizleme(ad,kayit):
    print(f"\nAkademisyen: {ad}")
    for alan,etiket in (*PROFIL_ALANLARI.items(),("openalex_id","OpenAlex kimliği"),
                        ("profil_alanlari","Profil alanları"),("yayin_alanlari","Yayın alanları")):
        print(f"{etiket}: {_gorunum(kayit.get(alan))}")
    kaynaklar=kayit.get("kaynaklar") or {}
    print(f"Resmî profil: {_gorunum(kaynaklar.get('resmi_profil'))}")
    uretkenlik=kayit.get("uretkenlik") or {}
    sayilar=uretkenlik.get("yillik_makale_sayilari") or {}
    for yil in _YILLAR:
        print(f"{yil}: {_gorunum(sayilar.get(yil))}")
    print(f"Yıllık ortalama: {_gorunum(uretkenlik.get('yillik_ortalama'))}")

def _yil_duzenle(kayit):
    sayilar=kayit["uretkenlik"]["yillik_makale_sayilari"].copy()
    for yil in _YILLAR:
        giris=input(f"{yil} (Enter = {sayilar[yil]}): ").strip()
        if giris:
            if not re.fullmatch(r"[0-9]{1,10}",giris):
                raise ValueError("Makale sayısı negatif olmayan tam sayı olmalı.")
            sayilar[yil]=int(giris)
    kayit["uretkenlik"]=uretkenlik_hesapla(sayilar)

def _yeni_kaydi_duzenle(ad,kayit,yazar):
    etiketler={**PROFIL_ALANLARI,"profil_alanlari":"Profil alanları",
                "yayin_alanlari":"Yayın alanları","uretkenlik":"Makale sayıları","ad":"Akademisyen adı"}
    for sira,etiket in enumerate(etiketler.values(),start=1):
        print(f"{sira}. {etiket}")
    secim=input("Düzenlenecek alan (0 = geri): ").strip()
    alan=next((alan for sira,alan in enumerate(etiketler,start=1) if str(sira)==secim),None)
    if alan=="ad":
        yeni=_metni_dogrula(temiz_metin(input("Doğrulanmış tam ad: ")))
        if not yeni or not _evet(f"{yeni} adı aynı OpenAlex yazarıyla ({yazar['id']}) doğrulandı mı?"):
            return ad
        return yeni
    if alan=="uretkenlik":
        _yil_duzenle(kayit)
    elif alan in ("profil_alanlari","yayin_alanlari"):
        kayit[alan]=_elle_alanlar()
    elif alan in PROFIL_ALANLARI:
        kayit[alan]=_metni_dogrula(temiz_metin(input(f"{etiketler[alan]}: ")))
    return ad

def _kaydi_onayla(yol,once,ad,kayit):
    _onizleme(ad,kayit)
    if not _evet("Bu kayıt JSON ve CSV dosyalarına kaydedilsin mi?"):
        print("İşlem iptal edildi.")
        return False
    sonuc=verileri_kaydet(yol,once,ad,kayit)
    print("JSON ve CSV kaydedildi." if sonuc else "Güncellenecek bir bilgi bulunamadı.")
    return sonuc

def _kimlik_cakismasi(yol,kayitlar,once,kimlik):
    adlar=_kayitli_kimlikler(kayitlar).get(kimlik,[])
    if adlar:
        #aynı kişiyi ikinci kez eklemek yerine kayıt tekse doğrulama menüsünü açıyoruz
        print(f"OpenAlex kimliği zaten kayıtlı: {', '.join(adlar)}")
        if len(adlar)==1 and _evet("Bu kaydın doğrulamasını açmak ister misiniz?"):
            return True,akademisyen_kontrol_et(yol,kayitlar,once,adlar[0])
    return bool(adlar),False

def _ad_cakismasi(ad,kayitlar):
    if ad in kayitlar:
        print("Bu tam ad JSON’da zaten kayıt anahtarı. Aynı adla ikinci kayıt eklenemez.")
        return True
    #türkçe harf farkı olası bir tekrar gösterebilir ama iki kişinin aynı olduğunu kanıtlamaz
    anahtar=karsilastirma_anahtari(ad)
    benzer=[isim for isim in kayitlar if karsilastirma_anahtari(isim)==anahtar]
    if benzer:
        print("Benzer yazımı olan kayıtlar: "+", ".join(benzer))
        return not _evet("Yeni akademisyenin farklı bir kişi olduğunu doğruladınız mı?")
    return False

def akademisyen_ekle(yol,kayitlar,once):
    """Kaynakları toplayıp kullanıcı önizlemesinden sonra tek akademisyen ekler."""
    ad=_metni_dogrula(temiz_metin(input("Akademisyen adı (boş = iptal): ")))
    if not ad:
        return False
    url=input("Resmî profil bağlantısı (boş = iptal): ").strip()
    if not url:
        return False
    profil_adresini_dogrula(url)
    kimlik=input("OpenAlex kimliği veya bağlantısı (bilmiyorsanız boş bırakın): ").strip()
    if kimlik:
        kimlik=openalex_kimligi(kimlik)
        cakisma,degisti=_kimlik_cakismasi(yol,kayitlar,once,kimlik)
        if cakisma:
            return degisti
    if _ad_cakismasi(ad,kayitlar):
        return False
    profil=_profil_al(url,ad)
    if profil.get("ad") and karsilastirma_anahtari(profil["ad"])!=karsilastirma_anahtari(ad):
        print(f"Profilde farklı ad bulundu: {profil['ad']}")
        if not _evet("Profilin aynı kişiye ait olduğunu doğruladınız mı?"):
            return False
    yazar=_yazari_sec(ad,kimlik,profil)
    if yazar is None:
        print("İşlem iptal edildi.")
        return False
    kimlik=yazar["id"]
    cakisma,degisti=_kimlik_cakismasi(yol,kayitlar,once,kimlik)
    if cakisma:
        return degisti
    sayilar=yayin_sayilarini_getir(kimlik)
    konular=_konulari_al(kimlik)
    kayit={alan:_metni_dogrula(profil.get(alan,"")) for alan in PROFIL_ALANLARI}
    kayit["openalex_id"]=kimlik
    kayit["profil_alanlari"]=_ingilizce_alanlar(profil.get("profil_alanlari",[]))
    kayit["yayin_alanlari"]=_yayin_alanlarini_sec(konular)
    kayit["uretkenlik"]=uretkenlik_hesapla(sayilar)
    kayit["kaynaklar"]={"resmi_profil":url,"openalex_yazar":f"https://openalex.org/{kimlik}"}
    eski_ad=ad
    while True:
        _onizleme(ad,kayit)
        secim=input("1. Kaydet  2. Bilgileri düzenle  3. İptal: ").strip()
        if secim=="1":
            if ad!=eski_ad and _ad_cakismasi(ad,kayitlar):
                return False
            sonuc=verileri_kaydet(yol,once,ad,kayit)
            print("Akademisyen JSON ve CSV dosyalarına eklendi.")
            return sonuc
        if secim in ("0","3"):
            print("İşlem iptal edildi.")
            return False
        if secim=="2":
            try:
                ad=_yeni_kaydi_duzenle(ad,kayit,yazar)
            except ValueError as hata:
                print(hata)
            continue
        print("Geçersiz seçim.")

def bilgileri_karsilastir(kayit,profil,sayilar):
    """Eksik, doğrulanmış ve inceleme gerektiren kaynak bilgilerini gösterir."""
    print(f"{'Bilgi':<20} {'Kayıtlı':<32} {'Güncel':<32} Durum")
    satirlar=[(etiket,kayit.get(alan),profil.get(alan)) for alan,etiket in PROFIL_ALANLARI.items()]
    satirlar.append(("Profil alanları",kayit.get("profil_alanlari"),profil.get("profil_alanlari")))
    eski=kayit.get("uretkenlik") or {}
    eski_sayilar=eski.get("yillik_makale_sayilari") or {}
    yeni=uretkenlik_hesapla(sayilar) if sayilar is not None else {}
    for yil in _YILLAR:
        satirlar.append((yil,eski_sayilar.get(yil),sayilar.get(yil) if sayilar is not None else None))
    satirlar.append(("Yıllık ortalama",eski.get("yillik_ortalama"),yeni.get("yillik_ortalama")))
    for etiket,kayitli,guncel in satirlar:
        if guncel in (None,"",[]):
            durum="kaynakta bulunamadı"
        elif kayitli==guncel:
            durum="aynı"
        else:
            durum="inceleyin" if etiket=="Profil alanları" else "farklı"
        print(f"{etiket:<20} {_gorunum(kayitli):<32} {_gorunum(guncel):<32} {durum}")

def _degisen_uretkenlik(eski,sayilar):
    if sayilar is None:
        return None
    yeni=uretkenlik_hesapla(sayilar)
    return yeni if yeni!=eski.get("uretkenlik") else None

def _aday_degisimler(kayit,profil,sayilar,konular):
    degisiklikler={}
    for alan,etiket in PROFIL_ALANLARI.items():
        deger=profil.get(alan)
        if deger and deger!=kayit.get(alan) and _evet(f"{etiket} güncellensin mi?"):
            degisiklikler[alan]=_metni_dogrula(deger)
    alanlar=profil.get("profil_alanlari")
    if alanlar and alanlar!=kayit.get("profil_alanlari") and _evet("Profil alanları bu kaynakla güncellensin mi?"):
        yeni=_ingilizce_alanlar(alanlar)
        if yeni:
            degisiklikler["profil_alanlari"]=yeni
    uretkenlik=_degisen_uretkenlik(kayit,sayilar)
    if uretkenlik and _evet("Yıllık makale sayıları ve ortalama güncellensin mi?"):
        degisiklikler["uretkenlik"]=uretkenlik
    if konular and _evet("Yayın alanlarını inceleyip değiştirmek ister misiniz?"):
        degisiklikler["yayin_alanlari"]=_yayin_alanlarini_sec(konular,kayit.get("yayin_alanlari",[]))
    return {**deepcopy(kayit),**degisiklikler}

def _degisiklikleri_onayla(yol,once,ad,kayit,aday):
    if aday==kayit:
        print("Güncellenecek bir bilgi bulunamadı.")
        return False
    return _kaydi_onayla(yol,once,ad,aday)

def akademisyen_kontrol_et(yol,kayitlar,once,ad=None):
    """Saklı profil ve yazar kaynaklarını karşılaştırır, açık onayla alanları günceller."""
    ad=ad or _akademisyeni_sec(kayitlar)
    if not ad:
        return False
    kayit=kayitlar[ad]
    url=(kayit.get("kaynaklar") or {}).get("resmi_profil")
    profil=_profil_al(url,ad) if url else {}
    if not url:
        print("Kayıtlı resmî profil bağlantısı yok.")
    sayilar,konular=None,None
    profil_dogrulandi=bool(profil.get("ad")) and karsilastirma_anahtari(profil["ad"])==karsilastirma_anahtari(ad)
    if not profil_dogrulandi and profil:
        print("Profildeki kişi adı doğrulanamadı. Alınan profil bilgileri yalnızca inceleme için gösteriliyor.")
    try:
        yazar=openalex_yazar_getir(kayit.get("openalex_id") or "")
        _yazari_yaz(yazar)
        if karsilastirma_anahtari(yazar["ad"])!=karsilastirma_anahtari(ad):
            raise KaynakHatasi("OpenAlex adı farklı görünüyor. Yayın bilgilerini güncellemeden önce kimliği doğrulayın.")
        sayilar=yayin_sayilarini_getir(yazar["id"])
        konular=_konulari_al(yazar["id"])
    except KaynakHatasi as hata:
        print(hata)
    bilgileri_karsilastir(kayit,profil,sayilar)
    if konular:
        print("İnceleme için güncel yayın konuları: "+", ".join(f"{alan} ({sayi})" for alan,sayi in konular))
    if not _evet("Güncellenecek bilgileri tek tek seçmek ister misiniz?"):
        return False
    aday=_aday_degisimler(kayit,profil if profil_dogrulandi else {},sayilar,konular)
    return _degisiklikleri_onayla(yol,once,ad,kayit,aday)

def yayinlari_guncelle(yol,kayitlar,once):
    """Seçili akademisyenin yıllık istatistiklerini ve onaylanan yayın alanlarını yeniler."""
    ad=_akademisyeni_sec(kayitlar)
    if ad is None:
        return False
    kayit=kayitlar[ad]
    kimlik=openalex_kimligi(kayit.get("openalex_id") or "")
    sayilar=yayin_sayilarini_getir(kimlik)
    konular=_konulari_al(kimlik)
    bilgileri_karsilastir(kayit,{},sayilar)
    aday=_aday_degisimler(kayit,{},sayilar,konular)
    return _degisiklikleri_onayla(yol,once,ad,kayit,aday)

def veri_yonetimi_menusu(yol):
    """Açık kullanıcı seçimiyle veri yönetimini başlatır."""
    islemler={"1":akademisyen_ekle,"2":akademisyen_kontrol_et,"3":yayinlari_guncelle}
    try:
        while True:
            print("\nAkademisyen veri yönetimi\n1. Yeni akademisyen ekle\n2. Akademisyen bilgilerini kontrol et"
                  "\n3. Yayın bilgilerini güncelle\n4. Ana menüye dön (0 da kullanılabilir)")
            secim=input("Seçiminiz: ").strip()
            if secim in ("0","4"):
                return False
            if secim not in islemler:
                print("Geçersiz seçim. 1–4 arasında bir seçenek veya 0 girin.")
                continue
            try:
                kayitlar,once=veri_cifti_oku(yol)
                if islemler[secim](yol,kayitlar,once):
                    return True
            except (ValueError,OSError) as hata:
                print(f"Veri yönetimi işlemi tamamlanamadı. {hata}")
    except (EOFError,KeyboardInterrupt):
        print("\nVeri yönetimi iptal edildi.")
        return False
