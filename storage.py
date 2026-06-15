# python
import json
from models import Task, Player

DATA_FILE = "data.json"

def _task_to_dict(t: Task) -> dict:
    """Task を JSON 互換の dict に変換（deleted / hidden を含める）"""
    d = {
        "text": t.text,
        "difficulty": t.difficulty,
    }
    if getattr(t, "created_at", None) is not None:
        d["created_at"] = t.created_at
    if getattr(t, "completed_at", None) is not None:
        d["completed_at"] = t.completed_at
    # awarded が存在すれば保存
    d["awarded"] = getattr(t, "awarded", False)
    # 既存ソフト削除フラグ
    d["deleted"] = getattr(t, "deleted", False)
    # 新規表示用フラグ（論理リセット等で使用）
    d["hidden"] = getattr(t, "hidden", False)
    return d

def _dict_to_task(d: dict) -> Task:
    """保存された dict から Task を復元"""
    t = Task(text=d.get("text", ""), difficulty=d.get("difficulty", "普通"))
    t.created_at = d.get("created_at")
    t.completed_at = d.get("completed_at")
    t.awarded = d.get("awarded", False)
    t.deleted = d.get("deleted", False)
    # backward compatible: 無ければ False
    t.hidden = d.get("hidden", False)
    return t

def save_data(player, tasks, history):
    """
    player は既存の扱いを維持する（保存形式を壊さないよう極力変更しない）。
    ここでは tasks/history の task 部分のみ拡張して保存する例を示す。
    """
    # player の保存方法は既存コードに合わせる（例: player を dict にして保存する場合はそのまま使う）
    # 以下は単純化した例。既存実装に差し替えてください。
    data = {}
    # Player を既存実装に合わせてシリアライズする部分は維持すること
    data["player"] = {
        "level": getattr(player, "level", 1),
        "xp": getattr(player, "xp", 0),
    }
    data["tasks"] = [_task_to_dict(t) for t in tasks]
    data["history"] = [_task_to_dict(t) for t in history]

    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

def load_data():
    """
    既存の load 実装を壊さないよう、読み込み後に Task に hidden を補完する。
    返り値: (player, tasks_list, history_list)
    """
    try:
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
    except FileNotFoundError:
        # 既存初期化ロジックを再現する（簡易例）
        player = Player()  # 既存 Player のコンストラクタに合わせる
        tasks = []
        history = []
        return player, tasks, history

    # Player の復元は既存実装に合わせてください（例を示します）
    p_data = data.get("player", {})
    player = Player()
    if "level" in p_data:
        player.level = p_data.get("level", 1)
    if "xp" in p_data:
        player.xp = p_data.get("xp", 0)

    tasks = [_dict_to_task(td) for td in data.get("tasks", [])]
    history = [_dict_to_task(td) for td in data.get("history", [])]
    return player, tasks, history
