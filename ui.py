# python
import customtkinter as ctk
import tkinter as tk
import tkinter.messagebox as mb
from tkinter import scrolledtext
from datetime import datetime
from models import Task, Player
import storage
import logic

ctk.set_appearance_mode("System")
ctk.set_default_color_theme("blue")


def _now_str():
    """現在時刻を 'YYYY-MM-DD HH:MM' 形式で返す"""
    return datetime.now().strftime("%Y-%m-%d %H:%M")


class ToDoGamifyApp(ctk.CTk):
    """メインのUIクラス（customtkinterベース）"""
    def __init__(self):
        super().__init__()
        self.title("ゲーミフィケーション ToDo")
        self.geometry("700x500")
        self.resizable(False, False)

        # データのロード
        self.player, self.tasks = storage.load_data()

        # 既存データに created_at / completed_at を付与するマイグレーション
        migrated = False
        for t in self.tasks:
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
            storage.save_data(self.player, self.tasks)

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

        # コントロールフレーム（履歴表示・リセット）
        ctrl = ctk.CTkFrame(self, corner_radius=8)
        ctrl.pack(fill="x", padx=12, pady=(6, 6))
        hist_btn = ctk.CTkButton(ctrl, text="履歴表示", width=100, command=self.show_history)
        hist_btn.pack(side="left", padx=(12,6), pady=8)
        reset_btn = ctk.CTkButton(ctrl, text="全データリセット", width=140, fg_color="#d9534f",
                                  hover_color="#c9302c", command=self.reset_all)
        reset_btn.pack(side="left", padx=(6,12), pady=8)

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
        """新しいタスクを追加して保存（created_at を設定）"""
        text = self.entry.get().strip()
        if not text:
            return
        diff = self.diff_menu.get()
        task = Task(text=text, difficulty=diff)
        # 追加日時を設定
        task.created_at = _now_str()
        task.completed_at = None
        task.awarded = getattr(task, "awarded", False)
        self.tasks.append(task)
        self._create_task_row(task)
        self.entry.delete(0, "end")
        storage.save_data(self.player, self.tasks)

    def _create_task_row(self, task: Task):
        """タスク一行のUIを生成し、日時表示・完了時刻の管理を行う"""
        row = ctk.CTkFrame(self.scroll, fg_color="transparent")
        row.pack(fill="x", pady=6, padx=6)

        # 現在の完了状態に基づく BooleanVar を作成
        var = tk.BooleanVar(value=getattr(task, "completed", False))

        # 基本表示テキスト（完了時はチェックマークを付ける）
        base_text = f"[{task.difficulty}] {task.text}"
        def update_checkbox_text():
            text = base_text + ("  ✅" if getattr(task, "completed", False) else "")
            checkbox.configure(text=text)

        checkbox = ctk.CTkCheckBox(row, text=base_text, variable=var)
        checkbox.pack(side="left", fill="x", expand=True, padx=(6,4), pady=6)

        # 日時ラベル（追加日時 / 完了日時）
        created = getattr(task, "created_at", None)
        completed = getattr(task, "completed_at", None)
        times_text = f"追加: {created}" + (f"  完了: {completed}" if completed else "")
        times_label = ctk.CTkLabel(row, text=times_text, width=240, anchor="w",
                                   font=ctk.CTkFont(size=10))
        times_label.pack(side="right", padx=(4,6), pady=6)

        # 初期表示を更新（既に完了ならチェックマークを表示）
        update_checkbox_text()

        def on_toggle():
            """チェック操作で完了日時を設定／解除し、XP付与と保存を行う"""
            if var.get():
                task.completed = True
                if not getattr(task, "completed_at", None):
                    task.completed_at = _now_str()
                if not getattr(task, "awarded", False):
                    xp = logic.xp_for_task(task)
                    # Player.add_xp を必ず持つ前提で呼び出す
                    self.player.add_xp(xp)
                    task.awarded = True
            else:
                task.completed = False
                task.completed_at = None
                # XP は戻さない（仕様）

            update_checkbox_text()
            created = getattr(task, "created_at", None)
            completed = getattr(task, "completed_at", None)
            times_label.configure(text=f"追加: {created}" + (f"  完了: {completed}" if completed else ""))
            self.update_status()
            storage.save_data(self.player, self.tasks)

        checkbox.configure(command=on_toggle)

        del_btn = ctk.CTkButton(row, text="削除", width=72, command=lambda t=task: self.delete_task(t))
        del_btn.pack(side="right", padx=(4,6), pady=6)

        # UI追跡用に保存（keyはid(task)）
        self.ui_rows[id(task)] = {"frame": row, "var": var, "checkbox": checkbox}

    def show_history(self):
        """完了済みタスクの履歴をスクロール可能に表示する"""
        hist_win = ctk.CTkToplevel(self)
        hist_win.title("完了タスク履歴")
        hist_win.geometry("600x400")

        # tkinter の scrolledtext を使ってスクロール可能に表示
        st = scrolledtext.ScrolledText(hist_win, wrap="word")
        st.pack(fill="both", expand=True, padx=8, pady=8)

        lines = []
        for t in self.tasks:
            if getattr(t, "completed", False):
                created = getattr(t, "created_at", "----")
                completed = getattr(t, "completed_at", "----")
                lines.append(f"[{t.difficulty}] {t.text}\n  追加: {created}  完了: {completed}\n")

        if not lines:
            st.insert("end", "完了済みタスクはありません。")
        else:
            st.insert("end", "\n".join(lines))

        st.configure(state="disabled")

    def reset_all(self):
        """全データ（プレイヤー・タスク・履歴）をリセットする（二重確認）"""
        ok1 = mb.askyesno("確認", "全データ（プレイヤー、タスク、履歴）を削除します。続行しますか？")
        if not ok1:
            return
        ok2 = mb.askyesno("最終確認", "本当に全てのデータを削除してもよいですか？（この操作は取り消せません）")
        if not ok2:
            return

        # UI 上の行を削除して内部リストをクリア
        for info in list(self.ui_rows.values()):
            info["frame"].destroy()
        self.ui_rows.clear()
        self.tasks.clear()

        # プレイヤーを既定値に戻す（属性がある場合のみ）
        if hasattr(self.player, "level"):
            self.player.level = 1
        if hasattr(self.player, "xp"):
            self.player.xp = 0

        # 永続化してステータス更新
        storage.save_data(self.player, self.tasks)
        self.update_status()
        mb.showinfo("完了", "全データを初期化しました。")

    def delete_task(self, task: Task):
        """タスク削除処理"""
        info = self.ui_rows.pop(id(task), None)
        if info:
            info["frame"].destroy()
        try:
            self.tasks.remove(task)
            storage.save_data(self.player, self.tasks)
        except ValueError:
            # 既にリストにない場合は無視
            pass
