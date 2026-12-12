# Noesis | Kişi 3 denetim ve geliştirme raporu

6 Aralık 2026 · Akademik Uzmanlık Ağı · Akademisyen benzerlik grafı

13 Aralık 2026 dokümantasyon güncellemesi. Veri ve çalışma sonuçları 11 Aralık 2026 tarihinde `440706d0c8c0a537bf059fdb72ad56c2d799e78a` commit'i üzerinde gerçekleştirilen Windows denetimine aittir. Sonraki `cc50ef1` sürümünde Kişi 3 algoritmaları değişmemiştir; ekip genelindeki yeni değişikliklerin regresyon testleri henüz yeniden çalıştırılmamıştır.

## 1. Amaç

Akademisyen–Alan grafından akademisyenler arasındaki çalışma alanı benzerliğini çıkarıp bağlantılı bileşenleri, en yakın akademisyenleri ve kurumlar arası işbirliği adaylarını hesaplamak. Aynı ağırlıkları üreten iki hesaplama yönteminin çalışma sürelerini karşılaştırmak da görevin kapsamındadır.

## 2. Veri ve dal denetimi

Şartname ve ekip görev dağılımı incelendi. Kaynak `veri_oku()`, boş alan etiketlerini eler, bazı yazım farklarını ve `ML` eş adını birleştirir, profil ve yayın alanlarından tekil çalışma alanları üretir. JSON ve CSV tam normalize edilmiş kayıt düzeyinde eşit çıktı. Her ikisinden kurulan grafların kenarları ve ağırlıkları da eşit. Veri dosyalarının Git blob SHA'ları sırasıyla `c147e5b0176c7c4039c09fc510cc06e336867a2d` ve `97b6f8fd9d89b31b0755821456aae4578e2beafd`.

| Düzenli veriden hesaplanan ölçü | Sonuç |
|---|---:|
| Akademisyen | 202 |
| Üniversite (ham ve Sorgu 8 anahtarına göre) | 43 |
| Ülke | 11 |
| Farklı çalışma alanı | 835 |
| Akademisyen–Alan kenarı | 1.639 |
| Olası akademisyen çifti | 20.301 |
| Ortak alanlı benzersiz çift | 2.681 |
| Farklı üniversitelerdeki pozitif çift | 2.599 |
| Bileşen, en büyük bileşen, izole düğüm | 2, 201, 1 |

11 Aralık denetiminde güncel sayımlar bağımsız hesapla eşleşti. High Performance Computing ve Time Series Analysis etiketlerinin tireli ve tiresiz yazımlarının birleştirilmesi alan sayısını ve benzer çift sayılarını değiştirdi. Üniversite bilgisi boş kayıt yok. Her kayıtta resmi profil ve OpenAlex bağlantısı alanı dolu. Şartname 30 üniversite alt sınırını ve iki dosya biçimini karşılayan veri ister. Kaynak bağlantıları veri kökenini izlemeye yardımcı olur. Ülke, OpenAlex kimliği ve özellikle 2021–2025 yayın sayıları ile yıllık ortalama, §8'de sayılan dar alan listesinin dışındadır ve Kişi 3 skoruna girmez. Bağlantıların geçerliliği ve veri toplama izinleri kayıt başına doğrulanmadı. Ek alanların teslimdeki yeri Kişi 1 ile öğretim elemanının değerlendirmesine bağlıdır.

Aşağıdaki tablo ilk geliştirme aşamasındaki dal durumunu tarihsel olarak gösterir; güncel PR durumu değildir.

| İncelenen dal | Başlangıç SHA | İlgili içerik |
|---|---|---|
| `main` | `4660504a79c37f74ac97c7f0bb211a5ce16809d1` | `graph.py`, `models.py`, `veri.py`, JSON ve CSV |
| `kisi2-graph` | `b8cdc6596c145ab69d96f228e19e6780efdf136b` | Ortak `Graph` ve OOP modelleri. PR #1 birleştirilmiş. |
| `kisi2-akademisyen-alan` | `3fef6d677b3e8946c55b715707618d53e89e8f58` | `akademisyen_alan.py`. PR #2 açık ve `main` hedefli. |
| `kisi3-akademisyen-benzerlik` | `71fb53d48b48687b4ba199f302cb66e38c4465af` | Benzerlik, performans, bonus, test ve rapor. PR #3 başlangıçta Kişi 2'nin beş commit ilerisinde, açık, taslak ve çakışmasız. |
| `kisi4-universite-alan` | `1f622609ec0835a3ac3eb102d44a8a55e88dcfa0` | `universite_alan.py`, `menu.py`, `arayuz.py`, `alt_graf.py`, ilerleme raporu |

