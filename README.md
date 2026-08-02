# Weather CLI

A simple command-line weather app written in Python. It uses the free
[Open-Meteo](https://open-meteo.com/) API, so **no API key or sign-up is
required**.

## Features

- Current temperature, "feels like", humidity, and wind
- 5-day forecast with rain probability
- Works for any city in the world (via built-in geocoding)
- Metric or imperial units

## Setup

```bash
pip install -r requirements.txt
```

## Usage

Interactive:

```bash
python weather.py
```

Pass a city directly:

```bash
python weather.py "Tokyo"
```

Use imperial units (°F, mph):

```bash
python weather.py "New York" --units imperial
```

## Example output

```
==================================================
  Weather for Delhi, India
==================================================
☀️  Clear sky
Temperature:      34.2°C
Feels like:       38.1°C
Humidity:         45%
Wind:             12.3 km/h
As of:            2026-08-01T14:00

5-Day Forecast
--------------------------------------------------
Sat 01 Aug   ☀️  Clear sky              28.0°C - 36.5°C   Rain: 5%
Sun 02 Aug   ⛅  Partly cloudy          27.5°C - 35.0°C   Rain: 20%
...
==================================================
```

## Extending it

Some easy next steps if you want to build on this:

- Add a `--save` flag to log daily weather to a CSV file
- Wrap it in a simple Flask/FastAPI web app
- Add hourly forecast output
- Cache geocoding results locally to avoid repeat lookups
