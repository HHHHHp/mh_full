import time
import logging
from pathlib import Path

import config
from .screenshot import Screenshot
from .recognition import Recognition
from .operations import Operations
from .pathfinding import Pathfinding
from .shimen import ShimenTask
from .zhuigui import ZhuiguiTask


logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(config.LOGS_DIR / 'game_bot.log'),
        logging.StreamHandler()
    ]
)


class FlowController:
    TASK_SHIMEN = "shimen"
    TASK_ZHUIGUI = "zhuigui"
    TASK_ALL = "all"

    def __init__(self):
        self.screenshot = Screenshot()
        self.recognition = Recognition(self.screenshot)
        self.operations = Operations()
        self.pathfinding = Pathfinding(self.screenshot, self.recognition, self.operations)

        self.shimen_task = ShimenTask(
            self.screenshot, self.recognition, self.operations, self.pathfinding
        )
        self.zhuigui_task = ZhuiguiTask(
            self.screenshot, self.recognition, self.operations, self.pathfinding
        )

        self.logger = logging.getLogger(self.__class__.__name__)

    def run_task(self, task_name):
        self.logger.info(f"Starting task: {task_name}")

        try:
            if task_name == self.TASK_SHIMEN:
                return self.run_shimen()
            elif task_name == self.TASK_ZHUIGUI:
                return self.run_zhuigui()
            elif task_name == self.TASK_ALL:
                return self.run_all_tasks()
            else:
                self.logger.error(f"Unknown task: {task_name}")
                return False
        except Exception as e:
            self.logger.error(f"Task failed: {e}")
            return False

    def run_shimen(self):
        self.logger.info("Starting Shimen (Sect Mission) task...")
        completed = self.shimen_task.run()
        self.logger.info(f"Shimen task completed: {completed} missions")
        return True

    def run_zhuigui(self):
        self.logger.info("Starting Zhuigui (Ghost Catching) task...")
        self.zhuigui_task.run()
        return True

    def run_all_tasks(self):
        self.logger.info("Running all tasks in sequence...")

        self.run_shimen()
        time.sleep(5)

        self.run_zhuigui()

        return True

    def login(self):
        self.logger.info("Login process not implemented - requires user interaction")
        pass

    def check_game_status(self):
        screenshot = self.screenshot.get_screenshot()
        return screenshot is not None

    def wait_for_game_ready(self, timeout=60):
        self.logger.info("Waiting for game to be ready...")
        start_time = time.time()

        while time.time() - start_time < timeout:
            if self.check_game_status():
                self.logger.info("Game is ready")
                return True
            time.sleep(2)

        self.logger.warning("Game ready timeout")
        return False
