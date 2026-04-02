import requests
import time
import sys
import os

BASE_URL = "http://localhost:5000"

def test_duplicate_start_battle():
    print("\n--- Testing Duplicate Start Battle (Issue 5) ---")
    session = requests.Session()
    # Login as GM
    resp = session.post(f"{BASE_URL}/login", data={"username": "gm", "password": "password"})
    if resp.status_code != 200 and "Dashboard" not in resp.text:
        print("Failed to login as GM")
        return

    # Trigger start_battle twice rapidly
    print("Sending two rapid /start_battle POST requests...")
    r1 = session.post(f"{BASE_URL}/start_battle")
    r2 = session.post(f"{BASE_URL}/start_battle")
    
    print(f"Request 1 Status: {r1.status_code}, Body: {r1.json()}")
    print(f"Request 2 Status: {r2.status_code}, Body: {r2.json()}")
    
    if r1.status_code == 200 and r2.status_code == 200:
        print("GHOST CAPTURED: Both requests succeeded (Issue 5 confirmed).")
    else:
        print("Issue 5 not reproduced (one or both failed).")

def check_blocking_ui():
    print("\n--- Checking for Blocking UI (Issue 6) ---")
    # This is a static check of the codebase
    with open("app/templates/dashboard.html", "r") as f:
        content = f.read()
        alerts = content.count("alert(")
        confirms = content.count("confirm(")
        print(f"Found {alerts} alert() calls and {confirms} confirm() calls in dashboard.html")
        if alerts > 0 or confirms > 0:
            print("GHOST CAPTURED: Blocking UI found (Issue 6 confirmed).")

def check_timing_fragility():
    print("\n--- Checking for Timing Fragility (Issue 7) ---")
    with open("app/templates/dashboard.html", "r") as f:
        content = f.read()
        reloads = content.count("window.location.reload()")
        print(f"Found {reloads} window.location.reload() calls in dashboard.html")
        if reloads > 0:
            print("GHOST CAPTURED: Timing fragility via reloads found (Issue 7 confirmed).")

def check_missing_selectors():
    print("\n--- Checking for Missing Stable Selectors (Issue 8) ---")
    with open("app/templates/dashboard.html", "r") as f:
        content = f.read()
        # Elements mentioned in issue 8: Finish Fight, Add Creature, HP displays
        finish_fight = 'id="finish-fight-btn"' in content and 'data-testid' not in content[content.find('id="finish-fight-btn"'):content.find('>', content.find('id="finish-fight-btn"'))]
        add_creature = 'class="add-creature-btn"' in content and 'data-testid' not in content[content.find('class="add-creature-btn"'):content.find('>', content.find('class="add-creature-btn"'))]
        
        if finish_fight: print("Missing data-testid on Finish Fight button")
        if add_creature: print("Missing data-testid on Add Creature button")
        
        if finish_fight or add_creature:
            print("GHOST CAPTURED: Missing stable selectors found (Issue 8 confirmed).")

if __name__ == "__main__":
    # Ensure the server is running or this will fail
    try:
        test_duplicate_start_battle()
    except Exception as e:
        print(f"Could not run network test: {e}")
    
    check_blocking_ui()
    check_timing_fragility()
    check_missing_selectors()
