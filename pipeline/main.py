import requests
import mysql.connector
from datetime import datetime
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv("config.env")

# Read config
API_KEY = os.getenv("API_KEY")
CITY = os.getenv("CITY")
DB_HOST = os.getenv("DB_HOST")
DB_USER = os.getenv("DB_USER")
DB_PASSWORD = os.getenv("DB_PASSWORD")
DB_NAME = os.getenv("DB_NAME")

# 1️⃣ Extract: Get weather data from API
def fetch_weather():
    url = f"https://api.openweathermap.org/data/2.5/weather?q={CITY}&appid={API_KEY}&units=metric"
    response = requests.get(url)
    data = response.json()
    return data

# 2️⃣ Transform: Extract key fields
def transform_data(data):
    weather_data = {
        "city": data["name"],
        "temperature": data["main"]["temp"],
        "humidity": data["main"]["humidity"],
        "pressure": data["main"]["pressure"],
        "wind_speed": data["wind"]["speed"],
        "weather": data["weather"][0]["description"],
        "datetime": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    }
    return weather_data

# 3️⃣ Load: Insert into MySQL database
def load_to_db(weather_data):
    try:
        conn = mysql.connector.connect(
            host=DB_HOST,
            user=DB_USER,
            password=DB_PASSWORD,
            database=DB_NAME
        )
        cursor = conn.cursor()

        insert_query = """
        INSERT INTO weather (city, temperature, humidity, pressure, wind_speed, weather, datetime)
        VALUES (%s, %s, %s, %s, %s, %s, %s)
        """

        values = (
            weather_data["city"],
            weather_data["temperature"],
            weather_data["humidity"],
            weather_data["pressure"],
            weather_data["wind_speed"],
            weather_data["weather"],
            weather_data["datetime"]
        )

        cursor.execute(insert_query, values)
        conn.commit()
        print(f"✅ Inserted data for {weather_data['city']} at {weather_data['datetime']}")
    except Exception as e:
        print("❌ Error:", e)
    finally:
        cursor.close()
        conn.close()

# 4️⃣ Main Function
if __name__ == "__main__":
    raw_data = fetch_weather()
    cleaned_data = transform_data(raw_data)
    load_to_db(cleaned_data)