İlk denetimde ortak dosyaların blob kimlikleri eşleşmişti. Kişi 3 fonksiyonları daha sonra main dalına alındı; menü ve arayüz bağlantıları tamamlandı.

## 3. Benzerlik grafı

Ortak `Graph` komşuluk sözlüğü ve düğüm türü tutar. Önce tüm akademisyenleri yeni grafa ekliyoruz. Ardından kaynak grafta her alanın akademisyen komşularından sırasız ikili kombinasyonlar üretiyoruz. Bir çiftin birden fazla alanda görülmesi ortak alan sayacını artırıyor. Son geçişte çift başına tek ve simetrik ağırlıklı kenar ekleniyor. Pozitif kenarı bulunmayan akademisyen de düğüm olarak kalıyor.

Kişi 2'nin varsayılan düz anahtarları aynı adla gelen alan ve akademisyen düğümlerini birleştirebilir. Güncel veri bu çakışmayı içermiyor. Kişi 3'ün dalındaki değişiklik `akademisyen_alan.grafi_kur` fonksiyonuna yalnızca anahtar üretimini seçen adlandırılmış bir parametre ekler. `grafi_kur(dosya_adi)` çağrısı ve `grafi_kur(dosya_adi, tur_anahtarlari=False)` aynı düz anahtarları üretir. Örneğin `komsular("Machine Learning")` ve `derece("Turgay Tugay Bilgin")` eski çağrıda çalışır. `tur_anahtarlari=True` kaynak grafta iki türü ayırır ve Kişi 4'ün `(tür, ad)` yaklaşımını kullanır. Veri okuma ve kenar oluşturma akışı iki modda aynıdır. Gerçek veride iki mod da aynı benzerlik kenarlarını üretti. Kişi 3'ün benzerlik grafı dışarıya düz akademisyen adları verir. Çakışmış bir eski graf, tür anahtarlarıyla kaynaktan yeniden kurulmalıdır.

## 4. Jaccard

J(A,B) = |A ∩ B| / |A ∪ B| = ortak / (|A| + |B| − ortak).

Örneğin {ML, CV, NLP} ve {ML, NLP, Robotics} kümelerinde 2 ortak ve 4 farklı alan vardır, skor 0,50'dir. Aynı dolu kümeler 1, ayrı kümeler 0 verir. İki boş küme için proje 0,0 kabul eder. Liste girdisindeki tekrarlar teke indirilir. Fonksiyon simetriktir ve girdileri değiştirmez.

## 5. Bağlantılı bileşenler

`baglantili_bilesenler()` BFS kuyruğu olarak `deque` kullanır. Her düğüm kuyruğa eklenirken görülmüş olarak işaretlenir. Kuyruk boşalınca bir bileşen bitmiştir. Dış döngü, görülmemiş her düğümden devam eder. Sonuçta üyeler ada, bileşenler azalan büyüklüğe ve eşitlikte ada göre sıralanır. BFS gezintisi O(V + E), sonuç sıralaması en çok O(V log V), çalışma belleği O(V)'dir.

## 6. Sorgu 4 sonuçları

`sorgu_4(graf)` sonucu `(2, 201)`. Bileşen boyutları 201 ve 1. İzole akademisyen Maristella Matera. Üyelik kontrolünde 202 akademisyenin her biri tam bir kez yer aldı. Boş grafta sonuç `(0, 0)`, tek düğümlü grafta `(1, 1)`.

## 7. Sorgu 5 sonuçları

Şartname beş benzer akademisyen ister ve grafı ortak alanla tanımlar. Sıfır puanla doldurma hakkında hüküm yok. Bu uygulama en fazla beş pozitif komşu döndürür ve izole düğümde liste boştur. Eşit skorlar Python'un Unicode ad sırasına göre çözülür. Bilinmeyen veya boş ad için `ValueError` üretilir ve menü bunu kullanıcı mesajına çevirir.

| Turgay Tugay Bilgin için örnek | Jaccard |
|---|---:|
| İsmail Hakkı Toroslu | 0,4000 |
| Jure Leskovec | 0,2500 |
| Pınar Karagöz | 0,2500 |
| Enhong Chen | 0,2308 |
| Jie Tang | 0,2308 |

