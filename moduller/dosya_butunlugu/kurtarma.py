import hashlib
import math

PARCA_BOYUTU = 1024  # her parça 1 KB
GRUP_BOYUTU = 4      # her 4 parça için 1 eşlik parçası (%25 fazladan veri)


def sha256(veri):
    return hashlib.sha256(veri).hexdigest()


def parcalara_bol(veri, parca_boyutu=PARCA_BOYUTU):
    return [veri[i:i + parca_boyutu] for i in range(0, len(veri), parca_boyutu)]
def manifest_olustur(veri, parca_boyutu=PARCA_BOYUTU, imzala=None):
    parcalar = parcalara_bol(veri, parca_boyutu)
    manifest = {
        "toplam_boyut": len(veri),
        "parca_boyutu": parca_boyutu,
        "parca_sayisi": len(parcalar),
        "dosya_hash": sha256(veri),
        "parca_hashleri": [sha256(p) for p in parcalar],
    }
    if imzala:
        manifest["signature"] = imzala(manifest)
    return manifest


def _xor(a, b):
    uzun = max(len(a), len(b))
    a = a.ljust(uzun, b"\0")
    b = b.ljust(uzun, b"\0")
    return bytes(x ^ y for x, y in zip(a, b))


def grup_numarasi(parca_no, parca_sayisi, grup_boyutu=GRUP_BOYUTU):
    grup_sayisi = math.ceil(parca_sayisi / grup_boyutu)
    return parca_no % grup_sayisi


def eslik_olustur(veri, parca_boyutu=PARCA_BOYUTU, grup_boyutu=GRUP_BOYUTU):
    parcalar = parcalara_bol(veri, parca_boyutu)
    grup_sayisi = math.ceil(len(parcalar) / grup_boyutu)
    eslik = [b""] * grup_sayisi
    for i, p in enumerate(parcalar):
        g = grup_numarasi(i, len(parcalar), grup_boyutu)
        eslik[g] = _xor(eslik[g], p)
    return eslik
def bayrak_bitleri(gelen, manifest):
    boyut = manifest["parca_boyutu"]
    bayraklar = []
    for i, beklenen in enumerate(manifest["parca_hashleri"]):
        parca = gelen[i * boyut:(i + 1) * boyut]
        bayraklar.append(1 if parca and sha256(parca) == beklenen else 0)
    return bayraklar


def tek_bit_onar(parca, beklenen_hash):
    dizi = bytearray(parca)
    for bayt_no in range(len(dizi)):
        for bit_no in range(8):
            dizi[bayt_no] ^= (1 << bit_no)
            if sha256(bytes(dizi)) == beklenen_hash:
                return bytes(dizi)
            dizi[bayt_no] ^= (1 << bit_no)
    return None


def eslikten_geri_getir(parcalar, eslik, manifest, grup_boyutu=GRUP_BOYUTU):
    n = manifest["parca_sayisi"]
    boyut = manifest["parca_boyutu"]
    getirilen = []
    for g in range(len(eslik)):
        uyeler = [i for i in range(n) if grup_numarasi(i, n, grup_boyutu) == g]
        eksikler = [i for i in uyeler if parcalar[i] is None]
        if len(eksikler) != 1:
            continue
        sonuc = eslik[g]
        for i in uyeler:
            if parcalar[i] is not None:
                sonuc = _xor(sonuc, parcalar[i])
        e = eksikler[0]
        gercek_uzunluk = min(boyut, manifest["toplam_boyut"] - e * boyut)
        sonuc = sonuc[:gercek_uzunluk]
        if sha256(sonuc) == manifest["parca_hashleri"][e]:
            parcalar[e] = sonuc
            getirilen.append(e)
    return getirilen
def kurtar(gelen, manifest, eslik=None, imza_kontrol=None):
    if imza_kontrol is not None:
        kopya = dict(manifest)
        imza = kopya.pop("signature", "")
        if imza != imza_kontrol(kopya):
            raise ValueError("Manifest kurcalanmış, kurtarmaya güvenilemez!")

    boyut = manifest["parca_boyutu"]
    n = manifest["parca_sayisi"]
    bayraklar = bayrak_bitleri(gelen, manifest)

    parcalar = []
    bit_onarilan = []
    for i in range(n):
        if bayraklar[i]:
            parcalar.append(gelen[i * boyut:(i + 1) * boyut])
            continue
        parca = gelen[i * boyut:(i + 1) * boyut]
        beklenen_uzunluk = min(boyut, manifest["toplam_boyut"] - i * boyut)
        onarilmis = None
        if len(parca) == beklenen_uzunluk:
            onarilmis = tek_bit_onar(parca, manifest["parca_hashleri"][i])
        if onarilmis is not None:
            bit_onarilan.append(i)
        parcalar.append(onarilmis)

    eslikle_gelen = []
    if eslik is not None:
        eslikle_gelen = eslikten_geri_getir(parcalar, eslik, manifest)

    eksik = [i for i, p in enumerate(parcalar) if p is None]
    son_bayraklar = [0 if p is None else 1 for p in parcalar]

    cikti = b"".join(
        p if p is not None else b"\0" * min(boyut, manifest["toplam_boyut"] - i * boyut)
        for i, p in enumerate(parcalar)
    )

    return {
        "veri": cikti,
        "ilk_bayraklar": bayraklar,
        "son_bayraklar": son_bayraklar,
        "bit_cevirerek_onarilan": bit_onarilan,
        "eslikle_geri_getirilen": eslikle_gelen,
        "eksik_parcalar": eksik,
        "saglam_oran": sum(son_bayraklar) / n if n else 1.0,
        "tamamen_duzeldi": not eksik and sha256(cikti) == manifest["dosya_hash"],
    }