import pandas as pd
import os

def save_log(logs):
    """
    Saves the list of telemetry records to a CSV file.
    Creates the output directory if it does not exist.
    """
    # Create outputs folder if it doesn't exist
    os.makedirs("outputs", exist_ok=True)
    
    df = pd.DataFrame(logs)
    
    output_path = "outputs/location_log.csv"
    df.to_csv(output_path, index=False)
    
    print(f"[SUCCESS] Telemetry log saved to: {output_path} ({len(df)} records)")
    return output_path