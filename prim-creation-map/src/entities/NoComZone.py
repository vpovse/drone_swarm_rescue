from entities.DefaultEntity import DefaultEntity
from shapes.Rectangle import ModifiableRectangle
from shapes.colors import YELLOW

from PyQt5.QtCore import QRectF

class NoComZone(ModifiableRectangle, DefaultEntity):
    MAX = 1
    def __init__(self, x, y, w, h):
        super().__init__(QRectF(x, y, w, h), YELLOW)

    def is_no_com_zone(self):
        return True

    def get_dict(self):
        return {
            "x": self.x(),
            "y": self.y(),
            "width": self.width(),
            "height": self.height()
        }