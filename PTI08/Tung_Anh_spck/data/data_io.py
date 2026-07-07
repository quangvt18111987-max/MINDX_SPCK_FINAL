import json
import os

# Đường dẫn file
DATA_FILE = os.path.join(os.path.dirname(__file__), "data.json")
ACCOUNT_FILE = os.path.join(os.path.dirname(__file__), "account.json")


# ===========================
# DATA (Thuốc) IO
# ===========================

def load_json_data() -> list[dict]:
    """Đọc dữ liệu thuốc từ file JSON, trả về list of dict"""
    if not os.path.exists(DATA_FILE):
        return []
    try:
        with open(DATA_FILE, "r", encoding="utf-8") as json_in:
            json_data = json.load(json_in)
        return json_data
    except (json.JSONDecodeError, FileNotFoundError):
        return []


def write_json_data(json_data: list[dict]):
    """Ghi dữ liệu thuốc (list of dict) vào file JSON"""
    with open(DATA_FILE, "w", encoding="utf-8") as json_out:
        json.dump(json_data, json_out, indent=2, ensure_ascii=False)


# ===========================
# ACCOUNT IO
# ===========================

def load_accounts() -> dict:
    """Đọc dữ liệu tài khoản từ file JSON, trả về dict"""
    if not os.path.exists(ACCOUNT_FILE):
        return {}
    try:
        with open(ACCOUNT_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except (json.JSONDecodeError, FileNotFoundError):
        return {}


def save_accounts(accounts: dict):
    """Ghi dữ liệu tài khoản vào file JSON"""
    with open(ACCOUNT_FILE, "w", encoding="utf-8") as f:
        json.dump(accounts, f, indent=2, ensure_ascii=False)
