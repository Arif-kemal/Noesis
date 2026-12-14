# Noesis | Kişi 2 raporu

12 Aralık 2026 · Akademik Uzmanlık Ağı · Ortak sınıflar ve Akademisyen–Alan grafı

## 1. Görev kapsamı

Ekip işi dört graf üzerinden bölüştü; her üye kendi grafını kurulumundan sorgularına kadar üstlendi. Kişi 2'nin görevleri:

| Görev | Dosya |
|---|---|
| Ortak `Graph` sınıfı (dört grafın temeli) | `graph.py` |
| OOP model sınıfları: `Akademisyen`, `Universite` | `models.py` |
| Akademisyen–Alan grafı, Sorgu 1, 2 (BFS) ve 3 | `akademisyen_alan.py` |
| Genel görünüm çizimi | `akademisyen_alan_cizim.py` |
| Bonus: pyvis ile etkileşimli graf | `bonus_etkilesimli_graf.py` |

## 2. OOP modeli

- **`Akademisyen`**: ad, unvan, üniversite, bölüm, ülke, OpenAlex kimliği ve çalışma alanları. Alanlar küme (`set`) olarak tutulur; böylece aynı alan iki kez sayılmaz ve benzerlik hesabındaki kesişim/birleşim işlemleri kolaylaşır.
- **`Universite`**: üniversitenin adı, ülkesi ve oradaki `Akademisyen` nesneleri. `universiteleri_olustur()` hoca listesinden 43 üniversiteyi kurar.

Alanın adından başka bir özelliği olmadığı için ayrı bir sınıf yerine düz metin olarak tutuldu.

## 3. Ortak Graph sınıfı

Graf **komşuluk listesi** (sözlük içinde sözlük) olarak tutulur; her düğümün türü ayrıca saklanır:

```python
_adj = {"Ayşe": {"ML": 1, "CV": 1}, "ML": {"Ayşe": 1, "John": 1}, ...}
```

Sorguların çoğu "bu düğümün komşuları kim?" sorusuna dayandığı için bu yapı uygun: cevap tek adımda gelir. Graf ayrıca çok seyrek (1.037 düğüm, 1.639 kenar); komşuluk matrisi bir milyondan fazla hücrenin neredeyse tamamını boş bırakırdı.

Temel metotlar: `dugum_ekle`, `kenar_ekle`, `agirlik_artir` (ağırlıklı graflar için), `komsular`, `derece`, `dugumler(tur)`, `kenarlar` ve yalnızca çizim için `to_networkx`. Algoritmalar bu sınıf üzerinde saf Python ile yazıldı.

## 4. Akademisyen–Alan grafı

Graf **iki parçalıdır**: kenarlar yalnızca bir akademisyeni çalıştığı alana bağlar. Veri Kişi 1'in `veri_oku()` fonksiyonuyla okunur. Ekip kararı olarak bir hocanın alanları, profil alanları ile yayın alanlarının birleşimidir.

| Ölçü | Değer |
|---|---:|
| Akademisyen / alan düğümü | 202 / 835 |
| Kenar | 1.639 |
| Hoca başına alan (ortalama / en az / en çok) | 8,1 / 5 / 11 |
| Yalnızca tek hocanın çalıştığı alan | 593 (%71) |
| Bağlantılı bileşen | 2 |

İkinci bileşen, alanlarını başka hiçbir hocayla paylaşmayan tek bir hocadan oluşuyor.

`grafi_kur` isteğe bağlı `tur_anahtarlari` parametresiyle düğümleri `("alan", "Machine Learning")` biçiminde de kurabilir; sorgular iki biçimle de çalışır.

## 5. Sorgu 1: temel sorgular

| Fonksiyon | Soru | Yöntem |
|---|---|---|
| `alandaki_hocalar` | Bu alanda kimler çalışıyor? | Alan düğümünün komşuları |
| `hocanin_alanlari` | Bu hocanın alanları ne? | Hoca düğümünün komşuları |
| `universitedeki_hocalar` | Bu üniversitede kimler var? | `Universite` nesnesinin hoca listesi |

