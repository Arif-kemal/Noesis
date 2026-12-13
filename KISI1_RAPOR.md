# Noesis | Kişi 1 raporu

**Arif Kemal Şeremet** · Python Programlama · Akademik Uzmanlık Ağı

> **Taslak** — Veri toplama, Alan–Alan grafı ve danışman önerisi. Gelişmiş öneri sonuçları ve 180 testin sonucu yerel `kisi1-gelismis-danisman` dalındaki çalışmaya aittir.

## 1. Giriş

Bursa Teknik Üniversitesinde makine öğrenmesi üzerine bir proje yapmak istediğimizi düşünelim. İlk olarak bölümde bu alanda çalışan hocaları ararız. Peki bir hocanın sayfasında yalnızca “Deep Learning” yazıyorsa onu da listemizde görmemiz gerekir mi? Noesis’te danışman ararken karşılaştığımız sorulardan biri buydu.

Önce akademisyenlerin profil ve yayın bilgilerini topladık. Sonra iki alanın kaç akademisyende birlikte geçtiğini hesapladık. Son aşamada ise öğrencinin yazdığı alanlarla akademisyenin alanlarını karşılaştırdık. Bu raporda Kişi 1 olarak üstlendiğim bu işlemleri ve 10. sorguyu anlatıyorum.

## 2. Yöntemler

### 2.1. Akademisyenleri nasıl seçtik?

Türkiye’de ulaşabileceğimiz hocaları ve başka ülkelerde benzer konularda çalışan araştırmacıları aynı veri kümesinde görmek istedik. Bu yüzden üniversiteleri ülke ülke ele aldık. Bilgisayar bilimi ve bilgisayar mühendisliği ağırlıklı bölümlerden, çoğunlukla deneyimli öğretim üyelerini küçük gruplar hâlinde inceledik. Her üniversiteden eşit sayıda kişi seçmedik.

İlk örneğimiz BTÜ’den Turgay Tugay Bilgin oldu. Üniversitenin resmî sayfasından adını, unvanını, bölümünü ve çalışma alanlarını aldık. OpenAlex’te adıyla arama yaptık. Kurum ve varsa ORCID bilgilerini karşılaştırdıktan sonra yayın sorgularında yazara ait A5065952441 kimliğini kullandık. Böylece adaşların yayınlarını karıştırma riskini azalttık. [1–3]

| Ölçüt | Sonuç |
| --- | --- |
| Kapsam | 11 ülke, 43 üniversite, 202 akademisyen |
| Türkiye’deki örneklem | 8 üniversite, 45 akademisyen |
| İstenen en az üniversite sayısı | 30 üniversite. Bu sınırı 13 üniversite aştık. |
| Kaynak takibi | 202 kayıtta da resmî profil ve OpenAlex bağlantısı var. |

Ek A’da üniversitelerin tamamını ve her birinden kaç akademisyen aldığımızı verdik. Örneğin BTÜ’den 6, Stanford’dan 2 kişiyi inceledik. Bu nedenle bir üniversitenin sonuçlarda az görünmesi o üniversitenin bütün kadrosu hakkında bir yargıya varmamız için yeterli olmaz.

### 2.2. İlk veri kümesi ve sonradan eklediğimiz toplama kodu

Örneğin Stanford’daki Jure Leskovec için profil alanlarından Graph Neural Networks ve Social Network Analysis etiketlerini, Politecnico di Milano’daki Maristella Matera için Human-Computer Interaction ve Model-Driven Web Engineering etiketlerini aldık. Yayın konularını ayrı listede tuttuk. Kaynak eşleştirmelerini Ek A’da gösterdik.

İlk 202 kaydı hazırlarken resmî profilleri ve OpenAlex sonuçlarını gruplar hâlinde kontrol ettik. İlk araştırmadaki bütün ara betikler ve ham yanıtlar elimizde kalmadı. Daha sonra aynı kaynaklardan yeni kayıt ekleyebilmek ve var olan kayıtları kontrol edebilmek için menüye 13. seçeneği ekledik. Bu seçeneğin nasıl çalıştığını aşağıda BTÜ üzerinden gösterdik.

### 2.3. Bir profilin okunması ve yayın hesabı

