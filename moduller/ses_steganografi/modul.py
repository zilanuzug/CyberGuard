from temel_modul import TemelModul
import numpy as np
import wave
from cryptography.fernet import Fernet, InvalidToken
import os, base64
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
import getpass
import matplotlib.pyplot as plt
import tkinter as tk
from tkinter import ttk, filedialog, messagebox

BASLANGIC_FREKANS=17000
FREKANSLAR_ARASI_ARALIK=500
ADAY_FREKANSLAR =[15000, 15500, 16000, 16500, 17000, 17500]
DILIM_SURESI=0.05
GENLIK=100
ESIK_ORANI=0.5
TON_SAYISI=8
TUZ_UZUNLUGU=16
EN_UZUN_MESAJ=2**16-1

class WavDosyasi:
    def __init__(self,yol):
        with wave.open(yol, "rb") as dosya :
            genislik=dosya.getsampwidth()
            if genislik !=2:
                raise ValueError("Sadece 16 bit WAV dosyaları destekleniyor. Yüklediğiniz dosya: "+str(genislik*8)+" bit")
            hiz=dosya.getframerate()
            toplam=dosya.getnframes()
            baytlar=dosya.readframes(toplam)
            ornekler=np.frombuffer(baytlar, dtype=np.int16)
            kanal=dosya.getnchannels()
            self.hiz=hiz
            self.ornekler=ornekler
            self.kanal=kanal
    def tablo(self):
        return self.ornekler.reshape(-1, self.kanal).astype(np.float64)
    def yaz(self,yol,sayilar):
        with wave.open(yol,"wb") as dosya:
            dosya.setnchannels(self.kanal)
            dosya.setframerate(self.hiz)
            dosya.setsampwidth(2)
            dosya.writeframes(sayilar.astype(np.int16).tobytes())

class Sifreleyici:
    def __init__(self,parola):
        self.parola=parola
    def _kasa(self,tuz):
        ogutucu=PBKDF2HMAC(algorithm=hashes.SHA256(), length=32, salt=tuz, iterations=480000)
        return Fernet(base64.urlsafe_b64encode(ogutucu.derive(self.parola.encode()))) 
    def sifrele(self,metin):
        tuz=os.urandom(TUZ_UZUNLUGU)
        sifreli = self._kasa(tuz).encrypt(metin.encode())
        sifreli=tuz+sifreli
        yazi=""
        for bayt in sifreli:
            yazi+=chr(bayt)
        return yazi
    def coz(self,yazi):
        liste=[]
        for i in yazi:
            liste.append(ord(i))
        baytlar=bytes(liste)
        tuz=baytlar[:TUZ_UZUNLUGU]
        sifreli=baytlar[TUZ_UZUNLUGU:]
        try:
            return self._kasa(tuz).decrypt(sifreli).decode()
        except InvalidToken:
            return None

class SesKodlayici:
    def __init__(self,hiz,baslangic=BASLANGIC_FREKANS):
        self.hiz=hiz
        self.baslangic=baslangic
        self.en_yuksek_frekans=self.ton_frekansi(TON_SAYISI-1)
        if self.en_yuksek_frekans>=self.hiz/2:
            raise ValueError(f"Bu dosya {hiz} Hz ile kaydedilmiş. Mesaj gizlemek için en az 44100 Hz'lik bir WAV dosyası kullanın.")
        self.adet=round(hiz*DILIM_SURESI)

    def ton_uret(self,genlik,sure,frekans):
        adet=round(self.hiz*sure)
        n=np.arange(adet)
        t=n/self.hiz
        ton=genlik* np.sin(2*np.pi * frekans * t)
        return ton
    
    def ton_frekansi(self,i):
        return self.baslangic + i * FREKANSLAR_ARASI_ARALIK
    
    def harfi_sese_cevir(self,harf):
        binary=format(ord(harf),"08b")
        bitler=[]
        for i in binary:
            bitler.append(int(i))
        dilim=np.zeros(self.adet)
        for i in range(TON_SAYISI):
            if bitler[i]==1:
                f=self.ton_frekansi(i)
                dilim+=self.ton_uret(GENLIK,DILIM_SURESI,f)
        return dilim
    
    def metni_sese_cevir(self,mesaj):
        liste=[]
        for harf in mesaj:
            liste.append(self.harfi_sese_cevir(harf))
        return np.concatenate(liste)
    
    def dilimden_bitleri_oku(self,dilim):
        guc=np.abs(np.fft.rfft(dilim))
        esik=GENLIK * len(dilim) / 2 *ESIK_ORANI
        liste=[]
        for i in range(TON_SAYISI):
            sira=round(self.ton_frekansi(i)*DILIM_SURESI)
            if guc[sira]>esik:
                liste.append(1)
            else:
                liste.append(0)
        return liste
    
    def bitleri_harfe_cevir(self,bitler):
        yazi=""
        for bit in bitler:
            yazi+=str(bit)
        sayi=int(yazi,2)
        harf=chr(sayi)
        return harf

