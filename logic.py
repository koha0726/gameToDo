# python
# 難易度ごとのXPマップと取得関数

DIFFICULTY_XP = {
    "簡単": 5,
    "普通": 10,
    "難しい": 20,
}

def xp_for_task(task) -> int:
    """Taskオブジェクトの難易度に応じたXPを返す"""
    return DIFFICULTY_XP.get(getattr(task, "difficulty", "普通"), 10)
