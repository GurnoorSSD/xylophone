import pygame
import numpy as np

# Initialize
pygame.init()
pygame.mixer.init(frequency=44100, size=-16, channels=2)

# Window settings
WIDTH, HEIGHT = 900, 300
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Xylophone (TAB = Mode, C = Fullscreen)")

WHITE = (240, 240, 240)
BLACK = (0, 0, 0)
GRAY = (30, 30, 30)

COLORS = [
    (255, 99, 71), (255, 165, 0), (255, 215, 0),
    (144, 238, 144), (64, 224, 208),
    (135, 206, 235), (186, 85, 211), (255, 105, 180)
]

# Notes
note_freqs = {
    "C5": 523.25,
    "D5": 587.33,
    "E5": 659.25,
    "F5": 698.46,
    "G5": 783.99,
    "A5": 880.00,
    "B5": 987.77,
    "C6": 1046.50
}

notes_list = list(note_freqs.keys())

# Keyboard mapping
keys = [
    pygame.K_a, pygame.K_s, pygame.K_d, pygame.K_f,
    pygame.K_g, pygame.K_h, pygame.K_j, pygame.K_k
]

key_labels = ["A", "S", "D", "F", "G", "H", "J", "K"]
key_map = {k: n for k, n in zip(keys, notes_list)}

# Generate sound
def generate_xylo_tone(freq, duration=1.5):
    sample_rate = 44100
    t = np.linspace(0, duration, int(sample_rate * duration), False)

    wave = (
        np.sin(2 * np.pi * freq * t) +
        0.6 * np.sin(2 * np.pi * freq * 3 * t) +
        0.3 * np.sin(2 * np.pi * freq * 5 * t)
    )

    envelope = np.exp(-6 * t)
    wave *= envelope

    wave *= 32767 / np.max(np.abs(wave))
    wave = wave.astype(np.int16)

    wave_stereo = np.column_stack((wave, wave))
    return pygame.sndarray.make_sound(wave_stereo)

# Sounds
sounds = {note: generate_xylo_tone(freq) for note, freq in note_freqs.items()}

# Font
font = pygame.font.SysFont(None, 36)

# State
mode = "mouse"
fullscreen = False
active_bar = None
pressed_keys = {}

def create_bars(width, height):
    bars = []
    bar_width = width // len(notes_list)
    for i, note in enumerate(notes_list):
        rect = pygame.Rect(i * bar_width, 0, bar_width - 5, height)
        bars.append((rect, note, COLORS[i], key_labels[i]))
    return bars

bars = create_bars(WIDTH, HEIGHT)

# Main loop
running = True
clock = pygame.time.Clock()

while running:
    screen.fill(GRAY)

    # Draw bars
    for rect, note, color, label in bars:
        draw_color = WHITE if rect == active_bar or note in pressed_keys.values() else color
        pygame.draw.rect(screen, draw_color, rect)
        pygame.draw.rect(screen, BLACK, rect, 2)

        text = font.render(label, True, BLACK)
        text_rect = text.get_rect(center=(rect.centerx, rect.bottom - 30))
        screen.blit(text, text_rect)

    # UI text
    mode_text = font.render(f"Mode: {mode.upper()} (TAB)", True, WHITE)
    fs_text = font.render("Fullscreen: C", True, WHITE)

    screen.blit(mode_text, (10, 10))
    screen.blit(fs_text, (10, 50))

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        # 🔁 Toggle Mouse/Keyboard
        elif event.type == pygame.KEYDOWN and event.key == pygame.K_TAB:
            mode = "keyboard" if mode == "mouse" else "mouse"

        # 🖥️ Toggle Fullscreen
        elif event.type == pygame.KEYDOWN and event.key == pygame.K_c:
            fullscreen = not fullscreen
            if fullscreen:
                screen = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
                WIDTH, HEIGHT = screen.get_size()
            else:
                WIDTH, HEIGHT = 900, 300
                screen = pygame.display.set_mode((WIDTH, HEIGHT))

            bars = create_bars(WIDTH, HEIGHT)

        # Keyboard mode
        elif mode == "keyboard":
            if event.type == pygame.KEYDOWN:
                if event.key in key_map:
                    note = key_map[event.key]
                    pressed_keys[event.key] = note
                    sounds[note].play()

            elif event.type == pygame.KEYUP:
                if event.key in key_map:
                    pressed_keys.pop(event.key, None)

        # Mouse mode
        elif mode == "mouse":
            if event.type == pygame.MOUSEBUTTONDOWN:
                pos = pygame.mouse.get_pos()
                for rect, note, color, label in bars:
                    if rect.collidepoint(pos):
                        active_bar = rect
                        sounds[note].play()

            elif event.type == pygame.MOUSEBUTTONUP:
                active_bar = None

    pygame.display.flip()
    clock.tick(60)

pygame.quit()
