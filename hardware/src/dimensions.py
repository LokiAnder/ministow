"""All lengths in mm. Installed coordinates: front Y=0, +Y aft, +Z up."""
ROWS = "ABCD"  # viewed from the front, top down
COLS = 3
SIDE, WEB, DECK = 6.0, 3.0, 3.0
BAY, OPENING = 64.0, 48.0
PITCH = BAY + WEB
WIDTH = 2 * SIDE + COLS * BAY + (COLS - 1) * WEB
HEIGHT = OPENING + 2 * DECK
DEPTH, BACK = 180.0, 4.0
CLEARANCE, HEADROOM = 0.6, 1.2
TRAY_WIDTH, TRAY_HEIGHT = BAY - 2 * CLEARANCE, OPENING - HEADROOM
TRAY_DEPTH, WALL, FACE = 168.0, 2.4, 4.0
PULL_DEPTH, PULL_HEIGHT = 24.0, 14.0
ROD_Y, ROD_Z, ROD_D = -28.0, 10.0, 5.0
CHEEK, BORE_R = 4.4, 3.1
ROD_LENGTH = WIDTH + 22
TAG_WIDTH, TAG_HEIGHT, POCKET = 56.0, 18.0, 1.4
TAG_BOTTOM = 16.0
SAMPLE_DEPTH = 26.0


def center(col):
    return SIDE + BAY / 2 + col * PITCH
