"""NetworkX ile ağırlıklı topluluk tespiti (bonus)."""
from akademisyen_benzerlik import universite_anahtari


def topluluklari_bul(graf, veri):
    """Her topluluk için üyeleri ve bilinen üniversiteleri döndürür."""
    from networkx.algorithms.community import greedy_modularity_communities

    from networkx import Graph

    # Algoritmanın girdi sırası, kaynak graftaki ekleme sırasından bağımsızdır.
    aktif = Graph()
    aktif.add_nodes_from(d for d in sorted(graf.dugumler()) if graf.derece(d))
    kenarlar = [(*sorted((a, b)), w) for a, b, w in graf.kenarlar()]
    aktif.add_weighted_edges_from(sorted(kenarlar))
    gruplar = [] 
    if aktif.number_of_edges():
        gruplar.extend(greedy_modularity_communities(aktif, weight="weight"))
    gruplar.extend({d} for d in graf.dugumler() if not graf.derece(d))
    sonuclar = []
    for grup in gruplar:
        uyeler = sorted(grup)
        universiteler = {}
        for ad in uyeler:
            uni = veri.get(ad, {}).get("universite")
            anahtar = universite_anahtari(uni)
            if anahtar:
                universiteler.setdefault(anahtar, " ".join(uni.split()))
        sonuclar.append({
            "uyeler": uyeler,
            "universiteler": sorted(universiteler.values()),
            "universiteler_arasi": len(universiteler) > 1,
        })
    return sorted(sonuclar, key=lambda grup: (-len(grup["uyeler"]), grup["uyeler"]))
