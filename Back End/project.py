import os
import csv
import re
import requests
import rocketreach
import pandas as pd
from flask import Flask, request, send_file
from bs4 import BeautifulSoup 
from flask_cors import CORS
from flask import jsonify
 


# API Keys
GOOGLE_API_KEY = "AIzaSyC6-BBP12wAkqUIsVbOo3qSBBVVYcM0H7U"
APOLLO_API_KEY = "3mRThrbwH4klaUQkpMOdnw"
ROCKETREACH_API_KEY = "19bbbb1k5978103faaf65b0a7f25b80b8ea9aa6f"
CSV_FILE = "company_results.csv"


app = Flask(__name__)
rr = rocketreach.Gateway(api_key=ROCKETREACH_API_KEY)
CORS(app) 

# --- GOOGLE SEARCH ---
def get_nearest_company(lat, lng):
    url = "https://maps.googleapis.com/maps/api/place/nearbysearch/json"
    params = {
        "location": f"{lat},{lng}",
        "rankby": "distance",
        "type": "establishment",
        "key": GOOGLE_API_KEY,
    }
    resp = requests.get(url, params=params, timeout=20)
    resp.raise_for_status()
    data = resp.json()
    results = data.get("results", [])
    if results:
        place = results[0]
        return place.get("name"), place.get("vicinity")
    return None, None

# --- APOLLO SEARCH ---
def apollo_search(company, city=""):
    try:
        for title in ["Operations Manager", "Plant Manager"]:
            url = "https://api.apollo.io/v1/people/search"
            headers = {
                "Content-Type": "application/json",
                "X-Api-Key": APOLLO_API_KEY
            }
            payload = {
                "organization_names": [company],
                "person_titles": [title],
                "page": 1,
                "per_page": 10
            }
            if city:
                payload["person_locations"] = [city]
            response = requests.post(url, json=payload, headers=headers, timeout=25)
            if response.status_code == 200:
                data = response.json()
                people = data.get("people", [])
                for p in people:
                    org = (p.get("organization", {}) or {}).get("name", "").lower()
                    if company.lower() in org:
                        name = f"{p.get('first_name','')} {p.get('last_name','')}".strip()
                        role = p.get("title", "N/A")
                        email = p.get("email", "N/A")
                        phone = p.get("phone_numbers", ["N/A"])[0] if p.get("phone_numbers") else "N/A"
                        return True, name, role, email, phone, "Apollo"
        return False, None, None, None, None, None
    except Exception:
        return False, None, None, None, None, None

# --- ROCKETREACH SEARCH ---
def rocketreach_search(company, city=""):
    try:
        for title in ["OPERATIONS MANAGER", "PLANT MANAGER"]:
            filters = {"current_employer": company, "current_title": title}
            if city:
                filters["current_city"] = city
            s = rr.person.search().filter(**filters)
            result = s.execute()
            if result.people:
                for p in result.people:
                    role = getattr(p, "current_title", "").upper()
                    if "OPERATIONS MANAGER" in role or "PLANT MANAGER" in role:
                        name = getattr(p, "name", None) or "N/A"
                        emails = getattr(p, "emails", None) or []
                        phones = getattr(p, "phones", None) or []
                        email = emails[0] if isinstance(emails, list) and emails else "N/A"
                        phone = phones[0] if isinstance(phones, list) and phones else "N/A"
                        return True, name, role, email, phone, "RocketReach"
        return False, None, None, None, None, None
    except Exception:
        return False, None, None, None, None, None

# --- Dynamic Web Scraping (Updated) ---
def get_company_contact_from_web(company):
    query = company.replace(" ", "+") + "+official+site"
    search_url = f"https://www.google.com/search?q={query}"
    headers = {"User-Agent": "Mozilla/5.0"}
    try:
        resp = requests.get(search_url, headers=headers, timeout=10)
        soup = BeautifulSoup(resp.text, "html.parser")

        # try to capture official website link (ignore google tracking links)
        link = None
        for a in soup.find_all("a", href=True):
            href = a["href"]
            if href.startswith("http") and "google" not in href and "youtube" not in href:
                link = href
                break

        if not link:
            return "N/A", "N/A", "N/A"

        # fetch company website content
        resp_site = requests.get(link, headers=headers, timeout=15)
        site_soup = BeautifulSoup(resp_site.text, "html.parser")
        text = site_soup.get_text(" ", strip=True)

        # extract phones & emails
        phones = re.findall(r"(\+?\d[\d\s\-\(\)]{7,})", text)
        emails = re.findall(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}", text)

        phone = phones[0] if phones else "N/A"
        email = emails[0] if emails else "N/A"

        return phone, email, link
    except Exception:
        return "N/A", "N/A", "N/A"


