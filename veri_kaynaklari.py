"""Resmî profil sayfaları ve OpenAlex için veri toplama işlevleri."""

import ipaddress
import json
import os
import re
import socket
import time
import unicodedata
from urllib.parse import parse_qsl,urljoin,urlsplit

from akademisyen_alan import karsilastirma_anahtari
from veri import _YILLAR,alan_etiketini_duzenle


class KaynakHatasi(ValueError):
    """Kaynağa erişilemedi veya kaynak kullanılabilir sonuç vermedi."""


OPENALEX="https://api.openalex.org"
DONEM="2021–2025"
_CEVIRILER={
    "makine ogrenmesi":"Machine Learning","yapay ogrenme":"Machine Learning",
    "derin ogrenme":"Deep Learning","veri madenciligi":"Data Mining",
    "yapay zeka":"Artificial Intelligence","goruntu isleme":"Image Processing",
    "bilgisayarli goru":"Computer Vision","dogal dil isleme":"Natural Language Processing",
    "akilli sistemler":"Intelligent Systems","bilissel hesaplama":"Cognitive Computing",
    "bilgisayar aglari":"Computer Networks","yazilim muhendisligi":"Software Engineering",
}
_ARASTIRMA_BASLIKLARI={
    "research interests","research areas","areas of expertise","research topics",
    "academic interests","fields of study","arastirma alanlari","calisma alanlari",
    "uzmanlik alanlari","ilgi alanlari","arastirma ilgi alanlari",
}
_ETIKETLER={
    "ad":"ad","ad soyad":"ad","full name":"ad","name":"ad",
    "university":"universite","affiliation":"universite","universite":"universite",
    "institution":"universite","kurum":"universite","country":"ulke","ulke":"ulke",
    "department":"bolum","bolum":"bolum","academic title":"unvan","job title":"unvan",
    "unvan":"unvan","title":"unvan","akademik unvan":"unvan",
}
_BTU_PROFIL_SUNUCUSU="sayfam.btu.edu.tr"
_BTU_UNVAN=re.compile(
    r"^(?:(?:Prof\.?|Doç\.?|Yrd\.?\s+Doç\.?)(?:\s+Dr\.?)?|"
    r"Dr\.?\s+Öğr\.?\s+Üyesi|(?:Arş\.?|Öğr\.?)\s+Gör\.?(?:\s+Dr\.?)?|Dr\.?)\s+",
    re.IGNORECASE,
)

def temiz_metin(deger):
    """Kaynak metnini terminalde ve kayıt özetinde okunur hâle getirir."""
    if not isinstance(deger,str):
        return ""
    return " ".join("".join(
        harf for harf in deger if harf.isspace() or unicodedata.category(harf)[0]!="C"
    ).split())

def alanlari_duzenle(alanlar):
    """Bilinen çevirileri ve veri kümesindeki mevcut alan eş adlarını uygular."""
    secilen={}
    for alan in alanlar:
        alan=temiz_metin(alan)
        if not alan or len(alan)>120 or re.search(r"@|https?://|\d{7,}",alan,re.I):
            continue
        #çeviri ve eş adları önce uyguluyoruz ki aynı çalışma alanı iki kez sayılmasın
        alan=_CEVIRILER.get(karsilastirma_anahtari(alan),alan)
        anahtar,yazim=alan_etiketini_duzenle(alan)
        secilen.setdefault(anahtar,yazim)
    return list(secilen.values())

def ingilizce_gerekli(alan):
    return bool(re.search(r"[çğıöşüÇĞİÖŞÜ]",alan) or re.search(
        r"\b(?:ve|ile|alanlari|arastirma|sistemleri|muhendisligi|teknolojileri|analizi|"
        r"guvenligi|isleme|ogrenme|aglari)\b",karsilastirma_anahtari(alan)
    ))

def _etiket(metin):
    return karsilastirma_anahtari(metin.strip().rstrip(":"))

def _alan_parcalari(metin):
    #yalnızca alan etiketi içeren kısa maddeleri alıyoruz
    for parca in re.split(r"[,;•\n]+",metin):
        parca=temiz_metin(parca).strip(" -–:")
        if parca and len(parca)<=120 and len(parca.split())<=12 and not re.search(r"[.!?](?:\s|$)",parca):
            yield parca

