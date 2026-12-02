"""
Problemin OOP modeli: Akademisyen ve Universite sınıfları.

"Alan" (çalışma alanı) için ayrı bir sınıf yazılmadı: bir alanın adından başka
özelliği yok, bu yüzden düz bir string olarak tutuluyor. Alanlar grafta düğüm,
akademisyende ise set (küme) olarak yer alıyor; set kullanımı Jaccard benzerliği
gibi küme işlemlerini (kesişim, birleşim) doğrudan mümkün kılıyor.
"""

from dataclasses import dataclass, field


@dataclass
class Akademisyen:
    """Bir akademisyen: yalnızca kamuya açık bilgiler (ad, unvan, birim, alanlar)."""

    ad: str
    unvan: str
    universite: str
    bolum: str
    ulke: str = ""
    alanlar: set = field(default_factory=set)
    openalex_id: str = ""

    def alan_sayisi(self) -> int:
        return len(self.alanlar)

    def __hash__(self):
        # Ad, veri setinde benzersiz anahtar olarak kullanılıyor.
        return hash(self.ad)

    def __str__(self):
        return f"{self.unvan} {self.ad} ({self.universite})"


@dataclass
class Universite:
    """Bir üniversite ve oradaki akademisyenler."""

    ad: str
    ulke: str = ""
    akademisyenler: list = field(default_factory=list)

    def akademisyen_ekle(self, akademisyen: Akademisyen) -> None:
        self.akademisyenler.append(akademisyen)

    def alanlar(self) -> set:
        """Bu üniversitedeki akademisyenlerin çalıştığı tüm alanlar."""
        sonuc = set()
        for a in self.akademisyenler:
            sonuc |= a.alanlar
        return sonuc

    def __str__(self):
        return f"{self.ad} ({len(self.akademisyenler)} akademisyen)"


def universiteleri_olustur(akademisyenler) -> dict:
    """Akademisyen listesinden {üniversite adı: Universite} sözlüğü üretir."""
    universiteler = {}
    for a in akademisyenler:
        if a.universite not in universiteler:
            universiteler[a.universite] = Universite(a.universite, a.ulke)
        universiteler[a.universite].akademisyen_ekle(a)
    return universiteler
