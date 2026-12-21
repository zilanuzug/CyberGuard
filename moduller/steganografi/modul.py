from temel_modul import TemelModul
from moduller.steganografi.resim_gizleyici import ResimGizleyici
from moduller.steganografi.metin_gizleyici import MetinGizleyici
from moduller.steganografi.sifreleme import sifrele, coz


class SteganografiModulu(TemelModul):
    """Resim ve metin steganografisi için kullanıcı menüsü."""

    ad = "Steganografi (Resim + Metin)"
    sorumlu = "Zehra"

    def __init__(self):
        self._resim = ResimGizleyici()
        self._metin = MetinGizleyici()

    def calistir(self):
        while True:
            print()
            print("--- Steganografi ---")
            print("1) Resme mesaj gizle")
            print("2) Resimden mesaj çıkar")
            print("3) Metin dosyasına mesaj gizle")
            print("4) Metin dosyasından mesaj çıkar")
            print("0) Ana menüye dön")
            secim = input("Seçiminiz: ")

            if secim == "1":
                self._gizle(self._resim)
            elif secim == "2":
                self._cikar(self._resim)
            elif secim == "3":
                self._gizle(self._metin)
            elif secim == "4":
                self._cikar(self._metin)
            elif secim == "0":
                break
            else:
                print("Geçersiz seçim.")

    def _gizle(self, gizleyici):
        dosya = input("Kapak dosyasının yolu: ")
        mesaj = input("Gizlenecek mesaj: ")
        parola = input("Parola (şifresiz için boş bırak): ")
        cikti = input("Yeni dosyanın adı: ")
        try:
            if parola != "":
                mesaj = sifrele(mesaj, parola)
            sonuc = gizleyici.gizle(dosya, mesaj, cikti)
            print("[+] Mesaj gizlendi:", sonuc)
        except FileNotFoundError:
            print("[!] Dosya bulunamadı:", dosya)
        except ValueError as hata:
            print("[!]", hata)
        except Exception as hata:
            print("[!] Beklenmeyen hata:", hata)

    def _cikar(self, gizleyici):
        dosya = input("Mesaj gizlenmiş dosyanın yolu: ")
        try:
            mesaj = gizleyici.cikar(dosya)
        except FileNotFoundError:
            print("[!] Dosya bulunamadı:", dosya)
            return
        except Exception as hata:
            print("[!] Beklenmeyen hata:", hata)
            return

        if mesaj is None:
            print("[i] Bu dosyada gizli mesaj bulunamadı.")
            return

        parola = input("Parola (şifresiz ise boş bırak): ")
        if parola != "":
            try:
                mesaj = coz(mesaj, parola)
            except ValueError as hata:
                print("[!]", hata)
                return
        print("[+] Gizli mesaj:", mesaj)
