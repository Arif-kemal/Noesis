"""Sorgu 10 için akademik danışman önerileri."""

from akademisyen_benzerlik import jaccard,universite_anahtari
from veri import alan_etiketini_duzenle

def danisman_oner(akademisyenler,ilgi_alanlari,universite=None,limit=10):
    """En fazla 10 (ad, üniversite, puan, ortak alanlar) dörtlüsü döndürür."""
    #aynı ilgi alanının farklı yazımlarını bir kez saymak için küme kullandık
    ilgi_anahtarlari=set()
    for alan in ilgi_alanlari:
        anahtar,_=alan_etiketini_duzenle(alan)
        if anahtar:
            ilgi_anahtarlari.add(anahtar)
    if not ilgi_anahtarlari or limit<=0:
        return []
    universite_filtresi=universite_anahtari(universite)
    sonuclar=[]
    for ad,kayit in akademisyenler.items():
        aday_universite=kayit["universite"]
        #üniversite seçilmişse harf ve boşluk farklarını yok sayarak karşılaştırıyoruz
        if universite_filtresi and universite_anahtari(aday_universite)!=universite_filtresi:
            continue
        #puanı alan anahtarlarıyla hesaplayıp sonuçta alanların kayıtlı yazımını gösteriyoruz
        alan_yazimlari={}
        for alan in kayit["alanlar"]:
            anahtar,_=alan_etiketini_duzenle(alan)
            alan_yazimlari[anahtar]=alan
        aday_alanlari=set(alan_yazimlari)
        #jaccard puanı ortak alanların toplam tekrarsız alanlara oranı
        puan=jaccard(ilgi_anahtarlari,aday_alanlari)
        if puan>0:
            ortak_anahtarlar=ilgi_anahtarlari&aday_alanlari
            ortak_alanlar=sorted(alan_yazimlari[anahtar] for anahtar in ortak_anahtarlar)
            sonuclar.append((ad,aday_universite,puan,ortak_alanlar))
    #önce yüksek puana bakıyoruz ve puanlar eşitse ada göre sıralıyoruz
    sonuclar.sort(key=lambda oneri:(-oneri[2],oneri[0]))
    return sonuclar[:min(limit,10)]
