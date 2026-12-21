from moduller.dosya_butunlugu.kurtarma import (
    manifest_olustur, eslik_olustur, kurtar, bayrak_bitleri,
)
from moduller.dosya_butunlugu.modul import DosyaButunluguModulu

VERI = ("Bu bir test metnidir. " * 2000).encode("utf-8")


def test_saglam_dosyada_butun_bayraklar_1():
    m = manifest_olustur(VERI)
    assert bayrak_bitleri(VERI, m) == [1] * m["parca_sayisi"]


def test_yuzde_80_gelirse_saglam_kisim_kurtarilir():
    m = manifest_olustur(VERI)
    gelen = VERI[: int(len(VERI) * 0.8)]
    sonuc = kurtar(gelen, m)
    assert sonuc["saglam_oran"] >= 0.78
    ilk_eksik = sonuc["eksik_parcalar"][0]
    boyut = m["parca_boyutu"]
    assert sonuc["veri"][: ilk_eksik * boyut] == VERI[: ilk_eksik * boyut]
    assert not sonuc["tamamen_duzeldi"]


def test_tek_bit_bozulmasi_onarilir():
    m = manifest_olustur(VERI)
    bozuk = bytearray(VERI)
    bozuk[5000] ^= 0b00010000
    sonuc = kurtar(bytes(bozuk), m)
    assert sonuc["ilk_bayraklar"].count(0) == 1
    assert sonuc["tamamen_duzeldi"]


def test_eslik_ile_sondaki_yuzde_20_geri_gelir():
    m = manifest_olustur(VERI)
    eslik = eslik_olustur(VERI)
    gelen = VERI[: int(len(VERI) * 0.8)]
    sonuc = kurtar(gelen, m, eslik=eslik)
    assert sonuc["tamamen_duzeldi"]
    assert sonuc["veri"] == VERI


def test_kurcalanmis_manifest_reddedilir(tmp_path):
    modul = DosyaButunluguModulu()
    modul.ANAHTAR_YOLU = tmp_path / "gizli.key"
    m = manifest_olustur(VERI, imzala=modul.imza_hesapla)
    m["parca_hashleri"][0] = "0" * 64
    try:
        kurtar(VERI, m, imza_kontrol=modul.imza_hesapla)
        assert False, "kurcalanma yakalanmadı"
    except ValueError:
        pass