"""Akademisyen verisini tek işlem olarak JSON ve CSV dosyalarına kaydeder."""

import csv
import hashlib
import json
import os
import re
import shutil
from contextlib import contextmanager
from io import StringIO
from pathlib import Path
from tempfile import mkdtemp

from veri import _ALAN_LISTELERI,_CSV_BASLIKLARI,_KAYNAK_ALANLARI,_METIN_ALANLARI,_YILLAR,_json_nesnesi,veri_oku


def _dosyalar(yol):
    yol=Path(yol)
    if yol.suffix.lower() not in (".json",".csv"):
        raise ValueError("Veri yönetimi için JSON veya CSV dosyası seçin.")
    diger_uzanti=".csv" if yol.suffix.lower()==".json" else ".json"
    diger=yol.with_suffix(diger_uzanti)
    if diger.is_symlink() or yol.is_symlink():
        raise ValueError("Veri dosyaları sembolik bağlantı olamaz.")
    if not diger.is_file():
        buyuk=diger.with_suffix(diger_uzanti.upper())
        if buyuk.is_file():
            diger=buyuk
    yollar=(yol,diger) if yol.suffix.lower()==".json" else (diger,yol)
    if any(dosya.is_symlink() for dosya in yollar):
        raise ValueError("Veri dosyaları sembolik bağlantı olamaz.")
    return tuple(dosya.absolute() for dosya in yollar)

def _islem_dizini(yollar):
    kimlik=hashlib.sha256("\0".join(yol.name for yol in yollar).encode()).hexdigest()[:20]
    return yollar[0].parent/f".noesis-veri-{kimlik}"

@contextmanager
def _kilitle(dizin):
    if dizin.is_symlink():
        raise ValueError("Veri yedeği dizini sembolik bağlantı olamaz.")
    dizin.mkdir(mode=0o700,exist_ok=True)
    with (dizin/"kilit").open("a+b") as kilit:
        if os.name=="nt":
            import msvcrt
            if not kilit.tell():
                kilit.write(b"\0")
                kilit.flush()
            kilit.seek(0)
            msvcrt.locking(kilit.fileno(),msvcrt.LK_LOCK,1)
        else:
            import fcntl
            fcntl.flock(kilit.fileno(),fcntl.LOCK_EX)
        yield

def _esitle(dizin):
    if os.name!="nt":
        tanimlayici=os.open(dizin,os.O_RDONLY|os.O_DIRECTORY)
        try:
            os.fsync(tanimlayici)
        finally:
            os.close(tanimlayici)

def _yaz(yol,icerik):
    with yol.open("wb") as dosya:
        dosya.write(icerik)
        dosya.flush()
        os.fsync(dosya.fileno())

def _icerigi_koru(kaynak,hedef):
    shutil.copymode(kaynak,hedef)
    with hedef.open("rb") as dosya:
        os.fsync(dosya.fileno())

def _geri_al(yollar,dizin):
    isaret=dizin/"bekleyen"
    if not isaret.exists():
        return
    ad=isaret.read_text(encoding="ascii")
    if not re.fullmatch(r"islem-[a-z0-9_]+",ad):
        raise ValueError("Bekleyen veri işleminin yedek kaydı okunamadı.")
    islem=dizin/ad
    yedekler=[islem/f"once{uzanti}" for uzanti in (".json",".csv")]
    #bir yedek eksikse diğer dosyanın da değişmemesi için ikisini yazmadan önce okuyoruz
    kopyalar=[yedek.read_bytes() for yedek in yedekler]
    for hedef,yedek,icerik in zip(yollar,yedekler,kopyalar):
        geri=islem/f"geri{yedek.suffix}"
        _yaz(geri,icerik)
        _icerigi_koru(yedek,geri)
        os.replace(geri,hedef)
    _esitle(yollar[0].parent)
    isaret.unlink()
    _esitle(dizin)

def bekleyen_kaydi_kurtar(yol):
    """Önceki yazma kesildiyse dosyaları değiştirme öncesine döndürür."""
    try:
        yollar=_dosyalar(yol)
    except ValueError:
        return
    dizin=_islem_dizini(yollar)
    if dizin.exists():
        with _kilitle(dizin):
            _geri_al(yollar,dizin)

def _cifti_oku(yollar):
    if any(not yol.is_file() for yol in yollar):
        raise ValueError("Aynı klasörde ve aynı adda hem JSON hem CSV dosyası bulunmalı.")
    kopyalar=tuple(yol.read_bytes() for yol in yollar)
    #raporlu okumada elenen kayıtlar kaybolmasın diye kaydetmeden önce iki dosyayı da katı okuyoruz
    if veri_oku(yollar[0])!=veri_oku(yollar[1]):
        raise ValueError("Mevcut JSON ve CSV kayıtları farklı. Veri kaydı durduruldu.")
    return json.loads(kopyalar[0],object_pairs_hook=_json_nesnesi),kopyalar

