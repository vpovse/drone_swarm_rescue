import os
import sys
from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QVBoxLayout, QWidget, QPushButton,
    QHBoxLayout, QCheckBox, QLabel, QListView, QWizard, QWizardPage, QAbstractItemView,
    QTableWidget, QTableWidgetItem, QListWidget, QLineEdit, QSplitter
)
from PyQt5.QtCore import QStringListModel, Qt

from MapCreator import MapCreator
from simu.jinja_launcher import render_launcher

class DroneSimulatorApp(QMainWindow):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("Drone Simulation Manager")
        self.setGeometry(100, 100, 800, 600)

        self.showMaximized()

        self.central_widget = QWidget()
        self.setCentralWidget(self.central_widget)

        splitter = QSplitter(Qt.Orientation.Horizontal)


        # Drone Code List
        drone_layout = QVBoxLayout()
        self.drone_list = QListWidget()
        self.refresh_drone_list()
        drone_layout.addWidget(QLabel("Select Drone Code:"))
        drone_layout.addWidget(self.drone_list)

        # All Maps Table
        maps_layout = QVBoxLayout()
        self.all_maps_table = QTableWidget()
        self.all_maps_table.setColumnCount(3)
        self.all_maps_table.setHorizontalHeaderLabels(["Map Name", "", ""])
        maps_layout.addWidget(QLabel("Available Maps:"))
        maps_layout.addWidget(self.all_maps_table)

        self.refresh_map_list()

        # Buttons for Map Management
        self.add_new_map_button = QPushButton("Create New Map")
        self.add_new_map_button.clicked.connect(self.create_new_map)
        maps_layout.addWidget(self.add_new_map_button)

        self.add_new_map_button = QPushButton("Refresh lists")
        self.add_new_map_button.clicked.connect(self.refresh_all_lists)
        maps_layout.addWidget(self.add_new_map_button)

        # Selected Maps ListView (instead of QTableWidget)
        selected_layout = QVBoxLayout()
        self.selected_maps_list_view = QListView()
        self.selected_maps_model = QStringListModel()
        self.selected_maps_list_view.setModel(self.selected_maps_model)
        self.selected_maps_list_view.setSelectionMode(QAbstractItemView.SingleSelection)
        self.selected_maps_list_view.setEditTriggers(QAbstractItemView.NoEditTriggers)
        selected_layout.addWidget(QLabel("Selected Maps:"))
        selected_layout.addWidget(self.selected_maps_list_view)

        # Buttons for Map Management
        button_layout = QHBoxLayout()

        self.add_map_button = QPushButton("Clear selected maps")
        self.add_map_button.clicked.connect(self.clear_selected_maps)
        button_layout.addWidget(self.add_map_button)

        selected_layout.addLayout(button_layout)

        # Selected Map Settings
        self.selected_map_settings_layout = QVBoxLayout()

        self.random_events_checkbox = QCheckBox("Disable Random Events")
        self.selected_map_settings_layout.addWidget(self.random_events_checkbox)

        self.stop_at_crash_checkbox = QCheckBox("Stop at the first crash")
        self.selected_map_settings_layout.addWidget(self.stop_at_crash_checkbox)

        self.hide_output_checkbox = QCheckBox("Hide the terminal output")
        self.selected_map_settings_layout.addWidget(self.hide_output_checkbox)

        self.save_stats_checkbox = QCheckBox("Save stats to a file")
        self.selected_map_settings_layout.addWidget(self.save_stats_checkbox)

        self.capture_video_checkbox = QCheckBox("Capture video of the simulation")
        self.selected_map_settings_layout.addWidget(self.capture_video_checkbox)

        selected_layout.addLayout(self.selected_map_settings_layout)

        # Run Simulation Button
        self.run_simulation_button = QPushButton("Run Simulation")
        self.run_simulation_button.clicked.connect(self.run_simulation)
        selected_layout.addWidget(self.run_simulation_button)

        drone_widget = QWidget()
        drone_widget.setLayout(drone_layout)
        maps_widget = QWidget()
        maps_widget.setLayout(maps_layout)
        selected_widget = QWidget()
        selected_widget.setLayout(selected_layout)

        splitter.addWidget(drone_widget)
        splitter.addWidget(maps_widget)
        splitter.addWidget(selected_widget)

        layout = QVBoxLayout()
        layout.addWidget(splitter)
        self.central_widget.setLayout(layout)

        # Set up key event for deleting map when Suppr is pressed
        self.selected_maps_list_view.keyPressEvent = self.handle_key_press


    def refresh_drone_list(self):
        self.drone_list.clear()
        drone_dir = "../swarm_rescue/solutions/"
        if not os.path.exists(drone_dir):
            raise("drones directory does not exist")
        for file in os.listdir(drone_dir):
            # file.startswith("Drone_") and TODO
            if file.endswith(".py"):
                self.drone_list.addItem(file)

    def refresh_map_list(self):
        self.all_maps_table.setRowCount(0)  # Clear existing rows

        map_dir = "../swarm_rescue/maps/"
        if not os.path.exists(map_dir):
            raise("maps directory does not exist")
        for file in os.listdir(map_dir):
            if file.endswith(".json"):
                row_position = self.all_maps_table.rowCount()
                self.all_maps_table.insertRow(row_position)

                # Set map name in the first column
                self.all_maps_table.setItem(row_position, 0, QTableWidgetItem(file[:-5]))

                # Add Modify button in the second column
                modify_button = QPushButton("Modify")
                modify_button.clicked.connect(lambda _, row=row_position: self.modify_map(os.path.join(map_dir, self.all_maps_table.item(row, 0).text())))
                self.all_maps_table.setCellWidget(row_position, 1, modify_button)

                # Add Add button in the third column
                add_button = QPushButton("Add")
                if not os.path.exists(os.path.join(map_dir, file[:-5] + ".py")):
                    add_button.setEnabled(False)
                    add_button.setToolTip("No corresponding python file")
                add_button.clicked.connect(lambda _, row=row_position: self.add_map_to_selected(row))
                self.all_maps_table.setCellWidget(row_position, 2, add_button)

    def add_map_to_selected(self, row_position):
        map_name = self.all_maps_table.item(row_position, 0).text()
        current_maps = self.selected_maps_model.stringList()
        current_maps.append(map_name)
        self.selected_maps_model.setStringList(current_maps)

    def remove_selected_map(self):
        selected_indexes = self.selected_maps_list_view.selectedIndexes()
        if selected_indexes:
            row_position = selected_indexes[0].row()
            self.selected_maps_model.removeRow(row_position)

    def handle_key_press(self, event):
        """Handle key press for deleting selected map."""
        if event.key() == Qt.Key_Delete:  # "Suppr" key (Delete)
            self.remove_selected_map()
        else:
            super().keyPressEvent(event)  # Call the base class method for other keys

    def run_simulation(self):
        selected_drone = self.drone_list.currentItem()
        if not selected_drone:
            print("No Drone Selected")  # Replace with proper warning
            return

        selected_maps = self.selected_maps_model.stringList()
        if not selected_maps:
            print("No Maps Selected")  # Replace with proper warning
            return

        hide_solution_output = self.hide_output_checkbox.isChecked()
        has_special_zones = self.random_events_checkbox.isChecked()
        stop_at_first_crash = self.stop_at_crash_checkbox.isChecked()
        stat_saving_enabled = self.save_stats_checkbox.isChecked()
        video_capture_enabled = self.capture_video_checkbox.isChecked()

        drone_name = selected_drone.text().split(".")[0]

        context = {
            "maps": selected_maps,
            "drone": drone_name,
            "has_special_zones": has_special_zones,
            "stat_saving_enabled": stat_saving_enabled,
            "video_capture_enabled": video_capture_enabled,
            "stop_at_first_crash": stop_at_first_crash,
            "hide_solution_output": hide_solution_output
        }

        rendered_launcher = render_launcher("src/simu/launcher.jinja", context)

        exec(rendered_launcher)

    def clear_selected_maps(self):
        for _ in range(self.selected_maps_model.rowCount()):
            self.selected_maps_model.removeRow(0)

    def create_new_map(self):
        wizard = QWizard(self)
        wizard.setWizardStyle(QWizard.ModernStyle)

        page = QWizardPage()
        page.setTitle("Create a New Map")

        layout = QVBoxLayout()
        name_input = QLineEdit()
        layout.addWidget(QLabel("Map Name:"))
        layout.addWidget(name_input)

        layout_size = QHBoxLayout()
        layout_size.addWidget(QLabel("Width:"))
        width_input = QLineEdit()
        width_input.setText("500")
        layout_size.addWidget(width_input)

        layout_size.addWidget(QLabel("Height:"))
        height_input = QLineEdit()
        height_input.setText("500")
        layout_size.addWidget(height_input)

        layout.addLayout(layout_size)

        page.setLayout(layout)

        wizard.addPage(page)

        if wizard.exec_():
            window = MapCreator(name=name_input.text(), width=int(width_input.text()), height=int(height_input.text()))
            window.show()

    def refresh_all_lists(self):
        self.refresh_drone_list()
        self.refresh_map_list()

    def modify_map(self, path=None):
        # This method can be modified to modify a map file
        # As an example, we will just print the selected map's name
        print(path)
        if path is not None:
            window = MapCreator(path)
            window.show()
        else:
            print("Modify map: No specific map selected")

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = DroneSimulatorApp()
    window.show()
    sys.exit(app.exec_())
