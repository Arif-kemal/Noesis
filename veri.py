"""Noesis akademisyen verilerini JSON veya CSV dosyasından okur."""

import csv
import json
import math
from dataclasses import dataclass,field
from fractions import Fraction
from pathlib import Path

__all__=["alan_etiketini_duzenle","veri_oku","veri_raporlu_oku"]

_METIN_ALANLARI=("universite","ulke","bolum","unvan","openalex_id")
_ALAN_LISTELERI=("profil_alanlari","yayin_alanlari")
_YILLAR=("2021","2022","2023","2024","2025")
_KAYNAK_ALANLARI=("resmi_profil","openalex_yazar")
_CSV_BASLIKLARI=(
    "ad_soyad",*_METIN_ALANLARI,*_ALAN_LISTELERI,"donem",
    *(f"makale_{yil}" for yil in _YILLAR),"yillik_ortalama",*_KAYNAK_ALANLARI,
)
_ALAN_ES_ADLARI={
    "ml":"Machine Learning",
    "machine learning":"Machine Learning",
    "high performance computing":"High Performance Computing",
    "high-performance computing":"High Performance Computing",
    "time series analysis":"Time Series Analysis",
    "time-series analysis":"Time Series Analysis",
    "topic modeling":"Topic Modeling",
    "topic modelling":"Topic Modeling",
    "performance modeling":"Performance Modeling",
    "performance modelling":"Performance Modeling",
    "data visualization":"Data Visualization",
    "data visualisation":"Data Visualization",
    "human–computer interaction":"Human–Computer Interaction",
    "human-computer interaction":"Human–Computer Interaction",
}

@dataclass(frozen=True)
class VeriSorunu:
    konum: str
    ad: str
    alan: str
    mesaj: str

    def __str__(self):
        kayit=f"{self.konum} ({self.ad!r})" if self.ad.strip() else self.konum
        return f"{kayit} · {self.alan}: {self.mesaj}"

@dataclass
class VeriRaporu:
    kayitlar: dict=field(default_factory=dict)
    toplam_kayit: int=0
    reddedilen_kayit: int=0
    uyarili_kayit: int=0
    hatalar: list[VeriSorunu]=field(default_factory=list)
    uyarilar: list[VeriSorunu]=field(default_factory=list)

class _JsonCiftleri(list):
    """JSON nesnelerinin anahtar sırasını ve tekrarlarını tutar."""

def _json_nesnesi(ciftler,tekrar_bildir=None):
    nesne={}
    for anahtar,deger in ciftler:
        #sözlüğe aktarırken aynı ad veya alanın üzerine yazılmasını önlüyoruz
        if anahtar in nesne:
            if tekrar_bildir is None:
                raise ValueError(f"JSON dosyasında yinelenen ad veya alan: {anahtar!r}")
            tekrar_bildir(anahtar)
            continue
        nesne[anahtar]=deger
    return nesne

def _json_kayitlari(dosya):
    #yinelenen kayıtların yerini göstermek için kökteki çiftleri olduğu gibi tutuyoruz
    kayitlar=json.load(dosya,object_pairs_hook=_JsonCiftleri)
    if not isinstance(kayitlar,_JsonCiftleri):
        raise ValueError("JSON kökü, akademisyen adlarıyla anahtarlanan bir nesne olmalı.")
    for sira,(ad,kayit) in enumerate(kayitlar,1):
        yield ad,kayit,f"JSON kaydı {sira}"

def _json_kaydi_duzenle(deger,bildir,alan=""):
    if isinstance(deger,_JsonCiftleri):
        on_ek=f"{alan}." if alan else ""
        ciftler=((ad,_json_kaydi_duzenle(alt,bildir,on_ek+ad)) for ad,alt in deger)
        return _json_nesnesi(ciftler,lambda ad:bildir(on_ek+ad,"Yinelenen JSON alanı."))
    if isinstance(deger,list):
        return [_json_kaydi_duzenle(oge,bildir,f"{alan}[{sira}]") for sira,oge in enumerate(deger,1)]
    return deger

