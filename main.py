# Her kişi kendi modülünü bitirince buraya bir "import" satırı ekleyecek.
# Örnek: from moduller.steganografi.modul import SteganografiModulu

# Menüdeki modüllerin listesi. Her kişi buraya kendi modülünü ekleyecek.
# Örnek: SteganografiModulu(),

from moduller.dosya_butunlugu.modul import DosyaButunluguModulu

moduller = [
    DosyaButunluguModulu(),
]


def menu_goster():
    """Ana menüyü ekrana yazar."""
    print()
    print("=== Bilgi Bütünlüğü Kontrol ve Güvenlik Araçları ===")
    numara = 1
    for modul in moduller:
        print(numara, ")", modul.ad)
        numara = numara + 1
    print("0 ) Çıkış")


while True:
    menu_goster()
    secim = input("Seçiminiz: ")

    if secim == "0":
        print("Güle güle!")
        break

    if secim.isdigit() and 1 <= int(secim) <= len(moduller):
        secilen = moduller[int(secim) - 1]
        secilen.calistir()
    else:
        print("Geçersiz seçim, tekrar deneyin.")