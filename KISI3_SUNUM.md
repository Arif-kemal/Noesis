# Noesis | Kişi 3 sunum ve teknik soru hazırlığı 

## Slayt 1 — Problem ve veri

- Araştırma alanlarına göre akademisyen benzerliği ve kurumlar arası öneri.
- 202 akademisyen, 43 üniversite, 837 farklı alan.
- Kişi 1'in okuyucusu profil ve yayın etiketlerini birleştirir. JSON ve CSV aynı kayıtları üretir.

**Anlatım.** Akademisyen–Alan grafı “kim hangi alanda çalışıyor?” sorusunu cevaplar. Benzerlik grafı, bu bilgiyi akademisyen çiftlerine taşır.

## Slayt 2 — Grafı nasıl kurduk?

- Ortak `Graph` yönsüz komşuluk sözlüğü kullanır.
- Her alanın akademisyen komşularından ikili kombinasyonlar alıp ortak alan sayısını artırıyoruz.
- Her pozitif çift için tek Jaccard kenarı ekliyoruz. İzole akademisyen de grafın üyesi.
- Kaynakta `("akademisyen", ad)` ve `("alan", ad)` anahtarları ad çakışmasını önler.

**Anlatım.** İki kümenin her biri üç alan içeriyorsa ve iki alanları ortaksa, toplam dört farklı alan olur. Jaccard 2/4 = 0,50.

## Slayt 3 — Üç zorunlu sorgu

| Sorgu | Örnek çıktı |
|---|---|
| 4 · Bileşenler | 2 bileşen, en büyük bileşen 201 kişi |
| 5 · En benzer beş | Turgay Tugay Bilgin için ilk sırada İsmail Hakkı Toroslu, 0,40 |
| 8 · İşbirliği adayı | 2.592 kurumlar arası çift. Cem Ersoy ve Ertan Onur, 0,5833. |

**Anlatım.** BFS kuyruğuna eklediğimiz kişiyi hemen işaretleriz. Bir akademisyenin beşten az pozitif kenarı varsa liste daha kısa olur. Öneri skoru yalnızca alan benzerliğini ölçer.

## Slayt 4 — İki hesaplama yöntemi

- Brute Force bütün olası çiftleri karşılaştırır.
- Inverted Index alan → akademisyenler sözlüğünden pozitif aday üretir. Aynı çift her ortak alanda bir kez sayılır.
- Gerçek veride 20.301 olası çift, 2.674 benzersiz aday ve 3.686 indeks ziyareti vardı.
- Bir ısınma, yedi tekrar ve medyan. İndeks kurma süreye dahildir.

**Anlatım.** Ortak alan sayılarını biriktirdikten sonra iki yöntemle oluşan sözlüklerin bütün anahtarları ve skorları eşit olmalı.

## Slayt 5 — Ölçüm sonucu

Gerçek veride Brute Force 9,514 ms, ters indeks 1,954 ms sürdü. Ters indeks 4,87 kat hızlıydı. Yoğun sentetik örnekte 4.950 adayın her biri 20 kez ziyaret edildi ve Brute Force daha hızlı çıktı. Dört koşulun tablosu [teknik raporda](KISI3_RAPOR.md#12-performans-ölçümü).

## Slayt 6 — Bonus ve doğrulama

- Ağırlıklı modülerlik 64, 49, 33, 28, 22, 5 ve 1 üyeli topluluklar buldu.
- Yedi topluluğun altısı birden fazla üniversiteye yayılıyor.
- 11 test geçti. Dört veri koşulunda iki yöntemin çıktıları eşit. İki farklı `PYTHONHASHSEED` altında gerçek veri sıralamaları ve topluluk üyeliği eşleşti.
- Bonus için kullanılan NetworkX sürümü 3.6.1. Kurulum komutu `python -m pip install networkx==3.6.1`.
- Kişi 4 menü bağlantısı ekip entegrasyonuna bağlı. Kod, test ve rapor hazırlanırken Codex kullanıldı.

## Teknik sorular ve kısa cevaplar

**Jaccard tekrar eden etiketleri nasıl ele alır?** Kümeler her etiketi bir kez tutar. İndeks de akademisyen başına alanları tekilleştirir.

**İki boş küme neden sıfır?** Birleşimin büyüklüğü sıfır olduğu için formül doğrudan uygulanamaz. Bu projede boş alan bilgisi benzerlik kanıtı sağlamadığı için skor 0,0 kabul edilir.

**A ve B yer değiştirince sonuç neden aynı?** Kesişim ve birleşim değişmez. Yönsüz `Graph` ağırlığı her iki komşulukta eşit tutar.

**Akademisyen ve alan aynı adı taşırsa ne olur?** Düz metin anahtarında aynı düğüme denk gelebilirler. Kaynak grafı tür ve adı birlikte anahtarlayınca iki ayrı düğüm oluşur.

**Bağlantılı bileşen ile topluluk arasındaki fark nedir?** Bileşen bir yolla birbirine erişebilen düğümlerin tamamıdır. Ağırlıklı topluluk, aynı bileşen içindeki daha güçlü bağlantıları gruplayabilir.

**BFS bir döngüye girer mi?** Hayır. Düğüm kuyruğa eklenirken görülmüş sayılır ve tekrar kuyruğa alınmaz.

**Sorgu 5'te eşit puan ve bilinmeyen ad nasıl işlenir?** Eşit puanda ada göre sıra kurulur. Bilinmeyen ad için fonksiyon `ValueError` verir. Menünün bunu kullanıcıya mesaj olarak göstermesi gerekir.

**Sorgu 8 gerçekten ortak yayın gösterir mi?** Sorgunun ölçüsü ortak çalışma alanıdır. Ortak yayın veya işbirliği bilgisi için ek veri gerekir.

**İndeks ne zaman yavaşlayabilir?** Birçok akademisyen aynı popüler alanlara sahipse indeks birçok çifti tekrar sayar. Yoğun örnekte bu maliyet Brute Force'u geçti.

**Ölçümde dosya okuma niçin dışarıda?** İki yönteme aynı hazır girdi verilir. Böylece ölçülen fark benzerlik hesabından ve indeks kurmaktan gelir.

**Kişi 1 aynı kodu nasıl kullanır?** Normalize edilen kullanıcı ilgi alanları ile her akademisyenin alan kümesini `jaccard()` ile karşılaştırır. Varsa üniversite filtresini uygular ve skorları sıralar.

**Doğruluğu nasıl kontrol ettiniz?** Basit örneklerde beklenen skorları elle belirledik. Sabit tohumlu örneklerde ve gerçek veride Brute Force, ters indeks ve graf kenarlarının sonuçlarını karşılaştırdık. JSON ve CSV ayrıca eşit sonuç verdi.