def _csv_degeri(hucre,alan,bildir,*,liste=False):
    #sayısal hücre boşsa değeri bilinmiyor, listelerdeyse geçerli bir JSON dizisi bekliyoruz
    if not liste and not hucre.strip():
        return None
    try:
        deger=json.loads(hucre,object_pairs_hook=_json_nesnesi)
    except (ValueError,RecursionError):
        bildir(alan,"Hücre geçerli bir JSON değeri içermiyor.")
        return [] if liste else None
    if deger is None and not liste:
        bildir(alan,"Eksik sayı için hücre boş olmalı.")
    return deger

def _csv_kayitlari(dosya):
    okuyucu=csv.reader(dosya,strict=True)
    try:
        basliklar=next(okuyucu,[])
        #sütun sırası değişebilir ama başlıklar eksik veya tekrarlı olamaz
        if len(basliklar)!=len(_CSV_BASLIKLARI) or set(basliklar)!=set(_CSV_BASLIKLARI):
            raise ValueError(f"Geçersiz CSV başlığı. Beklenen sütunlar: {', '.join(_CSV_BASLIKLARI)}.")
        while True:
            #çok satırlı hücrelerde kaydın başladığı fiziksel satırı bildiriyoruz
            satir_no=okuyucu.line_num+1
            hucreler=next(okuyucu,None)
            if hucreler is None:
                break
            if not hucreler:
                continue
            satir=dict(zip(basliklar,hucreler))
            if len(hucreler)>len(basliklar):
                satir[None]=True
            yield satir.get("ad_soyad",""),satir,f"CSV satırı {satir_no}"
    except csv.Error as hata:
        raise ValueError(f"Geçersiz CSV yapısı, satır {okuyucu.line_num}: {hata}") from hata

def _csv_kaydi_duzenle(satir,bildir):
    if None in satir:
        bildir("satır","Başlıkta karşılığı olmayan ek hücre var.")
    for alan in _CSV_BASLIKLARI:
        if alan!="ad_soyad" and alan not in satir:
            bildir(alan,"Hücre eksik.")
    #iki dosya biçiminde aynı doğrulama kurallarını kullanabilmek için yapıları eşitliyoruz
    kayit={alan:satir.get(alan) for alan in _METIN_ALANLARI}
    for alan in _ALAN_LISTELERI:
        if alan in satir:
            kayit[alan]=_csv_degeri(satir[alan],alan,bildir,liste=True)
    sayilar={}
    for yil in _YILLAR:
        alan=f"makale_{yil}"
        sayilar[yil]=_csv_degeri(satir.get(alan,""),alan,bildir)
    kayit["uretkenlik"]={
        "donem":satir.get("donem"),"yillik_makale_sayilari":sayilar,
        "yillik_ortalama":_csv_degeri(satir.get("yillik_ortalama",""),"yillik_ortalama",bildir),
    }
    kayit["kaynaklar"]={alan:satir.get(alan) for alan in _KAYNAK_ALANLARI}
    return kayit

def _nesne(deger,alan,bildir):
    if deger is None:
        return {}
    if not isinstance(deger,dict):
        bildir(alan,"Nesne olmalı.")
        return {}
    return deger

def _metin(deger,alan,bildir):
    if deger is None or deger=="":
        return None
    if not isinstance(deger,str):
        bildir(alan,"Metin olmalı.")
        return None
    return deger

def _alan_listesi(deger,alan,bildir):
    if not isinstance(deger,list) or not all(isinstance(etiket,str) for etiket in deger):
        bildir(alan,"Metinlerden oluşan bir liste olmalı.")
        return []
    return deger

def _sayi(deger,alan,bildir,*,tam_sayi):
    if deger is None:
        return None
    #bool değerleri int sayılmasın diye tipe doğrudan bakıyoruz
    if type(deger) is int and deger>=0:
        return deger
    if not tam_sayi and type(deger) is float and math.isfinite(deger) and deger>=0:
        return deger
    beklenen="negatif olmayan bir tam sayı" if tam_sayi else "negatif olmayan sonlu bir sayı"
    bildir(alan,f"Değer {beklenen} olmalı.")
    return None

