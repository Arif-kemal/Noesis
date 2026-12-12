# Noesis – Akademisyen Benzerlik Grafı

**Kişi 3 – Proje raporu**

## 1. Amaç

Bu bölümün amacı, akademisyenlerin çalışma alanlarına göre birbirlerine ne kadar benzediklerini belirlemektir. Akademisyen–Alan grafından bir benzerlik grafı oluşturulur. Bu graf kullanılarak bağlantılı bileşenler, en benzer beş akademisyen ve farklı üniversitelerdeki olası işbirliği adayları bulunur. Ayrıca Brute Force ve Inverted Index yöntemleri karşılaştırılır. Ek çalışma olarak NetworkX ile topluluk tespiti yapılır.

## 2. Kullanılan veri seti

Projede ekip tarafından hazırlanan JSON ve CSV dosyaları kullanılmıştır. `veri_oku()` fonksiyonu profil ve yayın alanlarını birleştirir, tekrarları temizler ve bazı farklı yazımları ortak bir biçime dönüştürür. Örneğin ML, Machine Learning olarak değerlendirilir. High Performance Computing ve Time Series Analysis alanlarının tireli ve tiresiz yazımları da birleştirilir.

| Veri özelliği | Sayı |
|---|---:|
| Akademisyen | 202 |
| Üniversite | 43 |
| Ülke | 11 |
| Farklı çalışma alanı | 835 |
| Akademisyen–Alan bağlantısı | 1.639 |
| Olası akademisyen çifti | 20.301 |
| Pozitif benzerlikli çift | 2.681 |
| Üniversiteler arası pozitif çift | 2.599 |

JSON ve CSV dosyalarıyla 11 Aralık 2026 tarihinde yapılan kontrollerde aynı graf ve sorgu sonuçları elde edilmiştir. Benzerlik hesaplarında yalnızca çalışma alanları kullanılmıştır; yayın sayıları ve diğer kişisel kayıt alanları puana dahil edilmemiştir. Veri kayıtlarında resmi profil ve OpenAlex bağlantıları yer almaktadır. Kaynak bağlantılarının geçerliliği ve veri toplama izinleri kayıt bazında ayrıca doğrulanmamıştır.

## 3. Akademisyen benzerlik grafı

Benzerlik grafı, ortak `Graph` sınıfı kullanılarak oluşturulur. Her akademisyen bir düğümdür. İki akademisyenin en az bir ortak çalışma alanı varsa aralarında bir kenar oluşturulur. Kenarın ağırlığı Jaccard benzerlik skorudur.

Graf oluşturulurken önce bütün akademisyenler eklenir. Daha sonra her çalışma alanındaki akademisyen çiftleri bulunur ve ortak alan sayıları hesaplanır. Her çift için tek bir yönsüz, ağırlıklı kenar oluşturulur. Hiç ortak alanı olmayan akademisyenler de graf üzerinde kalır.

Kaynak grafta akademisyen ve çalışma alanı aynı adı taşıyabilir. Bu nedenle `tur_anahtarlari=True` seçeneğiyle düğümler tür ve ad bilgisi birlikte kullanılarak oluşturulur. Böylece iki farklı düğümün yanlışlıkla birleşmesi önlenir. Benzerlik grafında ise düğümler akademisyen adlarıyla gösterilir.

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

Sorgu sonucunda 2.681 pozitif çiftin 2.599'unun farklı üniversitelerde olduğu belirlendi. Bilinen ve farklı kurumlara sahip her çift bir kez döner. Kurum anahtarı Unicode NFC, boşluk birleştirme ve büyük/küçük harf düzenlemesi uygular. Sonuçlar önce azalan skorla, ardından iki ada göre sıralanır. Kurum adları gösterim için özgün veri kaydından alınabilir. Bu sonuçlar araştırma alanlarına dayalı önerilerdir. Aktif işbirliği durumunu doğrulamak ayrı inceleme gerektirir.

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

Aşağıdaki sonuçlar 11 Aralık 2026 tarihinde çalıştırılan testlere aittir.

| Çalıştırılan komut | Sonuç |
|---|---|
| `python -m unittest -v test_benzerlik` | 11 geçti, 0 hata, 0 atlama |
| `python -m unittest discover -v` | 34 geçti, 0 hata, 0 atlama |
| `python performans.py` | Dört senaryo, her biri yedi tekrar. Çıktılar eşit. |
| `python -m compileall -q .` | Başarılı |
| `python -m pip check` | Bağımlılık sorunu bulunmadı |