def _jsonld_kisileri(nesne):
    if isinstance(nesne,list):
        for oge in nesne:
            yield from _jsonld_kisileri(oge)
    elif isinstance(nesne,dict):
        tur=nesne.get("@type")
        turler=tur if isinstance(tur,list) else [tur]
        if any(isinstance(t,str) and t.rsplit("/",1)[-1]=="Person" for t in turler):
            yield nesne
        for alan in ("@graph","mainEntity"):
            if alan in nesne:
                yield from _jsonld_kisileri(nesne[alan])

def _kurum_bilgisi(kurum):
    if isinstance(kurum,list):
        kurum=next((oge for oge in kurum if isinstance(oge,(str,dict))),None)
    if isinstance(kurum,str):
        return temiz_metin(kurum),""
    if isinstance(kurum,dict):
        adres=kurum.get("address")
        ulke=adres.get("addressCountry") if isinstance(adres,dict) else ""
        if isinstance(ulke,dict):
            ulke=ulke.get("name")
        return temiz_metin(kurum.get("name")),temiz_metin(ulke)
    return "",""

def _btu_profili(sayfa,profil_url):
    #çalışma alanlarını iletişim kartlarıyla karıştırmamak için profil başlığının altındaki bölümü okuyoruz
    baslik=sayfa.select_one("main h2.after-effect")
    icerik=baslik.find_next_sibling() if baslik else None
    if icerik is None or icerik.name != "div":
        return None

    ad=temiz_metin(baslik.get_text(" ",strip=True))
    unvan=_BTU_UNVAN.match(ad)
    bolum=""
    alanlar=[]
    for alt_baslik in icerik.find_all("h3"):
        metin=temiz_metin(alt_baslik.get_text(" ",strip=True))
        if ">" in metin and not bolum:
            bolum=metin.rsplit(">",1)[-1].strip()
            bolum=re.sub(r"^Department of\s+|\s+Bölümü$","",bolum,flags=re.IGNORECASE)
        elif _etiket(metin) in ("calisma alanlari","proficiency"):
            kartlar=alt_baslik.find_next_sibling()
            if kartlar is not None:
                for madde in kartlar.select(".about-box p"):
                    alanlar.extend(_alan_parcalari(madde.get_text(" ",strip=True)))

    if not ad or not (unvan or bolum or alanlar):
        return None
    return {
        "ad": ad[unvan.end():] if unvan else ad,
        "universite": "Bursa Teknik Üniversitesi",
        "ulke": "Türkiye",
        "bolum": bolum,
        "unvan": unvan[0].strip() if unvan else "",
        "profil_alanlari": alanlari_duzenle(alanlar),
        "resmi_profil": profil_url,
    }


