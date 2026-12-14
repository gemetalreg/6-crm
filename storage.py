import json
import uuid

from orders import OrderDict
from utils.json_date import format_date, parse_date
from utils.validators import DB_FILE


def load() -> list[OrderDict]:
    path_file = DB_FILE
    raw = []
    try:
        with open(path_file, mode="r", encoding="utf-8") as f:
            raw = json.load(f)
    except FileNotFoundError:
        return []
    except json.JSONDecodeError as exc:
        print(f"[WARN] broken json: {exc}")
        return []

    items: list[OrderDict] = []

    for el in raw:
        try:
            item : OrderDict = {
                "id": str(uuid.uuid4()),
                "title": el["title"],
                "amount": float(el["amount"]),
                "email": el["email"],
                "status": el["status"],
                "tags": set(el["tags"]),
                "created_at": parse_date(el["created_at"]) if el["created_at"] else None,
                "due": parse_date(el["due"]) if el["due"] else None,
                "closed_at": parse_date(el["closed_at"]) if el["closed_at"] else None
            }
            items.append(item)
        except Exception as exc:
            print(f"[WARN] no task: {exc}")
    return items


def save(items: list[OrderDict]):
    path_file = DB_FILE
    data = []
    for item in items:
        d = {}
        d["id"] = item["id"]
        d["title"] = item["title"]
        d["amount"] = item["amount"]
        d["email"] = item["email"]
        d["status"] = item["status"]
        d["tags"] = list(item["tags"])
        d["created_at"] = format_date(item["created_at"]) if item["created_at"] else None
        d["due"] = format_date(item["due"]) if item["due"] else None
        d["closed_at"] = format_date(item["closed_at"]) if item["closed_at"] else None

        data.append(d)

    with open(path_file, mode="w", encoding="utf-8") as f:
        json.dump(data, f)
