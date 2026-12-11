"""
Akademisyen–Alan grafını kuran dosya (Kişi 2).

Pano benzetmesi:
  - Her hoca bir kart, her alan bir kart  -> düğüm
  - Hoca, çalıştığı her alana iple bağlı   -> kenar

Veriyi Kişi 1'in veri_oku() fonksiyonuyla okuyoruz. Bu fonksiyon her hoca için
"alanlar" kümesini hazır veriyor: profil alanları + yayın alanları (ekip kararı),
yazım farkları temizlenmiş halde.

Çalıştırma (Noesis klasöründe):  py akademisyen_alan.py
"""

import difflib
import os
import unicodedata
from collections import deque

from graph import Graph
from models import Akademisyen, universiteleri_olustur
from veri import veri_oku


def grafi_kur(dosya_adi, *, tur_anahtarlari=False):
    """Varsayılan olarak ad, tur_anahtarlari=True ile (tür, ad) kullan."""
    return veriden_graf_kur(veri_oku(dosya_adi), tur_anahtarlari=tur_anahtarlari)


def veriden_graf_kur(veri, *, tur_anahtarlari=False):
    """Okunmuş akademisyen verisinden graf kurar."""

    # 2) Boş bir graf oluştur (boş pano)
    graf = Graph("Akademisyen–Alan")

    # 3) Hocaları tek tek gez
    for hoca_adi in veri:
        bilgiler = veri[hoca_adi]

        # Hocayı panoya as
        hoca_dugumu = ("akademisyen", hoca_adi) if tur_anahtarlari else hoca_adi
        graf.dugum_ekle(hoca_dugumu, "akademisyen")

        # Her alanı panoya as ve hocaya iple bağla
        for alan in bilgiler["alanlar"]:
            alan_dugumu = ("alan", alan) if tur_anahtarlari else alan
            graf.dugum_ekle(alan_dugumu, "alan")
            graf.kenar_ekle(hoca_dugumu, alan_dugumu)

    return graf


# ============================================================
# AKADEMİSYEN NESNELERİ (OOP)
# ============================================================

def akademisyenleri_yukle(dosya_adi):
    """Veriyi okuyup her hocayı bir Akademisyen nesnesine çevirir.
    Akademisyen sınıfı models.py dosyasında tanımlı."""
    return veriden_akademisyenleri_yukle(veri_oku(dosya_adi))


def veriden_akademisyenleri_yukle(veri):
    """Okunmuş kayıtlardan Akademisyen nesneleri üretir."""

    akademisyenler = []
    for hoca_adi in veri:
        bilgiler = veri[hoca_adi]

        # Veride boş olan bilgiler None olarak gelir.
        # "or" sayesinde None yerine boş metin ("") koyuyoruz.
        hoca = Akademisyen(
            ad=hoca_adi,
            unvan=bilgiler["unvan"] or "",
            universite=bilgiler["universite"] or "",
            bolum=bilgiler["bolum"] or "",
            ulke=bilgiler["ulke"] or "",
            alanlar=bilgiler["alanlar"],
            openalex_id=bilgiler["openalex_id"] or "",
        )
        akademisyenler.append(hoca)

    return akademisyenler


# ============================================================
# YARDIMCILAR
# ============================================================

class KayitBulunamadi(ValueError):
    """Aranan akademisyen / alan / üniversite veride yok (ya da boş girildi).
    ValueError'dan türediği için "except ValueError" yazan kodlar da yakalar.
    Mesajı kullanıcıya doğrudan gösterilebilir; benzer isim önerileri içerir."""


# Türkçe harfleri İngilizce karşılıklarına çevirme tablosu
_TR_HARF = str.maketrans("ıİşŞğĞüÜöÖçÇ", "iIsSgGuUoOcC")


