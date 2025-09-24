import json
import pandas as pd
import matplotlib.pyplot as plt
from typing import Dict, List, Tuple
import os

class GeoJSONGorevOkuyucu:
    def __init__(self, dosya_yolu: str):
        """
        GeoJSON görev dosyalarını okuyup analiz eden sınıf
        
        Args:
            dosya_yolu (str): GeoJSON dosyasının yolu
        """
        self.dosya_yolu = dosya_yolu
        self.veri = None
        self.gorevler = []
        self.datum = None
        
    def dosya_oku(self) -> Dict:
        """GeoJSON dosyasını okur"""
        try:
            with open(self.dosya_yolu, 'r', encoding='utf-8') as dosya:
                self.veri = json.load(dosya)
                print(f"✅ Dosya başarıyla okundu: {self.dosya_yolu}")
                return self.veri
        except FileNotFoundError:
            print(f"❌ Dosya bulunamadı: {self.dosya_yolu}")
            return None
        except json.JSONDecodeError:
            print(f"❌ JSON formatı hatalı: {self.dosya_yolu}")
            return None
    
    def gorevleri_ayikla(self) -> List[Dict]:
        """Görev noktalarını ayıklar ve sıralar"""
        if not self.veri:
            print("❌ Önce dosyayı okumalısınız!")
            return []
        
        self.gorevler = []
        
        for feature in self.veri['features']:
            props = feature['properties']
            coords = feature['geometry']['coordinates']
            
            gorev = {
                'name': props.get('name', ''),
                'description': props.get('description', ''),
                'local_x': props.get('local_x', 0.0),
                'local_y': props.get('local_y', 0.0),
                'heading': props.get('heading', 0.0),
                'gps_lon': coords[0],
                'gps_lat': coords[1]
            }
            
            # Datum noktasını ayır
            if props.get('name') == 'datum':
                self.datum = gorev
            else:
                self.gorevler.append(gorev)
        
        print(f"✅ {len(self.gorevler)} görev noktası bulundu")
        return self.gorevler
    
    def ozet_goster(self):
        """Görev dosyası özetini gösterir"""
        if not self.gorevler:
            print("❌ Görevler henüz ayıklanmadı!")
            return
        
        print("\n" + "="*50)
        print("📋 GÖREV DOSYASI ÖZETİ")
        print("="*50)
        
        if self.datum:
            print(f"🎯 DATUM: {self.datum['description']}")
            print(f"   GPS: ({self.datum['gps_lat']:.6f}, {self.datum['gps_lon']:.6f})")
            print(f"   Heading: {self.datum['heading']}°")
        
        print(f"\n📍 GÖREV NOKTALARI ({len(self.gorevler)} adet):")
        for i, gorev in enumerate(self.gorevler, 1):
            print(f"\n{i}. {gorev['name'].upper()}")
            print(f"   📝 {gorev['description']}")
            print(f"   📍 GPS: ({gorev['gps_lat']:.6f}, {gorev['gps_lon']:.6f})")
            print(f"   📐 Local: ({gorev['local_x']:.2f}m, {gorev['local_y']:.2f}m)")
            print(f"   🧭 Heading: {gorev['heading']}°")
    
    def dataframe_olustur(self) -> pd.DataFrame:
        """Görevleri pandas DataFrame olarak döndürür"""
        if not self.gorevler:
            print("❌ Görevler henüz ayıklanmadı!")
            return pd.DataFrame()
        
        df = pd.DataFrame(self.gorevler)
        print("✅ DataFrame oluşturuldu")
        return df
    
    def harita_ciz(self, figsize: Tuple[int, int] = (12, 8)):
        """Görev noktalarının haritasını çizer"""
        if not self.gorevler:
            print("❌ Görevler henüz ayıklanmadı!")
            return
        
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=figsize)
        
        # GPS Koordinatları
        gps_lats = [g['gps_lat'] for g in self.gorevler]
        gps_lons = [g['gps_lon'] for g in self.gorevler]
        
        ax1.scatter(gps_lons, gps_lats, c='red', s=100, alpha=0.7)
        if self.datum:
            ax1.scatter(self.datum['gps_lon'], self.datum['gps_lat'], 
                       c='blue', s=150, marker='*', label='Datum')
        
        # Nokta isimlerini ekle
        for gorev in self.gorevler:
            ax1.annotate(gorev['name'], 
                        (gorev['gps_lon'], gorev['gps_lat']),
                        xytext=(5, 5), textcoords='offset points')
        
        ax1.set_xlabel('Boylam (GPS)')
        ax1.set_ylabel('Enlem (GPS)')
        ax1.set_title('GPS Koordinatları')
        ax1.grid(True, alpha=0.3)
        ax1.legend()
        
        # Local Koordinatları
        local_xs = [g['local_x'] for g in self.gorevler]
        local_ys = [g['local_y'] for g in self.gorevler]
        
        ax2.scatter(local_xs, local_ys, c='green', s=100, alpha=0.7)
        ax2.scatter(0, 0, c='blue', s=150, marker='*', label='Datum (0,0)')
        
        # Nokta isimlerini ekle
        for gorev in self.gorevler:
            ax2.annotate(gorev['name'], 
                        (gorev['local_x'], gorev['local_y']),
                        xytext=(5, 5), textcoords='offset points')
        
        # Heading oklarını çiz
        for gorev in self.gorevler:
            import numpy as np
            heading_rad = np.radians(gorev['heading'])
            dx = 2 * np.sin(heading_rad)  # Doğu yönü
            dy = 2 * np.cos(heading_rad)  # Kuzey yönü
            ax2.arrow(gorev['local_x'], gorev['local_y'], dx, dy,
                     head_width=0.5, head_length=0.5, fc='orange', ec='orange')
        
        ax2.set_xlabel('Local X (metre)')
        ax2.set_ylabel('Local Y (metre)')
        ax2.set_title('Local Koordinatlar + Heading')
        ax2.grid(True, alpha=0.3)
        ax2.legend()
        ax2.axis('equal')
        
        plt.tight_layout()
        plt.show()
    
    def mesafe_hesapla(self) -> Dict:
        """Görevler arası mesafeleri hesaplar"""
        if len(self.gorevler) < 2:
            return {}
        
        mesafeler = {}
        import math
        
        for i in range(len(self.gorevler) - 1):
            gorev1 = self.gorevler[i]
            gorev2 = self.gorevler[i + 1]
            
            # Local koordinatlarda mesafe
            dx = gorev2['local_x'] - gorev1['local_x']
            dy = gorev2['local_y'] - gorev1['local_y']
            mesafe = math.sqrt(dx**2 + dy**2)
            
            mesafeler[f"{gorev1['name']} → {gorev2['name']}"] = mesafe
        
        # Başlangıçtan son görevler
        if self.datum:
            ilk_gorev = self.gorevler[0]
            dx = ilk_gorev['local_x'] - 0
            dy = ilk_gorev['local_y'] - 0
            mesafe = math.sqrt(dx**2 + dy**2)
            mesafeler[f"datum → {ilk_gorev['name']}"] = mesafe
            
            son_gorev = self.gorevler[-1]
            if son_gorev['name'] != 'park_giris':
                dx = 0 - son_gorev['local_x']
                dy = 0 - son_gorev['local_y']
                mesafe = math.sqrt(dx**2 + dy**2)
                mesafeler[f"{son_gorev['name']} → datum"] = mesafe
        
        return mesafeler
    
    def rapor_olustur(self, kaydet: bool = False):
        """Detaylı analiz raporu oluşturur"""
        if not self.gorevler:
            print("❌ Görevler henüz ayıklanmadı!")
            return
        
        mesafeler = self.mesafe_hesapla()
        toplam_mesafe = sum(mesafeler.values())
        
        rapor = f"""
📊 GÖREV DOSYASI ANALİZ RAPORU
{'='*50}
📄 Dosya: {os.path.basename(self.dosya_yolu)}
📍 Toplam Nokta: {len(self.gorevler) + (1 if self.datum else 0)}
🎯 Görev Sayısı: {len([g for g in self.gorevler if 'gorev' in g['name']])}
📏 Toplam Mesafe: {toplam_mesafe:.2f} metre

📐 MESAFE ANALİZİ:
{'-'*30}
"""
        
        for rota, mesafe in mesafeler.items():
            rapor += f"{rota:<20} : {mesafe:>6.2f}m\n"
        
        rapor += f"\n🧭 HEADING ANALİZİ:\n{'-'*30}\n"
        for gorev in self.gorevler:
            yon = ""
            heading = gorev['heading']
            if 315 <= heading or heading < 45:
                yon = "Kuzey"
            elif 45 <= heading < 135:
                yon = "Doğu"
            elif 135 <= heading < 225:
                yon = "Güney"
            else:
                yon = "Batı"
            
            rapor += f"{gorev['name']:<15} : {heading:>6.1f}° ({yon})\n"
        
        print(rapor)
        
        if kaydet:
            rapor_dosya = self.dosya_yolu.replace('.geojson', '_rapor.txt')
            with open(rapor_dosya, 'w', encoding='utf-8') as f:
                f.write(rapor)
            print(f"📄 Rapor kaydedildi: {rapor_dosya}")


# KULLANIM ÖRNEĞİ
def main():
    """Ana fonksiyon - kullanım örneği"""
    
    # Dosya yolunu belirtin
    dosya_yolu = "pist_gorev.geojson"  # Kendi dosya yolunuzu yazın
    
    # Okuyucu oluştur
    okuyucu = GeoJSONGorevOkuyucu("pist_gorev.geojson")
    
    # Dosyayı oku
    okuyucu.dosya_oku()
    
    # Görevleri ayıkla
    okuyucu.gorevleri_ayikla()
    
    # Özet göster
    okuyucu.ozet_goster()
    
    # DataFrame oluştur
    df = okuyucu.dataframe_olustur()
    if not df.empty:
        print("\n📊 DataFrame:")
        print(df)
    
    # Harita çiz
    okuyucu.harita_ciz()
    
    # Detaylı rapor
    okuyucu.rapor_olustur(kaydet=True)


if __name__ == "__main__":
    main()
