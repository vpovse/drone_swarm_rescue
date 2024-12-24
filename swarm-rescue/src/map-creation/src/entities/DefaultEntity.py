

class DefaultEntity:
    def is_boxed_wall(self):
        return False

    def is_wall(self):
        return False

    def is_character(self):
        return False

    def is_moving_character(self):
        return False

    def is_kill_zone(self):
        return False

    def is_no_com_zone(self):
        return False

    def is_no_sensor_zone(self):
        return False

    def is_return_area(self):
        return False

    def is_rescue_center(self):
        return False

    def is_drone(self):
        return False