## 8. Sorgu 8 sonuçları

Sorgu, 2.681 pozitif çiftin 2.599'sini farklı üniversiteler arasında buldu. Bilinen ve farklı kurumlara sahip her çift bir kez döner. Kurum anahtarı Unicode NFC, boşluk birleştirme ve büyük/küçük harf düzenlemesi uygular. Sonuçlar önce azalan skorla, ardından iki ada göre sıralanır. Kurum adları gösterim için özgün veri kaydından alınabilir. Bu sonuçlar araştırma alanlarına dayalı önerilerdir. Aktif işbirliği durumunu doğrulamak ayrı inceleme gerektirir.

| Akademisyen ve üniversite | Akademisyen ve üniversite | Jaccard |
|---|---|---:|
| Cem Ersoy · Boğaziçi Üniversitesi | Ertan Onur · Orta Doğu Teknik Üniversitesi | 0,5833 |
| Jie Tang · Tsinghua University | Jure Leskovec · Stanford University | 0,5455 |
| Deniz Yuret · Koç Üniversitesi | Tunga Güngör · Boğaziçi Üniversitesi | 0,5000 |

## 9. Brute Force

Akademisyenlerin alan kümelerini hazırlayıp n(n−1)/2 çiftin her biri için `jaccard()` çağırır. Yalnızca pozitif değerleri `{(ad_a, ad_b): skor}` sözlüğünde saklar. Hazır `set` ve `frozenset` girdilerini kopyalamadan kullanır. Diğer alan listeleri akademisyen başına bir kez tekilleştirilir. Birleşimin büyüklüğü küme oluşturmadan hesaplanır.

## 10. Inverted Index

Her akademisyenin hazır alan kümesini kullanır veya alan listesini bir kez tekilleştirir ve alan → o alandaki akademisyenler sözlüğünü kurar. Her alan için komşu çiftleri ziyaret eder. Bir çift birden çok alanda ziyaret edilebilir. Ortak alan sayımı tamamlanınca benzersiz çift başına tek skor hesaplanır. Çıktı sözlüğü Brute Force ile birebir eşit olmalıdır.

## 11. Zaman ve bellek karmaşıklığı

n akademisyen sayısı, H benzersiz akademisyen–alan üyeliği, P pozitif benzersiz çift ve W alan başına üretilen çift ziyaretlerinin toplamıdır. Bir alanın frekansı f ise W toplamına f(f−1)/2 katkıda bulunur.

| Yöntem | Beklenen zaman | Bellek, çıktı dahil |
|---|---|---|
| Brute Force | O(n log n + H + Σᵢ<ⱼ (1 + min(sᵢ,sⱼ))), sᵢ akademisyen i'nin alan sayısı | O(n + H + P). Geçici kesişim küçük küme kadar yer tutabilir. |
| Inverted Index | O(n log n + H + W), P ≤ W | O(n + H + P). İndeks H üyelik, ortak çift sayacı P kayıt tutar. |

Sözlük ve küme işlemleri için beklenen Python maliyetleri kullanıldı. Kaynak grafı doğrudan izdüşüren `grafi_kur()` ayrıca her alanın komşu adlarını sıralar. Seyrek veride P ve W, tüm olası çiftlerden küçük kalabilir. Herkes aynı çok sayıdaki alanda çalışıyorsa W büyür ve indeks avantajını kaybedebilir.

## 12. Performans ölçümü

11 Aralık 2026 ölçümü: Windows 11 ve Python 3.12.14. Bir ısınma ve dönüşümlü sırada yedi ölçüm yapıldı. `time.perf_counter()` çağrıları yalnızca hesaplama kısmını çevreler. İndeks oluşturma ve çıktı sözlüğü ölçüme dahil. Dosya okuma, hazır ortak girdinin alınması, eşitlik kontrolü, önceki sonucun bellekten bırakılması ve yazdırma ölçüm dışında. Ayrı tekrarlanabilirlik denetiminde `PYTHONHASHSEED=17` ve `37` kullanıldı. Küçük ve orta veri, sıralı akademisyen adlarına göre gerçek verinin ilk 25 ve 100 kaydıdır. Yoğun sentetik veride 100 akademisyenin her biri aynı 20 alana sahiptir.

