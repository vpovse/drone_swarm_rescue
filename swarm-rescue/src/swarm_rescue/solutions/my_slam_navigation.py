import math
from typing import Optional

from solutions.my_kalman_filter import KalmanFilter
from solutions.my_drone_state import DroneState
from solutions.my_wall_detection import update_walls
from solutions.my_a_star import AStar

import numpy as np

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

        initial_state = np.array([0, 0, 0])  # [x, y, theta]
        initial_covariance = np.eye(3) * 1e-2
        process_noise = np.eye(3) * 1e-3
        measurement_noise = np.eye(2) * 1e-1  # Bruit des mesures GPS (x, y)

        self.kalman_filter = KalmanFilter(
            initial_state, initial_covariance, process_noise, measurement_noise
        )

        self.a_star = AStar()

        # Path taken
        self.path_id = None
        self.path = []
        self.walls = {}
        self.grasp = 0
        self.MAX_SPEED = 0.3

    def control(self):
        """
        Perform SLAM with Lidar and Kalman Filter.
        """
        # Step 1: Fetch data
        # print("S1: Fetch data")
        lidar_sensor = self.lidar()
        compass_sensor = self.compass()
        semantic_sensor = self.semantic_values()
        odometer_sensor = self.odometer_values()
        gps_values = self.gps_values()

        # Step 2: Predict and Update Position
        # print("S2: Predict and Update Position")
        if odometer_sensor is not None and odometer_sensor.any():
            odometer_data = {
                'dx': odometer_sensor[0],
                'dy': odometer_sensor[1],
                'dtheta': odometer_sensor[2]
            }

            self.kalman_filter.predict(odometer_data)

        if gps_values is not None and gps_values.any():
            measurement_matrix = np.array([[1, 0, 0], [0, 1, 0]])
            self.kalman_filter.update(np.array(gps_values[:2]), measurement_matrix)

        # Step 3: Transform Lidar points to global frame
        # print("S3: Transform Lidar points to global frame")
        if lidar_sensor is not None:
            self.walls = update_walls(self.walls, lidar_sensor.get_sensor_values(), gps_values[:2], compass_sensor.get_sensor_values())

        open("out.txt", "a").write(str(self.walls) + "\n")



        # Step 5: Navigate to target
        # print("S5: Navigate to target")
        command = self.a_star.follow_path(gps_values[:2], compass_sensor.get_sensor_values(), self.walls)

        print(command)
        print(self.state)
        
        return command

    def define_message_for_all(self):
        """
        No communication needed for this single drone scenario.
        """
        pass

    def gps_values(self):
        """
        Surcharge pour retourner la position estimée par le filtre de Kalman.
        """
        return self.kalman_filter.state[:2]  # Retourne uniquement (x, y)