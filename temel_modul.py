from abc import ABC, abstractmethod


class TemelModul(ABC):
    """Bütün modüllerin uyması gereken şablon."""

    ad = ""        # menüde görünecek isim
    sorumlu = ""   # modülü yazan kişi

    @abstractmethod
    def calistir(self):
        """Her modül bu fonksiyonu kendisi yazmak zorunda."""
        pass
    