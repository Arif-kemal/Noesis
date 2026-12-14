"""Noesis araştırma alanları için yönlü hiyerarşi ve dolaşım işlevleri."""

import json
from collections import Counter,deque
from pathlib import Path

from veri import _json_nesnesi,alan_etiketini_duzenle,veri_oku

_VERI_DOSYASI=Path(__file__).with_name("akademisyenler.json")
_HIYERARSI_DOSYASI=Path(__file__).with_name("alan_hiyerarsisi.json")

def alan_envanteri(dosya_yolu=_VERI_DOSYASI):
    """Verideki özgün alan adlarını ve her alanın akademisyen sayısını döndürür."""
    sayilar=Counter()
    for kayit in veri_oku(dosya_yolu).values():
        sayilar.update(kayit["alanlar"])
    return dict(sorted(sayilar.items(),key=lambda cift:cift[0].casefold()))

def _alan_anahtari(alan):
    if not isinstance(alan,str) or not alan.strip():
        raise ValueError(f"Araştırma alanı adı boş olmayan bir metin olmalı: {alan!r}")
    return alan_etiketini_duzenle(alan)[0]

def _yazimi_ekle(yazimlar,anahtar,alan):
    onceki=yazimlar.setdefault(anahtar,alan)
    if onceki!=alan:
        raise ValueError(f"Normalizasyon çakışması: {onceki!r} ve {alan!r} aynı alanı gösteriyor.")

def _bfs(komsuluk,baslangic,sinir=None):
    kuyruk=deque([(baslangic,0)])
    ziyaret={baslangic}
    while kuyruk:
        alan,uzaklik=kuyruk.popleft()
        yield alan,uzaklik
        if sinir is not None and uzaklik>=sinir:
            continue
        for komsu in komsuluk[alan]:
            if komsu not in ziyaret:
                #ilk erişimde ulaşılan uzaklık en kısa olduğu için her alanı bir kez kuyruğa alıyoruz
                ziyaret.add(komsu)
                kuyruk.append((komsu,uzaklik+1))

def _topolojik_sira(alt,ust):
    kalan_ebeveyn={alan:len(ebeveynler) for alan,ebeveynler in ust.items()}
    kuyruk=deque(alan for alan,sayi in kalan_ebeveyn.items() if not sayi)
    sira=[]
    while kuyruk:
        alan=kuyruk.popleft()
        sira.append(alan)
        #bir alanı sıraya almak için doğrudan üst alanlarının tamamının işlenmesini bekliyoruz
        for cocuk in alt[alan]:
            kalan_ebeveyn[cocuk]-=1
            if kalan_ebeveyn[cocuk]==0:
                kuyruk.append(cocuk)
    return sira

def _dongu_yolu(ust,sira):
    kalan=set(ust)-set(sira)
    alan=next(alan for alan in ust if alan in kalan)
    konum={}
    yol=[]
    #kalan her düğümün işlenmemiş bir üst alanı var, tekrar gördüğümüz düğüm döngüyü kapatır
    while alan not in konum:
        konum[alan]=len(yol)
        yol.append(alan)
        alan=next(ebeveyn for ebeveyn in ust[alan] if ebeveyn in kalan)
    return reversed(yol[konum[alan]:]+[alan])

