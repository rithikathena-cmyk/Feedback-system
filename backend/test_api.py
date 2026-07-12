import json
import urllib.request
import urllib.error

def send_request(username, password, description):
    print(f"\n--- Testing: {description} ---")
    data = json.dumps({"username": username, "password": password}).encode("utf-8")
    req = urllib.request.Request("http://127.0.0.1:8000/admin/register", data=data, headers={"Content-Type": "application/json"})
    
    try:
        with urllib.request.urlopen(req) as response:
            result = json.loads(response.read().decode())
            print(f"[SUCCESS]: {response.status}")
            print(f"Response: {result}")
    except urllib.error.HTTPError as e:
        error_body = e.read().decode()
        print(f"[REJECTED] (Expected if testing validation): {e.code}")
        print(f"Error Response: {error_body}")

# 1. Valid Registration
send_request("superadmin1", "ValidPass123!", "Valid Admin Registration")

# 2. Duplicate Registration
send_request("superadmin1", "ValidPass123!", "Duplicate Admin Registration")

# 3. Invalid Password (No symbols or numbers)
send_request("superadmin2", "invalidpassword", "Invalid Password (No symbols or numbers)")

# 4. Invalid Password (Too short)
send_request("superadmin3", "Sh1!", "Invalid Password (Too short)")

# 5. Invalid Username (Too short)
send_request("ab", "ValidPass123!", "Invalid Username (Too short)")
