import tkinter as tk
from tkinter import ttk, messagebox, filedialog, simpledialog
import json
import os
import shutil
from datetime import datetime
from PIL import Image, ImageTk
import random

# ---------------------------
# Dosya ve Klasör Yapılandırması
# ---------------------------
DATA_DIR = "data"
USERS_FILE = os.path.join(DATA_DIR, "users.json")
BOOKS_FILE = os.path.join(DATA_DIR, "books.json")
AVATARS_DIR = os.path.join(DATA_DIR, "avatars")
BOOK_COVERS_DIR = os.path.join(DATA_DIR, "book_covers")

# Klasörleri oluştur
os.makedirs(DATA_DIR, exist_ok=True)
os.makedirs(AVATARS_DIR, exist_ok=True)
os.makedirs(BOOK_COVERS_DIR, exist_ok=True)

# Kitap Koleksiyonu
DEFAULT_BOOKS = {
    "1": {
        "title": "Sefiller",
        "author": "Victor Hugo",
        "genre": "Roman",
        "pages": "1232",
        "year": "1862",
        "comments": [],
        "image": "sefiller.jpg",
        "description": "Jean Valjean'ın hapishaneden çıkışıyla başlayan, adalet ve merhamet temalı epik hikaye."
    },
    "2": {
        "title": "Suç ve Ceza",
        "author": "Fyodor Dostoevsky",
        "genre": "Roman",
        "pages": "430",
        "year": "1866",
        "comments": [],
        "image": "suc_ve_ceza.jpg",
        "description": "Raskolnikov'un işlediği cinayet sonrası yaşadığı psikolojik buhran ve pişmanlık süreci."
    },
    "3": {
        "title": "1984",
        "author": "George Orwell",
        "genre": "Dystopya",
        "pages": "328",
        "year": "1949",
        "comments": [],
        "image": "1984.jpg",
        "description": "Totaliter bir rejimde bireyin özgürlüğünü kaybetmesini anlatan bir eser."
    },
    "4": {
        "title": "Küçük Prens",
        "author": "Antoine de Saint-Exupéry",
        "genre": "Çocuk",
        "pages": "96",
        "year": "1943",
        "comments": [],
        "image": "kucuk_prens.jpg",
        "description": "Büyüme, dostluk ve insan ilişkileri üzerine bir masal."
    },
    "5": {
        "title": "Bülbülü Öldürmek",
        "author": "Harper Lee",
        "genre": "Roman",
        "pages": "281",
        "year": "1960",
        "comments": [],
        "image": "bulbulu_oldurmek.jpg",
        "description": "Irkçılık ve adalet temalarını işleyen bir roman."
    }
}

# Haber ve Tanıtımlar
HABERLER = [
    {
        "baslik": "Yeni Kitap Fuarı Başlıyor!",
        "icerik": "15-20 Kasım tarihleri arasında düzenlenecek kitap fuarına tüm kitapseverler davetlidir.",
        "resim": "kitap_fuari.jpg"
    },
    {
        "baslik": "Yılın En Çok Okunanları",
        "icerik": "2023 yılının en çok okunan kitapları belli oldu. Listeye göz atmak için tıklayın.",
        "resim": "en_cok_okunanlar.jpg"
    },
    {
        "baslik": "Yazar Söyleşisi",
        "icerik": "Ünlü yazarımız bu hafta sonu kütüphanemizde okurlarıyla buluşuyor.",
        "resim": "yazar_soylesi.jpg"
    }
]

# Dosyaları başlat
if not os.path.exists(USERS_FILE):
    with open(USERS_FILE, "w", encoding="utf-8") as f:
        json.dump({}, f)

if not os.path.exists(BOOKS_FILE):
    with open(BOOKS_FILE, "w", encoding="utf-8") as f:
        json.dump(DEFAULT_BOOKS, f, ensure_ascii=False, indent=4)

# ---------------------------
# Yardımcı Fonksiyonlar
# ---------------------------
def verileri_yukle(dosya_adi):
    try:
        with open(dosya_adi, "r", encoding="utf-8") as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return {}

def verileri_kaydet(veri, dosya_adi):
    with open(dosya_adi, "w", encoding="utf-8") as f:
        json.dump(veri, f, ensure_ascii=False, indent=4)

def yas_hesapla(dogum_tarihi):
    try:
        dogum_tarihi = datetime.strptime(dogum_tarihi, "%Y-%m-%d")
        bugun = datetime.today()
        return bugun.year - dogum_tarihi.year - ((bugun.month, bugun.day) < (dogum_tarihi.month, dogum_tarihi.day))
    except:
        return 0

def resmi_boyutlandir(resim_yolu, boyut):
    try:
        img = Image.open(resim_yolu)
        img = img.resize(boyut)
        return ImageTk.PhotoImage(img)
    except Exception as e:
        print(f"Resim yüklenemedi: {e}")
        return None