class _AlanHiyerarsisi:
    """Doğrulanmış alan grafı. Tüm ilişkiler üst alandan alt alana yöneliktir."""

    def __init__(self,adlar,alt_komsular,ozgun):
        self._adlar=dict(sorted(adlar.items()))
        #önce kenarları tek yönde kuruyoruz, üst alanlara erişim için ters komşuluğu da tutuyoruz
        ust_komsular={alan:set() for alan in self._adlar}
        for ebeveyn,cocuklar in alt_komsular.items():
            for cocuk in cocuklar:
                ust_komsular[cocuk].add(ebeveyn)
        self._alt={alan:tuple(sorted(alt_komsular.get(alan,()))) for alan in self._adlar}
        self._ust={alan:tuple(sorted(ebeveynler)) for alan,ebeveynler in ust_komsular.items()}
        self.ozgun_alanlar=frozenset(self._adlar[alan] for alan in ozgun)
        self.yapisal_alanlar=frozenset(self._adlar[alan] for alan in adlar.keys()-ozgun)
        self._sira=_topolojik_sira(self._alt,self._ust)
        if self.dongu_var_mi():
            yol=" → ".join(self._adlar[alan] for alan in _dongu_yolu(self._ust,self._sira))
            raise ValueError(f"Alan hiyerarşisinde yönlü döngü var: {yol}")

    def alanlar(self):
        """Yalıtılmış alanlar dahil, alanların kayıtlı yazımlarını sıralı döndürür."""
        return tuple(self._adlar.values())

    def alt_alanlar(self,alan):
        return tuple(self._adlar[cocuk] for cocuk in self._alt.get(_alan_anahtari(alan),()))

    def ust_alanlar(self,alan):
        return tuple(self._adlar[ebeveyn] for ebeveyn in self._ust.get(_alan_anahtari(alan),()))

    def _ulasabilen_alanlar(self,alan,komsuluk):
        anahtar=_alan_anahtari(alan)
        if anahtar not in komsuluk:
            return ()
        return tuple(self._adlar[komsu] for komsu,uzaklik in _bfs(komsuluk,anahtar) if uzaklik)

    def tum_alt_alanlar(self,alan):
        return self._ulasabilen_alanlar(alan,self._alt)

    def tum_ust_alanlar(self,alan):
        return self._ulasabilen_alanlar(alan,self._ust)

    def _yon_komsulugu(self,yon):
        if yon not in ("alt","ust"):
            raise ValueError("Hiyerarşi arama yönü 'alt' veya 'ust' olmalı.")
        return self._alt if yon=="alt" else self._ust

    def alan_uzakliklari(self,baslangic,*,yon="alt",sinir=None):
        """Ulaşılabilen alanları ve en kısa yönlü uzaklıklarını tek geçişte döndürür."""
        komsuluk=self._yon_komsulugu(yon)
        kaynak=_alan_anahtari(baslangic)
        if kaynak not in komsuluk:
            return {}
        return {self._adlar[alan]:uzaklik for alan,uzaklik in _bfs(komsuluk,kaynak,sinir)}

    def alan_uzakligi(self,baslangic,hedef,*,yon="alt"):
        """Verilen yöndeki en kısa kenar sayısını, yol yoksa None döndürür."""
        komsuluk=self._yon_komsulugu(yon)
        kaynak=_alan_anahtari(baslangic)
        hedef=_alan_anahtari(hedef)
        if kaynak not in komsuluk or hedef not in komsuluk:
            return None
        for alan,uzaklik in _bfs(komsuluk,kaynak):
            if alan==hedef:
                return uzaklik
        return None

    def en_kisa_yol(self,baslangic,hedef):
        """Üst alandan alt alana giden en kısa yolu alan adlarıyla döndürür."""
        kaynak=_alan_anahtari(baslangic)
        hedef=_alan_anahtari(hedef)
        if kaynak not in self._alt or hedef not in self._alt:
            return ()
        #hedefe kalan kenar sayısını bulmak için grafı ters yönde geziyoruz
        uzakliklar={}
        for alan,uzaklik in _bfs(self._ust,hedef):
            uzakliklar[alan]=uzaklik
            if alan==kaynak:
                break
        if kaynak not in uzakliklar:
            return ()
        yol=[self._adlar[kaynak]]
        while kaynak!=hedef:
            kalan=uzakliklar[kaynak]-1
            kaynak=next(alan for alan in self._alt[kaynak] if uzakliklar.get(alan)==kalan)
            yol.append(self._adlar[kaynak])
        return tuple(yol)

    def dongu_var_mi(self):
        return len(self._sira)!=len(self._adlar)

    def maksimum_derinlik(self):
        """Bir kökten başlayarak izlenebilen en uzun yolun kenar sayısını döndürür."""
        derinlik=dict.fromkeys(self._adlar,0)
        for ebeveyn in self._sira:
            for cocuk in self._alt[ebeveyn]:
                derinlik[cocuk]=max(derinlik[cocuk],derinlik[ebeveyn]+1)
        return max(derinlik.values(),default=0)

