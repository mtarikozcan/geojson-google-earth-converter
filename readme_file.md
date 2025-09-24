# 🚗 Otonom Araç Görev Dosyası Sistemi

Bu proje, otonom araçlar için GeoJSON formatında görev dosyaları oluşturup Google Earth Pro ile görselleştirme sistemidir.

## 📋 İçindekiler

- [Proje Amacı](#-proje-amacı)
- [Özellikler](#-özellikler)
- [Dosya Yapısı](#-dosya-yapısı)
- [Kurulum](#-kurulum)
- [Kullanım](#-kullanım)
- [Görev Dosyası Formatı](#-görev-dosyası-formatı)
- [Google Earth Entegrasyonu](#-google-earth-entegrasyonu)
- [Teknik Detaylar](#-teknik-detaylar)

## 🎯 Proje Amacı

Otonom araçlar için GPS koordinatları ve local koordinat sistemi kullanan görev noktalarını:
- GeoJSON formatında saklama
- Python ile analiz etme
- Google Earth Pro'da 3D görselleştirme
- Detaylı raporlama

## ✨ Özellikler

### 📍 Görev Noktası Yönetimi
- **Datum Noktası**: Referans koordinat sistemi
- **Start Noktası**: Araç başlangıç konumu
- **Görev Noktaları**: Belirli görevlerin yapılacağı konumlar
- **Park Girişi**: Son konum

### 🌍 Google Earth Pro Entegrasyonu
- Otomatik KML dosyası oluşturma
- Google Earth Pro'yu otomatik açma
- Renkli pin'ler ve açıklamalar
- Rota çizgileri
- Detaylı bilgi balonları

### 📊 Analiz Araçları
- GPS ve local koordinat dönüşümü
- Mesafe hesaplamaları
- Heading (yön) analizleri
- Matplotlib ile görselleştirme
- Pandas DataFrame desteği

## 📁 Dosya Yapısı

```
📂 Proje/
├── 📄 geojson_reader.py          # Ana Python kodu
├── 📄 pist_gorev.geojson         # Görev dosyası
├── 📄 pist_gorev.kml             # Otomatik oluşturulan KML
├── 📄 pist_gorev_rapor.txt       # Analiz raporu
└── 📄 README.md                  # Bu dosya
```

## 🔧 Kurulum

### Gereksinimler
- **Python 3.6+**
- **Google Earth Pro** (önerilen)
- Gerekli Python kütüphaneleri

### Kütüphane Kurulumu
```bash
pip install pandas matplotlib numpy
```

### macOS için Python
```bash
# Python kontrolü
python3 --version

# Eğer yoksa Homebrew ile
brew install python
```

## 🚀 Kullanım

### Temel Kullanım
```bash
# Ana kodu çalıştır
python3 geojson_reader.py
```

### Manuel Kullanım
```python
from geojson_reader import GelismisGeoJSONOkuyucu

# Okuyucu oluştur
okuyucu = GelismisGeoJSONOkuyucu("pist_gorev.geojson")

# İşlemleri sırayla çalıştır
okuyucu.dosya_oku()
okuyucu.gorevleri_ayikla()
okuyucu.ozet_goster()
okuyucu.harita_ciz()
okuyucu.google_earth_ac()
```

## 📄 Görev Dosyası Formatı

### GeoJSON Yapısı
```json
{
  "type": "FeatureCollection",
  "features": [
    {
      "type": "Feature",
      "properties": {
        "name": "datum",
        "description": "Referans Noktası",
        "local_x": 0.0,
        "local_y": 0.0,
        "heading": 225.0
      },
      "geometry": {
        "type": "Point",
        "coordinates": [29.5089665, 40.790296]
      }
    }
  ]
}
```

### Nokta Tipleri
- **datum**: Referans koordinat sistemi (0,0)
- **start**: Araç başlangıç konumu
- **gorev_X**: Görev noktaları (X = sıra numarası)
- **park_giris**: Son park konumu

### Koordinat Sistemi
- **GPS**: `[boylam, enlem]` formatında WGS84
- **Local**: Datum noktasına göre metre cinsinden (X: doğu-batı, Y: kuzey-güney)
- **Heading**: Kuzey referansına göre derece (0°=Kuzey, 90°=Doğu, 180°=Güney, 270°=Batı)

## 🌍 Google Earth Entegrasyonu

### Otomatik KML Oluşturma
Sistem otomatik olarak şu özelliklerde KML dosyası oluşturur:

#### Pin Türleri
- 🎯 **Görev Noktaları**: Yeşil daire pin'ler
- 🚀 **Start**: Mavi daire pin
- 🅿️ **Park Girişi**: Turuncu daire pin
- ⭐ **Datum**: Büyük mavi yıldız

#### Rota Özellikleri
- **Kırmızı çizgiler**: Görevler arası hareket rotası
- **Kalın çizgi**: 4px genişlik
- **Sıralı bağlantı**: Datum → Görev 1 → Görev 2 → Park

#### Bilgi Balonları
Her pin'e tıklandığında görünen bilgiler:
- 📝 Görev açıklaması
- 📍 GPS koordinatları (6 haneli hassasiyetle)
- 📐 Local pozisyon (metre cinsinden)
- 🧭 Heading (derece + yön adı)
- ℹ️ Otonom araç bilgileri

### Google Earth Pro Açma
```python
# Sistem otomatik olarak şu yolları dener:
paths = [
    "/Applications/Google Earth Pro.app",
    "/Applications/Google Earth.app", 
    "Google Earth Pro",
    "Google Earth"
]
```

## 🔧 Teknik Detaylar

### Koordinat Dönüşümü
```python
# GPS'den Local'e dönüşüm
lat_to_meter = 111320  # 1 derece enlem ≈ 111.32 km
lon_to_meter = 111320 * cos(enlem * π/180)  # Boylam enlemle değişir

local_x = (gps_lon - datum_lon) * lon_to_meter
local_y = (gps_lat - datum_lat) * lat_to_meter
```

### Heading Sistemi
- **0°**: Kuzey ⬆️
- **90°**: Doğu ➡️
- **180°**: Güney ⬇️
- **270°**: Batı ⬅️

### Mesafe Hesaplama
```python
import math
mesafe = math.sqrt((x2-x1)**2 + (y2-y1)**2)
```

## 📊 Çıktı Örnekleri

### Terminal Çıktısı
```
✅ Dosya başarıyla okundu: pist_gorev.geojson
✅ 4 görev noktası bulundu

==================================================
📋 GELİŞMİŞ GÖREV DOSYASI ÖZETİ
==================================================
🎯 DATUM: Referans Noktası - a1 ve A2 arası
   📍 GPS: (40.790296, 29.508967)
   🧭 Heading: 225.0°

📍 GÖREV NOKTALARI (4 adet):

1. 🚀 START
   📝 Otonom araç başlangıç konumu
   📍 GPS: (40.790296, 29.508967)
   📐 Local: (0.00m, 0.00m)
   🧭 Heading: 225.0°
```

### Matplotlib Grafikleri
- **Sol grafik**: GPS koordinatları + rota çizgisi
- **Sağ grafik**: Local koordinatlar + heading okları

### KML Dosyası
Otomatik oluşturulan `pist_gorev.kml` dosyası Google Earth'te açılabilir.

### Rapor Dosyası
```
📊 GÖREV DOSYASI ANALİZ RAPORU
==================================================
📄 Dosya: pist_gorev.geojson
📍 Toplam Nokta: 5
🎯 Görev Sayısı: 2
📏 Toplam Mesafe: 45.67 metre

📐 MESAFE ANALİZİ:
------------------------------
datum → start        :   0.00m
start → gorev_1      :  23.15m
gorev_1 → gorev_2    :  22.87m
gorev_2 → park_giris :  23.45m
```

## 🎯 Kullanım Senaryoları

### 1. Otonom Araç Test Pisti
- Test pistinde belirli noktalarda görevler
- GPS tabanlı navigation
- Heading kontrolü

### 2. Drone Haritalama
- Belirli noktaları ziyaret etme
- Koordinat sistemli çalışma
- 3D görselleştirme

### 3. Robot Navigation
- Kapalı alan navigasyonu
- Local koordinat sistemi
- Yön kontrolü

## 🔍 Sorun Giderme

### Google Earth Pro Açılmıyor
```bash
# Manuel kontrol
ls "/Applications/Google Earth Pro.app"

# Alternatif yollar
open -a "Google Earth Pro" pist_gorev.kml
```

### Python Kütüphane Sorunları
```bash
# Kütüphaneleri güncelle
pip install --upgrade pandas matplotlib numpy

# macOS için
pip3 install pandas matplotlib numpy
```

### Dosya Bulunamadı
```bash
# Dosya konumunu kontrol et
pwd
ls *.geojson

# Dosya yolunu tam belirt
python3 -c "import os; print(os.getcwd())"
```

## 📝 Notlar

### Heading vs Rota Yönü
- **Heading**: Aracın o noktada bakacağı yön (şerit yönü)
- **Rota**: Bir sonraki hedefe gidiş yönü
- **Kırmızı çizgiler**: Rota bağlantıları (Google Earth'te)

### Koordinat Hassasiyeti
- **GPS**: 6 haneli hassasiyet (~1 metre)
- **Local**: 2 haneli hassasiyet (cm)
- **Heading**: 1 haneli hassasiyet (derece)

## 🚀 Gelecek Geliştirmeler

- [ ] Daha fazla görev noktası tipi
- [ ] Yükseklik (altitude) desteği
- [ ] Gerçek zamanlı araç takibi
- [ ] Web tabanlı görselleştirme
- [ ] Çoklu araç desteği

## 📞 İletişim

Bu proje otonom araç navigation sistemleri için geliştirilmiştir. Teknik sorular ve öneriler için issue açabilirsiniz.

---

**🎯 Başarılı Test Örneği:**  
İstanbul'daki test pistinde 2 görev noktası, Google Earth Pro'da görselleştirme ✅
