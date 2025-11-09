import os
import time
import requests
import random
import uuid
from datetime import datetime

# -------------------------------------------------------------------
# Configuration (picked from environment or defaults)
# -------------------------------------------------------------------
VEHICLE_SERVICE_URL = os.getenv("VEHICLE_SERVICE_URL", "http://vehicle-service:8000")
TELEMETRY_SERVICE_URL = os.getenv("TELEMETRY_SERVICE_URL", "http://telemetry-service:8001")

# -------------------------------------------------------------------
# Vehicle Utilities
# -------------------------------------------------------------------
def get_registered_vehicles():
    """Fetch all registered vehicles from Vehicle Service"""
    try:
        resp = requests.get(f"{VEHICLE_SERVICE_URL}/vehicles", timeout=5)
        if resp.status_code == 200:
            vehicles = resp.json()
            if isinstance(vehicles, list):
                return vehicles
            print(" Unexpected response format from vehicle-service:", vehicles)
        else:
            print(f" Failed to fetch vehicles: {resp.status_code} - {resp.text}")
    except Exception as e:
        print(" Error connecting to vehicle service:", e)
    return []


def register_demo_vehicles():
    """Register demo vehicles if no vehicles exist"""
    demo_vehicles = [
        {"make": "Tesla", "model": "Model S", "year": 2024},
        {"make": "Ford", "model": "F-150", "year": 2023},
        {"make": "Toyota", "model": "Corolla", "year": 2022}
    ]

    print(" Registering demo vehicles...")
    for v in demo_vehicles:
        v["vin"] = f"VIN-{uuid.uuid4().hex[:8].upper()}"
        v["owner"] = random.choice(["Alice", "Bob", "Charlie", "Dheerendra"])

        try:
            resp = requests.post(f"{VEHICLE_SERVICE_URL}/vehicles", json=v, timeout=5)
            if resp.status_code == 200:
                print(f" Registered {v['make']} {v['model']} ({v['vin']}) for {v['owner']}")
            else:
                print(f" Failed to register {v['make']} {v['model']}: {resp.text}")
        except Exception as e:
            print(" Error registering vehicle:", e)

    print(" Demo vehicle registration complete.\n")


# -------------------------------------------------------------------
# Telemetry Utilities
# -------------------------------------------------------------------
def send_telemetry(vehicle):
    """Send random telemetry data for a given vehicle"""
    telemetry_data = {
        "vehicle_vin": vehicle["vin"],
        "ts": datetime.utcnow().isoformat() + "Z",
        "latitude": round(random.uniform(-90, 90), 6),
        "longitude": round(random.uniform(-180, 180), 6),
        "speed": round(random.uniform(30, 120), 2),
        "engine_temp": round(random.uniform(70, 120), 2),
        "fuel_level": round(random.uniform(10, 100), 2)
    }

    try:
        resp = requests.post(f"{TELEMETRY_SERVICE_URL}/telemetry", json=telemetry_data, timeout=5)
        if resp.status_code == 200:
            print(f" Sent telemetry for {vehicle['vin']}: {telemetry_data}")
        else:
            print(f" Failed to send telemetry ({resp.status_code}): {resp.text}")
    except Exception as e:
        print(" Error sending telemetry:", e)


# -------------------------------------------------------------------
# Main Loop
# -------------------------------------------------------------------
def main():
    print(" Telemetry Simulator started...")
    while True:
        vehicles = get_registered_vehicles()

        if not vehicles:
            print(" No vehicles found — registering demo ones...")
            register_demo_vehicles()
            time.sleep(3)
            vehicles = get_registered_vehicles()

        if not vehicles:
            print(" Still no vehicles found. Retrying in 10 seconds...")
            time.sleep(10)
            continue

        for v in vehicles:
            vin = v.get("vin")
            if vin:
                send_telemetry(v)  # Pass entire vehicle object, not just ID
            else:
                print(" Skipping vehicle without VIN:", v)

        time.sleep(10)  # send every 10s


if __name__ == "__main__":
    main()
