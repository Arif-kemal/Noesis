"""Alan hiyerarşisi ve yayın bilgisiyle gelişmiş danışman önerileri."""

from collections import Counter
from math import isfinite,log,log1p

from akademisyen_benzerlik import jaccard
from danisman import danisman_universitesini_bul
from hiyerarsi import hiyerarsi_oku
from veri import _YILLAR,_ortalama_tutarli,alan_etiketini_duzenle

_ALAN_AGIRLIKLARI=(("alt",(0.75,0.50,0.30,0.15)),("ust",(0.40,0.20)))

def _alan_puanlari(hiyerarsi,aranan):
    puanlar={aranan:1.0}
    #her yönü bir kez dolaşıyoruz, böylece aynı alanın uzaklığını aday başına hesaplamıyoruz
    for yon,agirliklar in _ALAN_AGIRLIKLARI:
        uzakliklar=hiyerarsi.alan_uzakliklari(aranan,yon=yon,sinir=len(agirliklar))
        for alan,uzaklik in uzakliklar.items():
            if uzaklik:
                anahtar,_=alan_etiketini_duzenle(alan)
                puanlar[anahtar]=agirliklar[uzaklik-1]
    return puanlar

def _log_uretkenlik(kayit):
    uretkenlik=kayit.get("uretkenlik") or {}
    ortalama=uretkenlik.get("yillik_ortalama")
    if type(ortalama) not in (int,float) or ortalama<0:
        return None
    if type(ortalama) is float and not isfinite(ortalama):
        return None
    sayilar=uretkenlik.get("yillik_makale_sayilari") or {}
    #beş yıl da kayıtlıysa onlarla uyuşmayan ortalamayı doğrulanmış saymıyoruz
    if all(type(sayilar.get(yil)) is int and sayilar[yil]>=0 for yil in _YILLAR):
        if not _ortalama_tutarli(ortalama,sayilar):
            return None
    #yayın sayılarındaki büyük farkları logaritmayla azaltıyoruz
    try:
        return log1p(ortalama)
    except OverflowError:
        return log(ortalama+1)

def gelismis_danisman_oner(akademisyenler,ilgi_alanlari,universite=None,limit=10,*,hiyerarsi=None):
    """En fazla on (ad, üniversite, puan, eşleşen alanlar) dörtlüsü döndürür."""
    ilgiler={alan_etiketini_duzenle(alan)[0] for alan in (ilgi_alanlari or ())}
    ilgiler.discard("")
    if not ilgiler or not akademisyenler or limit<=0:
        return []
    universiteler={kayit.get("universite") for kayit in akademisyenler.values() if kayit.get("universite")}
    kurum_filtresi=danisman_universitesini_bul(universite,universiteler)
    adaylar=[]
    frekans=Counter()
    en_yuksek_uretkenlik=0.0
    for ad,kayit in akademisyenler.items():
        yazimlar={}
        for alan in (kayit.get("alanlar") or ()):
            anahtar,yazim=alan_etiketini_duzenle(alan)
            if anahtar:
                yazimlar[anahtar]=min(yazimlar.get(anahtar,yazim),yazim)
        #frekans ve üretkenlik üst sınırını üniversiteye göre elemeden önce hesaplıyoruz
        frekans.update(ilgiler&yazimlar.keys())
        uretkenlik=_log_uretkenlik(kayit)
        if uretkenlik is not None:
            en_yuksek_uretkenlik=max(en_yuksek_uretkenlik,uretkenlik)
        kurum=kayit.get("universite")
        if not kurum_filtresi or kurum==kurum_filtresi:
            adaylar.append((ad,kurum,yazimlar,uretkenlik))
    if not adaylar:
        return []
    if hiyerarsi is None:
        hiyerarsi=hiyerarsi_oku()
    alan_eslesmeleri=[]
    toplam_agirlik=0.0
    akademisyen_sayisi=len(akademisyenler)
    for alan in sorted(ilgiler):
        agirlik=1+log((akademisyen_sayisi+1)/(frekans[alan]+1))
        alan_eslesmeleri.append((agirlik,_alan_puanlari(hiyerarsi,alan)))
        toplam_agirlik+=agirlik
    sonuclar=[]
    for ad,kurum,yazimlar,uretkenlik in adaylar:
        eslesenler=set()
        agirlikli_toplam=0.0
        for agirlik,puanlar in alan_eslesmeleri:
            aday_alanlari=yazimlar.keys()&puanlar.keys()
            if aday_alanlari:
                #her istek için en iyi eşleşmeyi alıp eşitlikte alan adına bakıyoruz
                alan=min(aday_alanlari,key=lambda aday:(-puanlar[aday],aday))
                agirlikli_toplam+=agirlik*puanlar[alan]
                eslesenler.add(yazimlar[alan])
        #eşleşen alanı olmayan aday, yayın bilgisi olsa bile öneriye girmiyor
        if not eslesenler:
            continue
        kapsama=agirlikli_toplam/toplam_agirlik
        benzerlik=jaccard(ilgiler,yazimlar.keys())
        puan=0.70*kapsama+0.10*benzerlik
        if uretkenlik is None:
            #yayın bilgisi eksikse ağırlığını kalan iki bileşene oranla dağıtıyoruz
            puan/=0.80
        elif en_yuksek_uretkenlik:
            puan+=0.20*(uretkenlik/en_yuksek_uretkenlik)
        puan=min(100.0,100*puan)
        sira=(-puan,-kapsama,-benzerlik,ad)
        sonuclar.append((sira,(ad,kurum,puan,sorted(eslesenler))))
    sonuclar.sort()
    return [sonuc for _,sonuc in sonuclar[:min(limit,10)]]