def veri_cifti_oku(yol):
    """İşleme başlarken ham JSON ve her iki dosyanın içeriğini alır."""
    yollar=_dosyalar(yol)
    dizin=_islem_dizini(yollar)
    if dizin.exists():
        with _kilitle(dizin):
            _geri_al(yollar,dizin)
            return _cifti_oku(yollar)
    return _cifti_oku(yollar)

def _csv_icerigi(kayitlar,orijinal):
    tampon=StringIO(newline="")
    bitis="\r\n" if b"\r\n" in orijinal else "\n"
    yazici=csv.writer(tampon,lineterminator=bitis)
    yazici.writerow(_CSV_BASLIKLARI)
    for ad,kayit in kayitlar.items():
        uretkenlik=kayit.get("uretkenlik") or {}
        sayilar=uretkenlik.get("yillik_makale_sayilari") or {}
        kaynaklar=kayit.get("kaynaklar") or {}
        yazici.writerow([
            ad,*(kayit.get(alan) for alan in _METIN_ALANLARI),
            *(json.dumps(kayit.get(alan,[]),ensure_ascii=False) for alan in _ALAN_LISTELERI),
            uretkenlik.get("donem"),*(sayilar.get(yil) for yil in _YILLAR),
            uretkenlik.get("yillik_ortalama"),*(kaynaklar.get(alan) for alan in _KAYNAK_ALANLARI),
        ])
    kodlama="utf-8-sig" if orijinal.startswith(b"\xef\xbb\xbf") else "utf-8"
    return tampon.getvalue().encode(kodlama)

def verileri_kaydet(yol,once,ad,kayit):
    """Bir kaydı iki dosyaya birlikte yazar ve değişiklik durumunu bildirir."""
    yollar=_dosyalar(yol)
    dizin=_islem_dizini(yollar)
    with _kilitle(dizin):
        _geri_al(yollar,dizin)
        ham,kopyalar=_cifti_oku(yollar)
        if kopyalar!=once:
            raise ValueError("Dosyalar inceleme sırasında değişti. İşlemi yeniden başlatın.")
        if ad in ham and ham[ad]==kayit:
            return False
        aday=ham.copy()
        aday[ad]=kayit
        #doğrulama bitene kadar asıl dosyalara dokunmamak için adayları ayrı dizinde hazırlıyoruz
        islem=Path(mkdtemp(prefix="islem-",dir=dizin))
        json_yolu,csv_yolu=islem/"aday.json",islem/"aday.csv"
        _yaz(json_yolu,(json.dumps(aday,ensure_ascii=False,indent=2,allow_nan=False)+"\n").encode("utf-8"))
        _yaz(csv_yolu,_csv_icerigi(aday,kopyalar[1]))
        try:
            if veri_oku(json_yolu)!=veri_oku(csv_yolu):
                raise ValueError("Önerilen JSON ve CSV kayıtları eşleşmiyor.")
            yazilan=json.loads(json_yolu.read_bytes(),object_pairs_hook=_json_nesnesi)
            if list(yazilan)!=list(aday) or yazilan!=aday:
                raise ValueError("Yazılan veri kayıtları veya kayıt sırası değişti.")
        except (OSError,ValueError):
            shutil.rmtree(islem)
            raise
        #iki değişiklikten önce yedekleri ve bekleyen işlem işaretini diske yazıyoruz
        for yol_,icerik,uzanti,aday_yolu in zip(yollar,kopyalar,(".json",".csv"),(json_yolu,csv_yolu)):
            yedek=islem/f"once{uzanti}"
            _yaz(yedek,icerik)
            _icerigi_koru(yol_,yedek)
            _icerigi_koru(yol_,aday_yolu)
        _esitle(islem)
        _esitle(dizin.parent)
        isaret=dizin/"bekleyen"
        gecici=islem/"isaret"
        _yaz(gecici,islem.name.encode("ascii"))
        os.replace(gecici,isaret)
        _esitle(dizin)
        try:
            os.replace(json_yolu,yollar[0])
            os.replace(csv_yolu,yollar[1])
            _esitle(yollar[0].parent)
            son,_=_cifti_oku(yollar)
            if son!=aday or list(son)!=list(aday):
                raise ValueError("Kaydedilen veri doğrulanamadı.")
            isaret.unlink()
            _esitle(dizin)
        except BaseException:
            #iki dosyadan yalnızca biri değişmiş olsa bile eski çifti birlikte geri alıyoruz
            if not isaret.exists():
                _yaz(isaret,islem.name.encode("ascii"))
            _geri_al(yollar,dizin)
            raise
        return True
