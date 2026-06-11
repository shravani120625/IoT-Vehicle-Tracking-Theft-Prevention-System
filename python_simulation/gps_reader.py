import pandas as pd
import numpy as np
import datetime

# Safe boundary center coordinate
SAFE_LAT = 21.1458
SAFE_LON = 79.0882

def generate_scenario_data(scenario="Normal", lock_state=False, num_steps=20):
    """
    Programmatically generates GPS coordinate telemetry representing different vehicle behaviors.
    
    Scenarios:
    1. Normal: Vehicle moves randomly within the 500m geofence.
    2. Parked: Vehicle remains static at base coordinate, speed 0.
    3. Stolen: Vehicle is locked, but starts moving and exits the geofence.
    4. Geofence Breach: Vehicle moves along a linear path far outside the geofence boundary.
    """
    data = []
    base_time = datetime.datetime.now()
    
    current_lat = SAFE_LAT
    current_lon = SAFE_LON
    
    # Simple conversion: 1 degree latitude ~ 111,000 meters.
    # 1 degree longitude ~ 111,000 * cos(lat) meters.
    # For Nagpur, India (lat 21.14), cos(21.14) is approx 0.93.
    meters_to_lat_deg = 1.0 / 111000.0
    meters_to_lon_deg = 1.0 / (111000.0 * 0.93)
    
    np.random.seed(42)  # For reproducible paths

    for i in range(num_steps):
        time_offset = base_time + datetime.timedelta(minutes=i)
        timestamp_str = time_offset.strftime("%Y-%m-%d %H:%M:%S")
        
        if scenario == "Normal":
            # Random walk inside geofence boundary (max ~300 meters offset)
            r_meters = np.random.uniform(5, 30)
            angle = np.random.uniform(0, 2 * np.pi)
            
            # Keep overall displacement small to remain in geofence
            dx = 250 * np.sin(i / 3.0) + np.random.uniform(-20, 20)
            dy = 250 * np.cos(i / 3.0) + np.random.uniform(-20, 20)
            
            current_lat = SAFE_LAT + dy * meters_to_lat_deg
            current_lon = SAFE_LON + dx * meters_to_lon_deg
            speed = np.random.uniform(10, 25)
            
        elif scenario == "Parked":
            # Remains static
            current_lat = SAFE_LAT
            current_lon = SAFE_LON
            speed = 0.0
            
        elif scenario == "Stolen":
            # Vehicle locked, but starts moving out of safe zone
            speed = 10 + i * 3.5  # Speed increases
            # Straight path going North-East, quickly crossing 500m (approx 0.0045 deg)
            dist_meters = i * 65  # 65 meters per step
            current_lat = SAFE_LAT + (dist_meters * 0.707) * meters_to_lat_deg
            current_lon = SAFE_LON + (dist_meters * 0.707) * meters_to_lon_deg
            
        elif scenario == "Geofence Breach":
            # Vehicle travels in a straight line out of the safe zone (unlocked or locked)
            speed = 30.0 + np.random.uniform(-5, 5)
            dist_meters = i * 120  # 120 meters per step, will go up to ~2.4km
            current_lat = SAFE_LAT + (dist_meters * 0.5) * meters_to_lat_deg
            current_lon = SAFE_LON + (dist_meters * 0.866) * meters_to_lon_deg
            
        else:
            # Default fallback
            current_lat = SAFE_LAT
            current_lon = SAFE_LON
            speed = 0.0

        data.append({
            "timestamp": timestamp_str,
            "latitude": round(current_lat, 6),
            "longitude": round(current_lon, 6),
            "speed": round(speed, 2),
            "lock_state": "LOCKED" if lock_state else "UNLOCKED",
            "scenario": scenario
        })
        
    df = pd.DataFrame(data)
    # Save the generated data to gps_data.csv for reference
    df.to_csv("data/gps_data.csv", index=False)
    return df

if __name__ == "__main__":
    df = generate_scenario_data("Normal", False)
    print("Sample Normal Scenario GPS Data:")
    print(df.head())