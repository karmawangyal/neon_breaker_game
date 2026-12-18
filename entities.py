from dataclasses import dataclass
import math
import random


@dataclass
class Paddle:
    x: float
    y: float
    width: float
    height: float
    speed: float = 8.0

    def move_horizontal(self, dx: float, min_x: float = 0.0, max_x: float = 800.0) -> None:
        self.x = max(min_x, min(max_x - self.width, self.x + dx))

    def move_to_center_x(self, center_x: float, min_x: float = 0.0, max_x: float = 800.0) -> None:
        self.x = max(min_x, min(max_x - self.width, center_x - self.width / 2.0))


@dataclass
class Jumper:
    x: float
    y: float
    vx: float = 0.0
    vy: float = 0.0
    width: float = 22.0
    height: float = 30.0
    radius: float = 9.0
    launched: bool = False
    facing: int = 1
    headbutt_timer: int = 0

    @property
    def head_x(self) -> float:
        return self.x

    @property
    def head_y(self) -> float:
        return self.y - self.height * 0.35

    @property
    def foot_y(self) -> float:
        return self.y + self.height * 0.5

    def dock_on_paddle(self, paddle: Paddle) -> None:
        self.x = paddle.x + paddle.width / 2.0
        self.y = paddle.y - self.height * 0.5 - 1.0
        self.vx = 0.0
        self.vy = 0.0
        self.launched = False
        self.headbutt_timer = 0

    def launch(self, speed: float, angle_deg: float = -72.0) -> None:
        rad = math.radians(angle_deg)
        self.vx = speed * math.cos(rad)
        self.vy = speed * math.sin(rad)
        self.facing = -1 if self.vx < 0 else 1
        self.launched = True

    def step(self) -> None:
        self.x += self.vx
        self.y += self.vy
        if self.vx != 0.0:
            self.facing = -1 if self.vx < 0 else 1
        if self.headbutt_timer > 0:
            self.headbutt_timer -= 1


Ball = Jumper


@dataclass
class Brick:
    x1: float
    y1: float
    x2: float
    y2: float
    hp: int
    color: str

    @property
    def center_x(self) -> float:
        return (self.x1 + self.x2) / 2.0

    @property
    def center_y(self) -> float:
        return (self.y1 + self.y2) / 2.0


@dataclass
class Particle:
    x: float
    y: float
    vx: float
    vy: float
    color: str
    life: float = 24.0


def brick_strikes_needed(brick: Brick) -> int:
    """Return how many remaining strikes are needed to destroy this brick."""
    return max(1, brick.hp)


def spawn_particles(
    particles: list[Particle],
    x: float,
    y: float,
    color: str,
    count: int = 12,
) -> None:
    for _ in range(count):
        angle = random.uniform(0.0, 2.0 * math.pi)
        speed = random.uniform(1.5, 5.5)
        particles.append(
            Particle(
                x=x,
                y=y,
                vx=math.cos(angle) * speed,
                vy=math.sin(angle) * speed,
                color=color,
                life=random.uniform(16.0, 28.0),
            )
        )


def update_particles(particles: list[Particle]) -> list[Particle]:
    alive: list[Particle] = []
    for p in particles:
        p.x += p.vx
        p.y += p.vy
        p.vx *= 0.96
        p.vy *= 0.96
        p.life -= 1.0
        if p.life > 0:
            alive.append(p)
    return alive


def resolve_brick_collisions(
    jumper: Jumper,
    bricks: list[Brick],
    particles: list[Particle],
    level: int,
    score: int,
    hp_colors: dict[int, str],
) -> tuple[list[Brick], int, bool]:
    """Resolve head-hitbox brick collisions with at most one X and one Y reflection."""
    remaining: list[Brick] = []
    hit_horizontal = False
    hit_vertical = False
    struck = False

    hx = getattr(jumper, "head_x", jumper.x)
    hy = getattr(jumper, "head_y", jumper.y)
    radius = jumper.radius

    for brick in bricks:
        closest_x = max(brick.x1, min(hx, brick.x2))
        closest_y = max(brick.y1, min(hy, brick.y2))
        dist_sq = (hx - closest_x) ** 2 + (hy - closest_y) ** 2

        if dist_sq <= radius ** 2:
            struck = True
            overlap_left = abs((hx + radius) - brick.x1)
            overlap_right = abs(brick.x2 - (hx - radius))
            overlap_top = abs((hy + radius) - brick.y1)
            overlap_bottom = abs(brick.y2 - (hy - radius))
            min_overlap = min(overlap_left, overlap_right, overlap_top, overlap_bottom)

            if min_overlap in (overlap_left, overlap_right):
                hit_horizontal = True
            else:
                hit_vertical = True

            brick.hp -= 1
            if brick.hp <= 0:
                score += 100 * level
                spawn_particles(particles, brick.center_x, brick.center_y, brick.color)
            else:
                score += 25
                brick.color = hp_colors.get(brick.hp, brick.color)
                remaining.append(brick)
                spawn_particles(particles, closest_x, closest_y, brick.color, count=5)
        else:
            remaining.append(brick)

    if hit_horizontal:
        jumper.vx = -jumper.vx
        jumper.facing = -1 if jumper.vx < 0 else 1
    if hit_vertical:
        jumper.vy = -jumper.vy

    if struck:
        jumper.headbutt_timer = 6

    return remaining, score, struck