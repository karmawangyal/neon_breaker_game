from config import FALLBACK_BRICK_COLOR, HP_COLORS, HUD_HEIGHT, WIDTH
from entities import Brick

MAX_LAYOUT_LEVEL = 3


def build_level(level_num: int) -> list[Brick]:
    """Create a grid of bricks with hit points scaled to the layout tier."""
    layout_level = max(1, min(MAX_LAYOUT_LEVEL, level_num))
    bricks: list[Brick] = []
    rows = min(4 + layout_level, 7)
    cols = 9
    margin_x = 42.0
    gap = 8.0
    top_offset = HUD_HEIGHT + 28.0
    brick_w = (WIDTH - 2 * margin_x - (cols - 1) * gap) / cols
    brick_h = 22.0

    for r in range(rows):
        for c in range(cols):
            if layout_level % 2 == 0 and r == rows // 2 and c in (3, 4, 5):
                continue

            hp = 1
            if layout_level >= 2:
                if r == 0:
                    hp = 3
                elif r < 2:
                    hp = 2

            x1 = margin_x + c * (brick_w + gap)
            y1 = top_offset + r * (brick_h + gap)
            bricks.append(
                Brick(
                    x1=x1,
                    y1=y1,
                    x2=x1 + brick_w,
                    y2=y1 + brick_h,
                    hp=hp,
                    color=HP_COLORS.get(hp, FALLBACK_BRICK_COLOR),
                )
            )

    return bricks