def profil_bilgilerini_ayikla(html,profil_url,aranan_ad=""):
    """Yapısal ve etiketli profil bilgilerini HTML içinden alır."""
    try:
        from bs4 import BeautifulSoup
    except ImportError:
        raise KaynakHatasi("Profil okuma için beautifulsoup4 gerekli. requirements.txt dosyasındaki bağımlılıkları kurun.") from None
    sayfa=BeautifulSoup(html,"html.parser")
    if urlsplit(profil_url).hostname==_BTU_PROFIL_SUNUCUSU:
        btu_profili=_btu_profili(sayfa,profil_url)
        if btu_profili is not None:
            return btu_profili
    profil={alan:"" for alan in ("ad","universite","ulke","bolum","unvan")}
    alanlar=[]
    kisiler=[]
    #sayfada birden fazla kişi varsa önce aranan adla eşleşen yapılandırılmış kaydı buluyoruz
    for betik in sayfa.find_all("script",type="application/ld+json"):
        try:
            kisiler.extend(_jsonld_kisileri(json.loads(betik.get_text())))
        except (ValueError,RecursionError):
            continue
    eslesen=[kisi for kisi in kisiler if karsilastirma_anahtari(temiz_metin(kisi.get("name")))==
             karsilastirma_anahtari(aranan_ad)] if aranan_ad else []
    kisi=eslesen[0] if len(eslesen)==1 else (kisiler[0] if len(kisiler)==1 else {})
    profil["ad"]=temiz_metin(kisi.get("name"))
    profil["unvan"]=temiz_metin(kisi.get("jobTitle"))
    profil["universite"],profil["ulke"]=_kurum_bilgisi(kisi.get("worksFor") or kisi.get("affiliation"))
    profil["bolum"],_=_kurum_bilgisi(kisi.get("department"))
    konular=kisi.get("knowsAbout") or []
    for konu in konular if isinstance(konular,list) else [konular]:
        if isinstance(konu,dict):
            konu=konu.get("name")
        if isinstance(konu,str):
            alanlar.extend(_alan_parcalari(konu))
    for oge in list(sayfa.select("header, nav, aside, footer, script, style, noscript, form, [role=navigation], "
                                 "[id*=cookie i], [class*=cookie i], [aria-hidden=true]")):
        oge.decompose()
    govde=sayfa.find("main") or sayfa.find("article") or sayfa
    for meta in sayfa.find_all("meta"):
        anahtar=meta.get("itemprop") or meta.get("property") or meta.get("name")
        alan={"profile:name":"ad","jobTitle":"unvan","addressCountry":"ulke","department":"bolum"}.get(anahtar)
        if alan and not profil[alan]:
            profil[alan]=temiz_metin(meta.get("content"))
    baslik=govde.find("h1")
    if baslik and not profil["ad"]:
        aday=temiz_metin(baslik.get_text(" ",strip=True))
        if 2<=len(aday.split())<=8 and (not aranan_ad or
                karsilastirma_anahtari(aranan_ad) in karsilastirma_anahtari(aday)):
            profil["ad"]=aday
    for oge in govde.find_all(("dt","tr","p","li","div")):
        etiket,deger="",""
        if oge.name=="dt":
            hucre=oge.find_next_sibling()
            if hucre and hucre.name=="dd":
                etiket,deger=oge.get_text(" ",strip=True),hucre.get_text("\n",strip=True)
        elif oge.name=="tr":
            hucreler=oge.find_all(("td","th"),recursive=False)
            if len(hucreler)==2:
                etiket,deger=(hucre.get_text("\n",strip=True) for hucre in hucreler)
        elif not oge.find(("p","div","ul","ol","table","dl","section")):
            etiket,_,deger=oge.get_text(" ",strip=True).partition(":")
        anahtar=_etiket(etiket)
        if anahtar in _ARASTIRMA_BASLIKLARI:
            alanlar.extend(_alan_parcalari(deger))
        alan=_ETIKETLER.get(anahtar)
        if alan and not profil[alan]:
            profil[alan]=temiz_metin(deger)
    basliklar=("h1","h2","h3","h4","h5","h6")
    for baslik in govde.find_all(basliklar):
        if _etiket(baslik.get_text(" ",strip=True)) not in _ARASTIRMA_BASLIKLARI:
            continue
        for oge in baslik.find_next_siblings():
            if oge.name in basliklar or oge.find(basliklar):
                break
            maddeler=oge.find_all("li")
            if oge.name=="li":
                maddeler=[oge]
            if not maddeler and oge.name in ("p","div","section"):
                metin=oge.get_text(" ",strip=True)
                if len(metin)<=180 and (re.search(r"[,;•]",metin) or len(metin.split())<=6):
                    maddeler=[oge]
            for madde in maddeler:
                alanlar.extend(_alan_parcalari(madde.get_text(" ",strip=True)))
    profil["profil_alanlari"]=alanlari_duzenle(alanlar)
    profil["resmi_profil"]=profil_url
    return profil

def _profil_adresi(url):
    try:
        if re.search(r"[\\\s\x00-\x1f\x7f]",url):
            raise ValueError
        parcalar=urlsplit(url)
        port=parcalar.port
    except ValueError:
        raise KaynakHatasi("Profil bağlantısı geçersiz.") from None
    if (parcalar.scheme not in ("http","https") or not parcalar.hostname or
            parcalar.username is not None or parcalar.password is not None or
            re.search(r"[\\\s%]",parcalar.netloc) or
            port not in (None,443 if parcalar.scheme=="https" else 80)):
        raise KaynakHatasi("Geçerli bir herkese açık HTTP veya HTTPS profil bağlantısı girin.")
    for ad,_ in parse_qsl(parcalar.query,keep_blank_values=True):
        if re.search(r"token|password|api[_-]?key|signature|secret|credential|session|^auth$|^code$",ad,re.I):
            raise KaynakHatasi("Kimlik bilgisi içeren profil bağlantısı kullanılamaz.")
    return parcalar

def profil_adresini_dogrula(url):
    """Profil bağlantısının biçimini kontrol eder."""
    parcalar=_profil_adresi(url)
    if "." not in parcalar.hostname and ":" not in parcalar.hostname:
        raise KaynakHatasi("Herkese açık bir profil sunucusu girin.")
    if parcalar.hostname.rstrip(".").endswith((".localhost",".local")):
        raise KaynakHatasi("Yerel profil adreslerine erişilemez.")
    try:
        adres=ipaddress.ip_address(parcalar.hostname)
    except ValueError:
        return
    if not adres.is_global or adres.is_multicast or adres.is_reserved:
        raise KaynakHatasi("Yerel veya özel profil adreslerine erişilemez.")