BTÜ örneğinde sayfaya ulaşabildiğimiz hâlde ilk denemede çalışma alanları boş geldi. Kod, adı h1 başlığında ve alanları liste içinde arıyordu. Sayfanın HTML kodunu inceleyince adın h2, bölümün h3 içinde olduğunu gördük. Her çalışma alanı da ayrı bir paragrafta tutuluyordu.

Bu nedenle veri_kaynaklari.py içinde requests ile aldığımız sayfayı BeautifulSoup ile ayrıştırdık. Başlığı main h2.after-effect ile bulduk. Çalışma Alanları başlığından sonraki kartların .about-box p öğelerini tek tek okuduk. Üniversite ve ülkeyi BTÜ’nün resmî alan adından belirledik. Altı BTÜ profilini bu şekilde okuyabildik. Başka sitelerde eksik kalan değerleri kullanıcıya gösteriyoruz. [2, 4]

```text
profil_oku(adres)
    sayfa=adresin HTML içeriğini al
    başlık, bölüm ve çalışma alanlarını ayıkla
    alanların doğrulanmış İngilizce karşılıklarını bul
    eksik bilgileri kullanıcıya göster ve onay bekle
```

### 2.4. OpenAlex üzerinden yıllık makale sayısı

Bir yazarın bütün eserlerini tek tek kaydetmek yerine works sorgusunda yazar kimliğini, 2021–2025 yıllarını ve article türünü seçtik. Yıllara göre gruplama yapınca her yıl için bir sayı elde ettik. Yayın alanlarını incelerken de birincil konuların sıklıklarından yararlandık. Konu etiketlerini kaydetmeden önce kullanıcıya inceleme olanağı verdik. [3]

```text
filtre=authorships.author.id:A5065952441,type:article,publication_year:2021-2025
group_by=publication_year
```

| Turgay Tugay Bilgin | 2021 | 2022 | 2023 | 2024 | 2025 | Toplam | Ort. |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Kayıtlı veri | 6 | 2 | 6 | 14 | 16 | 44 | 8,8 |
| Canlı kontrol | 6 | 2 | 6 | 11 | 11 | 36 | 7,2 |

Kayıtlı değerlerle (6+2+6+14+16)/5=8,8 bulduk. Canlı sorguda aynı filtrelerle 36/5=7,2 çıktı. Farkın 3’ü 2024, 5’i 2025 yılına ait. Eski yanıttaki yayın kimliklerini saklamadığımız için hangi sekiz kaydın bu farkı oluşturduğunu belirleyemedik. Bu yüzden mevcut veriyi otomatik olarak değiştirmedik. İlerideki puan hesaplarında kayıtlı 8,8 değerini kullandık.

### 2.5. Yeni kaydın dosyalara yazılması

13\. seçenekle yeni bir akademisyen ekleyebiliyor, kayıtlı bilgileri kontrol edebiliyor veya yalnızca yayın bilgilerini güncelleyebiliyoruz. Kullanıcı onayından sonra JSON ve CSV için geçici dosyalar hazırlıyoruz. İki dosyayı tekrar okuyup aynı kayıtları verdiğini kontrol ediyoruz. Yazma sırasında hata olursa önceki duruma dönebilmek için yedek tutuyoruz.

Kayıt tamamlanınca dört grafı yeniden kuruyoruz. Geçici dosyalarla yaptığımız denemede 203. kişiyi ekledik ve uygulamayı kapatmadan bulabildik. Asıl veri dosyalarında 202 kayıt kaldı.

### 2.6. JSON ve CSV dosyalarının okunması

JSON dosyasında akademisyenin adını sözlüğün anahtarı, o kişiye ait bilgileri de sözlüğün değeri olarak tuttuk. CSV’de ise her akademisyen için bir satır kullandık. Birden fazla alanı aynı hücrede koruyabilmek için listeyi JSON dizisi biçiminde yazdık. veri_oku() ile iki dosyayı okuduğumuzda aynı Python sözlüğünü elde ettik.

Profilde yazan alanlarla yayınlardan çıkardığımız alanları ayrı listelerde sakladık. Grafı kurarken ikisini bir kümede birleştirdik. Bilgin’in profilinde 4, yayınlarında 4 etiket var. Machine Learning her ikisinde de geçtiğinden toplam 4+4−1=7 farklı alan elde ettik.

### 2.7. Aynı alanın farklı yazımlarını nasıl ele aldık?

