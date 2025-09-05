from app import app, limiter
from flask import jsonify, request
import json
import os
from datetime import datetime


os.chdir(os.path.dirname(os.path.abspath(__file__)))

API_KEYS_FILE = '[redacted]'

def get_rate_limit():
    api_key = request.args.get("token")
    if not api_key:
        return "1/hour" 

    key_data = validate_api_key(api_key)
    if key_data:
        return f"{key_data['rate_limit']}/minute"  
    return "1/hour" 

def load_api_keys():
    with open(API_KEYS_FILE, "r") as file:
        return json.load(file)

def save_api_keys(api_keys):
    with open(API_KEYS_FILE, "w") as file:
        json.dump(api_keys, file, indent=4)

def validate_api_key(api_key):
    api_keys = load_api_keys()
    for key_data in api_keys:
        if key_data["key"] == api_key:
            return key_data
    return None

def log_request(api_key, endpoint, method, ip):
    api_keys = load_api_keys()
    for key_data in api_keys:
        if key_data["key"] == api_key:
            key_data["logs"].append({
                "timestamp": datetime.utcnow().isoformat(),
                "endpoint": endpoint,
                "method": method,
                "ip": ip
            })
            save_api_keys(api_keys)
            break


with open('[redacted]', 'r') as file:
    total_data = json.load(file)  


def search_algorithm(query, total_data):
    precise_results = []
    loose_results = []

    query_terms = query.lower().split()

  
    def build_search_string(item):
        return (
            item['Details'] + " " +
            item['Name'] + " " +
            item['State'] + " " +
            item['FullState'] + " " +
            item['Subject'] + " " +
            item['Price'] + " " +
            item['Type'] + " " +
            item['Location'] + " "
        ).lower()

    def build_loose_search_string(item):
        return (
            item['Details'] + " " +
            item['Name'] + " " +
            item['State'] + " " +
            item['FullState'] + " " +
            item['Subject'] + " " +
            item['Price'] + " " +
            item['Type'] + " " +
            item['Location'] + " " +
            item['Summary']  
        ).lower()

    for item in total_data:
        search_string = build_search_string(item)
        if all(v in search_string for v in query_terms):
            precise_results.append(item)
        else:
            loose_search_string = build_loose_search_string(item)
            if all(v in loose_search_string for v in query_terms):
                loose_results.append(item)

    return precise_results, loose_results


@app.route('/api/search', methods=['GET'])
@limiter.limit(get_rate_limit)
def search():
    api_key = request.args.get("token") 
    if not api_key:
        return jsonify({"error": "API key missing"}), 401

    key_data = validate_api_key(api_key)
    if not key_data:
        return jsonify({"error": "Invalid API key"}), 401

    log_request(api_key, request.path+"?="+request.args.get('query',''), request.method, request.remote_addr)
    search_query = request.args.get('query', '')  
    page = int(request.args.get('page', 1)) 


    limit = 10  
    offset = (page - 1) * limit


    precise_results, loose_results = search_algorithm(search_query, total_data)


    all_results = precise_results + loose_results


    paginated_results = all_results[offset:offset + limit]

    return jsonify({
        'page': page,
        'results': paginated_results,
        'total_results': len(all_results),
        'total_pages': (len(all_results) // limit) + (1 if len(all_results) % limit > 0 else 0)    })


@app.route('/api/ping', methods=['GET'])
def ping():
    return jsonify({"message": "All Content & IP are property of Rami Naji. Rights Reserved"}), 200

@app.route("/admin/get_keys", methods=["GET"])
def get_keys():
    admin_key = request.args.get("token") 
    if not admin_key or not validate_api_key(admin_key) or validate_api_key(admin_key)["role"] != "developer":
        return jsonify({"error": "Unauthorized"}), 403
    log_request(request.args.get("token"), request.path, request.method, request.remote_addr)
    return jsonify(load_api_keys())


@app.route("/admin/add_key", methods=["POST"])
def add_key():
    admin_key = request.args.get("token")  
    if not admin_key or not validate_api_key(admin_key) or validate_api_key(admin_key)["role"] != "developer":
        return jsonify({"error": "Unauthorized"}), 403

    data = request.json
    new_key = {
        "key": data["key"],
        "name": data["name"],
        "email": data["email"],
        "rate_limit": data["rate_limit"],
        "role": data["role"],
        "logs": []
    }
    api_keys = load_api_keys()
    api_keys.append(new_key)
    save_api_keys(api_keys)
    return jsonify({"status": "success"})