def _genel_adres(parcalar):
    port=parcalar.port or (443 if parcalar.scheme=="https" else 80)
    try:
        adresler=socket.getaddrinfo(parcalar.hostname,port,type=socket.SOCK_STREAM)
    except (OSError,UnicodeError):
        raise KaynakHatasi("Profil sunucusunun DNS adresi bulunamadı.") from None
    ipler=[ipaddress.ip_address(adres[4][0]) for adres in adresler]
    if not ipler or any(not ip.is_global or ip.is_multicast or ip.is_reserved for ip in ipler):
        raise KaynakHatasi("Profil bağlantısı yerel veya özel bir ağ adresine gidiyor.")
    return str(next((ip for ip in ipler if ip.version==4),ipler[0]))

def _requests():
    try:
        import requests
        return requests
    except ImportError:
        raise KaynakHatasi("Veri toplama için requests gerekli. requirements.txt dosyasındaki bağımlılıkları kurun.") from None

def _dns_hatasi(hata):
    for _ in range(8):
        if isinstance(hata,socket.gaierror) or type(hata).__name__=="NameResolutionError":
            return True
        sonraki=getattr(hata,"reason",None) or hata.__cause__
        if not isinstance(sonraki,BaseException):
            sonraki=next((oge for oge in hata.args if isinstance(oge,BaseException)),None)
        if sonraki is None:
            return False
        hata=sonraki
    return False

def profil_bilgilerini_cek(url,aranan_ad=""):
    """Herkese açık statik HTML indirir ve aynı profil ayrıştırıcıya verir."""
    requests=_requests()
    ilk_url=url
    with requests.Session() as oturum:
        oturum.trust_env=False
        oturum.headers["User-Agent"]="Noesis/1.0 (public academic profile lookup)"
        for _ in range(4):
            profil_adresini_dogrula(url)
            parcalar=_profil_adresi(url)
            ip=_genel_adres(parcalar)
            sunucu=parcalar.hostname.encode("idna").decode("ascii")
            host=f"[{sunucu}]" if ":" in sunucu else sunucu
            if parcalar.port is not None:
                host+=f":{parcalar.port}"
            #bağlantıyı doğrulanan ip'ye sabitleyip tls doğrulamasında profil adını kullanıyoruz
            class ProfilBaglantisi(requests.adapters.HTTPAdapter):
                def get_connection_with_tls_context(self,request,verify,proxies=None,cert=None):
                    ayarlar={"assert_hostname":sunucu,"server_hostname":sunucu} if parcalar.scheme=="https" else {}
                    return self.poolmanager.connection_from_host(ip,port=parcalar.port,
                                                                 scheme=parcalar.scheme,pool_kwargs=ayarlar)
            baglanti=ProfilBaglantisi()
            oturum.mount(f"{parcalar.scheme}://",baglanti)
            try:
                with oturum.get(url,headers={"Host":host},timeout=(5,10),
                                allow_redirects=False,stream=True) as yanit:
                    if yanit.status_code in (301,302,303,307,308) and yanit.headers.get("Location"):
                        url=urljoin(url,yanit.headers["Location"])
                        profil_adresini_dogrula(url)
                        time.sleep(0.25)
                        continue
                    if yanit.status_code!=200:
                        raise KaynakHatasi(f"Profil erişilemiyor (HTTP {yanit.status_code}). Bilgileri elle girebilirsiniz.")
                    if "html" not in yanit.headers.get("Content-Type","text/html").lower():
                        raise KaynakHatasi("Profil yanıtı HTML değil. Bilgileri elle girebilirsiniz.")
                    html=bytearray()
                    baslangic=time.monotonic()
                    for parca in yanit.iter_content(chunk_size=16384):
                        html.extend(parca)
                        if len(html)>2_000_000 or time.monotonic()-baslangic>15:
                            raise KaynakHatasi("Profil yanıtı boyut veya süre sınırını geçti.")
                    profil=profil_bilgilerini_ayikla(bytes(html),url,aranan_ad)
                    if not any(deger for alan,deger in profil.items() if alan!="resmi_profil"):
                        raise KaynakHatasi("Statik HTML içinde tanınan profil bilgisi bulunamadı. Bilgileri elle girebilirsiniz.")
                    profil["resmi_profil"]=ilk_url
                    return profil
            except requests.exceptions.Timeout:
                raise KaynakHatasi("Profil isteği zaman aşımına uğradı.") from None
            except requests.exceptions.RequestException:
                raise KaynakHatasi("Profil sunucusuna güvenli bağlantı kurulamadı.") from None
            finally:
                baglanti.close()
    raise KaynakHatasi("Profil yönlendirme sınırı aşıldı.")

