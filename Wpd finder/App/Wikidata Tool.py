
# WikiAI - Wikidata Search
# ================================================================

import requests
import os
import configparser

# BLOCK 1 - SETTINGS
# ================================================================

SETTINGS_PATH = r"D:\SchoolWork\Coding Projects\Extras\Wpd finder\Options\Settings.txt"

config = configparser.ConfigParser()

DEFAULT_SETTINGS = """
[SEARCH]
max_subjects = 10
language = en
search_timeout = 20

[DISPLAY]
show_description = true
show_wikidata_url = true
show_subject_id = true
show_property_counts = true

[RESEARCH]
show_claims = true
"""

os.makedirs(os.path.dirname(SETTINGS_PATH), exist_ok=True)

if not os.path.exists(SETTINGS_PATH):
    with open(SETTINGS_PATH, "w") as file:
        file.write(DEFAULT_SETTINGS.strip())

config.read(SETTINGS_PATH)

MAX_SUBJECTS = config.getint("SEARCH", "max_subjects", fallback=10)
LANGUAGE = config.get("SEARCH", "language", fallback="en")
TIMEOUT = config.getint("SEARCH", "search_timeout", fallback=20)

SHOW_DESCRIPTION = config.getboolean("DISPLAY", "show_description", fallback=True)
SHOW_URL = config.getboolean("DISPLAY", "show_wikidata_url", fallback=True)
SHOW_ID = config.getboolean("DISPLAY", "show_subject_id", fallback=True)
SHOW_COUNTS = config.getboolean("DISPLAY", "show_property_counts", fallback=True)

SHOW_CLAIMS = config.getboolean("RESEARCH", "show_claims", fallback=True)


# BLOCK 2 - WIKIDATA SEARCH
# ================================================================

API = "https://www.wikidata.org/w/api.php"

HEADERS = {
    "User-Agent": "WikiAI/1.0 (Python Wikidata Research Project)"
}

def search_wikidata(query):

    params = {
        "action": "wbsearchentities",
        "format": "json",
        "language": LANGUAGE,
        "search": query,
        "limit": MAX_SUBJECTS
    }

    response = requests.get(
        API,
        params=params,
        headers=HEADERS,
        timeout=TIMEOUT
    )

    response.raise_for_status()

    return response.json()


# BLOCK 3 - EXTRACT RESULTS
# ================================================================

def extract_results(data):

    results = data.get("search", [])

    extracted_results = []

    for result in results:

        entity = {
            "id": result.get("id"),
            "label": result.get("label"),
            "description": result.get("description", "No description available"),
            "url": result.get("concepturi")
        }

        extracted_results.append(entity)

    return extracted_results


# BLOCK 4 - RETRIEVE FULL DETAILS
# ================================================================

def get_full_details(entity_id):

    url = f"https://www.wikidata.org/wiki/Special:EntityData/{entity_id}.json"

    response = requests.get(
        url,
        headers=HEADERS,
        timeout=TIMEOUT
    )

    response.raise_for_status()

    data = response.json()

    return data["entities"][entity_id]


# BLOCK 5 - DISPLAY SUBJECT DETAILS
# ================================================================

def display_details(details):

    print("\n========== SUBJECT DETAILS ==========")

    if SHOW_ID:
        print("ID:", details["id"])

    label = details.get("labels", {}).get(LANGUAGE, {})
    print("Name:", label.get("value", "Unknown"))

    if SHOW_DESCRIPTION:
        description = details.get("descriptions", {}).get(LANGUAGE, {})
        print("Description:", description.get("value", "None"))

    if SHOW_CLAIMS:
        claims = details.get("claims", {})

        print("\n========== CLAIMS ==========")

        for property_id, statements in claims.items():

            if SHOW_COUNTS:
                print(property_id, ":", len(statements), "statements")
            else:
                print(property_id)

    print("\n======================================")


# BLOCK 6 - MAIN PROGRAM
# ================================================================

try:

    quick_search = input("Enter a search query for Wikidata: ")

    data = search_wikidata(quick_search)

    results = extract_results(data)

    if not results:
        print("No subjects found.")

    else:

        print("\n========== SEARCH RESULTS ==========")

        for number, result in enumerate(results, start=1):

            print(f"\n{number}. {result['label']}")

            if SHOW_ID:
                print("ID:", result["id"])

            if SHOW_DESCRIPTION:
                print("Description:", result["description"])

            if SHOW_URL:
                print("Wikidata:", result["url"])

        # FOLLOW-UP SELECTION

        follow_up = input("\nEnter follow-up number: ")

        if follow_up.isdigit():

            number = int(follow_up)

            if 1 <= number <= len(results):

                selected = results[number - 1]

                print("\nRetrieving full details...")

                details = get_full_details(selected["id"])

                display_details(details)

            else:
                print("Invalid follow-up number.")

        else:
            print("Please enter a number.")

except requests.exceptions.RequestException as error:
    print("\nWikidata connection error:", error)

except (ValueError, configparser.Error) as error:
    print("\nSettings error:", error)

input("\nPress ENTER to close...")
