# python
from dataclasses import dataclass, asdict
from typing import Dict

@dataclass
class Task:
    """タスクのデータモデル"""
    text: str
    difficulty: str = "普通"  # "簡単", "普通", "難しい"
    completed: bool = False
    awarded: bool = False  # XPが付与済みかどうか

    def to_dict(self) -> Dict:
        """JSON保存用に辞書化"""
        return asdict(self)

    @staticmethod
    def from_dict(d: Dict):
        """辞書からTaskを復元"""
        return Task(
            text=d.get("text", ""),
            difficulty=d.get("difficulty", "普通"),
            completed=d.get("completed", False),
            awarded=d.get("awarded", False),
        )

@dataclass
class Player:
    """プレイヤー情報（レベル・XP・将来のステータス）"""
    level: int = 1
    xp: int = 0
    status: Dict = None

    def __post_init__(self):
        if self.status is None:
            self.status = {}

    def required_xp(self) -> int:
        """現在レベルで次レベルに必要なXP（例: 100 + (level - 1) * 20）"""
        return 100 + (self.level - 1) * 20

    def add_xp(self, amount: int) -> int:
        """
        XPを追加してレベルアップを処理。
        戻り値は上がったレベル数。
        """
        self.xp += amount
        leveled = 0
        while self.xp >= self.required_xp():
            self.xp -= self.required_xp()
            self.level += 1
            leveled += 1
        return leveled

    def to_dict(self) -> Dict:
        """JSON保存用に辞書化"""
        return {"level": self.level, "xp": self.xp, "status": self.status}

    @staticmethod
    def from_dict(d: Dict):
        """辞書からPlayerを復元"""
        return Player(level=d.get("level", 1), xp=d.get("xp", 0), status=d.get("status", {}))
