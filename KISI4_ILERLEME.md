# Kişi 4 – Geliştirme ve test ilerleme kaydı

Bu dosya Kişi 4'ün sorumluluğundaki geliştirmeleri ve test sonuçlarını aşama sırasıyla kaydeder. İlgili commit'ler, ekip bağımlılıkları ve bekleyen onaylar da burada izlenir.

## Aşama 1 — Üniversite–Alan grafı

- **Durum** · Bağımsız kaynak kod denetimi tamamlandı ve kullanıcı kabul etti.
- **Git** · Dal `kisi4-universite-alan`. Onaylanan commit `a1382024012762955c3fa9094deb2ed8b278fc61`.
- **Teknik kararlar** · Düğüm anahtarı `(tür, ad)` biçiminde. Bir akademisyen aynı üniversite–alan kenarına bir kez katkı verir. Geçerli bir üniversite, alan bilgisi eksikse bağlantısız düğüm olarak kalır. Boş adlar atlanır. Dosyadan okurken `veri_oku()` tarafından normalleştirilmiş alanlar kullanılır.
- **Testler** · Python 3.13.13 ile 5 test geçti. Küçük örnekler ağırlık 3, iki yön, tekrarlar, farklı üniversiteler, tür çakışması ve eksik bilgiyi kapsadı. Ham dosyalardan bağımsız hesapla karşılaştırılan JSON ve CSV grafları eşit çıktı. İkisinde de 43 üniversite, 837 alan, 880 düğüm, 1.520 kenar ve 1.639 toplam ağırlık var.
- **Yapay zekâ katkısı** · Codex graf kurucusunu ve geçici testleri yazdı, testleri çalıştırdı ve bu kaydı hazırladı.
- **Eksik ekip bağımlılığı** · Aşama 1 için yok.


## Aşama 2 — Sorgu 6, 7 ve 9

- **Durum** · Bağımsız kaynak kod denetimi tamamlandı ve kullanıcı kabul etti.
- **Git** · Dal `kisi4-universite-alan`. Onaylanan commit `fc63b804e9a5afe5d6b3f91801c132e2bb3ff1dc`.
- **Sorgu 6** · Her üniversite için en çok beş `(alan, akademisyen sayısı)` çifti döner. Sayılar azalan, eşitlikler alan adına göre sıralanır.
- **Sorgu 7** · Her farklı üniversite çifti için `(üniversite, üniversite, skor)` döner. Küme tabanlı Jaccard çalışma alanlarının ortaklığını ölçer. Akademisyen yoğunluğu skora katılmaz. Boş birleşimin skoru `0.0`. Eşit skorlar üniversite adlarına göre sıralanır.
- **Sorgu 9** · Yalnızca bir veya iki farklı üniversitede bulunan alanlar için `(alan, üniversite sayısı, üniversite adları)` döner. Alanlar ve üniversite adları ad sırasındadır.
- **Testler** · Python 3.13.13 ile 7 test geçti. Küçük örnekler sıralama, eşitlik, beş alan sınırı, Jaccard, boş kümeler, benzersiz çiftler ve nadir alan sayımını kapsadı. Gerçek JSON ve CSV üç sorguda eşit sonuç verdi. Sonuçlarda 43 üniversite, 903 çift ve 713 nadir alan var. Aşama 1 graf istatistikleri doğrulandı.
- **Yapay zekâ katkısı** · Codex sorgu fonksiyonlarını ve geçici testleri yazdı, testleri çalıştırdı ve ilerleme kaydını güncelledi.
- **Eksik ekip bağımlılığı** · Aşama 2 için yok.

## Aşama 3 — Alt graf çizimi

