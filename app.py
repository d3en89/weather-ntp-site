#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Бэкенд сайта погоды и времени.
- /api/time   – возвращает текущее время, полученное с российского NTP-сервера
- /api/weather – возвращает прогноз погоды (Open-Meteo) для указанного города
"""

import ntplib
import requests
from flask import Flask, request, jsonify, render_template
from datetime import datetime, timezone, timedelta
import time
import os
from flask import send_from_directory
from werkzeug.middleware.proxy_fix import ProxyFix

app = Flask(__name__)


app.wsgi_app = ProxyFix(app.wsgi_app, x_proto=1, x_host=1)

# Список российских NTP-серверов (стратегия fallback)
NTP_SERVERS = [
    "ntp1.vniiftri.ru",
    "ntp2.vniiftri.ru",
    "ru.pool.ntp.org",
    "ntp.stratum2.ru"
]

def get_ntp_time():
    """Запрашивает точное время с NTP-сервера (Россия)."""
    ntp_client = ntplib.NTPClient()
    for server in NTP_SERVERS:
        try:
            response = ntp_client.request(server, version=3, timeout=2)
            # response.tx_time – время в секундах с 1900 года
            dt = datetime.fromtimestamp(response.tx_time, tz=timezone.utc)
            # Переводим в московское время (UTC+3)
            msk_tz = timezone(datetime.timedelta(hours=3))
            msk_time = dt.astimezone(msk_tz)
            return {
                "iso": msk_time.isoformat(),
                "unix": int(response.tx_time),
                "formatted": msk_time.strftime("%d.%m.%Y %H:%M:%S"),
                "timezone": "Europe/Moscow"
            }
        except Exception as e:
            print(f"NTP error with {server}: {e}")
            continue
        # Если все серверы недоступны – возвращаем системное время (fallback)
    fallback = datetime.now(timezone(timedelta(hours=3)))
    return {
        "iso": fallback.isoformat(),
        "unix": int(time.time()),
        "formatted": fallback.strftime("%d.%m.%Y %H:%M:%S"),
        "timezone": "Europe/Moscow (fallback)"
    }

def get_coordinates(city_name):
    """Преобразует название города в координаты (lat, lon) через Open-Meteo Geocoding."""
    geocoding_url = "https://geocoding-api.open-meteo.com/v1/search"
    params = {"name": city_name, "count": 1, "language": "ru", "format": "json"}
    try:
        resp = requests.get(geocoding_url, params=params, timeout=5)
        resp.raise_for_status()
        data = resp.json()
        if data.get("results"):
            result = data["results"][0]
            return result["latitude"], result["longitude"], result["name"]
    except Exception as e:
        print(f"Geocoding error: {e}")
    return None, None, city_name

def get_weather(lat, lon):
    """Получает текущую погоду и прогноз на 3 дня с Open-Meteo."""
    weather_url = "https://api.open-meteo.com/v1/forecast"
    params = {
        "latitude": lat,
        "longitude": lon,
        "current_weather": "true",
        "daily": "temperature_2m_max,temperature_2m_min,weathercode",
        "timezone": "Europe/Moscow",
        "forecast_days": 3
    }
    try:
        resp = requests.get(weather_url, params=params, timeout=7)
        resp.raise_for_status()
        data = resp.json()
        current = data.get("current_weather", {})
        daily = data.get("daily", {})
        # Коды погоды по WMO (https://open-meteo.com/en/docs)
        weather_codes = {
            0: "Ясно", 1: "В основном ясно", 2: "Переменная облачность", 3: "Пасмурно",
            45: "Туман", 48: "Туман с изморозью",
            51: "Морось слабая", 53: "Морось умеренная", 55: "Морось густая",
            61: "Дождь слабый", 63: "Дождь умеренный", 65: "Дождь сильный",
            71: "Снег слабый", 73: "Снег умеренный", 75: "Снег сильный",
            80: "Ливень слабый", 81: "Ливень умеренный", 82: "Ливень сильный",
            95: "Гроза", 96: "Гроза с градом", 99: "Сильная гроза с градом"
        }
        current_code = current.get("weathercode")
        current_weather = weather_codes.get(current_code, "Неизвестно")
        # Формируем прогноз на дни
        forecast = []
        if daily.get("time"):
            for i in range(len(daily["time"])):
                forecast.append({
                    "date": daily["time"][i],
                    "max_temp": daily["temperature_2m_max"][i],
                    "min_temp": daily["temperature_2m_min"][i],
                    "condition": weather_codes.get(daily["weathercode"][i], "—")
                })
        return {
            "temperature": current.get("temperature"),
            "windspeed": current.get("windspeed"),
            "weathercode": current_code,
            "weather_desc": current_weather,
            "forecast": forecast
        }
    except Exception as e:
        print(f"Weather API error: {e}")
        return None

@app.route('/')
def index():
    """Главная страница."""
    return render_template('index.html')

@app.route('/api/time')
def api_time():
    """Возвращает точное время с NTP-сервера."""
    return jsonify(get_ntp_time())

@app.route('/api/weather')
def api_weather():
    """Возвращает погоду для переданного параметра city (по умолчанию 'Москва')."""
    city = request.args.get('city', 'Москва')
    lat, lon, resolved_city = get_coordinates(city)
    if lat is None or lon is None:
        return jsonify({"error": f"Город '{city}' не найден"}), 404
    weather = get_weather(lat, lon)
    if weather is None:
        return jsonify({"error": "Не удалось получить погоду"}), 503
    return jsonify({
        "city": resolved_city,
        "lat": lat,
        "lon": lon,
        "current": weather,
        "updated_at": datetime.now().isoformat()
    })
    
    
@app.route('/robots.txt')
def robots_txt():
    return send_from_directory('static', 'robots.txt', mimetype='text/plain')

@app.route('/sitemap.xml')
def sitemap_xml():
    return send_from_directory('static', 'sitemap.xml', mimetype='application/xml')    
    

if __name__ == '__main__':
    # Для локальной отладки – запуск встроенного сервера
    app.run(host='127.0.0.1', port=8000)
