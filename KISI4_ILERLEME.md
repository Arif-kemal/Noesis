# Kişi 4 ilerleme kaydı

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

- **Durum** · Genel çizim altyapısı tamamlandı. Kullanıcı kabulü bekleniyor.
- **Git** · Dal `kisi4-universite-alan`. Aşama 3, onaylanan Aşama 2 commit'i üzerine eklendi.
- **Teknik kararlar** · `alt_graf_ciz(graf, merkez_dugum, agirliklari_goster=None, eksen=None)` merkez ve doğrudan komşuların oluşturduğu alt grafı çizer, `Figure` döndürür. Var olan bir Matplotlib ekseni de kullanılabilir. Eksik merkez `ValueError` verir. Bağlantısız merkez tek başına çizilir. Tüm ağırlıklar 1 olsa da etiketleri göstermek için `agirliklari_goster=True` verilebilir.
- **Testler** · Python 3.13.13 ve Matplotlib Agg ile 5 test geçti. Üniversite, alan ve akademisyen merkezleri, düz metin ve tuple anahtarlar, ağırlıklar, olmayan ve bağlantısız düğümler denendi. Bursa Teknik Üniversitesi (39 düğüm) ve Machine Learning (23 düğüm) PNG'leri üretildi ve görsel olarak incelendi. Gerçek pencere testi çalıştırılmadı.
- **Yapay zekâ katkısı** · Codex çizim fonksiyonunu ve geçici testleri yazdı, PNG'leri üretti ve inceledi, ilerleme kaydını güncelledi.
- **Ekip entegrasyonları** · Üniversite–Alan gerçek veriyle denendi. Yasir'in `akademisyen_alan.py` dosyası `kisi2-akademisyen-alan` dalında mevcut. Bu dosyayla, Arif'in Alan grafıyla ve Hüseyin'in Akademisyen Benzerlik grafıyla gerçek entegrasyon sonraki aşamaya kaldı.
- **Sonraki adım** · Kullanıcı onayından sonra Aşama 4'te komut satırı menüsü.