def dugum_adi(dugum):
    """Düğümün okunur adını döndürür.
    grafi_kur(..., tur_anahtarlari=True) ile kurulan grafta düğümler
    ("alan", "Machine Learning") gibi ikililerdir; adı ikinci elemandır.
    Normal grafta düğüm zaten addır."""
    if isinstance(dugum, tuple):
        return dugum[1]
    return dugum


def karsilastirma_anahtari(metin):
    """İsimleri yazım farklarına bakmadan karşılaştırmak için anahtar üretir.
    Şu farklar yok sayılır:
      - büyük/küçük harf ("HAKKI" = "hakkı")
      - Türkçe karakterler ("ismail hakki ozkan" = "İsmail Hakkı Özkan").
        Türkçe klavyesi olmayan biri de arama yapabilsin diye.
        Not: .lower() Türkçe "İ" harfinde yanlış sonuç verir ("i" + nokta);
        harfleri önce tabloyla çevirdiğimiz için bu sorun oluşmaz.
      - aksanlı harfler ("José" = "jose")
      - baştaki/sondaki ve kelime aralarındaki fazla boşluklar"""
    metin = metin.translate(_TR_HARF)
    # NFKD: "é" harfini "e" + aksan işaretine ayırır; aksan işaretlerini atıyoruz
    metin = unicodedata.normalize("NFKD", metin)
    metin = "".join(harf for harf in metin if not unicodedata.combining(harf))
    return " ".join(metin.casefold().split())


def ismi_bul(girilen, isimler):
    """Kullanıcının yazdığı ismi listede arar.
    Büyük/küçük harfe (Türkçe İ dahil) ve baştaki/sondaki boşluklara bakmaz.
    Bulursa verideki karşılığını (düğümün kendisini), bulamazsa None döndürür."""
    aranan = karsilastirma_anahtari(girilen)

    for isim in isimler:
        if karsilastirma_anahtari(dugum_adi(isim)) == aranan:
            return isim

    return None


def ismi_coz(girilen, isimler, tur_adi):
    """Sorgularda kullanılan isim arama. Sırasıyla dener:
      1. Tam eşleşme (yazım farkları yok sayılarak, bkz. ismi_bul)
      2. Girilen metni içeren TEK bir kayıt varsa onu kabul eder
         ("bursa teknik" -> "Bursa Teknik Üniversitesi")
    Bulamazsa KayitBulunamadi fırlatır; mesajda benzer isim önerileri olur.
    tur_adi: hata mesajında geçecek ad ("akademisyen", "alan", "üniversite")."""
    # Boş giriş ya da metin olmayan giriş (None gibi) programı çökertmesin
    if not isinstance(girilen, str) or not girilen.strip():
        raise KayitBulunamadi(f"Lütfen bir {tur_adi} adı girin.")

    isim = ismi_bul(girilen, isimler)
    if isim is not None:
        return isim

    # {anahtar: düğüm} sözlüğü: öneri ve kısmi arama için
    anahtarlar = {}
    for isim in isimler:
        anahtarlar[karsilastirma_anahtari(dugum_adi(isim))] = isim

    aranan = karsilastirma_anahtari(girilen)

    # Girilen metni içeren kayıtlar
    icerenler = [anahtar for anahtar in anahtarlar if aranan in anahtar]
    if len(icerenler) == 1:
        return anahtarlar[icerenler[0]]

    # Benzer yazılmış kayıtlar (yazım hatası için) + içerenlerden ilk üçü
    benzerler = difflib.get_close_matches(aranan, list(anahtarlar), n=3, cutoff=0.6)
    oneriler = []
    for anahtar in benzerler + sorted(icerenler)[:3]:
        oneri = dugum_adi(anahtarlar[anahtar])
        if oneri not in oneriler:
            oneriler.append(oneri)

    mesaj = f"'{girilen}' adında bir {tur_adi} bulunamadı."
    if oneriler:
        mesaj += " Bunu mu demek istediniz: " + ", ".join(oneriler[:5]) + "?"
    raise KayitBulunamadi(mesaj)


