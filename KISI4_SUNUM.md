# NOESIS – Kişi 4 Sunumu

**Musab Emir Öztop · 24360859404**

## Slayt 1 – Üniversite–Alan grafı ve arayüz

Benim görevim hangi üniversitede hangi araştırma alanlarının öne çıktığını, üniversitelerin hangi alanlarda birbirine benzediğini ve az sayıda üniversitede çalışılan alanları bulmaktı. Ayrıca uygulamanın arayüzünü hazırladım.

- Graf ve sorgular: Üniversite–Alan grafı, Sorgu 6, 7 ve 9.
- Görselleştirme: Alt graf çizimi, Tkinter ve terminal menüsü.
- Entegrasyon: Dört grafı ve on sorguyu ortak uygulamaya bağlama.

**202 akademisyen · 43 üniversite · 831 çalışma alanı**

**Konuşmacı notu:** Benim görevim üniversitelerin öne çıkan alanlarını, birbirine benzeyen üniversiteleri ve az sayıda üniversitede bulunan alanları belirlemekti. Ayrıca arayüzü geliştirdim.

---

## Slayt 2 – Üniversite–Alan grafını nasıl oluşturdum?

Graf, nesneleri ve aralarındaki ilişkileri saklar. Üniversiteleri ve alanları düğüm, aralarındaki bağlantıları kenar olarak ekledim. Her farklı akademisyen için ilgili kenarın ağırlığını bir artırdım.

```mermaid
graph LR
    A[BTÜ] ---|4| B[Machine Learning]
    A ---|3| C[Image Processing]
    A ---|2| D[Bioinformatics]
```

- 874 düğüm: 43 üniversite + 831 alan.
- 1.520 kenar.

Örneğin 4, BTÜ’deki 4 ML akademisyenidir. Doğrudan bağlı düğümlere komşu denir. Bağlantı iki yönde okunabilir.

**Konuşmacı notu:** Üniversiteler ve alanlar birer düğüm. Bağlantı kenar, üzerindeki sayı ağırlık. Örneğin BTÜ ile Machine Learning arasındaki dört, bu alanda çalışan dört akademisyeni gösteriyor.

---

## Slayt 3 – Sorgu 6: Her üniversitenin en çok çalışılan 5 alanı

Örneğin BTÜ’de en fazla akademisyenin çalıştığı beş alanı bulmak istiyoruz. Her üniversite için önce ona bağlı alanları ve bu alanlardaki akademisyen sayılarını alıyoruz.

`universite_alan.py` – koddan kesit:

```python
for alan_dugumu, sayi in graf.komsular(universite_dugumu).items():
    alanlar.append((alan_dugumu[1], sayi))

alanlar.sort()
alanlar.sort(key=itemgetter(1), reverse=True)
sonuclar[universite_dugumu[1]] = alanlar[:5]
```

**BTÜ örneğiyle kodun mantığı**

- items() ile alanı ve sayıyı birlikte alıyoruz: ("alan", "Machine Learning"), 4.
- [1] ile alanın adını alıp append() ile ("Machine Learning", 4) çiftini listeye ekliyoruz.
- Önce adları alfabetik sıralıyoruz. itemgetter(1) sayıyı seçiyor, reverse=True büyükten küçüğe sıralıyor. Eşit sayılarda ad sırası korunuyor.
- [:5] ile en yüksek sayılı ilk beş alanı alıyoruz.

| BTÜ sonucu | Akademisyen sayısı |
| --- | ---: |
| Machine Learning | 4 |
| Image Processing | 3 |
| Bioinformatics | 2 |
| Deep Learning | 2 |
| Feature Selection | 2 |

**Konuşmacı notu:** Her üniversitenin bağlı olduğu alanları ve akademisyen sayılarını items ile birlikte alıyoruz. Önce alfabetik, sonra sayıya göre büyükten küçüğe sıralıyoruz. Itemgetter ikinci elemanı yani sayıyı seçiyor. İlk beş alanı alıyoruz.

---

## Slayt 4 – Sorgu 7: Jaccard benzerliği neyi ölçüyor?

İki üniversitenin araştırma alanları ne kadar ortak? Bunu ölçmek için ortak alan sayısını, iki üniversitedeki tüm farklı alanların sayısına bölüyoruz. Bu yönteme Jaccard denir.

| A Üniversitesi | B Üniversitesi |
| --- | --- |
| Machine Learning | Machine Learning |
| Data Mining | Data Mining |
| Robotics | Cyber Security |

**Jaccard skoru = 2 / 4 = %50**