İki kişi aynı konuda çalışsa bile biri “ML”, diğeri “Machine Learning” yazmış olabilir. Adları doğrudan karşılaştırırsak bu kişiler arasında ortak alan bulamayız. Önce baştaki ve sondaki boşlukları temizledik. Büyük ve küçük harfleri karşılaştırmak için casefold() kullandık. Ardından eş ad tablosuna baktık.

| Karşılaştığımız yazım | Kullandığımız alan adı |
| --- | --- |
| ML | Machine Learning |
| High-Performance Computing | High Performance Computing |
| Topic Modelling | Topic Modeling |
| Performance Modelling | Performance Modeling |
| Data Visualisation | Data Visualization |
| Human-Computer Interaction | Human–Computer Interaction |

Tablodaki son dört yazım çiftini birleştirince alan sayısı 835’ten 831’e, farklı kenar sayısı 5.203’ten 5.200’e düştü. Machine Learning ile Deep Learning ise iki ayrı alan olarak kaldı. Bunların ilişkisini hiyerarşide gösterdik.

### 2.8. Hatalı ve eksik kayıtların raporlanması

Bir yılda hiç makale bulunmadığında 0, sayı bilinmediğinde None kullandık. Eksik unvan için uyarı verdik. Sayısal bir alanın negatif olması gibi hatalarda ilgili kaydı ayırdık. CSV’de satır numarasını, JSON’da kayıt sırasını ve varsa akademisyenin adını bildirdik.

```text
Örnek deneme verisi
Hata    JSON kaydı 2 (Bora)   üniversite metin olmalı
Uyarı   JSON kaydı 3 (Cem)    unvan eksik
3 kayıttan 2 tanesiyle devam edildi
```

Reddedilen kayıt olduğunda 13. seçeneği kapatıyoruz. Böylece yukarıdaki örnekte okunan iki kişi, asıl dosyadaki üç kişinin üzerine yazılmıyor. JSON’un yapısı bozuksa veya geçerli kayıt kalmazsa yüklemeyi durduruyoruz.

### 2.9. Alan–Alan grafının oluşturulması

“Makine öğrenmesi çalışan hocalar başka hangi alanlarda çalışıyor?” sorusunu cevaplamak için her araştırma alanını bir düğüm olarak aldık. Aynı akademisyende iki alan birlikte geçiyorsa aralarındaki kenarın ağırlığını bir artırdık. Alanların sırası sonucu değiştirmediği için grafı yönsüz kurduk.

**Sözde kod**

```text
alan_grafi_kur(akademisyenler)
    graf=boş graf
    her akademisyen için
        alanlar=akademisyenin tekrarsız alan kümesi
        her alan için
            graf.dugum_ekle(alan)
        her farklı ve sırasız (a,b) alan çifti için
            graf.agirlik_artir(a,b)
    grafı döndür
```

Bir hocanın yalnızca A, B ve C alanlarında çalıştığını düşünelim. Bu hocadan (A,B), (A,C) ve (B,C) çiftlerini elde ederiz. İkinci hoca yalnızca A ve B çalışıyorsa (A,B) kenarının ağırlığı 2 olur. Üçüncü hoca sadece D alanında çalışıyorsa yeni kenar oluşmaz. D düğümünü kaybetmemek için önce düğümleri ekliyoruz.

```mermaid
graph LR
    A[Data Mining] ---|9| B[Machine Learning]
    B ---|9| C[Computer Vision]
    A ---|2| C
```

*Şekil 1. Gerçek veriden seçilen üç alan ve her ikisinde çalışan akademisyen sayıları.*

### 2.10. Kenar ağırlığının doğruluğu ve işlem sayısı

İlk başta hiçbir akademisyen işlenmediğinden her çiftin sayısı sıfırdır. İlk i akademisyenden sonra (A,B) ağırlığının bu iki alanı birlikte çalışan kişi sayısına eşit olduğunu kabul edelim. Sıradaki kişinin kümesinde A ve B birlikte varsa combinations(alanlar,2) bu çifti tam bir kez verir. İkisinden biri yoksa hiç vermez. Ağırlık her iki durumda da doğru kalır. Son kişiyi işlediğimizde bu sonuç bütün çiftler için geçerlidir.

