"""NetworkX ile ağırlıklı topluluk tespiti (bonus)."""


def topluluklari_bul(graf, veri):
    """Her topluluk için üyeleri ve bilinen üniversiteleri döndürür."""
    from networkx.algorithms.community import greedy_modularity_communities

    ag = graf.to_networkx()
    izole = [d for d in ag if ag.degree(d) == 0]
    aktif = ag.subgraph([d for d in ag if ag.degree(d) > 0])
    gruplar = list(greedy_modularity_communities(aktif, weight="weight")) if aktif.number_of_edges() else []
    gruplar.extend({d} for d in izole)
    sonuclar = []
    for grup in gruplar:
        uyeler = sorted(grup)
        universiteler = sorted({
            uni.strip()
            for ad in uyeler
            if (uni := veri.get(ad, {}).get("universite")) and uni.strip()
        })
        sonuclar.append({
            "uyeler": uyeler,
            "universiteler": universiteler,
            "universiteler_arasi": len(universiteler) > 1,
        })
    return sorted(sonuclar, key=lambda grup: (-len(grup["uyeler"]), grup["uyeler"]))
