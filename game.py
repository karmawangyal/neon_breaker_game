import math
import tkinter as tk
from tkinter import ttk

from config import (
    BG_COLOR,
    FPS_MS,
    HEIGHT,
    HP_COLORS,
    HUD_HEIGHT,
    MAX_LEVEL,
    MIN_LEVEL,
    PADDLE_HEIGHT,
    PADDLE_WIDTH,
    WIDTH,
    speed_for_level,
)
from entities import (
    Brick,
    Jumper,
    Paddle,
    Particle,
    resolve_brick_collisions,
    update_particles,
)
from levels import build_level
from renderer import Renderer

LEVEL_KEYS = {
    "1": 1,
    "kp_1": 1,
    "2": 2,
    "kp_2": 2,
    "3": 3,
    "kp_3": 3,
    "4": 4,
    "kp_4": 4,
    "5": 5,
    "kp_5": 5,
    "6": 6,
    "kp_6": 6,
    "7": 7,
    "kp_7": 7,
    "8": 8,
    "kp_8": 8,
    "9": 9,
    "kp_9": 9,
    "0": 10,
    "kp_0": 10,
}


class NeonBlockBreakerGame:
    def __init__(self, root: tk.Tk, start_level: int = MIN_LEVEL) -> None:
        self.root = root
        self.root.title("Neon Block Breaker")
        self.root.resizable(False, False)
        self.root.configure(bg="#111629")

        self.start_level = max(MIN_LEVEL, min(MAX_LEVEL, start_level))
        self.level = self.start_level

        self._build_top_bar()

        self.canvas = tk.Canvas(
            root,
            width=WIDTH,
            height=HEIGHT,
            bg=BG_COLOR,
            highlightthickness=0,
        )
        self.canvas.pack()
        self.renderer = Renderer(self.canvas)

        self.keys: set[str] = set()
        self.paddle = Paddle(
            x=(WIDTH - PADDLE_WIDTH) / 2,
            y=HEIGHT - 38,
            width=PADDLE_WIDTH,
            height=PADDLE_HEIGHT,
        )
        self.jumper = Jumper(x=WIDTH / 2, y=self.paddle.y - 16)
        self.bricks: list[Brick] = []
        self.particles: list[Particle] = []

        self.score = 0
        self.lives = 3
        self.jumper_speed = speed_for_level(self.level)
        self.paused = False
        self.game_over = False
        self.won = False

        self._reset_stage(level_num=self.start_level, reset_speed=True)
        self._bind_controls()
        self._game_loop()

    def _build_top_bar(self) -> None:
        top_bar = tk.Frame(self.root, bg="#111629", padx=12, pady=6)
        top_bar.pack(fill=tk.X)

        tk.Label(
            top_bar,
            text="Select Level:",
            bg="#111629",
            fg="#ffffff",
            font=("Helvetica", 10, "bold"),
        ).pack(side=tk.LEFT, padx=(0, 8))

        level_options = [f"Level {i}" for i in range(MIN_LEVEL, MAX_LEVEL + 1)]
        self.level_var = tk.StringVar(value=f"Level {self.level}")
        self.level_combo = ttk.Combobox(
            top_bar,
            textvariable=self.level_var,
            values=level_options,
            state="readonly",
            width=10,
        )
        self.level_combo.pack(side=tk.LEFT)
        self.level_combo.bind("<<ComboboxSelected>>", self._on_level_selected)

        tk.Label(
            top_bar,
            text=f"1-9/0: Level {MIN_LEVEL}-{MAX_LEVEL} | A/D/Arrows/Mouse | Space: Launch | P: Pause | R: Restart",
            bg="#111629",
            fg="#9aa5ce",
            font=("Helvetica", 9),
        ).pack(side=tk.RIGHT)

    def _on_level_selected(self, _event: tk.Event) -> None:
        selected_text = self.level_var.get()
        try:
            level_num = int(selected_text.replace("Level", "").strip())
        except ValueError:
            level_num = MIN_LEVEL
        self.select_level(level_num)
        self.canvas.focus_set()

    def _bind_controls(self) -> None:
        self.canvas.focus_set()
        self.root.bind("<KeyPress>", self._on_key_down)
        self.root.bind("<KeyRelease>", self._on_key_up)
        self.canvas.bind("<Motion>", self._on_mouse_move)
        self.canvas.bind("<Button-1>", self._on_click)

    def _on_key_down(self, event: tk.Event) -> None:
        key = event.keysym.lower()
        self.keys.add(key)

        if key in LEVEL_KEYS:
            self.select_level(LEVEL_KEYS[key])
        elif key == "p" and not self.game_over and not self.won:
            self.paused = not self.paused
        elif key == "space":
            if self.game_over or self.won:
                self.restart_game()
            elif not self.jumper.launched and not self.paused:
                self.jumper.launch(self.jumper_speed)
        elif key == "r":
            self.restart_game()

    def _on_key_up(self, event: tk.Event) -> None:
        self.keys.discard(event.keysym.lower())

    def _on_mouse_move(self, event: tk.Event) -> None:
        if self.paused or self.game_over or self.won:
            return
        self.paddle.move_to_center_x(float(event.x))
        if not self.jumper.launched:
            self.jumper.dock_on_paddle(self.paddle)

    def _on_click(self, _event: tk.Event) -> None:
        self.canvas.focus_set()
        if self.game_over or self.won:
            self.restart_game()
        elif not self.jumper.launched and not self.paused:
            self.jumper.launch(self.jumper_speed)

    def _reset_stage(self, level_num: int, reset_speed: bool = False) -> None:
        self.level = max(MIN_LEVEL, min(MAX_LEVEL, level_num))
        self.level_var.set(f"Level {self.level}")
        if reset_speed:
            self.jumper_speed = speed_for_level(self.level)
        self.paddle.x = (WIDTH - self.paddle.width) / 2
        self.bricks = build_level(self.level)
        self.jumper.dock_on_paddle(self.paddle)

    def select_level(self, level_num: int) -> None:
        self.paused = False
        self.game_over = False
        self.won = False
        self.particles.clear()
        self._reset_stage(level_num=level_num, reset_speed=True)

    def restart_game(self) -> None:
        self.score = 0
        self.lives = 3
        self.paused = False
        self.game_over = False
        self.won = False
        self.particles.clear()
        self._reset_stage(level_num=self.start_level, reset_speed=True)

    def _update_paddle(self) -> None:
        dx = 0.0
        if "left" in self.keys or "a" in self.keys:
            dx -= self.paddle.speed
        if "right" in self.keys or "d" in self.keys:
            dx += self.paddle.speed

        if dx != 0.0:
            self.paddle.move_horizontal(dx, max_x=WIDTH)
            if not self.jumper.launched:
                self.jumper.dock_on_paddle(self.paddle)

    def _update_jumper(self) -> None:
        jumper = self.jumper
        if not jumper.launched:
            jumper.dock_on_paddle(self.paddle)
            return

        jumper.step()

        if jumper.head_x - jumper.radius <= 0:
            jumper.x = jumper.radius
            jumper.vx = abs(jumper.vx)
            jumper.facing = 1
        elif jumper.head_x + jumper.radius >= WIDTH:
            jumper.x = WIDTH - jumper.radius
            jumper.vx = -abs(jumper.vx)
            jumper.facing = -1

        if jumper.head_y - jumper.radius <= HUD_HEIGHT:
            jumper.y = HUD_HEIGHT + jumper.radius + jumper.height * 0.35
            jumper.vy = abs(jumper.vy)

        if jumper.foot_y >= HEIGHT:
            self.lives -= 1
            if self.lives <= 0:
                self.game_over = True
            else:
                jumper.dock_on_paddle(self.paddle)
            return

        if (
            jumper.vy > 0
            and jumper.foot_y >= self.paddle.y
            and jumper.head_y - jumper.radius <= self.paddle.y + self.paddle.height
            and self.paddle.x <= jumper.x <= self.paddle.x + self.paddle.width
        ):
            offset = (jumper.x - (self.paddle.x + self.paddle.width / 2)) / (
                self.paddle.width / 2
            )
            clamped_offset = max(-0.9, min(0.9, offset))
            angle = clamped_offset * (math.pi / 3)
            speed = math.hypot(jumper.vx, jumper.vy)
            jumper.vx = speed * math.sin(angle)
            jumper.vy = -abs(speed * math.cos(angle))
            jumper.facing = -1 if jumper.vx < 0 else 1
            jumper.y = self.paddle.y - jumper.height * 0.5 - 0.5

        self.bricks, self.score, _struck = resolve_brick_collisions(
            jumper=jumper,
            bricks=self.bricks,
            particles=self.particles,
            level=self.level,
            score=self.score,
            hp_colors=HP_COLORS,
        )

        if not self.bricks:
            if self.level < MAX_LEVEL:
                self.score += 250
                self._reset_stage(level_num=self.level + 1, reset_speed=True)
            else:
                self.won = True

    def _game_loop(self) -> None:
        if not self.paused and not self.game_over and not self.won:
            self._update_paddle()
            self._update_jumper()
            self.particles = update_particles(self.particles)

        self.renderer.draw_frame(
            score=self.score,
            lives=self.lives,
            level=self.level,
            max_level=MAX_LEVEL,
            paddle=self.paddle,
            jumper=self.jumper,
            bricks=self.bricks,
            particles=self.particles,
            paused=self.paused,
            game_over=self.game_over,
            won=self.won,
        )
        self.root.after(FPS_MS, self._game_loop)