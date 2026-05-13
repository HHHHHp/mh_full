import time
import pyautogui

import config
from .recognition import Recognition
from .screenshot import Screenshot
    


class Operations:
    def __init__(self):
        self.click_interval = config.CLICK_INTERVAL
        self.move_interval = config.MOVE_INTERVAL
        self.game_region = config.GAME_REGION
        self.screenshot = Screenshot()
        self.recognition = Recognition(self.screenshot)

    def click(self, x, y, button="left", clicks=1, duration=0.1):
        pyautogui.click(x=x, y=y, button=button, clicks=clicks, duration=duration)
        time.sleep(self.click_interval)

    def double_click(self, x, y, button="left"):
        self.click(x, y, button=button, clicks=2)

    def right_click(self, x, y):
        self.click(x, y, button="right")

    def move_rel(self, x, y, duration=None):
        pyautogui.moveRel(x, y, duration=duration)

    def move_mouse_to(self, target_x, target_y, duration=0.2):
        cnt = 1
        while True:
            mouse_pos = self.recognition.get_mouse_pos()
            x, y = mouse_pos.get("x"), mouse_pos.get("y")
           
            # 鼠标中心点坐标
            # mouse_x = x - 18
            # mouse_y = y - 18
            mouse_x = x
            mouse_y = y

            rel_distance = (mouse_x - target_x) ** 2 + (mouse_y - target_y) ** 2
            threshold = 5
            if rel_distance > 500:
                print("鼠标需移动距离：{} 鼠标坐标:{}, {}".format(rel_distance, mouse_x, mouse_y))

            # if rel_distance > 1000 ** 2 + 800 ** 2:
            #     print("鼠标移动距离超过阈值")
            #     continue

            print("rel_distance:", rel_distance)
            if rel_distance <= threshold:
                break

            # if mouse_x == 10000 or mouse_y == 10000:
            #     return False

            rel_x = target_x - mouse_x
            rel_y = target_y - mouse_y

            if abs(rel_x) > 500:
                rel_x = rel_x / 2
                print("鼠标移动x轴减半")
            if abs(rel_y) > 300:
                rel_y = rel_y / 2
                print("鼠标移动y轴减半")


            need_slow = (target_x < 100 and rel_x * -1 > 100) \
                        or (target_x > 930 and rel_x > 100) \
                        or (target_y < 180 and rel_y * -1 > 50) \
                        or (target_y > 700 and rel_y > 50)
            if need_slow:
                print("需要降低移动速度")
                duration = 0.8

            # 移动到模板位置
            self.move_rel(rel_x, rel_y, duration=duration)
            cnt += 1

    def move_to(self, x, y, duration=0.2):
        pyautogui.moveTo(x=x, y=y, duration=duration)
        time.sleep(self.move_interval)

    def move_and_click(self, x, y, button="left"):
        self.move_to(x, y)
        self.click(x, y, button=button)

    def drag(self, start_x, start_y, end_x, end_y, duration=0.5):
        pyautogui.moveTo(start_x, start_y)
        time.sleep(0.1)
        pyautogui.drag(end_x - start_x, end_y - start_y, duration=duration)
        time.sleep(self.click_interval)

    def scroll(self, clicks, x=None, y=None):
        if x is None or y is None:
            pyautogui.scroll(clicks)
        else:
            pyautogui.scroll(clicks, x=x, y=y)

    def press_key(self, key):
        pyautogui.press(key)
        time.sleep(self.click_interval)

    def press_hotkey(self, *keys):
        pyautogui.hotkey(*keys)
        time.sleep(self.click_interval)

    def hold_key(self, key, duration=1):
        pyautogui.keyDown(key)
        time.sleep(duration)
        pyautogui.keyUp(key)

    def type_text(self, text, interval=0.05):
        pyautogui.typewrite(text, interval=interval)

    def get_mouse_position(self):
        return pyautogui.position()

    def is_mouse_in_region(self, region):
        x, y = self.get_mouse_position()
        rx, ry, rw, rh = region
        return rx <= x <= rx + rw and ry <= y <= ry + rh

    def wait_for_clickable(self, x, y, timeout=30, check_interval=0.5):
        import time
        start_time = time.time()

        while time.time() - start_time < timeout:
            if self.is_mouse_in_region(self.game_region):
                return True
            time.sleep(check_interval)
        return False

    def toggle_inventory(self):
        self.press_hotkey("alt", "e")

    def toggle_map(self):
        self.press_key("tab")

    def attack_target(self):
        self.press_hotkey("alt", "a")

    def toggle_quest_panel(self):
        self.press_hotkey("alt", "q")

    def use_skill(self, skill_key):
        self.press_key(skill_key)

    def use_item(self, item_name):
        pass

    def select_target_at(self, x, y):
        self.move_and_click(x, y)
        self.attack_target()

    def close_dialog(self):
        self.press_key("esc")

    def confirm(self):
        self.press_key("enter")
