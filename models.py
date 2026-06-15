# python
from dataclasses import dataclass, asdict
from typing import Dict
from dataclasses import dataclass
from typing import Optional

@dataclass
class Task:
    text: str
    difficulty: str = "普通"
    # 既存のソフト削除フラグ（誤操作保護などに使用）
    deleted: bool = False
    # 表示制御フラグ：論理リセットやアーカイブ用途（物理削除は禁止）
    hidden: bool = False
    created_at: Optional[str] = None
    completed_at: Optional[str] = None
    awarded: bool = False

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
            created_at=d.get("created_at"),
            completed_at=d.get("completed_at"),
            deleted=d.get("deleted", False),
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