Kullanıcının yazdığı isim `ismi_coz` fonksiyonuyla verideki karşılığına çevrilir:

- **Yazım farkları yok sayılır:** büyük/küçük harf, Türkçe karakterler (ı, ş, ğ, ü, ö, ç), aksanlı harfler ve fazla boşluklar. "ismail hakki toroslu" ya da "haydar ozkan" girişi doğru hocayı bulur. Türkçe "İ" harfi `.lower()` ile yanlış küçültüldüğü için harfler önce bir çeviri tablosuyla İngilizce karşılıklarına çevrilir.
- **Kısmi isim kabul edilir:** girilen metni içeren tek bir kayıt varsa o seçilir. "bursa teknik" girişi Bursa Teknik Üniversitesi'ni bulur. Birden fazla kayıt eşleşirse tahmin yapılmaz, seçenekler önerilir.

Örnek: "Machine Learning" alanında 36 hoca, Bursa Teknik Üniversitesi'nde 6 hoca var.

## 6. Sorgu 2: en kısa bağlantı yolu (BFS)

`en_kisa_yol` iki hoca arasındaki en kısa yolu BFS ile bulur:

```
Haydar Özkan → Image Processing → Kubilay Demir
```

Graf ağırlıksız olduğu için BFS en kısa yolu garanti eder. Başlangıç hocası kuyruğa konur; her adımda kuyruğun başındaki düğümün görülmemiş komşuları kuyruğa eklenir ve "nereden gelindiği" `onceki` sözlüğüne yazılır. Hedefe ulaşınca yol bu notlar geriye takip edilerek kurulur. Karmaşıklık O(V + E); bir çift ortalama 0,17 ms sürüyor.

**Doğrulama:** 202 hocanın oluşturduğu 20.301 çiftin tamamında sonuçlar NetworkX'in en kısa yol uzunluklarıyla karşılaştırıldı; hiç fark çıkmadı.

| Yol uzunluğu (adım) | 2 | 4 | 6 | 8 | 10 | 12 |
|---|---:|---:|---:|---:|---:|---:|
| Çift sayısı | 2.681 | 10.544 | 6.343 | 502 | 29 | 1 |

20.301 çiftin 20.100'ü bağlantılı. Ortalama yol 4,47 adım, yani iki hoca arasında ortalama 1,2 ara hoca var.

## 7. Sorgu 3: merkezi düğümler (derece)

Hocanın derecesi çalıştığı alan sayısına, alanın derecesi o alandaki hoca sayısına eşittir. `en_cok_alanli_hocalar` ve `en_kalabalik_alanlar` düğümleri dereceye göre sıralar (eşitlikte isme göre).

| Sıra | En çok alanlı hocalar | Alan | En kalabalık alanlar | Hoca |
|---:|---|---:|---|---:|
| 1 | Cem Ersoy | 11 | Machine Learning | 36 |
| 2 | Gökhan Bilgin | 11 | Computer Vision | 19 |
| 3 | Mine Elif Karslıgil | 11 | Cloud Computing | 17 |

Ağ, az sayıda çok kalabalık alanın etrafında toplanmış çok sayıda uzmanlaşmış alandan oluşuyor: Machine Learning ikinci alanın neredeyse iki katı hocaya sahipken alanların %71'inde tek hoca çalışıyor.

## 8. Genel görünüm çizimi

`akademisyen_alan_cizim.py` ağın tamamını NetworkX (`spring_layout`) ve Matplotlib ile çizip `ciktilar/genel_gorunum.png` olarak kaydeder. Hocalar mavi, alanlar turuncu; düğüm boyutu dereceyle orantılı. Okunabilirlik için yalnızca en kalabalık 15 alanın ve en çok alanlı 3 hocanın adı yazılır.

Resimde ortada yoğun bir yapay zekâ kümesi (Machine Learning, Computer Vision, NLP), sol üstte dağıtık sistemler ve bulut bilişim, sağ üstte yazılım mühendisliği ve formal doğrulama kümeleri görülüyor.

## 9. Bonus: etkileşimli graf (pyvis)

