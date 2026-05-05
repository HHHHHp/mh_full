import time

import config
from .operations import Operations
from .recognition import Recognition
from .pathfinding import Pathfinding


class ZhuiguiTask:
    def __init__(self, screenshot, recognition, operations, pathfinding):
        self.screenshot = screenshot
        self.recognition = recognition
        self.operations = operations
        self.pathfinding = pathfinding

    def run(self):
        while True:
            if not self.form_team():
                continue

            if not self.accept_double_exp():
                continue

            self.start_zhuigui_loop()

    def form_team(self):
        self.pathfinding.fly_to(config.ZHUIGUI_MAP)
        time.sleep(2)

        self._hide_other_players()
        time.sleep(1)

        self._click_team_button()
        time.sleep(1)

        self._click_self_in_team_panel()
        time.sleep(2)

        return True

    def _hide_other_players(self):
        pass

    def _click_team_button(self):
        team_btn = self.find_template("team_button")
        if team_btn:
            self.operations.click(*team_btn)

    def _click_self_in_team_panel(self):
        self_pos = self.find_template("self_in_team")
        if self_pos:
            self.operations.click(*self_pos)

    def accept_double_exp(self):
        zhongkui_coords = config.ZHUIGUI_NPC_COORDS["zhongkui"]
        self.pathfinding.navigate_to_coords(*zhongkui_coords)
        time.sleep(1)

        zhongkui_pos = self.find_npc("钟馗")
        if zhongkui_pos:
            self.operations.click(*zhongkui_pos)
            time.sleep(1)

        yulin_pos = self.find_npc("御林军左统领")
        if yulin_pos:
            self.operations.click(*yulin_pos)
            time.sleep(1)

        self._accept_double()
        self._accept_triple()
        time.sleep(1)

        return True

    def _accept_double(self):
        double_btn = self.find_template("accept_double")
        if double_btn:
            self.operations.click(*double_btn)

    def _accept_triple(self):
        triple_btn = self.find_template("accept_triple")
        if triple_btn:
            self.operations.click(*triple_btn)

    def start_zhuigui_loop(self):
        while True:
            if not self.accept_zhuigui_task():
                break

            task_info = self.get_task_details()
            if not task_info:
                continue

            coords = task_info.get("coords")
            if not coords:
                continue

            self._use_item(config.ITEM_TIANYAN)
            time.sleep(1)

            self.pathfinding.navigate_to_coords(*coords)
            time.sleep(2)

            self._attack_target()
            time.sleep(2)

            if not self._wait_for_fight_end():
                continue

            time.sleep(1)

    def accept_zhuigui_task(self):
        zhongkui_coords = config.ZHUIGUI_NPC_COORDS["zhongkui"]
        self.pathfinding.navigate_to_coords(*zhongkui_coords)
        time.sleep(1)

        zhongkui_pos = self.find_npc("钟馗")
        if not zhongkui_pos:
            return False

        self.operations.click(*zhongkui_pos)
        time.sleep(1)

        accept_btn = self.find_template("accept_task")
        if accept_btn:
            self.operations.click(*accept_btn)
            time.sleep(1)
            return True

        return False

    def get_task_details(self):
        text = self.recognition.ocr_region((100, 100, 500, 400))
        coords = self._extract_coords(text)

        return {
            "coords": coords
        }

    def _extract_coords(self, text):
        import re
        match = re.search(r'\((\d+),\s*(\d+)\)', text)
        if match:
            return (int(match.group(1)), int(match.group(2)))
        return None

    def _attack_target(self):
        self.operations.attack_target()

    def _use_item(self, item_name):
        pass

    def _wait_for_fight_end(self, timeout=120):
        start_time = time.time()
        while time.time() - start_time < timeout:
            if self._is_fight_ended():
                return True
            time.sleep(1)
        return False

    def _is_fight_ended(self):
        return False

    def find_npc(self, npc_name):
        result = self.recognition.find_template(f"npc_{npc_name}")
        return (result["x"], result["y"]) if result else None

    def find_template(self, template_name):
        result = self.recognition.find_template(template_name)
        return (result["x"], result["y"]) if result else None
