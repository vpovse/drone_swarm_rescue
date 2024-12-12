from entities.DefaultEntity import DefaultEntity
from shapes.Line import ModifiableLine
from shapes.colors import YELLOW_TRANS

from PyQt5.QtCore import QLineF


class MovingCharacter(ModifiableLine, DefaultEntity):
    MAX = 1000
    def __init__(self, x1, y1, x2, y2):
        x1 = int(x1)
        y1 = int(y1)
        x2 = int(x2)
        y2 = int(y2)
        super().__init__(QLineF(x1, y1, x2, y2), YELLOW_TRANS)

    def is_moving_character(self):
        return True

    def get_dict(self):
        return {
            "x": int(self.x1()),
            "y": int(self.y1()),
            "path" : {
                "x": int(self.x2()),
                "y": int(self.y2())
            },
            "width" : 0,
            "height" : 0
        }
