import time

import config
from .operations import Operations
from .recognition import Recognition
from .pathfinding import Pathfinding


class ShimenTask:
    TASK_TYPE_ZHIYUAN = "支援"
    TASK_TYPE_SHIWEI = "示威"
    TASK_TYPE_SHOUYAO = "收妖"
    TASK_TYPE_ZHAO_YAOCAI = "找药材"
    TASK_TYPE_ZHAO_PENGREN = "找烹饪"
    TASK_TYPE_ZHAO_ZHUANGBEI = "找装备"
    TASK_TYPE_ZHAO_FUSH = "找符石"

    TASK_TYPES_SKIP = [TASK_TYPE_ZHAO_ZHUANGBEI, TASK_TYPE_ZHAO_FUSH]
    TASK_TYPES_NEED_BUY = [TASK_TYPE_ZHAO_YAOCAI, TASK_TYPE_ZHAO_PENGREN]
    TASK_TYPES_NEED_FIGHT = [TASK_TYPE_ZHIYUAN, TASK_TYPE_SHIWEI, TASK_TYPE_SHOUYAO]

    def __init__(self, screenshot, recognition: Recognition, operations, pathfinding):
        self.screenshot = screenshot
        self.recognition = recognition
        self.operations = operations
        self.pathfinding = pathfinding
        self.max_tasks = config.SHIMEN_TASKS_COUNT

    def run(self):
        completed = 0
        
        while completed < self.max_tasks:
            if not self.accept_task():
                break

            task_info = self.get_task_details()
            if not task_info:
                self.quit_task()
                continue

            task_type = task_info.get("type")
            task_coords = task_info.get("coords")

            if task_type in self.TASK_TYPES_SKIP:
                self.quit_task()
                continue

            if task_type in self.TASK_TYPES_NEED_FIGHT:
                success = self.handle_fight_task(task_type, task_coords)
            elif task_type in self.TASK_TYPES_NEED_BUY:
                success = self.handle_buy_task(task_info)
            else:
                success = False

            if success:
                completed += 1

            self.return_to_sect()
            time.sleep(1)

        return completed

    def accept_task(self):

        # 先屏幕截圖
        game_window = self.recognition.get_game_window_pic()

        # 识别下鼠标的位置
        self.operations.move_mouse_to(444, 333)



        self.operations.move_and_click(*mouse_pos)
        time.sleep(1)

        # 按F1打開任務面板
        self.operations.press_key("f1")
        time.sleep(2)

        master_pos = self.find_npc("师傅")
        if not master_pos:
            return False

        self.operations.move_and_click(*master_pos)
        time.sleep(1)

        accept_btn = self.find_accept_button()
        if accept_btn:
            self.operations.click(*accept_btn)
            time.sleep(1)
            return True

        return False

    def get_task_details(self):
        self.operations.toggle_quest_panel()
        time.sleep(1)

        text = self.recognition.ocr_region((100, 100, 500, 400))
        self.operations.toggle_quest_panel()

        task_type, coords = self._parse_task_text(text)

        return {
            "type": task_type,
            "coords": coords
        }

    def _parse_task_text(self, text):
        if self.TASK_TYPE_ZHIYUAN in text:
            return self.TASK_TYPE_ZHIYUAN, self._extract_coords(text)
        elif self.TASK_TYPE_SHIWEI in text:
            return self.TASK_TYPE_SHIWEI, self._extract_coords(text)
        elif self.TASK_TYPE_SHOUYAO in text:
            return self.TASK_TYPE_SHOUYAO, self._extract_coords(text)
        elif self.TASK_TYPE_ZHAO_YAOCAI in text:
            return self.TASK_TYPE_ZHAO_YAOCAI, self._extract_coords(text)
        elif self.TASK_TYPE_ZHAO_PENGREN in text:
            return self.TASK_TYPE_ZHAO_PENGREN, self._extract_coords(text)
        elif self.TASK_TYPE_ZHAO_ZHUANGBEI in text:
            return self.TASK_TYPE_ZHAO_ZHUANGBEI, self._extract_coords(text)
        elif self.TASK_TYPE_ZHAO_FUSH in text:
            return self.TASK_TYPE_ZHAO_FUSH, self._extract_coords(text)
        return None, None

    def _extract_coords(self, text):
        import re
        match = re.search(r'\((\d+),\s*(\d+)\)', text)
        if match:
            return (int(match.group(1)), int(match.group(2)))
        return None

    def handle_fight_task(self, task_type, coords):
        if task_type == self.TASK_TYPE_ZHIYUAN:
            return self._handle_zhiyuan(coords)
        elif task_type == self.TASK_TYPE_SHIWEI:
            return self._handle_shiwei(coords)
        elif task_type == self.TASK_TYPE_SHOUYAO:
            return self._handle_shouyao(coords)
        return False

    def _handle_zhiyuan(self, coords):
        self.pathfinding.navigate_to_coords(*coords)
        time.sleep(1)

        support_btn = self.find_template("support_button")
        if support_btn:
            self.operations.click(*support_btn)
            time.sleep(2)

        return self._wait_for_fight_end()

    def _handle_shiwei(self, coords):
        self._use_item(config.ITEM_TIANYAN)
        self.pathfinding.navigate_to_coords(*coords)
        time.sleep(1)

        self.operations.attack_target()
        time.sleep(2)

        return self._wait_for_fight_end()

    def _handle_shouyao(self, coords):
        self.pathfinding.navigate_to_coords(*coords)
        time.sleep(1)

        self.operations.attack_target()
        time.sleep(2)

        self._wait_for_second_round()
        self._use_item(config.ITEM_QIANKUNDAI)

        return self._wait_for_fight_end()

    def _wait_for_fight_end(self, timeout=120):
        start_time = time.time()
        while time.time() - start_time < timeout:
            if self._is_fight_ended():
                return True
            time.sleep(1)
        return False

    def _wait_for_second_round(self, timeout=60):
        start_time = time.time()
        while time.time() - start_time < timeout:
            if self._is_second_round():
                return True
            time.sleep(1)
        return False

    def _is_fight_ended(self):
        return False

    def _is_second_round(self):
        return False

    def handle_buy_task(self, task_info):
        task_type = task_info.get("type")
        item_name = self._get_required_item(task_type)

        self.move_to_merchant()
        self.buy_item(item_name)
        self.return_to_sect()
        self.give_item_to_master()

        return True

    def _get_required_item(self, task_type):
        if task_type == self.TASK_TYPE_ZHAO_YAOCAI:
            return "药材"
        elif task_type == self.TASK_TYPE_ZHAO_PENGREN:
            return "烹饪"
        return None

    def move_to_merchant(self):
        merchant_pos = self.find_npc(config.MERCHANT_NPC)
        if merchant_pos:
            self.pathfinding.navigate_to_coords(*merchant_pos)

    def buy_item(self, item_name):
        pass

    def give_item_to_master(self):
        master_pos = self.find_npc("师傅")
        if master_pos:
            self.operations.move_and_click(*master_pos)
            time.sleep(1)

    def return_to_sect(self):
        self.operations.press_key("f1")
        time.sleep(2)

    def quit_task(self):
        pass

    def find_npc(self, npc_name):
        result = self.recognition.find_template(f"npc_{npc_name}")
        return (result["x"], result["y"]) if result else None

    def find_accept_button(self):
        result = self.recognition.find_template("accept_button")
        return (result["x"], result["y"]) if result else None

    def find_template(self, template_name):
        result = self.recognition.find_template(template_name)
        return (result["x"], result["y"]) if result else None

    def _use_item(self, item_name):
        pass