def hiyerarsi_kur(iliski,alanlar=None,*,ek_alanlar=()):
    """Komşuluk sözlüğünden graf kurar. Verilen envanter ilişkisi olmayan alanları da ekler."""
    if not isinstance(iliski,dict):
        raise ValueError("Alan hiyerarşisi, üst alanları alt alan listelerine bağlayan bir nesne olmalı.")
    ozgun_yazimlar={}
    if alanlar is not None:
        for alan in alanlar:
            _yazimi_ekle(ozgun_yazimlar,_alan_anahtari(alan),alan)
    dosya_yazimlari={}
    alt_komsular={}
    for ebeveyn,cocuklar in iliski.items():
        ust_anahtar=_alan_anahtari(ebeveyn)
        _yazimi_ekle(dosya_yazimlari,ust_anahtar,ebeveyn)
        if not isinstance(cocuklar,list):
            raise ValueError(f"{ebeveyn!r} alanının alt alanları bir liste olmalı.")
        komsular=set()
        for cocuk in cocuklar:
            alt_anahtar=_alan_anahtari(cocuk)
            if alt_anahtar==ust_anahtar:
                raise ValueError(f"{ebeveyn!r} alanı kendisine bağlanamaz.")
            _yazimi_ekle(dosya_yazimlari,alt_anahtar,cocuk)
            if alt_anahtar in komsular:
                raise ValueError(f"Yinelenen alan bağlantısı: {ebeveyn!r} → {cocuk!r}.")
            komsular.add(alt_anahtar)
        alt_komsular[ust_anahtar]=komsular
    if alanlar is None:
        ozgun_yazimlar=dosya_yazimlari.copy()
    #oturumdaki ek alanları kayıtlı ilişkileri değiştirmeden envantere katıyoruz
    for alan in ek_alanlar:
        ozgun_yazimlar.setdefault(_alan_anahtari(alan),alan)
    for anahtar,alan in dosya_yazimlari.items():
        if anahtar not in ozgun_yazimlar and not alt_komsular.get(anahtar):
            raise ValueError(f"Envanterde olmayan {alan!r} alanı yapısal üst alan olarak en az bir alt alana sahip olmalı.")
    #dosyada eş ad kullanılmış olsa da özgün alanın verideki yazımını gösteriyoruz
    adlar={anahtar:alan_etiketini_duzenle(alan)[1] for anahtar,alan in (dosya_yazimlari|ozgun_yazimlar).items()}
    return _AlanHiyerarsisi(adlar,alt_komsular,ozgun_yazimlar.keys())

def hiyerarsi_oku(dosya_yolu=_HIYERARSI_DOSYASI,*,alanlar=None,ek_alanlar=()):
    """UTF-8 hiyerarşi dosyasını okur ve varsayılan olarak Noesis alan envanterini kullanır."""
    try:
        with Path(dosya_yolu).open(encoding="utf-8-sig") as dosya:
            iliski=json.load(dosya,object_pairs_hook=_json_nesnesi)
    except json.JSONDecodeError as hata:
        raise ValueError(f"Geçersiz hiyerarşi JSON dosyası (satır {hata.lineno}, sütun {hata.colno}).") from hata
    except UnicodeDecodeError as hata:
        raise ValueError("Hiyerarşi dosyası UTF-8 kodlamasında okunamadı.") from hata
    except RecursionError as hata:
        raise ValueError("Hiyerarşi dosyasında aşırı iç içe JSON yapısı var.") from hata
    if alanlar is None:
        alanlar=alan_envanteri()
    return hiyerarsi_kur(iliski,alanlar,ek_alanlar=ek_alanlar)
