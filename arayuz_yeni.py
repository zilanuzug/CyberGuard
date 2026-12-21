
import os
import customtkinter as ctk
import tkinter as tk
from tkinter import messagebox, filedialog

from moduller.dosya_sifreleme.modul import dosya_sifrele, dosya_coz
from cryptography.exceptions import InvalidTag


# ==============================
# CYBERGUARD TASARIM AYARLARI
# ==============================

ARKA_PLAN = "#080F1E"
YAN_MENU = "#0D1729"
KART = "#121F33"
KART_HOVER = "#1A2B43"

TURKUAZ = "#19D3C5"
MAVI = "#3285F5"

BEYAZ = "#F4F7FC"
SOLUK = "#91A2BA"
YESIL = "#20C997"

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")


class CyberGuard:

    def __init__(self, pencere):

        self.pencere = pencere

        self.pencere.title("CyberGuard | Security Center")
        self.pencere.geometry("1200x750")
        self.pencere.minsize(1000, 650)
        self.pencere.configure(fg_color=ARKA_PLAN)

        self.karsilama_ekrani_olustur()

    # ==============================
    # KARŞILAMA EKRANI
    # ==============================

    def karsilama_ekrani_olustur(self):

        self.karsilama = ctk.CTkFrame(
            self.pencere,
            fg_color=ARKA_PLAN,
            corner_radius=0
        )
        self.karsilama.pack(fill="both", expand=True)

        logo = tk.Canvas(
            self.karsilama,
            width=260,
            height=230,
            bg=ARKA_PLAN,
            highlightthickness=0
        )
        logo.pack(pady=(65, 10))

        # Dış kalkan
        logo.create_polygon(
            130, 10,
            225, 48,
            210, 145,
            130, 215,
            50, 145,
            35, 48,
            fill="#122942",
            outline=TURKUAZ,
            width=4
        )

        # İç kalkan
        logo.create_polygon(
            130, 27,
            205, 57,
            190, 137,
            130, 195,
            70, 137,
            55, 57,
            fill="",
            outline=MAVI,
            width=2
        )

        # Beş ekip üyesinin bağlantıları
        noktalar = [
            (85, 75),
            (175, 75),
            (65, 130),
            (195, 130),
            (130, 170)
        ]

        merkez_x = 130
        merkez_y = 112

        for x, y in noktalar:

            logo.create_line(
                x, y,
                merkez_x, merkez_y,
                fill=TURKUAZ,
                width=3
            )

            logo.create_oval(
                x - 7, y - 7,
                x + 7, y + 7,
                fill=TURKUAZ,
                outline=""
            )

        # Kilit
        logo.create_arc(
            110, 82, 150, 125,
            start=0,
            extent=180,
            style="arc",
            outline=TURKUAZ,
            width=5
        )

        logo.create_rectangle(
            108, 105, 152, 145,
            fill=TURKUAZ,
            outline=TURKUAZ
        )

        logo.create_oval(
            126, 115, 134, 123,
            fill=ARKA_PLAN,
            outline=""
        )

        logo.create_line(
            130, 122, 130, 132,
            fill=ARKA_PLAN,
            width=3
        )

        ctk.CTkLabel(
            self.karsilama,
            text="CYBERGUARD",
            font=("Arial", 36, "bold"),
            text_color=BEYAZ
        ).pack(pady=(5, 8))

        ctk.CTkLabel(
            self.karsilama,
            text="BEŞ KİŞİLİK EKİP • TEK GÜVENLİK MERKEZİ",
            font=("Arial", 12, "bold"),
            text_color=TURKUAZ
        ).pack(pady=5)

        ctk.CTkLabel(
            self.karsilama,
            text="Bilgi güvenliği ve dijital koruma araçları",
            font=("Arial", 13),
            text_color=SOLUK
        ).pack(pady=8)

        ctk.CTkButton(
            self.karsilama,
            text="PROGRAMA GİRİŞ YAP  →",
            width=240,
            height=50,
            corner_radius=12,
            fg_color=MAVI,
            hover_color=TURKUAZ,
            text_color=BEYAZ,
            font=("Arial", 14, "bold"),
            command=self.programa_giris
        ).pack(pady=30)

    def programa_giris(self):

        self.karsilama.destroy()
        self.ana_ekrani_olustur()

    # ==============================
    # ANA EKRAN
    # ==============================

    def ana_ekrani_olustur(self):

        ana = ctk.CTkFrame(
            self.pencere,
            fg_color=ARKA_PLAN,
            corner_radius=0
        )
        ana.pack(fill="both", expand=True)

        self.sol_menu_olustur(ana)
        self.icerik_olustur(ana)

    # ==============================
    # SOL MENÜ
    # ==============================

    def sol_menu_olustur(self, ana):

        menu = ctk.CTkFrame(
            ana,
            width=245,
            fg_color=YAN_MENU,
            corner_radius=0
        )
        menu.pack(side="left", fill="y")
        menu.pack_propagate(False)

        logo_alani = ctk.CTkFrame(
            menu,
            fg_color="transparent"
        )
        logo_alani.pack(fill="x", padx=20, pady=(30, 10))

        ctk.CTkLabel(
            logo_alani,
            text="⬡",
            font=("Arial", 55, "bold"),
            text_color=TURKUAZ
        ).pack()

        ctk.CTkLabel(
            logo_alani,
            text="CYBERGUARD",
            font=("Arial", 22, "bold"),
            text_color=BEYAZ
        ).pack(pady=(0, 3))

        ctk.CTkLabel(
            logo_alani,
            text="SECURITY CENTER",
            font=("Arial", 10, "bold"),
            text_color=SOLUK
        ).pack()

        ctk.CTkFrame(
            menu,
            height=1,
            fg_color="#263750"
        ).pack(fill="x", padx=20, pady=25)

        ctk.CTkLabel(
            menu,
            text="ANA MENÜ",
            font=("Arial", 10, "bold"),
            text_color=SOLUK
        ).pack(anchor="w", padx=25, pady=(0, 10))

        self.menu_butonu(
            menu,
            "⌂    Genel Bakış",
            self.ana_menu,
            aktif=True
        )

        self.menu_butonu(
            menu,
            "▣    Güvenlik Araçları",
            self.guvenlik_araclari
        )

        self.menu_butonu(
            menu,
            "▤    Raporlar",
            self.raporlar
        )

        self.menu_butonu(
            menu,
            "ⓘ    Hakkında",
            self.hakkinda
        )

        alt = ctk.CTkFrame(
            menu,
            fg_color="transparent"
        )
        alt.pack(side="bottom", fill="x", padx=20, pady=25)

        ctk.CTkFrame(
            alt,
            height=1,
            fg_color="#263750"
        ).pack(fill="x", pady=(0, 15))

        ctk.CTkLabel(
            alt,
            text="CYBERGUARD v1.0",
            font=("Arial", 11, "bold"),
            text_color=TURKUAZ
        ).pack(anchor="w")

        ctk.CTkLabel(
            alt,
            text="Bilgi Güvenliği Projesi",
            font=("Arial", 10),
            text_color=SOLUK
        ).pack(anchor="w", pady=3)

        ctk.CTkButton(
            alt,
            text="↪   Çıkış Yap",
            height=38,
            fg_color="transparent",
            hover_color="#263750",
            text_color=SOLUK,
            anchor="w",
            command=self.cikis
        ).pack(fill="x", pady=(15, 0))

    # ==============================
    # MENÜ BUTONLARI
    # ==============================

    def menu_butonu(self, alan, yazi, komut, aktif=False):

        ctk.CTkButton(
            alan,
            text=yazi,
            height=45,
            corner_radius=9,
            fg_color="#18334A" if aktif else "transparent",
            hover_color="#1A344B",
            text_color=TURKUAZ if aktif else SOLUK,
            font=("Arial", 12, "bold"),
            anchor="w",
            command=komut
        ).pack(fill="x", padx=13, pady=4)

    # ==============================
    # ANA İÇERİK
    # ==============================

    def icerik_olustur(self, ana):

        icerik = ctk.CTkFrame(
            ana,
            fg_color=ARKA_PLAN,
            corner_radius=0
        )
        icerik.pack(side="left", fill="both", expand=True)

        ust = ctk.CTkFrame(
            icerik,
            fg_color="transparent"
        )
        ust.pack(fill="x", padx=35, pady=(25, 15))

        ctk.CTkLabel(
            ust,
            text="Güvenlik Merkezi",
            font=("Arial", 25, "bold"),
            text_color=BEYAZ
        ).pack(side="left")

        ctk.CTkLabel(
            ust,
            text="●  SİSTEM HAZIR",
            font=("Arial", 11, "bold"),
            text_color=YESIL
        ).pack(side="right", padx=10)

        hosgeldin = ctk.CTkFrame(
            icerik,
            fg_color=KART,
            corner_radius=16,
            border_width=1,
            border_color="#243B55"
        )
        hosgeldin.pack(fill="x", padx=35, pady=10)

        ctk.CTkLabel(
            hosgeldin,
            text="CYBERGUARD'A HOŞ GELDİNİZ",
            font=("Arial", 11, "bold"),
            text_color=TURKUAZ
        ).pack(anchor="w", padx=25, pady=(22, 5))

        ctk.CTkLabel(
            hosgeldin,
            text="Dijital Güvenliğinizi\nKontrol Altında Tutun.",
            font=("Arial", 27, "bold"),
            text_color=BEYAZ,
            justify="left"
        ).pack(anchor="w", padx=25, pady=5)

        ctk.CTkLabel(
            hosgeldin,
            text="Bilgi güvenliği araçlarınızı tek bir merkezden yönetin.",
            font=("Arial", 12),
            text_color=SOLUK
        ).pack(anchor="w", padx=25, pady=(3, 22))

        istatistikler = ctk.CTkFrame(
            icerik,
            fg_color="transparent"
        )
        istatistikler.pack(fill="x", padx=30, pady=12)

        self.istatistik_karti(
            istatistikler,
            "GÜVENLİK MODÜLLERİ",
            "07",
            TURKUAZ,
            0
        )

        self.istatistik_karti(
            istatistikler,
            "AKTİF MODÜLLER",
            "01",
            MAVI,
            1
        )

        self.istatistik_karti(
            istatistikler,
            "UYGULAMA SÜRÜMÜ",
            "1.0",
            YESIL,
            2
        )

        baslik = ctk.CTkFrame(
            icerik,
            fg_color="transparent"
        )
        baslik.pack(fill="x", padx=35, pady=(15, 8))

        ctk.CTkLabel(
            baslik,
            text="Güvenlik Araçları",
            font=("Arial", 20, "bold"),
            text_color=BEYAZ
        ).pack(side="left")

        ctk.CTkLabel(
            baslik,
            text="MODÜLLER",
            font=("Arial", 10, "bold"),
            text_color=SOLUK
        ).pack(side="right")

        kaydir = ctk.CTkScrollableFrame(
            icerik,
            fg_color="transparent",
            scrollbar_button_color="#29415D",
            scrollbar_button_hover_color=TURKUAZ
        )
        kaydir.pack(
            fill="both",
            expand=True,
            padx=25,
            pady=(0, 15)
        )

        moduller = [
            (
                "🔐",
                "Dosya Şifreleme",
                "AES-256-GCM ile dosyalarınızı koruyun.",
                "AKTİF",
                self.modul_bilgisi
            ),
            (
                "◈",
                "Dosya Bütünlüğü",
                "Dosyalarınızın bütünlüğünü kontrol edin.",
                "YAKINDA",
                None
            ),
            (
                "✉",
                "Phishing Tespiti",
                "Şüpheli bağlantıları inceleyin.",
                "YAKINDA",
                None
            ),
            (
                "▧",
                "Steganografi",
                "Görsellerdeki gizli verileri inceleyin.",
                "YAKINDA",
                None
            ),
            (
                "🔑",
                "Şifre Güvenliği",
                "Parola güvenliğini değerlendirin.",
                "YAKINDA",
                None
            ),
            (
                "〰",
                "Simülasyon",
                "Güvenlik senaryolarını inceleyin.",
                "YAKINDA",
                None
            ),
            (
                "♫",
                "Ses Steganografisi",
                "Ses dosyaları üzerinde çalışın.",
                "YAKINDA",
                None
            )
        ]

        for i, (ikon, ad, aciklama, durum, komut) in enumerate(moduller):

            satir = i // 2
            sutun = i % 2

            kart = ctk.CTkFrame(
                kaydir,
                fg_color=KART,
                corner_radius=13,
                border_width=1,
                border_color="#243B55"
            )
            kart.grid(
                row=satir,
                column=sutun,
                padx=9,
                pady=9,
                sticky="nsew"
            )

            ctk.CTkLabel(
                kart,
                text=ikon,
                font=("Arial", 30),
                text_color=TURKUAZ
            ).pack(anchor="w", padx=17, pady=(15, 5))

            ctk.CTkLabel(
                kart,
                text=ad,
                font=("Arial", 15, "bold"),
                text_color=BEYAZ
            ).pack(anchor="w", padx=17)

            ctk.CTkLabel(
                kart,
                text=aciklama,
                font=("Arial", 10),
                text_color=SOLUK,
                wraplength=290,
                justify="left"
            ).pack(anchor="w", padx=17, pady=8)

            renk = YESIL if durum == "AKTİF" else SOLUK

            ctk.CTkLabel(
                kart,
                text="● " + durum,
                font=("Arial", 9, "bold"),
                text_color=renk
            ).pack(anchor="w", padx=17, pady=(0, 7))

            ctk.CTkButton(
                kart,
                text="Modülü Aç  →" if komut else "Hazırlanıyor",
                height=35,
                corner_radius=8,
                fg_color=MAVI if komut else "#26364B",
                hover_color=TURKUAZ if komut else "#26364B",
                text_color="white" if komut else SOLUK,
                state="normal" if komut else "disabled",
                command=komut
            ).pack(anchor="w", padx=17, pady=(0, 16))

        kaydir.grid_columnconfigure(0, weight=1)
        kaydir.grid_columnconfigure(1, weight=1)

    # ==============================
    # İSTATİSTİK KARTI
    # ==============================

    def istatistik_karti(self, alan, baslik, deger, renk, sutun):

        kart = ctk.CTkFrame(
            alan,
            fg_color=KART,
            corner_radius=12,
            border_width=1,
            border_color="#243B55"
        )
        kart.grid(
            row=0,
            column=sutun,
            padx=7,
            sticky="nsew"
        )

        ctk.CTkLabel(
            kart,
            text=baslik,
            font=("Arial", 9, "bold"),
            text_color=SOLUK
        ).pack(anchor="w", padx=15, pady=(13, 3))

        ctk.CTkLabel(
            kart,
            text=deger,
            font=("Arial", 23, "bold"),
            text_color=renk
        ).pack(anchor="w", padx=15, pady=(0, 12))

        alan.grid_columnconfigure(sutun, weight=1)

    # ==============================
    # MENÜ İŞLEMLERİ
    # ==============================

    def ana_menu(self):

        messagebox.showinfo(
            "CyberGuard",
            "Zaten ana ekrandasınız.",
            parent=self.pencere
        )

    def guvenlik_araclari(self):

        messagebox.showinfo(
            "Güvenlik Araçları",
            "Güvenlik modülleri ana ekranda listelenmektedir.",
            parent=self.pencere
        )

    def raporlar(self):

        messagebox.showinfo(
            "Raporlar",
            "Rapor ekranı sonraki aşamada eklenecek.",
            parent=self.pencere
        )

    def hakkinda(self):

        messagebox.showinfo(
            "CyberGuard Hakkında",
            "CyberGuard v1.0\n\n"
            "Bilgi Bütünlüğü Kontrol ve Güvenlik Araçları\n"
            "Python ile geliştirilmiştir.",
            parent=self.pencere
        )

    # ==============================
    # DOSYA ŞİFRELEME MODÜLÜ
    # ==============================

    def modul_bilgisi(self):

        pencere = ctk.CTkToplevel(self.pencere)
        pencere.title("CyberGuard | Dosya Şifreleme")
        pencere.geometry("660x580")
        pencere.minsize(580, 520)
        pencere.configure(fg_color=ARKA_PLAN)
        pencere.transient(self.pencere)
        pencere.grab_set()

        dosya_yolu = ctk.StringVar()
        parola = ctk.StringVar()
        parola_tekrar = ctk.StringVar()
        durum_metni = ctk.StringVar(
            value="Hazır — dosya seçip parola girin."
        )

        # Başlık
        ctk.CTkLabel(
            pencere,
            text="DOSYA ŞİFRELEME",
            font=("Arial", 25, "bold"),
            text_color=BEYAZ
        ).pack(pady=(28, 4))

        ctk.CTkLabel(
            pencere,
            text="AES-256-GCM ve PBKDF2-HMAC-SHA256 ile yerel şifreleme",
            font=("Arial", 12),
            text_color=SOLUK
        ).pack(pady=(0, 18))

        # Kart alanı
        kart = ctk.CTkFrame(
            pencere,
            fg_color=KART,
            corner_radius=14,
            border_width=1,
            border_color="#243B55"
        )
        kart.pack(
            fill="both",
            expand=True,
            padx=32,
            pady=(0, 24)
        )

        # Dosya seçimi
        ctk.CTkLabel(
            kart,
            text="HEDEF DOSYA",
            font=("Arial", 11, "bold"),
            text_color=TURKUAZ
        ).pack(anchor="w", padx=24, pady=(22, 6))

        dosya_satir = ctk.CTkFrame(
            kart,
            fg_color="transparent"
        )
        dosya_satir.pack(fill="x", padx=24)

        ctk.CTkEntry(
            dosya_satir,
            textvariable=dosya_yolu,
            placeholder_text="Henüz dosya seçilmedi...",
            height=40,
            fg_color=YAN_MENU,
            border_color="#263750",
            text_color=BEYAZ
        ).pack(
            side="left",
            fill="x",
            expand=True,
            padx=(0, 10)
        )

        def dosya_sec():

            yol = filedialog.askopenfilename(
                parent=pencere,
                title="Dosya Seç"
            )

            if yol:
                dosya_yolu.set(yol)
                durum_metni.set(
                    f"Seçildi: {os.path.basename(yol)}"
                )

        ctk.CTkButton(
            dosya_satir,
            text="Dosya Seç",
            width=115,
            height=40,
            fg_color=MAVI,
            hover_color=TURKUAZ,
            font=("Arial", 12, "bold"),
            command=dosya_sec
        ).pack(side="right")

        # Parola alanı
        ctk.CTkLabel(
            kart,
            text="PAROLA",
            font=("Arial", 11, "bold"),
            text_color=TURKUAZ
        ).pack(anchor="w", padx=24, pady=(20, 6))

        ctk.CTkEntry(
            kart,
            textvariable=parola,
            placeholder_text="Şifreleme / çözme parolası",
            show="•",
            height=40,
            fg_color=YAN_MENU,
            border_color="#263750",
            text_color=BEYAZ
        ).pack(fill="x", padx=24)

        ctk.CTkLabel(
            kart,
            text="PAROLA TEKRARI (Yalnızca şifrelemede kontrol edilir)",
            font=("Arial", 10, "bold"),
            text_color=SOLUK
        ).pack(anchor="w", padx=24, pady=(14, 6))

        ctk.CTkEntry(
            kart,
            textvariable=parola_tekrar,
            placeholder_text="Parolayı tekrar girin",
            show="•",
            height=40,
            fg_color=YAN_MENU,
            border_color="#263750",
            text_color=BEYAZ
        ).pack(fill="x", padx=24)

        # ==============================
        # ŞİFRELEME İŞLEMİ
        # ==============================

        def sifrele_islemi():

            yol = dosya_yolu.get().strip()
            p1 = parola.get()
            p2 = parola_tekrar.get()

            if not yol or not os.path.isfile(yol):

                messagebox.showwarning(
                    "Uyarı",
                    "Lütfen geçerli bir dosya seçin.",
                    parent=pencere
                )
                return

            if not p1:

                messagebox.showwarning(
                    "Uyarı",
                    "Lütfen bir parola girin.",
                    parent=pencere
                )
                return

            if p1 != p2:

                messagebox.showerror(
                    "Hata",
                    "Parolalar eşleşmiyor.",
                    parent=pencere
                )
                return

            cikti_yolu = yol + ".enc"

            if os.path.exists(cikti_yolu):

                onay = messagebox.askyesno(
                    "Dosya Mevcut",
                    f"{os.path.basename(cikti_yolu)} zaten var. "
                    "Üzerine yazılsın mı?",
                    parent=pencere
                )

                if not onay:
                    return

            try:

                with open(yol, "rb") as f:
                    veri = f.read()

                sifreli = dosya_sifrele(veri, p1)

                with open(cikti_yolu, "wb") as f:
                    f.write(sifreli)

                durum_metni.set(
                    f"Şifrelendi: {os.path.basename(cikti_yolu)}"
                )

                messagebox.showinfo(
                    "Başarılı",
                    f"Dosya şifrelendi:\n{cikti_yolu}",
                    parent=pencere
                )

            except Exception as exc:

                durum_metni.set("Şifreleme başarısız.")

                messagebox.showerror(
                    "Hata",
                    str(exc),
                    parent=pencere
                )

        # ==============================
        # ŞİFRE ÇÖZME İŞLEMİ
        # ==============================
        # def dosya_coz(sifreli_veri, parola):
        #     print("DOSYA BOYUTU:", len(sifreli_veri))
        #     print("DOSYA BAŞLANGICI:", sifreli_veri[:4])
        #     print("BEKLENEN BAŞLANGIÇ:", MAGIC)
       
        def coz_islemi():

            yol = dosya_yolu.get().strip()
            p1 = parola.get()

            if not yol or not os.path.isfile(yol):

                messagebox.showwarning(
                    "Uyarı",
                    "Lütfen geçerli bir şifreli dosya seçin.",
                    parent=pencere
                )
                return

            if not p1:

                messagebox.showwarning(
                    "Uyarı",
                    "Lütfen dosyanın parolasını girin.",
                    parent=pencere
                )
                return

            cikti_yolu = (
                yol[:-4]
                if yol.endswith(".enc")
                else yol + ".cozulmus"
            )

            if os.path.exists(cikti_yolu):

                onay = messagebox.askyesno(
                    "Dosya Mevcut",
                    f"{os.path.basename(cikti_yolu)} zaten var. "
                    "Üzerine yazılsın mı?",
                    parent=pencere
                )

                if not onay:
                    return

            try:

                with open(yol, "rb") as f:
                    sifreli_veri = f.read()

                cozulmus = dosya_coz(sifreli_veri, p1)

                with open(cikti_yolu, "wb") as f:
                    f.write(cozulmus)

                durum_metni.set(
                    f"Çözüldü: {os.path.basename(cikti_yolu)}"
                )

                messagebox.showinfo(
                    "Başarılı",
                    f"Dosya çözüldü:\n{cikti_yolu}",
                    parent=pencere
                )

            except InvalidTag:

                durum_metni.set(
                    "Parola yanlış veya dosya bozuk."
                )

                messagebox.showerror(
                    "Şifre Çözülemedi",
                    "Parola yanlış veya dosya bozulmuş.",
                    parent=pencere
                )

            except Exception as exc:

                durum_metni.set("Çözme başarısız.")

                messagebox.showerror(
                    "Hata",
                    str(exc),
                    parent=pencere
                )

        # ==============================
        # İŞLEM BUTONLARI
        # ==============================

        buton_alani = ctk.CTkFrame(
            kart,
            fg_color="transparent"
        )
        buton_alani.pack(
            fill="x",
            padx=24,
            pady=(26, 12)
        )

        ctk.CTkButton(
            buton_alani,
            text="Dosyayı Şifrele (.enc)",
            height=44,
            fg_color=TURKUAZ,
            hover_color=MAVI,
            text_color=ARKA_PLAN,
            font=("Arial", 13, "bold"),
            command=sifrele_islemi
        ).pack(
            side="left",
            fill="x",
            expand=True,
            padx=(0, 8)
        )

        ctk.CTkButton(
            buton_alani,
            text="Şifreyi Çöz",
            height=44,
            fg_color="#18334A",
            hover_color=KART_HOVER,
            text_color=BEYAZ,
            border_width=1,
            border_color=TURKUAZ,
            font=("Arial", 13, "bold"),
            command=coz_islemi
        ).pack(
            side="right",
            fill="x",
            expand=True,
            padx=(8, 0)
        )

        # Durum satırı
        ctk.CTkLabel(
            kart,
            textvariable=durum_metni,
            font=("Arial", 11),
            text_color=YESIL,
            wraplength=540,
            justify="left"
        ).pack(
            anchor="w",
            padx=24,
            pady=(6, 18)
        )

    # ==============================
    # ÇIKIŞ
    # ==============================

    def cikis(self):

        onay = messagebox.askyesno(
            "Çıkış",
            "CyberGuard uygulamasından çıkmak istiyor musunuz?",
            parent=self.pencere
        )

        if onay:
            self.pencere.destroy()


# ==============================
# UYGULAMAYI BAŞLAT
# ==============================

if __name__ == "__main__":

    pencere = ctk.CTk()
    uygulama = CyberGuard(pencere)
    pencere.mainloop()