Genişleyen kapsam aynı ad çakışmasını, farklı boyutlu ve boş kümeleri, BFS bölümlemesini, sorgu eşitliklerini, boş ve hatalı adları, tekrarlı alanları, sabit tohumlu örnekleri, JSON/CSV eşitliğini ve bonusu içerir. Son denetimde düz ve tür anahtarlı kaynakların pozitif kenarları, her akademisyen için JSON/CSV Sorgu 5 sıralaması ve sıfır skorlu komşunun dışlanması da kontrol edildi. Farklı Python hash başlangıç değerleriyle yapılan kontrollerde bileşen üyeleri, sorgu sıralamaları ve topluluk üyelikleri aynı kalmıştır.

## 15. Ekip entegrasyonu ve sınırlılıklar

`entegrasyon.py` ile dört graf aynı veri setinden oluşturulur. Kişi 3'e ait Sorgu 4, 5 ve 8 hem komut satırı menüsünde hem grafik arayüzde kullanılmaktadır. Danışman önerisi için de ortak Jaccard fonksiyonundan yararlanılır.

Üniversite adlarında büyük-küçük harf ve boşluk farkları düzenlenmektedir. Ancak kurum kısaltmaları ve farklı dildeki kurum adları için ayrı bir eşleştirme sözlüğü bulunmamaktadır. Akademisyen kayıtları isim üzerinden tutulduğu için aynı isimli farklı kişileri ayırmak da ileride geliştirilebilecek bir konudur.

11 Aralık 2026 tarihli Windows ve Python 3.12.14 testlerinde üç sorgu hem menüde hem gerçek Tkinter penceresinde çalışmıştır. Bazı pencerelerin kapanışında Tkinter uyarısı görülmüş, ancak testler başarısız olmamıştır. Bu denetimde Linux ve Python 3.13 denenmemiştir. Daha sonraki ekip değişiklikleri için genel testlerin tekrar çalıştırılması gerekmektedir.

Proje şartnamesindeki grup büyüklüğü ve veri kapsamına ilişkin konular ekip tarafından öğretim elemanıyla ayrıca doğrulanmalıdır.

## 16. Sonuç

Akademisyenlerin çalışma alanlarına göre ağırlıklı bir benzerlik grafı oluşturulmuş ve üç zorunlu sorgu tamamlanmıştır. 202 akademisyenden oluşan graf üzerinde iki bağlantılı bileşen ve 2.599 üniversiteler arası olası işbirliği çifti bulunmuştur. Brute Force ve Inverted Index yöntemleri aynı sonuçları üretmiştir. Gerçek veri setinde ters indeks yöntemi, 11 Aralık ölçümünde yaklaşık 5,66 kat hızlanma sağlamıştır. Yoğun sentetik örnekte ise Brute Force daha hızlı çalışmıştır.

Bonus topluluk tespitinde yedi topluluk elde edilmiştir. Bunların altısı birden fazla üniversiteden akademisyen içermektedir. Bu sonuçlar, benzer çalışma alanlarının üniversite sınırlarının ötesinde de ilişkiler oluşturabildiğini göstermektedir.

| Dosya | Görevi |
|---|---|
| `akademisyen_benzerlik.py` | Benzerlik grafı, Jaccard, BFS ve Sorgu 4, 5, 8 |
| `performans.py` | Brute Force, Inverted Index ve süre ölçümü |
| `topluluk.py` | NetworkX ile bonus topluluk tespiti |
| `test_benzerlik.py` | Algoritma ve sonuçların doğruluk testleri |

## 17. Kaynaklar ve yapay zekâ kullanım beyanı

- BTÜ, *Python Programlama Dönem Projesi – Akademik Uzmanlık Ağı*, 2026–2027, §§2–5 ve 8.
- Ekip içi *Python Dönem Projesi – Görev Dağılımı*, Kişi 1–4 sorumlulukları ve bağımlılık tablosu.

- [Python 3.12 time.perf_counter belgesi](https://docs.python.org/3.12/library/time.html#time.perf_counter).
- [NetworkX ağırlıklı modülerlik algoritması](https://networkx.org/documentation/stable/reference/algorithms/generated/networkx.algorithms.community.modularity_max.greedy_modularity_communities.html).

### Yapay Zekâ Kullanım Beyanı

Projenin geliştirilmesi sırasında Jaccard benzerlik algoritmasının Python ile uygulanması, Brute Force ve Inverted Index yöntemlerinin karşılaştırılması ve NetworkX kütüphanesiyle topluluk tespiti gibi teknik konularda yapay zekâ desteğinden yararlanılmıştır. Ayrıca kodların geliştirilmesi, olası hataların belirlenmesi, test senaryolarının hazırlanması ve teknik sonuçların raporlanması süreçlerinde ChatGPT ve Codex araçları kullanılmıştır.
