import tkinter as tk
from tkinter import messagebox
import json
import os
import random
import psutil

SAVE_FILE = "oriental_runner_save.json"

# 십이간지 스킨: 해금 없이 전부 사용 가능
ANIMALS = [
    {"name": "쥐", "emoji": "🐭", "body": "#d7c2a3", "accent": "#2f6f73"},
    {"name": "소", "emoji": "🐂", "body": "#c7b299", "accent": "#7a2e1f"},
    {"name": "호랑이", "emoji": "🐯", "body": "#d9a85f", "accent": "#234f8a"},
    {"name": "토끼", "emoji": "🐇", "body": "#ddd4c8", "accent": "#8a3d6b"},
    {"name": "용", "emoji": "🐉", "body": "#7ba36f", "accent": "#d07a1f"},
    {"name": "뱀", "emoji": "🐍", "body": "#8fa36b", "accent": "#4d5ea8"},
    {"name": "말", "emoji": "🐎", "body": "#a87855", "accent": "#2f7b63"},
    {"name": "양", "emoji": "🐏", "body": "#d7d0c2", "accent": "#b54a3a"},
    {"name": "원숭이", "emoji": "🐒", "body": "#9c6b45", "accent": "#5a4fb0"},
    {"name": "닭", "emoji": "🐓", "body": "#d28b4a", "accent": "#2c7c8a"},
    {"name": "개", "emoji": "🐕", "body": "#c49a6c", "accent": "#a33131"},
    {"name": "돼지", "emoji": "🐖", "body": "#d5a6a6", "accent": "#6b58b5"},
]


def default_save():
    return {
        "high_score": 0,
        "last_score": 0,
        "coins": 0,
        "pet_x": 120,
        "pet_y": 120,
        "selected_animal": "쥐",
    }


