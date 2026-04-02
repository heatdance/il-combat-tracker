import os
import re

TEMPLATES_DIR = "app/templates"

def check_data_session_state():
    print("\n--- Checking for data-session-state on <body> ---")
    files = [f for f in os.listdir(TEMPLATES_DIR) if f.endswith(".html")]
    missing = []
    for file in files:
        with open(os.path.join(TEMPLATES_DIR, file), "r", encoding="utf-8") as f:
            content = f.read()
            if "<body" in content and 'data-session-state=' not in content:
                missing.append(file)
    
    if missing:
        print(f"GHOST CAPTURED: data-session-state missing in: {', '.join(missing)}")
    else:
        print("data-session-state found in all relevant templates.")

def check_blocking_ui():
    print("\n--- Checking for remaining alert() and confirm() ---")
    files = [f for f in os.listdir(TEMPLATES_DIR) if f.endswith(".html")]
    found = []
    for file in files:
        with open(os.path.join(TEMPLATES_DIR, file), "r", encoding="utf-8") as f:
            content = f.read()
            alerts = content.count("alert(")
            confirms = content.count("confirm(")
            if alerts > 0 or confirms > 0:
                found.append(f"{file} ({alerts} alerts, {confirms} confirms)")
    
    if found:
        print(f"GHOST CAPTURED: Blocking UI found in: {', '.join(found)}")
    else:
        print("No blocking UI found in templates.")

def check_data_testids():
    print("\n--- Checking for missing data-testid on key elements ---")
    # Key elements from COVERAGE-IMPLEMENTATION.md and requirements
    key_elements = [
        ('characters.html', 'select-character-'),
        ('battle.html', 'battle-board'),
        ('battle.html', 'hp-display-'),
        ('lobby.html', 'lobby-status'),
        ('dashboard.html', 'btn-start-battle'),
        ('dashboard.html', 'btn-finish-fight'),
    ]
    
    missing = []
    for file, testid_part in key_elements:
        path = os.path.join(TEMPLATES_DIR, file)
        if not os.path.exists(path): continue
        with open(path, "r", encoding="utf-8") as f:
            content = f.read()
            if testid_part not in content:
                missing.append(f"{file} (missing {testid_part})")
    
    if missing:
        print(f"GHOST CAPTURED: Missing data-testids: {', '.join(missing)}")
    else:
        print("All specified data-testids found.")

if __name__ == "__main__":
    check_data_session_state()
    check_blocking_ui()
    check_data_testids()
