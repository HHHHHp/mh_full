import cv2
import numpy as np
from PIL import Image
from pathlib import Path

import config


class Recognition:
    def __init__(self, screenshot):
        self.screenshot = screenshot
        self.threshold = config.TEMPLATE_MATCH_THRESHOLD

    def find_template(self, template_name, region=None, confidence=None):
        if confidence is None:
            confidence = self.threshold

        template_path = self.screenshot.get_template_path(template_name)
        if not Path(template_path).exists():
            return None

        screenshot_img = self.screenshot.get_screenshot()
        screenshot_cv = self._pil_to_cv2(screenshot_img)

        if region:
            x, y, w, h = region
            screenshot_cv = screenshot_cv[y:y+h, x:x+w]

        template_cv = cv2.imread(template_path)
        if template_cv is None:
            return None

        result = cv2.matchTemplate(screenshot_cv, template_cv, cv2.TM_CCOEFF_NORMED)
        min_val, max_val, min_loc, max_loc = cv2.minMaxLoc(result)

        if max_val >= confidence:
            template_h, template_w = template_cv.shape[:2]
            return {
                "x": max_loc[0] + (template_w // 2),
                "y": max_loc[1] + (template_h // 2),
                "confidence": max_val,
                "region_offset": region
            }
        return None

    def find_all_templates(self, template_name, region=None, confidence=None):
        if confidence is None:
            confidence = self.threshold

        template_path = self.screenshot.get_template_path(template_name)
        if not Path(template_path).exists():
            return []

        screenshot_img = self.screenshot.get_screenshot()
        screenshot_cv = self._pil_to_cv2(screenshot_img)

        if region:
            x, y, w, h = region
            screenshot_cv = screenshot_cv[y:y+h, x:x+w]

        template_cv = cv2.imread(template_path)
        if template_cv is None:
            return []

        result = cv2.matchTemplate(screenshot_cv, template_cv, cv2.TM_CCOEFF_NORMED)
        locations = np.where(result >= confidence)

        matches = []
        template_h, template_w = template_cv.shape[:2]

        for pt in zip(*locations[::-1]):
            matches.append({
                "x": pt[0] + (template_w // 2),
                "y": pt[1] + (template_h // 2),
                "confidence": result[pt[1], pt[0]]
            })

        return matches

    def ocr_region(self, region, lang="eng+chi_sim"):
        from PIL import Image
        import pytesseract

        screenshot_img = self.screenshot.get_screenshot()
        x, y, w, h = region
        region_img = screenshot_img.crop((x, y, x+w, y+h))

        text = pytesseract.image_to_string(region_img, lang=lang)
        return text.strip()

    def get_current_map(self):
        return None

    def get_current_coords(self):
        return None

    def recognize_text_in_image(self, image_path=None, lang="eng+chi_sim"):
        from PIL import Image
        import pytesseract

        if image_path:
            img = Image.open(image_path)
        else:
            img = self.screenshot.get_screenshot()

        text = pytesseract.image_to_string(img, lang=lang)
        return text.strip()

    def is_color_present(self, region, target_color, tolerance=30):
        screenshot_img = self.screenshot.get_screenshot()
        x, y, w, h = region
        region_img = screenshot_img.crop((x, y, x+w, y+h))

        img_arr = np.array(region_img)

        target_color = np.array(target_color)

        distance = np.sqrt(np.sum((img_arr - target_color) ** 2, axis=2))
        return np.any(distance < tolerance)

    def wait_for_template(self, template_name, timeout=30, interval=0.5, region=None):
        import time
        start_time = time.time()

        while time.time() - start_time < timeout:
            result = self.find_template(template_name, region=region)
            if result:
                return result
            time.sleep(interval)
        return None

    @staticmethod
    def _pil_to_cv2(pil_image):
        return cv2.cvtColor(np.array(pil_image), cv2.COLOR_RGB2BGR)

    @staticmethod
    def _cv2_to_pil(cv2_image):
        return Image.fromarray(cv2.cvtColor(cv2_image, cv2.COLOR_BGR2RGB))
