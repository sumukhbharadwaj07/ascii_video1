import cv2
import pygame
import numpy as np
import random
import sys
import os
import time

# ==========================================
# SETTINGS
# ==========================================

VIDEO = "assets/my_video.mp4"

COLS = 160
FONT_SIZE = 10

INTRO_DURATION = 3.0

BACKGROUND = (0, 0, 0)

# ASCII characters from dark to bright
RAMP = " .'`^\",:;Il!i><~+_-?][}{1)(|\\/*tfjrxnuvczXYUJCLQ0OZmwqpdbkhao#MW&8%B@$"

# Contrast and brightness
CONTRAST = 1.5
BRIGHTNESS = -5

# Colour settings
MIN_BRIGHTNESS = 35
MAX_BRIGHTNESS = 255

# ==========================================
# INITIALIZATION
# ==========================================

pygame.init()

font = pygame.font.SysFont("Consolas", FONT_SIZE)

CHAR_W = font.size("A")[0]
CHAR_H = font.get_linesize()

# ==========================================
# LOAD VIDEO
# ==========================================

if not os.path.exists(VIDEO):
    print("Video not found:", VIDEO)
    pygame.quit()
    sys.exit()

cap = cv2.VideoCapture(VIDEO)

if not cap.isOpened():
    print("Cannot open video!")
    pygame.quit()
    sys.exit()

FPS = cap.get(cv2.CAP_PROP_FPS)

if FPS <= 0:
    FPS = 30

ret, first_frame = cap.read()

if not ret:
    print("Cannot read video!")
    cap.release()
    pygame.quit()
    sys.exit()

height, width = first_frame.shape[:2]

ROWS = max(
    1,
    int(COLS * CHAR_W * height / (CHAR_H * width))
)

WINDOW_WIDTH = COLS * CHAR_W
WINDOW_HEIGHT = ROWS * CHAR_H

screen = pygame.display.set_mode(
    (WINDOW_WIDTH, WINDOW_HEIGHT)
)

pygame.display.set_caption("COLOUR ASCII VIDEO PLAYER")

clock = pygame.time.Clock()

# ==========================================
# CONVERT FRAME TO ASCII + COLOUR
# ==========================================

def convert_to_ascii(frame):

    # Resize original colour frame
    small_colour = cv2.resize(
        frame,
        (COLS, ROWS),
        interpolation=cv2.INTER_AREA
    )

    # Convert to grayscale for character selection
    gray = cv2.cvtColor(
        small_colour,
        cv2.COLOR_BGR2GRAY
    )

    gray = cv2.convertScaleAbs(
        gray,
        alpha=CONTRAST,
        beta=BRIGHTNESS
    )

    # Map brightness to ASCII characters
    indices = (
        gray.astype(np.float32)
        * (len(RAMP) - 1) / 255
    ).astype(np.uint8)

    ascii_frame = []

    for y in range(ROWS):

        line = []

        for x in range(COLS):

            char = RAMP[int(indices[y, x])]

            # Get original pixel colour
            b, g, r = small_colour[y, x]

            # Convert BGR to RGB
            r = int(r)
            g = int(g)
            b = int(b)

            # Slightly enhance colour
            colour = (
                min(255, int(r * 1.25)),
                min(255, int(g * 1.25)),
                min(255, int(b * 1.25))
            )

            line.append((char, colour))

        ascii_frame.append(line)

    return ascii_frame

# ==========================================
# DRAW ASCII FRAME
# ==========================================

def draw_ascii(ascii_frame, reveal_times=None, elapsed=0):

    screen.fill(BACKGROUND)

    for y, row in enumerate(ascii_frame):

        for x, item in enumerate(row):

            char, colour = item

            if char == " ":
                continue

            if reveal_times is not None:

                index = y * COLS + x

                if elapsed < reveal_times[index]:
                    continue

            text_surface = font.render(
                char,
                True,
                colour
            )

            screen.blit(
                text_surface,
                (x * CHAR_W, y * CHAR_H)
            )

# ==========================================
# RANDOM CHARACTER REVEAL
# ==========================================

print("Starting colour ASCII reveal...")

first_ascii = convert_to_ascii(first_frame)

total_cells = COLS * ROWS

reveal_times = [
    random.uniform(0, INTRO_DURATION)
    for _ in range(total_cells)
]

intro_start = time.perf_counter()

running = True

while running:

    elapsed = time.perf_counter() - intro_start

    for event in pygame.event.get():

        if event.type == pygame.QUIT:
            running = False

        elif event.type == pygame.KEYDOWN:

            if event.key == pygame.K_ESCAPE:
                running = False

    if not running:
        break

    if elapsed >= INTRO_DURATION:
        break

    draw_ascii(
        first_ascii,
        reveal_times,
        elapsed
    )

    pygame.display.flip()

    clock.tick(60)

# ==========================================
# VIDEO PLAYBACK
# ==========================================

print("Playing colour ASCII video...")

cap.set(cv2.CAP_PROP_POS_FRAMES, 0)

frame_delay = 1 / FPS
next_frame_time = time.perf_counter()

while running:

    for event in pygame.event.get():

        if event.type == pygame.QUIT:
            running = False

        elif event.type == pygame.KEYDOWN:

            if event.key == pygame.K_ESCAPE:
                running = False

    if not running:
        break

    ret, frame = cap.read()

    if not ret:
        break

    ascii_frame = convert_to_ascii(frame)

    draw_ascii(ascii_frame)

    pygame.display.flip()

    next_frame_time += frame_delay

    wait_time = next_frame_time - time.perf_counter()

    if wait_time > 0:
        time.sleep(wait_time)
    else:
        next_frame_time = time.perf_counter()

# ==========================================
# CLEANUP
# ==========================================

cap.release()
pygame.quit()

print("ASCII video closed.")

sys.exit()