- **Durum** · Genel çizim altyapısı kullanıcı tarafından kabul edildi. Ekip entegrasyonları ve gerçek pencere testi sonraya kaldı.
- **Git** · Dal `kisi4-universite-alan`. Onaylanan commit `1f9a3563245f6c99dbd4ba10a1187423a08e32cb`.
- **Teknik kararlar** · `alt_graf_ciz(graf, merkez_dugum, agirliklari_goster=None, eksen=None)` merkez ve doğrudan komşuların oluşturduğu alt grafı çizer, `Figure` döndürür. Var olan bir Matplotlib ekseni de kullanılabilir. Eksik merkez `ValueError` verir. Bağlantısız merkez tek başına çizilir. Tüm ağırlıklar 1 olsa da etiketleri göstermek için `agirliklari_goster=True` verilebilir.
- **Testler** · Python 3.13.13 ve Matplotlib Agg ile 5 test geçti. Üniversite, alan ve akademisyen merkezleri, düz metin ve tuple anahtarlar, ağırlıklar, olmayan ve bağlantısız düğümler denendi. Bursa Teknik Üniversitesi (39 düğüm) ve Machine Learning (23 düğüm) PNG'leri üretildi ve görsel olarak incelendi. Gerçek pencere testi çalıştırılmadı.
- **Yapay zekâ katkısı** · Codex çizim fonksiyonunu ve geçici testleri yazdı, PNG'leri üretti ve inceledi, ilerleme kaydını güncelledi.
- **Ekip entegrasyonları** · Üniversite–Alan gerçek veriyle denendi. Yasir'in `akademisyen_alan.py` dosyası `kisi2-akademisyen-alan` dalında mevcut. Bu dosyayla, Arif'in Alan grafıyla ve Hüseyin'in Akademisyen Benzerlik grafıyla gerçek entegrasyon sonraki aşamaya kaldı.

## Aşama 4 — Komut satırı menüsü

- **Durum** · Menü altyapısı kullanıcı tarafından kabul edildi. Yedi sorgunun entegrasyonu bekliyor.
- **Git** · Dal `kisi4-universite-alan`. Onaylanan commit `3ef336acfeb17e8d4c7352f50f9af2239b6285fe`.
- **Kullanım** · `python menu.py [veri_dosyası]`. Dosya belirtilmezse menü, kendi klasöründeki `akademisyenler.json` dosyasını yükler. Graf oturum başına bir kez kurulur. Çıkış için `0` veya `12` kullanılır.
- **Çalışan seçenekler** · Sorgu 6, bir üniversiteyi veya tümünü gösterir. Sorgu 7 ve 9 varsayılan olarak ilk 10 sonucu gösterir. `E` ile tüm sonuçlar açılır. Seçenek 11 bir üniversite veya alanın alt grafını PNG olarak kaydedebilir. Pencere seçeneği için çalışır bir grafik arka ucu gerekir.
- **Testler** · Python 3.13.13 ile 9 otomatik test geçti. Menü açılışı ve çıkış, hatalı seçimler, gerçek veriyle sorgular, tek graf yüklemesi, bulunamayan düğümler, eksik ve bozuk veri dosyaları ile Agg altında PNG kaydı denendi. Gerçek pencere testi `NOT RUN`.
- **Yapay zekâ katkısı** · Codex menüyü ve geçici testleri yazdı, testleri çalıştırdı ve ilerleme kaydını güncelledi.
- **Eksik ekip entegrasyonları** · Yasir'in Sorgu 1–3 fonksiyonları, Hüseyin'in Sorgu 4, 5 ve 8 fonksiyonları ve Arif'in Sorgu 10 fonksiyonu bağlanmayı bekliyor. Menü bu seçeneklerde entegrasyon durumunu bildirir.

## Aşama 5 — Bonus Tkinter arayüzü

