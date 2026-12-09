"""Kişi 4 sorumluluğu: Kullanım rehberi.

Graf kavramlarını, uygulama ekranlarını ve çizim araçlarını açıklar.
"""

import tkinter as tk

from arayuz_arama import kart_metni, panel_kur
from arayuz_duzeni import ARKA_PLAN, IKINCIL, VURGU, etiket


def rehberi_kur(sayfa):
    icerik = tk.Frame(sayfa, bg=ARKA_PLAN, name="rehber_icerigi")
    icerik.pack(fill="x")
    bolumler = (
        ("Temel kavramlar", (
            ("Graf", "Kayıtları ve aralarındaki ilişkileri gösteren yapıdır."),
            ("Düğüm", "Bir akademisyeni, üniversiteyi veya çalışma alanını temsil eder."),
            ("Kenar", "İki düğüm arasındaki ilişkiyi gösterir."),
            ("Kenar ağırlığı", "İlişkinin gücünü gösterir. Örneğin Üniversite–Alan grafında ilgili alanda çalışan akademisyen sayısıdır."),
            ("Ağırlıksız graf", "Kenarlar, bir bağlantının varlığını gösterir."),
            ("Jaccard benzerliği", "Ortak alan sayısının birleşik alan sayısına oranıdır. 0,06 = %6 ortaklık."),
            ("BFS", "İki düğüm arasındaki en az kenarlı yolu bulur."),
            ("Derece", "Bir düğümün doğrudan bağlantı sayısıdır."),
            ("Bağlantılı bileşen", "Birbirine ulaşabilen düğümlerin oluşturduğu gruptur."),
            ("Alt graf", "Seçilen düğümü, doğrudan komşularını ve bunların arasındaki kenarları gösterir."),
        )),
        ("Dört graf türü", (
            ("Akademisyen–Alan", "Hangi akademisyenin hangi alanlarda çalıştığını gösterir. Kenarlar ağırlıksızdır."),
            ("Akademisyen Benzerlik", "Akademisyenleri çalışma alanlarının Jaccard benzerliğine göre bağlar."),
            ("Alan–Alan", "Birlikte çalışılan alanları bağlar. Ağırlık, iki alanda da çalışan akademisyen sayısıdır."),
            ("Üniversite–Alan", "Üniversiteleri çalışma alanlarına bağlar. Ağırlık, üniversitede o alanda çalışan akademisyen sayısıdır."),
        )),
        ("Ekranlar nasıl kullanılır?", (
            ("Ana Sayfa", "Veri setindeki kayıt sayılarını görün. Örneğin Hızlı erişim bölümünden Akademik Arama’yı açın."),
            ("Akademik Arama", "Bir kayıt türü seçip adın bir kısmını yazın. Örneğin bir üniversite bulup çalışma alanlarını inceleyin."),
            ("Graf Yapıları", "Grafı keşfet düğmesine basın. Örneğin Alan–Alan grafında bir alan seçip bağlantılarını görün."),
            ("Sorgular", "Bir analiz seçip ekrandaki alanları doldurun. Örneğin Sorgu 6 ile bir üniversitenin en güçlü alanlarını bulun."),
            ("Benzerlik Sonuçları", "Bir analiz seçin. Örneğin üniversite çiftlerini Jaccard skoruna göre karşılaştırın."),
            ("Danışman Önerisi", "İlgi alanlarınızı önerilerden seçin. İsterseniz üniversite ekleyip Uygun danışmanları bul’a basın."),
            ("Graf araçları", "Alt grafı çiz’e basın. Yakınlaştır ve Uzaklaştır ile ölçeği değiştirin. İki kaydırma çubuğuyla grafı dolaşın. "
             "Sıfırla ilk ölçeği geri getirir. Tüm kenarlar tam alt grafı, Merkez bağlantıları merkezin doğrudan kenarlarını "
             "gösterir. Kenar listesinde her iki görünümde de bütün kenarlar bulunur. PNG kaydet, seçili görünümü kaydeder."),
        )),
    )
    for bolum, kartlar in bolumler:
        etiket(icerik, bolum, renk=VURGU, boyut=13, kalin=True).pack(fill="x", pady=(4, 8))
        for baslik, metin in kartlar:
            kart, govde = panel_kur(icerik)
            kart.pack(fill="x", pady=(0, 8))
            kart_metni(govde, baslik, kalin=True)
            kart_metni(govde, metin, IKINCIL, 10)
