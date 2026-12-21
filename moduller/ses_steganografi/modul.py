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
import hashlib
from matplotlib import mlab
import matplotlib.widgets as mw
try:
    import winsound
except ImportError:
    winsound = None

BASLANGIC_FREKANS=17000
FREKANSLAR_ARASI_ARALIK=500
ADAY_FREKANSLAR =[15000, 15500, 16000, 16500, 17000, 17500]
DILIM_SURESI=0.05
GENLIK=50
ESIK_ORANI=0.5
TON_SAYISI=8
TUZ_UZUNLUGU=16
EN_UZUN_MESAJ=2**16-1
TEMIZLEME_GENISLIGI=50  #tonun iki yanında temizlenecek şerit yarıçapı
GECIS_ORNEK=200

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
    
    def harfi_sese_cevir(self,harf,sira=None):
        binary=format(ord(harf),"08b")
        bitler=[]
        for i in binary:
            bitler.append(int(i))
        dilim=np.zeros(self.adet)
        for i in range(TON_SAYISI):
            if bitler[i]==1:
                ton = i if sira is None else sira[i]
                f=self.ton_frekansi(ton)
                dilim+=self.ton_uret(GENLIK,DILIM_SURESI,f)
        zarf=np.ones(self.adet)
        zarf[:GECIS_ORNEK]=np.linspace(0,1,GECIS_ORNEK)
        zarf[-GECIS_ORNEK:]=np.linspace(1,0,GECIS_ORNEK)
        dilim=dilim*zarf
        return dilim
    
    def metni_sese_cevir(self,mesaj,siralar=None):
        liste=[]
        for n,harf in enumerate(mesaj):
            sira = None if siralar is None else siralar[n]
            liste.append(self.harfi_sese_cevir(harf,sira))
        return np.concatenate(liste)
    
    def dilimden_bitleri_oku(self,dilim,sira=None):
        guc=np.abs(np.fft.rfft(dilim))
        esik=GENLIK * len(dilim) / 2 *ESIK_ORANI
        durum=[]
        for i in range(TON_SAYISI):
            sira_no=round(self.ton_frekansi(i)*DILIM_SURESI)
            if guc[sira_no]>esik:
                durum.append(1)
            else:
                durum.append(0)
        if sira is None:
            return durum
        bitler=[]
        for i in range(TON_SAYISI):
            bitler.append(durum[sira[i]])
        return bitler
    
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
        
    def mesaj_var_mi(self, yol, parola):
        try:
            wav = WavDosyasi(yol)
            sol = wav.tablo()[:, 0]
            self.baslik_oku(sol, wav.hiz, parola)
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


    def tonlari_temizle(self, sinyal, hiz, tonlar):
        spektrum = np.fft.rfft(sinyal)
        frekans = np.fft.rfftfreq(len(sinyal), 1/hiz)
        maske = np.zeros(len(frekans), dtype=bool)
        for ton in tonlar:
            maske |= np.abs(frekans - ton) <= TEMIZLEME_GENISLIGI
        spektrum[maske] = 0
        return np.fft.irfft(spektrum, len(sinyal))

    def siralari_uret(self, parola, adet):
        ozet = hashlib.sha256(parola.encode()).digest()
        uretici = np.random.default_rng(int.from_bytes(ozet, "big"))
        siralar = []
        for _ in range(adet):
            siralar.append(uretici.permutation(TON_SAYISI))
        return siralar

    def baslangic_konumu(self, parola, ornek_sayisi, hiz):
        adet = SesKodlayici(hiz).adet
        dilim_sayisi = (ornek_sayisi // 2) // adet
        if dilim_sayisi < 1:
            return 0
        ozet = hashlib.sha256(("konum:" + parola).encode()).digest()
        sayi = int.from_bytes(ozet, "big")
        return (sayi % dilim_sayisi) * adet
    
    def baslik_oku(self, sol, hiz, parola):
        kodlayici = SesKodlayici(hiz)
        adet = kodlayici.adet
        konum = self.baslangic_konumu(parola, len(sol), hiz)
        if len(sol) < konum + adet * 3:
            raise ValueError("Parola yanlış veya bu dosyada gizli mesaj yok")
        siralar = self.siralari_uret(parola, 3)
        aday = ord(kodlayici.bitleri_harfe_cevir(kodlayici.dilimden_bitleri_oku(sol[konum:konum + adet], siralar[0])))
        if aday > len(ADAY_FREKANSLAR) - 1:
            raise ValueError("Parola yanlış veya bu dosyada gizli mesaj yok")
        mesaj_kodlayici = SesKodlayici(hiz, ADAY_FREKANSLAR[aday])
        ust = ord(mesaj_kodlayici.bitleri_harfe_cevir(mesaj_kodlayici.dilimden_bitleri_oku(sol[konum + adet:konum + adet * 2], siralar[1])))
        alt = ord(mesaj_kodlayici.bitleri_harfe_cevir(mesaj_kodlayici.dilimden_bitleri_oku(sol[konum + adet * 2:konum + adet * 3], siralar[2])))
        uzunluk = ust * 256 + alt
        if uzunluk < TUZ_UZUNLUGU or konum + (uzunluk + 3) * adet > len(sol):
            raise ValueError("Parola yanlış veya bu dosyada gizli mesaj yok")
        return aday, uzunluk, mesaj_kodlayici
        
    def gizle(self, kaynak, hedef, metin, parola):
        sifreleme=Sifreleyici(parola)
        mesaj=sifreleme.sifrele(metin)
        wav=WavDosyasi(kaynak)
        kodlayici=SesKodlayici(wav.hiz)
        tablo=wav.tablo()
        if len(mesaj)>EN_UZUN_MESAJ:
            raise ValueError("Mesaj çok uzun")
        aday=self.en_sessiz_adayi_bul(tablo[:,0],wav.hiz)
        mesaj_kodlayici=SesKodlayici(wav.hiz,ADAY_FREKANSLAR[aday])
        siralar=self.siralari_uret(parola,len(mesaj)+3)
        numara_sesi=kodlayici.harfi_sese_cevir(chr(aday),siralar[0])
        baslik=chr(len(mesaj)//256)+chr(len(mesaj)%256)
        baslik_sesi=mesaj_kodlayici.metni_sese_cevir(baslik,siralar[1:3])
        mesaj_sesi=mesaj_kodlayici.metni_sese_cevir(mesaj,siralar[3:])
        gizli_ses=np.concatenate([numara_sesi,baslik_sesi,mesaj_sesi])
        konum=self.baslangic_konumu(parola,len(tablo),wav.hiz)
        bitis=konum+len(gizli_ses)
        if bitis>len(tablo):
            raise ValueError("Mesaj bu dosyaya sığmıyor. Daha uzun bir dosya veya daha kısa bir mesaj deneyin.")
        adet=kodlayici.adet
        baslik_tonlari=[]
        for i in range(TON_SAYISI):
            baslik_tonlari.append(kodlayici.ton_frekansi(i))
        mesaj_tonlari=[]
        for i in range(TON_SAYISI):
            mesaj_tonlari.append(mesaj_kodlayici.ton_frekansi(i))
        tablo[konum:konum+adet,0]=self.tonlari_temizle(tablo[konum:konum+adet,0],wav.hiz,baslik_tonlari)
        tablo[konum+adet:bitis,0]=self.tonlari_temizle(tablo[konum+adet:bitis,0],wav.hiz,mesaj_tonlari)
        tablo[konum:bitis,0]+=gizli_ses
        duz=tablo.reshape(-1)
        duz=np.clip(duz,-32768,32767)
        wav.yaz(hedef,duz)        
    
    def cikar(self,yol,parola):
        wav=WavDosyasi(yol)
        tablo=wav.tablo()
        sol=tablo[:,0]
        aday, uzunluk, mesaj_kodlayici = self.baslik_oku(sol, wav.hiz, parola)
        adet = mesaj_kodlayici.adet
        konum = self.baslangic_konumu(parola, len(sol), wav.hiz)
        siralar=self.siralari_uret(parola,uzunluk+3)
        harfler=""
        for i in range(3,uzunluk+3):
            baslangic=konum+i*adet
            bitis=baslangic+adet
            dilim=sol[baslangic:bitis]
            bitler=mesaj_kodlayici.dilimden_bitleri_oku(dilim,siralar[i])
            harfler+=mesaj_kodlayici.bitleri_harfe_cevir(bitler)
        sifreleme=Sifreleyici(parola)
        return sifreleme.coz(harfler) 


class SesSteganografiModulu(TemelModul):
    ad="Ses Steganografisi"
    sorumlu="Lavin"
    
    def _spektrum_hesapla(self, yol):
        wav = WavDosyasi(yol)
        sol = wav.tablo()[:, 0]
        spec, frek, zaman = mlab.specgram(sol, NFFT=1024, Fs=wav.hiz, noverlap=128)
        secim = frek >= 14000
        db = 10 * np.log10(spec[secim] + 1e-10)
        return db, frek[secim], zaman

    def spektrogram_goster(self, orijinal_yol, gizli_yol, parola=None):
        servis = SteganografiServisi()
        wav = WavDosyasi(gizli_yol)
        sol = wav.tablo()[:, 0]
        try:
            if not parola:
                raise ValueError("parola yok")
            if servis.cikar(gizli_yol, parola) is None:
                raise ValueError("parola yanlış")
            aday, uzunluk, mesaj_kodlayici = servis.baslik_oku(sol, wav.hiz, parola)
            bas = servis.baslangic_konumu(parola, len(sol), wav.hiz) / wav.hiz
            bitis = bas + (uzunluk + 3) * DILIM_SURESI + 0.5
            bant = (mesaj_kodlayici.baslangic - 500, mesaj_kodlayici.en_yuksek_frekans + 500)
            gizli_baslik = f"Gizlenmiş (bant: {mesaj_kodlayici.baslangic} Hz)"
        except ValueError:
            bas = 0
            bitis = None
            bant = None
            gizli_baslik = "Gizlenmiş"

        veriler = []
        if orijinal_yol:
            veriler.append((self._spektrum_hesapla(orijinal_yol), "Orijinal"))
        veriler.append((self._spektrum_hesapla(gizli_yol), gizli_baslik))

        tum = [v[0][0] for v in veriler]
        vmin = min(np.percentile(d, 1) for d in tum)
        vmax = max(np.percentile(d, 99.9) for d in tum)
        sure = max(v[0][2][-1] for v in veriler)
        fmin = veriler[-1][0][1][0]
        fmax = veriler[-1][0][1][-1]

        with plt.rc_context({"toolbar": "None"}):
            sekil, eksenler = plt.subplots(len(veriler), 1, sharex=True, sharey=True,
                                           squeeze=False, figsize=(11, 7))
        eksenler = eksenler[:, 0]
        sekil.subplots_adjust(bottom=0.25, hspace=0.3)
        for eksen, ((db, frek, zaman), baslik) in zip(eksenler, veriler):
            eksen.imshow(db, aspect="auto", origin="lower",
                         extent=[zaman[0], zaman[-1], frek[0], frek[-1]],
                         vmin=vmin, vmax=vmax)
            eksen.set_title(baslik)
            eksen.set_ylabel("Frekans (Hz)")
        eksenler[-1].set_xlabel("Zaman (s)")

        zaman_kaydirak = mw.RangeSlider(sekil.add_axes([0.14, 0.12, 0.50, 0.03]),
                                        "Zaman (s)", 0, sure, valinit=(0, sure))
        frekans_kaydirak = mw.RangeSlider(sekil.add_axes([0.14, 0.06, 0.50, 0.03]),
                                          "Frekans (Hz)", fmin, fmax, valinit=(fmin, fmax))

        def uygula(_=None):
            eksenler[0].set_xlim(*zaman_kaydirak.val)
            eksenler[0].set_ylim(*frekans_kaydirak.val)
            sekil.canvas.draw_idle()

        zaman_kaydirak.on_changed(uygula)
        frekans_kaydirak.on_changed(uygula)

        def sifirla(_):
            zaman_kaydirak.set_val((0, sure))
            frekans_kaydirak.set_val((fmin, fmax))

        sifirla_dugme = mw.Button(sekil.add_axes([0.82, 0.10, 0.14, 0.05]), "Sıfırla")
        sifirla_dugme.on_clicked(sifirla)
        kontroller = [zaman_kaydirak, frekans_kaydirak, sifirla_dugme]

        if bitis is not None:
            def mesaja_git(_):
                zaman_kaydirak.set_val((max(bas - 0.5, 0), min(bitis, sure)))
                frekans_kaydirak.set_val((max(bant[0], fmin), min(bant[1], fmax)))
            mesaj_dugme = mw.Button(sekil.add_axes([0.82, 0.03, 0.14, 0.05]), "Mesaj bölgesi")
            mesaj_dugme.on_clicked(mesaja_git)
            kontroller.append(mesaj_dugme)

        sekil._kontroller = kontroller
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
                if servis.mesaj_var_mi(kaynak_yol, parola):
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

        orijinal = alan(analiz, "Orijinal WAV dosyası (isteğe bağlı)")
        ttk.Button(analiz, text="Dosya Seç",
                   command=lambda: dosya_sec(orijinal)).pack(anchor="e", pady=(6, 0))
        gizli = alan(analiz, "Gizli mesaj içeren WAV dosyası")
        ttk.Button(analiz, text="Dosya Seç",
                   command=lambda: dosya_sec(gizli)).pack(anchor="e", pady=(6, 0))
        parola_analiz = alan(analiz, "Parola (isteğe bağlı, mesaj bölgesini işaretler)", show="•")
        durum_analiz = ttk.Label(analiz, text="", style="Status.TLabel")
        durum_analiz.pack(anchor="w", pady=(14, 0))
        
        def dinle(entry):
            if winsound is None:
                durum_analiz.configure(text="Dinleme sadece Windows'ta çalışır.")
                return
            yol = entry.get().strip()
            try:
                SteganografiServisi().kaynak_dogrula(yol)
                winsound.PlaySound(yol, winsound.SND_FILENAME | winsound.SND_ASYNC)
                durum_analiz.configure(text=f"Çalınıyor: {os.path.basename(yol)}")
            except (ValueError, RuntimeError) as hata:
                durum_analiz.configure(text=f"Hata: {hata}")

        def durdur():
            if winsound is not None:
                winsound.PlaySound(None, 0)
                durum_analiz.configure(text="Durduruldu.")

        dinleme = ttk.Frame(analiz)
        dinleme.pack(anchor="w", pady=(10, 0))
        ttk.Button(dinleme, text="▶ Orijinali Dinle", command=lambda: dinle(orijinal)).pack(side="left", padx=(0, 6))
        ttk.Button(dinleme, text="▶ Gizlenmişi Dinle", command=lambda: dinle(gizli)).pack(side="left", padx=(0, 6))
        ttk.Button(dinleme, text="■ Durdur", command=durdur).pack(side="left")
        
        def analiz_tikla():
            try:
                servis = SteganografiServisi()
                orijinal_yol = orijinal.get().strip()
                gizli_yol = gizli.get().strip()
                if orijinal_yol:
                    servis.kaynak_dogrula(orijinal_yol)
                servis.kaynak_dogrula(gizli_yol)
                self.spektrogram_goster(orijinal_yol, gizli_yol, parola_analiz.get() or None)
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
            parola=getpass.getpass("Parolanızı girin: ")
            try:
                servis.parola_dogrula(parola)
            except ValueError as hata:
                print(hata)
                return
            if servis.mesaj_var_mi(kaynak, parola):
                cevap=input("Bu dosyada zaten gizli bir mesaj var. Üzerine yazılsın mı? (e/h): ")
                if cevap.lower()!="e":
                    print("İşlem iptal edildi")
                    return     
            metin=input("mesajınızı girin: ")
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
            orijinal=input("Orijinal dosyanın yolunu girin (yoksa boş bırakın): ").strip()
            gizli=input("Mesaj gizlenmiş dosyanın yolunu girin: ").strip()
            parola=getpass.getpass("Parola (isteğe bağlı, mesaj bölgesini işaretler): ")
            try:
                if orijinal:
                    servis.kaynak_dogrula(orijinal)
                servis.kaynak_dogrula(gizli)
                self.spektrogram_goster(orijinal, gizli, parola or None)
            except FileNotFoundError:
                print("Dosya bulunamadı")
            except wave.Error:
                print("Bu dosya geçerli bir WAV dosyası değil")
            except (OSError, ValueError) as hata:
                print(hata)
        else:
            print("geçersiz seçim")
        