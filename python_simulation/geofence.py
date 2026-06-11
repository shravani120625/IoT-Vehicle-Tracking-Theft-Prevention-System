from geopy.distance import geodesic

# Center Point (Safe Zone)
SAFE_LOCATION = (21.1458, 79.0882)
SAFE_RADIUS = 500  # meters (0.5 km)

def check_geofence(lat, lon):
    """
    Checks if a given coordinate is within the safe geofence radius.
    Returns a tuple of (is_inside: bool, distance_meters: float).
    """
    current_location = (lat, lon)
    
    # Calculate geodesic distance in meters
    distance = geodesic(SAFE_LOCATION, current_location).meters
    
    is_inside = distance <= SAFE_RADIUS
    return is_inside, round(distance, 2)

if __name__ == "__main__":
    inside, dist = check_geofence(21.1458, 79.0882)
    print(f"At base: inside={inside}, distance={dist}m")
    inside, dist = check_geofence(21.1700, 79.1400)
    print(f"Far away: inside={inside}, distance={dist}m")