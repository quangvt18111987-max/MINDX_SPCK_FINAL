import json
import os

# === HÀM ĐỌC DỮ LIỆU TỪ JSON ===
def doc_du_lieu_json() -> list[dict]:
    """Đọc dữ liệu từ file JSON, trả về list of dict"""
    if not os.path.exists("data/data.json"):
        return []
    with open("data/data.json", "r", encoding="utf-8") as file_vao:
        du_lieu = json.load(file_vao)
    return du_lieu

# === HÀM GHI DỮ LIỆU VÀO JSON ===
def ghi_du_lieu_json(du_lieu: list[dict]):
    """Ghi dữ liệu (list of dict) vào file JSON"""
    if not os.path.exists("data"):
        os.makedirs("data")
    with open("data/data.json", "w", encoding="utf-8") as file_ra:
        json.dump(du_lieu, file_ra, ensure_ascii=False, indent=4)
