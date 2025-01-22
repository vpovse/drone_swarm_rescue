import math
from typing import Optional

from solutions.my_kalman_filter import KalmanFilter
from solutions.my_drone_state import DroneState
from solutions.my_wall_detection import format_lidar_points

import numpy as np

from spg_overlay.entities.drone_abstract import DroneAbstract
from spg_overlay.utils.misc_data import MiscData
from spg_overlay.utils.utils import normalize_angle
from spg_overlay.entities.drone_distance_sensors import DroneSemanticSensor
from spg_overlay.entities.rescue_center import RescueCenter
from spg_overlay.entities.wounded_person import WoundedPerson
from spg_overlay.entities.return_area import ReturnArea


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
        
        # Path taken
        self.path_id = None
        self.path = []
        self.walls = []
        self.grasp = 0
        self.MAX_SPEED = 0.3

    def update_walls(self):  # Added
        """
        Update the walls with the new ones
        To be used at the beggining of control
        """
        lidar_sensor = self.lidar()
        compass_sensor = self.compass()
        # semantic_sensor = self.semantic_values() TODO
        position = self.gps_values()
        
        new_wall = self.get_lidar_points(lidar_sensor, position, compass_sensor)
        self.walls.extend(list(new_wall))


    def slam_loop(self, initial_position, lidar_data_function, target_position=None):
        """
        Perform SLAM with Lidar and Kalman Filter.
        
        Args:
            initial_position: Tuple of (x, y, angle) representing the robot's starting position.
            lidar_data_function: Function to fetch the latest Lidar point cloud in Cartesian coordinates.
            target_position: Optional tuple of (x, y) for navigation; if None, mapping only.
            map_size: Tuple of (width, height) for the occupancy grid map dimensions.
            cell_resolution: Size of each cell in the grid (e.g., 1 unit per cell).
        """
        # Step 1: Fetch Lidar data
        lidar_sensor = self.lidar()
        compass_sensor = self.compass()
        semantic_sensor = self.semantic_values()
        position = self.gps_values()

        # lidar_points = lidar_data_function()  # Get current Lidar points

        # Step 2: Predict and Update Position
        updated_position = kalman_update(current_position, measurement_matrix)

        # Update current position
        current_position = np.array(updated_position)

        # Step 3: Transform Lidar points to global frame
        x, y, theta = current_position
        global_points = [
            (
                x + point[0] * math.cos(theta) - point[1] * math.sin(theta),
                y + point[0] * math.sin(theta) + point[1] * math.cos(theta)
            )
            for point in lidar_points
        ]

        # Step 4: Update the map
        new_wall_points = format_lidar_points(lidar_sensor, position, compass_sensor)
        self.walls.extend(list(new_wall_points))

        # Step 5: Navigate to target (if specified)
        if target_position:
            go_to(target_position)

        # Step 6: Visualization (Optional)
        # Visualize or log the map and position if needed
        # For example, print the current position and map:
        print(f"Current Position: {current_position}")
        # Visualization code can be added here if needed

        # Break condition for the loop (to avoid infinite loop during development)
        # For example, exit after a certain number of steps or when a target is reached
        if target_position and np.linalg.norm(current_position[:2] - np.array(target_position)) < 1:
            print("Target reached!")
            return

    def define_message_for_all(self):
        """
        No communication needed for this single drone scenario.
        """
        pass

    def control(self):
        """
        Fonction principale de contrôle du drone, basée sur une machine à états.
        """
        command = {"forward": 0.0, "lateral": 0.0, "rotation": 0.0, "grasper": 0}

        # Capteurs
        lidar_sensor = self.lidar()
        compass_sensor = self.compass()
        semantic_sensor = self.semantic_values()
        odometer_sensor = self.odometer_values()
        gps_values = self.gps_values()
        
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
            
        estimated_position = self.kalman_filter.state[:2]
        print(f"Position estimée : {estimated_position} | gps_values : {gps_values}")

        if self.state == DroneState.EXPLORE:
            # Navigation exploratoire
            command = self.navigate(lidar_sensor, compass_sensor)

            # Mise à jour du chemin
            self.draw_path()

            # Vérifier la détection d'une personne blessée
            for detection in semantic_sensor:
                if detection.entity_type == self.target:
                    if self.target == DroneSemanticSensor.TypeEntity.WOUNDED_PERSON :
                        self.state = DroneState.RESCUE
                    elif self.target == DroneSemanticSensor.TypeEntity.RESCUE_CENTER :
                        self.state = DroneState.TO_RESCUE_CENTER
                    break

        elif self.state == DroneState.RESCUE:
            # Déplacement vers la personne blessée
            command = self.move_to_target(semantic_sensor)
            # Mise à jour du chemin
            self.draw_path()

        elif self.state == DroneState.RETURN:
            self.target = DroneSemanticSensor.TypeEntity.RESCUE_CENTER
            command = self.follow_path(lidar_sensor, compass_sensor)
            # Vérifier la détection d'une zone de secours
            for detection in semantic_sensor:
                if detection.entity_type == self.target:
                    self.state = DroneState.TO_RESCUE_CENTER
                    break

        elif self.state == DroneState.TO_RESCUE_CENTER:

            command = self.move_to_target(semantic_sensor)

        elif self.state == DroneState.STOPPED:
            command = {"forward": 0.0, "lateral": 0.0, "rotation": 1}
            self.grasp = 0
            self.state = DroneState.BACK_HOME

        elif self.state == DroneState.BACK_HOME:
            #il n'existe pas de DroneSemanticSensor.TypeEntity.RETURN_AREA
            command = self.return_home()


        command["grasper"] = self.grasp
        print(command)
        print(f"State : {self.state}, target : {self.target}\n")

        return command

    def navigate(self, lidar_sensor, compass_sensor):
        """
        Navigation exploratoire basée sur le lidar, avec ajustement latéral pour éviter les murs proches.
        """
        command = {"forward": 0.0, "lateral": 0.0, "rotation": 0.0}

        # Récupération des données lidar
        values = lidar_sensor.get_sensor_values()  # Distances mesurées
        ray_angles = lidar_sensor.ray_angles      # Angles correspondants des rayons

        if values is None or ray_angles is None:
            # Si les données ne sont pas disponibles, avancer tout droit
            command["forward"] = 0.0
            command["rotation"] = 0.0
            return command

        # Orientation actuelle du drone via la boussole
        drone_orientation = compass_sensor.get_sensor_values()

        # Paramètres
        safety_margin = 60  # Distance minimale pour éviter les obstacles
        lateral_margin = 60
        coherence_threshold = 60  # Seuil de différence entre rayons voisins
        alignment_weight = 1.5 # Pondération pour aligner la direction avec l'orientation
        min_angle = -8 / 10 * np.pi  # Angle minimal pour les rayons acceptés
        max_angle = 8/ 10 * np.pi  # Angle maximal pour les rayons acceptés

        if not drone_orientation:
            # No sensor, navigate without them
            drone_orientation = 0
            min_angle = -np.pi
            max_angle = np.pi
            

        # Recherche du meilleur rayon
        best_score = float('-inf')
        best_index = None

        for i in range(len(values)):
            distance = values[i]
            ray_angle = ray_angles[i]
            relative_angle = normalize_angle(ray_angle - drone_orientation)

            if relative_angle < min_angle or relative_angle > max_angle:
                continue

            if distance <= safety_margin:
                continue

            prev_distance = values[i - 1] if i > 0 else values[-1]
            next_distance = values[i + 1] if i < len(values) - 1 else values[0]

            if abs(distance - prev_distance) > coherence_threshold or abs(distance - next_distance) > coherence_threshold :
                continue

            angle_diff = abs(relative_angle)
            weighted_score = distance - (alignment_weight * angle_diff)

            if weighted_score > best_score:
                best_score = weighted_score
                best_index = i

        if best_index is None:
            # Aucun rayon sécurisé trouvé, comportement par défaut
            command["forward"] = 0.0
            command["rotation"] = 0.0
            return command

        # Rayon choisi
        target_angle = ray_angles[best_index]
        target_distance = values[best_index]

        command["lateral"] += self.adjust_lateral_movement(values, ray_angles, drone_orientation)

        # Commande de rotation pour aligner le drone avec l'angle cible
        command["rotation"] += self.rotate_to_angle(target_angle)

        # Avancer dans la direction choisie
        command["forward"] = target_distance * 0.0005

        if command ["forward"] > self.MAX_SPEED :
            command["forward"] = self.MAX_SPEED

        return command


    def move_to_target(self, semantic_sensor, min_speed=0.1):
        """
        Déplace le drone vers une cible détectée par le capteur sémantique.

        Args:
            semantic_sensor: Instance du capteur sémantique.

        Returns:
            command: Dictionnaire contenant les commandes de mouvement.
        """

        command = {"forward": 0.0, "lateral": 0.0, "rotation": 0.0}

        angular_velocity = 0.2

        if self.grasp :
            min_speed = 0.6 # le drone est plus lourd
            angular_velocity = 0.1

        shortest_distance = float('+inf')

        # Récupérer les données du capteur sémantique
        target_data = None
        for detection in semantic_sensor:
            if detection.entity_type == self.target and detection.distance < shortest_distance :
                target_data = detection


        if target_data is None:
            # Si la cible n'est pas détectée, retourner à l'exploration
            self.state = DroneState.EXPLORE
            command["forward"] = 0.0
            return command

        # Récupérer les informations de la cible
        target_distance = target_data.distance  # Distance à la cible
        target_angle = target_data.angle        # Angle vers la cible

        print(f"target distance : {target_distance}\n")

        command["rotation"] += self.rotate_to_angle(target_angle, angular_velocity)


        command["forward"] = min(min_speed, target_distance / 100.0)  # Réduire la vitesse près de la cible


        # Vérifier si la cible est atteinte
        if target_distance < 30:  # Seuil pour attraper/lacher la cible

            if self.target == DroneSemanticSensor.TypeEntity.WOUNDED_PERSON :
                print("Personne blessée attrapée!")
                command["forward"] = 0.0
                self.state = DroneState.RETURN
                self.target = DroneSemanticSensor.TypeEntity.RESCUE_CENTER
                self.grasp = 1

            elif self.target == DroneSemanticSensor.TypeEntity.RESCUE_CENTER :
                command["forward"] = 0.0
                self.state = DroneState.STOPPED

        return command

    def follow_path(self, lidar_sensor, compass_sensor):
        command = {"forward": 0.0,
                  "lateral": 0.0,
                  "rotation": 0.0,
                  "grasper": 1}
        
        if self.gps_is_disabled():
            command = self.navigate(lidar_sensor, compass_sensor)

            # Augmenter la vitesse quand on tient qqn
            command["grasper"] = 1
            command["forward"] *= 2
            command["rotation"] *= 2
            return command

        # Si on peut perdre le grasp
        if not self.grasped_entities():
            self.state = DroneState.EXPLORE
            self.target = DroneSemanticSensor.TypeEntity.WOUNDED_PERSON
            return command

        # Commence par le dernier point du chemin
        if self.path_id is None:
            self.path_id = len(self.path) - 1

        # Récupère le prochain point du chemin
        too_close_threshold = 40

        min_distance = float("inf")
        min_index = None
        for i in range(len(self.path[:self.path_id+1])):
            # Calcule la distance
            dest_x = self.path[i][0]
            dest_y = self.path[i][1]
            gps_x = self.gps_values()[0]
            gps_y = self.gps_values()[1]
            distance = math.sqrt((gps_x - dest_x) ** 2 + (gps_y - dest_y) ** 2)

            # Si on est sur le point, on passe au suivant
            if distance < too_close_threshold:
                continue

            if distance < min_distance:
                min_distance = distance
                min_index = i
        self.path_id = min_index

        if self.path_id is None:
            # WHY ???
            print("Should not be here")
            self.state = DroneState.EXPLORE

        # Va au point du chemin suivant
        pos_target = self.path[self.path_id]

        # Rotation vers la cible
        command["rotation"] = self.rotate_to_target(pos_target, angular_vel_contoller=0.2, angle_tolerance=0.1)

        # Avancer vers la cible
        command["forward"] = 0.5

        # Vérifier si on est arrivé au dernier point du chemin
        if self.path_id == 0:
            self.state = DroneState.TO_RESCUE_CENTER
            self.path_id = None

        return command

    def rotate_to_target(self, target_pos, angular_vel_contoller=0.15, angle_tolerance=0.2) -> float:
        """
        Fonction de rotation vers une cible.

        Args:
            target_pos (tuple): La position GPS de la cible.
            angular_vel_contoller (float, optional:0.2): La vitesse de rotation du drone.
            angle_tolerance (float, optional:0.1): La precision de l'angle.

        Returns:
            float: La valeur de rotation.
        """

        target_angle = self.calculate_target_angle(target_pos)

        # Rotaion vers la cible
        return self.rotate_to_angle(target_angle, angular_vel_controller=angular_vel_contoller, angle_tolerance=angle_tolerance)

    def rotate_to_angle(self, target_angle, angular_vel_controller=0.15, angle_tolerance=0.2) -> float:
        """
        Donne une valeur de rotation pour se mettre à l'angle souhaité

        Args:
            target_angle (float): L'angle souhaité
            angular_vel_controller (float, optional:0.2): La vitesse de rotation du drone
            angle_tolerance (float, optional:0.1): La précision de l'angle

        Returns:
            float: La valeur de rotation
        """
        if abs(target_angle) > angle_tolerance:

            #rotation = target_angle * 0.1
            print (f"target angle : {target_angle}")

            if (target_angle > 0) :
                rotation = angular_vel_controller + target_angle * 0.01
            else :
                rotation = - angular_vel_controller + target_angle * 0.01
        else:
            rotation = 0.0


        return rotation

    def draw_path(self, threshold = 40):
        position = self.gps_values()

        if position is None:
            # No sensor, we can't do anything
            return

        if self.path :
            last_position = self.path[-1]

            distance = math.sqrt((position[0] - last_position[0]) ** 2 + (position[1] - last_position[1]) ** 2)

            print(f"Distance : {distance}")

            if abs(distance) > threshold:
                print(f"new position : {position}")
                self.path.append(position)

        #première valeur
        else :
            self.path.append(position)

    def calculate_target_angle(self, target_pos):
        """
        Calcule l'angle cible entre la position actuelle et une position cible,
        puis le normalise par rapport à la boussole.

        Args:
            target_pos (tuple): La position cible sous la forme (x, y).

        Returns:
            float: L'angle normalisé vers la cible.
        """
        # Calcul de l'angle vers la position cible
        gps_x, gps_y = self.gps_values()
        target_angle = math.atan2(target_pos[1] - gps_y, target_pos[0] - gps_x)

        # Normalisation de l'angle par rapport à la boussole
        current_orientation = self.compass_values()
        normalized_angle = normalize_angle(target_angle - current_orientation)

        return normalized_angle

    def adjust_lateral_movement(self, values, ray_angles, drone_orientation, lateral_margin = 60):
        """
        Ajuste le mouvement latéral du drone en fonction des distances mesurées sur les côtés gauche et droit.

        Args:
            values (list): Distances mesurées par les capteurs.
            ray_angles (list): Angles correspondants des rayons des capteurs.
            drone_orientation (float): Orientation actuelle du drone.
            left_lateral_angle (float): Angle pour vérifier la proximité latérale gauche.
            right_lateral_angle (float): Angle pour vérifier la proximité latérale droite.
            lateral_margin (float): Distance seuil pour déterminer si le drone doit se décaler.

        Returns:
            dict: Commande contenant un ajustement latéral.
        """

        left_lateral_angle = np.pi / 2
        right_lateral_angle = -np.pi / 2

        # Initialisation des distances
        left_distance = None
        right_distance = None

        # Analyse des rayons
        for i in range(len(values)):
            relative_angle = normalize_angle(ray_angles[i] - drone_orientation)
            if abs(relative_angle - left_lateral_angle) < np.pi / 8:  # Vérification angle latéral gauche
                left_distance = values[i]
            if abs(relative_angle - right_lateral_angle) < np.pi / 8:  # Vérification angle latéral droit
                right_distance = values[i]

        command = 0

        # Si le mur est proche sur la gauche, décaler à droite
        if left_distance is not None and left_distance < lateral_margin:
            command = 0.15

        # Si le mur est proche sur la droite, décaler à gauche
        if right_distance is not None and right_distance < lateral_margin:
            command = -0.15

        return command


    def return_home(self):
        command = {"forward": 0.0,
                "lateral": 0.0,
                "rotation": 0.0,}


        # Vérifie que le chemin contient au moins un point
        if not self.path:
            print("Chemin vide, impossible de retourner à la maison")
            self.state = DroneState.EXPLORE
            return command

        # Récupère la première position du chemin
        target_position = self.path[0]

        # Coordonnées actuelles
        gps_x, gps_y = self.gps_values()[0], self.gps_values()[1]

        # Distance à la cible
        distance = math.sqrt((gps_x - target_position[0]) ** 2 + (gps_y - target_position[1]) ** 2)

        # Si trop proche, passe à l'étape suivante
        too_close_threshold = 50
        if distance < too_close_threshold:
            print("Drone arrivé au point de départ")
            return command

        # Ajuste la rotation pour pointer vers la cible
        command["rotation"] = self.rotate_to_target(target_position, angular_vel_contoller=0.25, angle_tolerance=0.1)

        if (abs(self.calculate_target_angle(target_position)) > 2) :
            command["forward"] = 0.0
        else :
            # Avance vers la cible
            command["forward"] = 0.1

        return command
    
    def gps_values(self):
        """
        Surcharge pour retourner la position estimée par le filtre de Kalman.
        """
        return self.kalman_filter.state[:2]  # Retourne uniquement (x, y)