import requests
import time

BASE_URL = "http://localhost:8000"

def test_functionality():
    print("--- Starting System Validation ---")
    
    # 1. Reset Logs
    print("\n[1] Resetting logs...")
    resp = requests.post(f"{BASE_URL}/admin/reset")
    print(f"    Status: {resp.status_code}, Message: {resp.json().get('message')}")
    
    # 2. Normal Search
    print("\n[2] Performing normal search...")
    resp = requests.get(f"{BASE_URL}/search/vulnerable", params={"q": "Laptop"})
    if resp.status_code == 200:
        print(f"    Success: Found {len(resp.json().get('products', []))} products.")
    else:
        print(f"    FAILED: Status {resp.status_code}")

    # 3. Malicious Search (Trigger IDS)
    print("\n[3] Triggering IDS (Malicious Payload)...")
    payload = "' OR 1=1 --"
    resp = requests.get(f"{BASE_URL}/search/vulnerable", params={"q": payload})
    data = resp.json()
    if data.get("ids_alert"):
        print(f"    Success: IDS Alert Triggered (Severity: {data.get('is_injected')})")
    else:
        print("    FAILED: IDS Alert not triggered.")

    # 4. Trigger WAF (Multiple Attacks)
    print("\n[4] Triggering WAF (Multiple Attacks)...")
    for i in range(2): # Already did 1 above, so 2 more to hit 3
        requests.get(f"{BASE_URL}/search/vulnerable", params={"q": payload})
    
    # Next one should be 403
    resp = requests.get(f"{BASE_URL}/search/vulnerable", params={"q": "Laptop"})
    if resp.status_code == 403:
        print("    Success: IP Banned correctly (403 Forbidden).")
    else:
        print(f"    FAILED: IP not banned. Status: {resp.status_code}")

    # 5. Check Stats
    print("\n[5] Checking Admin Stats...")
    resp = requests.get(f"{BASE_URL}/admin/stats")
    stats = resp.json()
    print(f"    Total Attacks: {stats.get('total_attacks')}")
    print(f"    Banned IPs: {stats.get('banned_ips')}")

    # 6. Unban IP
    print("\n[6] Testing Unban Functionality...")
    # Get IP from logs
    logs_resp = requests.get(f"{BASE_URL}/admin/logs")
    if logs_resp.json().get("logs"):
        ip = logs_resp.json()["logs"][0]["ip_address"]
        unban_resp = requests.post(f"{BASE_URL}/admin/unban", json={"ip_address": ip})
        print(f"    Unban Status: {unban_resp.status_code}, Msg: {unban_resp.json().get('message')}")
        
        # Verify access restored
        resp = requests.get(f"{BASE_URL}/search/vulnerable", params={"q": "Laptop"})
        if resp.status_code == 200:
            print("    Success: Access restored after unban.")
        else:
            print(f"    FAILED: Still blocked? Status: {resp.status_code}")
    else:
        print("    FAILED: No logs found to extract IP.")

    print("\n--- System Validation Completed ---")

if __name__ == "__main__":
    try:
        test_functionality()
    except Exception as e:
        print(f"Error during validation: {e}")
