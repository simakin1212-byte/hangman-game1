import json
import os

DATA_DIR = "data"
STATS_FILE = os.path.join(DATA_DIR, "stats.json")
SETTINGS_FILE = os.path.join(DATA_DIR, "settings.json")

def ensure_data_dir():
    if not os.path.exists(DATA_DIR):
        os.makedirs(DATA_DIR)

def load_stats():
    ensure_data_dir()
    if os.path.exists(STATS_FILE):
        with open(STATS_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    else:
        return {"games_played": 0, "wins": 0, "current_streak": 0, "max_streak": 0}

def save_stats(stats):
    ensure_data_dir()
    with open(STATS_FILE, "w", encoding="utf-8") as f:
        json.dump(stats, f, indent=4)

def update_stats(won):
    stats = load_stats()
    stats["games_played"] += 1
    if won:
        stats["wins"] += 1
        stats["current_streak"] += 1
        if stats["current_streak"] > stats["max_streak"]:
            stats["max_streak"] = stats["current_streak"]
    else:
        stats["current_streak"] = 0
    save_stats(stats)
    return stats

def export_stats_to_txt():
    stats = load_stats()
    filename = os.path.join(DATA_DIR, "stats.txt")
    with open(filename, "w", encoding="utf-8") as f:
        f.write("=== Статистика игры Виселица ===\n")
        f.write(f"Сыграно игр: {stats['games_played']}\n")
        f.write(f"Побед: {stats['wins']}\n")
        f.write(f"Текущая серия: {stats['current_streak']}\n")
        f.write(f"Максимальная серия: {stats['max_streak']}\n")
        f.write("===============================\n")
    return filename

def load_theme():
    ensure_data_dir()
    if os.path.exists(SETTINGS_FILE):
        with open(SETTINGS_FILE, "r", encoding="utf-8") as f:
            settings = json.load(f)
            return settings.get("theme", "light")
    return "light"

def save_theme(theme):
    ensure_data_dir()
    settings = {}
    if os.path.exists(SETTINGS_FILE):
        with open(SETTINGS_FILE, "r", encoding="utf-8") as f:
            settings = json.load(f)
    settings["theme"] = theme
    with open(SETTINGS_FILE, "w", encoding="utf-8") as f:
        json.dump(settings, f, indent=4)