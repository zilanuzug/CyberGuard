import pytest
from cryptography.exceptions import InvalidTag

from core.base import Severity
from tools.encryption_tool import (EncryptionTool, decrypt_bytes,
                                   encrypt_bytes)


def test_roundtrip_bytes():
    data = "gizli veri çğşıöü".encode()
    assert decrypt_bytes(encrypt_bytes(data, "parola123"), "parola123") == data


def test_unique_salt_and_nonce():
    assert encrypt_bytes(b"x", "p") != encrypt_bytes(b"x", "p")


def test_wrong_password():
    blob = encrypt_bytes(b"x", "dogru")
    with pytest.raises(InvalidTag):
        decrypt_bytes(blob, "yanlis")


@pytest.mark.parametrize("index", [10, 25, 40, -1])  # tuz, nonce, veri, tag
def test_tampered_byte(index):
    blob = bytearray(encrypt_bytes(b"x" * 50, "p"))
    blob[index] ^= 1
    with pytest.raises(InvalidTag):
        decrypt_bytes(bytes(blob), "p")


def test_not_our_file():
    with pytest.raises(ValueError):
        decrypt_bytes(b"baska bir dosya icerigi" * 5, "p")


def test_file_roundtrip(tmp_path):
    f = tmp_path / "not.txt"
    original = bytes(range(256)) * 100
    f.write_bytes(original)

    t = EncryptionTool()
    t.run("sifrele", str(f), password="Guclu-Parola-1")
    assert t.report().status == Severity.OK
    enc = tmp_path / "not.txt.enc"
    assert enc.exists() and f.exists()  # orijinal silinmedi

    f.unlink()
    t.run("coz", str(enc), password="Guclu-Parola-1")
    assert t.report().status == Severity.OK
    assert f.read_bytes() == original


def test_file_wrong_password(tmp_path):
    f = tmp_path / "a.txt"
    f.write_text("merhaba")
    t = EncryptionTool()
    t.run("sifrele", str(f), password="dogru-parola")
    f.unlink()
    t.run("coz", str(tmp_path / "a.txt.enc"), password="yanlis")
    r = t.report()
    assert r.status == Severity.CRITICAL
    assert not f.exists()


def test_missing_file(tmp_path):
    t = EncryptionTool()
    t.run("sifrele", str(tmp_path / "yok.txt"), password="x")
    assert t.report().status == Severity.CRITICAL


def test_no_overwrite_by_default(tmp_path):
    f = tmp_path / "a.txt"
    f.write_text("v1")
    (tmp_path / "a.txt.enc").write_bytes(b"eski")
    t = EncryptionTool()
    t.run("sifrele", str(f), password="Guclu-Parola-1")
    assert t.report().status == Severity.WARNING
    assert (tmp_path / "a.txt.enc").read_bytes() == b"eski"


def test_password_not_in_report(tmp_path):
    f = tmp_path / "a.txt"
    f.write_text("x")
    t = EncryptionTool()
    t.run("sifrele", str(f), password="COK-GIZLI-PAROLA")
    text = " ".join(x.title + x.detail for x in t.report().findings)
    assert "COK-GIZLI-PAROLA" not in text
