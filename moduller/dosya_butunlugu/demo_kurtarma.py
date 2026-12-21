from moduller.dosya_butunlugu.kurtarma import manifest_olustur, eslik_olustur, kurtar


def bayrak_yaz(bayraklar):
    return "".join(str(b) for b in bayraklar)


def main():
    satirlar = [f"{i:04d}. satir: CyberGuard dosya butunlugu demosu.\n" for i in range(1, 501)]
    veri = "".join(satirlar).encode("utf-8")
    manifest = manifest_olustur(veri)
    eslik = eslik_olustur(veri)
    print(f"Dosya: {len(veri)} bayt, {manifest['parca_sayisi']} parça\n")

    gelen = veri[: int(len(veri) * 0.8)]
    s = kurtar(gelen, manifest)
    print("SENARYO 1: Verinin %80'i geldi, bağlantı koptu")
    print("  Bayrak bitleri :", bayrak_yaz(s["son_bayraklar"]))
    print(f"  Kurtarılan     : %{s['saglam_oran'] * 100:.0f} (sağlamlığı hash ile kanıtlı)")
    print("  Tekrar istenecek parçalar:", s["eksik_parcalar"])
    print("  Kurtarılan son satır:", s["veri"].rstrip(b"\0").decode().splitlines()[-2])
    print()

    bozuk = bytearray(veri)
    bozuk[3000] ^= 0b00000100
    s = kurtar(bytes(bozuk), manifest)
    print("SENARYO 2: Yolda 1 bit bozuldu")
    print("  İlk bayraklar  :", bayrak_yaz(s["ilk_bayraklar"]))
    print("  Bit çevirerek onarılan parça:", s["bit_cevirerek_onarilan"])
    print("  Dosya tamamen düzeldi mi?", s["tamamen_duzeldi"])
    print()

    s = kurtar(gelen, manifest, eslik=eslik)
    print("SENARYO 3: %80 geldi + önceden %25 eşlik verisi gönderilmişti")
    print("  Eşlikle geri getirilen parçalar:", s["eslikle_geri_getirilen"])
    print("  Bayrak bitleri :", bayrak_yaz(s["son_bayraklar"]))
    print("  Dosya tamamen düzeldi mi?", s["tamamen_duzeldi"])


if __name__ == "__main__":
    main()