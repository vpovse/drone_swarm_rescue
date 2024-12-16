from entities.DefaultEntity import DefaultEntity
from shapes.Line import ModifiableLine
from shapes.colors import BLACK

from PyQt5.QtCore import QLineF


class Wall(ModifiableLine, DefaultEntity):
    MAX = 1000
    def __init__(self, x1, y1, x2, y2):
        x1 = int(x1)
        y1 = int(y1)
        x2 = int(x2)
        y2 = int(y2)
        super().__init__(QLineF(x1, y1, x2, y2), BLACK)


    def is_wall(self):
        return True

    def get_dict(self):
        x = max(self.x1(), self.x2())
        y = max(self.y1(), self.y2())
        width = int(self.x1() - self.x2())
        height = int(self.y1() - self.y2())

        return {
            "x": int(x - width / 2),
            "y": int(y - height / 2),
            "width" : width,
            "height" : height
        }