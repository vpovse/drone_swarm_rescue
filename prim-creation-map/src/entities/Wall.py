from entities.DefaultEntity import DefaultEntity
from shapes.Line import ModifiableLine
from shapes.colors import BLACK

from PyQt5.QtCore import QLineF


class Wall(ModifiableLine, DefaultEntity):
    def __init__(self, x1, y1, x2, y2):
        MAX = 1000
        super().__init__(QLineF(x1, y1, x2, y2), BLACK)


    def is_wall(self):
        return True

    def get_dict(self):
        return {
            "x1": self.x1(),
            "y1": self.y1(),
            "x2": self.x2(),
            "y2": self.y2()
        }