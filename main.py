import sys
import os
import argparse

# Ensure local directories can be resolved
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from python_simulation.gps_reader import generate_scenario_data
from python_simulation.geofence import check_geofence
from python_simulation.theft_detector import detect_theft_status
from python_simulation.alerts import send_alert
from python_simulation.logger import save_log
from python_simulation.report_generator import generate_pdf_report
from python_simulation.maps import generate_map_link

def run_simulation(scenario="Normal", num_steps=20, lock_state=False):
    """
    Executes a virtual GPS tracking and theft prevention simulation sequence.
    """
    print("=" * 60)
    print(f"[START] STARTING FLEETGUARD VIRTUAL GPS SIMULATION")
    print(f"   Scenario  : {scenario}")
    print(f"   Datapoints: {num_steps}")
    print(f"   Lock State: {'LOCKED (Relay Opened)' if lock_state else 'UNLOCKED (Relay Closed)'}")
    print("=" * 60)

    # 1. Generate path coordinates
    gps_data = generate_scenario_data(scenario, lock_state, num_steps)
    processed_logs = []
    
    # 2. Iterate through each coordinates point
    for index, row in gps_data.iterrows():
        lat = row["latitude"]
        lon = row["longitude"]
        speed = row["speed"]
        
        # Check geofence boundary (500m radius)
        inside_geofence, distance = check_geofence(lat, lon)
        
        # Evaluate security status
        status, alert_type = detect_theft_status(inside_geofence, lock_state, speed)
        
        maps_link = generate_map_link(lat, lon)
        
        # Format terminal log message
        status_symbol = "[OK]  "
        if status == "THEFT DETECTED":
            status_symbol = "[THEFT]"
            # Trigger alert notification
            send_alert(
                message=f"THEFT CONDITION TRIGGERED!\n"
                        f"Alert Type: {alert_type}\n"
                        f"Current Speed: {speed} km/h\n"
                        f"Distance from base: {distance}m\n"
                        f"Google Maps Link: {maps_link}",
                alert_type=alert_type
            )
        elif status == "GEOFENCE BREACH":
            status_symbol = "[WARN] "
            send_alert(
                message=f"GEOFENCE VIOLATION DETECTED!\n"
                        f"Distance from base: {distance}m (Safe Limit: 500m)\n"
                        f"Google Maps Link: {maps_link}",
                alert_type=alert_type
            )
            
        print(
            f"[{row['timestamp']}] {status_symbol} Status: {status:<15} | "
            f"Lat: {lat:<10} | Lon: {lon:<10} | Speed: {speed:<5} km/h | Dist: {distance}m"
        )
        
        processed_logs.append({
            "timestamp": row["timestamp"],
            "latitude": lat,
            "longitude": lon,
            "speed": speed,
            "status": status,
            "alert_type": alert_type,
            "distance_m": distance
        })

    # 3. Log results to CSV
    log_path = save_log(processed_logs)
    
    # 4. Generate professional PDF report
    print("\n[INFO] Compiling telematics report...")
    pdf_generated = generate_pdf_report(csv_path=log_path, pdf_path="outputs/vehicle_report.pdf")
    
    print("=" * 60)
    print("[FINISHED] VIRTUAL SIMULATION SEQUENCE COMPLETED")
    if pdf_generated:
        print("   - Telemetry CSV: outputs/location_log.csv")
        print("   - PDF Report   : outputs/vehicle_report.pdf")
    print("=" * 60)

def main():
    parser = argparse.ArgumentParser(description="IoT Vehicle Tracking & Theft Prevention Simulator")
    parser.add_argument(
        "--scenario",
        type=str,
        default=None,
        choices=["Normal", "Parked", "Stolen", "Geofence Breach"],
        help="The GPS path scenario to run."
    )
    parser.add_argument(
        "--steps",
        type=int,
        default=20,
        help="Number of telemetry data points to simulate."
    )
    parser.add_argument(
        "--locked",
        action="store_true",
        help="Set the vehicle lock state to True (Relay opened/Ignition OFF)."
    )
    
    args = parser.parse_args()
    
    # If no arguments are passed, show interactive command menu
    if args.scenario is None:
        print("=" * 50)
        print("--- IoT FleetGuard Virtual Simulation Menu ---")
        print("=" * 50)
        print("1. Normal Driving Path (Stay in safe zone)")
        print("2. Parked Vehicle State (Stationary & safe)")
        print("3. Stolen Vehicle Simulation (Locked & moved/driven)")
        print("4. Geofence Breach Scenario (Unlocked but driven far)")
        print("=" * 50)
        
        choice = input("Select a scenario to run (1-4): ").strip()
        scenario_map = {
            "1": ("Normal", False),
            "2": ("Parked", True),
            "3": ("Stolen", True),
            "4": ("Geofence Breach", False)
        }
        
        if choice in scenario_map:
            scen, lock = scenario_map[choice]
            run_simulation(scen, args.steps, lock)
        else:
            print("[ERROR] Invalid choice. Defaulting to Scenario 1 (Normal).")
            run_simulation("Normal", args.steps, False)
    else:
        run_simulation(args.scenario, args.steps, args.locked)

if __name__ == "__main__":
    main()