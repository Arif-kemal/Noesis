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

from graph import Graph
from veri import veri_oku


def grafi_kur(dosya_adi, *, tur_anahtarlari=False):
    """Varsayılan olarak ad, tur_anahtarlari=True ile (tür, ad) kullan."""
    # 1) Veriyi oku: {hoca adı: bilgileri} şeklinde bir sözlük gelir
    veri = veri_oku(dosya_adi)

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


# Bu kısım sadece dosyayı doğrudan çalıştırınca çalışır (deneme için)
if __name__ == "__main__":
    graf = grafi_kur("akademisyenler.json")

    print(graf)
    print("Hoca sayısı:", len(graf.dugumler("akademisyen")))
    print("Alan sayısı:", len(graf.dugumler("alan")))

    print()
    print("Machine Learning alanında çalışanlar:")
    for hoca in graf.komsular("Machine Learning"):
        print("  -", hoca)

    print()
    print("Turgay Tugay Bilgin'in alanları:")
    for alan in graf.komsular("Turgay Tugay Bilgin"):
        print("  -", alan)
