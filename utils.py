import json
import os


DATABASE_PATH = "encodings/database.json"


def load_database():
    # --------------------------------------------------------
    # PURPOSE: Load existing student data from disk
    #
    
    # If database file exists → load and return it
    # If database file doesn't exist → return empty database
    # --------------------------------------------------------

    if os.path.exists(DATABASE_PATH):
        # Open the file and read the JSON data
        with open(DATABASE_PATH, "r") as f:
            return json.load(f)
    else:
        # First time running → return empty structure
        return {"students": []}


def save_database(data):
    # --------------------------------------------------------
    # PURPOSE: Save updated student data back to disk
    #
    # Takes the data dictionary and writes it to JSON file
    # indent=4 makes the file human readable
    # --------------------------------------------------------

    with open(DATABASE_PATH, "w") as f:
        json.dump(data, f, indent=4)

