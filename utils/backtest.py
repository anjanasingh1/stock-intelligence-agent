import json
import os
from datetime import datetime

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FILE = os.path.join(BASE_DIR, "data", "backtest.json")


def load():
    if not os.path.exists(FILE):
        return []

    with open(FILE, "r") as f:
        return json.load(f)


def save_prediction(stock, predicted, actual):
    data = load()

    stock = stock.upper().strip()
    predicted = predicted.lower().strip()
    actual = actual.lower().strip()

    data.append({
        "stock": stock,
        "predicted": predicted,
        "actual": actual,
        "correct": predicted == actual,
        "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    })

    os.makedirs(os.path.dirname(FILE), exist_ok=True)

    with open(FILE, "w") as f:
        json.dump(data, f, indent=2)


def get_accuracy(stock=None):
    data = load()

    if stock:
        stock = stock.upper().strip()
        data = [d for d in data if d.get("stock", "").upper().strip() == stock]

    if not data:
        return 0, 0, 0

    correct = sum(1 for d in data if d.get("correct") is True)
    total = len(data)

    accuracy = round((correct / total) * 100, 2)

    return accuracy, correct, total


def get_recent_accuracy(stock=None, limit=5):
    data = load()

    if stock:
        stock = stock.upper().strip()
        data = [d for d in data if d.get("stock", "").upper().strip() == stock]

    if not data:
        return 0, 0, 0

    recent_data = data[-limit:]

    correct = sum(1 for d in recent_data if d.get("correct") is True)
    total = len(recent_data)

    accuracy = round((correct / total) * 100, 2)

    return accuracy, correct, total