k farklı alandan ilkini k, ikincisini k−1 şekilde seçebiliriz. (A,B) ile (B,A) aynı kenar olduğu için ikiye böleriz. Bilgin’in 7 alanından 7×6/2=21 çift gelir.

**Toplam ağırlık = Σ kᵢ(kᵢ−1)/2 = 5.990**

202 kişinin alan sayılarından 5.990 çift hesapladık. Grafın farklı kenarlarını bir kez gezip ağırlıklarını topladığımızda da 5.990 bulduk. Tekrar eden çiftler aynı kenara eklendiğinden 5.200 farklı kenarımız var.

Sözlük işlemlerini ortalama sabit zamanlı alırsak grafı kurmanın maliyeti O(Σ(kᵢ+kᵢ²)), komşuluk sözlüklerinin alan maliyeti O(V+E) olur. V farklı alan, E farklı kenar sayısıdır.

### 2.11. Alanlar arasında üst ve alt ilişkisi

Machine Learning ve Data Mining alanlarının 9 akademisyende birlikte geçtiğini biliyoruz. Buradan birinin diğerinin alt alanı olduğu sonucunu çıkaramayız. Bu yüzden uzmanlaşma ilişkilerini alan_hiyerarsisi.json dosyasında ayrıca tuttuk. Okun yönünü genel alandan daha özel alana doğru seçtik.

```mermaid
graph LR
    A[Artificial Intelligence] --> B[Machine Learning]
    B --> C[Deep Learning]
    B --> D[Reinforcement Learning]
    C --> E[Deep Reinforcement Learning]
    D --> E
```

*Şekil 2. Deep Reinforcement Learning alanına iki ayrı üst alandan ulaşılabiliyor.*

Şekilde Machine Learning’den Deep Reinforcement Learning’e iki farklı yoldan gidebiliyoruz. Bir alanın birden fazla üst alanı olabildiği için yönlü çevrimsiz graf (DAG) kullandık. Alt alanları bulmak için ok yönünde, üst alanları bulmak için ters yönde ilerledik. İki yönü tek aramada karıştırmadık.

### 2.12. BFS neden en yakın alanı bulur?

```text
uzakliklari_bul(baslangic,komsuluk)
    kuyruk=[(baslangic,0)]
    ziyaret={baslangic}
    kuyruk boş olmadığı sürece
        alan,d=kuyruğun başından çıkar
        alanın uzaklığını d olarak kaydet
        alanın ziyaret edilmemiş her komşusu için
            komşuyu ziyaret kümesine ekle
            kuyruğun sonuna (komşu,d+1) ekle
```

Her ok bir adım sayılıyor. Önce başlangıç alanını, sonra bir adımda ulaşabildiğimiz alanları, ardından iki adımdakileri geziyoruz. Kuyruğa ilk giren ilk çıktığı için d uzaklığındaki bir alanı işlerken daha kısa uzaklıktakileri zaten işlemiş oluruz.

Bir alana ilk kez 3 adımda ulaştığımızı, oysa 2 adımlık bir yol olduğunu varsayalım. Bu kısa yolun ilk adımındaki düğümü daha önce kuyruktan çıkarmış olmamız gerekir. O zaman hedefi de 2 adımda bulurduk. Bu çelişki ilk bulduğumuz uzaklığın en kısa olduğunu gösterir.

### 2.13. Döngü kontrolü ve maliyet

Kahn algoritmasında önce üst alanı kalmayan düğümleri kuyruğa aldık. Birini çıkardığımızda alt alanlarının kalan üst alan sayısını bir azalttık. Döngü olsaydı döngüdeki her düğümün en az bir üst alanı kalırdı. Tersine, işlem sonunda düğüm kalırsa kalan üst alanları izleyerek sonlu sayıda düğüm içinde birine tekrar ulaşırız. Bu da döngü bulunduğunu gösterir.

835 düğümün tamamını işleyebildik. En uzun yol 4 kenar çıktı. Hem tek yönlü BFS hem de Kahn kontrolü her düğümü en fazla bir kez işleyip her bağlantıyı en fazla bir kez incelediği için O(V+E) zamanda çalışır.

### 2.14. Danışman önerisi ve Jaccard benzerliği