# ---------------------------
# Uygulama Sınıfı
# ---------------------------
class KutuphaneUygulamasi:
    def __init__(self, ana_pencere):
        self.ana_pencere = ana_pencere
        self.ana_pencere.title("Kütüphane Uygulaması")
        self.ana_pencere.geometry("1000x800")
        self.mevcut_kullanici = None
        self.secili_kitap_id = None
        
        # Stiller
        self.stil = ttk.Style()
        self.stil.configure("TFrame", background="#f0f0f0")
        self.stil.configure("TLabel", background="#f0f0f0", font=("Arial", 10))
        self.stil.configure("Baslik.TLabel", font=("Arial", 16, "bold"))
        self.stil.configure("TButton", padding=5)
        self.stil.configure("Primary.TButton", background="#4CAF50", foreground="white")
        
        # Ana çerçeve
        self.ana_cerceve = ttk.Frame(ana_pencere)
        self.ana_cerceve.pack(fill="both", expand=True)
        
        self.giris_ekranini_goster()

    def cerceveyi_temizle(self):
        """Ana çerçevedeki tüm widget'ları temizler"""
        for widget in self.ana_cerceve.winfo_children():
            widget.destroy()

    # ---------------------------
    # Giriş Ekranı
    # ---------------------------
    def giris_ekranini_goster(self):
        self.cerceveyi_temizle()
        self.mevcut_kullanici = None
        
        baslik = ttk.Label(self.ana_cerceve, text="Kütüphane Uygulamasına Hoşgeldiniz", style="Baslik.TLabel")
        baslik.pack(pady=20)
        
        giris_cercevesi = ttk.Frame(self.ana_cerceve)
        giris_cercevesi.pack(pady=20)
        
        ttk.Label(giris_cercevesi, text="Nickname:").grid(row=0, column=0, padx=5, pady=5, sticky="e")
        self.giris_nickname = ttk.Entry(giris_cercevesi)
        self.giris_nickname.grid(row=0, column=1, padx=5, pady=5)
        
        ttk.Label(giris_cercevesi, text="Şifre:").grid(row=1, column=0, padx=5, pady=5, sticky="e")
        self.giris_sifre = ttk.Entry(giris_cercevesi, show="*")
        self.giris_sifre.grid(row=1, column=1, padx=5, pady=5)
        
        dugme_cercevesi = ttk.Frame(self.ana_cerceve)
        dugme_cercevesi.pack(pady=20)
        
        ttk.Button(dugme_cercevesi, text="Giriş Yap", command=self.giris_yap, style="Primary.TButton").pack(side="left", padx=10)
        ttk.Button(dugme_cercevesi, text="Kayıt Ol", command=self.kayit_ekranini_goster).pack(side="left", padx=10)
        ttk.Button(dugme_cercevesi, text="Kitap Listesi", command=self.kitap_listesini_goster).pack(side="left", padx=10)

    def giris_yap(self):
        nickname = self.giris_nickname.get()
        sifre = self.giris_sifre.get()
        
        kullanicilar = verileri_yukle(USERS_FILE)
        
        if nickname in kullanicilar and kullanicilar[nickname]["password"] == sifre:
            self.mevcut_kullanici = nickname
            self.ana_sayfayi_goster()
        else:
            messagebox.showerror("Hata", "Geçersiz nickname veya şifre!")
    
    # ---------------------------
    # Kayıt Ekranı
    # ---------------------------
    def kayit_ekranini_goster(self):
        self.cerceveyi_temizle()
        
        baslik = ttk.Label(self.ana_cerceve, text="Yeni Kullanıcı Kaydı", style="Baslik.TLabel")
        baslik.pack(pady=20)
        
        form_cercevesi = ttk.Frame(self.ana_cerceve)
        form_cercevesi.pack(pady=10)
        
        alanlar = [
            "İsim", "Soyisim", "E-Posta", 
            "Doğum Tarihi (YYYY-MM-DD)", 
            "İkamet Yeri", "Nickname", "Şifre"
        ]
        
        self.kayit_alanlari = {}
        
        for i, alan in enumerate(alanlar):
            ttk.Label(form_cercevesi, text=f"{alan}:").grid(row=i, column=0, padx=5, pady=5, sticky="e")
            giris = ttk.Entry(form_cercevesi)
            giris.grid(row=i, column=1, padx=5, pady=5)
            self.kayit_alanlari[alan] = giris
        
        self.avatar_yolu = None
        ttk.Button(form_cercevesi, text="Avatar Seç", command=self.avatar_sec).grid(row=len(alanlar), column=1, pady=10)
        
        dugme_cercevesi = ttk.Frame(self.ana_cerceve)
        dugme_cercevesi.pack(pady=20)
        
        ttk.Button(dugme_cercevesi, text="Kayıt Ol", command=self.kayit_ol, style="Primary.TButton").pack(side="left", padx=10)
        ttk.Button(dugme_cercevesi, text="Geri Dön", command=self.giris_ekranini_goster).pack(side="left", padx=10)
    
    def avatar_sec(self):
        dosya_yolu = filedialog.askopenfilename(filetypes=[("Image Files", "*.png *.jpg *.jpeg")])
        if dosya_yolu:
            self.avatar_yolu = dosya_yolu
            messagebox.showinfo("Başarılı", "Avatar seçildi!")
    
    def kayit_ol(self):
        kullanicilar = verileri_yukle(USERS_FILE)
        
        # Gerekli alanları kontrol et
        gerekli_alanlar = ["İsim", "Soyisim", "Nickname", "Şifre"]
        for alan in gerekli_alanlar:
            if not self.kayit_alanlari[alan].get():
                messagebox.showerror("Hata", f"{alan} alanı boş bırakılamaz!")
                return
        
        nickname = self.kayit_alanlari["Nickname"].get()
        
        if nickname in kullanicilar:
            messagebox.showerror("Hata", "Bu nickname zaten kullanımda!")
            return
        
        # Avatarı kaydet
        avatar_dosya_adi = None
        if self.avatar_yolu:
            uzanti = os.path.splitext(self.avatar_yolu)[1]
            avatar_dosya_adi = f"{nickname}{uzanti}"
            shutil.copy(self.avatar_yolu, os.path.join(AVATARS_DIR, avatar_dosya_adi))
        
        # Kullanıcıyı oluştur
        kullanicilar[nickname] = {
            "name": self.kayit_alanlari["İsim"].get(),
            "surname": self.kayit_alanlari["Soyisim"].get(),
            "email": self.kayit_alanlari["E-Posta"].get(),
            "birthdate": self.kayit_alanlari["Doğum Tarihi (YYYY-MM-DD)"].get(),
            "location": self.kayit_alanlari["İkamet Yeri"].get(),
            "password": self.kayit_alanlari["Şifre"].get(),
            "age": yas_hesapla(self.kayit_alanlari["Doğum Tarihi (YYYY-MM-DD)"].get()),
            "avatar": avatar_dosya_adi,
            "libraries": {"Okunacaklar": []},
            "friends": [],
            "notifications": []
        }
        
        verileri_kaydet(kullanicilar, USERS_FILE)
        messagebox.showinfo("Başarılı", "Kayıt başarıyla tamamlandı!")
        self.giris_ekranini_goster()
    
    # ---------------------------
    # Ana Sayfa
    # ---------------------------
    def ana_sayfayi_goster(self):
        self.cerceveyi_temizle()
        
        # Üst bilgi çubuğu
        baslik_cercevesi = ttk.Frame(self.ana_cerceve)
        baslik_cercevesi.pack(fill="x", pady=10)
        
        kullanici_bilgisi = ttk.Label(baslik_cercevesi, text=f"Hoşgeldin, {self.mevcut_kullanici}!")
        kullanici_bilgisi.pack(side="left", padx=10)
        
        ttk.Button(baslik_cercevesi, text="Profil", command=self.profili_goster).pack(side="left", padx=10)
        ttk.Button(baslik_cercevesi, text="Kitap Listesi", command=self.kitap_listesini_goster).pack(side="left", padx=10)
        ttk.Button(baslik_cercevesi, text="Kullanıcı Ara", command=self.kullanici_ara).pack(side="left", padx=10)
        ttk.Button(baslik_cercevesi, text="Arkadaşlar", command=self.arkadaslari_goster).pack(side="left", padx=10)
        ttk.Button(baslik_cercevesi, text="Çıkış Yap", command=self.giris_ekranini_goster).pack(side="right", padx=10)

        # Bildirim butonu
        self.bildirim_dugmesi = ttk.Button(baslik_cercevesi, text="Bildirimler", command=self.bildirimleri_goster)
        self.bildirim_dugmesi.pack(side="right", padx=10)
        self.bildirim_sayacini_guncelle()

        # İçerik alanı
        icerik_cercevesi = ttk.Frame(self.ana_cerceve)
        icerik_cercevesi.pack(fill="both", expand=True, padx=20, pady=20)

        # Haber ve tanıtımlar
        self.haberleri_goster(icerik_cercevesi)

        # Yeni eklenen kitaplar
        ttk.Label(icerik_cercevesi, text="Yeni Eklenen Kitaplar", style="Baslik.TLabel").pack(anchor="w", pady=(20, 5))

        self.yeni_kitaplar_cercevesi = ttk.Frame(icerik_cercevesi)
        self.yeni_kitaplar_cercevesi.pack(fill="x", pady=10)

        kitaplar = verileri_yukle(BOOKS_FILE)
        self.yeni_kitaplar = list(kitaplar.items())[-5:]  # Son 5 kitap

        self.yeni_kitaplari_goster()

        # Beğenilen kitaplar
        ttk.Label(icerik_cercevesi, text="Beğenilen Kitaplar", style="Baslik.TLabel").pack(anchor="w", pady=(20, 5))

        self.begenilen_kitaplar_cercevesi = ttk.Frame(icerik_cercevesi)
        self.begenilen_kitaplar_cercevesi.pack(fill="x", pady=10)

        # Kayan kitaplar için canvas
        self.canvas = tk.Canvas(self.begenilen_kitaplar_cercevesi, height=100)
        self.scrollbar = ttk.Scrollbar(self.begenilen_kitaplar_cercevesi, orient="horizontal", command=self.canvas.xview)
        self.scrollbar.pack(side="bottom", fill="x")
        self.canvas.pack(side="top", fill="both", expand=True)
        self.canvas.configure(xscrollcommand=self.scrollbar.set)

        self.begenilen_kitaplari_goster()

    def arkadaslari_goster(self):
     self.cerceveyi_temizle()
    
     ttk.Label(self.ana_cerceve, text="Arkadaşlar", style="Baslik.TLabel").pack(pady=20)
    
     kullanicilar = verileri_yukle(USERS_FILE)
     kullanici_verisi = kullanicilar.get(self.mevcut_kullanici, {})
     arkadaslar = kullanici_verisi.get("friends", [])
    
     if not arkadaslar:
        ttk.Label(self.ana_cerceve, text="Henüz arkadaşınız yok.", foreground="gray").pack(pady=50)
        ttk.Button(self.ana_cerceve, text="Ana Sayfaya Dön", command=self.ana_sayfayi_goster).pack(pady=20)
        return
    
     for arkadas_nickname in arkadaslar:
        arkadas = kullanicilar.get(arkadas_nickname, {})
        if arkadas:
            arkadas_cercevesi = ttk.Frame(self.ana_cerceve, relief="solid", padding=10)
            arkadas_cercevesi.pack(fill="x", pady=5)
            
            ttk.Label(arkadas_cercevesi, text=f"{arkadas['name']} {arkadas['surname']} (@{arkadas_nickname})", 
                      font=("Arial", 11, "bold")).pack(anchor="w")
            ttk.Button(arkadas_cercevesi, text="Profili Gör", 
                       command=lambda n=arkadas_nickname: self.profili_goster(n)).pack(anchor="e")
    
     ttk.Button(self.ana_cerceve, text="Ana Sayfaya Dön", command=self.ana_sayfayi_goster).pack(pady=20)

    
    def haber1_detayini_goster(self):
     gelecek_yazarlar = {
        "Beyza Alkoç": "15 Kasım 2025",
        "Işıl Işık": "16 Kasım 2025",
        "Sezin Karameşe": "17 Kasım 2025"
     }
    
     yazarlar_str = "\n".join([f"- {yazar} (Tarih: {tarih})" for yazar, tarih in gelecek_yazarlar.items()])
    
     detay = (
        "15-20 Kasım tarihleri arasında düzenlenecek kitap fuarına tüm kitapseverler davetlidir.\n\n"
        "Gelecek Yazarlar:\n"
        f"{yazarlar_str}"
     )
     self.haber_detay_goster("Yeni Kitap Fuarı", detay)

    def rastgele_kitaplar(self, sayi=5):
     kitaplar = verileri_yukle(BOOKS_FILE)
     kitap_listesi = list(kitaplar.values())
     return random.sample(kitap_listesi, min(sayi, len(kitap_listesi)))

    def haber2_detayini_goster(self):
     rastgele_kitaplar = self.rastgele_kitaplar(5)  # 5 rastgele kitap al
     kitap_listesi_str = "\n".join([f"- {kitap['title']} (Yazar: {kitap['author']})" for kitap in rastgele_kitaplar])
    
     detay = (
        "2025 yılının en çok okunan kitapları belli oldu. \n\n"
        "Yılın En Çok Okunan Kitapları:\n"
        f"{kitap_listesi_str}"
     )
     self.haber_detay_goster("Yılın En Çok Okunanları", detay)

    def haber_detay_goster(self, baslik, detay):
     self.cerceveyi_temizle()
    
     ttk.Label(self.ana_cerceve, text=baslik, style="Baslik.TLabel").pack(pady=20)
     ttk.Label(self.ana_cerceve, text=detay, wraplength=400).pack(pady=10)
    
     ttk.Button(self.ana_cerceve, text="Ana Sayfaya Dön", command=self.ana_sayfayi_goster).pack(pady=20)


    def haber3_detayini_goster(self):
     detay = (
        "Ünlü yazarımız John Doe bu hafta sonu kütüphanemizde okurlarıyla buluşuyor.\n\n"
        "Tarih: 20 Mayıs 2025\n"
        "Yer: Şehir Kütüphanesi, Merkez Mahallesi"
     )
     self.haber_detay_goster("Yazar Söyleşisi", detay)

    def haber_detay_goster(self, baslik, detay):
     self.cerceveyi_temizle()
    
     ttk.Label(self.ana_cerceve, text=baslik, style="Baslik.TLabel").pack(pady=20)
     ttk.Label(self.ana_cerceve, text=detay, wraplength=400).pack(pady=10)
    
     ttk.Button(self.ana_cerceve, text="Ana Sayfaya Dön", command=self.ana_sayfayi_goster).pack(pady=20)


    def haberleri_goster(self, ebeveyn):
     ttk.Label(ebeveyn, text="Haberler ve Duyurular", style="Baslik.TLabel").pack(anchor="w")
    
     haber_cercevesi = ttk.Frame(ebeveyn)
     haber_cercevesi.pack(fill="x", pady=10)
    
     for i, haber in enumerate(HABERLER[:3]):  # İlk 3 haberi göster
        haber_kutusu = ttk.Frame(haber_cercevesi, relief="solid", padding=10)
        haber_kutusu.pack(side="left", padx=10, fill="both", expand=True)
        
        # Haber başlığı
        ttk.Label(haber_kutusu, text=haber["baslik"], font=("Arial", 12, "bold")).pack(anchor="w")
        
        # Haber resmi (simülasyon)
        ttk.Label(haber_kutusu, text="📰", font=("Arial", 24)).pack()
        
        # Haber içeriği
        ttk.Label(haber_kutusu, text=haber["icerik"], wraplength=250).pack(anchor="w", pady=5)
        
        # Detay butonu
        if i == 0:
            ttk.Button(haber_kutusu, text="Detaylar", style="Primary.TButton", 
                       command=self.haber1_detayini_goster).pack(pady=5)
        elif i == 1:
            ttk.Button(haber_kutusu, text="Detaylar", style="Primary.TButton", 
                       command=self.haber2_detayini_goster).pack(pady=5)
        elif i == 2:
            ttk.Button(haber_kutusu, text="Detaylar", style="Primary.TButton", 
                       command=self.haber3_detayini_goster).pack(pady=5)
    def yeni_kitaplari_goster(self):
        for widget in self.yeni_kitaplar_cercevesi.winfo_children():
            widget.destroy()

        for kitap_id, kitap in self.yeni_kitaplar:
            kitap_cercevesi = ttk.Frame(self.yeni_kitaplar_cercevesi, relief="solid", padding=10)
            kitap_cercevesi.pack(side="left", padx=10, fill="both", expand=True)

            # Kitap kapağı (basit bir simge)
            ttk.Label(kitap_cercevesi, text="📖", font=("Arial", 24)).pack()
            ttk.Label(kitap_cercevesi, text=kitap["title"], font=("Arial", 10, "bold")).pack()
            ttk.Label(kitap_cercevesi, text=kitap["author"]).pack()
            ttk.Button(kitap_cercevesi, text="İncele", command=lambda b=kitap_id: self.kitap_detayini_goster(b)).pack(pady=5)

    def begenilen_kitaplari_goster(self):
        for widget in self.begenilen_kitaplar_cercevesi.winfo_children():
            widget.destroy()

        kitaplar = verileri_yukle(BOOKS_FILE)
        begenilen_kitaplar = []

        for kitap_id, kitap in kitaplar.items():
            ortalama_puan = self.ortalama_puani_hesapla(kitap_id)
            if ortalama_puan >= 4:  # 4 ve üzeri puan alan kitaplar
                begenilen_kitaplar.append((kitap_id, kitap, ortalama_puan))

        # Yıldız sayısına göre sıralama
        begenilen_kitaplar.sort(key=lambda x: x[2], reverse=True)

        # Kayan kitaplar için frame
        for kitap_id, kitap, ortalama_puan in begenilen_kitaplar[:5]:  # En fazla 5 kitap göster
            kitap_cercevesi = ttk.Frame(self.begenilen_kitaplar_cercevesi, relief="solid", padding=10)
            kitap_cercevesi.pack(side="left", padx=10, fill="both", expand=True)

            # Kitap bilgileri
            ttk.Label(kitap_cercevesi, text=kitap["title"], font=("Arial", 10, "bold")).pack()
            ttk.Label(kitap_cercevesi, text=f"Yazar: {kitap['author']}").pack()
            ttk.Label(kitap_cercevesi, text=f"Puan: {ortalama_puan:.1f}").pack()
            ttk.Button(kitap_cercevesi, text="İncele", command=lambda b=kitap_id: self.kitap_detayini_goster(b)).pack(pady=5)

        # Canvas'ı güncelle
        self.canvas.create_window((0, 0), window=self.begenilen_kitaplar_cercevesi, anchor="nw")
        self.canvas.update_idletasks()
        self.canvas.config(scrollregion=self.canvas.bbox("all"))

    def bildirim_sayacini_guncelle(self):
        kullanicilar = verileri_yukle(USERS_FILE)
        kullanici_verisi = kullanicilar.get(self.mevcut_kullanici, {})
        bildirim_sayisi = len(kullanici_verisi.get("notifications", []))
        
        if bildirim_sayisi > 0:
            self.bildirim_dugmesi.config(text=f"Bildirimler ({bildirim_sayisi})")
        else:
            self.bildirim_dugmesi.config(text="Bildirimler")
    
    # ---------------------------
    # Profil Sayfası
    # ---------------------------
    def profili_goster(self, nickname=None):
        if nickname is None:
            nickname = self.mevcut_kullanici
    
        self.cerceveyi_temizle()
    
        kullanicilar = verileri_yukle(USERS_FILE)
        kullanici_verisi = kullanicilar.get(nickname, {})
    
        if not kullanici_verisi:
            messagebox.showerror("Hata", "Kullanıcı bulunamadı!")
            self.ana_sayfayi_goster()
            return
    
        # Geri dön butonu (başka bir kullanıcının profilindeysek)
        geri_dugme = ttk.Button(self.ana_cerceve, text="Geri Dön", command=self.ana_sayfayi_goster)
        geri_dugme.pack(anchor="nw", padx=10, pady=10)

        # Profil bilgileri
        profil_cercevesi = ttk.Frame(self.ana_cerceve)
        profil_cercevesi.pack(fill="x", padx=20, pady=20)
    
        # Avatar
        avatar_cercevesi = ttk.Frame(profil_cercevesi)
        avatar_cercevesi.pack(side="left", padx=20)
    
        if kullanici_verisi.get("avatar"):
            avatar_yolu = os.path.join(AVATARS_DIR, kullanici_verisi["avatar"])
            if os.path.exists(avatar_yolu):
                avatar_resim = resmi_boyutlandir(avatar_yolu, (100, 100))
                if avatar_resim:
                    ttk.Label(avatar_cercevesi, image=avatar_resim).pack()
                    # Referansı sakla
                    avatar_cercevesi.image = avatar_resim
        else:
         ttk.Label(avatar_cercevesi, text="📖", font=("Arial", 48)).pack()
    
        # Kullanıcı bilgileri
        bilgi_cercevesi = ttk.Frame(profil_cercevesi)
        bilgi_cercevesi.pack(side="left", fill="x", expand=True)
    
        ttk.Label(bilgi_cercevesi, text=f"{kullanici_verisi.get('name', '')} {kullanici_verisi.get('surname', '')}", 
                 font=("Arial", 14, "bold")).pack(anchor="w")
        ttk.Label(bilgi_cercevesi, text=f"Yaş: {kullanici_verisi.get('age', '')}").pack(anchor="w")
        ttk.Label(bilgi_cercevesi, text=f"Konum: {kullanici_verisi.get('location', '')}").pack(anchor="w")
        ttk.Label(bilgi_cercevesi, text=f"E-Posta: {kullanici_verisi.get('email', '')}").pack(anchor="w")
    
        # Arkadaş butonu (kendi profilimiz değilse)
        if nickname != self.mevcut_kullanici:
            dugme_cercevesi = ttk.Frame(bilgi_cercevesi)
            dugme_cercevesi.pack(pady=10)
            
            if nickname in kullanicilar[self.mevcut_kullanici]["friends"]:
                ttk.Label(dugme_cercevesi, text="✓ Arkadaş").pack(side="left", padx=5)
            else:
                ttk.Button(dugme_cercevesi, text="Arkadaş Ekle", 
                          command=lambda: self.arkadas_ekle(nickname)).pack(side="left", padx=5)
    
        # Kitaplıklar
        ttk.Label(self.ana_cerceve, text="Kitaplıklar", style="Baslik.TLabel").pack(anchor="w", padx=20)
    
        kitaplik_cercevesi = ttk.Frame(self.ana_cerceve)
        kitaplik_cercevesi.pack(fill="x", padx=20, pady=10)
    
        for kitaplik_adi, kitaplar in kullanici_verisi.get("libraries", {}).items():
            kitaplik_cerceve = ttk.Frame(kitaplik_cercevesi, relief="solid", padding=10)
            kitaplik_cerceve.pack(fill="x", pady=5)
        
            ttk.Label(kitaplik_cerceve, text=kitaplik_adi, font=("Arial", 10, "bold")).pack(anchor="w")
            if not kitaplar:
                ttk.Label(kitaplik_cerceve, text="Bu kitaplıkta henüz kitap yok.", foreground="gray").pack(anchor="w")
            else:
                for kitap_id in kitaplar:
                    kitaplar_verisi = verileri_yukle(BOOKS_FILE)
                    kitap = kitaplar_verisi.get(kitap_id, {})
                    if kitap:
                        ttk.Label(kitaplik_cerceve, text=f"- {kitap.get('title', 'Bilinmiyor')}").pack(anchor="w")

            # Kitaplığı silme butonu
            if nickname == self.mevcut_kullanici:
                ttk.Button(kitaplik_cerceve, text="Sil", command=lambda l=kitaplik_adi: self.kitapligi_sil(l)).pack(anchor="e")

        # Yeni kitaplık ekleme
        if nickname == self.mevcut_kullanici:
            ttk.Button(self.ana_cerceve, text="Yeni Kitaplık Ekle", command=self.yeni_kitaplik_ekle).pack(pady=10)

        # Profil düzenleme butonu
        if nickname == self.mevcut_kullanici:
            ttk.Button(self.ana_cerceve, text="Profili Düzenle", command=self.profili_duzenle).pack(pady=10)

    def profili_duzenle(self):
        kullanicilar = verileri_yukle(USERS_FILE)
        kullanici_verisi = kullanicilar.get(self.mevcut_kullanici, {})
    
        self.cerceveyi_temizle()
        duzenle_cercevesi = ttk.Frame(self.ana_cerceve)
        duzenle_cercevesi.pack(pady=10)

    # Mevcut bilgileri almak için doğru anahtarları kullanıyoruz
        alan_eslemeleri = {
            "İsim": "name",
            "Soyisim": "surname",
            "E-Posta": "email",
            "Doğum Tarihi (YYYY-MM-DD)": "birthdate",
            "İkamet Yeri": "location"
    }
    
        self.duzenle_alanlari = {}
    
        for i, (etiket, anahtar) in enumerate(alan_eslemeleri.items()):
            ttk.Label(duzenle_cercevesi, text=f"{etiket}:").grid(row=i, column=0, padx=5, pady=5, sticky="e")
            giris = ttk.Entry(duzenle_cercevesi)
            giris.grid(row=i, column=1, padx=5, pady=5)
            giris.insert(0, kullanici_verisi.get(anahtar, ""))  # Doğru anahtarla mevcut veriyi doldur
            self.duzenle_alanlari[etiket] = giris

    # Avatar seçme butonu
            self.avatar_yolu = None
            ttk.Button(duzenle_cercevesi, text="Avatar Seç", command=self.avatar_sec).grid(
            row=len(alan_eslemeleri), column=1, pady=10)

    # Kaydet ve geri dön butonları
            ttk.Button(duzenle_cercevesi, text="Kaydet", command=self.profil_degisikliklerini_kaydet,
                      style="Primary.TButton").grid(row=len(alan_eslemeleri)+1, column=1, pady=10)
            ttk.Button(duzenle_cercevesi, text="Geri Dön", command=lambda: self.profili_goster()).grid(
                row=len(alan_eslemeleri)+1, column=0, pady=10)


    def profil_degisikliklerini_kaydet(self):
        kullanicilar = verileri_yukle(USERS_FILE)
        kullanici_verisi = kullanicilar.get(self.mevcut_kullanici, {})
    
        if not kullanici_verisi:
           messagebox.showerror("Hata", "Kullanıcı bulunamadı!")
           return

    # Alan eşleştirmeleri
        alan_eslemeleri = {
            "İsim": "name",
            "Soyisim": "surname",
            "E-Posta": "email",
            "Doğum Tarihi (YYYY-MM-DD)": "birthdate",
            "İkamet Yeri": "location"
    }

    # Güncellenmiş bilgileri al
        for etiket, anahtar in alan_eslemeleri.items():
            kullanici_verisi[anahtar] = self.duzenle_alanlari[etiket].get()

    # Yaşı güncelle
        kullanici_verisi["age"] = yas_hesapla(kullanici_verisi.get("birthdate", ""))

    # Avatarı güncelle
        if hasattr(self, 'avatar_yolu') and self.avatar_yolu:
            avatar_dosya_adi = f"{self.mevcut_kullanici}{os.path.splitext(self.avatar_yolu)[1]}"
            hedef_yol = os.path.join(AVATARS_DIR, avatar_dosya_adi)
        
        # Eski avatarı sil (varsa)
            if kullanici_verisi.get("avatar") and os.path.exists(os.path.join(AVATARS_DIR, kullanici_verisi["avatar"])):
                try:
                    os.remove(os.path.join(AVATARS_DIR, kullanici_verisi["avatar"]))
                except Exception as e:
                    print(f"Eski avatar silinemedi: {e}")
        
        # Yeni avatarı kopyala
            try:
               shutil.copy(self.avatar_yolu, hedef_yol)
               kullanici_verisi["avatar"] = avatar_dosya_adi
            except Exception as e:
                messagebox.showerror("Hata", f"Avatar kaydedilemedi: {e}")
                return

    # Kullanıcı verisini güncelle ve kaydet
        kullanicilar[self.mevcut_kullanici] = kullanici_verisi
        verileri_kaydet(kullanicilar, USERS_FILE)
    
        messagebox.showinfo("Başarılı", "Profil bilgileri güncellendi!")
        self.profili_goster()  # Güncellenmiş profili göster
    def arkadas_ekle(self, arkadas_nickname):
        kullanicilar = verileri_yukle(USERS_FILE)
        
        if arkadas_nickname not in kullanicilar[self.mevcut_kullanici]["friends"]:
            kullanicilar[self.mevcut_kullanici]["friends"].append(arkadas_nickname)
            
            # Bildirim ekle
            bildirim = {
                "type": "friend_request",
                "from": self.mevcut_kullanici,
                "message": f"{self.mevcut_kullanici} sizi arkadaş olarak ekledi.",
                "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M")
            }
            kullanicilar[arkadas_nickname]["notifications"].append(bildirim)
            
            verileri_kaydet(kullanicilar, USERS_FILE)
            messagebox.showinfo("Başarılı", "Arkadaş eklendi!")
            self.profili_goster(arkadas_nickname)

    def yeni_kitaplik_ekle(self):
        kitaplik_adi = simpledialog.askstring("Yeni Kitaplık", "Kitaplık adı:")
        if kitaplik_adi:
            kullanicilar = verileri_yukle(USERS_FILE)
            kullanicilar[self.mevcut_kullanici]["libraries"][kitaplik_adi] = []
            verileri_kaydet(kullanicilar, USERS_FILE)
            messagebox.showinfo("Başarılı", "Kitaplık eklendi!")
            self.profili_goster()

    def kitapligi_sil(self, kitaplik_adi):
        if messagebox.askyesno("Onay", f"'{kitaplik_adi}' kitaplığını silmek istediğinize emin misiniz?"):
            kullanicilar = verileri_yukle(USERS_FILE)
            del kullanicilar[self.mevcut_kullanici]["libraries"][kitaplik_adi]
            verileri_kaydet(kullanicilar, USERS_FILE)
            messagebox.showinfo("Başarılı", "Kitaplık silindi!")
            self.profili_goster()

    # ---------------------------
    # Kitap Listesi
    # ---------------------------
    def kitap_listesini_goster(self):
     self.cerceveyi_temizle()
    
    # Geri dön butonu
     ttk.Button(self.ana_cerceve, text="Geri Dön", command=self.giris_ekranini_goster).pack(pady=10)

    # Başlık ve arama çubuğu
     baslik_cercevesi = ttk.Frame(self.ana_cerceve)
     baslik_cercevesi.pack(fill="x", padx=20, pady=10)
    
     ttk.Label(baslik_cercevesi, text="Kitap Listesi", style="Baslik.TLabel").pack(side="left")

     if self.mevcut_kullanici:
        ttk.Button(baslik_cercevesi, text="Ana Sayfa", command=self.ana_sayfayi_goster).pack(side="right")

     arama_cercevesi = ttk.Frame(self.ana_cerceve)
     arama_cercevesi.pack(fill="x", padx=20, pady=10)
    
     ttk.Label(arama_cercevesi, text="Ara:").pack(side="left")
     self.arama_girisi = ttk.Entry(arama_cercevesi)
     self.arama_girisi.pack(side="left", fill="x", expand=True, padx=5)
     self.arama_girisi.bind("<KeyRelease>", self.kitaplari_filtrele)
    
    # Kitap listesi için kaydırılabilir çerçeve
     kitaplar_kapsayici = ttk.Frame(self.ana_cerceve)
     kitaplar_kapsayici.pack(fill="both", expand=True, padx=20, pady=10)

     self.canvas = tk.Canvas(kitaplar_kapsayici)
     self.scrollbar = ttk.Scrollbar(kitaplar_kapsayici, orient="vertical", command=self.canvas.yview)
     self.kaydirilabilir_cerceve = ttk.Frame(self.canvas)

     self.kaydirilabilir_cerceve.bind(
        "<Configure>",
        lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all"))
     )

     self.canvas.create_window((0, 0), window=self.kaydirilabilir_cerceve, anchor="nw")
     self.canvas.configure(yscrollcommand=self.scrollbar.set)

     self.canvas.pack(side="left", fill="both", expand=True)
     self.scrollbar.pack(side="right", fill="y")

     self.canvas.bind_all("<MouseWheel>", self.mouse_wheel)

    # Kitapları yükle
     self.kitaplar = verileri_yukle(BOOKS_FILE)
     self.kitaplari_goster(self.kaydirilabilir_cerceve, self.kitaplar)

    def mouse_wheel(self, event):
     """Mouse tekerleği ile kaydırma."""
     self.canvas.yview_scroll(int(-1*(event.delta/120)), "units")

    def kitaplari_filtrele(self, event=None):
        sorgu = self.arama_girisi.get().lower()
        filtrelenmis_kitaplar = {}
        
        for kitap_id, kitap in self.kitaplar.items():
            if (sorgu in kitap["title"].lower() or 
                sorgu in kitap["author"].lower() or 
                sorgu in kitap["genre"].lower()):
                filtrelenmis_kitaplar[kitap_id] = kitap
        
        # Kitapları yeniden yükle
        for widget in self.kaydirilabilir_cerceve.winfo_children():
            widget.destroy()
        
        # Filtrelenmiş kitapları göster
        self.kitaplari_goster(self.kaydirilabilir_cerceve, filtrelenmis_kitaplar)

    def kitaplari_goster(self, ebeveyn, kitaplar):
        if not kitaplar:
            ttk.Label(ebeveyn, text="Kitap bulunamadı", foreground="gray").pack(pady=50)
            return
        
        # Satır başına 4 kitap olacak şekilde düzenle
        satir_basi_kitap = 4
        mevcut_satir = ttk.Frame(ebeveyn)
        mevcut_satir.pack(fill="x", pady=10)
        
        for i, (kitap_id, kitap) in enumerate(kitaplar.items()):
            # Her 4 kitapta bir yeni satır oluştur
            if i % satir_basi_kitap == 0 and i != 0:
                mevcut_satir = ttk.Frame(ebeveyn)
                mevcut_satir.pack(fill="x", pady=10)
            
            kitap_cercevesi = ttk.Frame(mevcut_satir, relief="solid", padding=10, width=200)
            kitap_cercevesi.pack(side="left", expand=True, fill="both", padx=5)
            
            # Kitap bilgileri
            ttk.Label(kitap_cercevesi, text=kitap["title"], font=("Arial", 10, "bold"), wraplength=180).pack(anchor="w")
            ttk.Label(kitap_cercevesi, text=f"Yazar: {kitap['author']}", wraplength=180).pack(anchor="w")
            ttk.Label(kitap_cercevesi, text=f"Tür: {kitap['genre']}").pack(anchor="w")
            
            # Puanlama (yıldızlar)
            puan_cercevesi = ttk.Frame(kitap_cercevesi)
            puan_cercevesi.pack(anchor="w", pady=5)
            
            ortalama_puan = self.ortalama_puani_hesapla(kitap_id)
            ttk.Label(puan_cercevesi, text="Puan:").pack(side="left")
            for j in range(1, 6):
                if ortalama_puan >= j:
                    ttk.Label(puan_cercevesi, text="★", foreground="gold").pack(side="left")
                else:
                    ttk.Label(puan_cercevesi, text="☆", foreground="gold").pack(side="left")
            
            ttk.Label(puan_cercevesi, text=f"({ortalama_puan:.1f}/5)").pack(side="left", padx=5)
            
            # Detay butonu
            dugme_cercevesi = ttk.Frame(kitap_cercevesi)
            dugme_cercevesi.pack(anchor="w", pady=5)
            
            ttk.Button(dugme_cercevesi, text="Detay", 
                      command=lambda b=kitap_id: self.kitap_detayini_goster(b)).pack(side="left", padx=2)
            if self.mevcut_kullanici:
                ttk.Button(dugme_cercevesi, text="Ekle", 
                          command=lambda b=kitap_id: self.kitapliga_ekle(b)).pack(side="left", padx=2)

    def kitapliga_ekle(self, kitap_id):
        kullanicilar = verileri_yukle(USERS_FILE)
        kullanici_verisi = kullanicilar.get(self.mevcut_kullanici, {})
        
        # Kullanıcının kitaplıklarını listele
        kitapliklar = list(kullanici_verisi["libraries"].keys())
        
        # Kitaplık seçimi için bir dialog aç
        kitaplik_secimi = simpledialog.askstring("Kitaplık Seç", "Kitap hangi kitaplığa eklenecek?\n" + "\n".join(kitapliklar))
        
        if kitaplik_secimi in kitapliklar:
            if kitap_id not in kullanici_verisi["libraries"][kitaplik_secimi]:
                kullanici_verisi["libraries"][kitaplik_secimi].append(kitap_id)
                verileri_kaydet(kullanicilar, USERS_FILE)
                messagebox.showinfo("Başarılı", "Kitap kitaplığınıza eklendi!")
            else:
                messagebox.showwarning("Uyarı", "Bu kitap zaten kitaplığınızda mevcut.")
        else:
            messagebox.showerror("Hata", "Geçersiz kitaplık adı!")

    def ortalama_puani_hesapla(self, kitap_id):
        # Gerçek uygulamada kitapların puanlarını hesaplayın
        return random.uniform(3.0, 5.0)  # Örnek puan

    # ---------------------------
    # Kitap Detay Sayfası
    # ---------------------------
    def kitap_detayini_goster(self, kitap_id):
        self.cerceveyi_temizle()
    
        kitaplar = verileri_yukle(BOOKS_FILE)
        kitap = kitaplar.get(kitap_id, {})
    
        if not kitap:
           messagebox.showerror("Hata", "Kitap bulunamadı!")
           self.ana_sayfayi_goster()  # Ana sayfaya dön
           return
    
    # Geri dön butonu
        ttk.Button(self.ana_cerceve, text="Geri Dön", command=self.ana_sayfayi_goster).pack(anchor="nw", padx=10, pady=10)
    
    # Kitap bilgileri
        detay_cercevesi = ttk.Frame(self.ana_cerceve)
        detay_cercevesi.pack(fill="x", padx=20, pady=20)
    
    # Kitap kapağı
        kapak_cercevesi = ttk.Frame(detay_cercevesi)
        kapak_cercevesi.pack(side="left", padx=20)
    
    # Kitap kapağını göster
        if kitap.get("image"):
            kapak_yolu = os.path.join(BOOK_COVERS_DIR, kitap["image"])
            if os.path.exists(kapak_yolu):
                kapak_resim = resmi_boyutlandir(kapak_yolu, (200, 300))
                if kapak_resim:
                     ttk.Label(kapak_cercevesi, image=kapak_resim).pack()
                     kapak_cercevesi.image = kapak_resim
        else:
            ttk.Label(kapak_cercevesi, text="📖", font=("Arial", 48)).pack()
    
    # Kitap detayları
        bilgi_cercevesi = ttk.Frame(detay_cercevesi)
        bilgi_cercevesi.pack(side="left", fill="x", expand=True)
    
        ttk.Label(bilgi_cercevesi, text=kitap["title"], font=("Arial", 16, "bold")).pack(anchor="w")
        ttk.Label(bilgi_cercevesi, text=f"Yazar: {kitap['author']}").pack(anchor="w", pady=5)
        ttk.Label(bilgi_cercevesi, text=f"Tür: {kitap['genre']}").pack(anchor="w", pady=5)
        ttk.Label(bilgi_cercevesi, text=f"Sayfa Sayısı: {kitap.get('pages', 'Bilinmiyor')}").pack(anchor="w", pady=5)
        ttk.Label(bilgi_cercevesi, text=f"Basım Yılı: {kitap.get('year', 'Bilinmiyor')}").pack(anchor="w", pady=5)
    
    # Açıklama
        ttk.Label(bilgi_cercevesi, text="Açıklama:", font=("Arial", 12, "bold")).pack(anchor="w", pady=(10, 0))
        ttk.Label(bilgi_cercevesi, text=kitap.get("description", "Açıklama yok."), wraplength=400).pack(anchor="w", pady=5)
        # Puanlama bölümü
        puan_cercevesi = ttk.Frame(bilgi_cercevesi)
        puan_cercevesi.pack(anchor="w", pady=10)
        
        ttk.Label(puan_cercevesi, text="Puan Ver:").pack(side="left")
        
        self.puan_degiskeni = tk.IntVar()
        for i in range(1, 6):
            ttk.Radiobutton(puan_cercevesi, text=str(i), variable=self.puan_degiskeni, 
                           value=i).pack(side="left", padx=2)
        
        ttk.Button(puan_cercevesi, text="Gönder", command=lambda: self.puan_gonder(kitap_id)).pack(side="left", padx=10)
        
        # Kitaplığa ekle butonu
        if self.mevcut_kullanici:
            ttk.Button(bilgi_cercevesi, text="Kitaplığıma Ekle", 
                      command=lambda: self.kitapliga_ekle(kitap_id)).pack(anchor="w", pady=10)
        
        # Yorumlar bölümü
        ttk.Label(self.ana_cerceve, text="Yorumlar", style="Baslik.TLabel").pack(anchor="w", padx=20)
        
        yorumlar_cercevesi = ttk.Frame(self.ana_cerceve)
        yorumlar_cercevesi.pack(fill="x", padx=20, pady=10)
        
        # Yorum ekleme
        if self.mevcut_kullanici:
            yorum_cercevesi = ttk.Frame(self.ana_cerceve)
            yorum_cercevesi.pack(fill="x", padx=20, pady=10)
            
            self.yorum_girisi = ttk.Entry(yorum_cercevesi)
            self.yorum_girisi.pack(side="left", fill="x", expand=True, padx=5)
            
            ttk.Button(yorum_cercevesi, text="Yorum Yap", 
                      command=lambda: self.yorum_ekle(kitap_id)).pack(side="left")
        
        # Yorum listesi
        yorumlar = kitap.get("comments", [])
        if not yorumlar:
            ttk.Label(self.ana_cerceve, text="Henüz yorum yapılmamış", foreground="gray").pack(pady=20)
        else:
            for yorum in yorumlar[:5]:  # Son 5 yorumu göster
                yorum_kutusu = ttk.Frame(self.ana_cerceve, relief="solid", padding=10)
                yorum_kutusu.pack(fill="x", padx=20, pady=5)
                
                ttk.Label(yorum_kutusu, text=f"{yorum['user']} - {yorum['date']}", 
                         font=("Arial", 9, "bold")).pack(anchor="w")
                ttk.Label(yorum_kutusu, text=yorum["text"]).pack(anchor="w")
                
                # Puan gösterimi
                if "rating" in yorum:
                    puan_str = "★" * yorum["rating"] + "☆" * (5 - yorum["rating"])
                    ttk.Label(yorum_kutusu, text=puan_str, foreground="gold").pack(anchor="w")

    def puan_gonder(self, kitap_id):
        if not self.mevcut_kullanici:
            messagebox.showerror("Hata", "Puan vermek için giriş yapmalısınız!")
            return
        
        puan = self.puan_degiskeni.get()
        if puan == 0:
            messagebox.showerror("Hata", "Lütfen bir puan seçin!")
            return
        
        kitaplar = verileri_yukle(BOOKS_FILE)
        kitap = kitaplar.get(kitap_id, {})
        
        # Yeni yorum oluştur
        yorum = {
            "user": self.mevcut_kullanici,
            "text": f"{puan} yıldız verdi",
            "date": datetime.now().strftime("%Y-%m-%d %H:%M"),
            "rating": puan
        }
        
        if "comments" not in kitap:
            kitap["comments"] = []
        kitap["comments"].append(yorum)
        
        kitaplar[kitap_id] = kitap
        verileri_kaydet(kitaplar, BOOKS_FILE)
        
        messagebox.showinfo("Başarılı", "Puanınız kaydedildi!")
        self.kitap_detayini_goster(kitap_id)

    def yorum_ekle(self, kitap_id):
        yorum_metni = self.yorum_girisi.get()
        if not yorum_metni:
            messagebox.showerror("Hata", "Yorum boş olamaz!")
            return
        
        kitaplar = verileri_yukle(BOOKS_FILE)
        kitap = kitaplar.get(kitap_id, {})
        
        # Yeni yorum oluştur
        yorum = {
            "user": self.mevcut_kullanici,
            "text": yorum_metni,
            "date": datetime.now().strftime("%Y-%m-%d %H:%M")
        }

        # Rating de eklenmişse
        if hasattr(self, 'puan_degiskeni') and self.puan_degiskeni.get() > 0:
            yorum["rating"] = self.puan_degiskeni.get()

        if "comments" not in kitap:
            kitap["comments"] = []
        kitap["comments"].append(yorum)

        kitaplar[kitap_id] = kitap
        verileri_kaydet(kitaplar, BOOKS_FILE)

        messagebox.showinfo("Başarılı", "Yorumunuz kaydedildi!")
        self.kitap_detayini_goster(kitap_id)

    # ---------------------------
    # Kullanıcı Arama
    # ---------------------------
    def kullanici_ara(self):
        self.cerceveyi_temizle()
        
        ttk.Label(self.ana_cerceve, text="Kullanıcı Ara", style="Baslik.TLabel").pack(pady=20)
        
        arama_cercevesi = ttk.Frame(self.ana_cerceve)
        arama_cercevesi.pack(fill="x", padx=20, pady=10)
        
        ttk.Label(arama_cercevesi, text="Nickname:").pack(side="left")
        self.kullanici_arama_girisi = ttk.Entry(arama_cercevesi)
        self.kullanici_arama_girisi.pack(side="left", fill="x", expand=True, padx=5)
        
        ttk.Button(arama_cercevesi, text="Ara", command=self.kullanici_ara_sonuclari).pack(side="left", padx=5)
        ttk.Button(self.ana_cerceve, text="Geri Dön", command=self.ana_sayfayi_goster).pack(anchor="nw", padx=20, pady=10)
        
        # Kullanıcı listesi için frame
        self.kullanici_listesi_cercevesi = ttk.Frame(self.ana_cerceve)
        self.kullanici_listesi_cercevesi.pack(fill="both", expand=True, padx=20, pady=10)
        
        # Başlangıçta tüm kullanıcıları göster
        self.tum_kullanicilari_goster()

    def tum_kullanicilari_goster(self):
        for widget in self.kullanici_listesi_cercevesi.winfo_children():
            widget.destroy()

        kullanicilar = verileri_yukle(USERS_FILE)

        if not kullanicilar:
            ttk.Label(self.kullanici_listesi_cercevesi, text="Henüz kullanıcı yok", foreground="gray").pack(pady=50)
            return

        for nickname, kullanici in kullanicilar.items():
            if nickname == self.mevcut_kullanici:
                continue  # Kendi profilimizi göstermeyelim
    
            kullanici_cercevesi = ttk.Frame(self.kullanici_listesi_cercevesi, relief="solid", padding=10)
            kullanici_cercevesi.pack(fill="x", pady=5)
    
            ttk.Label(kullanici_cercevesi, text=f"{kullanici['name']} {kullanici['surname']} (@{nickname})", 
                                          font=("Arial", 11, "bold")).pack(anchor="w")
            ttk.Label(kullanici_cercevesi, text=f"Konum: {kullanici.get('location', 'Bilinmiyor')}").pack(anchor="w")
    
            ttk.Button(kullanici_cercevesi, text="Profili Gör", 
                      command=lambda n=nickname: self.profili_goster(n)).pack(anchor="e")

    def kullanici_ara_sonuclari(self):
        sorgu = self.kullanici_arama_girisi.get().lower()

        for widget in self.kullanici_listesi_cercevesi.winfo_children():
            widget.destroy()

        kullanicilar = verileri_yukle(USERS_FILE)
        bulundu = False

        for nickname, kullanici in kullanicilar.items():
            if (sorgu in nickname.lower() or                
                sorgu in kullanici["name"].lower() or 
                sorgu in kullanici["surname"].lower()):
                bulundu = True
            
                kullanici_cercevesi = ttk.Frame(self.kullanici_listesi_cercevesi, relief="solid", padding=10)
                kullanici_cercevesi.pack(fill="x", pady=5)

                ttk.Label(kullanici_cercevesi, text=f"{kullanici['name']} {kullanici['surname']} (@{nickname})", 
                         font=("Arial", 11, "bold")).pack(anchor="w")
                ttk.Label(kullanici_cercevesi, text=f"Konum: {kullanici.get('location', 'Bilinmiyor')}").pack(anchor="w")
        
                ttk.Button(kullanici_cercevesi, text="Profili Gör", 
                          command=lambda n=nickname: self.profili_goster(n)).pack(anchor="e")

        if not bulundu:
            ttk.Label(self.kullanici_listesi_cercevesi, text="Kullanıcı bulunamadı", foreground="gray").pack(pady=50)

    # ---------------------------
    # Bildirimler
    # ---------------------------
    def bildirimleri_goster(self):
        self.cerceveyi_temizle()
        
        ttk.Label(self.ana_cerceve, text="Bildirimler", style="Baslik.TLabel").pack(pady=20)
        
        bildirim_cercevesi = ttk.Frame(self.ana_cerceve)
        bildirim_cercevesi.pack(fill="both", expand=True, padx=20, pady=10)
        
        kullanicilar = verileri_yukle(USERS_FILE)
        kullanici_verisi = kullanicilar.get(self.mevcut_kullanici, {})
        bildirimler = kullanici_verisi.get("notifications", [])
        
        if not bildirimler:
            ttk.Label(bildirim_cercevesi, text="Henüz bildiriminiz yok.", foreground="gray").pack(pady=50)
        else:
            for bildirim in bildirimler:
                bildirim_cerceve = ttk.Frame(bildirim_cercevesi, relief="solid", padding=10)
                bildirim_cerceve.pack(fill="x", pady=5)
                
                ttk.Label(bildirim_cerceve, text=bildirim["message"]).pack(anchor="w")
                ttk.Label(bildirim_cerceve, text=bildirim["timestamp"], font=("Arial", 8, "italic")).pack(anchor="e")

        # Geri dön butonu
        ttk.Button(self.ana_cerceve, text="Ana Sayfaya Dön", command=self.ana_sayfayi_goster).pack(pady=10)

if __name__ == "__main__":
    root = tk.Tk()
    app = KutuphaneUygulamasi(root)
    root.mainloop()