# ============================================================
# SORGU 1: TEMEL SORGULAR
# Bulunamayan ya da boş bir isim girilirse KayitBulunamadi fırlatılır
# (ValueError'dan türer). Menü bunu try/except ile yakalayıp mesajı
# ekrana yazabilir.
# ============================================================

def alandaki_hocalar(graf, alan):
    """Bir alanda çalışan hocalar = o alan düğümünün komşuları."""
    alan_adi = ismi_coz(alan, graf.dugumler("alan"), "alan")

    hocalar = []
    for komsu in graf.komsular(alan_adi):
        hocalar.append(dugum_adi(komsu))
    hocalar.sort()
    return hocalar


def hocanin_alanlari(graf, hoca):
    """Bir hocanın alanları = o hoca düğümünün komşuları."""
    hoca_adi = ismi_coz(hoca, graf.dugumler("akademisyen"), "akademisyen")

    alanlar = []
    for komsu in graf.komsular(hoca_adi):
        alanlar.append(dugum_adi(komsu))
    alanlar.sort()
    return alanlar


def universitedeki_hocalar(universiteler, universite):
    """Bir üniversitedeki hocalar. Universite nesnesinin listesinden okunur.
    universiteler: {üniversite adı: Universite nesnesi} sözlüğü."""
    universite_adi = ismi_coz(universite, universiteler, "üniversite")

    hocalar = []
    for hoca in universiteler[universite_adi].akademisyenler:
        hocalar.append(hoca.ad)
    hocalar.sort()
    return hocalar


# ============================================================
# SORGU 2: EN KISA BAĞLANTI YOLU (BFS)
# ============================================================

def en_kisa_yol(graf, baslangic, hedef):
    """İki hoca arasındaki en kısa yolu BFS ile bulur.
    Örnek sonuç: ["Ayşe", "ML", "John", "Robotics", "Can"]
    Aralarında hiç bağlantı yoksa boş liste [] döndürür."""
    baslangic_adi = ismi_coz(baslangic, graf.dugumler("akademisyen"), "akademisyen")
    hedef_adi = ismi_coz(hedef, graf.dugumler("akademisyen"), "akademisyen")

    # onceki: her düğüme hangi düğümden geldiğimizi tutar.
    # Aynı zamanda "görüldü" listesi işini de görür:
    # sözlükte olan bir düğüm daha önce görülmüş demektir.
    onceki = {baslangic_adi: None}

    kuyruk = deque()
    kuyruk.append(baslangic_adi)

    while len(kuyruk) > 0:
        dugum = kuyruk.popleft()          # kuyruğun başından al

        if dugum == hedef_adi:            # hedefe ulaştık, aramayı bitir
            break

        for komsu in graf.komsular(dugum):
            if komsu not in onceki:       # daha önce görülmediyse
                onceki[komsu] = dugum     # "buraya dugum'dan geldim" diye not et
                kuyruk.append(komsu)      # kuyruğun sonuna ekle

    # Hedef hiç görülmediyse aralarında bağlantı yok
    if hedef_adi not in onceki:
        return []

    # Yolu geri kur: hedeften başla, "nereden geldim" notlarını takip et
    yol = []
    dugum = hedef_adi
    while dugum is not None:
        yol.append(dugum_adi(dugum))      # yola düğümün okunur adını yaz
        dugum = onceki[dugum]

    yol.reverse()                         # hedef → başlangıç sırasını çevir
    return yol


def yol_metni(yol):
    """Yolu ekrana yazdırmak için okunur bir metne çevirir."""
    if len(yol) == 0:
        return "Bu iki akademisyen arasında bağlantı yok."
    return " → ".join(yol)


# ============================================================
# SORGU 3: MERKEZİ DÜĞÜMLER (DERECE)
# Bir düğümün derecesi = ona bağlı kaç ip (kenar) olduğu.
#   - Hocanın derecesi = kaç alanda çalıştığı
#   - Alanın derecesi  = o alanda kaç hoca çalıştığı
# ============================================================