| Veri | n | Olası çift | İndeks adayı | İndeks ziyareti | Brute Force medyan (ms) | İndeks medyan (ms) | Brute / indeks | Süre azalması |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Küçük | 25 | 300 | 24 | 33 | 0,231 | 0,248 | 0,93× | ≈−%7,36 |
| Orta | 100 | 4.950 | 641 | 841 | 2,894 | 0,832 | 3,48× | ≈%71,25 |
| Gerçek | 202 | 20.301 | 2.681 | 3.695 | 12,732 | 2,249 | 5,66× | %82,33 |
| Yoğun | 100 | 4.950 | 4.950 | 99.000 | 7,199 | 10,023 | 0,72× | ≈−%39,23 |

Süre azalması 100 × (1 − indeks süresi / Brute Force süresi). Negatif değer indeksin daha uzun sürdüğünü gösterir. Küçük satırdaki çok kısa fark, makine yüküne duyarlıdır. Katsayılar ve gerçek veri yüzdesi denetim çıktısından alınmıştır; ≈ işaretli yüzdeler tabloda gösterilen yuvarlanmış medyanlardan hesaplanmıştır. Dört senaryoda iki yöntem aynı pozitif sözlüğü üretti.

## 13. Bonus topluluk tespiti

NetworkX 3.6.1 `greedy_modularity_communities(weight="weight")` çağrısı, Jaccard ağırlıklarıyla modülerliği artıran topluluk birleşmelerini seçer. İzole düğümler ayrı tek üyeli topluluklardır. Her aktif düğüm ve kenar sıralı eklenir. Bir bağlantılı bileşen, yol üzerinden erişilen bütün düğümleri kapsar. Topluluk tespiti, aynı bileşenin içindeki daha yoğun bağlantılı grupları da ortaya çıkarabilir.

Bonus ve ilgili testi çalıştırmak için proje ortamında `python -m pip install networkx==3.6.1` komutunu kullanın. Kişi 3'ün zorunlu sorguları ve performans ölçümü standart kütüphane ile çalışır. NetworkX kurulmadığında `unittest` bonus testini atlar. [NetworkX 3.6.1 paketi](https://pypi.org/project/networkx/3.6.1/)

| Topluluk | Üye | Bilinen farklı üniversite |
|---:|---:|---:|
| 1 | 64 | 35 |
| 2 | 49 | 30 |
| 3 | 33 | 22 |
| 4 | 28 | 20 |
| 5 | 22 | 15 |
| 6 | 5 | 5 |
| 7 | 1 | 1 |

Yedi topluluğun 6'sı (yaklaşık %85,7) üniversiteler arası. Her akademisyen bir kez atandı. JSON ve CSV ile topluluk listeleri eşleşti. Eksik kurum bilgisi akademisyenin üyeliğini etkilemez, bilinen kurum sayısına katkı vermez. Bu bölümdeki tespitler aynı NetworkX sürümü ve aynı veriyle doğrulandı. [NetworkX algoritma belgesi](https://networkx.org/documentation/stable/reference/algorithms/generated/networkx.algorithms.community.modularity_max.greedy_modularity_communities.html)

## 14. Test sonuçları

| Çalıştırılan komut | Sonuç |
|---|---|
| `python -m unittest -v test_benzerlik` | 11 geçti, 0 hata, 0 atlama |
| `python -m unittest discover -v` | 34 geçti, 0 hata, 0 atlama |
| `python performans.py` | Dört senaryo, her biri yedi tekrar. Çıktılar eşit. |
| `python -m compileall -q .` | Başarılı |
| `python -m pip check` | Bağımlılık sorunu bulunmadı |

Genişleyen kapsam aynı ad çakışmasını, farklı boyutlu ve boş kümeleri, BFS bölümlemesini, sorgu eşitliklerini, boş ve hatalı adları, tekrarlı alanları, sabit tohumlu örnekleri, JSON/CSV eşitliğini ve bonusu içerir. Son denetimde düz ve tür anahtarlı kaynakların pozitif kenarları, her akademisyen için JSON/CSV Sorgu 5 sıralaması ve sıfır skorlu komşunun dışlanması da kontrol edildi. Başlangıç dalındaki yedi test temiz veri kopyasıyla geçmişti. Son sürümde `PYTHONHASHSEED=17` ve `37` ile bileşen üyeleri, Sorgu 5 ve 8 sıralamaları ve topluluk üyeliği aynı SHA-256 özetiyle doğrulandı.

## 15. Sınırlılıklar ve ekip entegrasyonu

