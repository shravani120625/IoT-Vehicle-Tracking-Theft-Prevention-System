def send_alert(message, alert_type="ALERT"):
    """
    Simulates sending high-priority alerts to the vehicle owner.
    In a physical deployment, this would trigger SMS (Twilio) or Telegram notifications.
    Uses basic ASCII characters for console stability on Windows systems.
    """
    print("\n" + "!" * 50)
    print(f"  [ALERT] SYSTEM NOTIFICATION - {alert_type}")
    print(f"  {message}")
    print("!" * 50 + "\n")
    return True

if __name__ == "__main__":
    send_alert("Vehicle moved outside geofence!", "GEOFENCE BREACH")