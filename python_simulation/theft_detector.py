def detect_theft_status(inside_geofence, vehicle_locked, speed):
    """
    Evaluates vehicle telemetry and control state to determine security status and alert type.
    
    Returns a tuple: (status: str, alert_type: str)
    Statuses: "SAFE", "THEFT DETECTED", "GEOFENCE BREACH"
    Alert Types: "NONE", "UNAUTHORIZED IGNITION", "TOWED/MOVED OUTSIDE ZONE", "VEHICLE EXITING SAFE ZONE"
    """
    # Case 1: Engine is LOCKED but vehicle is moving
    if vehicle_locked and speed > 5.0:
        return "THEFT DETECTED", "UNAUTHORIZED IGNITION"
        
    # Case 2: Engine is LOCKED and vehicle has been moved outside safe zone (Towed theft)
    if vehicle_locked and not inside_geofence:
        return "THEFT DETECTED", "TOWED/MOVED OUTSIDE ZONE"
        
    # Case 3: Engine is UNLOCKED but vehicle is outside safe zone (Geofence Breach)
    if not inside_geofence and not vehicle_locked:
        return "GEOFENCE BREACH", "VEHICLE EXITING SAFE ZONE"
        
    # Case 4: Vehicle is inside safe zone and either parked or driven normally
    return "SAFE", "NONE"

if __name__ == "__main__":
    # Test cases
    print("Locked, inside, speed 0:", detect_theft_status(True, True, 0.0))
    print("Locked, inside, speed 15:", detect_theft_status(True, True, 15.0))
    print("Locked, outside, speed 0 (towed):", detect_theft_status(False, True, 0.0))
    print("Unlocked, outside, speed 40 (normal out of zone):", detect_theft_status(False, False, 40.0))