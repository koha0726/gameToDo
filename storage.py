# python
# File: `storage.py`
import json
from pathlib import Path
from typing import Tuple, List
from models import Player, Task

DATA_FILE = Path("data.json")


def _task_to_dict(task: Task) -> dict:
    """Task オブジェクトを保存可能な dict に変換"""
    return {
        "text": task.text,
        "difficulty": task.difficulty,
        "completed": getattr(task, "completed", False),
        "awarded": getattr(task, "awarded", False),
        "created_at": getattr(task, "created_at", None),
        "completed_at": getattr(task, "completed_at", None),
    }


def _dict_to_task(d: dict) -> Task:
    """保存された dict から Task を復元"""
    t = Task(text=d.get("text", ""), difficulty=d.get("difficulty", "普通"))
    t.completed = bool(d.get("completed", False))
    t.awarded = bool(d.get("awarded", False))
    t.created_at = d.get("created_at")
    t.completed_at = d.get("completed_at")
    return t


def save_data(player: Player, tasks: list, history: list) -> None:
    """player, tasks, history を JSON に保存する"""
    data = {
        "player": {"level": getattr(player, "level", 1), "xp": getattr(player, "xp", 0)},
        "tasks": [_task_to_dict(t) for t in tasks],
        "history": [_task_to_dict(t) for t in history],
    }
    DATA_FILE.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


def load_data() -> Tuple[Player, List[Task], List[Task]]:
    """保存ファイルから player, tasks, history を読み込む"""
    if not DATA_FILE.exists():
        # デフォルトを返す
        return Player(), [], []

    try:
        raw = json.loads(DATA_FILE.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        # 破損している場合は初期化
        return Player(), [], []

    p_raw = raw.get("player", {})
    player = Player(level=p_raw.get("level", 1), xp=p_raw.get("xp", 0))

    tasks = [_dict_to_task(d) for d in raw.get("tasks", [])]
    history = [_dict_to_task(d) for d in raw.get("history", [])]
    return player, tasks, history
