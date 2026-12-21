import hashlib
import hmac
import json
import secrets
from dataclasses import dataclass
from datetime import datetime
from enum import Enum
from pathlib import Path

from temel_modul import TemelModul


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

        

    def calistir(self):
        klasor = input("Kontrol edilecek klasör: ")
        if not Path(klasor).is_dir():
            print("Böyle bir klasör yok, yolu kontrol edin.")
            return

        print("1) Baseline oluştur")
        print("2) Kontrol et")
        secim = input("Seçim: ")
        if secim == "1":
            self.baseline_olustur(klasor)
        elif secim == "2":
            self.kontrol_et(klasor)
        else:
            print("Geçersiz seçim.")