import requests
from django.conf import settings


def fetch_weather(location):
    url = "https://api.openweathermap.org/data/2.5/weather"
    params = {
        'q': location,
        'appid': settings.OPENWEATHER_API_KEY,
        'units': 'metric',
    }
    response = requests.get(url, params=params, timeout=5)
    response.raise_for_status()
    data = response.json()

    return {
        'location': data['name'],
        'temperature_c': data['main']['temp'],
        'humidity_percent': data['main']['humidity'],
        'condition': data['weather'][0]['main'],
        'wind_speed_kmph': round(data['wind']['speed'] * 3.6, 1),
    }


def fetch_mandi_prices(state, commodity=None):
    url = "https://mandi-api.onrender.com/v1/prices"
    params = {'state': state}
    if commodity:
        params['commodity'] = commodity

    response = requests.get(url, params=params, timeout=10)
    response.raise_for_status()
    payload = response.json()

    records = payload.get('data', [])

    return [
        {
            'district': r.get('district'),
            'market': r.get('market'),
            'crop': r.get('commodity'),
            'variety': r.get('variety'),
            'grade': r.get('grade'),
            'min_price': r.get('min_price'),
            'max_price': r.get('max_price'),
            'modal_price': r.get('modal_price'),
            'arrival_date': r.get('arrival_date'),
        }
        for r in records
    ]