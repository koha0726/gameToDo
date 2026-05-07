# python
import json
import os

SAVE_DIR = os.path.join(os.path.dirname(__file__), 'data')
SAVE_PATH = os.path.join(SAVE_DIR, 'save.json')

def save_data(player, tasks):
    """プレイヤーとタスク一覧をJSONで保存"""
    try:
        data = {
            "player": player.to_dict(),
            "tasks": [t.to_dict() for t in tasks],
        }
        with open(SAVE_PATH, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
    except Exception as e:
        # 開発中はエラーを標準出力に出しておくと原因確認が容易
        print("save_data error:", e)

def load_data():
    """保存ファイルがあれば読み込み。なければデフォルトを返す"""
    from models import Player, Task
    if not os.path.exists(SAVE_PATH):
        return Player(), []
    try:
        with open(SAVE_PATH, "r", encoding="utf-8") as f:
            data = json.load(f)
        player = Player.from_dict(data.get("player", {}))
        tasks = [Task.from_dict(td) for td in data.get("tasks", [])]
        return player, tasks
    except Exception as e:
        print("load_data error, fallback to defaults:", e)
        return Player(), []
