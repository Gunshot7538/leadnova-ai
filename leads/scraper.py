import re
import requests

API_KEY = "YOUR_GOOGLE_API_KEY"


def get_real_leads(niche, location):
    search_url = "https://maps.googleapis.com/maps/api/place/textsearch/json"

    params = {
        "query": f"{niche} in {location}",
        "key": API_KEY,
    }

    response = requests.get(search_url, params=params, timeout=15)
    data = response.json()

    leads = []

    for item in data.get("results", []):
        place_id = item.get("place_id")

        if not place_id:
            continue

        details_url = "https://maps.googleapis.com/maps/api/place/details/json"

        details_params = {
            "place_id": place_id,
            "fields": "name,website,formatted_phone_number,international_phone_number,rating,formatted_address",
            "key": API_KEY,
        }

        details_response = requests.get(details_url, params=details_params, timeout=15)
        details_data = details_response.json()
        result = details_data.get("result", {})

        website = result.get("website", "")
        phone = result.get("international_phone_number") or result.get("formatted_phone_number") or ""

        lead = {
            "business_name": result.get("name") or item.get("name", ""),
            "niche": niche,
            "location": result.get("formatted_address") or location,
            "website": website,
            "phone": phone,
            "rating": result.get("rating") or item.get("rating", 0),
        }

        leads.append(lead)

    return leads


def extract_email_from_website(url):
    try:
        if not url:
            return None

        headers = {
            "User-Agent": "Mozilla/5.0"
        }

        response = requests.get(url, headers=headers, timeout=10)
        html = response.text

        emails = re.findall(
            r"[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+",
            html
        )

        clean_emails = []
        for email in emails:
            if not email.lower().endswith((".png", ".jpg", ".jpeg", ".webp", ".svg")):
                clean_emails.append(email)

        return clean_emails[0] if clean_emails else None

    except Exception:
        return None