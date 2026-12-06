# Kişi 3 – Akademisyen benzerlik grafı

## Yöntem
Akademisyen–Alan grafındaki her alanın akademisyen komşuları ikili kombinasyonlarla gezilir. Her çiftin ortak alan sayısı biriktirilir. Jaccard skoru ortak / (A alan sayısı + B alan sayısı - ortak) formülüyle hesaplanır. Ortak alanı olmayan çiftler bağlanmaz; izole akademisyenler düğüm olarak korunur. İki boş kümenin benzerliği 0 kabul edilir.

## Sorgular
- sorgu_4(graf): (bileşen sayısı, en büyük bileşen boyutu). BFS ile çalışır.
- sorgu_5(graf, akademisyen_adi): en fazla beş pozitif skorlu (ad, skor) çifti; eşit skorda ada göre sıralama. Bilinmeyen ad ValueError üretir; menü bunu yakalamalıdır.
- sorgu_8(graf, veri): farklı ve bilinen üniversitelerde çalışan (ad, ad, skor) üçlüleri. Skor azalan, adlar artan sırada.
- jaccard(a, b): Kişi 1 tarafından danışman önerisinde tekrar kullanılabilir.

## Entegrasyon
```python
from veri import veri_oku
from akademisyen_alan import grafi_kur as alan_grafi_kur
from akademisyen_benzerlik import grafi_kur, sorgu_4, sorgu_5, sorgu_8

yol = "akademisyenler.json"
veri = veri_oku(yol)
graf = grafi_kur(alan_grafi_kur(yol))
print(sorgu_4(graf))
print(sorgu_5(graf, next(iter(veri))))
print(sorgu_8(graf, veri)[:10])
```

## Performans
Brute force n(n-1)/2 çifti tarar. Inverted index oluşturma toplam alan üyeliği kadar işlem gerektirir; ortak alan sayımı için her alanın k akademisyeninden k(k-1)/2 çift üretilir. Aynı çift birden fazla alanda işlenebilir. Her iki yöntem aynı pozitif skor sözlüğünü üretmelidir. Süre ölçümü indeks oluşturmayı da içerir; yedi tekrarın medyanı alınır.

| Yöntem | Süre (ms) |
| --- | --- |
| Brute force | Ölçüm bekleniyor |
| Inverted index | Ölçüm bekleniyor |

Python çalıştırma ve doğrulama:
```sh
python -m unittest -v test_benzerlik
python performans.py
```

Bağımsız ön veri kontrolünde 202 akademisyen, 43 üniversite, 20.301 olası çift, 2.674 ortak alanlı çift ve 201+1 büyüklüğünde iki bileşen elde edildi. Python testleri çalıştırılmadan bu değerler nihai kabul edilmemelidir. Normalizasyon değişirse tekrar ölçülmelidir.

## Bonus
NetworkX greedy_modularity_communities, Jaccard ağırlıklarını kullanarak toplulukları bulur. İzole düğümler ayrı gruplardır. Her toplulukta farklı üniversitelerin sayısı incelenir. NetworkX kurulu olmalıdır (python -m pip install networkx). 

## Kaynak ve yapay zekâ beyanı
Proje şartnamesi ve ekipteki graph.py, veri.py, akademisyen_alan.py dosyaları esas alındı. ChatGPT, Kişi 3 algoritmalarının taslağını, Python kodunu, testleri ve bu rapor taslağını oluşturmak için kullanıldı. Öğrenci kodları incelemeli, kendi ortamında çalıştırmalı, sonuçları doğrulamalı ve nihai raporda kullanım biçimini açıkça belirtmelidir.
