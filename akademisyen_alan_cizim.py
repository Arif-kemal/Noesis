"""
Akademisyen–Alan grafının çizimleri (Kişi 2).

NetworkX ve Matplotlib burada SADECE çizim için kullanılıyor.
Grafın kendisi ve sorgular (BFS dahil) akademisyen_alan.py dosyasında,
bizim Graph sınıfımızla yazıldı.

Gerekli kütüphaneler (bir kez kurulur):  py -m pip install networkx matplotlib
Çalıştırma:                              py akademisyen_alan_cizim.py
Çıktı:                                   ciktilar/genel_gorunum.png
"""

import os

import matplotlib.pyplot as plt
import networkx as nx

from akademisyen_alan import grafi_kur, en_kalabalik_alanlar, en_cok_alanli_hocalar


HOCA_RENGI = "steelblue"   # mavi
ALAN_RENGI = "darkorange"  # turuncu


def genel_gorunum_ciz(graf, dosya_adi="ciktilar/genel_gorunum.png"):
    """Tüm ağı çizer ve resim dosyası olarak kaydeder.
    Düğüm boyutu = derece (ne kadar çok bağlantı, o kadar büyük)."""

    # 1) Bizim grafı NetworkX grafına çevir (sadece çizim için)
    G = graf.to_networkx()

    # 2) Her düğümün resimdeki yerini hesapla.
    #    spring_layout: bağlı düğümleri birbirine yakın, bağsızları uzak koyar.
    #    seed=42: her çalıştırmada aynı resim çıksın diye.
    konumlar = nx.spring_layout(G, k=0.6, iterations=100, seed=42)

    # 3) Düğümleri türüne göre ayır, boyutlarını dereceye göre hesapla
    hocalar = graf.dugumler("akademisyen")
    alanlar = graf.dugumler("alan")

    hoca_boyutlari = []
    for hoca in hocalar:
        hoca_boyutlari.append(10 + 8 * graf.derece(hoca))

    alan_boyutlari = []
    for alan in alanlar:
        alan_boyutlari.append(10 + 15 * graf.derece(alan))

    # 4) Çizim alanını hazırla (20x15 inç, büyük bir resim)
    fig, ax = plt.subplots(figsize=(20, 15))

    # 5) Önce kenarları (ipleri), sonra düğümleri çiz.
    #    Kenarlar soluk gri, böylece düğümlerin önüne geçmez.
    nx.draw_networkx_edges(G, konumlar, ax=ax,
                           width=0.3, alpha=0.3, edge_color="gray")
    nx.draw_networkx_nodes(G, konumlar, ax=ax, nodelist=alanlar,
                           node_size=alan_boyutlari, node_color=ALAN_RENGI, alpha=0.85)
    nx.draw_networkx_nodes(G, konumlar, ax=ax, nodelist=hocalar,
                           node_size=hoca_boyutlari, node_color=HOCA_RENGI, alpha=0.85)

    # 6) İsimler: hepsini yazarsak okunmaz (1000'den fazla düğüm var).
    #    Sadece en kalabalık 15 alanın ve en çok alanlı 3 hocanın adını yaz.
    #    Bunları bulmak için sorgu 3 fonksiyonlarımızı kullanıyoruz.
    etiketler = {}
    for alan, derece in en_kalabalik_alanlar(graf, 15):
        etiketler[alan] = alan
    for hoca, derece in en_cok_alanli_hocalar(graf, 3):
        etiketler[hoca] = hoca
    nx.draw_networkx_labels(G, konumlar, labels=etiketler, ax=ax, font_size=9)

    # 7) Başlık ve renk açıklaması (lejant)
    hoca_sayisi = len(hocalar)
    alan_sayisi = len(alanlar)
    kenar_sayisi = graf.kenar_sayisi()
    ax.set_title(f"Akademisyen–Alan Grafı: {hoca_sayisi} akademisyen, {alan_sayisi} alan, "
                 f"{kenar_sayisi} kenar (düğüm boyutu = derece)", fontsize=15)

    # Lejant için boş "örnek noktalar" çiziyoruz, sadece renkleri göstermek için
    ax.scatter([], [], s=80, color=HOCA_RENGI, label="Akademisyen")
    ax.scatter([], [], s=80, color=ALAN_RENGI, label="Alan")
    ax.legend(loc="upper left", fontsize=12)

    ax.axis("off")    # eksen çizgilerini gizle
    fig.tight_layout()

    # 8) Kaydet. Klasör yoksa önce oluştur.
    klasor = os.path.dirname(dosya_adi)
    if klasor != "":
        os.makedirs(klasor, exist_ok=True)
    fig.savefig(dosya_adi, dpi=150)
    plt.close(fig)    # belleği boşalt

    return dosya_adi


# ============================================================
# DENEME: sadece dosya doğrudan çalıştırılınca çalışır
# ============================================================

if __name__ == "__main__":
    # Yollar bu dosyanın klasörüne göre kurulur; böylece betik başka bir
    # klasörden çalıştırılsa da veriyi bulur, çıktıyı aynı yere yazar.
    klasor = os.path.dirname(os.path.abspath(__file__))
    graf = grafi_kur(os.path.join(klasor, "akademisyenler.json"))
    print("Çiziliyor, birkaç saniye sürebilir...")
    dosya = genel_gorunum_ciz(graf, os.path.join(klasor, "ciktilar", "genel_gorunum.png"))
    print("Kaydedildi:", dosya)