10\. sorguda kullanıcıdan ilgi alanlarını ve isterse bir üniversite adı alıyoruz. Üniversite boşsa bütün akademisyenleri inceliyoruz. “Bursa Teknik Universitesi” yazıldığında Türkçe karakter farkını gideriyoruz. “Teknik” gibi birden fazla kurumu karşılayan girişlerde olası üniversiteleri gösteriyor ve öneri sorgusunu durduruyoruz.

Öğrencinin seçtiği alanlara S, akademisyenin alanlarına A diyelim. Klasik yöntemde her ikisinde bulunan alan sayısını, iki kümedeki farklı alan sayısına bölüyoruz.

**J = |S ∩ A| / |S ∪ A|**

Sadece Machine Learning seçtiğimizde Erdem Yavuz’un 5 alanından 1’i, Turgay Tugay Bilgin’in 7 alanından 1’i eşleşiyor. Aradığımız tek alanı ikisi de karşıladığı hâlde puanları 1/5=0,2000 ve 1/7=0,1429 çıkıyor. Gelişmiş yöntemde öğrencinin isteklerinin ne kadarını karşıladıklarını ayrıca hesapladık.

### 2.15. Hiyerarşi ve alan sıklığıyla eşleşme

Her istek için akademisyenin en yakın eşleşmesini aldık. Örneğin Machine Learning ararken Deep Learning bulursak 0,75 puan veriyoruz. Deep Learning ararken yalnızca Machine Learning bulursak puan 0,40 oluyor. Çünkü genel bir alanda çalışmak, o alanın bütün alt dallarında çalışıldığı anlamına gelmiyor.

| Adayın alanının konumu | 0 adım | 1 adım | 2 adım | 3 adım | 4 adım |
| --- | --- | --- | --- | --- | --- |
| Aynı alan veya alt alan | 1,00 | 0,75 | 0,50 | 0,30 | 0,15 |
| Aynı alan veya üst alan | 1,00 | 0,40 | 0,20 | 0 | 0 |

İki alan yalnızca aynı üst alanı paylaşıyorsa eşleşme vermedik. Bir istek için hem doğrudan eşleşme hem birkaç alt alan varsa bunları toplamadık. En yüksek değeri seçerek aynı isteğin birden çok kez puan getirmesini önledik.

Bu ayrımı Algorithms aramasında görebiliriz. Bu etiket doğrudan hiçbir akademisyende yok. Alt alanlara indiğimizde Graph Algorithms ve Parallel Algorithms gibi etiketlerle toplam 36 farklı kişiye ulaşıyoruz. Birden fazla alt alanda çalışan kişiyi bu sayıya yalnızca bir kez ekledik.

Daha az kişide geçen bir etikete daha fazla ağırlık vermek için ters belge sıklığını (IDF) alanlara uyarladık. N tüm akademisyenlerin sayısı, nᵢ ise i alanını doğrudan taşıyanların sayısıdır. mᵢ o isteğin en iyi eşleşmesidir.

**wᵢ = 1 + ln((N+1)/(nᵢ+1))          K = Σ(wᵢ × mᵢ) / Σwᵢ**

Machine Learning 36 kişide, Deep Learning 7 kişide geçiyor. Ağırlıkları sırasıyla 1+ln(203/37)=2,702 ve 1+ln(203/8)=4,234 oluyor. Yalnız bu iki alan istenirse, ikincisinin karşılanması K üzerinde daha fazla etkili olur. Tek alan istendiğinde ise ağırlık pay ve paydada sadeleşir.

### 2.16. Yayın ortalaması ve son puan

Bir akademisyenin geçerli yıllık makale ortalamasına x, üniversite filtresinden önce tüm veri kümesindeki en yüksek geçerli ortalamaya M diyelim. Büyük yayın sayılarının farkını azaltmak için logaritma kullandık. Sıfır yayın için de işlem yapabilmek amacıyla logaritmanın içine 1 ekledik. Kayıtlarımızda M = 33,2 idi.

**M > 0 ise P = ln(1+x) / ln(1+M). M = 0 ise P = 0.**

**Gelişmiş puan = 70K + 10J + 20P**

Öğrencinin istediği konuları öncelikli tuttuğumuz için K’ya 70 puan ayırdık. Diğer 30 puanın 10’unu Jaccard’dan, 20’sini yayın ortalamasından aldık. Bu ağırlıkları proje için biz seçtik. Akademisyenlerin genel yayın sayısı, seçilen alanda kaç yayın yaptıklarını göstermiyor.

