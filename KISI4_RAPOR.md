# NOESIS – Akademik Araştırma Ağı

**Kişi 4 – Üniversite–Alan Grafı, Arayüz ve Entegrasyon**

Hazırlayan: Musab Emir Öztop | Öğrenci No: 24360859404

## 1. Yapılan çalışmalar

Bu bölümde üniversitelerin çalışma alanlarını incelemek için Üniversite–Alan grafını oluşturdum. Bu graf üzerinden en çok akademisyenin çalıştığı alanları, çalışma alanları birbirine benzeyen üniversiteleri ve nadir alanları belirleyen üç sorgu geliştirdim.

Ayrıca ekipte hazırlanan dört grafı tek uygulamada birleştirdim. Terminal menüsü, alt graf çizimi, Tkinter arayüzü ve entegrasyon testleri de benim görevlerim arasındaydı.

## 2. Üniversite–Alan grafı

Üniversite–Alan grafı, bir üniversitede hangi alanda kaç akademisyenin çalıştığını gösterir. Graf yönsüz ve ağırlıklıdır. Üniversiteler ve çalışma alanları iki ayrı düğüm türüdür. Kenarların yönü yoktur; ağırlıkları akademisyen sayısını belirtir.

Her akademisyenin çalıştığı alan için üniversite ile alan arasındaki kenarın ağırlığını bir artırdım. Örneğin BTÜ’de Machine Learning alanında dört akademisyen çalışıyorsa ilgili kenarın ağırlığı 4 olur.

Aynı akademisyenin aynı üniversite ve alan için iki kez sayılmasını engelledim. Üniversite ve alan isimleri çakışmasın diye düğümlerde tür ve ad bilgisini birlikte tuttum. Grafı ortak Graph sınıfıyla oluşturdum. Veri okuma sistemi JSON ve CSV dosyalarını destekliyor.

| Özellik | Değer |
| --- | ---: |
| Üniversite sayısı | 43 |
| Çalışma alanı sayısı | 831 |
| Toplam düğüm sayısı | 874 |
| Kenar sayısı | 1.520 |
| Toplam kenar ağırlığı | 1.639 |

Grafı ve Sorgu 6, 7, 9 fonksiyonlarını `universite_alan.py` dosyasında topladım.

## 3. Üniversite–Alan grafı sorguları

### 3.1. Sorgu 6 – Üniversitelerin öne çıkan çalışma alanları

Üniversite düğümüne bağlı alanları ve kenar ağırlıklarını aldım. Alanları akademisyen sayısına göre büyükten küçüğe sıraladım ve ilk beşini seçtim. Sayılar eşit olduğunda alan adına göre alfabetik sıralama yaptım. Beşten az alan varsa mevcut alanların tamamı gösteriliyor.

Bursa Teknik Üniversitesi örneği (ilk beş sonuç):

| Çalışma alanı | Akademisyen sayısı |
| --- | ---: |
| Machine Learning | 4 |
| Image Processing | 3 |
| Bioinformatics | 2 |
| Deep Learning | 2 |
| Feature Selection | 2 |

Bu sonuç, veri setinde BTÜ için en fazla akademisyenin Machine Learning alanında kayıtlı olduğunu gösteriyor.

### 3.2. Sorgu 7 – Benzer üniversitelerin bulunması

Üniversitelerin çalışma alanlarını karşılaştırmak için Jaccard yöntemini kullandım. İki üniversitenin ortak alan sayısını, birleşimlerindeki farklı alanların toplam sayısına böldüm.

**Jaccard benzerliği = Ortak alan sayısı / Toplam farklı alan sayısı**

Örneğin A Üniversitesinin alanları Machine Learning, Data Mining ve Robotics; B Üniversitesinin alanları Machine Learning, Data Mining ve Cyber Security olsun. İki ortak alan ve toplam dört farklı alan vardır. Jaccard skoru 2 / 4 = 0,50 (%50) olur.

Her üniversitenin alanlarını bir kümede tuttum. Aynı üniversiteyi kendisiyle karşılaştırmadan her farklı çifti bir kez hesapladım. 43 üniversite için 43 × 42 / 2 = 903 çift oluşuyor.

| Üniversite çifti | Jaccard | Ortaklık |
| --- | ---: | ---: |
| Shanghai Jiao Tong University – University of Science and Technology of China | 0,2292 | %22,92 |
| Bursa Teknik Üniversitesi – Yıldız Teknik Üniversitesi | 0,2037 | %20,37 |
| Pohang University of Science and Technology (POSTECH) – University of Science and Technology of China | 0,1961 | %19,61 |

