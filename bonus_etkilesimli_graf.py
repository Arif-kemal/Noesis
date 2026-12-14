"""
BONUS: pyvis ile etkileşimli graf.

Grafı tarayıcıda açılan bir HTML sayfası olarak çizer:
  - fareyle yakınlaştırma / uzaklaştırma
  - düğümleri sürükleme
  - fareyi düğümün üstüne getirince bilgi kutusu

etkilesimli_ciz() fonksiyonu genel yazıldı: projedeki herhangi bir Graph
nesnesiyle çalışır (Akademisyen–Alan, benzerlik, Alan–Alan, Üniversite–Alan).
Renkler düğüm türüne, boyutlar dereceye göre otomatik seçilir.

Gerekli kütüphaneler (bir kez kurulur):  py -m pip install pyvis networkx
Çalıştırma:                           py bonus_etkilesimli_graf.py
Çıktı:                                ciktilar/akademisyen_alan_etkilesimli.html
"""

import os
from html import escape

import networkx as nx
from pyvis.network import Network

from akademisyen_alan import dugum_adi, grafi_kur
from veri import veri_oku


# Düğüm türlerine sırayla verilecek renkler (mavi, turuncu, yeşil, mor, kırmızı)
RENKLER = ["#4682B4", "#FF8C00", "#2E8B57", "#8A2BE2", "#DC143C"]


def etkilesimli_ciz(graf, dosya_adi, ek_bilgiler=None, etiket_esigi=8):
    """Grafı etkileşimli bir HTML sayfası olarak kaydeder.

    graf:         projedeki Graph nesnesi
    dosya_adi:    kaydedilecek .html dosyası
    ek_bilgiler:  isteğe bağlı {düğüm: "bilgi kutusuna eklenecek metin"} sözlüğü
    etiket_esigi: derecesi bu sayıya ulaşan düğümlerin adı sürekli görünür,
                  diğerlerinin adı sadece fareyle üstüne gelince çıkar
    """
    if ek_bilgiler is None:
        ek_bilgiler = {}

    # 1) Boş bir etkileşimli ağ oluştur
    net = Network(height="850px", width="100%", bgcolor="#ffffff",
                  cdn_resources="in_line")   # in_line: internetsiz de açılır

    # Düğümlerin yerini önceden NetworkX ile hesaplıyoruz (genel görünüm çizimindeki
    # gibi). Böylece tarayıcı yerleşimi kendisi hesaplamak zorunda kalmaz, sayfa
    # anında açılır. Konumlar -1 ile 1 arasında gelir, ekrana sığsın diye büyütüyoruz.
    konumlar = nx.spring_layout(graf.to_networkx(), k=0.6, iterations=100, seed=42)
    BUYUTME = 2000

    # 2) Her düğüm türüne bir renk ver (ilk görülen tür ilk rengi alır)
    tur_renkleri = {}
    for dugum in graf.dugumler():
        tur = graf.tur(dugum)
        if tur not in tur_renkleri:
            sira = len(tur_renkleri) % len(RENKLER)
            tur_renkleri[tur] = RENKLER[sira]

    #aynı adı taşıyan farklı türdeki düğümleri ayırmak için kimlikleri numaralandırıyoruz
    kimlikler={dugum:i for i,dugum in enumerate(graf.dugumler())}
    for dugum,kimlik in kimlikler.items():
        tur=graf.tur(dugum)
        derece=graf.derece(dugum)
        ad=str(dugum_adi(dugum))
        bilgi=f"{ad}\nTür: {tur}\nDerece: {derece}"
        ayrinti=ek_bilgiler.get(dugum)
        if ayrinti is None and tur=="akademisyen":
            ayrinti=ek_bilgiler.get(ad)
        if ayrinti:
            bilgi+="\n"+ayrinti
        etiket=ad if derece>=etiket_esigi else " "
        x=konumlar[dugum][0]*BUYUTME
        y=konumlar[dugum][1]*BUYUTME
        net.add_node(kimlik,label=etiket,title=escape(bilgi).replace("\n","<br>"),
                     color=tur_renkleri[tur],size=5+derece,x=x,y=y,physics=False)

    for a,b,agirlik in graf.kenarlar():
        if agirlik==1:
            net.add_edge(kimlikler[a],kimlikler[b],color="#cccccc")
        else:
            net.add_edge(kimlikler[a],kimlikler[b],width=agirlik,color="#cccccc",
                         title=f"Ağırlık: {agirlik}")
    net.toggle_physics(False)                 # yerleşim hazır, fizik hesabına gerek yok

    # 5) Kaydet. Klasör yoksa önce oluştur.
    #    Türkçe karakterler Windows'ta bozulmasın diye dosyayı utf-8 ile kendimiz yazıyoruz.
    klasor = os.path.dirname(dosya_adi)
    if klasor != "":
        os.makedirs(klasor, exist_ok=True)

    html = net.generate_html()
    with open(dosya_adi, "w", encoding="utf-8") as dosya:
        dosya.write(html)

    return dosya_adi


def hoca_bilgileri(dosya_adi):
    """Akademisyen–Alan grafı için bilgi kutusuna eklenecek hoca bilgileri:
    unvan, üniversite ve bölüm."""
    return veriden_hoca_bilgileri(veri_oku(dosya_adi))


def veriden_hoca_bilgileri(veri):
    bilgiler={}
    for hoca_adi,kayit in veri.items():
        unvan=kayit["unvan"] or "-"
        universite=kayit["universite"] or "-"
        bolum=kayit["bolum"] or "-"
        bilgiler[hoca_adi]=f"Unvan: {unvan}\nÜniversite: {universite}\nBölüm: {bolum}"
    return bilgiler


# ============================================================
# DENEME: sadece dosya doğrudan çalıştırılınca çalışır
# ============================================================

if __name__ == "__main__":
    # Yollar bu dosyanın klasörüne göre kurulur; böylece betik başka bir
    # klasörden çalıştırılsa da veriyi bulur, çıktıyı aynı yere yazar.
    klasor = os.path.dirname(os.path.abspath(__file__))
    veri_dosyasi = os.path.join(klasor, "akademisyenler.json")
    graf = grafi_kur(veri_dosyasi)
    bilgiler = hoca_bilgileri(veri_dosyasi)

    cikti = os.path.join(klasor, "ciktilar", "akademisyen_alan_etkilesimli.html")
    dosya = etkilesimli_ciz(graf, cikti, bilgiler)
    print("Kaydedildi:", dosya)
    print("Dosyaya çift tıklayınca tarayıcıda açılır.")
