"""All tunable numbers live here."""

# map is split into 3x3 sections, one room per section
MAP_W = 78
MAP_H = 21
SECT_W = MAP_W // 3
SECT_H = MAP_H // 3

MIN_ROOM_W, MAX_ROOM_W = 7, 13
MIN_ROOM_H, MAX_ROOM_H = 4, 5

MAX_LEVEL = 21
SLOT_LIMIT = 9          # per item type in backpack
VIEW_RADIUS = 6         # how far u see from a corridor

# player start stats
START_HP = 70
START_STR = 12
START_AGI = 13

# screen rows: status + map + message
STATUS_ROW = 0
MAP_ROW = 1
MSG_ROW = MAP_H + 1
MIN_COLS = MAP_W
MIN_ROWS = MAP_H + 2

SAVE_FILE = "save.json"
STATS_FILE = "stats.json"

LEADERBOARD_SIZE = 25