Sonuçları Jaccard skoruna göre büyükten küçüğe sıraladım. Skor 0 ise ortak alan yoktur, 1 ise alan kümeleri aynıdır. Bu skor üniversitenin kalitesini veya akademik başarısını ölçmez.

### 3.3. Sorgu 9 – Nadir çalışma alanları

Her alan düğümüne bağlı üniversite sayısını hesapladım. Bir veya iki üniversiteye bağlı alanları nadir kabul ettim. Sonuçta alan adı, üniversite sayısı ve üniversitelerin adları listeleniyor. Güncel veri setinde bu koşula uyan 704 alan var. Bu sonuç yalnızca veri setini kapsıyor.

## 4. Alt graf görselleştirmesi

Bütün grafı aynı anda incelemek zor olduğu için alt graf çizimi ekledim. Alt graf, seçilen merkez düğümü, doğrudan komşularını ve bu düğümlerin kendi aralarındaki bağlantıları içeriyor.

Çizim için NetworkX ve Matplotlib kullandım. Düğüm türlerini farklı renklerle, merkez düğümü ise daha büyük gösterdim. Dört graf türü için yakınlaştırma, uzaklaştırma, kaydırma ve PNG kaydetme seçenekleri bulunuyor.

Tüm kenarlar seçeneği alt graftaki bütün kenarları, Merkez bağlantıları seçeneği yalnızca merkez düğüme bağlı kenarları gösterir. Görseldeki Alan–Alan grafının Machine Learning alt grafında 1.190 kenar bulunuyor. Bunların 170 tanesi doğrudan merkeze bağlıdır. Görünüm seçimi grafın verisini değiştirmez. Kenar listesinde tüm bağlantılar incelenebilir.

*Şekil 1. Machine Learning alt grafı – Tüm kenarlar.*

Çizim `alt_graf.py` dosyasında, pencere araçları `arayuz_graf_cizim.py` dosyasında bulunuyor.

*Şekil 2. Machine Learning alt grafı – Merkez bağlantıları.*

## 5. Komut satırı menüsü

On zorunlu sorguyu tek terminal menüsüne bağladım. Menüden dört graf türünden biri seçilip alt graf çizilebilir. Kişi 1’in hazırladığı veri yönetimi bölümü 13. seçenekte bulunuyor.

| Seçenek | İşlev |
| --- | --- |
| 1 | Temel akademisyen ve alan sorguları |
| 2 | Akademisyenler arasındaki en kısa bağlantı |
| 3 | Merkezi düğümler |
| 4 | Bağlantılı bileşenler |
| 5 | Benzer akademisyenler |
| 6 | Üniversitelerin öne çıkan alanları |
| 7 | Benzer üniversiteler |
| 8 | Farklı üniversitelerdeki benzer akademisyenler |
| 9 | Nadir çalışma alanları |
| 10 | Danışman önerisi |
| 11 | Alt graf görselleştirmesi |
| 0 veya 12 | Çıkış |
| 13 | Akademisyen veri yönetimi (Kişi 1) |

Yanlış seçimlerde ve veri dosyası hatalarında kullanıcıya açıklayıcı mesaj gösteriliyor. Uygulama başında veri bir kez okunuyor. Menü `python menu.py` komutuyla açılıyor. Son arama düzenlemelerini ayrı geliştirme dalında hazırladım.

## 6. Grafik kullanıcı arayüzü

Terminal menüsüne ek olarak Tkinter ile grafik arayüzü hazırladım. Koyu renkli bir tema ve sol tarafta gezinme menüsü kullandım. Arayüz yedi ekrandan oluşuyor.

### 6.1. Ana Sayfa

Ana sayfada akademisyen, üniversite ve çalışma alanı sayıları ile dört graf türü gösteriliyor. Hızlı erişim bölümünden arama, graf ve sorgu ekranları açılabiliyor. Görseller önceki arayüz sürümünü gösterir; tablolardaki sayılar güncel veriye göre hesaplanmıştır.

*Şekil 3. Noesis ana sayfası.*

### 6.2. Akademik Arama

Akademisyen, üniversite veya alan adıyla arama yapılabiliyor. Alan filtresi, otomatik öneriler ve graf bağlantılarına geçiş ekledim. Son arama düzenlemelerini ayrı dalda hazırladım; bunlar henüz ortak ana dala birleştirilmedi.

*Şekil 4. Bursa Teknik Üniversitesi arama sonucu.*

### 6.3. Graf Yapıları

Dört graf türü ayrı ayrı incelenebiliyor. Her grafın düğüm ve kenar sayısı, bağlantı türleri ve ağırlıklarının anlamı gösteriliyor. Seçilen düğümün bağlantıları listelenip alt grafı çizilebiliyor.