class SteganografiServisi:
    def kaynak_dogrula(self, yol):
        uzanti=os.path.splitext(yol)[1].lower()
        if uzanti !=".wav":
            raise ValueError("Kaynak dosya .wav uzantılı olmalı")
        if not os.path.isfile(yol):
            raise ValueError("Kaynak dosya bulunamadı")
        
        
    def hedef_dogrula(self, kaynak, hedef):
        hedef_klasor=os.path.dirname(hedef)
        if hedef_klasor:
            if not os.path.isdir(hedef_klasor):
                raise ValueError("Hedef klasör bulunamadı: "+hedef_klasor)
        uzanti=os.path.splitext(hedef)[1].lower()
        if uzanti !=".wav":
            raise ValueError("Hedef dosya .wav uzantılı olmalı")
        if os.path.normcase(os.path.abspath(kaynak))==os.path.normcase(os.path.abspath(hedef)):
            raise ValueError("Hedef dosya kaynakla aynı olamaz")
        
    def parola_dogrula(self, parola):
        if parola == "":
            raise ValueError("Parola boş olamaz")
    def mesaj_var_mi(self, yol):
        try:
            wav = WavDosyasi(yol)
            sol = wav.tablo()[:, 0]
            self.baslik_oku(sol, wav.hiz)
            return True
        except (ValueError, OSError, wave.Error):
            return False

    def bant_gurultusu(self,sol,hiz,baslangic):
        guc=np.abs(np.fft.rfft(sol))
        toplam=0
        for i in range(TON_SAYISI):
            frekans=baslangic+i*FREKANSLAR_ARASI_ARALIK
            sira=round(frekans * len(sol) / hiz)
            toplam+=guc[sira]
        return toplam 
    
    def en_sessiz_adayi_bul(self, sol, hiz):
        en_iyi_numara = None
        en_dusuk = float("inf")
        for numara, frekans in enumerate(ADAY_FREKANSLAR) :
            try:
                SesKodlayici(hiz,frekans)
            except ValueError :
                continue
            gurultu = self.bant_gurultusu(sol, hiz, frekans)
            if gurultu<en_dusuk:
                en_dusuk=gurultu
                en_iyi_numara=numara
        if en_iyi_numara is None:
            raise ValueError(f"Bu dosya {hiz} Hz ile kaydedilmiş. Mesaj gizlemek için en az 44100 Hz'lik bir WAV dosyası kullanın.")
        return en_iyi_numara

    def bandi_temizle(self,sinyal,hiz,alt,ust):
        spektrum=np.fft.rfft(sinyal)
        frekans=np.fft.rfftfreq(len(sinyal),1/hiz)
        spektrum[(alt<frekans) & (frekans<ust)]=0
        return np.fft.irfft(spektrum,len(sinyal))
    
    def baslik_oku(self, sol, hiz):
        kodlayici = SesKodlayici(hiz)
        adet = kodlayici.adet
        if len(sol) < adet * 3:
            raise ValueError("Dosya çok kısa, gizli mesaj yok")
        aday = ord(kodlayici.bitleri_harfe_cevir(kodlayici.dilimden_bitleri_oku(sol[0:adet])))
        if aday > len(ADAY_FREKANSLAR) - 1:
            raise ValueError("Bu dosyada gizli mesaj bulunamadı")
        mesaj_kodlayici = SesKodlayici(hiz, ADAY_FREKANSLAR[aday])
        ust = ord(mesaj_kodlayici.bitleri_harfe_cevir(mesaj_kodlayici.dilimden_bitleri_oku(sol[adet:adet * 2])))
        alt = ord(mesaj_kodlayici.bitleri_harfe_cevir(mesaj_kodlayici.dilimden_bitleri_oku(sol[adet * 2:adet * 3])))
        uzunluk = ust * 256 + alt
        if uzunluk < TUZ_UZUNLUGU or (uzunluk + 3) * adet > len(sol):
            raise ValueError("Bu dosyada gizli mesaj bulunamadı")
        return aday, uzunluk, mesaj_kodlayici
        
    def gizle(self, kaynak, hedef, metin, parola):
        sifreleme=Sifreleyici(parola)
        mesaj=sifreleme.sifrele(metin)
        wav=WavDosyasi(kaynak) 
        kodlayici=SesKodlayici(wav.hiz)
        tablo=wav.tablo()
        if len(mesaj)>EN_UZUN_MESAJ:
            raise ValueError ("Mesaj çok uzun")
        aday=self.en_sessiz_adayi_bul(tablo[:,0],wav.hiz)
        mesaj_kodlayici=SesKodlayici(wav.hiz,ADAY_FREKANSLAR[aday])
        numara_sesi=kodlayici.harfi_sese_cevir(chr(aday))
        baslik=chr(len(mesaj)//256)+chr(len(mesaj)%256)
        mesaj=baslik+mesaj
        gizli_ses=mesaj_kodlayici.metni_sese_cevir(mesaj)
        gizli_ses=np.concatenate([numara_sesi,gizli_ses])
        if len(gizli_ses)>len(tablo):
            raise ValueError("Mesaj dosyaya sığmıyor") 
        adet=kodlayici.adet
        tablo[:adet,0]=self.bandi_temizle(tablo[:adet,0],wav.hiz,BASLANGIC_FREKANS-250,kodlayici.en_yuksek_frekans+250)
        tablo[adet:len(gizli_ses),0]=self.bandi_temizle(tablo[adet:len(gizli_ses),0],wav.hiz,mesaj_kodlayici.baslangic-250,mesaj_kodlayici.en_yuksek_frekans+250)
        tablo[:len(gizli_ses),0]+=gizli_ses
        duz=tablo.reshape(-1)
        duz=np.clip(duz, -32768, 32767 )
        wav.yaz(hedef,duz)

    def cikar(self,yol,parola):
        wav=WavDosyasi(yol)
        tablo=wav.tablo()
        sol=tablo[:,0]
        aday, uzunluk, mesaj_kodlayici = self.baslik_oku(sol, wav.hiz)
        adet = mesaj_kodlayici.adet
        harfler=""
        for i in range(3,uzunluk+3):
            baslangic=i*adet
            bitis=baslangic+adet
            dilim=sol[baslangic:bitis]
            harfler+=mesaj_kodlayici.bitleri_harfe_cevir(mesaj_kodlayici.dilimden_bitleri_oku(dilim))
        sifreleme=Sifreleyici(parola)
        return sifreleme.coz(harfler)


class SesSteganografiModulu(TemelModul):
    ad="Ses Steganografisi"
    sorumlu="Lavin"
    
    def _ciz(self, eksen, yol, baslik):
        wav = WavDosyasi(yol)
        sol = wav.tablo()[:, 0]
        eksen.specgram(sol, Fs=wav.hiz, NFFT=1024)
        eksen.set_title(baslik)
        eksen.set_ylim(14000, wav.hiz / 2)
        eksen.set_ylabel("Frekans (Hz)")

    def spektrogram_goster(self, orijinal_yol, gizli_yol):
        servis = SteganografiServisi()
        wav = WavDosyasi(gizli_yol)
        sol = wav.tablo()[:, 0]
        aday, uzunluk, mesaj_kodlayici = servis.baslik_oku(sol, wav.hiz)
        bitis = (uzunluk + 3) * DILIM_SURESI
        sekil, eksenler = plt.subplots(2, 1, sharex=True)
        self._ciz(eksenler[0], orijinal_yol, "Orijinal")
        self._ciz(eksenler[1], gizli_yol, f"Gizlenmiş (bant: {mesaj_kodlayici.baslangic} Hz)")
        eksenler[0].set_xlim(0, bitis + 0.5)
        eksenler[1].set_xlabel("Zaman (s)")
        plt.tight_layout()
        plt.show()

    def arayuz_olustur(self, ust):
        style = ttk.Style(ust)
        style.configure("Module.TFrame", background="#F4F7FB")
        style.configure("Card.TFrame", background="#FFFFFF")
        style.configure("ModuleTitle.TLabel", background="#FFFFFF", foreground="#111827",
                        font=("Segoe UI", 16, "bold"))
        style.configure("Field.TLabel", background="#FFFFFF", foreground="#475569",
                        font=("Segoe UI", 10, "bold"))
        style.configure("Status.TLabel", background="#FFFFFF", foreground="#64748B",
                        font=("Segoe UI", 10))

        kart = tk.Frame(ust, bg="#FFFFFF", highlightbackground="#E5E7EB",
                        highlightthickness=1)
        kart.pack(fill="both", expand=True)

        ttk.Label(kart, text="Ses Steganografisi", style="ModuleTitle.TLabel").pack(
            anchor="w", padx=24, pady=(18, 4)
        )
        ttk.Label(
            kart,
            text="WAV dosyalarının içine şifreli mesaj gizleyin veya gizli mesajı çıkarın.",
            style="Status.TLabel",
        ).pack(anchor="w", padx=24)

        sekmeler = ttk.Notebook(kart)
        sekmeler.pack(fill="both", expand=True, padx=24, pady=(16, 24))

        gizle = ttk.Frame(sekmeler)
        cikar = ttk.Frame(sekmeler)
        analiz = ttk.Frame(sekmeler)
        sekmeler.add(gizle, text="  Mesaj Gizle  ")
        sekmeler.add(cikar, text="  Mesaj Çıkar  ")
        sekmeler.add(analiz, text="  Spektrogram  ")

        def dosya_sec(entry, kaydet=False):
            if kaydet:
                yol = filedialog.asksaveasfilename(
                    defaultextension=".wav",
                    filetypes=[("WAV dosyaları", "*.wav")],
                    title="Hedef dosyayı kaydet",
                )
            else:
                yol = filedialog.askopenfilename(
                    filetypes=[("WAV dosyaları", "*.wav")],
                    title="WAV dosyası seç",
                )
            if yol:
                entry.delete(0, tk.END)
                entry.insert(0, yol)

        def alan(container, label, width=68, show=None):
            ttk.Label(container, text=label, style="Field.TLabel").pack(
                anchor="w", pady=(10, 5)
            )
            satir = ttk.Frame(container)
            satir.pack(fill="x")
            entry = ttk.Entry(satir, width=width, show=show)
            entry.pack(side="left", fill="x", expand=True)
            return entry

        kaynak = alan(gizle, "Kaynak WAV dosyası")
        ttk.Button(gizle, text="Dosya Seç",
                   command=lambda: dosya_sec(kaynak)).pack(anchor="e", pady=(6, 0))
        hedef = alan(gizle, "Çıktı dosyası")
        ttk.Button(gizle, text="Konumu Seç",
                   command=lambda: dosya_sec(hedef, kaydet=True)).pack(anchor="e", pady=(6, 0))

        ttk.Label(gizle, text="Gizlenecek mesaj", style="Field.TLabel").pack(
            anchor="w", pady=(10, 5)
        )
        mesaj = tk.Text(gizle, height=5, font=("Segoe UI", 10),
                        padx=10, pady=8, relief="solid", borderwidth=1)
        mesaj.pack(fill="x")
        parola_gizle = alan(gizle, "Parola", show="•")

        durum_gizle = ttk.Label(gizle, text="", style="Status.TLabel")
        durum_gizle.pack(anchor="w", pady=(10, 0))

        def gizle_tikla():
            try:
                servis = SteganografiServisi()
                kaynak_yol = kaynak.get().strip()
                hedef_yol = hedef.get().strip()
                metin = mesaj.get("1.0", tk.END).strip()
                parola = parola_gizle.get()
                servis.kaynak_dogrula(kaynak_yol)
                servis.hedef_dogrula(kaynak_yol, hedef_yol)
                servis.parola_dogrula(parola)
                if metin == "":
                    raise ValueError("Mesaj boş olamaz")
                if servis.mesaj_var_mi(kaynak_yol):
                    onay = messagebox.askyesno(
                        "Mevcut Gizli Mesaj",
                        "Bu dosyada zaten gizli bir mesaj olabilir. Üzerine yazmak istiyor musunuz?",
                    )
                    if not onay:
                        durum_gizle.configure(text="İşlem iptal edildi")
                        return
                servis.gizle(kaynak_yol, hedef_yol, metin, parola)
                durum_gizle.configure(text="Mesaj başarıyla gizlendi.")
            except (FileNotFoundError, OSError, wave.Error, ValueError) as hata:
                durum_gizle.configure(text=f"Hata: {hata}")

        ttk.Button(gizle, text="Mesajı Gizle",
                   command=gizle_tikla).pack(anchor="e", pady=(14, 0), ipadx=12, ipady=4)

        kaynak_cikar = alan(cikar, "Gizli mesaj içeren WAV dosyası")
        ttk.Button(cikar, text="Dosya Seç",
                   command=lambda: dosya_sec(kaynak_cikar)).pack(anchor="e", pady=(6, 0))
        parola_cikar = alan(cikar, "Parola", show="•")
        durum_cikar = ttk.Label(cikar, text="", style="Status.TLabel")
        durum_cikar.pack(anchor="w", pady=(14, 0))

        ttk.Label(cikar, text="Çıkarılan mesaj", style="Field.TLabel").pack(
            anchor="w", pady=(18, 5)
        )
        sonuc = tk.Text(cikar, height=9, font=("Segoe UI", 11),
                        padx=10, pady=8, relief="solid", borderwidth=1)
        sonuc.pack(fill="x")

        def cikar_tikla():
            try:
                servis = SteganografiServisi()
                yol = kaynak_cikar.get().strip()
                parola = parola_cikar.get()
                servis.kaynak_dogrula(yol)
                servis.parola_dogrula(parola)
                bulunan = servis.cikar(yol, parola)
                sonuc.delete("1.0", tk.END)
                if bulunan is None:
                    durum_cikar.configure(text="Hata: parola yanlış veya dosyada geçerli mesaj bulunamadı.")
                else:
                    sonuc.insert("1.0", bulunan)
                    durum_cikar.configure(text="Mesaj başarıyla çıkarıldı.")
            except (FileNotFoundError, OSError, wave.Error, ValueError) as hata:
                durum_cikar.configure(text=f"Hata: {hata}")

        ttk.Button(cikar, text="Mesajı Çıkar",
                   command=cikar_tikla).pack(anchor="e", pady=(14, 0), ipadx=12, ipady=4)

        orijinal = alan(analiz, "Orijinal WAV dosyası")
        ttk.Button(analiz, text="Dosya Seç",
                   command=lambda: dosya_sec(orijinal)).pack(anchor="e", pady=(6, 0))
        gizli = alan(analiz, "Gizli mesaj içeren WAV dosyası")
        ttk.Button(analiz, text="Dosya Seç",
                   command=lambda: dosya_sec(gizli)).pack(anchor="e", pady=(6, 0))
        durum_analiz = ttk.Label(analiz, text="", style="Status.TLabel")
        durum_analiz.pack(anchor="w", pady=(14, 0))

        def analiz_tikla():
            try:
                servis = SteganografiServisi()
                orijinal_yol = orijinal.get().strip()
                gizli_yol = gizli.get().strip()
                servis.kaynak_dogrula(orijinal_yol)
                servis.kaynak_dogrula(gizli_yol)
                self.spektrogram_goster(orijinal_yol, gizli_yol)
                durum_analiz.configure(text="Spektrogram penceresi açıldı.")
            except (FileNotFoundError, OSError, wave.Error, ValueError) as hata:
                durum_analiz.configure(text=f"Hata: {hata}")

        ttk.Button(analiz, text="Spektrogram Göster",
                   command=analiz_tikla).pack(anchor="e", pady=(14, 0), ipadx=12, ipady=4)

    def calistir(self):
        servis=SteganografiServisi()
        print("1)Mesaj gizle\n2)Mesaj çıkar\n3)Spektrogram göster")
        secim=input("Lütfen seçiminizi girin: ")
        if secim=="1":
            kaynak=input("Dosya yolunu/adını uzantısıyla birlikte girin: ")
            try:
                servis.kaynak_dogrula(kaynak)
            except ValueError as hata:
                print(hata)
                return
            hedef=input("hedef dosya yolunu girin: ")
            try:
                servis.hedef_dogrula(kaynak,hedef)
            except ValueError as hata:
                print(hata)
                return
            if servis.mesaj_var_mi(kaynak):
                cevap=input("Bu dosyada zaten gizli bir mesaj var. Üzerine yazılsın mı? (e/h): ")
                if cevap.lower()!="e":
                    print("İşlem iptal edildi")
                    return     
            metin=input("mesajınızı girin: ")
            parola=getpass.getpass("Parolanızı girin: ")
            try:
                servis.parola_dogrula(parola)
            except ValueError as hata:
                print(hata)
                return
            try:
                servis.gizle(kaynak, hedef, metin, parola)
            except FileNotFoundError:
                print("Dosya bulunamadı:", kaynak)
                return
            except OSError as hata:
                print(hata)
                return
            except wave.Error:
                print("Bu dosya geçerli bir WAV dosyası değil")
                return
            except ValueError as hata:
                print(hata)
                return
            print("Mesajınız başarıyla gizlendi")

        elif secim=="2":
            yol=input("mesajını çıkarmak istediğiniz dosya yolunu/adını girin: ")
            try:
                servis.kaynak_dogrula(yol)
            except ValueError as hata:
                print(hata)
                return
            parola=getpass.getpass("Parolanızı girin: ")
            try:
                servis.parola_dogrula(parola)
            except ValueError as hata:
                print(hata)
                return
            try:
                sonuc=servis.cikar(yol,parola)
            except FileNotFoundError:
                print("Dosya bulunamadı:", yol)
                return
            except OSError as hata:
                print(hata)
                return
            except wave.Error:
                print("Bu dosya geçerli bir WAV dosyası değil")
                return
            except ValueError as hata:
                print(hata)
                return
            if sonuc is None:
                print("Parola yanlış.")
            else:
                print(sonuc)
        elif secim=="3":
            orijinal=input("Orijinal dosyanın yolunu girin: ")
            gizli=input("Mesaj gizlenmiş dosyanın yolunu girin: ")
            try:
                servis.kaynak_dogrula(orijinal)
                servis.kaynak_dogrula(gizli)
                self.spektrogram_goster(orijinal, gizli)
            except FileNotFoundError:
                print("Dosya bulunamadı")
            except wave.Error:
                print("Bu dosya geçerli bir WAV dosyası değil")
            except (OSError, ValueError) as hata:
                print(hata)
            except ValueError as hata:
                print(hata)
        else:
            print("geçersiz seçim")
        