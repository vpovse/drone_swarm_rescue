import math
from typing import Optional
import matplotlib.pyplot as plt
import numpy as np

from solutions.my_drone_state import DroneState
from solutions.my_wall_detection import update_walls
from solutions.my_dwa import DWA
from solutions.my_kalman_filter import KalmanFilter

from spg_overlay.entities.drone_abstract import DroneAbstract
from spg_overlay.utils.misc_data import MiscData
from spg_overlay.utils.utils import normalize_angle
from spg_overlay.entities.drone_distance_sensors import DroneSemanticSensor

class MyDroneBasicNavigation(DroneAbstract):
    def __init__(self,
                 identifier: Optional[int] = None,
                 misc_data: Optional[MiscData] = None,
                 **kwargs):
        super().__init__(identifier=identifier,
                         misc_data=misc_data,
                         display_lidar_graph=False,
                         **kwargs)

        self.state = DroneState.EXPLORE
        self.target = DroneSemanticSensor.TypeEntity.WOUNDED_PERSON

        # Dictionary with occupied, free and frontier cases
        self.map = {}
        self.walls = {}
        self.grasp = 0
        self.MAX_SPEED = 0.3

        self.dwa = DWA(self.MAX_SPEED, 0.3)

        # initial_state = np.array([0, 0, 0])  # [x, y, theta]
        initial_position = self.measured_gps_position()
        initial_angle = self.compass().get_sensor_values()
        initial_state = np.array([float('nan'), float('nan'), 0])  # [x, y, theta] TODO no more
        initial_covariance = np.eye(3) * 1e-2
        process_noise = np.eye(3) * 1e-3
        measurement_noise = np.eye(2) * 1e-1  # Bruit des mesures GPS (x, y)

        self.kalman_filter = KalmanFilter(
            initial_state, initial_covariance, process_noise, measurement_noise
        )

    def control(self):
        """
        Perform SLAM with detection of walls and frontier based exploration
        """
        command = {"forward": 0.0, "lateral": 0.0, "rotation": 0.0, "grasper": 0}

        # Step 1: Fetch data
        lidar_sensor = self.lidar()
        compass_sensor = self.compass()
        semantic_sensor = self.semantic_values()
        odometer_sensor = self.odometer_values()
        gps_values = self.gps_values()  # update to data

        lidar_data = lidar_sensor.get_sensor_values()
        compass_data = compass_sensor.get_sensor_values()

        # Step 2 Update the current position
        if odometer_sensor is not None and odometer_sensor.any():
            odometer_data = {
                'dx': odometer_sensor[0],
                'dy': odometer_sensor[1],
                'dtheta': odometer_sensor[2]
            }  # TODO : Use a list instead ?
            self.kalman_filter.predict(odometer_data)

        if gps_values is not None and gps_values.any():
            measurement_matrix = np.array([[1, 0, 0], [0, 1, 0]])  # TODO : Put in the update function
            self.kalman_filter.update(np.array(gps_values), measurement_matrix)

            # TODO : add compass

        position = self.kalman_filter.position()

        # Step 3: Transform Lidar points to global frame
        if lidar_sensor is not None:
            self.walls = update_walls(self.walls, lidar_data, position, compass_data)

        # Step 4: add cases to the known map for frontier based exploration
        self.update_map(position, lidar_data, compass_data)

        # Determine the command based on the map and state
        command = self.determine_command(compass_sensor, lidar_sensor)

        return command

    def update_map(self, gps_pos, lidar_values, compass_values, cell_size=4, lidar_range=300):
        """
        Met à jour la carte en fonction des murs et du LiDAR avec une grille discrète.
        """
        # Vérification des capteurs
        if gps_pos is None or lidar_values is None or compass_values is None:
            raise ValueError("Les capteurs GPS, LiDAR ou boussole retournent des valeurs invalides.")

        drone_x, drone_y = gps_pos
        drone_orientation = compass_values

        def get_cell(x, y):
            """Retourne les coordonnées discrètes d'une case."""
            return (int(x // cell_size), int(y // cell_size))

        # Générer les angles pour chaque distance mesurée
        angles = np.arange(len(lidar_values))

        # Parcourir les données du LiDAR
        for angle, distance in zip(angles, lidar_values):
            if distance > lidar_range:
                continue

            # Convertir l'angle relatif en angle global
            global_angle = normalize_angle(drone_orientation + angle)
            angle_rad = math.radians(global_angle)
            hit_x = drone_x + distance * math.cos(angle_rad)
            hit_y = drone_y + distance * math.sin(angle_rad)

            # Déterminer la case du mur détecté
            wall_cell = get_cell(hit_x, hit_y)
            if wall_cell not in self.map or (self.map[wall_cell] != 'occupied' and self.map[wall_cell] != 'free'):
                self.map[wall_cell] = 'occupied'

            # Tracer les cases libres entre le drone et le mur
            num_steps = int(distance // cell_size)
            for step in range(num_steps):
                intermediate_x = drone_x + step * cell_size * math.cos(angle_rad)
                intermediate_y = drone_y + step * cell_size * math.sin(angle_rad)
                free_cell = get_cell(intermediate_x, intermediate_y)

                if free_cell not in self.map or self.map[free_cell] != 'occupied':
                    self.map[free_cell] = 'free'


    def determine_command(self, compass_sensor, lidar_sensor):
        """
        Determine the command based on the map and state.
        """
        self.goal = (-310, -180)
        speed, rot, _ = self.dwa.next_step(self.measured_gps_position(), compass_sensor.get_sensor_values(), self.goal, lidar_sensor.get_sensor_values())
        # Placeholder for command determination logic
        command = {"forward": speed, "lateral": 0.0, "rotation": rot, "grasper": 0}

        return command

    def define_message_for_all(self):
        """
        No communication needed for this single drone scenario.
        """
        pass
