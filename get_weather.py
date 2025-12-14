import requests

def call_for_weather(lat, long, start, end):
    call = requests.get(f"https://archive-api.open-meteo.com/v1/archive?latitude={lat}&longitude={long}&start_date={start}&end_date={end}&daily=temperature_2m_mean,precipitation_sum,rain_sum,snowfall_sum,precipitation_hours,wind_speed_10m_max&timezone=auto")
    data = call.json()["daily"]
    del data["time"]
    return data