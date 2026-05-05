import time

from .operations import Operations
from .recognition import Recognition


class Pathfinding:
    def __init__(self, screenshot, recognition, operations):
        self.screenshot = screenshot
        self.recognition = recognition
        self.operations = operations

    def auto_walk_to(self, target_x, target_y):
        pass

    def open_minimap(self):
        self.operations.toggle_map()

    def close_minimap(self):
        self.operations.toggle_map()

    def click_on_minimap(self, x, y):
        pass

    def is_at_location(self, map_name, coords=None):
        current_map = self.recognition.get_current_map()
        if current_map != map_name:
            return False

        if coords:
            current_coords = self.recognition.get_current_coords()
            return self._coords_match(current_coords, coords)
        return True

    def fly_to(self, map_name):
        pass

    def walk_to_npc(self, npc_name):
        pass

    def navigate_to_coords(self, target_x, target_y):
        pass

    def _coords_match(self, current, target, tolerance=10):
        if current is None or target is None:
            return False
        cx, cy = current
        tx, ty = target
        return abs(cx - tx) <= tolerance and abs(cy - ty) <= tolerance

    def wait_for_arrival(self, target_x, target_y, timeout=60, check_interval=1):
        start_time = time.time()

        while time.time() - start_time < timeout:
            current_coords = self.recognition.get_current_coords()
            if self._coords_match(current_coords, (target_x, target_y)):
                return True
            time.sleep(check_interval)
        return False

    def follow_path(self, path_points):
        for point in path_points:
            if len(point) == 2:
                x, y = point
                self.navigate_to_coords(x, y)
            elif len(point) == 3:
                map_name, x, y = point
                if not self.is_at_location(map_name):
                    self.fly_to(map_name)
                self.navigate_to_coords(x, y)
            time.sleep(0.5)

    def get_path_distance(self, start, end):
        import math
        sx, sy = start
        ex, ey = end
        return math.sqrt((ex - sx) ** 2 + (ey - sy) ** 2)
