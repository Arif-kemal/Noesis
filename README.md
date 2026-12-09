# Noesis

Akademik araştırma ağlarını incelemek için geliştirilen Python dönem projesi. Bu rehber kurulum, komut satırı, grafik arayüz ve ekip analizlerinin çalıştırılmasını açıklar.

## Kurulum ve çalıştırma

Python 3.13 ve Tkinter desteği olan bir Python kurulumu kullanın. Tkinter Python ile sağlanır.
Windows PowerShell'de depo klasöründen şu komutları çalıştırın.

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe menu.py
.\.venv\Scripts\python.exe arayuz.py
```

Linux ve macOS'ta sanal ortamın Python yolu `.venv/bin/python` olur. Sisteminizde Tkinter ayrı sağlanıyorsa Python dağıtımınızın Tk paketini kurun. Giriş noktaları isteğe bağlı olarak JSON veya CSV yolu alır. Varsayılan veri `akademisyenler.json`.

Tkinter'da sol menüden Akademik Arama, Graf Yapıları, Sorgular, Benzerlik Sonuçları, Danışman Önerisi veya Kullanım Rehberi’ni açın. Akademik Arama’da kayıt türünü seçip adın bir bölümünü yazabilirsiniz. Graf incelemede bir düğüm seçin ve Alt grafı çiz’e basın. Tüm kenarlar ve Merkez bağlantıları seçenekleri çizimin görünümünü belirler. PNG kaydet, o anda seçili görünümü dosyaya yazar.

## Ekip çizimleri ve bonuslar

```powershell
.\.venv\Scripts\python.exe akademisyen_alan_cizim.py
.\.venv\Scripts\python.exe bonus_etkilesimli_graf.py
.\.venv\Scripts\python.exe -m unittest discover -v
```

İki çizim betiği sırasıyla `ciktilar/genel_gorunum.png` ve `ciktilar/akademisyen_alan_etkilesimli.html` üretir. HTML dosyası tarayıcıda açılır. Matplotlib ve Pyvis çizimlerinde NetworkX kullanılır. Büyük ağların yerleşimi SciPy gerektirir. Ağırlıklı topluluk tespiti `topluluk.py` içindeki `topluluklari_bul()` fonksiyonunda, performans ölçümleri `performans.py` içinde bulunur.

## Danışman önerisi örneği

Depo klasöründe menüyü açın.

```bash
python3 menu.py
```

1. `Seçiminiz` sorusunda `10` yazın.
2. `İlgi alanları (virgülle ayırın)` sorusunda `Machine Learning` yazın.
3. `Üniversite adı (tümü için Enter)` sorusunda `Bursa Teknik Üniversitesi` yazın.

Menü, Bursa Teknik Üniversitesi’ndeki önerilen akademisyenleri benzerlik skoruna
göre sıralar ve ortak çalışma alanlarını gösterir. Tüm üniversitelerden öneri almak
için üniversite sorusunda Enter’a basın. Menüden çıkmak için `12` yazın.
