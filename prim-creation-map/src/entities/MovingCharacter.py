from entities.DefaultEntity import DefaultEntity
from shapes.Line import ModifiableLine
from shapes.colors import YELLOW

from PyQt5.QtCore import QLineF


class MovingCharacter(ModifiableLine, DefaultEntity):
    MAX = 1000
    def __init__(self, x1, y1, x2, y2):
        super().__init__(QLineF(x1, y1, x2, y2), YELLOW)

    def is_moving_character(self):
        return True

    def get_dict(self):
        return {
            "x": self.x1(),
            "y": self.y1(),
            "path" : {
                "x": self.x2(),
                "y": self.y2()
            }
        }
