import time
from datetime import datetime
from PIL import ImageGrab, Image
from pathlib import Path

import config


class Screenshot:

    def __init__(self):
        self.screenshots_dir = config.SCREENSHOTS_DIR
        self.game_region = config.GAME_REGION

    def save_picture(self, img, filename):
        filepath = self.screenshots_dir / filename
        img.save(filepath)

    def capture(self, region=None, save=True, filename=None):
        if region is None:
            region = self.game_region
            img = ImageGrab.grab()
        else: 
            img = ImageGrab.grab(bbox=region)

        if save:
            if filename is None:
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                filename = f"screenshot_{timestamp}.png"
            filepath = self.screenshots_dir / filename
            img.save(filepath)
            return img, str(filepath)

        return img, None

    def capture_region(self, region, save=True, filename=None):
        return self.capture(region=region, save=save, filename=filename)

    def get_screenshot(self):
        img, _ = self.capture(save=False)
        return img

    def wait_for_change(self, region=None, interval=0.5, timeout=30):
        initial_img, _ = self.capture(region=region, save=False)
        start_time = time.time()

        while time.time() - start_time < timeout:
            time.sleep(interval)
            current_img, _ = self.capture(region=region, save=False)
            if not self._images_equal(initial_img, current_img):
                return True
            initial_img = current_img
        return False

    @staticmethod
    def _images_equal(img1, img2):
        import numpy as np
        arr1 = np.array(img1)
        arr2 = np.array(img2)
        return np.array_equal(arr1, arr2)

    def load_image(self, filepath):
        return Image.open(filepath)

    def get_template_path(self, template_name):
        return str(config.TEMPLATES_DIR / template_name)