Ortak: 2 alan. Toplam farklı: 4 alan.

Aynı alanı iki kez saymıyoruz. Akademisyen sayısı değil, alanın bulunup bulunmadığı önemli. İki küme de boşsa skor 0.

**Konuşmacı notu:** Jaccard ortak alan sayısının toplam farklı alan sayısına oranı. Örnekte iki ortak ve dört farklı alan olduğu için sonuç yüzde elli.

---

## Slayt 5 – Sorgu 7: Her üniversite çiftini bir kez karşılaştırdım

set(), Python’da tekrarsız elemanlardan oluşan bir küme oluşturur. Komşu sözlüğünden set() ile yalnızca alan düğümlerini alıyoruz; akademisyen sayılarını hesaba katmıyoruz.

`universite_alan.py` – koddan kesit:

```python
# alan kümelerini hazırlama
alan_kumeleri[universite_dugumu[1]] = set(
    graf.komsular(universite_dugumu))

for i in range(len(universiteler)):
    birinci = universiteler[i]
    for j in range(i + 1, len(universiteler)):
        ikinci = universiteler[j]
        ortak_alanlar = alan_kumeleri[birinci] & alan_kumeleri[ikinci]
        tum_alanlar = alan_kumeleri[birinci] | alan_kumeleri[ikinci]
        skor = 0.0
        if tum_alanlar:
            skor = len(ortak_alanlar) / len(tum_alanlar)
```

**Üç üniversiteyle düşünelim**

A, B, C için dış döngü ilk üniversiteyi, iç döngü diğerini seçiyor. i+1 sayesinde sadece A–B, A–C, B–C hesaplanıyor.

& ortak alanları, | bütün farklı alanları getiriyor. len() bunları sayıyor.

Örneğin 2 ortak, 4 farklı alan varsa skor 2/4 = 0,5.

Birleşim boşsa skoru 0 bırakıyoruz. Sonuçları skora göre büyükten küçüğe sıralıyoruz.

**43 × 42 / 2 = 903 farklı üniversite çifti**

**Konuşmacı notu:** Set tekrarsız küme oluşturuyor. Üniversitelerin alan kümelerini hazırlıyoruz. i artı bir sayesinde A–B ve B–A çiftini iki kez hesaplamıyoruz. Kesişim ve birleşim üzerinden skoru buluyoruz.

---

## Slayt 6 – Sorgu 7: Gerçek veride en benzer üniversiteler

Bu işlemi 43 üniversitenin 903 farklı çifti için yaptım. Örneğin BTÜ ile YTÜ’nün alan benzerliği %20,37 çıktı. Bu oran üniversitelerin başarısını değil, veri setindeki araştırma alanlarının ortaklığını gösteriyor.

| Sıra | Üniversite çifti | Benzerlik |
| ---: | --- | ---: |
| 1 | Shanghai Jiao Tong Üniversitesi – USTC | %22,92 |
| 2 | Bursa Teknik Üniversitesi – Yıldız Teknik Üniversitesi | %20,37 |
| 3 | POSTECH – USTC | %19,61 |

USTC: University of Science and Technology of China.

**Konuşmacı notu:** 903 çift arasında BTÜ ile Yıldız Teknik yüzde 20,37 ile ikinci. Bu akademik kalite değil, alan ortaklığı.

---

## Slayt 7 – Sorgu 9: Az sayıda üniversitede çalışılan alanları buldum

Bir araştırma alanı veri setinde yalnızca bir veya iki üniversitede bulunuyorsa nadir kabul ediyoruz. Bu sorgunun amacı bu alanları ve hangi üniversitelerde çalışıldıklarını bulmak.

`universite_alan.py` – koddan kesit:

```python
for alan_dugumu in sorted(graf.dugumler("alan")):
    komsular = graf.komsular(alan_dugumu)
    universite_sayisi = len(komsular)
    if universite_sayisi not in (1, 2):
        continue

    universite_adlari = []
    for universite_dugumu in sorted(komsular):
        universite_adlari.append(universite_dugumu[1])
```

**Örnek üzerinden çalışma mantığı**

- Bir alan BTÜ’de 10, YTÜ’de 5 akademisyende varsa komşu sözlüğünde iki üniversite vardır.
- len(komsular) sonucu 15 değil 2 olur; kişi sayısını değil üniversite sayısını alıyoruz.
- Sayı 1 veya 2 değilse continue ile o alanı atlıyoruz. Örneğin 3 üniversiteye bağlı bir alanı almıyoruz.
- Kalan alanın adını ve bağlı üniversiteleri kaydediyoruz.