- **Durum** · Bağımsız Tkinter arayüzü kullanıcı tarafından kabul edildi.
- **Git** · Dal `kisi4-universite-alan`. Onaylanan commit `1f622609ec0835a3ac3eb102d44a8a55e88dcfa0`.
- **Kullanım** · `python arayuz.py [veri_dosyası]`. Varsayılan kaynak `akademisyenler.json`. Zorunlu komut satırı menüsüne `python menu.py` ile erişilir.
- **Teknik kararlar** · Üniversite–Alan grafı pencere başına bir kez yüklenir. Sorgu 6, 7 ve 9 mevcut fonksiyonları kullanır ve sonuçları kaydırılabilir alanda gösterir. Seçilen üniversite veya alanın çizimi `alt_graf_ciz()` ile hazırlanır ve ayrı bir Tkinter penceresine yerleştirilir. Veri okunamazsa sonuç alanında hata gösterilir, sorgu ve çizim düğmeleri devre dışı kalır.
- **Testler** · Python 3.13.13 ve Tk 8.6 ile 7 test geçti. Gerçek pencere açılışı ve kapanışı, tek veri yüklemesi, sorgular, hatalı girişler, eksik sorgular, veri hataları ve iki alt graf penceresi doğrulandı. Sorgu 6 gösterilirken `noesis-tkinter.png` ekran görüntüsü alındı ve incelendi.
- **Yapay zekâ katkısı** · Codex arayüzü ve geçici testleri yazdı, gerçek pencere testlerini çalıştırdı, ekran görüntüsünü aldı ve ilerleme kaydını güncelledi.
- **Eksik ekip entegrasyonları** · Yasir'in Sorgu 1–3, Hüseyin'in Sorgu 4, 5 ve 8 ve Arif'in Sorgu 10 fonksiyonları bekleniyor. Bu seçenekler arayüzde entegrasyon durumunu bildirir.

## Aşama 6 — Tam entegrasyon

- **Durum** · Dört grafın ve on sorgunun CLI ve Tkinter entegrasyonu kullanıcı tarafından kabul edildi.
- **Git** · Dal `kisi4-tam-entegrasyon`, ortak dalın `6d8f33fc1e3af56b05481ff203d7f23d43c451f3` commit'inden açıldı. Yasir'in `142f90c38323766b08513e34f1d20a0a5521273b` düzeltmesi ile genel çizim ve Pyvis dosyaları `2c0e6500c7e5cd52388a4c1c4287ebe726013534` commit'inde alındı.
- **Bağlantı commit'i** · `0cf2fe9b20d9691a4c0b93f3b820870acddb11ac`. Bu kaydı içeren arayüz commit'i için `git log -1 -- arayuz.py`.
- **Teknik kararlar** · Veri oturum başına bir kez okunur. Mevcut kurucular Akademisyen–Alan, Akademisyen Benzerlik, Alan–Alan ve Üniversite–Alan graflarını kurar. Sorgular mevcut ekip fonksiyonlarını kullanır. Tkinter'da ad arama, çalışma alanı ve arama türü seçimi, dört graf ve sorguya göre açılan girişler var.
- **Veri sonucu** · Ortak normalizasyonla 835 benzersiz alan var. Üniversite–Alan grafında 43 üniversite, 1.520 kenar ve 1.639 toplam ağırlık var. Üç üniversite sorgusunun JSON ve CSV çıktıları eşleşti. Sorgu 7'de 903 çift ve Sorgu 9'da 710 nadir alan var.
- **Testler** · Python 3.13.13 ile temiz ortamda `requirements.txt` kuruldu ve `pip check` geçti. Birleşik pakette 19 test geçti. CLI ve gerçek Tkinter penceresinde 10 sorgu ve dört alt graf, Yasir'in düz/tuple uyumu ve danışman filtresi doğrulandı. Arif'in alan çifti ağırlığı ve danışman testi `test_alan_etiketleri.py` içindedir ve geçti.
- **Ekip bonusları** · Genel graf PNG ve Pyvis HTML üretimi denendi. Ağırlıklı topluluk tespiti testi geçti. Pyvis'in tarayıcıdaki etkileşimi `NOT RUN`.
- **Yapay zekâ katkısı** · Codex bağlantı kodunu, kurulum bilgisini ve geçici entegrasyon testlerini hazırladı. Gerçek Tkinter testlerini çalıştırdı ve Sorgu 10 ekran görüntüsünü aldı.
- **Eksik ekip bağımlılığı** · Yok.

## Aşama 7 — Son testler ve teslim denetimi

