# bit_islemleri.py
# Metni bitlere, bitleri tekrar metne çeviren yardımcı fonksiyonlar.

BITIS_ISARETI = "###SON###"


def mesaji_bitlere_cevir(mesaj):
    """Mesajın sonuna bitiş işaretini ekler ve 0-1'lerden oluşan bir metne çevirir."""
    tam_mesaj = mesaj + BITIS_ISARETI
    baytlar = tam_mesaj.encode("utf-8")
    bitler = ""
    for bayt in baytlar:
        bitler = bitler + format(bayt, "08b")
    return bitler


def bitleri_mesaja_cevir(bitler):
    """0-1'lerden oluşan metni tekrar mesaja çevirir. Bitiş işareti yoksa None döndürür."""
    baytlar = bytearray()
    for i in range(0, len(bitler) - 7, 8):
        sekizli = bitler[i:i + 8]
        baytlar.append(int(sekizli, 2))

    isaret = BITIS_ISARETI.encode("utf-8")
    konum = baytlar.find(isaret)
    if konum == -1:
        return None
    return baytlar[:konum].decode("utf-8") 