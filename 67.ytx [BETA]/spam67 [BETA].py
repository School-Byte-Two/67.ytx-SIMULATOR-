import os
import glob
import threading
import winsound
import tkinter as tk
import random
import math

stop_event = threading.Event()

TRAIL_LENGTH = 18
FRAME_MS = 50
WIN_W = 110
WIN_H = 70
TITLE_H = 22  # Falsk tittelbar høyde

trails = []


def random_color():
    r = random.randint(160, 255)
    g = random.randint(0, 80)
    b = random.randint(0, 100)
    return f"#{r:02x}{g:02x}{b:02x}"


class Trail:
    def __init__(self, sw, sh):
        self.sw = sw
        self.sh = sh
        self.x = random.randint(0, sw - WIN_W)
        self.y = random.randint(30, sh - WIN_H - 60)
        speed = random.uniform(5, 11)
        angle = random.uniform(0, 360)
        self.vx = speed * math.cos(math.radians(angle))
        self.vy = speed * math.sin(math.radians(angle))
        # Hvert spor har en fast farge-familie
        self.base_r = random.randint(160, 255)
        self.base_g = random.randint(0, 80)
        self.base_b = random.randint(0, 100)
        # Haleposisjoner: liste med (x, y, alpha_factor)
        self.trail = []

    def update(self):
        # Legg til nåværende posisjon i halen
        self.trail.insert(0, (self.x, self.y))
        if len(self.trail) > TRAIL_LENGTH:
            self.trail.pop()

        # Flytt
        self.x += self.vx
        self.y += self.vy

        # Bounce
        if self.x < 0:
            self.x = 0
            self.vx = abs(self.vx)
        elif self.x > self.sw - WIN_W:
            self.x = self.sw - WIN_W
            self.vx = -abs(self.vx)

        if self.y < 30:
            self.y = 30
            self.vy = abs(self.vy)
        elif self.y > self.sh - WIN_H - 60:
            self.y = self.sh - WIN_H - 60
            self.vy = -abs(self.vy)

    def draw(self, canvas):
        for i, (tx, ty) in enumerate(self.trail):
            alpha_f = max(0.08, 1.0 - i * (1.0 / TRAIL_LENGTH))
            # Lag farge med alpha simulert mot svart bakgrunn
            r = int(self.base_r * alpha_f)
            g = int(self.base_g * alpha_f)
            b = int(self.base_b * alpha_f)
            body_col = f"#{r:02x}{g:02x}{b:02x}"
            title_r = min(255, r + 40)
            title_col = f"#{title_r:02x}{g:02x}{b:02x}"

            x1, y1 = tx, ty
            x2, y2 = tx + WIN_W, ty + WIN_H

            # Vinduskropp
            canvas.create_rectangle(x1, y1, x2, y2,
                                     fill=body_col, outline="#ffffff",
                                     width=1, tags="trail")
            # Falsk tittelbar
            canvas.create_rectangle(x1, y1, x2, y1 + TITLE_H,
                                     fill=title_col, outline="",
                                     tags="trail")
            # Tittel-tekst
            if i == 0:
                canvas.create_text(tx + WIN_W // 2, ty + TITLE_H // 2,
                                   text="67", fill="white",
                                   font=("Arial", 10, "bold"), tags="trail")
                # Stor 67 i midten
                canvas.create_text(tx + WIN_W // 2, ty + TITLE_H + (WIN_H - TITLE_H) // 2,
                                   text="67", fill="white",
                                   font=("Arial", 22, "bold"), tags="trail")
            else:
                canvas.create_text(tx + WIN_W // 2, ty + TITLE_H // 2,
                                   text="67", fill="white",
                                   font=("Arial", 8), tags="trail")
                canvas.create_text(tx + WIN_W // 2, ty + TITLE_H + (WIN_H - TITLE_H) // 2,
                                   text="67", fill="white",
                                   font=("Arial", int(18 * alpha_f) + 6), tags="trail")


def spam_wav():
    script_dir = os.path.dirname(os.path.abspath(__file__))
    wav_files = glob.glob(os.path.join(script_dir, "*.wav"))
    if not wav_files:
        return
    while not stop_event.is_set():
        for wav_file in wav_files:
            if stop_event.is_set():
                break
            winsound.PlaySound(wav_file, winsound.SND_FILENAME)


def main():
    root = tk.Tk()
    sw = root.winfo_screenwidth()
    sh = root.winfo_screenheight()

    # Fullskjerm canvas-vindu (gjennomsiktig bakgrunn)
    root.overrideredirect(True)
    root.geometry(f"{sw}x{sh}+0+0")
    root.attributes("-topmost", True)
    root.attributes("-alpha", 0.95)
    root.configure(bg="black")

    canvas = tk.Canvas(root, width=sw, height=sh, bg="black",
                       highlightthickness=0)
    canvas.pack()

    # Kontrollpanel øverst til venstre (over canvas)
    ctrl = tk.Frame(root, bg="#222222", bd=2, relief="raised")
    ctrl.place(x=10, y=10)
    tk.Label(ctrl, text="67 SPAMMER", font=("Arial", 10, "bold"),
             bg="#222222", fg="white").pack(side="left", padx=6)
    tk.Button(ctrl, text="+1 Spor", font=("Arial", 10, "bold"),
              bg="#2196F3", fg="white",
              command=lambda: trails.append(Trail(sw, sh))).pack(side="left", padx=4, pady=4)
    tk.Button(ctrl, text="STOPP", font=("Arial", 10, "bold"),
              bg="red", fg="white",
              command=lambda: stop_event.set()).pack(side="left", padx=4, pady=4)

    # Start med 1 spor
    trails.append(Trail(sw, sh))

    threading.Thread(target=spam_wav, daemon=True).start()

    def game_loop():
        if stop_event.is_set():
            root.destroy()
            return
        canvas.delete("trail")
        for t in trails:
            t.update()
            t.draw(canvas)
        root.after(FRAME_MS, game_loop)

    root.after(100, game_loop)
    root.mainloop()
    print("Ferdig.")


if __name__ == "__main__":
    main()