**704 nadir alan.** Örnek: 3D Generative Models yalnızca University College London’da (veri setinde).

**Konuşmacı notu:** Bir veya iki üniversitede bulunan alanları nadir kabul ediyoruz. Örneğin 15 kişi iki üniversitedeyse sayı iki. Len üniversiteleri sayıyor. Diğer alanları atlıyoruz. Bu sorguyla 704 nadir alan buldum.

---

## Slayt 8 – Alt graf ile karmaşık bağlantıları sadeleştirdim

Kullanıcı bir düğüm seçince sadece o düğümü, doğrudan komşularını ve aralarındaki kenarları ayırıyoruz. Bu küçük bölüme alt graf denir. NetworkX ile seçili bölümü alıp Matplotlib ile düğüm ve çizgileri gösteriyoruz.

- Tüm bağlantılar: 1.190 kenar.
- Sadece merkez bağlantıları: 170 kenar.

**Konuşmacı notu:** Seçilen düğümü ve komşularını alıyoruz. NetworkX ile alt grafı ayırıp Matplotlib ile çiziyoruz. Sadece merkez bağlantılarını gösterme seçeneğini ekledim; bu seçenek veriyi değiştirmiyor.

---

## Slayt 9 – On sorguya iki farklı arayüzden erişim

Terminalde sorgu numarası yazıyoruz; Tkinter ise Python ile düğme, kutu ve tablo içeren masaüstü arayüzü oluşturmamızı sağlıyor. İki tarafta da aynı sorgu fonksiyonu çağrıldığı için sonuçlar aynı oluyor.

| Terminal menüsü – menu.py | Grafik arayüzü – arayuz.py |
| --- | --- |
| 1–10: zorunlu sorgular | Ana Sayfa · Akademik Arama |
| 11: alt graf çizimi | Graf Yapıları · Sorgular |
| 12: çıkış | Benzerlik Sonuçları |
| 13: veri yönetimi (Kişi 1) | Danışman Önerisi · Kullanım Rehberi |
| Yanlış girişlerde açıklayıcı mesaj | |

**Konuşmacı notu:** Terminal ve Tkinter aynı sorguları çağırıyor. Tkinter sayesinde numara yazmak yerine düğme ve tablolarla çalışabiliyoruz.

---

## Slayt 10 – Arama ve danışman önerisi ekranları

Kullanıcı BTÜ yazınca üniversitenin alanlarını görebiliyor ve grafını açabiliyor. Danışman ekranında seçilen alanları Arif’in klasik öneri algoritmasına gönderiyoruz ve önerilen akademisyenler ekranda gösteriliyor.

- Akademik Arama.
- Danışman Önerisi.

Görseller önceki arayüz sürümündendir.

**Konuşmacı notu:** Arama ekranından ilgili grafa geçilebiliyor. Arif’in klasik danışman algoritmasını arayüze bağladım.

---

## Slayt 11 – Dört grafı ve on sorguyu birleştirdim

Entegrasyon, ekipte ayrı ayrı geliştirilen kodları birlikte çalıştırmak demek. Veriyi bir kez okuyup dört grafı hazırladım. Kullanıcı bir sorgu açtığında dosyayı yeniden okumadan hazır grafı kullanıyoruz.

```mermaid
graph LR
    A[JSON / CSV] --> B[entegrasyon.py]
    B --> C[menu.py / arayuz.py]
```

JSON / CSV: Veri bir kez okunur. entegrasyon.py: Dört graf + on sorgu. menu.py / arayuz.py: Ortak fonksiyonlar.

**34/34 – Önceki Kişi 4 sürümü**

Örneğin 4 ve 3 ağırlıklı iki alan varsa Sorgu 6 önce 4 olanı vermeli. Testte beklenen sonuçla gerçek çıktıyı karşılaştırıyoruz.

Ayrı arama dalında 4 yeni test başarılı; güncel main testleri yeniden çalıştırılmadı.

**Konuşmacı notu:** Dört grafı ve on sorguyu tek uygulamada birleştirdim. Veriyi bir kez okuyup hazır grafları kullanıyoruz. Önceki sürümde 34 test başarılıydı; güncel main testlerini yeniden çalıştırmadım.

---

*Markdown aktarım notu: 11 slaydın metinleri, kod kesitleri, sonuçları ve konuşmacı notları korunmuştur. İki şema Mermaid biçimine dönüştürülmüştür. Uygulama ekran görüntüleri özgün PowerPoint dosyasındadır.*
