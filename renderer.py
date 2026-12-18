from pathlib import Path
import tkinter as tk

from PIL import Image, ImageTk

from config import (
    BALL_FILL_COLOR,
    BALL_OUTLINE_COLOR,
    BG_COLOR,
    HEIGHT,
    HUD_BG_COLOR,
    HUD_HEIGHT,
    PADDLE_COLOR,
    WIDTH,
)
from entities import Brick, Jumper, Paddle, Particle


class Renderer:
    def __init__(self, canvas: tk.Canvas, assets_dir: str = "assets") -> None:
        self.canvas = canvas
        self._photo_cache: dict[tuple[str, int, int, int], ImageTk.PhotoImage] = {}
        self._source_images = self._load_source_images(Path(assets_dir))

    def _load_source_images(self, assets_dir: Path) -> dict[str, Image.Image]:
        names = {
            "docked": "person_docked.png",
            "jump": "person_jump.png",
            "headbutt": "person_headbutt.png",
        }
        loaded: dict[str, Image.Image] = {}
        for state, filename in names.items():
            path = assets_dir / filename
            if path.exists():
                loaded[state] = Image.open(path).convert("RGBA")
        return loaded

    def _get_sprite(
        self,
        state: str,
        facing: int,
        width: int,
        height: int,
        head_boost: bool = False,
    ) -> ImageTk.PhotoImage | None:
        src = self._source_images.get(state) or self._source_images.get("jump")
        if src is None:
            return None

        flip = -1 if facing < 0 else 1
        boost_flag = 1 if head_boost else 0
        key = (state, flip, width, height, boost_flag)
        cached = self._photo_cache.get(key)
        if cached is not None:
            return cached

        img = src.resize((width, height), Image.Resampling.LANCZOS)

        # Slightly enlarge the upper/head region on headbutt impact frames
        if head_boost:
            head_crop_h = max(1, int(height * 0.55))
            head_region = img.crop((0, 0, width, head_crop_h))
            zoom_factor = 2.2
            zoomed_w = max(1, int(width * zoom_factor))
            zoomed_h = max(1, int(head_crop_h * zoom_factor))
            head_zoomed = head_region.resize((zoomed_w, zoomed_h), Image.Resampling.LANCZOS)

            canvas_img = Image.new("RGBA", (width, height), (0, 0, 0, 0))
            paste_x = (width - zoomed_w) // 2
            paste_y = max(0, int(height * 0.12) - (zoomed_h - head_crop_h) // 2)
            canvas_img.alpha_composite(head_zoomed, (paste_x, paste_y))
            img = canvas_img

        if flip < 0:
            img = img.transpose(Image.Transpose.FLIP_LEFT_RIGHT)

        photo = ImageTk.PhotoImage(img)
        self._photo_cache[key] = photo
        return photo

    def draw_frame(
        self,
        score: int,
        lives: int,
        level: int,
        max_level: int,
        paddle: Paddle,
        jumper: Jumper,
        bricks: list[Brick],
        particles: list[Particle],
        paused: bool,
        game_over: bool,
        won: bool,
    ) -> None:
        self.canvas.delete("all")
        self._draw_hud(score, lives, level, max_level)
        self._draw_bricks(bricks)
        self._draw_paddle(paddle)
        self._draw_jumper(jumper)
        self._draw_particles(particles)

        if not jumper.launched and not game_over and not won and not paused:
            self.canvas.create_text(
                WIDTH / 2,
                HEIGHT * 0.68,
                fill="#cbd5f5",
                font=("Helvetica", 12),
                text="Press SPACE or Click to launch",
            )
        elif paused:
            self._draw_banner("PAUSED", "Press P to resume")
        elif game_over:
            self._draw_banner(
                "GAME OVER",
                f"Final Score: {score} — Press SPACE or Click to retry",
            )
        elif won:
            self._draw_banner(
                "YOU WIN!",
                f"Final Score: {score} — Press SPACE or Click to play again",
            )

    def _draw_hud(self, score: int, lives: int, level: int, max_level: int) -> None:
        self.canvas.create_rectangle(0, 0, WIDTH, HUD_HEIGHT, fill=HUD_BG_COLOR, outline="")
        self.canvas.create_text(
            18,
            HUD_HEIGHT / 2,
            anchor="w",
            fill="#ffffff",
            font=("Helvetica", 11, "bold"),
            text=f"SCORE: {score}    LEVEL: {level}/{max_level}    LIVES: {lives}",
        )
        self.canvas.create_text(
            WIDTH - 18,
            HUD_HEIGHT / 2,
            anchor="e",
            fill="#9aa5ce",
            font=("Helvetica", 10),
            text=f"1-9/0: Level 1-{max_level} | Space: Launch | P: Pause | R: Restart",
        )

    def _draw_bricks(self, bricks: list[Brick]) -> None:
        for brick in bricks:
            outline_width = 3 if brick.hp >= 3 else 2
            self.canvas.create_rectangle(
                brick.x1,
                brick.y1,
                brick.x2,
                brick.y2,
                fill=brick.color,
                outline="#ffffff" if brick.hp == 3 else BG_COLOR,
                width=outline_width,
            )
            if brick.hp > 1:
                self.canvas.create_text(
                    brick.center_x,
                    brick.center_y,
                    text=str(brick.hp),
                    fill="#0b1020",
                    font=("Helvetica", 9, "bold"),
                )

    def _draw_paddle(self, paddle: Paddle) -> None:
        self.canvas.create_rectangle(
            paddle.x,
            paddle.y,
            paddle.x + paddle.width,
            paddle.y + paddle.height,
            fill=PADDLE_COLOR,
            outline="",
        )

    def _draw_jumper(self, jumper: Jumper) -> None:
        is_headbutt = jumper.headbutt_timer > 0
        if is_headbutt:
            state = "headbutt"
            scale_w, scale_h = 4.4, 3.2
        elif jumper.launched:
            state = "jump"
            scale_w, scale_h = 2.6, 1.9
        else:
            state = "docked"
            scale_w, scale_h = 2.6, 1.9

        sprite_w = max(1, int(jumper.width * scale_w))
        sprite_h = max(1, int(jumper.height * scale_h))
        sprite_facing = jumper.facing if jumper.facing else 1
        photo = self._get_sprite(
            state=state,
            facing=sprite_facing,
            width=sprite_w,
            height=sprite_h,
            head_boost=is_headbutt,
        )

        if photo is not None:
            lunge_x = jumper.facing * 6 if is_headbutt else 0
            lunge_y = -14 if is_headbutt else 0
            self.canvas.create_image(
                jumper.x + lunge_x,
                jumper.y + lunge_y,
                image=photo,
            )
            return

        # Fallback vector figure if PNG sprites are missing
        hx, hy = jumper.head_x, jumper.head_y
        r = jumper.radius * (1.45 if is_headbutt else 1.0)
        torso_top = hy + r - 1
        torso_bottom = jumper.y + jumper.height * 0.25
        self.canvas.create_line(jumper.x, torso_top, jumper.x, torso_bottom, fill="#ffffff", width=3)
        self.canvas.create_oval(
            hx - r,
            hy - r,
            hx + r,
            hy + r,
            fill=BALL_FILL_COLOR,
            outline=BALL_OUTLINE_COLOR,
            width=2,
        )

    def _draw_particles(self, particles: list[Particle]) -> None:
        for p in particles:
            r = max(2.0, p.life * 0.18)
            self.canvas.create_oval(p.x - r, p.y - r, p.x + r, p.y + r, fill=p.color, outline="")

    def _draw_banner(self, title: str, subtitle: str) -> None:
        self.canvas.create_rectangle(
            WIDTH * 0.15,
            HEIGHT * 0.36,
            WIDTH * 0.85,
            HEIGHT * 0.62,
            fill="#141a33",
            outline="#00f5d4",
            width=2,
        )
        self.canvas.create_text(
            WIDTH / 2,
            HEIGHT * 0.44,
            fill="#ffffff",
            font=("Helvetica", 20, "bold"),
            text=title,
        )
        self.canvas.create_text(
            WIDTH / 2,
            HEIGHT * 0.54,
            fill="#cbd5f5",
            font=("Helvetica", 11),
            text=subtitle,
        )