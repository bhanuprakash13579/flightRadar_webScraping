import requests
from datetime import datetime
import time

def fetch_international_arrivals(airport_code="MAA"):
    timestamp = int(time.time())
    url = (
        f"https://api.flightradar24.com/common/v1/airport.json?"
        f"code={airport_code}&plugin[]=schedule&"
        f"plugin-setting[schedule][mode]=arrivals&"
        f"plugin-setting[schedule][timestamp]={timestamp}&"
        f"limit=100&page=1"
    )

    headers = {
        "User-Agent": "Mozilla/5.0 (X11; Linux x86_64) "
                      "AppleWebKit/537.36 (KHTML, like Gecko) "
                      "Chrome/118.0 Safari/537.36"
    }

    try:
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()  

        try:
            data = response.json()
        except ValueError:
            print("Server returned non-JSON data. Maybe rate-limited or blocked.")
            print("Response content (first 200 chars):", response.text[:200])
            return

    except requests.RequestException as e:
        print("Network or HTTP error:", e)
        return

    schedule = (
        data.get("result", {})
            .get("response", {})
            .get("airport", {})
            .get("pluginData", {})
            .get("schedule", {})
    )

    arrivals = schedule.get("arrivals", {}).get("data", [])
    international_arrivals = []

    for item in arrivals:
        flight = item.get("flight", {})
        number = flight.get("identification", {}).get("number", {}).get("default")

        origin = flight.get("airport", {}).get("origin", {})
        destination = flight.get("airport", {}).get("destination", {})

        origin_name = origin.get("name")
        destination_name = destination.get("name")
        origin_country = origin.get("position", {}).get("country", {}).get("name")
        destination_country = destination.get("position", {}).get("country", {}).get("name")

        arrival_ts = flight.get("time", {}).get("scheduled", {}).get("arrival")

        def format_time(ts):
            if ts:
                return datetime.fromtimestamp(ts).strftime("%Y-%m-%d %H:%M:%S")
            return None

        if origin_country and origin_country.lower() != "india":
            international_arrivals.append({
                "flight_number": number,
                "from": f"{origin_name} ({origin_country})",
                "to": f"{destination_name} ({destination_country})",
                "arrival_time": format_time(arrival_ts)
            })

    if not international_arrivals:
        print("No international arrivals found right now.")
    else:
        print("\nInternational Arrivals:\n")
        for f in international_arrivals:
            print(f"{f['flight_number']:8} | {f['from']} → {f['to']} | Arrival: {f['arrival_time']}")

fetch_international_arrivals("MAA")
