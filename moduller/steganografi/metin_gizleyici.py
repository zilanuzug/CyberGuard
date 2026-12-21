from moduller.steganografi.gizleyici import Gizleyici
from moduller.steganografi.bit_islemleri import mesaji_bitlere_cevir, bitleri_mesaja_cevir

SIFIR = "​"   # görünmez karakter: 0 biti
BIR = "‌"     # görünmez karakter: 1 biti


class MetinGizleyici(Gizleyici):
    """Metin dosyasına görünmez karakterlerle mesaj gizler ve geri okur."""

    def gizle(self, dosya_yolu, mesaj, cikti_yolu):
        if mesaj == "":
            raise ValueError("Mesaj boş olamaz!")

        with open(dosya_yolu, "r", encoding="utf-8") as dosya:
            metin = dosya.read()

        bitler = mesaji_bitlere_cevir(mesaj)

        gizli = ""
        for bit in bitler:
            if bit == "0":
                gizli = gizli + SIFIR
            else:
                gizli = gizli + BIR

        konum = metin.find(" ")
        if konum == -1:
            konum = len(metin)
        yeni_metin = metin[:konum] + gizli + metin[konum:]

        with open(cikti_yolu, "w", encoding="utf-8") as dosya:
            dosya.write(yeni_metin)
        return cikti_yolu

    def cikar(self, dosya_yolu):
        with open(dosya_yolu, "r", encoding="utf-8") as dosya:
            metin = dosya.read()

        bitler = ""
        for karakter in metin:
            if karakter == SIFIR:
                bitler = bitler + "0"
            elif karakter == BIR:
                bitler = bitler + "1"

        return bitleri_mesaja_cevir(bitler)
    
    