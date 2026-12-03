"""
Projenin ortak graf yapısı. Dört graf da (Akademisyen–Alan, Akademisyen benzerlik,
Alan, Üniversite–Alan) bu sınıfla kurulur.

Tasarım:
- Komşuluk sözlüğü (adjacency dict): {düğüm: {komşu: ağırlık}}.
  Komşuya erişim, kenar var mı kontrolü ve ağırlık okuma ortalama O(1).
- Yönsüz: kenar eklenince iki düğüm de birbirinin komşusu olur.
- Ağırlıksız graflarda ağırlık 1 kabul edilir.
- Her düğümün bir türü olabilir ("akademisyen", "alan", "universite"),
  böylece iki parçalı (bipartite) graflarda düğümler ayırt edilebilir.
"""


class Graph:
    """Yönsüz, isteğe bağlı ağırlıklı graf."""

    def __init__(self, ad: str = ""):
        self.ad = ad
        self._adj = {}   # {düğüm: {komşu: ağırlık}}
        self._tur = {}   # {düğüm: tür}

    # ---------- düğüm / kenar ekleme ----------
    def dugum_ekle(self, dugum, tur=None) -> None:
        """Düğüm yoksa ekler. Varsa ve türü boşsa türünü atar."""
        if dugum not in self._adj:
            self._adj[dugum] = {}
            self._tur[dugum] = tur
        elif tur is not None and self._tur[dugum] is None:
            self._tur[dugum] = tur

    def kenar_ekle(self, a, b, agirlik=1) -> None:
        """a–b kenarını ekler (varsa ağırlığını günceller). Yönsüz."""
        if a == b:
            return  # kendine kenar (self-loop) eklenmez
        self.dugum_ekle(a)
        self.dugum_ekle(b)
        self._adj[a][b] = agirlik
        self._adj[b][a] = agirlik

    def agirlik_artir(self, a, b, miktar=1) -> None:
        """a–b kenarının ağırlığını artırır; kenar yoksa `miktar` ağırlıkla oluşturur.
        Alan grafı ve Üniversite–Alan grafı bu metotla kurulur."""
        self.kenar_ekle(a, b, self.agirlik(a, b) + miktar)

    # ---------- sorgulama ----------
    def __contains__(self, dugum) -> bool:
        return dugum in self._adj

    def __len__(self) -> int:
        return len(self._adj)

    def komsular(self, dugum) -> dict:
        """{komşu: ağırlık} döndürür; düğüm yoksa boş sözlük."""
        return self._adj.get(dugum, {})

    def derece(self, dugum) -> int:
        return len(self._adj.get(dugum, {}))

    def agirlik(self, a, b):
        """Kenar ağırlığı; kenar yoksa 0."""
        return self._adj.get(a, {}).get(b, 0)

    def kenar_var_mi(self, a, b) -> bool:
        return b in self._adj.get(a, {})

    def tur(self, dugum):
        return self._tur.get(dugum)

    def dugumler(self, tur=None) -> list:
        """Tüm düğümler; `tur` verilirse yalnızca o türdekiler."""
        if tur is None:
            return list(self._adj)
        return [d for d, t in self._tur.items() if t == tur]

    def kenarlar(self):
        """Her yönsüz kenarı bir kez üretir: (a, b, ağırlık)."""
        gorulen = set()
        for a, komsu in self._adj.items():
            for b, w in komsu.items():
                if (b, a) not in gorulen:
                    gorulen.add((a, b))
                    yield a, b, w

    def dugum_sayisi(self) -> int:
        return len(self._adj)

    def kenar_sayisi(self) -> int:
        return sum(len(k) for k in self._adj.values()) // 2

    def to_networkx(self):
        """Yalnızca çizim için NetworkX grafına çevirir (algoritmalar bu sınıfta)."""
        import networkx as nx
        G = nx.Graph()
        for d, t in self._tur.items():
            G.add_node(d, tur=t)
        for a, b, w in self.kenarlar():
            G.add_edge(a, b, weight=w)
        return G

    def __repr__(self):
        return (f"Graph({self.ad!r}, düğüm={self.dugum_sayisi()}, "
                f"kenar={self.kenar_sayisi()})")