Kurum adları için kısaltma ve çeviri sözlüğü yok. Türkçedeki noktasız i yazımı ve diller arası adlar farklı anahtarlara dönüşebilir. Veri kaydı akademisyen adı üzerinden anahtarlanır. Aynı adla iki gerçek kişiyi ayırmak, Kişi 1 ve Kişi 2'nin veri kimliği üzerinde ortak kararı gerektirir. 11 Aralık denetiminde Windows/Python 3.12.14 üzerinde Sorgu 4, 5 ve 8 hem komut satırı hem gerçek Tkinter penceresinde doğrulandı. Bazı Tkinter pencereleri kapanırken `ttk::ThemeChanged` uyarısı oluştu; testleri başarısız kılmadı. Bu denetimde Linux ve Python 3.13 denenmedi. Daha yeni ekip değişiklikleri için regresyon testi bekleniyor. Yasir'in geliştirdiği kullanıcı araması ile kurum kimliği eşleştirmesinin kapsamı farklıdır; ortak normalizasyon kararı ekipçe verilmelidir.

Kişi 4, `entegrasyon.py` ile oturum başına grafları kuruyor. Sorgu 4, 5 ve 8 komut satırı ve `arayuz_sorgu.py` üzerinden bağlıdır. Aşağıdaki örnek fonksiyonların bağımsız kullanımını gösterir. Üniversite sorguları kendi Üniversite–Alan grafını kullanır. `alt_graf_ciz` için benzerlik grafı ve merkez olarak akademisyenin düz adı verilir.

```python
from akademisyen_alan import grafi_kur as kaynak_kur
from akademisyen_benzerlik import grafi_kur, sorgu_4, sorgu_5, sorgu_8
from veri import veri_oku

veri = veri_oku(dosya_yolu)
benzerlik_grafi = grafi_kur(kaynak_kur(dosya_yolu, tur_anahtarlari=True))
bilesen_sayisi, en_buyuk = sorgu_4(benzerlik_grafi)

try:
    benzerler = sorgu_5(benzerlik_grafi, girilen_ad)
except ValueError as hata:
    hata_mesaji = str(hata)  # Menüde yazdır veya Tkinter sonuç alanına ilet.
else:
    # Boş liste için “Ortak alanı olan akademisyen bulunamadı” gösterilebilir.
    for ad, skor in benzerler:
        print(ad, skor)

for a, b, skor in sorgu_8(benzerlik_grafi, veri)[:10]:
    print(a, veri[a]["universite"], b, veri[b]["universite"], skor)
```

Kişi 1'in `danisman.py` dosyasındaki Sorgu 10, ortak `jaccard()` ve `universite_anahtari()` fonksiyonlarını kullanır. İlgi alanları ve adayın alanları normalize edilmiş anahtarlar üzerinden karşılaştırılır; üniversite filtresi uygulanır ve pozitif skorlar azalan sırada, eşitlikte adla sıralanır.

## 16. Sonuç ve şartname uyumu

| Madde | Durum |
|---|---|
| Akademisyen–Alan grafından benzerlik grafı | Tamamlandı |
| Jaccard ve tekrar paylaşımı | Tamamlandı |
| Sorgu 4 · Bağlantılı bileşenler | Tamamlandı |
| Sorgu 5 · En benzer beş akademisyen | Tamamlandı |
| Sorgu 8 · İşbirliği önerisi | Tamamlandı |
| Brute Force | Tamamlandı |
| Inverted Index | Tamamlandı |
| `time.perf_counter()` ölçümü | Tamamlandı |
| Rapor tablosu | Tamamlandı |
| Kişi 3 rapor ve sunum içeriği | Tamamlandı |
| Bonus · Ağırlıklı topluluk tespiti | Tamamlandı |
| Bonus · Üniversite sınırlarının incelenmesi | Tamamlandı |
| Grup düzeyi · 10 sorgulu menü ve birleşik sunum | Menü ve arayüz tamamlandı; birleşik sunum ayrıca ekipçe doğrulanmalı. |
| Grup düzeyi · Veri kapsamı ve ekip büyüklüğü kararı | Kısmen tamamlandı. Öğretim elemanı doğrulaması bekliyor. |