- **Durum** · Zorunlu gereklilikler doğrulandı. Dal PR açmaya hazır. PR ve Aşama 8 için kullanıcı onayı bekleniyor.
- **Git** · `kisi4-tam-entegrasyon` dalında onaylanan `15e558def514e93257337f5e01d5a2498c25c352` üzerine çalışıldı. Uzak ekip dallarında alınması gereken yeni işlev bulunmadı. Son teslim commit'i için `git log -1`.
- **Düzeltmeler** · CLI ve Tkinter, kabul edilen eksik kayıt alanlarının sayısını açılışta bir kez bildirir. Tkinter alt grafı doğal yüksekliğinde çizilir ve yoğun graflarda kaydırılır. Ekip algoritmaları korundu.
- **Kalıcı testler** · `python -m unittest discover -v` ile 20/20. Sekiz yeni test dört grafı ve tüm kenar ağırlıklarını, tek veri okumasını, JSON–CSV eşdeğerliğini, on sorguyu ve iki arayüzü kapsıyor. Temiz ortamda `pip check`, iki veri biçimiyle CLI açılışı ve gerçek Tkinter testleri geçti.
- **Performans** · Gerçek 202 akademisyen verisinde iki yöntem 2.681 aynı skor üretti. Yedi tekrarın medyanı kaba kuvvette 6,791 ms, ters indekste 1,246 ms. Yoğun örnekte kaba kuvvet daha hızlı çıktı.
- **Çizim ve bonuslar** · Genel graf PNG'si, dereceye göre boyutlandırma, dört alt graf ve topluluk tespiti doğrulandı. Gerçek Chrome motorunda Pyvis düğüm seçimi, sürükleme ve iki yönlü yakınlaştırma geçti. Tkinter ana ekranı, üniversite araması ve akademisyen alt grafı görüntülendi.
- **Kalan ekip işi** · Arif'in alan hiyerarşisi bonusu depoda bulunmadı. Zorunlu teslim koşullarını etkilemiyor.
- **Yapay zekâ katkısı** · Codex kalıcı entegrasyon testlerini yazdı, iki doğrulanmış sorunu düzeltti ve teslim kontrollerini gerçekleştirdi.

## Aşama 7.2 — Koyu tema ve ana sayfa

- **Durum** · Koyu tema, ana sayfa ve yedi bölümlü sol menü görsel ve teknik olarak kabul edildi.
- **Git** · `kisi4-arayuz-revizyonu` dalı `main` üzerindeki `90c1f9e1c4f6a4831d18ce12b3d9b49d2e3c3601` commit'inden açıldı. Aşama commit'i için `git log -1 -- arayuz_duzeni.py`.
- **Teknik kararlar** · Ana sayfa istatistikleri bir kez yüklenen oturumdan hesaplanır. Yeni menü mevcut arama, sorgu, danışman ve alt graf işlevlerini açar. Kullanım Rehberi bu aşamada temel gezinmeyi anlatır. Küçük pencerede ana içerik kaydırılabilir.
- **Testler** · Mevcut 20 testin doğrulamaları korundu ve bir gezinme testi eklendi. `python -m unittest discover -v` ile 21/21 geçti. Gerçek Tkinter ana sayfası 980×810 ve 740×500 boyutlarında yakalanıp incelendi.
- **Yapay zekâ katkısı** · Codex pencere düzenini hazırladı, mevcut ekranları yeni menüye bağladı ve regresyon denetimlerini çalıştırdı.

## Aşama 7.3 — Akademik Arama

- **Durum** · Akademik Arama ekranı görsel ve teknik olarak kabul edildi.
- **Git** · `kisi4-arayuz-revizyonu` dalında onaylanan `f74df11aa70e94698fd1871d5fbb84970a123b6b` üzerine çalışıldı. Aşama commit'i için `git log -1 -- arayuz_arama.py`.
- **Teknik kararlar** · Üç kayıt türü hazır oturumdan aranır. Kısmi isim ve çalışma alanı filtresi birlikte çalışır. Öneriler klavye ve fareyle seçilir. Sonuç kartları mevcut sorguları kullanır ve seçilen kaydın grafına geçiş sağlar. Benzerlikler sayısal skora göre sıralanır ve ondalık ile yüzde biçiminde gösterilir.
- **Testler** · Önceki 21 testin kapsamı korundu. İki yeni Tkinter testinde öneri seçimi, Enter, filtre, temizleme, sonuç kartları, grafa geçiş ve küçük pencere kaydırması doğrulandı. `python -m unittest discover -v` ile 23/23 geçti. Altı gerçek pencere görüntüsü alındı.
- **Yapay zekâ katkısı** · Codex arama ekranını, kalıcı testleri ve ekran görüntülerini hazırladı.