def openalex_kimligi(deger):
    """Kısa OpenAlex yazar kimliği ya da açık yazar bağlantısını kabul eder."""
    eslesme=re.fullmatch(r"(?:https?://openalex\.org/)?(A[1-9][0-9]*)/?",deger.strip(),re.I)
    if not eslesme:
        raise KaynakHatasi("OpenAlex yazar kimliği geçersiz. A ile başlayan bir yazar kimliği girin.")
    return eslesme[1].upper()

def _openalex_istek(yol,parametreler=None):
    anahtar=os.environ.get("OPENALEX_API_KEY","").strip()
    if not anahtar:
        raise KaynakHatasi("OPENALEX_API_KEY tanımlı değil. Değişkeni terminalinizde ayarlayıp Noesis’i yeniden açın.")
    requests=_requests()
    parametreler={**(parametreler or {}),"api_key":anahtar}
    with requests.Session() as oturum:
        oturum.trust_env=False
        for deneme in range(2):
            try:
                with oturum.get(OPENALEX+yol,params=parametreler,timeout=(5,12),allow_redirects=False) as yanit:
                    durum=yanit.status_code
                    if durum==200:
                        try:
                            veri=yanit.json()
                        except ValueError:
                            raise KaynakHatasi("OpenAlex geçerli JSON döndürmedi.") from None
                        if not isinstance(veri,dict):
                            raise KaynakHatasi("OpenAlex yanıt biçimi beklenenden farklı.")
                        return veri
            except requests.exceptions.Timeout:
                raise KaynakHatasi("OpenAlex isteği zaman aşımına uğradı.") from None
            except requests.exceptions.RequestException as hata:
                #istek adresi api anahtarını içerebildiği için ham ağ hatasını göstermiyoruz
                mesaj="OpenAlex sunucusunun DNS adresi bulunamadı." if _dns_hatasi(hata) else "OpenAlex bağlantısı kurulamadı."
                raise KaynakHatasi(mesaj) from None
            if durum not in (502,503,504) or deneme:
                break
            time.sleep(0.5)
    if durum in (401,403):
        raise KaynakHatasi("OpenAlex anahtarıyla kimlik doğrulama başarısız oldu.")
    if durum==429:
        raise KaynakHatasi("OpenAlex istek sınırına ulaşıldı. Daha sonra tekrar deneyin.")
    if durum==404 and yol.startswith("/authors/"):
        raise KaynakHatasi("OpenAlex’te bu yazar kimliği bulunamadı.")
    raise KaynakHatasi(f"OpenAlex isteği başarısız oldu (HTTP {durum}).")

def _yazari_duzenle(veri):
    if not isinstance(veri,dict) or not temiz_metin(veri.get("display_name")) or not isinstance(veri.get("id"),str):
        raise KaynakHatasi("OpenAlex yazar bilgileri eksik veya geçersiz.")
    kurumlar=[]
    son_kurumlar=veri.get("last_known_institutions") or []
    if not isinstance(son_kurumlar,list):
        raise KaynakHatasi("OpenAlex kurum listesi geçersiz.")
    for kurum in son_kurumlar:
        if isinstance(kurum,dict) and temiz_metin(kurum.get("display_name")):
            kurumlar.append(temiz_metin(kurum["display_name"]))
    return {"id":openalex_kimligi(veri["id"]),"ad":temiz_metin(veri["display_name"]),
            "kurumlar":kurumlar,"orcid":temiz_metin(veri.get("orcid")),
            "yayin_sayisi":veri.get("works_count") if type(veri.get("works_count")) is int else None}

def openalex_yazar_ara(ad):
    """Adla arama yapar ve kullanıcıya gösterilebilecek adayları döndürür."""
    adaylar=_openalex_istek("/authors",{"search":ad,"per_page":8}).get("results")
    if not isinstance(adaylar,list):
        raise KaynakHatasi("OpenAlex yazar listesi geçersiz.")
    return [_yazari_duzenle(aday) for aday in adaylar]

