def kmz_to_geojson(kmz_file, output_file):
    """KMZ'yi direkt GeoJSON'a çevir"""
    
    coordinates = extract_kmz_coordinates(kmz_file)
    
    geojson = {
        "type": "FeatureCollection",
        "metadata": {
            "source": "Google Earth KMZ",
            "total_points": len(coordinates),
            "extraction_date": "2025-01-28"
        },
        "features": []
    }
    
    for i, coord in enumerate(coordinates):
        feature = {
            "type": "Feature",
            "properties": {
                "name": coord['name'],
                "original_index": i,
                "type": "waypoint"
            },
            "geometry": {
                "type": "Point",
                "coordinates": [coord['lon'], coord['lat']]
            }
        }
        geojson["features"].append(feature)
    
    # Kaydet
    import json
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(geojson, f, indent=2, ensure_ascii=False)
    
    print(f"🎉 {output_file} oluşturuldu!")
    print(f"📊 {len(coordinates)} waypoint hazır!")

# TEK KOMUT - HEPSİNİ HALLEDİYOR!
kmz_to_geojson('abonya.kmz', 'pist_waypoints.geojson')