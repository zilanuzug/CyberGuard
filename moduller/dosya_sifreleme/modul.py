
import os
import customtkinter as ctk
import tkinter as tk
from tkinter import messagebox, filedialog
from tkinter import simpledialog

from cryptography.exceptions import InvalidTag

from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.primitives import hashes
from cryptography.exceptions import InvalidTag

from temel_modul import TemelModul


# Şifrelenmiş dosyanın tanımlayıcı bilgisi
MAGIC = b"SGT1"

# Salt ve nonce uzunlukları
SALT_BOYUTU = 16
NONCE_BOYUTU = 12

# PBKDF2 tekrar sayısı
ITERASYON = 600000


def anahtar_turet(parola, salt):
    """Paroladan 32 baytlık AES anahtarı üretir."""

    kdf = PBKDF2HMAC(
        algorithm=hashes.SHA256(),
        length=32,
        salt=salt,
        iterations=ITERASYON
    )

    return kdf.derive(parola.encode("utf-8"))


def dosya_sifrele(veri, parola):
    """Dosya verisini AES-256-GCM ile şifreler."""

    salt = os.urandom(SALT_BOYUTU)
    nonce = os.urandom(NONCE_BOYUTU)

    baslik = MAGIC + salt + nonce
    anahtar = anahtar_turet(parola, salt)

    aes = AESGCM(anahtar)
    sifreli_veri = aes.encrypt(nonce, veri, baslik)

    return baslik + sifreli_veri


def dosya_coz(sifreli_veri, parola):
    """Şifrelenmiş veriyi doğru parola ile çözer."""

    baslik_boyutu = len(MAGIC) + SALT_BOYUTU + NONCE_BOYUTU

    if len(sifreli_veri) < baslik_boyutu + 16:
        raise ValueError("Dosya biçimi geçersiz veya dosya bozuk.")

    if sifreli_veri[:4] != MAGIC:
        raise ValueError("Bu dosya CyberGuard tarafından oluşturulmamış.")

    baslik = sifreli_veri[:baslik_boyutu]

    salt = sifreli_veri[4:20]
    nonce = sifreli_veri[20:32]

    sifreli_icerik = sifreli_veri[baslik_boyutu:]

    anahtar = anahtar_turet(parola, salt)

    aes = AESGCM(anahtar)

    return aes.decrypt(nonce, sifreli_icerik, baslik)


class DosyaSifrelemeModulu(TemelModul):

    ad = "Dosya Şifreleme"
    sorumlu = "Medine"

    def __init__(self):
        self.pencere = None

    def pencere_ac(self):
        """Dosya seçme penceresi için gizli ana pencere oluşturur."""

        self.pencere = tk.Tk()
        self.pencere.withdraw()

    def pencere_kapat(self):
        if self.pencere:
            self.pencere.destroy()
            self.pencere = None

    def calistir(self):

        while True:
            print("\n=== DOSYA ŞİFRELEME ===")
            print("1 - Dosya Şifrele")
            print("2 - Dosya Çöz")
            print("0 - Ana Menüye Dön")

            secim = input("Seçiminiz: ")

            if secim == "1":
                self.sifrele()

            elif secim == "2":
                self.coz()

            elif secim == "0":
                break

            else:
                print("Geçersiz seçim.")

    def sifrele(self):

        try:
            self.pencere_ac()

            dosya_yolu = filedialog.askopenfilename(
                title="Şifrelenecek Dosyayı Seç"
            )

            if not dosya_yolu:
                return

            parola = simpledialog.askstring(
                "Parola",
                "Şifreleme parolasını girin:",
                show="*"
            )

            if not parola:
                return

            parola_tekrar = simpledialog.askstring(
                "Parola Onayı",
                "Parolayı tekrar girin:",
                show="*"
            )

            if parola != parola_tekrar:
                messagebox.showerror(
                    "Hata",
                    "Girilen parolalar eşleşmiyor."
                )
                return

            with open(dosya_yolu, "rb") as dosya:
                veri = dosya.read()

            sifreli_veri = dosya_sifrele(veri, parola)

            cikti_yolu = dosya_yolu + ".enc"

            if os.path.exists(cikti_yolu):
                onay = messagebox.askyesno(
                    "Dosya Mevcut",
                    "Bu dosya zaten var. Üzerine yazılsın mı?"
                )

                if not onay:
                    return

            with open(cikti_yolu, "wb") as dosya:
                dosya.write(sifreli_veri)

            messagebox.showinfo(
                "Başarılı",
                "Dosya başarıyla şifrelendi.\n\n" + cikti_yolu
            )

        except Exception as hata:
            messagebox.showerror("Hata", str(hata))

        finally:
            self.pencere_kapat()

    def coz(self):

        try:
            self.pencere_ac()

            dosya_yolu = filedialog.askopenfilename(
                title="Çözülecek Şifreli Dosyayı Seç",
                filetypes=[("Şifreli Dosyalar", "*.enc"), ("Tüm Dosyalar", "*.*")]
            )

            if not dosya_yolu:
                return

            parola = simpledialog.askstring(
                "Parola",
                "Dosyanın parolasını girin:",
                show="*"
            )

            if not parola:
                return

            with open(dosya_yolu, "rb") as dosya:
                sifreli_veri = dosya.read()

            cozulmus_veri = dosya_coz(sifreli_veri, parola)

            if dosya_yolu.endswith(".enc"):
                cikti_yolu = dosya_yolu[:-4]
            else:
                cikti_yolu = dosya_yolu + ".cozulmus"

            if os.path.exists(cikti_yolu):
                onay = messagebox.askyesno(
                    "Dosya Mevcut",
                    "Bu dosya zaten var. Üzerine yazılsın mı?"
                )

                if not onay:
                    return

            with open(cikti_yolu, "wb") as dosya:
                dosya.write(cozulmus_veri)

            messagebox.showinfo(
                "Başarılı",
                "Dosya başarıyla çözüldü.\n\n" + cikti_yolu
            )

        except InvalidTag:
            messagebox.showerror(
                "Şifre Çözülemedi",
                "Parola yanlış veya dosya bozulmuş."
            )

        except Exception as hata:
            messagebox.showerror("Hata", str(hata))

        finally:
            self.pencere_kapat()