| Öncelik | Bulgu | Sonuç |
|---|---|---|
| Kritik | Güncel veri üzerinde yanlış graf veya sorgu sonucu saptanmadı. | Önceki yedi sayım bağımsız biçimde doğrulandı. |
| Yüksek | Aynı adlı akademisyen ve alan düz anahtarda birleşebiliyor. | İsteğe bağlı tür anahtarı ve regresyon testi eklendi. Kişi 2'nin varsayılanı için risk sürüyor. |
| Yüksek | Tekrarlı alan listesi indekste çiftleri fazla sayabiliyor. | Alanlar akademisyen başına tekilleştirildi, Brute Force ile eşitlik test edildi. |
| Kapatıldı | İlk geliştirmede Sorgu 4, 5, 8 menü ve arayüze bağlı değildi. | Entegrasyon tamamlandı; 11 Aralık denetiminde iki arayüzde doğrulandı. |
| Orta | Performans taslağında gerçek ölçüm, ölçek karşılaştırması ve aday ziyareti yoktu. | Dört koşullu ölçüm tablosu ve eşitlik kontrolü eklendi. |
| Orta | Kurum yazımı yanlış kurumlar arası aday üretebiliyor. | Ortak anahtar işlevi boşluk ve harf biçimini normalleştiriyor. Kurum eş adları kapsam dışı. |
| Orta | Topluluk girdisinin eklenme sırası ve bonus test kapsamı. | Sıralı girdi, izole düğüm ve tam üyelik kontrolleri eklendi. |
| Orta | Şartname §8 üç kişilik grup ister. Görev dağılımı dört rol içerir. | Ekip, öğretim elemanıyla uygunluğu doğrulamalı. |
| Düşük | BFS her komşuluk listesini gezmeden önce sıralıyordu. | Sıralama çıktı aşamasına alındı. |

| Değişen dosya | Gerekçe |
|---|---|
| `akademisyen_alan.py` | Çakışmasız kaynak anahtarlarını mevcut çağrı biçimini koruyarak sunar. |
| `akademisyen_benzerlik.py` | Tür anahtarlı girdiyi destekler, Jaccard ve BFS maliyetini azaltır, sorgu girişini ve kurum karşılaştırmasını düzenler. |
| `performans.py` | Tekrarlı alanları tekilleştirir, senaryoları ve ölçümleri karşılaştırılabilir hale getirir. |
| `topluluk.py` | Sıralı graf girdisi ve ortak kurum anahtarını kullanır. |
| `test_benzerlik.py` | Yapay örnekleri, gerçek veriyi ve NetworkX bonusunu doğrular. |
| `KISI3_RAPOR.md`, `KISI3_SUNUM.md` | Ölçülen sonuçları, ekip bağımlılıklarını, slaytları ve teknik yanıtları içerir. |

Bonus puanı grup genelindeki zorunlu işlerin çalışmasına bağlıdır. Grup tesliminde her üyenin kodu açıklayabilmesi ve veri toplama yönteminin birleştirilmiş raporda yer alması gerekir.

## 17. Kaynaklar ve yapay zekâ kullanım beyanı

- BTÜ, *Python Programlama Dönem Projesi – Akademik Uzmanlık Ağı*, 2026–2027, §§2–5 ve 8.
- Ekip içi *Python Dönem Projesi – Görev Dağılımı*, Kişi 1–4 sorumlulukları ve bağımlılık tablosu.
- [Noesis PR #3](https://github.com/Arif-kemal/Noesis/pull/3) ve [Kişi 2 PR #2](https://github.com/Arif-kemal/Noesis/pull/2).
- [11 Aralık test ve ölçüm sürümü](https://github.com/Arif-kemal/Noesis/commit/440706d0c8c0a537bf059fdb72ad56c2d799e78a).
- [Python 3.12 time.perf_counter belgesi](https://docs.python.org/3.12/library/time.html#time.perf_counter).
- [NetworkX ağırlıklı modülerlik algoritması](https://networkx.org/documentation/stable/reference/algorithms/generated/networkx.algorithms.community.modularity_max.greedy_modularity_communities.html).

### Yapay Zekâ Kullanım Beyanı

Projenin geliştirilmesi sırasında Jaccard benzerlik algoritmasının Python ile uygulanması, Brute Force ve Inverted Index yöntemlerinin karşılaştırılması ve NetworkX kütüphanesiyle topluluk tespiti gibi teknik konularda yapay zekâ desteğinden yararlanılmıştır. Ayrıca kodların geliştirilmesi, olası hataların belirlenmesi, test senaryolarının hazırlanması ve teknik sonuçların raporlanması süreçlerinde ChatGPT ve Codex araçları kullanılmıştır.