`bonus_etkilesimli_graf.py` grafı tarayıcıda açılan bir HTML sayfası olarak kaydeder: yakınlaştırma, düğüm sürükleme ve fareyle üzerine gelince hoca bilgileri (unvan, üniversite, bölüm). Düğüm konumları NetworkX ile önceden hesaplandığı için sayfa hızlı açılır. `etkilesimli_ciz` fonksiyonu genel yazıldığı için projedeki diğer graflar da aynı şekilde çizilebilir.

## 10. Hata yönetimi ve testler

Bulunamayan bir isim girildiğinde sorgular `KayitBulunamadi` hatası fırlatır. Bu sınıf `ValueError`'dan türediği için menüdeki `except ValueError` blokları onu da yakalar; program çökmez. Hata mesajı doğrudan kullanıcıya gösterilebilir:

| Giriş | Mesaj |
|---|---|
| `Machin Lerning` (yazım hatası) | 'Machin Lerning' adında bir alan bulunamadı. Bunu mu demek istediniz: Machine Learning, Robust Machine Learning, Machine Learning Systems? |
| `teknik` (birden fazla eşleşme) | 'teknik' adında bir üniversite bulunamadı. Bunu mu demek istediniz: Bursa Teknik Üniversitesi, Gebze Teknik Üniversitesi, İstanbul Teknik Üniversitesi? |
| boş giriş ya da `None` | Lütfen bir akademisyen adı girin. |

Öneriler Python'un `difflib` modülüyle, girilen metne en çok benzeyen kayıtlar seçilerek üretilir. Betikler hangi klasörden çalıştırılırsa çalıştırılsın veri ve çıktı yollarını kendi konumlarına göre bulur.

`test_akademisyen_alan_turkce.py` dosyasında 28 test var:

- `Graph` sınıfı: yönsüz kenar, ağırlık artırma, olmayan düğüm, düğümün kendine bağlanmaması.
- Sonuçları elle hesaplanabilen 4 hocalık örnek veriyle Sorgu 1-3; bağlantısız iki hoca (boş yol) ve hocanın kendisine olan yol dahil.
- Arama: Türkçe karaktersiz yazım, kısmi isim, yazım hatasında öneri, boş ve `None` giriş.
- Gerçek veriyle sorgular ve betiğin başka bir klasörden çalıştırılması.

## 11. Sınırlılıklar

- Kişi 1'in veri düzeltmesiyle "High Performance Computing" / "High-Performance Computing" ve "Time Series Analysis" / "Time-Series Analysis" artık tek alan sayılıyor. "Performance Modeling" / "Performance Modelling" gibi başka yazım farkları hâlâ ayrı alan olarak kalıyor.
- Genel görünüm çiziminin ortasındaki yoğun bölgede bazı etiketler birbirine yakın düşüyor; ayrıntı için etkileşimli sayfa kullanılabilir.

## 12. Ekip entegrasyonu

`graph.py` ve `models.py` diğer graflar bunlara bağlı olduğu için ilk gönderildi. Akademisyen–Alan grafı Kişi 3'ün benzerlik grafının kaynağıdır. Sorgu fonksiyonları sonucu döndürecek, ekrana yazmayacak şekilde tasarlandı; Kişi 4 bunları `entegrasyon.py` üzerinden menüye ve arayüze bağladı.

## 13. Kaynaklar

**Kaynaklar:** Python belgeleri (`collections.deque`, `dataclasses`, `difflib`, `unicodedata`); NetworkX, Matplotlib ve pyvis belgeleri; proje şartnamesi ve ekip görev dağılımı belgesi.

## Yapay Zekâ Kullanım Beyanı

Projenin geliştirilmesi sırasında graf yapısının oluşturulması, Akademisyen–Alan grafının modellenmesi ve BFS tabanlı sorguların geliştirilmesi gibi konularda yapay zekâ desteğinden yararlanılmıştır. Ayrıca Graph ve OOP sınıflarının düzenlenmesi, kod hatalarının giderilmesi, ekip çalışmalarının entegrasyonu ve test süreçlerinde Claude kullanılmıştır. Kodların anlaşılması, düzenlenmesi ve sonuçların doğrulanması aşamalarında da yapay zekâdan destek alınmıştır.

