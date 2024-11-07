from entities.DefaultEntity import DefaultEntity
from shapes.Rectangle import ModifiableRectangle
from shapes.colors import EMPTY

from PyQt5.QtCore import QRectF


class BoxedWall(ModifiableRectangle, DefaultEntity):
    MAX = 1000
    def __init__(self, x, y, w, h):
        super().__init__(QRectF(x, y, w, h), EMPTY)

    def is_boxed_wall(self):
        return True

    def get_dict(self):
        return {
            'x': self.x(),
            'y': self.y(),
            'width': self.width(),
            'height': self.height()
        }