## Aşama 7.4 — Sorgular ve Benzerlik Sonuçları

- **Durum** · On sorgunun arayüzü ve Benzerlik Sonuçları ekranı görsel ve teknik olarak kabul edildi.
- **Git** · `kisi4-arayuz-revizyonu` dalında `a23fc46fa6bea389230a6b2942acd1d34bd8e8a7` üzerine çalışıldı. Aşama commit'i için `git log -1 -- arayuz_sorgu.py`.
- **Teknik kararlar** · Dinamik formlar gerçek ad önerileri sunar. Tablolar mevcut sorguların ham sonuçlarından beslenir. Jaccard varsayılan olarak sayısal skora göre azalan sıralanır ve ondalık ile yüzde biçiminde gösterilir. Akademik Arama benzerlik tablosu aynı bileşeni kullanır.
- **Testler** · Önceki 23 testin doğrulama kapsamı korundu. Tam sonuçlar ve kaydırma, ham skor sıralaması ve eşitlikler, hatalı giriş ve alansız üniversite için dört kalıcı test eklendi. `python -m unittest discover -v` ile 27/27 geçti. Dokuz gerçek Tkinter görüntüsü 980×810 ve 740×500 boyutlarında alındı.
- **Yapay zekâ katkısı** · Codex sorgu ekranlarını ve testleri hazırladı, ekran görüntülerini aldı.
- **Sonraki adım** · Görsel ve teknik onaydan sonra Aşama 7.5.

## Aşama 7.5 — Graf İnceleme ve Görselleştirme

- **Durum** · Dört grafın kartları, bağlantı tabloları ve koyu alt graf pencereleri görsel ve teknik olarak kabul edildi.
- **Git** · `kisi4-arayuz-revizyonu` dalında onaylanan `93b05e33886e462662e6bdb01f039617a8583d00` üzerine çalışıldı.
- **Teknik kararlar** · Graf kartları sayıları hazır oturumdan alır. İncelemede ad önerileri ve çalışma alanı filtresi merkez seçimine yardım eder. Akademik Arama seçilen düğümü doğrudan ilgili grafa aktarır. Jaccard skorları ve akademisyen sayıları sayısal olarak sıralanır.
- **Çizim** · Küçük alt graflar merkez etrafında, yoğun alt graflar iki sütunda çizilir. Yakınlaştırma, iki eksenli kaydırma, sıfırlama ve tam boy PNG kaydı vardır. Yoğun çizimde komşular arası kenarların ağırlık etiketleri Kenar listesi’nde okunur. Tüm kenarlar çizimde korunur. Önceki açık çizim ve Pyvis bonusu korunur.
- **Testler** · Önceki 27 testin kapsamı korundu, iki kalıcı Tkinter testi eklendi. `python -m unittest discover -v` ile 29/29 geçti. Machine Learning alt grafında 170 doğrudan bağlantı ve tam kenar listesinde 1.190 kenar doğrulandı. Sekiz gerçek pencere görüntüsü ve Bursa Teknik Üniversitesi için programdan kaydedilen PNG hazırlandı.
- **Yapay zekâ katkısı** · Codex ekranları, çizim araçlarını, testleri ve ekran görüntülerini hazırladı.

## Aşama 7.6 — Danışman Önerisi ve Kullanım Rehberi