### 6.4. Sorgular

On sorguyu grafik arayüzüne de bağladım. Seçilen sorguya göre gerekli giriş kutuları açılıyor. Örneğin Sorgu 2 için başlangıç ve hedef akademisyen, Sorgu 6 için üniversite adı giriliyor. Sonuçlar tablo olarak gösteriliyor.

### 6.5. Benzerlik Sonuçları

Bu ekranda Sorgu 5, 7 ve 8 ile akademisyen ve üniversite benzerlikleri incelenebiliyor. Jaccard skoru hem ondalık sayı hem yüzde olarak gösteriliyor. Tablo başlıklarına tıklayarak sonuçlar gerçek sayısal değerlerine göre sıralanabiliyor.

*Şekil 5. Üniversite benzerlik sonuçları ve Jaccard tablosu.*

### 6.6. Danışman Önerisi

Kullanıcı ilgi alanlarını seçiyor ve isterse üniversite filtresi ekliyor. Arif’in geliştirdiği klasik danışman fonksiyonunu arayüze bağladım. Güncel ekip sürümünde hiyerarşi destekli gelişmiş öneri seçeneği de bulunuyor. Klasik yöntemde Jaccard, gelişmiş yöntemde 100 üzerinden puan gösteriliyor.

*Şekil 6. Danışman önerisi ekranı.*

### 6.7. Kullanım Rehberi

Graf, düğüm, kenar, kenar ağırlığı ve sorguların ne işe yaradığını kullanım rehberinde açıkladım. Çizim seçeneklerinin ve ekranların kullanımına da yer verdim. İçerik pencereye sığmadığında kaydırma çubuğu kullanılabiliyor.

*Şekil 7. Küçük pencere görünümü.*

## 7. Ekip çalışmalarının entegrasyonu

Ekipte hazırlanan dört grafı ve on sorguyu ortak uygulamaya bağladım. `entegrasyon.py` dosyası veriyi bir kez okuyarak ekip üyelerinin graf oluşturma fonksiyonlarını çağırıyor.

Terminal ve Tkinter aynı graf ve sorgu fonksiyonlarını kullanıyor. Son arama iyileştirmelerimi ayrı dalda hazırladım. Bu çalışmalar henüz ana dala birleştirilmedi; mevcut graf ve sorgu hesaplamaları korundu.

## 8. Testler ve doğrulama

Python unittest kütüphanesiyle graf düğümleri, kenar ağırlıkları, JSON ve CSV sonuçlarının eşitliği, sorgular ve Jaccard hesapları kontrol edildi. Arama, danışman önerisi, hatalı girişler, alt graf, PNG kaydı ve Tkinter pencereleri için de testler hazırlandı. Farklı pencere boyutları denendi.

Python 3.13.13 ortamında önceki Kişi 4 sürümlerinde yapılan kontrollerin sonuçları aşağıdaki tabloda yer alıyor. Bu sonuçlar güncel ortak sürümün yeniden çalıştırılmış testleri değildir.

| Test çalıştırması | Sonuç |
| --- | --- |
| Önceki Kişi 4 testleri | 34/34 başarılı |
| Yeni arama regresyon testleri | 4/4 başarılı |
| Kod derleme ve bağımlılık kontrolü | Başarılı (bildirilen) |

Ayrı geliştirme dalındaki dört yeni arama regresyon testi başarılı olarak kaydedildi. Güncel ana dalın veri setinden üniversite grafı sayıları ve üç sorgunun sonuçları tekrar hesaplandı.

## 9. Sonuç

Üniversite–Alan grafı ile veri setindeki üniversitelerin öne çıkan alanları, alan benzerlikleri ve nadir çalışma alanları belirlenebiliyor.

Kendi grafımı ve sorgularımı ekipteki diğer bileşenlerle birleştirdim. Terminal ve Tkinter üzerinden dört grafa ve on sorguya erişilebiliyor. Alt graf çizimi sayesinde seçilen düğümün bağlantıları daha ayrıntılı incelenebiliyor.

## 10. Yapay Zekâ Kullanımı

Projenin geliştirilmesi sırasında ChatGPT ve Codex araçlarından şu konularda yararlanılmıştır:

- Farklı graf yapılarının entegrasyonu.
- Jaccard benzerlik hesaplamaları.
- Grafik arayüzünün geliştirilmesi.
- Otomatik doğruluk testlerinin hazırlanması.

---

*Markdown aktarım notu: Şekil başlıkları korunmuştur. Ekran görüntüleri özgün Word dosyasındadır; bu metin sürümüne ikili görsel dosyaları eklenmemiştir.*