Ortalama eksik, geçersiz veya beş yılın sayıları da mevcutken bu sayılarla uyumsuzsa puanı (70K+10J)/0,80 olarak hesaplıyoruz. Yıl sayıları eksikse mevcut geçerli ortalamayı kullanıyoruz. Geçerli ortalama sıfırsa P=0 kalıyor. Hiçbir alanla eşleşmeyen kişi yayın sayısı ne olursa olsun listeye girmiyor.

### 2.17. Puan neden 100’ü geçmez?

Her eşleşme 0 ile 1 arasında ve IDF ağırlıkları pozitif. Bu nedenle Σ(wᵢ×mᵢ) en fazla Σwᵢ olabilir. Buradan 0≤K≤1 elde edilir. Kesişim birleşimin bir alt kümesi olduğundan J de en fazla 1’dir. Logaritma artan bir fonksiyon ve x en fazla M olduğundan P de 1’i geçmez.

**0 ≤ 70K + 10J + 20P ≤ 70 + 10 + 20 = 100**

Yayın bilgisi kullanılamadığında kalan iki terimin üst sınırı 80’dir. 80/0,80=100 olduğundan aynı sınır bu durumda da korunur.

### 2.18. Gelişmiş sıralamanın sözde kodu

```text
istekleri tekilleştir ve tüm veri üzerinden alan sıklıklarını bul
her istek için üst ve alt uzaklıkları ayrı birer BFS ile hesapla
üniversite filtresine uyan her akademisyen için
    her istek için en yüksek eşleşmeyi bul
    K=ağırlıklı karşılama oranı
    eğer K=0 ise sıradaki akademisyene geç
    J=klasik Jaccard puanı
    yayın verisi geçerliyse puan=70K+10J+20P
    değilse puan=(70K+10J)/0,80
    adayı sonuçlara ekle
puanı yüksek olandan başlayarak en fazla 10 kişiyi göster
```

q farklı istek için uzaklıkları bir kez hazırlamanın maliyeti O(q(V+E)) olur. Böylece her akademisyene geçtiğimizde aynı grafı yeniden dolaşmayız.

## 3. Bulgular

### 3.1. Bursa Teknik Üniversitesinde aynı aramayı iki kez yaptık

İlgi alanına Machine Learning, üniversiteye Bursa Teknik Üniversitesi yazdık. Klasik yöntemde doğrudan eşleşen 4 kişi çıktı. Gelişmiş yöntemde Deep Learning ve Reinforcement Learning üzerinden iki kişi daha listeye girdi. Aşağıdaki tabloda satırları gelişmiş puana göre sıraladık.

| Akademisyen | Eşleşen alan | Klasik J | Gelişmiş puan |
| --- | --- | --- | --- |
| Turgay Tugay Bilgin | Machine Learning | 0,1429 | 84,35 |
| Erdem Yavuz | Machine Learning | 0,2000 | 76,46 |
| Ergün Gümüş | Machine Learning | 0,1250 | 73,16 |
| Haydar Özkan | Machine Learning | 0,1111 | 72,14 |
| Mustafa Özgür Cingiz | Deep Learning | Listede yok | 58,72 |
| Kubilay Demir | Reinforcement Learning | Listede yok | 57,46 |

İlk iki kişinin sırasının neden değiştiğini elle kontrol edebiliriz. Tek ilgi alanı doğrudan eşleştiği için her ikisinde de K=1. Bilgin’in yıllık ortalaması 8,8, Yavuz’un ise 1,2 idi.

```text
Bilgin   70×1 + 10×(1/7) + 20×ln(9,8)/ln(34,2) = 84,35
Yavuz    70×1 + 10×(1/5) + 20×ln(2,2)/ln(34,2) = 76,46
```

Bu örnekte sıralamayı değiştiren yayın bileşenidir. Hiyerarşinin etkisini ise son iki satırda görüyoruz. Örneğin Cingiz’in tam eşleşmesi yok, J=0. Bir adım uzaklıktaki Deep Learning sayesinde K=0,75 oluyor. Yıllık ortalaması 2 olduğundan 70×0,75+20×ln(3)/ln(34,2)=58,72 buluyoruz.

### 3.2. Üniversite filtresini kaldırınca ne değişti?