- **Durum** · Danışman Önerisi ve Kullanım Rehberi görsel ve teknik olarak kabul edildi.
- **Git** · `kisi4-arayuz-revizyonu` dalında onaylanan `ec324b71a86a6cc12378a0d25f6a42ab5030b7e8` üzerine çalışıldı.
- **Teknik kararlar** · Alan ve üniversite önerileri hazır oturumdan alınır. Seçilen alanlar tek tek kaldırılabilir. Kartlar `danisman_oner` fonksiyonunun ham skor sırasını ve sonuç kapsamını korur. Turuncu çubuklar Jaccard oranını gösterir. Her kart Akademisyen–Alan grafına açılır. Sorgu 10 mevcut Sorgular ekranında da kullanılabilir.
- **Rehber** · Temel kavramlar, dört graf, altı ekran ve alt graf araçları kısa örneklerle açıklandı.
- **Testler** · Önceki 29 testin kapsamı korundu ve üç Tkinter testi eklendi. `python -m unittest discover -v` ile 32/32 geçti. 980×810 ve 740×500 boyutlarında altı gerçek pencere görüntüsü alındı.
- **Yapay zekâ katkısı** · Codex ekranları ve testleri hazırladı, gerçek pencere kontrollerini yaptı.
- **Aşama 7.7 için not** · Yoğun alt graflarda tüm kenarlar ile yalnızca merkez bağlantıları arasında isteğe bağlı görünüm geçişi değerlendirilecek. Gerçek graf verileri ve tam alt graf görünümü korunacak. Bu seçenek Aşama 7.6'da uygulanmadı.

## Aşama 7.7 — Nihai kalite kontrolü

- **Durum** · Görsel ve teknik onay bekleniyor. Çalışma, `kisi4-arayuz-revizyonu` dalında kabul edilen `612bde2e1106c3cdaa955b29149fe25a86010802` üzerinden yapıldı.
- **Graf görünümü** · Machine Learning alt grafında Tüm kenarlar görünümünde 1.190, Merkez bağlantıları görünümünde 170 çizgi doğrulandı. Kenar listesi her iki görünümde de 1.190 kenarı içerir. PNG, seçilen görünümü başlığında ve dosya bilgisinde belirtir.
- **Düzeltmeler** · Birincil düğmeler ortak turuncu stili kullanır. Girdi düzenlenince önceki bağlantı tablosu, arama, sorgu veya danışman sonuçları gizlenir. Graf penceresi kapatılırken bekleyen çizim nedeniyle oluşan Tkinter hatası giderildi. Kullanım Rehberi ve README güncellendi.
- **Testler** · Temiz Python 3.13.13 ortamına `requirements.txt` ile kurulum yapıldı. `pip check` ve gerçek Tkinter oturumundaki 34 kalıcı test geçti. Yedi ekran 980×810, 740×500 ve 2048×1209 boyutlarında kontrol edildi. Pyvis HTML üretimi, iki görünümün PNG kaydı ve yedi ekran görüntüsü doğrulandı.
- **Yapay zekâ katkısı** · Codex görünüm seçimini, arayüz düzeltmelerini, regresyon testlerini ve kanıtları hazırladı.

## Son entegrasyon düzeltmeleri

- **Arama** · Tkinter ve terminal aramaları Kişi 2’nin ad çözümleyicisini kullanır. Türkçe harfler, fazla boşluklar, kısmi adlar ve desteklenen alan eş adları tanınır. Tam ad önceliklidir. Belirsiz kayıtlar otomatik seçilmez. Danışman sorgusuna özgün alan ve üniversite adları gönderilir.
- **Doğrulama** · Güncel main `cc13a41a3210a8ea817c9987ff3c18bc74d58692` üzerinde 116 testten 111’i, düzeltme dalında 120 testten 115’i geçti. Atlanan test yok. Dört yeni regresyon testi, gerçek Tkinter kontrolleri, `compileall` ve `pip check` geçti. Windows alt süreçleri için testler `PYTHONUTF8=1` ile çalıştırıldı.
- **Ekip tespiti** · Her iki çalıştırmada da veri yönetimindeki aynı beş test hata verdi. Dördü `veri_kaydet.py` içindeki salt okunur yedek dosyasına `fsync` çağrısında, biri veri yönetimi menü akışında `StopIteration` ile. Bu ekip dosyaları değiştirilmedi.
