# Noesis

Noesis, akademisyenlerin çalışma alanları ve üniversiteleri arasındaki ilişkileri graf algoritmalarıyla inceleyen bir bilgisayar mühendisliği dönem projesidir. Birlikte çalışılan alanları, benzer araştırmacıları ve olası danışmanları komut satırından veya Tkinter arayüzünden inceleyebilirsiniz.

## Kurulum ve çalıştırma

Python 3.13 ve Tkinter önerilir. Fedora’da Tkinter paketi `python3-tkinter`, Debian ve Ubuntu’da `python3-tk` adını taşır. Windows’ta Python’u Tcl/Tk desteğiyle kurun.

Linux’ta depo klasöründe şu komutları çalıştırın.

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python menu.py
.venv/bin/python arayuz.py
```

Windows PowerShell’de şu komutları çalıştırın.

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe menu.py
.\.venv\Scripts\python.exe arayuz.py
```

`requirements.txt`, graf analizi ve çizimi için NetworkX, Matplotlib, SciPy ve Pyvis’i, veri toplama için Requests ve BeautifulSoup’u içerir. Tkinter, Python kurulumunun Tk desteğini kullanır.

İki giriş noktası da varsayılan olarak `akademisyenler.json` dosyasını açar. Başka bir JSON veya CSV kullanmak için dosya yolunu komutun sonuna ekleyin. Depodaki JSON ve CSV aynı 202 akademisyeni, 43 üniversiteyi ve 831 normalleştirilmiş çalışma alanını içerir. Alan–Alan grafında 5.200 ağırlıklı kenar vardır.

## Graflar ve sorgular

| Graf | Bağlantı |
| --- | --- |
| Akademisyen–Alan | Bir akademisyeni çalıştığı alanlara bağlar. |
| Akademisyen Benzerlik | Ortak alanı olan akademisyenleri Jaccard benzerliğiyle bağlar. |
| Alan–Alan | İki alanda da çalışan akademisyenleri sayar. |
| Üniversite–Alan | Üniversitede her alanda çalışan akademisyenleri sayar. |

Komut satırındaki ilk on seçenek ana sorguları çalıştırır.

1. Akademisyen ve çalışma alanı listelemeleri
2. BFS ile en kısa bağlantı
3. Derece merkeziliği
4. Bağlantılı bileşenler
5. En benzer 5 akademisyen
6. Üniversitelerin en güçlü 5 çalışma alanı
7. En benzer üniversite çiftleri
8. Farklı üniversitelerdeki benzer akademisyenler
9. Nadir çalışma alanları
10. Danışman önerisi

`11` ile bir düğümün alt grafını çizebilir, `0` ile programdan çıkabilirsiniz. Tkinter’da **Akademik Arama**, **Graf Yapıları**, **Sorgular** ve **Danışman Önerisi** sayfalarından aynı veriyi inceleyebilirsiniz. Ad ve alan aramalarında tam yazım önceliklidir. Türkçe harflerin ASCII karşılıkları, kısmi adlar ve `ML` gibi kayıtlı alan eş adları kullanılabilir. Birden fazla eşleşme varsa adaylar gösterilir.

### Danışman önerisi

Komut satırında `10` ardından `1` klasik yöntemi, `2` gelişmiş yöntemi açar. Örneğin ilgi alanı olarak `Machine Learning`, üniversite olarak `Bursa Teknik Üniversitesi` yazabilirsiniz. Üniversiteyi boş bırakırsanız tüm kurumlar değerlendirilir.

- **Klasik** yöntem, ilgi alanlarıyla ortak alanları Jaccard skoruna göre sıralar.
- **Gelişmiş** yöntem, `alan_hiyerarsisi.json` içindeki üst ve alt alanları, alanların nadirliğini ve mevcut yayın verisini kullanarak 100 üzerinden puan verir.

### Ek özellikler

Ana menüde `12` ile açılır. Alt menüde `0` ana menüye döndürür.

1. **Performans karşılaştırması** — Tam tarama ve ters indeks yöntemlerini aynı girdilerle ölçer. Sonuç eşitliğini, medyan süreleri ve çift sayılarını gösterir.
2. **Topluluk tespiti** — Akademisyen benzerlik grafındaki toplulukların sayısını, boyutlarını ve örnek üyelerini listeler.
3. **Etkileşimli graf görselleştirme** — Seçilen grafı `ciktilar/` altında HTML olarak kaydeder ve dosya yolunu gösterir. Dosya tarayıcıda açılır.
4. **Araştırma alanı hiyerarşisi** — Doğrudan ve dolaylı üst–alt alanları listeler. Hedef alan verilirse seçilen alandan hedefe en kısa yönlü yolu arar.

## Akademisyen veri yönetimi

Ana menüde `13` ile yeni akademisyen ekleyebilir, kayıt bilgilerini kontrol edebilir veya yayın bilgilerini güncelleyebilirsiniz. `4` ana menüye döndürür. Resmî üniversite profili BeautifulSoup ile, yayın bilgileri OpenAlex üzerinden okunur. Değişiklikler onaydan sonra doğrulanır ve yedek alınarak eş adlı JSON ile CSV dosyalarına birlikte yazılır. Başarılı kaydın ardından dört graf yeniden yüklenir.

OpenAlex için anahtarı Noesis’i başlatacağınız terminalde ayarlayın. Örnekteki yer tutucuyu kendi anahtarınızla değiştirin.

```bash
export OPENALEX_API_KEY='kendi-anahtarınız'
```

```powershell
$env:OPENALEX_API_KEY = 'kendi-anahtarınız'
```

## Testler

Linux’ta `.venv/bin/python -m unittest discover -v`, Windows’ta `.\.venv\Scripts\python.exe -m unittest discover -v` komutunu çalıştırın. Linux’ta ekran yoksa `xvfb-run -a .venv/bin/python -m unittest discover -v` ile Tkinter testlerini de çalıştırabilirsiniz. Veri yönetimi testleri geçici dosyalar ve taklit edilmiş kaynak yanıtları kullanır.

Ortak aramanın terminal ve Tkinter bağlantıları Musab Emir Öztop’un [PR #17](https://github.com/Arif-kemal/Noesis/pull/17) katkısı temel alınarak güncellendi.
