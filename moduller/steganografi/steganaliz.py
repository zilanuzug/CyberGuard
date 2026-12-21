from PIL import Image, ImageChops


def beyazlat(deger):
    """Fark varsa (0'dan büyükse) beyaz yap, yoksa siyah bırak."""
    if deger > 0:
        return 255
    return 0


class ResimKarsilastirici:
    """Orijinal resim ile şüpheli resmi karşılaştırıp gizli veri izi arar."""

    def karsilastir(self, orijinal_yolu, supheli_yolu, fark_resmi_yolu):
        orijinal = Image.open(orijinal_yolu).convert("RGB")
        supheli = Image.open(supheli_yolu).convert("RGB")

        if orijinal.size != supheli.size:
            return "Resimlerin boyutları farklı, karşılaştırılamaz."

        fark = ImageChops.difference(orijinal, supheli)

        genislik, yukseklik = orijinal.size
        toplam = genislik * yukseklik * 3
        histogram = fark.histogram()
        degismeyen = histogram[0] + histogram[256] + histogram[512]
        degisen = toplam - degismeyen

        uclar = fark.getextrema()
        en_buyuk = max(uclar[0][1], uclar[1][1], uclar[2][1])

        bolge = fark.getbbox()

        fark.point(beyazlat).save(fark_resmi_yolu, "PNG")

        rapor = "--- Resim Steganaliz Raporu ---\n"
        rapor = rapor + "Toplam renk değeri: " + str(toplam) + "\n"
        rapor = rapor + "Değişen renk değeri: " + str(degisen) + "\n"
        rapor = rapor + "En büyük renk farkı: " + str(en_buyuk) + "\n"
        rapor = rapor + "Değişikliklerin bölgesi: " + str(bolge) + "\n"
        rapor = rapor + "Fark resmi: " + fark_resmi_yolu + "\n"

        if degisen == 0:
            rapor = rapor + "SONUÇ: Resimler birebir aynı. Gizli veri izi yok."
        elif en_buyuk == 1:
            rapor = rapor + "SONUÇ: ŞÜPHELİ! Farklar sadece 1 birim. Bu, LSB steganografisinin tipik izidir."
        else:
            rapor = rapor + "SONUÇ: Resim değiştirilmiş, ama LSB'ye benzemiyor (düzenleme veya sıkıştırma olabilir)."

        return rapor
    