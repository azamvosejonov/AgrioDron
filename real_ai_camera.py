import cv2
import numpy as np
import requests
import time
import base64

# Server manzili
SERVER_URL = "http://127.0.0.1:5000/api/telemetry"
DRONE_ID = "1"

def analyze_frame(frame):
    # Tasvirni HSV formatiga o'tkazish (ranglarni ajratish osonroq)
    hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
    
    # Yashil rang diapazoni (O'simliklar uchun)
    lower_green = np.array([35, 40, 40])
    upper_green = np.array([85, 255, 255])
    
    # Faqat yashil joylarni ajratib olish
    mask = cv2.inRange(hsv, lower_green, upper_green)
    
    # Yashil piksellar sonini hisoblash
    green_pixels = cv2.countNonZero(mask)
    total_pixels = frame.shape[0] * frame.shape[1]
    green_ratio = (green_pixels / total_pixels) * 100
    
    return green_ratio

print("Kamera ishga tushirilmoqda...")
cap = cv2.VideoCapture(0) # 0 - bu sizning asosiy kamerangiz

if not cap.isOpened():
    print("Xatolik: Kamera topilmadi!")
    exit()

print(">>> HAQIQIY AI TAHLIL BOSHLANDI <<<")
print("Kameraga o'simlik yoki yashil narsa ko'rsating...")

try:
    while True:
        ret, frame = cap.read()
        if not ret:
            break
            
        # 1. Haqiqiy tahlil
        green_percent = analyze_frame(frame)
        
        # Xulosa chiqarish
        status = "Tuproq/Asfalt"
        nitrogen = 0
        moisture = 10
        
        if green_percent > 5:
            status = "O'simlik aniqlandi"
            # Yashillik qancha ko'p bo'lsa, azot va namlik shuncha yaxshi deb taxmin qilamiz
            nitrogen = min(60, green_percent * 1.5)
            moisture = min(80, green_percent * 2)
        
        # Ekranda ko'rsatish (Siz ko'rishingiz uchun)
        cv2.putText(frame, f"Yashillik: {green_percent:.1f}%", (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
        cv2.putText(frame, f"Status: {status}", (10, 70), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
        cv2.imshow('Dron Ko\'zi (Haqiqiy)', frame)
        
        # 2. Serverga yuborish
        payload = {
            "drone_id": DRONE_ID,
            "lat": 41.2995, # GPS yo'q bo'lsa, statik ketadi
            "lng": 69.2401,
            "alt": 50,
            "speed": 10,
            "battery": 85,
            "status": "flying",
            "sensors": {
                "moisture": round(moisture, 1),
                "nitrogen": round(nitrogen, 1),
                "temperature": 25
            }
        }
        
        try:
            requests.post(SERVER_URL, json=payload, timeout=0.5)
        except:
            pass

        # 'q' bosilsa chiqish
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break
            
        time.sleep(0.5) # Serverni qiynamaslik uchun

except KeyboardInterrupt:
    pass

cap.release()
cv2.destroyAllWindows()
