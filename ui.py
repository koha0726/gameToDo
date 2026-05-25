# python
# File: `ui.py`
import customtkinter as ctk
import tkinter as tk
import tkinter.messagebox as mb
from tkinter import scrolledtext
from datetime import datetime
from models import Task
import storage
import logic

ctk.set_appearance_mode("System")
ctk.set_default_color_theme("blue")


def _now_str() -> str:
    """現在時刻を 'YYYY-MM-DD HH:MM' 形式で返す"""
    return datetime.now().strftime("%Y-%m-%d %H:%M")


class ToDoGamifyApp(ctk.CTk):
    """メイン UI。未完了タスクは `tasks`、完了履歴は `history` に分離する実装。"""
    def __init__(self):
        super().__init__()
        self.title("ゲーミフィケーション ToDo")
        self.geometry("700x500")
        self.resizable(False, False)

        # データのロード（player, tasks, history を受け取る）
        self.player, self.tasks, self.history = storage.load_data()

        # 既存データに created_at / completed_at / awarded がなければ補完する
        migrated = False
        for lst in (self.tasks, self.history):
            for t in lst:
                if not getattr(t, "created_at", None):
                    t.created_at = _now_str()
                    migrated = True
                if not hasattr(t, "completed_at"):
                    t.completed_at = None
                    migrated = True
                if not hasattr(t, "awarded"):
                    t.awarded = getattr(t, "awarded", False)
                    migrated = True
        if migrated:
            storage.save_data(self.player, self.tasks, self.history)

        # ヘッダ（レベル・XP表示）
        header = ctk.CTkFrame(self, corner_radius=8)
        header.pack(fill="x", padx=12, pady=(12, 6))
        self.status_label = ctk.CTkLabel(header, text="", anchor="w",
                                         font=ctk.CTkFont(size=14, weight="bold"))
        self.status_label.pack(side="left", padx=12, pady=12, expand=True)
        self.xp_bar = ctk.CTkProgressBar(header, width=160)
        self.xp_bar.set(0)
        self.xp_bar.pack(side="right", padx=12, pady=12)

        # 入力エリア
        entry_frame = ctk.CTkFrame(self, corner_radius=8)
        entry_frame.pack(fill="x", padx=12, pady=6)
        self.entry = ctk.CTkEntry(entry_frame, placeholder_text="タスクを入力")
        self.entry.pack(side="left", fill="x", expand=True, padx=(12, 6), pady=12)
        self.diff_menu = ctk.CTkOptionMenu(entry_frame, values=["簡単", "普通", "難しい"])
        self.diff_menu.set("普通")
        self.diff_menu.pack(side="left", padx=(0,6), pady=12)
        add_btn = ctk.CTkButton(entry_frame, text="追加", width=80, command=self.add_task)
        add_btn.pack(side="right", padx=(6,12), pady=12)

        # コントロール（履歴表示・リセット）
        ctrl = ctk.CTkFrame(self, corner_radius=8)
        ctrl.pack(fill="x", padx=12, pady=(6, 6))
        hist_btn = ctk.CTkButton(ctrl, text="履歴表示", width=100, command=self.show_history)
        hist_btn.pack(side="left", padx=(12,6), pady=8)
        reset_btn = ctk.CTkButton(ctrl, text="全データリセット", width=140, fg_color="#d9534f",
                                  hover_color="#c9302c", command=self.reset_all)
        reset_btn.pack(side="left", padx=(6,12), pady=8)

        # タスクリスト（未完了のみ表示）
        self.scroll = ctk.CTkScrollableFrame(self, label_text="タスク", corner_radius=8)
        self.scroll.pack(fill="both", expand=True, padx=12, pady=(6,12))

        # UI 上の行を追跡（id(task) -> UI 情報）
        self.ui_rows = {}

        # 既存の未完了タスクを表示
        for t in list(self.tasks):
            self._create_task_row(t)

        self.update_status()

    def update_status(self):
        """ステータス表示とXPバーを更新"""
        req = self.player.required_xp()
        self.status_label.configure(text=f"レベル: {self.player.level}   XP: {self.player.xp}/{req}")
        prog = min(1.0, self.player.xp / req if req > 0 else 0)
        self.xp_bar.set(prog)

    def add_task(self):
        """新規タスクを追加（created_at を設定）"""
        text = self.entry.get().strip()
        if not text:
            return
        diff = self.diff_menu.get()
        task = Task(text=text, difficulty=diff)
        task.created_at = _now_str()
        task.completed_at = None
        task.awarded = False
        self.tasks.append(task)
        self._create_task_row(task)
        self.entry.delete(0, "end")
        storage.save_data(self.player, self.tasks, self.history)

    def _create_task_row(self, task: Task):
        """
        未完了タスクの行を作成する。
        - 完了は取り消せないため「完了」ボタンで処理して tasks -> history に移す。
        """
        row = ctk.CTkFrame(self.scroll, fg_color="transparent")
        row.pack(fill="x", pady=6, padx=6)

        # タスク表示（難易度 + テキスト）
        text_label = ctk.CTkLabel(row, text=f"[{task.difficulty}] {task.text}", anchor="w")
        text_label.pack(side="left", fill="x", expand=True, padx=(6,4), pady=6)

        # 追加日時表示（完了日時は完了時に history に入るため here は None の場合が多い）
        created = getattr(task, "created_at", None)
        times_label = ctk.CTkLabel(row, text=f"追加: {created}", width=240, anchor="w",
                                   font=ctk.CTkFont(size=10))
        times_label.pack(side="right", padx=(4,6), pady=6)

        # 完了ボタン（取り消し不可）
        def on_complete():
            """タスクを完了として扱い、完了日時設定・XP付与・history へ移動する"""
            # 完了日時を最初にのみ設定
            if not getattr(task, "completed_at", None):
                task.completed_at = _now_str()
            # XP付与（Player.add_xp を前提）
            if not getattr(task, "awarded", False):
                xp = logic.xp_for_task(task)
                self.player.add_xp(xp)
                task.awarded = True
            # 移動: history に追加し、tasks から削除
            self.history.append(task)
            try:
                self.tasks.remove(task)
            except ValueError:
                # もし tasks に存在しなければ問題ない（防御的）
                pass
            # UI 行を破棄して追跡から外す
            info = self.ui_rows.pop(id(task), None)
            if info:
                info["frame"].destroy()
            # 保存とステータス更新
            storage.save_data(self.player, self.tasks, self.history)
            self.update_status()

        complete_btn = ctk.CTkButton(row, text="完了", width=80, fg_color="#5cb85c",
                                     hover_color="#4cae4c", command=on_complete)
        complete_btn.pack(side="right", padx=(4,6), pady=6)

        # 削除ボタン（未完了タスクを完全に削除する）
        def on_delete():
            info = self.ui_rows.pop(id(task), None)
            if info:
                info["frame"].destroy()
            try:
                self.tasks.remove(task)
            except ValueError:
                pass
            storage.save_data(self.player, self.tasks, self.history)

        del_btn = ctk.CTkButton(row, text="削除", width=72, command=on_delete)
        del_btn.pack(side="right", padx=(4,6), pady=6)

        # UI 追跡登録
        self.ui_rows[id(task)] = {"frame": row, "label": text_label, "times": times_label}

    def show_history(self):
        """history に保存された完了済みタスクをスクロール可能に表示"""
        hist_win = ctk.CTkToplevel(self)
        hist_win.title("完了タスク履歴")
        hist_win.geometry("600x400")

        st = scrolledtext.ScrolledText(hist_win, wrap="word")
        st.pack(fill="both", expand=True, padx=8, pady=8)

        lines = []
        for t in self.history:
            created = getattr(t, "created_at", "----")
            completed = getattr(t, "completed_at", "----")
            lines.append(f"[{t.difficulty}] {t.text}\n  追加: {created}  完了: {completed}\n")

        if not lines:
            st.insert("end", "完了済みタスクはありません。")
        else:
            st.insert("end", "\n".join(lines))

        st.configure(state="disabled")

    def reset_all(self):
        """二重確認ののちプレイヤー・tasks・history を初期化して保存"""
        ok1 = mb.askyesno("確認", "全データ（プレイヤー、タスク、履歴）を削除します。続行しますか？")
        if not ok1:
            return
        ok2 = mb.askyesno("最終確認", "本当に全てのデータを削除してもよいですか？（この操作は取り消せません）")
        if not ok2:
            return

        # UI上の行を削除
        for info in list(self.ui_rows.values()):
            info["frame"].destroy()
        self.ui_rows.clear()

        # データ初期化
        self.tasks.clear()
        self.history.clear()
        if hasattr(self.player, "level"):
            self.player.level = 1
        if hasattr(self.player, "xp"):
            self.player.xp = 0

        storage.save_data(self.player, self.tasks, self.history)
        self.update_status()
        mb.showinfo("完了", "全データを初期化しました。")

    def delete_task(self, task: Task):
        """既存の削除 API。未完了タスクのみ対象（history には影響しない）"""
        info = self.ui_rows.pop(id(task), None)
        if info:
            info["frame"].destroy()
        try:
            self.tasks.remove(task)
            storage.save_data(self.player, self.tasks, self.history)
        except ValueError:
            pass
