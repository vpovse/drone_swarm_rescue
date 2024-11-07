from PyQt5.QtWidgets import QGraphicsEllipseItem, QGraphicsItem
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QPen, QBrush


class ModifiablePoint(QGraphicsEllipseItem):
    def __init__(self, ellipse, color):
        super().__init__(ellipse)
        self.setFlags(QGraphicsItem.ItemIsMovable | QGraphicsItem.ItemIsSelectable | QGraphicsItem.ItemSendsGeometryChanges)
        self.setAcceptHoverEvents(True)
        self.setPen(QPen(Qt.black, 2))
        self.setBrush(QBrush(color))

    def hoverMoveEvent(self, event):
        """Handle the resizing cursor when hovering over the edges of the rectangle"""


        self.setCursor(Qt.SizeAllCursor)

        super().hoverMoveEvent(event)

    def mouseMoveEvent(self, event):
        """Resize or move the rectangle"""
        super().mouseMoveEvent(event)

    def mouseReleaseEvent(self, event):
        """Reset the resizing state on mouse release"""
        super().mouseReleaseEvent(event)

    def setDest(self, x, y):
        self.setPos(x, y)

