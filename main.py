# python
import customtkinter as ctk
import tkinter as tk
import tkinter.font as tkfont

ctk.set_appearance_mode("System")
ctk.set_default_color_theme("blue")

class ToDoGamifyApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("ゲーミフィケーション ToDo")
        self.geometry("420x560")
        self.resizable(False, False)

        self.level = 1
        self.xp = 0
        self.tasks = []

        # ヘッダ (レベル・XP表示)
        header = ctk.CTkFrame(self, corner_radius=8)
        header.pack(fill="x", padx=12, pady=(12, 6))
        self.status_label = ctk.CTkLabel(header, text="", anchor="w", font=ctk.CTkFont(size=14, weight="bold"))
        self.status_label.pack(side="left", padx=12, pady=12, expand=True)
        self.xp_bar = ctk.CTkProgressBar(header, width=120)
        self.xp_bar.set(0)
        self.xp_bar.pack(side="right", padx=12, pady=12)

        # 入力エリア
        entry_frame = ctk.CTkFrame(self, corner_radius=8)
        entry_frame.pack(fill="x", padx=12, pady=6)
        self.entry = ctk.CTkEntry(entry_frame, placeholder_text="タスクを入力")
        self.entry.pack(side="left", fill="x", expand=True, padx=(12, 6), pady=12)
        add_btn = ctk.CTkButton(entry_frame, text="追加", width=80, command=self.add_task)
        add_btn.pack(side="right", padx=(6,12), pady=12)

        # タスクリスト（スクロール可能）
        self.scroll = ctk.CTkScrollableFrame(self, label_text="タスク", corner_radius=8)
        self.scroll.pack(fill="both", expand=True, padx=12, pady=(6,12))

        self.update_status()

    def update_status(self):
        self.status_label.configure(text=f"レベル: {self.level}   XP: {self.xp}/100")
        self.xp_bar.set(self.xp / 100)

    def add_xp(self, amount):
        self.xp += amount
        leveled = self.xp // 100
        if leveled > 0:
            self.level += leveled
            self.xp = self.xp % 100
        self.update_status()

    def add_task(self):
        text = self.entry.get().strip()
        if not text:
            return
        row = ctk.CTkFrame(self.scroll, fg_color="transparent")
        row.pack(fill="x", pady=6, padx=6)

        var = tk.BooleanVar(value=False)
        checkbox = ctk.CTkCheckBox(row, text=text, variable=var)
        checkbox.pack(side="left", fill="x", expand=True, padx=(6,4), pady=6)
        # task データ
        task = {"frame": row, "var": var, "checkbox": checkbox, "awarded": False}
        # チェック時の処理（クロージャで task を参照）
        def on_toggle():
            if var.get() and not task["awarded"]:
                task["awarded"] = True
                # XP付与
                self.add_xp(10)
                # 取り消し線（フォントの overstrike を使う）
                f = tkfont.Font(checkbox, checkbox.cget("font"))
                f.configure(overstrike=1)
                checkbox.configure(font=f)
            # チェックを外してもXPは戻さない（重複付与防止）
        checkbox.configure(command=on_toggle)

        del_btn = ctk.CTkButton(row, text="削除", width=72, command=lambda t=task: self.delete_task(t))
        del_btn.pack(side="right", padx=(4,6), pady=6)

        self.tasks.append(task)
        self.entry.delete(0, "end")

    def delete_task(self, task):
        try:
            task["frame"].destroy()
            self.tasks.remove(task)
        except ValueError:
            pass

if __name__ == "__main__":
    app = ToDoGamifyApp()
    app.mainloop()
