# Python rasmiy imidjidan foydalanamiz
FROM python:3.9-slim

# Ishchi papkani belgilaymiz
WORKDIR /app

# Talablar faylini nusxalaymiz
COPY requirements.txt .

# Kutubxonalarni o'rnatamiz
RUN pip install --no-cache-dir -r requirements.txt

# Barcha fayllarni nusxalaymiz
COPY . .

# Flask portini ochamiz
EXPOSE 5000

# Ilovani ishga tushiramiz
CMD ["python", "app.py"]
