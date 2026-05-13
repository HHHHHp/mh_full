import re
import cv2
import numpy as np
from PIL import Image
from pathlib import Path
from modules import Screenshot
import config
import time

LOGO_TEMP = cv2.imread(str(config.TEMPLATES_DIR / config.LOGO_PIC))
MOUSE_TEMP = cv2.imread(str(config.TEMPLATES_DIR / config.MOUSE_PIC))


class Recognition:
    def __init__(self, screenshot: Screenshot):
        self.screenshot = screenshot
        self.threshold = config.TEMPLATE_MATCH_THRESHOLD

    def get_mouse_pos(self, game_window=None):
        if not game_window:
            game_window = self.get_game_window_pic()
        return self.find_template(template_cv=MOUSE_TEMP, origin_picture=game_window,use_downscale=False)

    def get_game_window_pic(self):
        t1 = time.time()

        # 先截图桌面
        desk_shot, _ = self.screenshot.capture(save=False)

        # 再识别游戏logo位置
        res = self.find_template(template_cv=LOGO_TEMP, origin_picture=desk_shot)
        print(f"识别游戏logo耗时: {time.time()-t1} 秒")
        x = res.get("x")
        y = res.get("y")
        confidence = res.get("confidence")
        region_offset = res.get("region_offset")
        print(x, y, confidence, region_offset)

        region = (x-21, y-27, x+2049, y+1629)
        # 再从桌面截图中提取游戏窗口区域并保存 从桌面截图中提取游戏窗口区域并保存
        game_window_pic = self.cut_picture(region=region, origin_picture=desk_shot)
        # 保存图片
        self.screenshot.save_picture(game_window_pic, "game_window.png")
        print(f"识别游戏窗口耗时: {time.time()-t1} 秒")
        return game_window_pic

    def cut_picture(self, region, origin_picture):
        return origin_picture.crop(region)


    def find_template(self, template_cv, origin_picture=None, region=None, confidence=None, use_downscale=True, scale_factor=0.5):
        if confidence is None:
            confidence = self.threshold
        if origin_picture is None:
            screenshot_img = self.screenshot.get_screenshot()
        else:
            screenshot_img = origin_picture
        screenshot_cv = self._pil_to_cv2(screenshot_img)

        if region:
            x, y, w, h = region
            screenshot_cv = screenshot_cv[y:y+h, x:x+w]
            region_offset = region
        else:
            region_offset = None

        template_h, template_w = template_cv.shape[:2]
        search_padding = 5
        
        if use_downscale and scale_factor < 1.0:
            screenshot_cv_down = cv2.resize(screenshot_cv, None, fx=scale_factor, fy=scale_factor, interpolation=cv2.INTER_AREA)
            template_cv_down = cv2.resize(template_cv, None, fx=scale_factor, fy=scale_factor, interpolation=cv2.INTER_AREA)
            
            result = cv2.matchTemplate(screenshot_cv_down, template_cv_down, cv2.TM_CCOEFF_NORMED)
            min_val, max_val, min_loc, max_loc = cv2.minMaxLoc(result)
            
            downscale_confidence = 1.0 - scale_factor * 0.2
            if max_val >= downscale_confidence:
                coarse_x = round(max_loc[0] / scale_factor)
                coarse_y = round(max_loc[1] / scale_factor)
                
                search_x_start = max(0, coarse_x - search_padding)
                search_y_start = max(0, coarse_y - search_padding)
                search_x_end = min(screenshot_cv.shape[1] - template_w, coarse_x + search_padding)
                search_y_end = min(screenshot_cv.shape[0] - template_h, coarse_y + search_padding)
                
                if search_x_start <= search_x_end and search_y_start <= search_y_end:
                    search_region = screenshot_cv[search_y_start:search_y_end+template_h, search_x_start:search_x_end+template_w]
                    result = cv2.matchTemplate(search_region, template_cv, cv2.TM_CCOEFF_NORMED)
                    min_val, max_val, min_loc, max_loc = cv2.minMaxLoc(result)
                    max_loc = (search_x_start + max_loc[0], search_y_start + max_loc[1])
                else:
                    max_loc = (coarse_x, coarse_y)
            else:
                result = cv2.matchTemplate(screenshot_cv, template_cv, cv2.TM_CCOEFF_NORMED)
                min_val, max_val, min_loc, max_loc = cv2.minMaxLoc(result)
        else:
            result = cv2.matchTemplate(screenshot_cv, template_cv, cv2.TM_CCOEFF_NORMED)
            min_val, max_val, min_loc, max_loc = cv2.minMaxLoc(result)

        if max_val >= confidence:
            return {
                "x": max_loc[0] + (template_w // 2) + (region[0] if region else 0),
                "y": max_loc[1] + (template_h // 2) + (region[1] if region else 0),
                "confidence": max_val,
                "region_offset": region_offset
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
