# ============================================================
# STEP 1 — Get Chrome History Path
# ============================================================

import os

def get_chrome_history_path():
    local_app_data = os.environ.get("LOCALAPPDATA")
    
    if not local_app_data:
        raise EnvironmentError("LOCALAPPDATA not found. Are you on Windows?")
    
    return os.path.join(
        local_app_data,
        "Google",
        "Chrome",
        "User Data",
        "Default",
        "History"
    )

history_path = get_chrome_history_path()


r'''
Environment variable gives you:
C:\Users\PRABHAT\AppData\Local

From there, you manually append Chrome's internal folder structure:
Google\Chrome\User Data\Default\History
'''


# ============================================================
# STEP 2 — Copy History File to Temporary Location
# ============================================================

import tempfile
import shutil

temp_dir = tempfile.gettempdir()
destination = os.path.join(temp_dir, "chrome_history_copy.db")

shutil.copy2(history_path, destination)


# ============================================================
# STEP 3 — Connect to SQLite Database
# ============================================================

import sqlite3

conn = sqlite3.connect(destination)
cursor = conn.cursor()


'''
Connection = phone line
Cursor = the person speaking on that line
Cursor sends SQL queries and receives results.
'''


# ============================================================
# STEP 4 — (Optional) Inspect Available Tables
# ============================================================

cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
tables = cursor.fetchall()


# ============================================================
# STEP 5 — Filter History for Last N Days
# ============================================================

days = 5

query = f"""
    SELECT urls.url, urls.title, visits.visit_time
    FROM visits
    JOIN urls ON visits.url = urls.id
    WHERE visits.visit_time >= 
        (strftime('%s','now','-{days} days') + 11644473600) * 1000000
    ORDER BY visits.visit_time DESC
"""

cursor.execute(query)
rows = cursor.fetchall()


# ============================================================
# STEP 6 — Convert Chrome Timestamp to Readable Datetime
# ============================================================

from datetime import datetime, timedelta

def chrome_time_to_datetime(chrome_time):
    epoch_start = datetime(1601, 1, 1)
    return epoch_start + timedelta(microseconds=chrome_time)


# ============================================================
# STEP 7 — Build Structured JSON Output
# ============================================================

import json

history_data = []

for url, title, visit_time in rows:
    readable_time = chrome_time_to_datetime(visit_time)

    history_data.append({
        "url": url,
        "title": title,
        "timestamp": readable_time.strftime("%Y-%m-%d %H:%M:%S")
    })


# ============================================================
# STEP 8 — Save JSON File
# ============================================================

with open("history_last_5_days.json", "w", encoding="utf-8") as f:
    json.dump(history_data, f, indent=4, ensure_ascii=False)

print("JSON file saved successfully ✅")


# ============================================================
# STEP 9 — Close Database Connection
# ============================================================

conn.close()   # This line comes at the last only 