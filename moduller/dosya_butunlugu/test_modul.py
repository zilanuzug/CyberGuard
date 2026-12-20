from moduller.dosya_butunlugu.modul import DosyaButunluguModulu, Severity


def hazirla(tmp_path):
    """Her test için geçici bir klasör ve ayrı bir modül hazırlar."""
    klasor = tmp_path / "test_klasor"
    klasor.mkdir()
    (klasor / "a.txt").write_text("merhaba", encoding="utf-8")
    (klasor / "b.txt").write_text("dunya", encoding="utf-8")

    modul = DosyaButunluguModulu()
    modul.BASELINE_YOLU = tmp_path / "baseline.json"
    modul.ANAHTAR_YOLU = tmp_path / "gizli.key"
    return modul, klasor


def test_hash_dogru_hesaplaniyor(tmp_path):
    dosya = tmp_path / "x.txt"
    dosya.write_bytes(b"abc")
    modul = DosyaButunluguModulu()
    beklenen = "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad"
    assert modul.sha256_dosya(dosya) == beklenen


def test_temiz_klasorde_bulgu_yok(tmp_path):
    modul, klasor = hazirla(tmp_path)
    eski = modul.tara_klasor(klasor)
    yeni = modul.tara_klasor(klasor)
    assert modul.karsilastir(eski, yeni) == []


def test_degisiklikler_yakalaniyor(tmp_path):
    modul, klasor = hazirla(tmp_path)
    eski = modul.tara_klasor(klasor)

    (klasor / "a.txt").write_text("degisti", encoding="utf-8")
    (klasor / "b.txt").unlink()
    (klasor / "c.txt").write_text("yeni", encoding="utf-8")

    bulgular = modul.karsilastir(eski, modul.tara_klasor(klasor))
    sonuc = {b.dosya: b.seviye for b in bulgular}

    assert sonuc == {
        "a.txt": Severity.TEHLIKELI,
        "b.txt": Severity.UYARI,
        "c.txt": Severity.UYARI,
    }


def test_imza_dogruysa_kontrol_calisir(tmp_path, capsys):
    modul, klasor = hazirla(tmp_path)
    modul.baseline_olustur(klasor)
    modul.kontrol_et(klasor)
    assert "İmza doğru" in capsys.readouterr().out


def test_kurcalanmis_baseline_yakalaniyor(tmp_path, capsys):
    modul, klasor = hazirla(tmp_path)
    modul.baseline_olustur(klasor)

    metin = modul.BASELINE_YOLU.read_text(encoding="utf-8")
    metin = metin.replace('"a.txt": "', '"a.txt": "0')
    modul.BASELINE_YOLU.write_text(metin, encoding="utf-8")

    modul.kontrol_et(klasor)
    assert "kurcalanmış" in capsys.readouterr().out