# python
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
    return datetime.now().strftime("%Y-%m-%d %H:%M")


class ToDoGamifyApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("ゲーミフィケーション ToDo")
        self.geometry("700x500")
        self.resizable(False, False)

        # データのロード（player, tasks, history を受け取る）
        self.player, self.tasks, self.history = storage.load_data()

        # 既存データに欠損属性があれば補完する（安全なマイグレーション）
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
                # 新規追加: hidden フラグを補完（既存データ互換のため）
                if not hasattr(t, "hidden"):
                    t.hidden = False
                    migrated = True
                if not hasattr(t, "deleted"):
                    t.deleted = getattr(t, "deleted", False)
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

        # コントロール（履歴表示・リセット・論理リセット）
        ctrl = ctk.CTkFrame(self, corner_radius=8)
        ctrl.pack(fill="x", padx=12, pady=(6, 6))
        hist_btn = ctk.CTkButton(ctrl, text="履歴表示", width=100, command=self.show_history)
        hist_btn.pack(side="left", padx=(12,6), pady=8)
        reset_btn = ctk.CTkButton(ctrl, text="全データリセット", width=140, fg_color="#d9534f",
                                  hover_color="#c9302c", command=self.reset_all)
        reset_btn.pack(side="left", padx=(6,12), pady=8)

        # 新規: 論理リセットボタン（物理削除は行わず表示を初期化する）
        logical_reset_btn = ctk.CTkButton(ctrl, text="論理リセット", width=140,
                                          fg_color="#f0ad4e", hover_color="#ec971f",
                                          command=self.logical_reset)
        logical_reset_btn.pack(side="left", padx=(6,12), pady=8)

        # タスクリスト（未完了かつ表示フラグが立っていないもののみ表示）
        self.scroll = ctk.CTkScrollableFrame(self, label_text="タスク", corner_radius=8)
        self.scroll.pack(fill="both", expand=True, padx=12, pady=(6,12))

        # UI 上の行を追跡（id(task) -> UI 情報）
        self.ui_rows = {}

        # 既存の未完了タスクを表示（deleted または hidden のものは非表示）
        for t in list(self.tasks):
            if not self._is_visible_task(t):
                continue
            self._create_task_row(t)

        self.update_status()

    def _is_visible_task(self, task: Task) -> bool:
        """表示対象か判定: deleted または hidden が立っているものは表示しない"""
        return not getattr(task, "deleted", False) and not getattr(task, "hidden", False)

    def update_status(self):
        req = self.player.required_xp()
        self.status_label.configure(text=f"レベル: {self.player.level}   XP: {self.player.xp}/{req}")
        prog = min(1.0, self.player.xp / req if req > 0 else 0)
        self.xp_bar.set(prog)

    def add_task(self):
        text = self.entry.get().strip()
        if not text:
            return
        diff = self.diff_menu.get()
        task = Task(text=text, difficulty=diff)
        task.created_at = _now_str()
        task.completed_at = None
        task.awarded = False
        # 新規タスクは表示される状態で追加
        task.deleted = False
        task.hidden = False
        self.tasks.append(task)
        self._create_task_row(task)
        self.entry.delete(0, "end")
        storage.save_data(self.player, self.tasks, self.history)

    def _create_task_row(self, task: Task):
        row = ctk.CTkFrame(self.scroll, fg_color="transparent")
        row.pack(fill="x", pady=6, padx=6)

        text_label = ctk.CTkLabel(row, text=f"[{task.difficulty}] {task.text}", anchor="w")
        text_label.pack(side="left", fill="x", expand=True, padx=(6,4), pady=6)

        created = getattr(task, "created_at", None)
        times_label = ctk.CTkLabel(row, text=f"追加: {created}", width=240, anchor="w",
                                   font=ctk.CTkFont(size=10))
        times_label.pack(side="right", padx=(4,6), pady=6)

        def on_complete():
            if not getattr(task, "completed_at", None):
                task.completed_at = _now_str()
            if not getattr(task, "awarded", False):
                xp = logic.xp_for_task(task)
                self.player.add_xp(xp)
                task.awarded = True
            # 完了扱い: history に追加し、tasks から削除（物理削除ではない）
            self.history.append(task)
            try:
                self.tasks.remove(task)
            except ValueError:
                pass
            info = self.ui_rows.pop(id(task), None)
            if info:
                info["frame"].destroy()
            storage.save_data(self.player, self.tasks, self.history)
            self.update_status()

        complete_btn = ctk.CTkButton(row, text="完了", width=80, fg_color="#5cb85c",
                                     hover_color="#4cae4c", command=on_complete)
        complete_btn.pack(side="right", padx=(4,6), pady=6)

        def on_delete():
            # 既存のソフト削除（誤操作保護）
            task.deleted = True
            info = self.ui_rows.pop(id(task), None)
            if info:
                info["frame"].destroy()
            storage.save_data(self.player, self.tasks, self.history)

        del_btn = ctk.CTkButton(row, text="削除", width=72, command=on_delete)
        del_btn.pack(side="right", padx=(4,6), pady=6)

        self.ui_rows[id(task)] = {"frame": row, "label": text_label, "times": times_label}

    def show_history(self):
        hist_win = ctk.CTkToplevel(self)
        hist_win.title("完了タスク履歴")
        hist_win.geometry("600x400")

        st = scrolledtext.ScrolledText(hist_win, wrap="word")
        st.pack(fill="both", expand=True, padx=8, pady=8)

        lines = []
        for t in self.history:
            # hidden/deleted を考慮して表示制御（論理リセット済のものは表示されない）
            if getattr(t, "deleted", False) or getattr(t, "hidden", False):
                continue
            created = getattr(t, "created_at", "----")
            completed = getattr(t, "completed_at", "----")
            lines.append(f"[{t.difficulty}] {t.text}\n  追加: {created}  完了: {completed}\n")

        if not lines:
            st.insert("end", "完了済みタスクはありません。")
        else:
            st.insert("end", "\n".join(lines))

        st.configure(state="disabled")

    def logical_reset(self):
        """論理リセット: データは保持したままUI上に表示される内容を初期化する"""
        ok = mb.askyesno("確認", "論理リセットを実行しますか？\n（データは保持され、表示のみ初期化されます）")
        if not ok:
            return

        # UI上の行を破棄（ユーザーから見える項目のみ）
        for info in list(self.ui_rows.values()):
            info["frame"].destroy()
        self.ui_rows.clear()

        # 表示用フラグを立ててユーザーから見えないようにする（データは保持）
        for t in self.tasks:
            t.hidden = True
        for t in self.history:
            t.hidden = True

        # プレイヤー表示上は初期化（実データは上書きしてよい：アプリ上の進行状態リセット）
        if hasattr(self.player, "level"):
            self.player.level = 1
        if hasattr(self.player, "xp"):
            self.player.xp = 0

        storage.save_data(self.player, self.tasks, self.history)
        self.update_status()
        mb.showinfo("完了", "論理リセットを実行しました。\n（データは保持されています）")

    def reset_all(self):
        ok1 = mb.askyesno("確認", "全データ（プレイヤー、タスク、履歴）を削除します。続行しますか？")
        if not ok1:
            return
        ok2 = mb.askyesno("最終確認", "本当に全てのデータを削除してもよいですか？（この操作は取り消せません）")
        if not ok2:
            return

        for info in list(self.ui_rows.values()):
            info["frame"].destroy()
        self.ui_rows.clear()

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
        task.deleted = True
        info = self.ui_rows.pop(id(task), None)
        if info:
            info["frame"].destroy()
        storage.save_data(self.player, self.tasks, self.history)
