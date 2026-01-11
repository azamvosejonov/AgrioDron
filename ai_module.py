import cv2
import numpy as np
import base64
from io import BytesIO
from PIL import Image

def analyze_image(image_data):
    """
    Rasm ma'lumotlarini (base64) olib, o'simlik holatini tahlil qiladi.
    NDVI (Normalized Difference Vegetation Index) ga o'xshash oddiy algoritm.
    """
    try:
        # 1. Base64 dan rasmni o'qish
        image_data = image_data.split(",")[1] # "data:image/jpeg;base64," qismini olib tashlash
        decoded_data = base64.b64decode(image_data)
        np_arr = np.frombuffer(decoded_data, np.uint8)
        img = cv2.imdecode(np_arr, cv2.IMREAD_COLOR)

        if img is None:
            return {"error": "Rasmni o'qib bo'lmadi"}

        # 2. Ranglarni ajratish (HSV formatiga o'tkazish)
        hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)

        # 3. Yashil rang diapazonini aniqlash (Sog'lom o'simliklar)
        lower_green = np.array([35, 40, 40])
        upper_green = np.array([85, 255, 255])

        # 4. Maskalash (Faqat yashil joylarni qoldirish)
        mask = cv2.inRange(hsv, lower_green, upper_green)
        
        # 5. Yashil piksellar foizini hisoblash
        total_pixels = img.shape[0] * img.shape[1]
        green_pixels = cv2.countNonZero(mask)
        green_percentage = (green_pixels / total_pixels) * 100

        # 6. Sariq/Jigarrang (Kasal) joylarni aniqlash
        lower_yellow = np.array([15, 50, 50])
        upper_yellow = np.array([35, 255, 255])
        mask_yellow = cv2.inRange(hsv, lower_yellow, upper_yellow)
        yellow_pixels = cv2.countNonZero(mask_yellow)
        yellow_percentage = (yellow_pixels / total_pixels) * 100

        # 7. Xulosa chiqarish
        status = "Noma'lum"
        recommendation = ""
        nitrogen_level = "Normal"
        moisture = "Normal"

        if green_percentage > 50:
            status = "Sog'lom"
            recommendation = "Hozircha hech qanday chora talab etilmaydi. O'simliklar rivojlanishi a'lo darajada."
            nitrogen_level = "Yetarli"
            moisture = "70-80%"
        elif yellow_percentage > 20:
            status = "Kasallik xavfi"
            recommendation = "Azot yetishmovchiligi belgilari mavjud. 150kg/ga Ammiakli selitra sepish tavsiya etiladi."
            nitrogen_level = "Past"
            moisture = "30-40% (Quruq)"
        else:
            status = "O'rtacha"
            recommendation = "Monitoringni davom ettirish kerak. Suv ta'minotini tekshiring."
            nitrogen_level = "O'rtacha"
            moisture = "50-60%"

        return {
            "green_index": round(green_percentage, 2),
            "yellow_index": round(yellow_percentage, 2),
            "status": status,
            "nitrogen_level": nitrogen_level,
            "soil_moisture": moisture,
            "recommendation": recommendation
        }

    except Exception as e:
        return {"error": str(e)}