| İstenen alanlar | Klasikte ilk kişi (0–1) | Gelişmişte ilk kişi (0–100) |
| --- | --- | --- |
| Machine Learning | Erdem Yavuz · 0,2000 | Enhong Chen · 91,11 |
| Artificial Intelligence | Mehmet Ali Sarıkaya · 0,1429 | Jie Tang · 84,79 |
| Graph Algorithms | Didem Gözüpek Kocaman · 0,1667 | Erik Demaine · 84,83 |
| Machine Learning, Deep Learning, Computer Vision | Yakup Genç · 0,3333 | Yakup Genç · 81,46 |

Son sorguda ilk sıradaki kişi değişmedi. Yakup Genç üç alanı da taşıdığı için K=1 çıktı. Yizhou Wang için Machine Learning isteği Deep Learning üzerinden 0,75 puan aldı. Diğer iki alan doğrudan eşleşti. Böylece K=(2,702×0,75+4,234+3,317)/(2,702+4,234+3,317)≈0,9341 oldu. Wang 79,52 puanla ikinci sırada yer aldı.

İki yöntemin ölçekleri farklı. Bu yüzden sonuçları karşılaştırırken ilk sıradaki kişinin ve listeye girebilen adayların nasıl değiştiğine baktık.

### 3.3. Doğrulama ve sınırlılıklar

JSON ve CSV dosyalarını ayrı ayrı okuyup oluşan sözlükleri karşılaştırdık. İki biçimden de aynı 202 kaydı aldık. Akademisyenlerin tekrarsız alan sayılarını topladığımızda 1.639 akademisyen–alan eşleşmesi elde ettik. Aşağıdaki iki grafın düğüm sayılarının farklı olmasının nedeni, hiyerarşiye eklediğimiz dört üst alandır.

| Yapı | Düğüm | Kenar | Kenarın anlamı |
| --- | --- | --- | --- |
| Alan–Alan grafı | 831 | 5.200 | İki alanı birlikte çalışan kişi sayısı |
| Alan hiyerarşisi | 835 | 448 | Doğrudan üst alandan alt alana giden ok |

Algorithms, Control Theory, Mathematical Optimization ve Wireless Networks alanlarını gruplama amacıyla ekledik. Özgün 831 alanın 457’si en az bir ilişkiye sahip. 374 alan için bağlantı kurmadık. 202 kişiden 201’inin en az bir alanı hiyerarşide bağlantılıydı. Bu oran, her akademisyenin bütün alanlarını sınıflandırdığımız anlamına gelmiyor.

Yerel çalışmada önceki 162 test ile gelişmiş öneri için yazılan 18 test geçti. Hiyerarşinin döngüsüz olması programla denetlendi. Her üst–alt ilişkisinin akademik açıdan uygunluğunu ise yalnızca bir yazılım testiyle kanıtlayamayız. [1, 5]

## 4. Sonuç

Başlangıçta sorduğumuz soruya BTÜ örneği üzerinden cevap verebildik. Bir öğrenci genel bir konu aradığında, o konunun alt alanını çalışan bir hocayı da gösterebiliyoruz. Tam eşleşme isteyen kullanıcı klasik yöntemi seçebiliyor. Hangi yöntemin daha iyi danışman seçtiğine karar vermek için ise öğrenci veya uzman değerlendirmesine ihtiyacımız var.

### 4.1. Görev dağılımı ve yapay zekâ kullanımı

Kişi 1 olarak veri toplama, doğrulama, alan adlarını düzenleme, Alan–Alan grafı, danışman önerisi ve hiyerarşi üzerinde çalıştım. Ortak Graph sınıfını, Jaccard fonksiyonunu ve ekip arayüzünü kullandım. Diğer üç grafın ve ekip performans deneylerinin ayrıntıları ilgili ekip bölümlerine aittir.

Akademisyen ve kaynak araştırmasında, algoritma seçeneklerini tartışırken ve bu raporun metnini hazırlarken ChatGPT’den yararlandım. Codex’i Python kodunu yazma ve düzenleme, test üretme ve çalıştırma, profil okuma hatasını giderme ve Git işlemlerinde kullandım. BTÜ örneğini menüden denedim. Rapor hazırlanırken graf sayıları ve örnek öneri puanları Python ile tekrar hesaplandı.

## 5. Kaynakça

