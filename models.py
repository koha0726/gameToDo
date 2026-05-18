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
    """
    シンプルなプレイヤークラス。
    - level: 現在レベル（int）
    - xp: 現在のXP（int）
    add_xp(amount) で XP を追加し、必要に応じてレベルアップする。
    """
    def __init__(self, level: int = 1, xp: int = 0):
        self.level = int(level)
        self.xp = int(xp)

    def required_xp(self) -> int:
        """次レベルに必要なXP（簡易式: 100 * 現在レベル）"""
        return 100 * self.level

    def add_xp(self, amount: int):
        """
        XP を追加してレベルアップ処理を行う。
        - amount は正の整数を期待する（<=0 なら無視）。
        - 複数レベルアップする可能性を考慮。
        """
        try:
            amt = int(amount)
        except (TypeError, ValueError):
            return

        if amt <= 0:
            return

        self.xp += amt

        # レベルアップ（必要XP を計算して複数回上がる場合にも対応）
        while self.xp >= self.required_xp():
            self.xp -= self.required_xp()
            self.level += 1

    def to_dict(self) -> Dict:
        """JSON保存用に辞書化"""
        return {
            "level": self.level,
            "xp": self.xp,
                }

    @staticmethod
    def from_dict(d: Dict):
        """辞書からPlayerを復元"""
        return Player(
            level=d.get("level", 1),
            xp=d.get("xp", 0)
        )
