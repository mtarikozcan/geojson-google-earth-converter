import json
import os
import subprocess
import webbrowser
from typing import Dict, List, Tuple, Optional
from xml.etree.ElementTree import Element, SubElement, tostring
from xml.dom import minidom

import matplotlib.pyplot as plt
import numpy as np

# Constants
GOOGLE_EARTH_PATHS = [
    "/Applications/Google Earth Pro.app",
    "/Applications/Google Earth.app", 
    "Google Earth Pro",
    "Google Earth"
]

DEFAULT_COLORS = {
    'datum': 'ffff0000',     # Blue
    'mission': 'ff00ff00',   # Green 
    'start': 'ffff0000',     # Blue
    'park': 'ff0080ff',      # Orange
    'route': 'ff0000ff'      # Red
}

DEFAULT_SCALES = {
    'datum': '2.0',
    'mission': '1.8',
    'start': '1.5',
    'park': '1.5'
}

DIRECTION_RANGES = {
    'north': (315, 45),
    'east': (45, 135),
    'south': (135, 225),
    'west': (225, 315)
}

class GeoJSONMissionReader:
    def __init__(self, file_path: str) -> None:
        """
        Initialize GeoJSON Mission Reader.
        
        Args:
            file_path: Path to the GeoJSON mission file
        """
        self.file_path = file_path
        self.data = None
        self.missions = []
        self.datum = None
        
    def load_file(self) -> Optional[Dict]:
        """
        Load and parse GeoJSON file.
        
        Returns:
            Parsed GeoJSON data as dictionary, None if error occurs
        """
        try:
            if not os.path.exists(self.file_path):
                raise FileNotFoundError(f"File does not exist: {self.file_path}")
                
            with open(self.file_path, 'r', encoding='utf-8') as file:
                self.data = json.load(file)
                
                # Validate GeoJSON structure
                if not isinstance(self.data, dict):
                    raise ValueError("Invalid GeoJSON: Root must be an object")
                if self.data.get('type') != 'FeatureCollection':
                    raise ValueError("Invalid GeoJSON: Must be a FeatureCollection")
                if 'features' not in self.data:
                    raise ValueError("Invalid GeoJSON: Missing features array")
                    
                print(f"✅ File loaded successfully: {self.file_path}")
                return self.data
                
        except FileNotFoundError as e:
            print(f"❌ File error: {e}")
            return None
        except json.JSONDecodeError as e:
            print(f"❌ JSON parsing error: {e}")
            return None
        except ValueError as e:
            print(f"❌ Data validation error: {e}")
            return None
        except Exception as e:
            print(f"❌ Unexpected error: {e}")
            return None
    
    def extract_missions(self) -> List[Dict]:
        """
        Extract mission points from loaded GeoJSON data.
        
        Returns:
            List of mission point dictionaries
        """
        if not self.data:
            print("❌ Load file first!")
            return []
        
        self.missions = []
        
        for feature in self.data['features']:
            props = feature['properties']
            coords = feature['geometry']['coordinates']
            
            mission = {
                'name': props.get('name', ''),
                'description': props.get('description', ''),
                'local_x': props.get('local_x', 0.0),
                'local_y': props.get('local_y', 0.0),
                'heading': props.get('heading', 0.0),
                'gps_lon': coords[0],
                'gps_lat': coords[1]
            }
            
            if props.get('name') == 'datum':
                self.datum = mission
            else:
                self.missions.append(mission)
        
        print(f"✅ {len(self.missions)} mission points found")
        return self.missions
    
    def create_kml(self) -> str:
        """
        Generate KML file for Google Earth visualization.
        
        Returns:
            Path to created KML file
        """
        if not self.missions:
            print("❌ Missions not extracted yet!")
            return ""
        
        # KML root elementi
        kml = Element('kml', xmlns="http://www.opengis.net/kml/2.2")
        document = SubElement(kml, 'Document')
        SubElement(document, 'name').text = 'Autonomous Vehicle Mission Route'
        SubElement(document, 'description').text = f'File: {os.path.basename(self.file_path)}'
        
        # Style definitions
        self._add_kml_styles(document)
        
        # Datum point
        if self.datum:
            self._add_kml_point(document, self.datum, 'datum_style', '⭐ DATUM')
        
        # Mission points
        for i, mission in enumerate(self.missions, 1):
            # Style selection
            if 'mission' in mission['name'] or 'gorev' in mission['name']:
                style = 'mission_style'
                name = f"🎯 {mission['name'].upper()}"
            elif 'start' in mission['name']:
                style = 'start_style' 
                name = f"🚀 {mission['name'].upper()}"
            elif 'park' in mission['name']:
                style = 'park_style'
                name = f"🅿️ {mission['name'].upper()}"
            else:
                style = 'mission_style'
                name = f"📍 {mission['name'].upper()}"
                
            self._add_kml_point(document, mission, style, name)
        
        # Add route line
        self._add_kml_route(document)
        
        # Save KML file
        kml_file = self.file_path.replace('.geojson', '.kml')
        self._save_kml(kml, kml_file)
        
        return kml_file
    
    def _add_kml_styles(self, document: Element) -> None:
        """
        Add KML style definitions for different point types.
        
        Args:
            document: KML document element
        """
        # Datum style (Large blue star)
        style = SubElement(document, 'Style', id='datum_style')
        icon_style = SubElement(style, 'IconStyle')
        SubElement(icon_style, 'color').text = 'ffff0000'  # Blue
        SubElement(icon_style, 'scale').text = '2.0'
        icon = SubElement(icon_style, 'Icon')
        SubElement(icon, 'href').text = 'http://maps.google.com/mapfiles/kml/shapes/star.png'
        
        # Mission style (Large green pin)
        style = SubElement(document, 'Style', id='mission_style')
        icon_style = SubElement(style, 'IconStyle')
        SubElement(icon_style, 'color').text = 'ff00ff00'  # Green
        SubElement(icon_style, 'scale').text = '1.8'
        icon = SubElement(icon_style, 'Icon')
        SubElement(icon, 'href').text = 'http://maps.google.com/mapfiles/kml/paddle/grn-circle.png'
        
        # Start point (Blue pin)
        style = SubElement(document, 'Style', id='start_style')
        icon_style = SubElement(style, 'IconStyle')
        SubElement(icon_style, 'color').text = 'ffff0000'  # Blue
        SubElement(icon_style, 'scale').text = '1.5'
        icon = SubElement(icon_style, 'Icon')
        SubElement(icon, 'href').text = 'http://maps.google.com/mapfiles/kml/paddle/blu-circle.png'
        
        # Park entry (Orange pin)
        style = SubElement(document, 'Style', id='park_style')
        icon_style = SubElement(style, 'IconStyle')
        SubElement(icon_style, 'color').text = 'ff0080ff'  # Orange
        SubElement(icon_style, 'scale').text = '1.5'
        icon = SubElement(icon_style, 'Icon')
        SubElement(icon, 'href').text = 'http://maps.google.com/mapfiles/kml/paddle/orange-circle.png'
        
        # Route line style (Thick red)
        style = SubElement(document, 'Style', id='rota_style')
        line_style = SubElement(style, 'LineStyle')
        SubElement(line_style, 'color').text = 'ff0000ff'  # Red line
        SubElement(line_style, 'width').text = '4'
    
    def _add_kml_point(self, document: Element, point: Dict, style_id: str, name: str) -> None:
        """
        Add a point to KML with detailed information balloon.
        
        Args:
            document: KML document element
            point: Mission point data
            style_id: Style ID for the point
            name: Display name for the point
        """
        placemark = SubElement(document, 'Placemark')
        SubElement(placemark, 'name').text = name
        SubElement(placemark, 'styleUrl').text = f"#{style_id}"
        
        # Detailed description with information balloon
        direction_name = self._heading_to_direction(point['heading'])
        
        description = f"""
        <![CDATA[
        <div style="font-family: Arial, sans-serif; font-size: 12px;">
            <h3 style="color: #2E7D32; margin: 5px 0;">🎯 {point['name'].upper()}</h3>
            <hr style="border: 1px solid #ddd;">
            
            <p><b>📝 Description:</b><br/>{point['description']}</p>
            
            <table style="width: 100%; border-collapse: collapse;">
                <tr style="background-color: #f5f5f5;">
                    <td style="padding: 5px; border: 1px solid #ddd;"><b>📍 GPS Coordinates</b></td>
                    <td style="padding: 5px; border: 1px solid #ddd;">{point['gps_lat']:.6f}, {point['gps_lon']:.6f}</td>
                </tr>
                <tr>
                    <td style="padding: 5px; border: 1px solid #ddd;"><b>📐 Local Position</b></td>
                    <td style="padding: 5px; border: 1px solid #ddd;">X: {point['local_x']:.2f}m, Y: {point['local_y']:.2f}m</td>
                </tr>
                <tr style="background-color: #f5f5f5;">
                    <td style="padding: 5px; border: 1px solid #ddd;"><b>🧭 Heading</b></td>
                    <td style="padding: 5px; border: 1px solid #ddd;">{point['heading']}° ({direction_name})</td>
                </tr>
            </table>
            
            <div style="margin-top: 10px; padding: 8px; background-color: #e8f5e8; border-radius: 4px;">
                <small><b>ℹ️ Autonomous Vehicle Info:</b><br/>
                Vehicle will face {direction_name} direction at this point and execute the specified mission.</small>
            </div>
        </div>
        ]]>
        """
        SubElement(placemark, 'description').text = description
        
        # Location
        point_elem = SubElement(placemark, 'Point')
        SubElement(point_elem, 'coordinates').text = f"{point['gps_lon']},{point['gps_lat']},0"
        
        # Height setting (to appear above ground)
        SubElement(point_elem, 'altitudeMode').text = 'relativeToGround'
    
    def _heading_to_direction(self, heading: float) -> str:
        """
        Convert heading degrees to cardinal direction name.
        
        Args:
            heading: Heading in degrees (0-360)
            
        Returns:
            Direction name with emoji
        """
        # Normalize heading to 0-360 range
        heading = heading % 360
        
        for direction, (start, end) in DIRECTION_RANGES.items():
            if start > end:  # Handle north range that crosses 360/0
                if heading >= start or heading < end:
                    break
            else:
                if start <= heading < end:
                    break
        
        direction_map = {
            'north': "North ⬆️",
            'east': "East ➡️", 
            'south': "South ⬇️",
            'west': "West ⬅️"
        }
        
        return direction_map.get(direction, "North ⬆️")
    
    def _add_kml_route(self, document: Element) -> None:
        """
        Add route line connecting all mission points.
        
        Args:
            document: KML document element
        """
        placemark = SubElement(document, 'Placemark')
        SubElement(placemark, 'name').text = '🛣️ Mission Route'
        SubElement(placemark, 'styleUrl').text = '#rota_style'
        
        line_string = SubElement(placemark, 'LineString')
        SubElement(line_string, 'tessellate').text = '1'
        
        # Add coordinates in sequence
        coordinates = []
        if self.datum:
            coordinates.append(f"{self.datum['gps_lon']},{self.datum['gps_lat']},0")
        
        for mission in self.missions:
            coordinates.append(f"{mission['gps_lon']},{mission['gps_lat']},0")
            
        SubElement(line_string, 'coordinates').text = ' '.join(coordinates)
    
    def _save_kml(self, kml: Element, file_name: str) -> str:
        """
        Save KML element to file with proper formatting.
        
        Args:
            kml: KML root element
            file_name: Output file path
            
        Returns:
            Path to saved file
        """
        rough_string = tostring(kml, 'utf-8')
        reparsed = minidom.parseString(rough_string)
        
        with open(file_name, 'w', encoding='utf-8') as f:
            f.write(reparsed.toprettyxml(indent="  "))
        
        print(f"📄 KML file created: {file_name}")
        return file_name
    
    def launch_google_earth(self) -> None:
        """
        Launch Google Earth Pro with the generated KML file.
        Attempts multiple methods to find and launch the application.
        """
        print("🌍 Launching Google Earth Pro...")
        
        # Create KML file
        kml_file = self.create_kml()
        
        try:
            # Different ways to launch Google Earth Pro on macOS
            opened = False
            for path in GOOGLE_EARTH_PATHS:
                try:
                    if path.startswith("/Applications"):
                        # Try with full path
                        if os.path.exists(path):
                            subprocess.run(["open", path, kml_file], check=True)
                            print(f"✅ Google Earth Pro launched: {path}")
                            opened = True
                            break
                    else:
                        # Try with application name
                        subprocess.run(["open", "-a", path, kml_file], check=True, 
                                     stderr=subprocess.DEVNULL)
                        print(f"✅ Google Earth Pro launched: {path}")
                        opened = True
                        break
                except:
                    continue
            
            if not opened:
                print("⚠️ Google Earth Pro not found, manual instructions:")
                print(f"   1. Open Google Earth Pro manually")
                print(f"   2. File → Open → Select {kml_file}")
                print("   3. Mission points will load automatically!")
                
                # Show KML file in Finder
                subprocess.run(["open", "-R", kml_file])
                
        except Exception as e:
            print(f"❌ Error: {e}")
            print(f"📁 KML file created: {kml_file}")
            print("   You can open it manually in Google Earth Pro!")
    
    def launch_google_earth_web(self) -> None:
        """
        Launch Google Earth web version centered on datum point.
        """
        if self.datum:
            lat, lon = self.datum['gps_lat'], self.datum['gps_lon']
            # Zoom level and angle settings
            url = f"https://earth.google.com/web/@{lat},{lon},200a,1000d,35y,0h,45t,0r"
            webbrowser.open(url)
            print(f"🌐 Google Earth web launched: {lat}, {lon}")
        else:
            print("❌ Datum point not found!")
    
    def display_summary(self) -> None:
        """
        Display a formatted summary of mission file contents.
        """
        if not self.missions:
            print("❌ Missions not extracted yet!")
            return
        
        print("\n" + "="*60)
        print("📋 MISSION FILE SUMMARY")
        print("="*60)
        
        if self.datum:
            print(f"🎯 DATUM: {self.datum['description']}")
            print(f"   📍 GPS: ({self.datum['gps_lat']:.6f}, {self.datum['gps_lon']:.6f})")
            print(f"   🧭 Heading: {self.datum['heading']}°")
        
        print(f"\n📍 MISSION POINTS ({len(self.missions)} total):")
        for i, mission in enumerate(self.missions, 1):
            print(f"\n{i}. 🎯 {mission['name'].upper()}")
            print(f"   📝 {mission['description']}")
            print(f"   📍 GPS: ({mission['gps_lat']:.6f}, {mission['gps_lon']:.6f})")
            print(f"   📐 Local: ({mission['local_x']:.2f}m, {mission['local_y']:.2f}m)")
            print(f"   🧭 Heading: {mission['heading']}°")
        
        print(f"\n🌍 Google Earth command: python3 -c \"from geojson_reader import *; reader = GeoJSONMissionReader('{self.file_path}'); reader.load_file(); reader.extract_missions(); reader.launch_google_earth()\"")
    
    def visualize(self, figsize: Tuple[int, int] = (15, 8)) -> None:
        """
        Create matplotlib visualization with GPS and local coordinate plots.
        
        Args:
            figsize: Figure size as (width, height) tuple
        """
        if not self.missions:
            print("❌ Missions not extracted yet!")
            return
        
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=figsize)
        
        # GPS Coordinates
        gps_lats = [m['gps_lat'] for m in self.missions]
        gps_lons = [m['gps_lon'] for m in self.missions]
        
        ax1.scatter(gps_lons, gps_lats, c='red', s=120, alpha=0.8, edgecolor='black')
        if self.datum:
            ax1.scatter(self.datum['gps_lon'], self.datum['gps_lat'], 
                       c='blue', s=200, marker='*', label='Datum', edgecolor='black')
        
        # Rota çizgisi
        if self.datum:
            rota_lons = [self.datum['gps_lon']] + gps_lons
            rota_lats = [self.datum['gps_lat']] + gps_lats
            ax1.plot(rota_lons, rota_lats, 'b--', alpha=0.6, linewidth=2, label='Rota')
        
        # Add point labels
        for mission in self.missions:
            ax1.annotate(mission['name'], 
                        (mission['gps_lon'], mission['gps_lat']),
                        xytext=(8, 8), textcoords='offset points',
                        fontsize=9, fontweight='bold')
        
        ax1.set_xlabel('Longitude (GPS)')
        ax1.set_ylabel('Latitude (GPS)')
        ax1.set_title('🌍 GPS Coordinates + Route')
        ax1.grid(True, alpha=0.3)
        ax1.legend()
        
        # Local Coordinates + Heading
        local_xs = [m['local_x'] for m in self.missions]
        local_ys = [m['local_y'] for m in self.missions]
        
        ax2.scatter(local_xs, local_ys, c='green', s=120, alpha=0.8, edgecolor='black')
        ax2.scatter(0, 0, c='blue', s=200, marker='*', label='Datum (0,0)', edgecolor='black')
        
        # Rota çizgisi
        rota_xs = [0] + local_xs
        rota_ys = [0] + local_ys
        ax2.plot(rota_xs, rota_ys, 'b--', alpha=0.6, linewidth=2, label='Rota')
        
        # Draw heading arrows
        import numpy as np
        for mission in self.missions:
            heading_rad = np.radians(mission['heading'])
            dx = 3 * np.sin(heading_rad)
            dy = 3 * np.cos(heading_rad)
            ax2.arrow(mission['local_x'], mission['local_y'], dx, dy,
                     head_width=1, head_length=1, fc='orange', ec='red', linewidth=2)
            
            # Add point labels
            ax2.annotate(f"{mission['name']}\n{mission['heading']}°", 
                        (mission['local_x'], mission['local_y']),
                        xytext=(10, 10), textcoords='offset points',
                        fontsize=8, fontweight='bold')
        
        ax2.set_xlabel('Local X (meters)')
        ax2.set_ylabel('Local Y (meters)')
        ax2.set_title('📐 Local Coordinates + Heading Arrows')
        ax2.grid(True, alpha=0.3)
        ax2.legend()
        ax2.axis('equal')
        
        plt.tight_layout()
        plt.show()
        
        # Google Earth launch option
        answer = input("\n🌍 Would you like to launch Google Earth? (y/n): ")
        if answer.lower() in ['y', 'yes']:
            self.launch_google_earth()


def main():
    """Main function - Advanced usage"""
    file_path = "sample_mission.geojson"
    
    print("🚀 GEOJSON MISSION READER")
    print("="*50)
    
    reader = GeoJSONMissionReader(file_path)
    reader.load_file()
    reader.extract_missions()
    reader.display_summary()
    reader.visualize()


if __name__ == "__main__":
    main()