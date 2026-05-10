# cricket score fetcher
# uses cricapi.com to get live and recent match scores
# i added caching so it doesnt burn through the 100 free api calls per day

import requests
import json
import os
from datetime import datetime
from tabulate import tabulate

API_URL = "https://api.cricapi.com/v1/currentMatches"
CONFIG_FILE = "config.json"
CACHE_FILE = "cache.json"
CACHE_LIMIT = 300  # 5 minutes in seconds


# -------- api key setup --------

def load_api_key():
    if os.path.exists(CONFIG_FILE):
        f = open(CONFIG_FILE, "r")
        config = json.load(f)
        f.close()
        return config.get("api_key", "")
    return ""


def save_api_key(key):
    f = open(CONFIG_FILE, "w")
    json.dump({"api_key": key}, f)
    f.close()


def get_api_key():
    key = load_api_key()
    if key != "":
        return key

    print("no api key found.")
    print("get a free key from: https://cricapi.com  (100 calls/day free)")
    print("")
    key = input("paste your api key here: ").strip()

    if key == "":
        print("no key entered, cant continue")
        return None

    save = input("save key for next time? (y/n): ").strip().lower()
    if save == "y":
        save_api_key(key)
        print("key saved to config.json")

    return key


# -------- caching --------

def load_cache():
    if not os.path.exists(CACHE_FILE):
        return None

    f = open(CACHE_FILE, "r")
    cache = json.load(f)
    f.close()

    saved_at = cache.get("timestamp", 0)
    age = datetime.now().timestamp() - saved_at

    # if cache is less than 5 minutes old, use it
    if age < CACHE_LIMIT:
        minutes_old = int(age // 60)
        seconds_old = int(age % 60)
        print("(using cached data from " + str(minutes_old) + "m " + str(seconds_old) + "s ago)")
        return cache.get("matches", None)

    return None


def save_cache(matches):
    cache = {
        "timestamp": datetime.now().timestamp(),
        "matches": matches
    }
    f = open(CACHE_FILE, "w")
    json.dump(cache, f, indent=4)
    f.close()


# -------- api call --------

def fetch_matches(api_key):
    cached = load_cache()
    if cached is not None:
        return cached

    print("fetching live scores from cricapi...")

    try:
        response = requests.get(API_URL, params={"apikey": api_key, "offset": 0}, timeout=10)
        data = response.json()
    except requests.exceptions.ConnectionError:
        print("no internet connection, couldnt reach the api")
        return []
    except requests.exceptions.Timeout:
        print("request timed out, try again")
        return []
    except Exception as e:
        print("something went wrong: " + str(e))
        return []

    if data.get("status") != "success":
        print("api returned an error: " + str(data.get("status", "unknown")))
        return []

    matches = data.get("data", [])
    save_cache(matches)

    # show how many api calls are left today
    info = data.get("info", {})
    hits_used = info.get("hitsToday", "?")
    hits_limit = info.get("hitsLimit", "?")
    print("api calls used today: " + str(hits_used) + " / " + str(hits_limit))

    return matches


# -------- display --------

def build_table_rows(matches):
    rows = []
    for m in matches:
        name = m.get("name", "unknown")
        match_type = m.get("matchType", "?").upper()
        status = m.get("status", "?")
        date = m.get("date", "?")

        # get score if available
        scores = m.get("score", [])
        score_text = ""
        for s in scores:
            inning = s.get("inning", "")
            r = str(s.get("r", ""))
            w = str(s.get("w", ""))
            o = str(s.get("o", ""))
            score_text += inning + ": " + r + "/" + w + " (" + o + " ov)  "

        if score_text == "":
            score_text = "not started yet"

        rows.append([name, match_type, date, score_text.strip(), status])

    return rows


def display_matches(matches):
    if len(matches) == 0:
        print("no matches to show")
        return

    rows = build_table_rows(matches)
    headers = ["Match", "Type", "Date", "Score", "Status"]

    print("")
    print(tabulate(rows, headers=headers, tablefmt="rounded_outline", maxcolwidths=[35, 6, 12, 40, 30]))
    print("")


# -------- filter --------

def filter_by_team(matches, team_name):
    results = []
    search = team_name.lower().strip()

    for m in matches:
        name = m.get("name", "").lower()
        teams = m.get("teams", [])

        if search in name:
            results.append(m)
            continue

        # also check inside the teams list
        for t in teams:
            if search in t.lower():
                results.append(m)
                break

    return results


# -------- main program --------

print("========================================")
print("         Cricket Score Fetcher          ")
print("========================================")
print("")

api_key = get_api_key()
if api_key is None:
    exit()

matches = []

while True:
    print("\n--- MENU ---")
    print("1. show all current matches")
    print("2. filter by team name")
    print("3. refresh scores (clear cache)")
    print("4. quit")

    choice = input("\nchoose (1-4): ").strip()

    if choice == "1":
        matches = fetch_matches(api_key)
        display_matches(matches)

    elif choice == "2":
        if len(matches) == 0:
            matches = fetch_matches(api_key)

        team = input("enter team name to search (e.g. India, CSK, Australia): ").strip()
        if team == "":
            print("please enter a team name")
            continue

        filtered = filter_by_team(matches, team)

        if len(filtered) == 0:
            print("no matches found for: " + team)
        else:
            print("found " + str(len(filtered)) + " match(es) for: " + team)
            display_matches(filtered)

    elif choice == "3":
        # delete the cache so next fetch goes to api
        if os.path.exists(CACHE_FILE):
            os.remove(CACHE_FILE)
            print("cache cleared")
        matches = fetch_matches(api_key)
        display_matches(matches)

    elif choice == "4":
        print("bye!")
        break

    else:
        print("pick a number from 1 to 4")
