# Kişi 4 ilerleme kaydı

## Aşama 1 — Üniversite–Alan grafı

- **Durum** · Uygulama ve testler tamamlandı. Kullanıcı kabulü bekleniyor.
- **Git** · Dal `kisi4-universite-alan`. Başlangıç commit'i `4660504a79c37f74ac97c7f0bb211a5ce16809d1`. Aşama commit'i için `git log -1 -- universite_alan.py`.
- **Teknik kararlar** · Düğüm anahtarı `(tür, ad)` biçiminde. Bir akademisyen aynı üniversite–alan kenarına bir kez katkı verir. Geçerli bir üniversite, alan bilgisi eksikse bağlantısız düğüm olarak kalır. Boş adlar atlanır. Dosyadan okurken `veri_oku()` tarafından normalleştirilmiş alanlar kullanılır.
- **Testler** · Python 3.13.13 ile 5 test geçti. Küçük örnekler ağırlık 3, iki yön, tekrarlar, farklı üniversiteler, tür çakışması ve eksik bilgiyi kapsadı. Ham dosyalardan bağımsız hesapla karşılaştırılan JSON ve CSV grafları eşit çıktı. İkisinde de 43 üniversite, 837 alan, 880 düğüm, 1.520 kenar ve 1.639 toplam ağırlık var.
- **Yapay zekâ katkısı** · Codex graf kurucusunu ve geçici testleri yazdı, testleri çalıştırdı ve bu kaydı hazırladı.
- **Eksik ekip bağımlılığı** · Aşama 1 için yok.
- **Sonraki adım** · Kullanıcı onayından sonra Aşama 2'de Sorgu 6, 7 ve 9.
