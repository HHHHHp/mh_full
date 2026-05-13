from pathlib import Path

BASE_DIR = Path(__file__).parent
SCREENSHOTS_DIR = BASE_DIR / "screenshots"
TEMPLATES_DIR = BASE_DIR / "templates"
MAPS_DIR = BASE_DIR / "maps"
LOGS_DIR = BASE_DIR / "logs"

SCREENSHOTS_DIR.mkdir(exist_ok=True)
TEMPLATES_DIR.mkdir(exist_ok=True)
MAPS_DIR.mkdir(exist_ok=True)
LOGS_DIR.mkdir(exist_ok=True)

GAME_REGION = (0, 0, 2066, 1658)
LOGO_PIC = "logo.png"
MOUSE_PIC = "mouse.png"

HOTKEYS = {
    "toggle_inventory": "alt+e",
    "toggle_map": "tab",
    "attack": "alt+a",
    "toggle_quest": "alt+q",
}

SCREENSHOT_INTERVAL = 0.5
CLICK_INTERVAL = 0.3
MOVE_INTERVAL = 0.2

TEMPLATE_MATCH_THRESHOLD = 0.8

SHIMEN_TASKS_COUNT = 20

ZHUIGUI_NPC_COORDS = {
    "zhongkui": (100, 200),
    "yulin_left_chief": (300, 150),
}

ZHUIGUI_MAP = "朱紫国"

MERCHANT_NPC = "商会总管"

ITEM_TIANYAN = "天眼"
ITEM_QIANKUNDAI = "乾坤袋"