def siralama_anahtari(eleman):
    """Sıralamada kullanılır. eleman = (isim, derece).
    Önce dereceye göre büyükten küçüğe sıralar (eksi işareti bu yüzden),
    derecesi eşit olanları isme göre A'dan Z'ye sıralar."""
    isim, derece = eleman
    return (-derece, isim)


def en_yuksek_dereceliler(graf, tur, kac_tane):
    """Verilen türdeki ("akademisyen" ya da "alan") düğümlerden
    derecesi en yüksek olan kac_tane tanesini döndürür: [(isim, derece), ...]"""
    if kac_tane < 1:
        raise ValueError("Kaç tane gösterileceği en az 1 olmalı.")

    liste = []
    for dugum in graf.dugumler(tur):
        liste.append((dugum_adi(dugum), graf.derece(dugum)))

    liste.sort(key=siralama_anahtari)
    return liste[:kac_tane]


def en_cok_alanli_hocalar(graf, kac_tane=10):
    """Sorgu 3a: en çok alanda çalışan hocalar."""
    return en_yuksek_dereceliler(graf, "akademisyen", kac_tane)


def en_kalabalik_alanlar(graf, kac_tane=10):
    """Sorgu 3b: en çok hocanın çalıştığı alanlar."""
    return en_yuksek_dereceliler(graf, "alan", kac_tane)


# ============================================================
# DENEME: sadece dosya doğrudan çalıştırılınca çalışır
# ============================================================

if __name__ == "__main__":
    # Veri yolu bu dosyanın klasörüne göre kurulur (başka klasörden de çalışsın).
    veri_dosyasi = os.path.join(os.path.dirname(os.path.abspath(__file__)), "akademisyenler.json")
    graf = grafi_kur(veri_dosyasi)
    akademisyenler = akademisyenleri_yukle(veri_dosyasi)
    universiteler = universiteleri_olustur(akademisyenler)

    print(graf)
    print("Üniversite sayısı:", len(universiteler))

    print("\n--- Sorgu 1a: Machine Learning alanındaki hocalar ---")
    for hoca in alandaki_hocalar(graf, "machine learning"):
        print("  -", hoca)

    print("\n--- Sorgu 1b: Turgay Tugay Bilgin'in alanları ---")
    for alan in hocanin_alanlari(graf, "Turgay Tugay Bilgin"):
        print("  -", alan)

    print("\n--- Sorgu 1c: Bursa Teknik Üniversitesi'ndeki hocalar ---")
    for hoca in universitedeki_hocalar(universiteler, "Bursa Teknik Üniversitesi"):
        print("  -", hoca)

    print("\n--- Sorgu 2: En kısa bağlantı yolu (BFS) ---")
    yol = en_kisa_yol(graf, "Haydar Özkan", "Kubilay Demir")
    print(" ", yol_metni(yol))
    print("  Adım sayısı:", len(yol) - 1)

    print("\n--- Sorgu 3a: En çok alanda çalışan 5 hoca ---")
    for hoca, derece in en_cok_alanli_hocalar(graf, 5):
        print(f"  {derece} alan  -  {hoca}")

    print("\n--- Sorgu 3b: En kalabalık 5 alan ---")
    for alan, derece in en_kalabalik_alanlar(graf, 5):
        print(f"  {derece} hoca  -  {alan}")

    print("\n--- Hatalı giriş denemeleri (program çökmemeli) ---")
    hatali_girisler = [
        (alandaki_hocalar, graf, "Uzay Madenciliği"),
        (alandaki_hocalar, graf, "Machin Lerning"),   # yazım hatası -> öneri
        (hocanin_alanlari, graf, "   "),               # boş giriş
    ]
    for sorgu, kaynak, girdi in hatali_girisler:
        try:
            sorgu(kaynak, girdi)
        except KayitBulunamadi as hata:
            print("  Hata:", hata)
