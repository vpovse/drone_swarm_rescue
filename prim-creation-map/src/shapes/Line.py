
from PyQt5.QtWidgets import QGraphicsLineItem, QGraphicsItem
from PyQt5.QtCore import Qt, QLineF
from PyQt5.QtGui import QPen


class ModifiableLine(QGraphicsLineItem):
    def __init__(self, line, color):
        super().__init__(line)
        self.setFlags(QGraphicsItem.ItemIsMovable | QGraphicsItem.ItemIsSelectable | QGraphicsItem.ItemSendsGeometryChanges)
        self.setAcceptHoverEvents(True)
        self.setPen(QPen(Qt.black, 2))
        self.resizingPart = None
        self.resizing = False
        self.resize_handle_size = 8
        self.anchor_handle_size = 8

    def hoverMoveEvent(self, event):
        """Handle the resizing cursor when hovering over the edges of the line"""
        line = self.line()
        cursor_pos = event.pos()

        # Check if the cursor is within the resize handle area
        isCursorOrigin = line.x1() - self.resize_handle_size <= cursor_pos.x() <= line.x1() + self.resize_handle_size and line.y1() - self.resize_handle_size <= cursor_pos.y() <= line.y1() + self.resize_handle_size
        isCursorDest = line.x2() - self.resize_handle_size <= cursor_pos.x() <= line.x2() + self.resize_handle_size and line.y2() - self.resize_handle_size <= cursor_pos.y() <= line.y2() + self.resize_handle_size

        # Set the appropriate cursor
        if isCursorOrigin or isCursorDest:
            self.setCursor(Qt.SizeFDiagCursor)  # Bottom-right corner for resizing
        else:
            self.setCursor(Qt.SizeAllCursor)  # Default cursor

        # Set the resizing part
        if isCursorOrigin:
            self.resizingPart = "ORIGIN"
        elif isCursorDest:
            self.resizingPart = "DEST"

        super().hoverMoveEvent(event)

    def mousePressEvent(self, event):
        """Detect if the user is clicking on the resize area or moving the item"""
        if self.cursor().shape() == Qt.SizeFDiagCursor:
            self.resizing = True
        else:
            self.resizing = False
        super().mousePressEvent(event)

    def mouseMoveEvent(self, event):
        """Resize or move the line"""
        if self.resizing:
            self.resize(event.pos().x(), event.pos().y())
        else:
            # Move item
            super().mouseMoveEvent(event)

    def resize(self, x, y):
        # Resize logic based on the mouse position
        line = self.line()
        new_x1 = line.p1().x()
        new_y1 = line.p1().y()
        new_x2 = line.p2().x()
        new_y2 = line.p2().y()

        if "ORIGIN" in self.resizingPart:
            new_x1 = x
            new_y1 = y
        if "DEST" in self.resizingPart:
            new_x2 = x
            new_y2 = y

        self.setLine(QLineF(new_x1, new_y1, new_x2, new_y2))

    def mouseReleaseEvent(self, event):
        """Reset the resizing state on mouse release"""
        self.resizing = False
        super().mouseReleaseEvent(event)

    def setDest(self, x, y):
        self.resizing = True
        if self.resizingPart == None:
            self.resizingPart = "DEST"
        self.resize(x, y)

    def x1(self):
        return self.line().x1()

    def y1(self):
        return self.line().y1()

    def x2(self):
        return self.line().x2()

    def y2(self):
        return self.line().y2()
        
