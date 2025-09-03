# import requests
# from flask import Flask, request, jsonify
# from flask_cors import CORS

# app = Flask(__name__)
# CORS(app)

# GOOGLE_API_KEY = "AIzaSyCShF7DTPVizq30E5z_iPV85MpLWHKP2sY"
# APOLLO_API_KEY = "nVgE-yI0YIDu8MDI7E0KgQ"


# def get_place_name(lat, lng):
#     try:
#         url = "https://maps.googleapis.com/maps/api/place/nearbysearch/json"
#         params = {
#             "location": f"{lat},{lng}",
#             "rankby": "distance",
#             "type": "establishment",
#             "key": GOOGLE_API_KEY
#         }
#         resp = requests.get(url, params=params, timeout=15)
#         data = resp.json()
#         results = data.get("results", [])

#         # Fallback: if no results with rankby=distance, try radius=1500m
#         if not results:
#             params.pop("rankby", None)
#             params["radius"] = 1500
#             resp = requests.get(url, params=params, timeout=15)
#             data = resp.json()
#             results = data.get("results", [])

#         if not results:
#             return None, None, None

#         place = results[0]
#         name = place.get("name", "Unknown")
#         place_id = place.get("place_id", "")
#         maps_link = f"https://www.google.com/maps/place/?q=place_id:{place_id}" if place_id else "N/A"
#         address = get_place_details(place_id) if place_id else "N/A"

#         return name, maps_link, address
#     except Exception as e:
#         print("Google Places API error:", e)
#         return None, None, None


# def get_place_details(place_id):
#     try:
#         url = "https://maps.googleapis.com/maps/api/place/details/json"
#         params = {"place_id": place_id, "fields": "formatted_address", "key": GOOGLE_API_KEY}
#         resp = requests.get(url, params=params, timeout=15)
#         result = resp.json().get("result", {})
#         return result.get("formatted_address", "N/A")
#     except Exception as e:
#         print("Error in get_place_details:", e)
#         return "N/A"


# def get_manager_info(company_name, domain=None):
#     try:
#         url = "https://api.apollo.io/v1/people/search"
#         headers = {"X-Api-Key": APOLLO_API_KEY}
#         payload = {
#             "q_keywords": f"Operations Manager {company_name}",
#             "page": 1,
#             "person_titles": ["Operations Manager"]
#         }

#         resp = requests.post(url, json=payload, headers=headers, timeout=15)
#         if resp.status_code != 200:
#             print("Apollo API error:", resp.text)
#             return None, None, None

#         people = resp.json().get("people", [])
#         if not people:
#             return None, None, None

#         person = people[0]
#         name = f"{person.get('first_name', '')} {person.get('last_name', '')}".strip()
#         email = person.get("email", "N/A")

#         phone_numbers = person.get("phone_numbers", [])
#         if phone_numbers and isinstance(phone_numbers[0], dict):
#             phone = phone_numbers[0].get("raw_number", "N/A")
#         else:
#             phone = phone_numbers[0] if phone_numbers else "N/A"

#         return name, email, phone
#     except Exception as e:
#         print("Apollo API error:", e)
#         return None, None, None


# @app.route("/get-company", methods=["GET"])
# def get_company():
#     lat = request.args.get("lat")
#     lng = request.args.get("lng")
#     if not lat or not lng:
#         return jsonify({"error": "Latitude and longitude required"}), 400

#     name, link, address = get_place_name(lat, lng)
#     if not name:
#         return jsonify({"error": "No company found at this location."}), 404

#     manager, email, mgr_phone = get_manager_info(name)

#     return jsonify({
#         "nearest_company": name,
#         "maps_link": link,
#         "address": address,
#         "operations_manager": manager if manager else "Not Found",
#         "manager_email": email if email else "N/A",
#         "manager_phone": mgr_phone if mgr_phone else "N/A"
#     })


# if __name__ == "__main__":
#     app.run(port=5000, debug=True)
