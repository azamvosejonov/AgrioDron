from dronekit import connect, VehicleMode
import time
import requests
import sys

# --- SOZLAMALAR ---
# Agar dron USB orqali ulangan bo'lsa: '/dev/ttyACM0' yoki 'COM3'
# Agar simulyator bo'lsa: 'udp:127.0.0.1:14550'
CONNECTION_STRING = 'udp:127.0.0.1:14550' 
SERVER_URL = "http://127.0.0.1:5000/api/telemetry"
DRONE_ID = "1"

print(f"Dronga ulanmoqda: {CONNECTION_STRING}...")

try:
    # 1. Dronga ulanish (MAVLink orqali)
    vehicle = connect(CONNECTION_STRING, wait_ready=True)
    print(">>> DRON BILAN ALOQA O'RNATILDI!")
    print(f"    Model: {vehicle.version}")
    print(f"    Batareya: {vehicle.battery.level}%")

    while True:
        # 2. Haqiqiy ma'lumotlarni o'qish
        lat = vehicle.location.global_relative_frame.lat
        lng = vehicle.location.global_relative_frame.lon
        alt = vehicle.location.global_relative_frame.alt
        speed = vehicle.groundspeed
        battery = vehicle.battery.level
        mode = vehicle.mode.name

        # 3. Serverga yuborish
        payload = {
            "drone_id": DRONE_ID,
            "lat": lat,
            "lng": lng,
            "alt": alt,
            "speed": speed,
            "battery": battery,
            "status": mode,
            # Haqiqiy sensorlar bo'lmasa, hozircha 0 ketadi. 
            # Agar sensor bo'lsa, uni GPIO dan o'qib shu yerga yozamiz.
            "sensors": {
                "moisture": 0, 
                "nitrogen": 0,
                "temperature": 0
            }
        }

        try:
            requests.post(SERVER_URL, json=payload, timeout=1)
            print(f"SENT: Alt={alt:.1f}m | Bat={battery}% | Mode={mode}")
        except:
            print("Serverga ulanib bo'lmadi!")

        time.sleep(1)

except Exception as e:
    print(f"XATOLIK: {e}")
    print("Dron topilmadi. Iltimos, dronni USB ga ulang yoki SITL ni yoqing.")