def openalex_yazar_getir(kimlik):
    """Verilen kimliğin gerçekten seçilen OpenAlex yazarına ait olduğunu denetler."""
    kimlik=openalex_kimligi(kimlik)
    yazar=_yazari_duzenle(_openalex_istek(f"/authors/{kimlik}"))
    #yanıt eski bir kimliği başka bir yazara bağladıysa o kişinin verisini kayda taşımıyoruz
    if yazar["id"]!=kimlik:
        raise KaynakHatasi("OpenAlex farklı bir yazar kimliği döndürdü. Kimliği yeniden doğrulayın.")
    return yazar

def _yayin_gruplari(kimlik,alan):
    kimlik=openalex_kimligi(kimlik)
    filtre=f"authorships.author.id:{kimlik},type:article,publication_year:2021-2025"
    gruplar={}
    sayfalar=set()
    toplam=None
    imlec="*"
    for _ in range(20):
        veri=_openalex_istek("/works",{"filter":filtre,"group_by":alan,"per_page":100,"cursor":imlec})
        ust=veri.get("meta")
        liste=veri.get("group_by")
        sayi=ust.get("count") if isinstance(ust,dict) else None
        if type(sayi) is not int or sayi<0 or not isinstance(liste,list) or (toplam is not None and sayi!=toplam):
            raise KaynakHatasi("OpenAlex yayın toplamı eksik veya tutarsız.")
        toplam=sayi
        for grup in liste:
            anahtar=grup.get("key") if isinstance(grup,dict) else None
            adet=grup.get("count") if isinstance(grup,dict) else None
            if not isinstance(anahtar,(str,int)) or type(adet) is not int or adet<0 or str(anahtar) in gruplar:
                raise KaynakHatasi("OpenAlex yayın grubunda geçersiz veya yinelenen sonuç var.")
            gruplar[str(anahtar)]=(temiz_metin(grup.get("key_display_name")),adet)
        imlec=ust.get("next_cursor")
        if imlec is None:
            #eksik sayfayı yayın yokmuş gibi yorumlamamak için grupları api toplamıyla karşılaştırıyoruz
            if sum(adet for _,adet in gruplar.values())!=toplam:
                raise KaynakHatasi("OpenAlex yayın yanıtı eksik. Kayıtlı sayılar korunuyor.")
            return gruplar
        if not isinstance(imlec,str) or not imlec or imlec in sayfalar:
            break
        sayfalar.add(imlec)
        time.sleep(0.2)
    raise KaynakHatasi("OpenAlex yayın sayfaları tamamlanamadı.")

def yayin_sayilarini_getir(kimlik):
    """Başarıyla tamamlanan gruplamadan beş yılın makale sayısını çıkarır."""
    gruplar=_yayin_gruplari(kimlik,"publication_year")
    if set(gruplar)-set(_YILLAR):
        raise KaynakHatasi("OpenAlex belirtilen dönem dışında bir yayın yılı döndürdü.")
    return {yil:gruplar.get(yil,("",0))[1] for yil in _YILLAR}

def yayin_alanlarini_getir(kimlik):
    """Birincil konu gruplarından en sık görülen on İngilizce etiketi getirir."""
    gruplar=_yayin_gruplari(kimlik,"primary_topic.id:include_unknown")
    konular=[(ad,adet) for anahtar,(ad,adet) in gruplar.items()
            if re.fullmatch(r"(?:https://openalex\.org/)?T[0-9]+",anahtar) and ad and adet]
    return sorted(konular,key=lambda konu:(-konu[1],konu[0]))[:10]

def uretkenlik_hesapla(sayilar):
    """Eksiksiz ve geçerli yıllık sayılardan beş yıllık üretkenliği hesaplar."""
    #ortalamaya bilinmeyen bir yılı sıfır diye eklememek için beş yılın da sayısını arıyoruz
    if set(sayilar)!=set(_YILLAR) or any(type(sayi) is not int or sayi<0 for sayi in sayilar.values()):
        raise ValueError("Ortalama için 2021–2025 makale sayıları eksiksiz ve geçerli olmalı.")
    ortalama=sum(sayilar.values())/len(_YILLAR)
    return {"donem":DONEM,"yillik_makale_sayilari":{yil:sayilar[yil] for yil in _YILLAR},
            "yillik_ortalama":ortalama}