def load_save():
    if not os.path.exists(SAVE_FILE):
        data = default_save()
        save_data(data)
        return data

    try:
        with open(SAVE_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
    except Exception:
        data = default_save()
        save_data(data)
        return data

    base = default_save()
    for k, v in base.items():
        if k not in data:
            data[k] = v
    return data


def save_data(data):
    with open(SAVE_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def get_animal_by_name(name):
    for animal in ANIMALS:
        if animal["name"] == name:
            return animal
    return ANIMALS[0]


class DesktopPet:
    def __init__(self, root):
        self.root = root
        self.data = load_save()

        self.root.title("십이간지 러너")
        self.root.geometry(f"190x190+{self.data['pet_x']}+{self.data['pet_y']}")
        self.root.overrideredirect(True)
        self.root.attributes("-topmost", True)
        self.root.configure(bg="#efe2c7")

        self.drag_dx = 0
        self.drag_dy = 0
        self.anim_toggle = False
        self.info_window = None

        self.main = tk.Frame(root, bg="#efe2c7", bd=0, highlightthickness=0)
        self.main.pack(fill="both", expand=True)

        animal = get_animal_by_name(self.data["selected_animal"])

        self.char_button = tk.Button(
            self.main,
            text=animal["emoji"],
            command=self.toggle_info_window,
            font=("Arial", 68),
            bg="#efe2c7",
            activebackground="#efe2c7",
            relief="flat",
            bd=0,
            highlightthickness=0
        )
        self.char_button.pack(expand=True)

        self.char_button.bind("<ButtonPress-1>", self.start_drag)
        self.char_button.bind("<B1-Motion>", self.drag_move)

        self.animate()

    def start_drag(self, event):
        self.drag_dx = event.x_root - self.root.winfo_x()
        self.drag_dy = event.y_root - self.root.winfo_y()

    def drag_move(self, event):
        x = event.x_root - self.drag_dx
        y = event.y_root - self.drag_dy
        self.root.geometry(f"+{x}+{y}")
        self.data["pet_x"] = x
        self.data["pet_y"] = y
        save_data(self.data)

    def animate(self):
        self.anim_toggle = not self.anim_toggle
        size = 68 if self.anim_toggle else 72
        self.char_button.config(font=("Arial", size))
        self.root.after(350, self.animate)

    def refresh_character(self):
        animal = get_animal_by_name(self.data["selected_animal"])
        self.char_button.config(text=animal["emoji"])
        if self.info_window and self.info_window.winfo_exists():
            self.update_info_labels()

    def toggle_info_window(self):
        if self.info_window and self.info_window.winfo_exists():
            self.info_window.destroy()
            self.info_window = None
        else:
            self.open_info_window()

    def open_info_window(self):
        self.info_window = tk.Toplevel(self.root)
        self.info_window.title("정보창")
        self.info_window.geometry("360x540")
        self.info_window.resizable(False, False)
        self.info_window.attributes("-topmost", True)
        self.info_window.configure(bg="#f3e8cf")

        self.info_char_label = tk.Label(
            self.info_window,
            text="",
            bg="#f3e8cf",
            font=("Arial", 42)
        )
        self.info_char_label.pack(pady=(18, 6))

        self.info_name_label = tk.Label(
            self.info_window,
            text="",
            bg="#f3e8cf",
            fg="#5b3924",
            font=("Malgun Gothic", 13, "bold")
        )
        self.info_name_label.pack()

        stats_box = tk.Frame(self.info_window, bg="#fbf6ee", bd=2, relief="groove")
        stats_box.pack(padx=16, pady=14, fill="x")

        self.cpu_label = tk.Label(stats_box, text="", anchor="w", bg="#fbf6ee", font=("Consolas", 11))
        self.cpu_label.pack(fill="x", padx=10, pady=(10, 4))

        self.mem_label = tk.Label(stats_box, text="", anchor="w", bg="#fbf6ee", font=("Consolas", 11))
        self.mem_label.pack(fill="x", padx=10, pady=4)

        self.battery_label = tk.Label(stats_box, text="", anchor="w", bg="#fbf6ee", font=("Consolas", 11))
        self.battery_label.pack(fill="x", padx=10, pady=4)

        self.score_label = tk.Label(stats_box, text="", anchor="w", bg="#fbf6ee", font=("Consolas", 11))
        self.score_label.pack(fill="x", padx=10, pady=4)

        self.high_score_label = tk.Label(stats_box, text="", anchor="w", bg="#fbf6ee", font=("Consolas", 11))
        self.high_score_label.pack(fill="x", padx=10, pady=(4, 10))

        button_frame = tk.Frame(self.info_window, bg="#f3e8cf")
        button_frame.pack(pady=18)

        tk.Button(
            button_frame,
            text="게임 시작",
            command=self.open_runner,
            width=13,
            height=2,
            bg="#c89f65",
            font=("Malgun Gothic", 10, "bold")
        ).grid(row=0, column=0, padx=8, pady=8)

        tk.Button(
            button_frame,
            text="스킨 변경",
            command=self.open_skin_selector,
            width=13,
            height=2,
            bg="#d9b77a",
            font=("Malgun Gothic", 10, "bold")
        ).grid(row=0, column=1, padx=8, pady=8)

        tk.Button(
            button_frame,
            text="닫기",
            command=self.info_window.destroy,
            width=28,
            height=2,
            bg="#b55a3c",
            fg="white",
            font=("Malgun Gothic", 10, "bold")
        ).grid(row=1, column=0, columnspan=2, padx=8, pady=8)

        self.update_info_labels()

    def update_info_labels(self):
        if not self.info_window or not self.info_window.winfo_exists():
            return

        cpu = psutil.cpu_percent(interval=None)
        mem = psutil.virtual_memory().percent
        battery = psutil.sensors_battery()

        if battery:
            battery_text = f"{battery.percent:.0f}%"
            if battery.power_plugged:
                battery_text += " (충전중)"
        else:
            battery_text = "N/A"

        animal = get_animal_by_name(self.data["selected_animal"])

        self.info_char_label.config(text=animal["emoji"])
        self.info_name_label.config(text=f"{animal['name']} 스킨")

        self.cpu_label.config(text=f"CPU        : {cpu:>5.1f}%")
        self.mem_label.config(text=f"Memory     : {mem:>5.1f}%")
        self.battery_label.config(text=f"Battery    : {battery_text}")
        self.score_label.config(text=f"Score      : {self.data['last_score']}")
        self.high_score_label.config(text=f"High Score : {self.data['high_score']}")

        self.info_window.after(1000, self.update_info_labels)

    def open_skin_selector(self):
        win = tk.Toplevel(self.root)
        win.title("스킨 변경")
        win.geometry("440x560")
        win.resizable(False, False)
        win.attributes("-topmost", True)
        win.configure(bg="#f7efe1")

        tk.Label(
            win,
            text="십이간지 스킨 선택",
            bg="#f7efe1",
            fg="#5b3924",
            font=("Malgun Gothic", 12, "bold")
        ).pack(pady=10)

        outer = tk.Frame(win, bg="#f7efe1")
        outer.pack(fill="both", expand=True, padx=10, pady=10)

        canvas = tk.Canvas(outer, bg="#f7efe1", highlightthickness=0)
        scrollbar = tk.Scrollbar(outer, orient="vertical", command=canvas.yview)
        scroll_frame = tk.Frame(canvas, bg="#f7efe1")

        scroll_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )

        canvas.create_window((0, 0), window=scroll_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)

        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        for i, animal in enumerate(ANIMALS):
            def choose(a=animal["name"]):
                self.data["selected_animal"] = a
                save_data(self.data)
                self.refresh_character()
                messagebox.showinfo("스킨 변경", f"{a} 스킨으로 변경되었습니다.")
                win.destroy()

            btn = tk.Button(
                scroll_frame,
                text=f"{animal['emoji']}\n{animal['name']}",
                width=14,
                height=3,
                bg="#fbf6ee",
                command=choose,
                font=("Malgun Gothic", 10, "bold")
            )
            btn.grid(row=i // 2, column=i % 2, padx=10, pady=8)

    def open_runner(self):
        RunnerGame(self.root, self)

    def reward(self, score):
        coin_gain = score // 3
        self.data["coins"] += coin_gain
        self.data["last_score"] = score

        if score > self.data["high_score"]:
            self.data["high_score"] = score

        save_data(self.data)
        self.refresh_character()

        msg = f"점수: {score}\n획득 코인: {coin_gain}"
        messagebox.showinfo("게임 결과", msg)


class RunnerGame:
    def __init__(self, parent, app):
        self.app = app
        self.win = tk.Toplevel(parent)
        self.win.title("십이간지 러너")
        self.win.geometry("1080x560")
        self.win.resizable(False, False)
        self.win.attributes("-topmost", True)
        self.win.configure(bg="#ead8b6")

        self.canvas = tk.Canvas(
            self.win,
            width=1080,
            height=470,
            bg="#ead8b6",
            highlightthickness=0
        )
        self.canvas.pack()

        info = tk.Frame(self.win, bg="#8b2e1f")
        info.pack(fill="x")

        self.score_label = tk.Label(
            info,
            text="점수: 0",
            bg="#8b2e1f",
            fg="#f8e7b9",
            font=("Malgun Gothic", 11, "bold")
        )
        self.score_label.pack(side="left", padx=10, pady=8)

        self.help_label = tk.Label(
            info,
            text="스페이스바: 점프 / R: 재시작 / ESC: 종료",
            bg="#8b2e1f",
            fg="#f8e7b9",
            font=("Malgun Gothic", 10)
        )
        self.help_label.pack(side="right", padx=10)

        self.width = 1080
        self.height = 470
        self.ground_y = 380

        self.player_x = 170
        self.player_y = self.ground_y - 54
        self.vy = 0
        self.gravity = 1.2
        self.jump_power = -20
        self.on_ground = True

        self.score = 0
        self.speed = 9
        self.running = True
        self.frame = 0
        self.obstacles = []
        self.run_toggle = False

        self.animal = get_animal_by_name(self.app.data["selected_animal"])

        self.draw_background()
        self.create_player()
        self.win.bind("<space>", self.jump)
        self.win.bind("<Key-r>", self.restart_game)
        self.win.bind("<Key-R>", self.restart_game)
        self.win.bind("<Escape>", lambda e: self.win.destroy())
        self.win.focus_set()

        self.loop()

    def draw_background(self):
        self.canvas.create_rectangle(0, 0, self.width, self.height, fill="#ead8b6", outline="")
        self.canvas.create_oval(850, 45, 950, 145, fill="#d98d3a", outline="")
        self.canvas.create_oval(870, 65, 930, 125, fill="#f1bf5a", outline="")

        self.canvas.create_polygon(0, 290, 180, 120, 350, 290, fill="#8f6b49", outline="")
        self.canvas.create_polygon(240, 290, 470, 140, 680, 290, fill="#79573b", outline="")
        self.canvas.create_polygon(560, 290, 790, 100, 980, 290, fill="#66452d", outline="")
        self.canvas.create_polygon(820, 290, 950, 170, 1080, 290, fill="#7a5a40", outline="")

        for x, y in [(110, 72), (340, 100), (620, 66)]:
            self.canvas.create_oval(x, y, x + 52, y + 26, fill="#f8f1df", outline="")
            self.canvas.create_oval(x + 26, y - 12, x + 84, y + 20, fill="#f8f1df", outline="")
            self.canvas.create_oval(x + 58, y, x + 110, y + 25, fill="#f8f1df", outline="")

        self.canvas.create_rectangle(0, self.ground_y, self.width, self.height, fill="#9a3d2a", outline="")
        self.canvas.create_line(0, self.ground_y, self.width, self.ground_y, fill="#5b2418", width=3)

        for i in range(0, self.width, 72):
            self.canvas.create_line(i, self.ground_y + 35, i + 36, self.ground_y + 10, fill="#d2b278", width=2)
            self.canvas.create_line(i + 36, self.ground_y + 10, i + 72, self.ground_y + 35, fill="#d2b278", width=2)

    def create_player(self):
        accent = self.animal["accent"]
        body = self.animal["body"]

        self.halo = self.canvas.create_oval(
            self.player_x - 34, self.player_y - 42,
            self.player_x + 26, self.player_y + 18,
            outline=accent, width=4
        )

        self.player_shadow = self.canvas.create_oval(
            self.player_x - 30, self.ground_y + 10,
            self.player_x + 30, self.ground_y + 18,
            fill="#b59a6a", outline=""
        )

        self.player_body = self.canvas.create_polygon(
            self.player_x - 28, self.player_y + 8,
            self.player_x - 8, self.player_y - 8,
            self.player_x + 16, self.player_y + 2,
            self.player_x + 10, self.player_y + 26,
            self.player_x - 16, self.player_y + 26,
            fill=body, outline="#3d2b1f", width=2
        )

        self.player_head = self.canvas.create_text(
            self.player_x - 2,
            self.player_y - 20,
            text=self.animal["emoji"],
            font=("Arial", 28)
        )

        self.weapon = self.canvas.create_line(
            self.player_x + 8, self.player_y - 4,
            self.player_x + 34, self.player_y - 26,
            fill=accent, width=4
        )

        self.sleeve = self.canvas.create_line(
            self.player_x - 6, self.player_y + 2,
            self.player_x + 10, self.player_y - 8,
            fill=accent, width=5
        )

        self.player_leg1 = self.canvas.create_line(
            self.player_x - 10, self.player_y + 24,
            self.player_x - 20, self.player_y + 40,
            fill="#3d2b1f", width=3
        )
        self.player_leg2 = self.canvas.create_line(
            self.player_x + 4, self.player_y + 24,
            self.player_x + 16, self.player_y + 36,
            fill="#3d2b1f", width=3
        )

    def update_player_pose(self):
        accent = self.animal["accent"]

        self.run_toggle = not self.run_toggle

        self.canvas.coords(
            self.halo,
            self.player_x - 34, self.player_y - 42,
            self.player_x + 26, self.player_y + 18
        )
        self.canvas.coords(self.player_head, self.player_x - 2, self.player_y - 20)

        self.canvas.coords(
            self.player_body,
            self.player_x - 28, self.player_y + 8,
            self.player_x - 8, self.player_y - 8,
            self.player_x + 16, self.player_y + 2,
            self.player_x + 10, self.player_y + 26,
            self.player_x - 16, self.player_y + 26
        )

        self.canvas.coords(
            self.weapon,
            self.player_x + 8, self.player_y - 4,
            self.player_x + 34, self.player_y - 26
        )
        self.canvas.itemconfig(self.weapon, fill=accent)

        self.canvas.coords(
            self.sleeve,
            self.player_x - 6, self.player_y + 2,
            self.player_x + 10, self.player_y - 8
        )

        if self.on_ground:
            if self.run_toggle:
                self.canvas.coords(
                    self.player_leg1,
                    self.player_x - 10, self.player_y + 24,
                    self.player_x - 24, self.player_y + 40
                )
                self.canvas.coords(
                    self.player_leg2,
                    self.player_x + 4, self.player_y + 24,
                    self.player_x + 12, self.player_y + 34
                )
            else:
                self.canvas.coords(
                    self.player_leg1,
                    self.player_x - 10, self.player_y + 24,
                    self.player_x - 14, self.player_y + 34
                )
                self.canvas.coords(
                    self.player_leg2,
                    self.player_x + 4, self.player_y + 24,
                    self.player_x + 20, self.player_y + 40
                )
        else:
            self.canvas.coords(
                self.player_leg1,
                self.player_x - 10, self.player_y + 24,
                self.player_x - 20, self.player_y + 30
            )
            self.canvas.coords(
                self.player_leg2,
                self.player_x + 4, self.player_y + 24,
                self.player_x + 16, self.player_y + 30
            )

        shadow_w = 20 if not self.on_ground else 30
        self.canvas.coords(
            self.player_shadow,
            self.player_x - shadow_w, self.ground_y + 10,
            self.player_x + shadow_w, self.ground_y + 18
        )

    def jump(self, event=None):
        if self.on_ground and self.running:
            self.vy = self.jump_power
            self.on_ground = False

    def restart_game(self, event=None):
        if self.running:
            return
        self.win.destroy()
        RunnerGame(self.app.root, self.app)

    def spawn_obstacle(self):
        kind = random.choice(["ground_rock", "ground_banner", "sky_bird", "sky_cloud"])
        x = self.width + 40

        if kind == "ground_rock":
            width = 42
            height = 44
            oid = self.canvas.create_rectangle(
                x, self.ground_y - height, x + width, self.ground_y,
                fill="#5c4033", outline=""
            )
            y_top = self.ground_y - height

        elif kind == "ground_banner":
            width = 24
            height = 74
            oid = self.canvas.create_polygon(
                x, self.ground_y,
                x + width, self.ground_y,
                x + width - 4, self.ground_y - height + 18,
                x + width // 2, self.ground_y - height,
                x + 4, self.ground_y - height + 18,
                fill="#7f1f1f", outline=""
            )
            y_top = self.ground_y - height

        elif kind == "sky_bird":
            width = 56
            height = 28
            y_top = self.ground_y - 150
            oid = self.canvas.create_text(
                x + width // 2, y_top + 10,
                text="🦅",
                font=("Arial", 24)
            )

        else:
            width = 68
            height = 30
            y_top = self.ground_y - 165
            oid = self.canvas.create_text(
                x + width // 2, y_top + 10,
                text="☁️",
                font=("Arial", 24)
            )

        self.obstacles.append({
            "id": oid,
            "x": x,
            "w": width,
            "h": height,
            "kind": kind,
            "y_top": y_top
        })

    def move_player(self):
        self.vy += self.gravity
        self.player_y += self.vy

        if self.player_y >= self.ground_y - 54:
            self.player_y = self.ground_y - 54
            self.vy = 0
            self.on_ground = True

        self.update_player_pose()

    def move_obstacles(self):
        remain = []

        for obs in self.obstacles:
            obs["x"] -= self.speed

            if obs["kind"] == "ground_rock":
                self.canvas.coords(
                    obs["id"],
                    obs["x"], self.ground_y - obs["h"],
                    obs["x"] + obs["w"], self.ground_y
                )

            elif obs["kind"] == "ground_banner":
                self.canvas.coords(
                    obs["id"],
                    obs["x"], self.ground_y,
                    obs["x"] + obs["w"], self.ground_y,
                    obs["x"] + obs["w"] - 4, self.ground_y - obs["h"] + 18,
                    obs["x"] + obs["w"] // 2, self.ground_y - obs["h"],
                    obs["x"] + 4, self.ground_y - obs["h"] + 18,
                )

            else:
                self.canvas.coords(
                    obs["id"],
                    obs["x"] + obs["w"] // 2,
                    obs["y_top"] + 12
                )

            if self.check_collision(obs):
                self.game_over()
                return

            if obs["x"] + obs["w"] < 0:
                self.canvas.delete(obs["id"])
                self.score += 1
            else:
                remain.append(obs)

        self.obstacles = remain

    def check_collision(self, obs):
        player_left = self.player_x - 30
        player_right = self.player_x + 18
        player_top = self.player_y - 40
        player_bottom = self.player_y + 40

        obs_left = obs["x"]
        obs_right = obs["x"] + obs["w"]
        obs_top = obs["y_top"]
        obs_bottom = obs["y_top"] + obs["h"]

        overlap_x = (player_right > obs_left) and (player_left < obs_right)
        overlap_y = (player_bottom > obs_top) and (player_top < obs_bottom)

        return overlap_x and overlap_y

    def game_over(self):
        if not self.running:
            return

        self.running = False
        self.canvas.create_text(
            self.width // 2, 150,
            text="GAME OVER",
            font=("Arial", 34, "bold"),
            fill="#7a1818"
        )
        self.canvas.create_text(
            self.width // 2, 195,
            text=f"최종 점수: {self.score}",
            font=("Malgun Gothic", 18, "bold"),
            fill="#3d2b1f"
        )
        self.canvas.create_text(
            self.width // 2, 230,
            text="R 키로 재시작",
            font=("Malgun Gothic", 12),
            fill="#3d2b1f"
        )
        self.app.reward(self.score)

    def loop(self):
        if not self.running:
            return

        self.frame += 1
        self.move_player()

        self.speed = 9 + (self.score // 8)

        spawn_gap = max(28, 74 - (self.score // 3))
        if self.frame % spawn_gap == 0:
            self.spawn_obstacle()

        self.move_obstacles()
        self.score_label.config(text=f"점수: {self.score}   속도: {self.speed}")

        self.win.after(30, self.loop)


if __name__ == "__main__":
    root = tk.Tk()
    app = DesktopPet(root)
    root.mainloop()
