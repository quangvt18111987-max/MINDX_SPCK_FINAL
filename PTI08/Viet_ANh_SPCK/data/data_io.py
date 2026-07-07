import json

def load_json_data():
    with open("data/sneakers.json", "r", encoding="utf-8") as f:
        return json.load(f)

def write_json_data(json_data):
    with open("data/sneakers.json", "w", encoding="utf-8") as f:
        json.dump(json_data, f, ensure_ascii=False, indent=4)
