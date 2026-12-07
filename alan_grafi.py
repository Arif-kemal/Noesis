from itertools import combinations

from graph import Graph
from veri import veri_oku


def alan_grafi_kur(dosya_yolu):
    """Kenar ağırlığı, iki alanda da çalışan akademisyenlerin sayısıdır."""
    graf = Graph("Alan–Alan")
    for akademisyen in veri_oku(dosya_yolu).values():
        alanlar = akademisyen["alanlar"]
        for alan in alanlar:
            graf.dugum_ekle(alan, tur="alan")
        for a, b in combinations(alanlar, 2):
            graf.agirlik_artir(a, b)
    return graf
