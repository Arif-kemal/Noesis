from itertools import combinations

from graph import Graph
from veri import veri_oku

def alan_grafi_kur(dosya_yolu):
    """Kenar ağırlığı, iki alanda da çalışan akademisyenlerin sayısıdır."""
    return veriden_alan_grafi_kur(veri_oku(dosya_yolu))

def veriden_alan_grafi_kur(veri):
    """Okunmuş akademisyen verisinden Alan–Alan grafını kurar."""
    graf=Graph("Alan–Alan")
    for akademisyen in veri.values():
        alanlar=akademisyen["alanlar"]
        #tek alanı olan akademisyenlerin alanlarını da grafa ekliyoruz
        for alan in alanlar:
            graf.dugum_ekle(alan,tur="alan")
        #her akademisyen için her alan çiftini bir kez oluşturuyoruz
        for birinci_alan,ikinci_alan in combinations(alanlar,2):
            #iki alan birlikte görüldükçe kenar ağırlığını artırıyoruz
            graf.agirlik_artir(birinci_alan,ikinci_alan)
    return graf
