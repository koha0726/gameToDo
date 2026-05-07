# python
import customtkinter as ctk
import tkinter as tk

from models import Player, Task
import logic
import storage

ctk.set_appearance_mode("System")
ctk.set_default_color_theme("blue")

class ToDoGamifyApp(ctk.CTk):
    """メインのUIクラス（customtkinterベース）"""
    def __init__(self):
        super().__init__()
        self.title("ゲーミフィケーション ToDo")
        self.geometry("420x560")
        self.resizable(False, False)

        # データのロード
        self.player, self.tasks = storage.load_data()

        # ヘッダ（レベル・XP表示）
        header = ctk.CTkFrame(self, corner_radius=8)
        header.pack(fill="x", padx=12, pady=(12, 6))
        self.status_label = ctk.CTkLabel(header, text="", anchor="w",
                                         font=ctk.CTkFont(size=14, weight="bold"))
        self.status_label.pack(side="left", padx=12, pady=12, expand=True)
        self.xp_bar = ctk.CTkProgressBar(header, width=160)
        self.xp_bar.set(0)
        self.xp_bar.pack(side="right", padx=12, pady=12)

        # 入力エリア（タスク名 + 難易度 + 追加ボタン）
        entry_frame = ctk.CTkFrame(self, corner_radius=8)
        entry_frame.pack(fill="x", padx=12, pady=6)
        self.entry = ctk.CTkEntry(entry_frame, placeholder_text="タスクを入力")
        self.entry.pack(side="left", fill="x", expand=True, padx=(12, 6), pady=12)
        self.diff_menu = ctk.CTkOptionMenu(entry_frame, values=["簡単", "普通", "難しい"])
        self.diff_menu.set("普通")
        self.diff_menu.pack(side="left", padx=(0,6), pady=12)
        add_btn = ctk.CTkButton(entry_frame, text="追加", width=80, command=self.add_task)
        add_btn.pack(side="right", padx=(6,12), pady=12)

        # タスクリスト（スクロール可能）
        self.scroll = ctk.CTkScrollableFrame(self, label_text="タスク", corner_radius=8)
        self.scroll.pack(fill="both", expand=True, padx=12, pady=(6,12))

        # UI上の task row を追跡する辞書（id(task) -> UI情報）
        self.ui_rows = {}

        # 既存タスクを表示
        for t in self.tasks:
            self._create_task_row(t)

        self.update_status()

    def update_status(self):
        """ステータス表示とXPバーを更新"""
        req = self.player.required_xp()
        self.status_label.configure(text=f"レベル: {self.player.level}   XP: {self.player.xp}/{req}")
        prog = min(1.0, self.player.xp / req if req > 0 else 0)
        self.xp_bar.set(prog)

    def add_task(self):
        """新しいタスクを追加して保存"""
        text = self.entry.get().strip()
        if not text:
            return
        diff = self.diff_menu.get()
        task = Task(text=text, difficulty=diff)
        self.tasks.append(task)
        self._create_task_row(task)
        self.entry.delete(0, "end")
        storage.save_data(self.player, self.tasks)

    def _create_task_row(self, task: Task):
        """タスク一行のUIを生成"""
        row = ctk.CTkFrame(self.scroll, fg_color="transparent")
        row.pack(fill="x", pady=6, padx=6)

        var = tk.BooleanVar(value=task.completed)

        # 基本表示テキスト（完了時はチェックマークを付ける方針）
        base_text = f"[{task.difficulty}] {task.text}"
        def update_checkbox_text():
            text = base_text + ("  ✅" if task.completed else "")
            checkbox.configure(text=text)

        checkbox = ctk.CTkCheckBox(row, text=base_text, variable=var)
        checkbox.pack(side="left", fill="x", expand=True, padx=(6,4), pady=6)

        # 初期表示を更新（既に完了ならチェックマークを表示）
        update_checkbox_text()

        def on_toggle():
            if var.get():
                task.completed = True
                if not task.awarded:
                    xp = logic.xp_for_task(task)
                    self.player.add_xp(xp)
                    task.awarded = True
            else:
                task.completed = False
                # XPは戻さない（仕様）
            update_checkbox_text()
            self.update_status()
            storage.save_data(self.player, self.tasks)

        checkbox.configure(command=on_toggle)

        del_btn = ctk.CTkButton(row, text="削除", width=72, command=lambda t=task: self.delete_task(t))
        del_btn.pack(side="right", padx=(4,6), pady=6)

        # UI追跡用に保存（keyはid(task)）
        self.ui_rows[id(task)] = {"frame": row, "var": var, "checkbox": checkbox}

    def delete_task(self, task: Task):
        """タスク削除処理"""
        try:
            info = self.ui_rows.pop(id(task), None)
            if info:
                info["frame"].destroy()
            self.tasks.remove(task)
            storage.save_data(self.player, self.tasks)
        except ValueError:
            pass
