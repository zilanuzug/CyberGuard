import hashlib
import hmac
import json
import secrets
from dataclasses import dataclass
from datetime import datetime
from enum import Enum
from pathlib import Path

from temel_modul import TemelModul
from moduller.dosya_butunlugu.kurtarma import manifest_olustur, eslik_olustur, kurtar


class Severity(Enum):
    BILGI = "Bilgi"
    UYARI = "Uyarı"
    TEHLIKELI = "Tehlikeli"


@dataclass
class Finding:
    baslik: str
    seviye: Severity
    dosya: str
    aciklama: str


class DosyaButunluguModulu(TemelModul):
    ad = "Dosya Bütünlüğü Kontrolü"
    sorumlu = "Tuba"

    MODUL_KLASORU = Path(__file__).parent
    BASELINE_YOLU = MODUL_KLASORU / "baseline.json"
    ANAHTAR_YOLU = MODUL_KLASORU / "gizli.key"

    def anahtar_al(self):
        if not self.ANAHTAR_YOLU.exists():
            self.ANAHTAR_YOLU.write_bytes(secrets.token_bytes(32))
        return self.ANAHTAR_YOLU.read_bytes()

    def imza_hesapla(self, veri):
        metin = json.dumps(veri, sort_keys=True, ensure_ascii=False).encode("utf-8")
        return hmac.new(self.anahtar_al(), metin, hashlib.sha256).hexdigest()

    def sha256_dosya(self, yol):
        h = hashlib.sha256()
        with open(yol, "rb") as f:
            while True:
                parca = f.read(65536)
                if not parca:
                    break
                h.update(parca)
        return h.hexdigest()

    def tara_klasor(self, klasor_yolu):
        klasor = Path(klasor_yolu)
        defter = {}
        for p in klasor.rglob("*"):
            if p.is_file():
                defter[p.relative_to(klasor).as_posix()] = self.sha256_dosya(p)
        return defter

    def baseline_olustur(self, klasor):
        veri = {
            "created": datetime.now().isoformat(timespec="seconds"),
            "root": str(Path(klasor).resolve()),
            "files": self.tara_klasor(klasor),
        }
        veri["signature"] = self.imza_hesapla(veri)
        with open(self.BASELINE_YOLU, "w", encoding="utf-8") as f:
            json.dump(veri, f, indent=2, ensure_ascii=False)
        print(f"Baseline oluşturuldu ve imzalandı: {len(veri['files'])} dosya.")

    def karsilastir(self, eski, yeni):
        bulgular = []
        for yol in eski:
            if yol not in yeni:
                bulgular.append(Finding("Dosya silindi", Severity.UYARI, yol,
                                        "Baseline'da vardı, şimdi yok."))
        for yol in yeni:
            if yol not in eski:
                bulgular.append(Finding("Yeni dosya eklendi", Severity.UYARI, yol,
                                        "Baseline'da yoktu, sonradan eklendi."))
        for yol in eski:
            if yol in yeni and eski[yol] != yeni[yol]:
                bulgular.append(Finding("Dosya değiştirildi", Severity.TEHLIKELI, yol,
                                        "Parmak izi (hash) farklı."))
        return bulgular

    def kontrol_et(self, klasor):
        if not self.BASELINE_YOLU.exists():
            print("Önce baseline oluşturmalısınız (seçenek 1).")
            return

        with open(self.BASELINE_YOLU, encoding="utf-8") as f:
            baseline = json.load(f)

        kayitli_imza = baseline.pop("signature", "")
        if not hmac.compare_digest(kayitli_imza, self.imza_hesapla(baseline)):
            print("[Tehlikeli] Baseline kurcalanmış! İmza tutmuyor, kontrol durduruldu.")
            return

        bulgular = self.karsilastir(baseline["files"], self.tara_klasor(klasor))
        if not bulgular:
            print("İmza doğru. Değişiklik yok, klasör temiz.")
        for b in bulgular:
            print(f"[{b.seviye.value}] {b.baslik}: {b.dosya}")

        

    def kurtarma_demosu(self):
        yol = Path(input("Kurtarma denenecek dosya: "))
        if not yol.is_file():
            print("Böyle bir dosya yok, yolu kontrol edin.")
            return

        veri = yol.read_bytes()
        manifest = manifest_olustur(veri, imzala=self.imza_hesapla)
        eslik = eslik_olustur(veri)

        oran = int(input("Dosyanın yüzde kaçı ulaşsın? (örn. 80): "))
        gelen = veri[: len(veri) * oran // 100]
        print(f"Gönderim yarıda kesildi: {len(gelen)} / {len(veri)} bayt ulaştı.")

        sonuc = kurtar(gelen, manifest, imza_kontrol=self.imza_hesapla)
        bayraklar = "".join(str(b) for b in sonuc["son_bayraklar"])
        print("Bayrak bitleri:", bayraklar)
        print(f"Eşliksiz kurtarılan: %{sonuc['saglam_oran'] * 100:.0f}")

        sonuc = kurtar(gelen, manifest, eslik=eslik, imza_kontrol=self.imza_hesapla)
        print(f"Eşlik verisiyle kurtarılan: %{sonuc['saglam_oran'] * 100:.0f}")

        cikti_yolu = yol.with_name("kurtarilan_" + yol.name)
        cikti_yolu.write_bytes(sonuc["veri"])
        print("Kurtarılan dosya kaydedildi:", cikti_yolu)
        if sonuc["tamamen_duzeldi"]:
            print("Dosya orijinaliyle birebir aynı, tamamen düzeldi!")
        else:
            print("Tekrar istenmesi gereken parçalar:", sonuc["eksik_parcalar"])

    def calistir(self):
        print("1) Baseline oluştur")
        print("2) Kontrol et")
        print("3) Yarım kalan dosyayı kurtar (demo)")
        secim = input("Seçim: ")

        if secim == "3":
            self.kurtarma_demosu()
            return

        if secim not in ("1", "2"):
            print("Geçersiz seçim.")
            return

        klasor = input("Kontrol edilecek klasör: ")
        if not Path(klasor).is_dir():
            print("Böyle bir klasör yok, yolu kontrol edin.")
            return

        if secim == "1":
            self.baseline_olustur(klasor)
        else:
            self.kontrol_et(klasor)