# --- CSV Writer ---
def save_result_to_csv(row):
    file_exists = os.path.isfile(CSV_FILE)
    fieldnames = ["Latitude", "Longitude", "Company", "Address",
                  "ManagerName", "ManagerRole", "ManagerEmail", "ManagerPhone", "Source", "CompanyWebsite"]
    with open(CSV_FILE, "a", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        if not file_exists:
            writer.writeheader()
        writer.writerow(row)

# --- PROCESS ONE LOCATION ---
def process_location(lat, lng):
    company, address = get_nearest_company(lat, lng)
    if not company:
        return None

    found, name, role, email, phone, source = apollo_search(company)
    if not found:
        found, name, role, email, phone, source = rocketreach_search(company)

    website = "N/A"

    # --- Dynamic Fallback ---
    if phone == "N/A" or email == "N/A":
        web_phone, web_email, website_link = get_company_contact_from_web(company)
        if phone == "N/A":
            phone = web_phone
        if email == "N/A":
            email = web_email
        if website == "N/A":
            website = website_link

    return {
        "Latitude": lat,
        "Longitude": lng,
        "Company": company,
        "Address": address or "N/A",
        "ManagerName": name or "N/A",
        "ManagerRole": role or "N/A",
        "ManagerEmail": email or "N/A",
        "ManagerPhone": phone or "N/A",
        "Source": source or "N/A",
        "CompanyWebsite": website
    }

# --- FLASK ROUTES ---
@app.route("/", methods=["GET"])
def index():
    return """
    <h2>Process Options</h2>
    <h3>Option 1: Enter Single Latitude & Longitude</h3>
    <form method="post" action="/single">
      Latitude: <input type="text" name="lat" required><br><br>
      Longitude: <input type="text" name="lng" required><br><br>
      <button type="submit">Process Single Entry</button>
    </form>
    <hr>
    <h3>Option 2: Upload CSV/Excel file with columns: latitude, longitude</h3>
    <form method="post" action="/upload" enctype="multipart/form-data">
      <input type="file" name="file" accept=".csv,.xlsx" required><br><br>
      <button type="submit">Upload & Process</button>
    </form>
    <br>
    <a href="/download">Download last results</a>
    """

@app.route("/single", methods=["POST"])
def single_entry():
    lat = request.form.get("lat")
    lng = request.form.get("lng")
    if not lat or not lng:
        return "❌ Error: Latitude and Longitude are required", 400

    try:
        lat, lng = float(lat), float(lng)
    except ValueError:
        return "❌ Error: Invalid numeric values for latitude/longitude", 400

    if os.path.exists(CSV_FILE):
        os.remove(CSV_FILE)

    result = process_location(lat, lng)
    if result:
        save_result_to_csv(result)

    return "✅ Processing complete! <a href='/download'>Download results</a>"

@app.route("/upload", methods=["POST"])
def upload():
    file = request.files["file"]
    if not file:
        return "No file uploaded"

    if file.filename.endswith(".csv"):
        df = pd.read_csv(file)
    elif file.filename.endswith(".xlsx"):
        df = pd.read_excel(file)
    else:
        return "Only CSV or Excel supported"

    if os.path.exists(CSV_FILE):
        os.remove(CSV_FILE)

    # Normalize column names (make lowercase, strip spaces)
    df.columns = [c.strip().lower() for c in df.columns]

    # Check possible column names for latitude & longitude
    possible_lat = ["latitude", "lat"]
    possible_lon = ["longitude", "lon", "lng"]

    lat_col = next((c for c in df.columns if c in possible_lat), None)
    lon_col = next((c for c in df.columns if c in possible_lon), None)

    if not lat_col or not lon_col:
        return "❌ Error: CSV/Excel must have latitude/longitude (or lat/lon/lng) columns", 400

    for _, row in df.iterrows():
        lat, lng = row[lat_col], row[lon_col]
        result = process_location(lat, lng)
        if result:
            save_result_to_csv(result)

    return "✅ Processing complete! <a href='/download'>Download results</a>"


@app.route("/api/search", methods=["GET"])
def api_search():
    lat = request.args.get("lat")
    lng = request.args.get("lng")
    if not lat or not lng:
        return jsonify({"error": "Latitude and Longitude are required"}), 400

    try:
        lat, lng = float(lat), float(lng)
    except ValueError:
        return jsonify({"error": "Invalid latitude/longitude"}), 400

    result = process_location(lat, lng)
    if not result:
        return jsonify({"error": "No company found"}), 404

    # Add maps link here
    result["maps_link"] = f"https://www.google.com/maps/search/?api=1&query={requests.utils.quote(result['Company'] + ' ' + result['Address'])}"
    return jsonify(result)


@app.route("/api/upload", methods=["POST"])
def api_upload():
    file = request.files.get("file")
    if not file:
        return jsonify({"error": "No file uploaded"}), 400

    if file.filename.endswith(".csv"):
        df = pd.read_csv(file)
    elif file.filename.endswith(".xlsx"):
        df = pd.read_excel(file)
    else:
        return jsonify({"error": "Only CSV or Excel supported"}), 400

    # normalize columns
    df.columns = [c.strip().lower() for c in df.columns]
    lat_col = next((c for c in df.columns if c in ["latitude", "lat"]), None)
    lon_col = next((c for c in df.columns if c in ["longitude", "lon", "lng"]), None)

    if not lat_col or not lon_col:
        return jsonify({"error": "CSV must have latitude and longitude columns"}), 400

    results = []
    for _, row in df.iterrows():
        result = process_location(row[lat_col], row[lon_col])
        if result:
            result["maps_link"] = (
                f"https://www.google.com/maps/search/?api=1&query="
                f"{requests.utils.quote(result['Company'] + ' ' + result['Address'])}"
            )
            results.append(result)

    return jsonify(results), 200


@app.route("/download", methods=["GET"])
def download():
    if os.path.exists(CSV_FILE):
        return send_file(CSV_FILE, as_attachment=True)
    return "No CSV file yet. Upload first. <a href='/'>Back</a>"

# --- RUN ---
if __name__ == "__main__":
    app.run(debug=True)
