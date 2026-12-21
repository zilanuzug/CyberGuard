import base64
import hashlib

from cryptography.fernet import Fernet, InvalidToken


def _anahtar_uret(parola):
    """Paroladan Fernet'in istediği 32 baytlık anahtarı üretir."""
    ozet = hashlib.sha256(parola.encode("utf-8")).digest()
    return base64.urlsafe_b64encode(ozet)


def sifrele(mesaj, parola):
    """Mesajı parolayla şifreler, şifreli metni döndürür."""
    anahtar = _anahtar_uret(parola)
    sifreli = Fernet(anahtar).encrypt(mesaj.encode("utf-8"))
    return sifreli.decode("utf-8")


def coz(sifreli_mesaj, parola):
    """Şifreli metni parolayla çözer. Parola yanlışsa hata verir."""
    anahtar = _anahtar_uret(parola)
    try:
        cozulmus = Fernet(anahtar).decrypt(sifreli_mesaj.encode("utf-8"))
    except InvalidToken:
        raise ValueError("Parola yanlış veya mesaj şifreli değil!")
    return cozulmus.decode("utf-8")