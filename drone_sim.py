import requests
import time
import random
import sys

# Server manzili
SERVER_URL = "http://127.0.0.1:5000/api/telemetry"

def simulate_drone(drone_id):
    print(f"--- DRON #{drone_id} (AGRO-X) ISHGA TUSHDI ---")
    print("Bort kompyuteri yuklanmoqda...")
    time.sleep(1)
    print("Sensorlar kalibrlanmoqda...")
    time.sleep(1)
    print(f"Serverga ulanmoqda: {SERVER_URL}")
    
    # Boshlang'ich parametrlar
    lat = 41.2995
    lng = 69.2401
    alt = 0
    battery = 100
    status = "idle"
    
    # Sensorlar (Simulyatsiya)
    soil_moisture = 50 # Tuproq namligi %
    nitrogen = 30 # Azot mg/kg
    temp = 25 # Harorat C

    while True:
        try:
            # 1. Uchish logikasi
            if status == "idle":
                if random.random() > 0.9: 
                    status = "flying"
                    print(">>> MISSITA BOSHLANDI: Uchish")
            
            if status == "flying":
                alt = min(120, alt + random.randint(1, 5))
                lat += (random.random() - 0.5) * 0.0005
                lng += (random.random() - 0.5) * 0.0005
                battery -= 0.2
                
                # Sensor ma'lumotlari o'zgarib turadi (Dala bo'ylab yurganda)
                soil_moisture = max(10, min(90, soil_moisture + random.randint(-5, 5)))
                nitrogen = max(5, min(60, nitrogen + random.randint(-2, 2)))
                temp = max(15, min(40, temp + random.randint(-1, 1)))

                if battery < 20:
                    status = "returning"
                    print(">>> BATAREYA PAST: Qaytish rejimi")

            if status == "returning":
                alt = max(0, alt - 5)
                if alt == 0:
                    status = "idle"
                    battery = 100
                    print(">>> QO'NDI. Zaryadlanmoqda...")

            # 2. Ma'lumotlar paketi (Telemetriya + Sensorlar)
            telemetry_data = {
                "drone_id": drone_id,
                "lat": lat,
                "lng": lng,
                "alt": alt,
                "speed": random.randint(10, 35) if status == "flying" else 0,
                "battery": round(battery, 1),
                "status": status,
                # AI uchun muhim ma'lumotlar:
                "sensors": {
                    "moisture": soil_moisture,
                    "nitrogen": nitrogen,
                    "temperature": temp
                }
            }

            # 3. Serverga yuborish
            response = requests.post(SERVER_URL, json=telemetry_data)
            
            if response.status_code == 200:
                if status == "flying":
                    print(f"DATA SENT | Namlik: {soil_moisture}% | Azot: {nitrogen} | Bat: {battery:.1f}%")
                else:
                    print(f"IDLE | Bat: {battery:.1f}%")
            else:
                print(f"SERVER XATOSI: {response.status_code}")

            time.sleep(1) 

        except Exception as e:
            print(f"Xatolik: {e}")
            time.sleep(2)

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Foydalanish: python3 drone_sim.py <drone_id>")
    else:
        simulate_drone(sys.argv[1])
