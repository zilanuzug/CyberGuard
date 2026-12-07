"""Modül 2: Dosya şifreleme (AES-256-GCM + PBKDF2-HMAC-SHA256).

Şifreli dosya formatı:
    MAGIC (4 bayt) | tuz (16 bayt) | nonce (12 bayt) | şifreli veri + tag
İlk 32 bayt (başlık) GCM'ye "associated data" olarak verilir; başlık
değiştirilirse çözme InvalidTag ile başarısız olur.

Güvenlik kuralları:
  - Tuz ve nonce her şifrelemede os.urandom ile yeniden üretilir.
  - Parola ve anahtar hiçbir zaman log'a, ekrana veya rapora yazılmaz.
  - Orijinal dosya silinmez veya üzerine yazılmaz.
"""
import os
from getpass import getpass
from pathlib import Path

from cryptography.exceptions import InvalidTag
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC

from core.base import Finding, SecurityTool, Severity

MAGIC = b"SGT1"
SALT_LEN = 16
NONCE_LEN = 12
HEADER_LEN = len(MAGIC) + SALT_LEN + NONCE_LEN  # 32
KDF_ITERATIONS = 600_000  # OWASP önerisi (PBKDF2-HMAC-SHA256)
MIN_PASSWORD_LEN = 8
SUFFIX = ".enc"


# ---------- Saf fonksiyonlar (bayt seviyesi) ----------

def derive_key(password: str, salt: bytes) -> bytes:
    """Paroladan 32 baytlık AES anahtarı türetir (bilerek yavaş)."""
    kdf = PBKDF2HMAC(algorithm=hashes.SHA256(), length=32,
                     salt=salt, iterations=KDF_ITERATIONS)
    return kdf.derive(password.encode("utf-8"))


def encrypt_bytes(data: bytes, password: str) -> bytes:
    salt, nonce = os.urandom(SALT_LEN), os.urandom(NONCE_LEN)
    header = MAGIC + salt + nonce
    key = derive_key(password, salt)
    return header + AESGCM(key).encrypt(nonce, data, header)


def decrypt_bytes(blob: bytes, password: str) -> bytes:
    """Yanlış parola veya değiştirilmiş veri için InvalidTag fırlatır."""
    if len(blob) < HEADER_LEN + 16 or blob[:4] != MAGIC:
        raise ValueError("Bu dosya bu program tarafından şifrelenmemiş")
    header = blob[:HEADER_LEN]
    salt = blob[4:4 + SALT_LEN]
    nonce = blob[4 + SALT_LEN:HEADER_LEN]
    key = derive_key(password, salt)
    return AESGCM(key).decrypt(nonce, blob[HEADER_LEN:], header)


# ---------- Dosya seviyesi ----------

def _safe_write(out: Path, data: bytes) -> None:
    """Önce geçici dosyaya yazar, başarılıysa asıl adına taşır."""
    tmp = out.with_name(out.name + ".tmp")
    try:
        tmp.write_bytes(data)
        os.replace(tmp, out)
    finally:
        if tmp.exists():
            tmp.unlink()


def encrypt_file(path: str, password: str) -> Path:
    src = Path(path)
    out = src.with_name(src.name + SUFFIX)
    _safe_write(out, encrypt_bytes(src.read_bytes(), password))
    return out


def decrypt_file(path: str, password: str) -> Path:
    src = Path(path)
    try:
        data = decrypt_bytes(src.read_bytes(), password)
    except InvalidTag:
        raise ValueError("Parola yanlış ya da dosya bozulmuş") from None
    if src.suffix == SUFFIX:
        out = src.with_suffix("")
    else:
        out = src.with_name(src.name + ".decrypted")
    _safe_write(out, data)
    return out


# ---------- SecurityTool sınıfı ----------

class EncryptionTool(SecurityTool):
    name = "Dosya Şifreleme"

    def _add(self, title: str, detail: str, severity: Severity) -> None:
        self._findings.append(Finding(title, detail, severity))

    def run(self, mode: str, path: str, password: str | None = None,
            overwrite: bool = False) -> None:
        """mode: 'sifrele' veya 'coz'.

        password verilmezse getpass ile sorulur (CLI kullanımı).
        Çıktı dosyası zaten varsa overwrite=True olmadıkça dokunulmaz.
        """
        self._findings.clear()
        src = Path(path)

        if mode not in ("sifrele", "coz"):
            self._add("Geçersiz işlem", f"Bilinmeyen mod: {mode}",
                      Severity.WARNING)
            return
        if not src.is_file():
            self._add("Dosya bulunamadı", src.name, Severity.CRITICAL)
            return

        try:
            if mode == "sifrele":
                self._encrypt(src, password, overwrite)
            else:
                self._decrypt(src, password, overwrite)
        except PermissionError:
            self._add("İzin hatası", f"{src.name} okunamadı/yazılamadı",
                      Severity.CRITICAL)
        except OSError as e:
            self._add("Dosya hatası", e.strerror or "Bilinmeyen hata",
                      Severity.CRITICAL)

    # -- iç yardımcılar (kapsülleme) --

    def _encrypt(self, src: Path, password, overwrite: bool) -> None:
        out = src.with_name(src.name + SUFFIX)
        if out.exists() and not overwrite:
            self._add("Çıktı dosyası zaten var",
                      f"{out.name} üzerine yazılmadı", Severity.WARNING)
            return

        if password is None:
            password = getpass("Parola: ")
            if password != getpass("Parolayı tekrar girin: "):
                self._add("Parolalar eşleşmedi", "İşlem iptal edildi",
                          Severity.WARNING)
                return
        if not password:
            self._add("Boş parola", "İşlem iptal edildi", Severity.CRITICAL)
            return

        size = src.stat().st_size
        encrypt_file(str(src), password)
        self._add("Dosya şifrelendi",
                  f"{src.name} ({size} bayt) -> {out.name}; AES-256-GCM, "
                  f"PBKDF2-HMAC-SHA256, {KDF_ITERATIONS:,} yineleme",
                  Severity.OK)
        if len(password) < MIN_PASSWORD_LEN:
            self._add("Zayıf parola",
                      f"Parola {MIN_PASSWORD_LEN} karakterden kısa; "
                      "daha uzun bir parola seçin", Severity.WARNING)
        self._add("Orijinal dosya duruyor",
                  "Şifreleme sonrası orijinali kendiniz güvenle silin",
                  Severity.OK)

    def _decrypt(self, src: Path, password, overwrite: bool) -> None:
        out = (src.with_suffix("") if src.suffix == SUFFIX
               else src.with_name(src.name + ".decrypted"))
        if out.exists() and not overwrite:
            self._add("Çıktı dosyası zaten var",
                      f"{out.name} üzerine yazılmadı", Severity.WARNING)
            return
        if password is None:
            password = getpass("Parola: ")
        try:
            out = decrypt_file(str(src), password)
        except ValueError as e:
            self._add("Çözme başarısız", str(e), Severity.CRITICAL)
            return
        self._add("Dosya çözüldü", f"{src.name} -> {out.name}", Severity.OK)
