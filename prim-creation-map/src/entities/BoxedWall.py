from entities.DefaultEntity import DefaultEntity
from shapes.Rectangle import ModifiableRectangle
from shapes.colors import EMPTY

from PyQt5.QtCore import QRectF


class BoxedWall(ModifiableRectangle, DefaultEntity):
    MAX = 1000
    def __init__(self, x, y, w, h):
        x = int(x)
        y = int(y)
        w = int(w)
        h = int(h)
        super().__init__(QRectF(x, y, w, h), EMPTY, border=True)

    def is_boxed_wall(self):
        return True

    def get_dict(self):
        # The origin is in the center only for the boxed wall
        return {
            'x': int(self.x() - self.width() / 2),
            'y': int(self.y() - self.height() / 2),
            'width': int(self.width()),
            'height': int(self.height())
        }
