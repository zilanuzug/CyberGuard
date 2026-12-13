from PIL import Image
from moduller.steganografi.gizleyici import Gizleyici
from moduller.steganografi.bit_islemleri import mesaji_bitlere_cevir, bitleri_mesaja_cevir
import os

EN_FAZLA_BIT = 1000000  # Mesaj yoksa en fazla bu kadar bit okuyup vazgeç.
class ResimGizleyici(Gizleyici):
    """Resmin piksellerine (LSB yöntemiyle) mesaj gizler ve geri okur."""

    def gizle(self, dosya_yolu, mesaj, cikti_yolu):
        resim = Image.open(dosya_yolu).convert("RGB")
        genislik, yukseklik = resim.size
        if mesaj == "":
            raise ValueError("Mesaj boş olamaz!")
        if not cikti_yolu.lower().endswith(".png"):
            cikti_yolu = os.path.splitext(cikti_yolu)[0] + ".png"  #png'ye çevrilir.

        bitler = mesaji_bitlere_cevir(mesaj)
        if len(bitler) > EN_FAZLA_BIT:
            raise ValueError("Mesaj çok uzun! En fazla yaklaşık 125.000 karakter gizlenebilir.")        
        if len(bitler) > genislik * yukseklik * 3:
            raise ValueError("Mesaj bu resme sığmıyor!")

        sira = 0
        for y in range(yukseklik):
            for x in range(genislik):
                if sira >= len(bitler):
                    break
                renkler = list(resim.getpixel((x, y)))  #[14, 34, 22]değiştirilebilir
                for k in range(3):
                    if sira < len(bitler):
                        bit = int(bitler[sira])
                        renkler[k] = (renkler[k] & 254) | bit
                        sira = sira + 1
                resim.putpixel((x, y), tuple(renkler))
            if sira >= len(bitler):
                break

        resim.save(cikti_yolu, "PNG")
        return cikti_yolu
    

    def cikar(self, dosya_yolu):
        resim = Image.open(dosya_yolu).convert("RGB")
        genislik, yukseklik = resim.size
        isaret_bitleri = mesaji_bitlere_cevir("")

        bitler = ""
        for y in range(yukseklik):
            for x in range(genislik):
                for renk in resim.getpixel((x, y)):   #list'e gerek yok
                    bitler = bitler + str(renk & 1)
                    if len(bitler) % 8 == 0 and bitler.endswith(isaret_bitleri):
                        return bitleri_mesaja_cevir(bitler)
                    if len(bitler) > EN_FAZLA_BIT:
                        return None
        return None
    