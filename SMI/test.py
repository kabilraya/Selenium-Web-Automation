import requests

r = requests.get(
    "https://www.cityofalexandriala.com/wp-json/wp/v2/media",
    params={"search": "RFP", "mime_type": "application/pdf",
            "orderby": "date", "per_page": 50},
    headers={"User-Agent": "Mozilla/5.0"},
    timeout=30,
)
r.raise_for_status()

for item in r.json():
    print(item["date"][:10], item["title"]["rendered"], item["source_url"])