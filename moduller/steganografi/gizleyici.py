from abc import ABC, abstractmethod


class Gizleyici(ABC):
    """Bütün gizleyicilerin (resim, metin) uyması gereken şablon."""

    @abstractmethod
    def gizle(self, dosya_yolu, mesaj, cikti_yolu):
        """Mesajı dosyaya gizler ve sonucu yeni bir dosyaya kaydeder."""
        pass

    @abstractmethod
    def cikar(self, dosya_yolu):
        """Dosyadaki gizli mesajı bulup geri verir."""
        pass