def _kaydi_duzenle(kayit,bildir):
    if not isinstance(kayit,dict):
        bildir("kayıt","Akademisyen kaydı bir nesne olmalı.")
        return {}
    uretkenlik=_nesne(kayit.get("uretkenlik"),"uretkenlik",bildir)
    ham_makale_sayilari=_nesne(
        uretkenlik.get("yillik_makale_sayilari"),"yillik_makale_sayilari",bildir
    )
    kaynaklar=_nesne(kayit.get("kaynaklar"),"kaynaklar",bildir)
    duzenlenmis_kayit={alan:_metin(kayit.get(alan),alan,bildir) for alan in _METIN_ALANLARI}
    for alan in _ALAN_LISTELERI:
        duzenlenmis_kayit[alan]=_alan_listesi(kayit.get(alan,[]),alan,bildir)
    donem=_metin(uretkenlik.get("donem"),"donem",bildir)
    makale_sayilari={}
    for yil in _YILLAR:
        makale_sayilari[yil]=_sayi(ham_makale_sayilari.get(yil),f"makale_{yil}",bildir,tam_sayi=True)
    yillik_ortalama=_sayi(uretkenlik.get("yillik_ortalama"),"yillik_ortalama",bildir,tam_sayi=False)
    duzenlenmis_kayit["uretkenlik"]={
        "donem":donem,"yillik_makale_sayilari":makale_sayilari,"yillik_ortalama":yillik_ortalama,
    }
    duzenlenmis_kayit["kaynaklar"]={
        alan:_metin(kaynaklar.get(alan),alan,bildir) for alan in _KAYNAK_ALANLARI
    }
    return duzenlenmis_kayit

def alan_etiketini_duzenle(etiket):
    """Alan etiketinin karşılaştırma anahtarını ve yazımını döndürür."""
    etiket=etiket.strip()
    #büyük ve küçük harfleri eşleştirip noktalı i'den kalan işareti siliyoruz
    anahtar=etiket.casefold().replace("i\u0307","i")
    #farklı yazılan aynı alanları tek düğümde toplamak için kayıtlı eş adları kullanıyoruz
    if anahtar in _ALAN_ES_ADLARI:
        etiket=_ALAN_ES_ADLARI[anahtar]
        anahtar=etiket.casefold()
    return anahtar,etiket

def _alanlari_birlestir(kayitlar):
    yazimlar={}
    for kayit in kayitlar.values():
        #profil ve yayın alanlarını tekrar saymamak için küme kullandık
        alan_anahtarlari=set()
        for liste_adi in _ALAN_LISTELERI:
            for etiket in kayit[liste_adi]:
                anahtar,yazim=alan_etiketini_duzenle(etiket)
                if not anahtar:
                    continue
                #kayıt sırası değişse de aynı yazımı seçmek için en küçük yazımı alıyoruz
                yazimlar[anahtar]=min(yazimlar.get(anahtar,yazim),yazim)
                alan_anahtarlari.add(anahtar)
        kayit["alanlar"]=alan_anahtarlari
    #yazımlar belli olunca her akademisyene aynı alan adlarını veriyoruz
    for kayit in kayitlar.values():
        kayit["alanlar"]={yazimlar[anahtar] for anahtar in kayit["alanlar"]}

def _ortalama_tutarli(ortalama,sayilar):
    #kayıtlı değeri değiştirmeden tam sayı toplamıyla karşılaştırıyoruz
    beklenen=Fraction(sum(sayilar[yil] for yil in _YILLAR),len(_YILLAR))
    return abs(Fraction(ortalama)-beklenen)<=Fraction(1,10**9)

