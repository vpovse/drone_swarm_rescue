import sys
from PyQt5.QtWidgets import QApplication, QMainWindow, QToolBar, QAction, QActionGroup, QLineEdit, QWidget, QShortcut
from PyQt5.QtGui import QIcon

from DrawArea import DrawArea


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("App with Toolbar")
        self.setGeometry(100, 100, 800, 600)

        self.add_toolbar()

        widget = QWidget()
        widget.setStyleSheet("background-color: #ffffff")
        self.setCentralWidget(widget)

        self.draw_area = DrawArea("Name", parent=widget)
        self.width_line_edit.setText(str(int(self.draw_area.get_width())))
        self.height_line_edit.setText(str(int(self.draw_area.get_height())))

    def add_toolbar(self):
        # Initialize the toolbar
        self.toolbar = QToolBar("Main Toolbar")
        self.addToolBar(self.toolbar)

        # Store currently active action
        self.active_action = None

        # Section: File operations
        self.add_toolbar_action("Save", "images/icons/save.png", self.save_action, "Ctrl+S", "Save your progress")
        self.add_toolbar_action("Clear", "images/icons/clear.png", self.clear_action, "Ctrl+C", "Clear the workspace")
        self.add_toolbar_action("Export", "images/icons/export.png", self.export_action, "Ctrl+E", "Export your work")

        self.toolbar.addSeparator()

        # Section: Layout adjustments
        line_edit_width = 100
        # self.add_toolbar_action("Width_minus", "images/icons/minus.png", self.min_width_action, None, "Increment the width")
        self.width_line_edit = QLineEdit("0")
        self.width_line_edit.setMaximumWidth(line_edit_width)
        self.width_line_edit.textChanged.connect(lambda w : self.setNewScene(w=w))
        self.toolbar.addWidget(self.width_line_edit)
        # self.add_toolbar_action("Width_plus", "images/icons/plus.png", self.add_width_action, None, "Decrement the width")
        # self.add_toolbar_action("Height_minus", "images/icons/minus.png", self.min_height_action, None, "Increment the height")
        self.height_line_edit = QLineEdit("0")
        self.height_line_edit.setMaximumWidth(line_edit_width)
        self.height_line_edit.textChanged.connect(lambda h : self.setNewScene(h=h))
        self.toolbar.addWidget(self.height_line_edit)
        # self.add_toolbar_action("Height_plus", "images/icons/plus.png", self.add_height_action, None, "Decrement the height")
        self.add_toolbar_action("Fit All", "images/icons/fit_all.png", self.fit_all_action, None, "Fit everything into view")

        self.toolbar.addSeparator()

        # Section: Add walls (exclusive group)
        self.wall_action_group = QActionGroup(self)
        self.wall_action_group.setExclusive(True)
        
        self.add_toolbar_action("Simple Wall", "images/icons/simple_wall.png", self.add_simple_wall_action, "Ctrl+Shift+S", "Add a simple wall", self.wall_action_group)
        self.add_toolbar_action("Square Wall", "images/icons/square_wall.png", self.add_square_wall_action, "Ctrl+Shift+Q", "Add a square wall", self.wall_action_group)

        # Section: Add people or drones
        self.add_toolbar_action("Add Person", "images/icons/person.png", self.add_person_action, "Ctrl+P", "Add a person", self.wall_action_group)
        self.add_toolbar_action("Add Drone", "images/icons/drone.png", self.add_drone_action, "Ctrl+D", "Add a drone", self.wall_action_group)

        # Section: Add zones
        self.add_toolbar_action("Rescue Center", "images/icons/rescue_zone.png", self.add_rescue_center, "Ctrl+H", "Add a rescue center", self.wall_action_group)
        self.add_toolbar_action("Return Zone", "images/icons/return_zone.png", self.add_return_area, "Ctrl+G", "Add a return zone", self.wall_action_group)

        # Section: Add special zones
        self.add_toolbar_action("Malus", "images/icons/kill_zone.png", self.add_kill_zone, "Ctrl+M", "Add a malus zone", self.wall_action_group)
        self.add_toolbar_action("Sensorless", "images/icons/no_sensor_zone.png", self.add_sensorless_action, "Ctrl+S", "Add a sensorless zone", self.wall_action_group)
        self.add_toolbar_action("Comles", "images/icons/no_com_zone.png", self.add_no_com_zone, "Ctrl+L", "Add a comles zone", self.wall_action_group)

    def add_toolbar_action(self, name, icon_path, callback, shortcut=None, tooltip="TODO", action_group=None):
        """Helper method to add an action to the toolbar."""
        action = QAction(QIcon(icon_path), name, self)
        action.triggered.connect(lambda: self.activate_action(action, name, callback))
        if shortcut:
            tooltip += f" ({shortcut})"
            action.setShortcut(shortcut)
        if action_group:
            action.setCheckable(True)
            action_group.addAction(action)

        action.setToolTip(tooltip)
        self.toolbar.addAction(action)

    def activate_action(self, action, name, callback):
        """Activate a toolbar action and update the UI."""
        print(f"Activating action: {name}")
        if self.active_action:
            self.active_action.setChecked(False)  # Uncheck the previous action
        action.setChecked(True)
        self.active_action = action
        callback()


    def setNewScene(self, w : int = None, h : int = None):
        if not w:
            w = self.draw_area.sceneRect().width()
        if not h:
            h = self.draw_area.sceneRect().height()
        print(w, h)

        try:
            w, h = int(w), int(h)
        except ValueError:
            print("Invalid width or height")
            return

        self.draw_area.setSceneRect(0, 0, w, h)
        self.draw_area.resize(int(w * 1.01), int(h * 1.01))

    # Placeholder methods for each action
    def setChosenEntity(self, name):
        self.draw_area.chosen_entity = name

    def save_action(self):
        self.draw_area.save()

    def clear_action(self):
        self.draw_area.clear()

    def export_action(self):
        self.draw_area.export()

    def adjust_width_action(self):
        print("Adjust width action triggered")

    def adjust_height_action(self):
        print("Adjust height action triggered")

    def fit_all_action(self):
        self.setNewScene(w=self.width(), h=self.height() - self.toolbar.height())

    def add_simple_wall_action(self):
        self.setChosenEntity("walls")

    def add_square_wall_action(self):
        self.setChosenEntity("boxes")

    def add_person_action(self):
        self.setChosenEntity("persons")

    def add_drone_action(self):
        self.setChosenEntity("drones")

    def add_rescue_center(self):
        self.setChosenEntity("rescue_center")

    def add_return_area(self):
        self.setChosenEntity("return_area")

    def add_kill_zone(self):
        self.setChosenEntity("kill_zone")

    def add_sensorless_action(self):
        self.setChosenEntity("no_gps_zone")

    def add_no_com_zone(self):
        self.setChosenEntity("no_com_zone")

    def min_width_action(self):
        print("Decrement the width")

    def add_width_action(self):
        print("Increment the width")

    def min_height_action(self):
        print("Decrement the height")

    def add_height_action(self):
        print("Increment the height")


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec_())
