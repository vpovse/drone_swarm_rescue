import sys
from PyQt5.QtWidgets import QApplication, QMainWindow, QToolBar, QAction, QActionGroup, QLineEdit, QWidget
from PyQt5.QtGui import QIcon

from DrawArea import DrawArea

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("App with Toolbar")
        self.setGeometry(100, 100, 800, 600)

        self.add_toolbar()

        widget = QWidget()
        widget.setStyleSheet("background-color: #f0f000")
        self.setCentralWidget(widget)

        self.draw_area = DrawArea("Name", parent=widget)




    def add_toolbar(self):
        # Initialize the toolbar
        self.toolbar = QToolBar("Main Toolbar")
        self.addToolBar(self.toolbar)

        # Store currently active action
        self.active_action = None

        # Section: File operations
        self.add_toolbar_action("Save", "icons/save.png", self.save_action, "Ctrl+S", "Save your progress")
        self.add_toolbar_action("Clear", "icons/clear.png", self.clear_action, "Ctrl+C", "Clear the workspace")
        self.add_toolbar_action("Add File", "icons/add_file.png", self.add_file_action, "Ctrl+N", "Add a new file")
        self.add_toolbar_action("Import", "icons/import.png", self.import_action, "Ctrl+I", "Import a file")
        self.add_toolbar_action("Export", "icons/export.png", self.export_action, "Ctrl+E", "Export your work")

        self.toolbar.addSeparator()

        # Section: Layout adjustments
        self.add_toolbar_action("Width_minus", "icons/minus.png", self.min_width_action, None, "Increment the width")
        width_line_edit = QLineEdit("0")
        width_line_edit.setMaximumWidth(50)
        self.toolbar.addWidget(width_line_edit)
        self.add_toolbar_action("Width_plus", "icons/plus.png", self.add_width_action, None, "Decrement the width")
        self.add_toolbar_action("Height_minus", "icons/minus.png", self.min_height_action, None, "Increment the height")
        height_line_edit = QLineEdit("0")
        height_line_edit.setMaximumWidth(50)
        self.toolbar.addWidget(height_line_edit)
        self.add_toolbar_action("Height_plus", "icons/plus.png", self.add_height_action, None, "Decrement the height")
        self.add_toolbar_action("Fit All", "icons/fit_all.png", self.fit_all_action, None, "Fit everything into view")

        self.toolbar.addSeparator()

        # Section: Add walls (exclusive group)
        self.wall_action_group = QActionGroup(self)
        self.wall_action_group.setExclusive(True)
        
        self.add_toolbar_action("Simple Wall", "icons/simple_wall.png", self.add_simple_wall_action, "Ctrl+Shift+S", "Add a simple wall", self.wall_action_group)
        self.add_toolbar_action("Square Wall", "icons/square_wall.png", self.add_square_wall_action, "Ctrl+Shift+Q", "Add a square wall", self.wall_action_group)

        # Section: Add people or drones
        self.add_toolbar_action("Add Person", "icons/person.png", self.add_person_action, "Ctrl+P", "Add a person", self.wall_action_group)
        self.add_toolbar_action("Add Drone", "icons/drone.png", self.add_drone_action, "Ctrl+D", "Add a drone", self.wall_action_group)

        # Section: Add zones
        self.add_toolbar_action("Hospital", "icons/rescue_zone.png", self.add_hospital_action, "Ctrl+H", "Add a hospital zone", self.wall_action_group)
        self.add_toolbar_action("Garage", "icons/return_zone.png", self.add_garage_action, "Ctrl+G", "Add a garage zone", self.wall_action_group)

        # Section: Add special zones
        self.add_toolbar_action("Malus", "icons/kill_zone.png", self.add_malus_action, "Ctrl+M", "Add a malus zone", self.wall_action_group)
        self.add_toolbar_action("Sensorless", "icons/no_sensor_zone.png", self.add_sensorless_action, "Ctrl+S", "Add a sensorless zone", self.wall_action_group)
        self.add_toolbar_action("Comles", "icons/no_com_zone.png", self.add_comles_action, "Ctrl+L", "Add a comles zone", self.wall_action_group)

    def add_toolbar_action(self, name, icon_path, callback, shortcut=None, tooltip="TODO", action_group=None):
        """Helper method to add an action to the toolbar."""
        action = QAction(QIcon(icon_path), name, self)
        action.triggered.connect(lambda: self.activate_action(action, name, callback))
        action.setToolTip(tooltip)
        if shortcut:
            action.setShortcut(shortcut)
        if action_group:
            action.setCheckable(True)
            action_group.addAction(action)
        self.toolbar.addAction(action)

    def activate_action(self, action, name, callback):
        """Activate a toolbar action and update the UI."""
        print(f"Activating action: {name}")
        if self.active_action:
            self.active_action.setChecked(False)  # Uncheck the previous action
        action.setChecked(True)
        self.active_action = action
        callback()

    # Placeholder methods for each action
    def save_action(self):
        print("Save action triggered")

    def clear_action(self):
        print("Clear action triggered")

    def add_file_action(self):
        print("Add file action triggered")

    def export_action(self):
        print("Export action triggered")

    def import_action(self):
        print("Import action triggered")

    def adjust_width_action(self):
        print("Adjust width action triggered")

    def adjust_height_action(self):
        print("Adjust height action triggered")

    def fit_all_action(self):
        print("Fit all action triggered")

    def add_simple_wall_action(self):
        print("Add simple wall action triggered")

    def add_square_wall_action(self):
        print("Add square wall action triggered")

    def add_person_action(self):
        print("Add person action triggered")

    def add_drone_action(self):
        print("Add drone action triggered")

    def add_hospital_action(self):
        print("Add hospital action triggered")

    def add_garage_action(self):
        print("Add garage action triggered")

    def add_malus_action(self):
        print("Add malus action triggered")

    def add_sensorless_action(self):
        print("Add sensorless action triggered")

    def add_comles_action(self):
        print("Add comles action triggered")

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