[1] Noesis, PR #19 ve önceki veri modülleri. [https://github.com/Arif-kemal/Noesis/pull/19](https://github.com/Arif-kemal/Noesis/pull/19)

[2] BTÜ, Prof. Dr. Turgay Tugay Bilgin. [https://sayfam.btu.edu.tr/turgay.bilgin](https://sayfam.btu.edu.tr/turgay.bilgin)

[3] OpenAlex. [https://openalex.org/A5065952441](https://openalex.org/A5065952441)  •  [https://help.openalex.org/api/](https://help.openalex.org/api/)

[4] Beautiful Soup, HTML ayrıştırma. [https://beautiful-soup-4.readthedocs.io/en/latest/](https://beautiful-soup-4.readthedocs.io/en/latest/)

[5] ACM Computing Classification System, 2012. [https://www.acm.org/publications/class-2012](https://www.acm.org/publications/class-2012)

## Ek A. Veri topladığımız üniversiteler

Üniversite adlarını akademisyenler.json dosyasında kayıtlı oldukları biçimde grupladık. Parantez içindeki sayılar her üniversiteden kaç akademisyenin verisini kullandığımızı gösteriyor. Her kaydın kaynaklar bölümünde ilgili resmî profil ile OpenAlex yazar bağlantısı bulunuyor.

| Ülke | Üniversiteler ve kişi sayıları | Kurum | Kişi |
| --- | --- | --- | --- |
| Türkiye | Bursa Teknik Üniversitesi (6), Bilkent University (6), İstanbul Teknik Üniversitesi (7), Orta Doğu Teknik Üniversitesi (7), Gebze Teknik Üniversitesi (6), Yıldız Teknik Üniversitesi (4), Koç Üniversitesi (5), Boğaziçi Üniversitesi (4) | 8 | 45 |
| ABD | Stanford University (2), Massachusetts Institute of Technology (5), Carnegie Mellon University (5), University of California, Berkeley (5), Cornell University (5), Georgia Institute of Technology (4), University of Illinois Urbana-Champaign (4) | 7 | 30 |
| Çin | Tsinghua University (4), Peking University (4), Zhejiang University (4), Shanghai Jiao Tong University (4), University of Science and Technology of China (4), Fudan University (4), Nanjing University (4) | 7 | 28 |
| Birleşik Krallık | University of Oxford (4), University of Cambridge (3), Imperial College London (5), University College London (5), University of Edinburgh (4), University of Manchester (4) | 6 | 25 |
| Japonya | The University of Tokyo (6), Kyoto University (6), The University of Osaka (6), Institute of Science Tokyo (6) | 4 | 24 |
| Güney Kore | Seoul National University (4), Korea Advanced Institute of Science and Technology (KAIST) (4), Pohang University of Science and Technology (POSTECH) (4), Sungkyunkwan University (4) | 4 | 16 |
| İsviçre | ETH Zürich (5), École polytechnique fédérale de Lausanne (5) | 2 | 10 |
| İtalya | Sapienza University of Rome (5), Politecnico di Milano (4) | 2 | 9 |
| Almanya | Technical University of Munich (5) | 1 | 5 |
| Hollanda | Delft University of Technology (5) | 1 | 5 |
| Fransa | Sorbonne Université (5) | 1 | 5 |
| Toplam | 11 ülke | 43 | 202 |

Türkiye’deki 45 kayıt toplamın 45/202≈%22,28’ini oluşturuyor. Diğer 10 ülkedeki 35 üniversiteden toplam 157 akademisyen aldık. Üniversite filtresi uygulandığında adaylar yalnızca seçilen kurumdan geliyor. Alan sıklığı ile en yüksek yayın ortalamasını hesaplarken ise 202 kişilik veri kümesini kullandık.

**Üç örnek için kaynak bağlantıları**

Turgay Tugay Bilgin   ·   [Üniversite profili](https://sayfam.btu.edu.tr/turgay.bilgin)   ·   [A5065952441](https://openalex.org/A5065952441)

Jure Leskovec   ·   [Üniversite profili](https://www.cs.stanford.edu/people/jure-leskovec)   ·   [A5091272738](https://openalex.org/A5091272738)

Maristella Matera   ·   [Üniversite profili](https://www.deib.polimi.it/eng/people/details/266902)   ·   [A5039770857](https://openalex.org/A5039770857)
