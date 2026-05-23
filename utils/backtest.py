import json
import os

FILE = "data/backtest.json"


def load():
    if not os.path.exists(FILE):
        return []
    with open(FILE, "r") as f:
        return json.load(f)


def save_prediction(stock, predicted, actual):
    data = load()

    data.append({
        "stock": stock,
        "predicted": predicted,
        "actual": actual,
        "correct": predicted == actual
    })

    os.makedirs("data", exist_ok=True)

    with open(FILE, "w") as f:
        json.dump(data, f, indent=2)


def get_accuracy():
    data = load()

    if not data:
        return 0, 0, 0

    correct = sum(1 for d in data if d["correct"])
    total = len(data)

    return round((correct / total) * 100, 2), correct, total
