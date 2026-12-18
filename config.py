WIDTH = 800
HEIGHT = 600
HUD_HEIGHT = 40
FPS_MS = 16

BG_COLOR = "#0b1020"
HUD_BG_COLOR = "#111629"
PADDLE_COLOR = "#00f5d4"
BALL_FILL_COLOR = "#fee440"
BALL_OUTLINE_COLOR = "#ffffff"
FALLBACK_BRICK_COLOR = "#00f5d4"

HP_COLORS: dict[int, str] = {
    3: "#f15bb5",
    2: "#00bbf9",
    1: "#00f5d4",
}

PADDLE_WIDTH = 110.0
PADDLE_HEIGHT = 14.0

MIN_LEVEL = 1
MAX_LEVEL = 10

MIN_BALL_SPEED = 4.5
MAX_BALL_SPEED = 11.0


def speed_for_level(level_num: int) -> float:
    """Map levels 1 (slowest) .. 10 (fastest) to a jumper speed."""
    clamped = max(MIN_LEVEL, min(MAX_LEVEL, level_num))
    span = MAX_BALL_SPEED - MIN_BALL_SPEED
    return MIN_BALL_SPEED + ((clamped - MIN_LEVEL) / (MAX_LEVEL - MIN_LEVEL)) * span