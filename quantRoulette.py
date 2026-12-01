from __future__ import annotations

import math
import random
import os

import pygame
from pygame.draw import line

import random_module


WIDTH = 1000
HEIGHT = 720
STARTING_MONEY = 100
SPIN_DURATION_MS = 4000
EXTRA_TURNS = 4
CHIP_VALUES = (1, 5, 10, 25)
BET_OPTIONS = ("Red", "Black", "Odd", "Even", "1-18", "19-36")
RED_NUMBERS = {
    1, 3, 5, 7, 9, 12, 14, 16, 18,
    19, 21, 23, 25, 27, 30, 32, 34, 36,
}
WHEEL_ORDER = (
    0, 32, 15, 19, 4, 21, 2, 25, 17, 34, 6, 27, 13, 36, 11, 30, 8, 23,
    10, 5, 24, 16, 33, 1, 20, 14, 31, 9, 22, 18, 29, 7, 28, 12, 35, 3, 26,
)
POCKET_ANGLE = 2 * math.pi / len(WHEEL_ORDER)
WHEEL_RADIUS = 215
WHEEL_CENTER = (WIDTH // 2, 405)
SIDE_WIDTH = 230
PANEL_RECT = pygame.Rect(30, WHEEL_CENTER[1] - 120, SIDE_WIDTH, 240)
CONTROLS_X = WIDTH - 30 - SIDE_WIDTH        
BUTTON_H = 38
ROW_STEP = 54                               
COL_W = (SIDE_WIDTH - 10) // 2    

WHITE = (240, 244, 241)
MUTED = (174, 191, 186)
GREEN = (22, 123, 75)
RED = (177, 52, 62)
BLACK = (42, 49, 53)
DISABLED = (65, 75, 76)
GOLD = (211, 187, 111)
FELT_CENTER = (30, 110, 70)
FELT_EDGE = (8, 42, 28)

ASSET_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets")


def column_rect(column: int, row: int, top: int = 215) -> pygame.Rect:
    x = CONTROLS_X + column * (COL_W + 10)
    return pygame.Rect(x, top + row * ROW_STEP, COL_W, BUTTON_H)


def load_font(filename: str, size: int) -> pygame.font.Font:
    try:
        return pygame.font.Font(os.path.join(ASSET_DIR, filename), size)
    except OSError:
        print(f"Couldn't load {filename}, falling back to default font")
        return pygame.font.SysFont(None, size)


def make_felt(width: int, height: int) -> pygame.Surface:
    #felt texture
    felt = pygame.Surface((width, height))
    felt.fill(FELT_EDGE)
    cx, cy = width // 2, height // 2
    max_r = int(math.hypot(cx, cy))

    # Gradient
    for r in range(max_r, 0, -2):
        t = r / max_r  # 1.0 at the edge, 0.0 at the center
        color = tuple(round(c + (e - c) * t) for c, e in zip(FELT_CENTER, FELT_EDGE))
        pygame.draw.circle(felt, color, (cx, cy), r)

    # Texture
    rng = random.Random(7)  
    for _ in range(width * height // 12):
        x, y = rng.randrange(width), rng.randrange(height)
        r_, g, b = felt.get_at((x, y))[:3]
        d = rng.randint(-8, 8)
        felt.set_at((x, y), tuple(max(0, min(255, v + d)) for v in (r_, g, b)))

    return felt.convert()


def number_color(number: int) -> tuple[int, int, int]:
    if number == 0:
        return GREEN
    return RED if number in RED_NUMBERS else BLACK


def is_winning_bet(bet: str, number: int) -> bool:
    if bet == "Red":
        return number in RED_NUMBERS
    if bet == "Black":
        return number != 0 and number not in RED_NUMBERS
    if bet == "Odd":
        return number != 0 and number % 2 == 1
    if bet == "Even":
        return number != 0 and number % 2 == 0
    if bet == "1-18":
        return 1 <= number <= 18
    if bet == "19-36":
        return 19 <= number <= 36
    return False


def landing_angle(number: int, current_angle: float, turns: int = EXTRA_TURNS) -> float:
    # Wheel angle that puts `number`'s pocket centered under the top pointer.
    index = WHEEL_ORDER.index(number)
    base = -(index + 0.5) * POCKET_ANGLE
    offset = (base - current_angle) % (2 * math.pi)
    return current_angle + turns * 2 * math.pi + offset

def ease_out_cubic(t: float) -> float:
    return 1 - (1 - t) ** 3


def draw_button(
    surface: pygame.Surface,
    rect: pygame.Rect,
    label: str,
    font: pygame.font.Font,
    *,
    selected: bool = False,
    enabled: bool = True,
) -> None:
    color = DISABLED if not enabled else (GREEN if selected else (38, 57, 57))
    pygame.draw.rect(surface, color, rect, border_radius=8)
    border_color = (129, 210, 165) if selected and enabled else (73, 99, 95)
    pygame.draw.rect(surface, border_color, rect, width=2, border_radius=8)
    text = font.render(label, True, WHITE if enabled else MUTED)
    surface.blit(text, text.get_rect(center=rect.center))


def draw_pointer(surface: pygame.Surface, center: tuple[int, int]) -> None:
    center_x, center_y = center
    top = center_y - WHEEL_RADIUS
    points = [
        (center_x - 11, top - 14),  
        (center_x + 11, top - 14),  
        (center_x, top + 10),       
    ]
    pygame.draw.polygon(surface, GOLD, points)
    pygame.draw.polygon(surface, (90, 72, 30), points, width=2)


def draw_wheel(
    surface: pygame.Surface,
    center: tuple[int, int],
    angle: float,
    number: int,
    spinning: bool,
    fonts: dict[str, pygame.font.Font],
) -> None:
    center_x, center_y = center
    outer_radius = WHEEL_RADIUS
    label_radius = round(WHEEL_RADIUS * 0.8)  
    inner_radius = round(WHEEL_RADIUS * 0.55)  

    for index, value in enumerate(WHEEL_ORDER):
        start = angle + index * POCKET_ANGLE - math.pi / 2
        end = start + POCKET_ANGLE
        points = [center]
        for step in range(5):
            position = start + (end - start) * step / 4
            points.append((
                round(center_x + outer_radius * math.cos(position)),
                round(center_y + outer_radius * math.sin(position)),
            ))
        pygame.draw.polygon(surface, number_color(value), points)

        label_angle = (start + end) / 2
        label_position = (
            round(center_x + label_radius * math.cos(label_angle)),
            round(center_y + label_radius * math.sin(label_angle)),
        )
        label = fonts["pocket"].render(str(value), True, WHITE)
        surface.blit(label, label.get_rect(center=label_position))

    pygame.draw.circle(surface, GOLD, center, outer_radius, width=3)
    pygame.draw.circle(surface, (18, 50, 39), center, inner_radius)
    pygame.draw.circle(surface, GOLD, center, inner_radius, width=2)


    if spinning:
        caption_text = fonts["small"].render("SPINNING", True, MUTED)
        surface.blit(caption_text, caption_text.get_rect(center=(center_x, center_y)))
    else:
        badge_radius = round(WHEEL_RADIUS * 0.32)   # about 69px, fits inside the inner circle
        pygame.draw.circle(surface, number_color(number), center, badge_radius)
        pygame.draw.circle(surface, GOLD, center, badge_radius, width=2)
        result_text = fonts["result"].render(str(number), True, WHITE)
        surface.blit(result_text, result_text.get_rect(center=(center_x, center_y + 4)))

    draw_pointer(surface, center)

def draw_quantum_panel(
    surface: pygame.Surface,
    rect: pygame.Rect,
    info: dict | None,
    rng,
    fonts: dict[str, pygame.font.Font],
) -> None:
    pygame.draw.rect(surface, (20, 40, 40), rect, border_radius=10)
    pygame.draw.rect(surface, GOLD, rect, width=2, border_radius=10)
    x = rect.x + 18
    y = rect.y + 16

    def line(text: str, font: str, color=WHITE, gap: int = 6) -> None:
        nonlocal y
        img = fonts[font].render(text, True, color)
        surface.blit(img, (x, y))
        y += img.get_height() + gap

    line("QUANTUM RNG", "body", GOLD, gap=4)
    line(f"{rng.size} qubits → H → measure", "small", MUTED, gap=14)

    if info is None:
        line("Spin to draw quantum bits", "small", MUTED, gap=14)
    else:
        bits = "".join(info["bits"])
        if len(bits) > 20:
            bits = bits[:19] + "..."
        line("Last spin bits", "small", MUTED, gap=2)
        line(bits, "mono", WHITE, gap=2)
        line(f"-> {info['result']}   ({len(info['bits'])} bits used)", "small", WHITE, gap=14)

    bank_left = info["bank"] if info else len(rng.bank)
    line(f"Bank: {bank_left} / {rng.size} bits", "small", WHITE, gap=4)
    bar = pygame.Rect(x, y, rect.width - 36, 10)
    pygame.draw.rect(surface, (38, 57, 57), bar, border_radius=5)
    fill = bar.copy()
    fill.width = round(bar.width * bank_left / rng.size)
    if fill.width > 0:
        pygame.draw.rect(surface, GOLD, fill, border_radius=5)
    y += bar.height + 12

    circuits = info["circuits"] if info else rng.banks_generated
    line(f"Circuits run: {circuits}", "small", WHITE)





def main() -> None:
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    felt = make_felt(WIDTH, HEIGHT)
    pygame.display.set_caption("Roulette")
    clock = pygame.time.Clock()
    rand = random_module.QuantumRNG(100, True)
    fonts = {
        "title": load_font("Cinzel-Bold.ttf", 34),
        "result": load_font("Cinzel-Bold.ttf", 52),
        "body": load_font("Inter-SemiBold.ttf", 21),
        "button": load_font("Inter-SemiBold.ttf", 17),
        "small": load_font("Inter-Regular.ttf", 14),
        "pocket": load_font("Inter-SemiBold.ttf", 11),
        "mono": load_font("JetBrainsMono-Regular.ttf", 15),
    }

    balance = STARTING_MONEY
    stake = 10
    all_in = False
    selected_bet: str | None = None
    result = 0
    pending_result = 0
    message = "Choose a chip and a bet, then spin."
    spinning = False
    game_over = False
    spin_started = 0
    wheel_angle = landing_angle(0, 0.0, turns=0)
    start_angle = wheel_angle
    target_angle = wheel_angle
    quantum_info = None

    chip_keys = list(CHIP_VALUES) + ["ALL"]
    chip_buttons = {
        key: column_rect(0, index)
        for index, key in enumerate(chip_keys)
    }
    bet_buttons = {
        bet: column_rect(1, index)
        for index, bet in enumerate(BET_OPTIONS)
    }
    spin_button = pygame.Rect(CONTROLS_X, 552, SIDE_WIDTH, 60)

    running = True
    while running:
        clock.tick(60)
        now = pygame.time.get_ticks()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if game_over and spin_button.collidepoint(event.pos):
                    balance = STARTING_MONEY
                    stake = 10
                    all_in = False
                    selected_bet = None
                    game_over = False
                    message = "New game! Choose a chip and a bet, then spin."
                    continue
                if spinning or game_over:
                    continue
                for key, rect in chip_buttons.items():
                    if not rect.collidepoint(event.pos):
                        continue
                    if key == "ALL":
                        all_in = True
                    elif key <= balance:
                        all_in = False
                        stake = key
                    else:
                        break
                    if selected_bet is not None:
                        amount = "All in" if all_in else f"${stake}"
                        message = f"{amount} on {selected_bet}. Press Spin when ready."
                    break
                for bet, rect in bet_buttons.items():
                    if rect.collidepoint(event.pos) and stake <= balance:
                        selected_bet = bet
                        amount = "All in" if all_in else f"${stake}"
                        message = f"{amount} on {bet}. Press Spin when ready."
                        break
                if spin_button.collidepoint(event.pos):
                    if all_in:
                        stake = balance
                    if selected_bet is None:
                        message = "Choose a bet before spinning."
                    elif stake > balance:
                        message = "Choose a chip you can afford."
                    else:
                        balance -= stake
                        pending_result = rand.random(0, 36)
                        start_angle = wheel_angle
                        target_angle = landing_angle(pending_result, wheel_angle)
                        spinning = True
                        spin_started = pygame.time.get_ticks()  # after any bank refill
                        message = "The wheel is spinning..."

        if spinning:
            t = min((now - spin_started) / SPIN_DURATION_MS, 1.0)
            wheel_angle = start_angle + (target_angle - start_angle) * ease_out_cubic(t)

            if t >= 1.0:
                wheel_angle = target_angle % (2 * math.pi)
                result = pending_result
                quantum_info = {
                    "bits": list(rand.last_bits),
                    "result": result,
                    "bank": len(rand.bank),
                    "circuits": rand.banks_generated,
                }
                spinning = False
                if is_winning_bet(selected_bet or "", result):
                    balance += stake * 2
                    message = f"{result} - You won ${stake}. Place your next bet."
                else:
                    message = f"{result} - You lost ${stake}. Place your next bet."
                    if balance == 0:
                        game_over = True
                        message = f"{result} - No money left. Game over. Play again?"
                affordable_chips = [value for value in CHIP_VALUES if value <= balance]
                if not all_in and affordable_chips and stake > balance:
                    stake = max(affordable_chips)
                if affordable_chips and stake > balance:
                    stake = max(affordable_chips)

        screen.blit(felt, (0, 0))
        title = fonts["title"].render("ROULETTE", True, WHITE)
        screen.blit(title, title.get_rect(center=(WIDTH // 2, 34)))
        balance_text = fonts["body"].render(f"Money: ${balance}", True, WHITE)
        screen.blit(balance_text, balance_text.get_rect(center=(WIDTH // 2, 78)))
        message_text = fonts["small"].render(message, True, MUTED)
        screen.blit(message_text, message_text.get_rect(center=(WIDTH // 2, 106)))

        draw_wheel(screen, WHEEL_CENTER, wheel_angle, result, spinning, fonts)

        draw_quantum_panel(screen, PANEL_RECT, quantum_info, rand, fonts)
        
        chip_heading = fonts["small"].render("CHIP", True, MUTED)
        screen.blit(chip_heading, chip_heading.get_rect(center=(CONTROLS_X + COL_W // 2, 200)))
        for key, rect in chip_buttons.items():
            if key == "ALL":
                label = "ALL IN"
                is_selected = all_in
                can_afford = balance > 0
            else:
                label = f"${key}"
                is_selected = not all_in and stake == key
                can_afford = key <= balance
            draw_button(
                screen,
                rect,
                label,
                fonts["button"],
                selected=is_selected,
                enabled=can_afford and not spinning and not game_over,
            )

        bet_heading = fonts["small"].render("BET (PAYS 1:1)", True, MUTED)
        screen.blit(bet_heading, bet_heading.get_rect(center=(CONTROLS_X + COL_W + 10 + COL_W // 2, 200)))
        for bet, rect in bet_buttons.items():
            draw_button(
                screen,
                rect,
                bet,
                fonts["button"],
                selected=selected_bet == bet,
                enabled=stake <= balance and not spinning and not game_over,
            )

        if game_over:
            spin_label = "PLAY AGAIN"
        elif spinning:
            spin_label = "SPINNING..."
        else:
            spin_label = "SPIN"
        draw_button(
            screen,
            spin_button,
            spin_label,
            fonts["button"],
            selected=not spinning,
            enabled=game_over or (selected_bet is not None and not spinning),
        )
        pygame.display.flip()

    pygame.quit()


if __name__ == "__main__":
    main()