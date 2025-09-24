# GeoJSON Mission Reader for Autonomous Vehicles

A Python system for creating, parsing, and visualizing GeoJSON mission files for autonomous vehicle navigation with Google Earth Pro integration.

## Features

### Mission Point Management
- **Datum Point**: Reference coordinate system origin
- **Start Point**: Vehicle initial position  
- **Mission Points**: Task execution locations
- **Park Entry**: Final destination

### Google Earth Pro Integration
- Automatic KML file generation
- Auto-launch Google Earth Pro
- Color-coded pins and descriptions
- Route visualization
- Detailed information balloons

### Analysis Tools
- GPS to local coordinate conversion
- Distance calculations
- Heading analysis
- Matplotlib visualization
- Pandas DataFrame support

## Installation

### Requirements
- Python 3.8+
- Google Earth Pro (recommended)

### Dependencies
```bash
pip install -r requirements.txt
```

## Usage

### Basic Usage
```bash
python geojson_reader.py
```

### Programmatic Usage
```python
from geojson_reader import GeoJSONMissionReader

# Create reader instance
reader = GeoJSONMissionReader("mission_data.geojson")

# Process mission data
reader.load_file()
reader.extract_missions()
reader.display_summary()
reader.visualize()
reader.launch_google_earth()
```

## GeoJSON Format

### File Structure
```json
{
  "type": "FeatureCollection",
  "features": [
    {
      "type": "Feature",
      "properties": {
        "name": "datum",
        "description": "Reference Point",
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

### Point Types
- **datum**: Reference coordinate system (0,0)
- **start**: Vehicle start position
- **mission_X**: Mission points (X = sequence number)
- **park_entry**: Final parking location

### Coordinate System
- **GPS**: `[longitude, latitude]` in WGS84 format
- **Local**: Meters from datum point (X: east-west, Y: north-south)
- **Heading**: Degrees from north (0°=North, 90°=East, 180°=South, 270°=West)

## Google Earth Integration

### Pin Types
- Mission Points: Green circle pins
- Start: Blue circle pin
- Park Entry: Orange circle pin
- Datum: Large blue star

### Route Features
- Red connection lines between points
- 4px line width
- Sequential connections: Datum → Mission 1 → Mission 2 → Park

## Technical Details

### Coordinate Conversion
```python
# GPS to Local conversion
lat_to_meter = 111320  # 1 degree latitude ≈ 111.32 km
lon_to_meter = 111320 * cos(latitude * π/180)

local_x = (gps_lon - datum_lon) * lon_to_meter
local_y = (gps_lat - datum_lat) * lat_to_meter
```

### Heading System
- **0°**: North
- **90°**: East
- **180°**: South
- **270°**: West

## File Structure

```
project/
├── geojson_reader.py          # Main Python module
├── sample_mission.geojson     # Sample mission data
├── requirements.txt           # Python dependencies
├── .gitignore                # Git ignore rules
└── README.md                 # This file
```

## Output Examples

### Terminal Output
```
✅ File loaded successfully: sample_mission.geojson
✅ 4 mission points found

================================================
MISSION FILE SUMMARY
================================================
🎯 DATUM: Reference Point - between a1 and A2
   📍 GPS: (40.790296, 29.508967)
   🧭 Heading: 225.0°

📍 MISSION POINTS (4 total):

1. 🚀 START
   📝 Autonomous vehicle start position
   📍 GPS: (40.790296, 29.508967)
   📐 Local: (0.00m, 0.00m)
   🧭 Heading: 225.0°
```

## Use Cases

### Autonomous Vehicle Testing
- Test track mission execution
- GPS-based navigation
- Heading control validation

### Drone Mapping
- Waypoint navigation
- Coordinate system integration
- 3D visualization

### Robot Navigation
- Indoor/outdoor navigation
- Local coordinate systems
- Direction control

## Development

### Contributing
1. Fork the repository
2. Create a feature branch
3. Make changes following PEP 8 standards
4. Add tests for new functionality
5. Submit a pull request

### Testing
```bash
python -m pytest tests/
```

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Troubleshooting

### Google Earth Pro Not Opening
```bash
# Check installation
ls "/Applications/Google Earth Pro.app"

# Manual launch
open -a "Google Earth Pro" mission_data.kml
```

### Dependencies Issues
```bash
# Update packages
pip install --upgrade -r requirements.txt

# macOS specific
pip3 install -r requirements.txt
```

### File Not Found
```bash
# Check current directory
pwd
ls *.geojson

# Use absolute path
python geojson_reader.py /full/path/to/mission.geojson
```

## Technical Notes

### Coordinate Precision
- **GPS**: 6 decimal places (~1 meter accuracy)
- **Local**: 2 decimal places (centimeter accuracy)
- **Heading**: 1 decimal place (degree accuracy)

### Performance
- Optimized for mission files with up to 1000 waypoints
- Memory efficient JSON parsing
- Fast coordinate transformations