def _eksikleri_bildir(kayit,konum,ad,uyarilar):
    for alan in _METIN_ALANLARI:
        if not (kayit[alan] or "").strip():
            uyarilar.append(VeriSorunu(konum,ad,alan,"Bilgi eksik."))
    for alan,deger in kayit["kaynaklar"].items():
        if not (deger or "").strip():
            uyarilar.append(VeriSorunu(konum,ad,alan,"Kaynak bağlantısı eksik."))
    alan_sayisi=0
    for alan in _ALAN_LISTELERI:
        if any(etiket.strip() for etiket in kayit[alan]):
            alan_sayisi+=1
        else:
            uyarilar.append(VeriSorunu(konum,ad,alan,"Çalışma alanı listesi boş."))
    if alan_sayisi==0:
        uyarilar.append(VeriSorunu(konum,ad,"alanlar","Akademisyen çalışma alanı bağlantısı olmadan yüklendi."))
    uretkenlik=kayit["uretkenlik"]
    if not (uretkenlik["donem"] or "").strip():
        uyarilar.append(VeriSorunu(konum,ad,"donem","Yayın dönemi eksik."))
    sayilar=uretkenlik["yillik_makale_sayilari"]
    eksik_yillar=[yil for yil,sayi in sayilar.items() if sayi is None]
    if eksik_yillar:
        uyarilar.append(VeriSorunu(konum,ad,"yillik_makale_sayilari",f"Yayın sayısı bilinmiyor ({', '.join(eksik_yillar)})."))
    ortalama=uretkenlik["yillik_ortalama"]
    if ortalama is None:
        uyarilar.append(VeriSorunu(konum,ad,"yillik_ortalama","Yıllık ortalama eksik."))
    elif not eksik_yillar and not _ortalama_tutarli(ortalama,sayilar):
        uyarilar.append(VeriSorunu(konum,ad,"yillik_ortalama","Kayıtlı ortalama yıllık sayılarla uyuşmuyor."))

def _veriyi_oku(dosya_yolu,raporlu):
    yol=Path(dosya_yolu)
    okuyucular={".json":(_json_kayitlari,_json_kaydi_duzenle),".csv":(_csv_kayitlari,_csv_kaydi_duzenle)}
    uzanti=yol.suffix.lower()
    if uzanti not in okuyucular:
        raise ValueError(f"Desteklenmeyen dosya uzantısı: {yol.name!r}. JSON veya CSV bekleniyor.")
    oku,bicimi_duzenle=okuyucular[uzanti]
    rapor=VeriRaporu()
    gorulen_adlar=set()
    try:
        with yol.open(encoding="utf-8-sig",newline="") as dosya:
            for ad,ham_kayit,konum in oku(dosya):
                rapor.toplam_kayit+=1
                onceki_hata_sayisi=len(rapor.hatalar)
                def hata_bildir(alan,mesaj):
                    sorun=VeriSorunu(konum,ad,alan,mesaj)
                    if not raporlu:
                        raise ValueError(str(sorun))
                    rapor.hatalar.append(sorun)

                if not ad.strip():
                    hata_bildir("ad_soyad","Akademisyen adı boş olamaz.")
                elif ad in gorulen_adlar:
                    hata_bildir("ad_soyad","Yinelenen akademisyen adı.")
                gorulen_adlar.add(ad)
                kayit=_kaydi_duzenle(bicimi_duzenle(ham_kayit,hata_bildir),hata_bildir)
                #bir kayıtta birden çok sorun olsa da o kaydı yalnızca bir kez reddediyoruz
                if len(rapor.hatalar)>onceki_hata_sayisi:
                    rapor.reddedilen_kayit+=1
                    continue
                rapor.kayitlar[ad]=kayit
                if raporlu:
                    onceki_uyari_sayisi=len(rapor.uyarilar)
                    _eksikleri_bildir(kayit,konum,ad,rapor.uyarilar)
                    if len(rapor.uyarilar)>onceki_uyari_sayisi:
                        rapor.uyarili_kayit+=1
    except json.JSONDecodeError as hata:
        raise ValueError(f"Geçersiz JSON, {yol.name}: {hata}") from hata
    except UnicodeDecodeError as hata:
        raise ValueError(f"{yol.name}: geçersiz UTF-8 verisi.") from hata
    except RecursionError as hata:
        raise ValueError(f"{yol.name}: JSON yapısı güvenle okunamayacak kadar iç içe.") from hata
    _alanlari_birlestir(rapor.kayitlar)
    return rapor

def veri_oku(dosya_yolu):
    """Kayıt hatasında durur, başarılı okumada akademisyen sözlüğü döndürür."""
    return _veriyi_oku(dosya_yolu,raporlu=False).kayitlar

def veri_raporlu_oku(dosya_yolu):
    """Dosya yapısı sağlamsa geçerli kayıtları ve kayıt bazındaki sorunları döndürür."""
    return _veriyi_oku(dosya_yolu,raporlu=True)
