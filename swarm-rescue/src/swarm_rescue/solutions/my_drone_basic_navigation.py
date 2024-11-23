import math
from typing import Optional

import numpy as np
from enum import Enum

from spg_overlay.entities.drone_abstract import DroneAbstract
from spg_overlay.utils.misc_data import MiscData
from spg_overlay.utils.utils import normalize_angle
from spg_overlay.entities.drone_distance_sensors import DroneSemanticSensor
from spg_overlay.entities.rescue_center import RescueCenter
from spg_overlay.entities.wounded_person import WoundedPerson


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

        # Path taken
        self.path_id = None
        self.path = []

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

        if self.state == DroneState.EXPLORE:
            # Navigation exploratoire
            command = self.navigate(lidar_sensor, compass_sensor)

            # Mise à jour du chemin
            self.path.append(self.gps_values())

            # Vérifier la détection d'une personne blessée
            for detection in semantic_sensor:
                if detection.entity_type == self.target:
                    # Passe à l'état de sauvetage
                    self.state = DroneState.RESCUE
                    break

        elif self.state == DroneState.RESCUE:
            # Déplacement vers la personne blessée
            command = self.move_to_target(semantic_sensor)

            # Mise à jour du chemin
            self.path.append(self.gps_values())

        elif self.state == DroneState.STOPPED:
            command = {"forward": 0.0, "lateral": 0.0, "rotation": 0.0, "grasper": 1}

        elif self.state == DroneState.RETURN:
            command = self.follow_path()

            # Vérifier la détection d'une zone de secours
            for detection in semantic_sensor:
                if detection.entity_type == self.target:
                    # Trouve la zone de secours
                    if detection.distance < 200:
                        self.state = DroneState.TO_RESCUE_CENTER
                    break

        elif self.state == DroneState.TO_RESCUE_CENTER:
            command = self.move_to_target(semantic_sensor, min_speed=0.3)
            command["grasper"] = 1

                        # Vérifier la détection d'une zone de secours
            for detection in semantic_sensor:
                if detection.entity_type == self.target:
                    # Trouve la zone de secours
                    if detection.distance < 100:
                        self.state = DroneState.LOAD_RESCUE_CENTER
                    break

        elif self.state == DroneState.LOAD_RESCUE_CENTER:
            # TODO
            pass

        print(command)
        print(f"State : {self.state}\n")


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
        safety_margin = 50  # Distance minimale pour éviter les obstacles
        lateral_margin = 80
        coherence_threshold = 60  # Seuil de différence entre rayons voisins
        alignment_weight = 0.8  # Pondération pour aligner la direction avec l'orientation
        min_angle = -7 / 10 * np.pi  # Angle minimal pour les rayons acceptés
        max_angle = 7 / 10 * np.pi  # Angle maximal pour les rayons acceptés

        # Indices des rayons latéraux gauche et droit
        left_lateral_angle = np.pi / 2
        right_lateral_angle = -np.pi / 2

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

            if abs(distance - prev_distance) > coherence_threshold or abs(distance - next_distance) > coherence_threshold:
                continue

            angle_diff = abs(relative_angle)
            weighted_score = distance - (alignment_weight * angle_diff)

            if weighted_score > best_score:
                best_score = weighted_score
                best_index = i

        if best_index is None:
            # Aucun rayon sécurisé trouvé, comportement par défaut
            command["forward"] = 0.0
            command["rotation"] = 0.1
            return command

        # Rayon choisi
        target_angle = ray_angles[best_index]

        # Ajustement pour éviter les obstacles proches latéralement
        left_distance = None
        right_distance = None

        for i in range(len(values)):
            relative_angle = normalize_angle(ray_angles[i] - drone_orientation)
            if abs(relative_angle - left_lateral_angle) < 0.40:  # Vérification angle latéral gauche
                left_distance = values[i]
            if abs(relative_angle - right_lateral_angle) < 0.40:  # Vérification angle latéral droit
                right_distance = values[i]

        # Si le mur est proche sur la gauche, décaler à droite
        if left_distance is not None and left_distance < lateral_margin:
            command["lateral"] = 0.15

        # Si le mur est proche sur la droite, décaler à gauche
        if right_distance is not None and right_distance < lateral_margin:
            command["lateral"] = -0.15

        # Commande de rotation pour aligner le drone avec l'angle cible
        command["rotation"] = self.rotate_to_angle(target_angle, angular_vel_controller=0.20, angle_tolerance=0.02)

        # Avancer dans la direction choisie
        command["forward"] = 0.15

        return command


    def move_to_target(self, semantic_sensor, min_speed=0.2):
        """
        Déplace le drone vers une cible détectée par le capteur sémantique.

        Args:
            semantic_sensor: Instance du capteur sémantique.

        Returns:
            command: Dictionnaire contenant les commandes de mouvement.
        """

        command = {"forward": 0.0, "lateral": 0.0, "rotation": 0.0}

        # Récupérer les données du capteur sémantique
        target_data = None
        for detection in semantic_sensor:
            print(detection)
            if detection.entity_type == self.target and not detection.grasped:
                target_data = detection
                break

        if target_data is None:
            # Si la cible n'est pas détectée, retourner à l'exploration
            print("Cible perdue, retour à l'exploration.")
            self.target = DroneSemanticSensor.TypeEntity.WOUNDED_PERSON
            self.state = DroneState.EXPLORE
            return command

        # Récupérer les informations de la cible
        target_distance = target_data.distance  # Distance à la cible
        target_angle = target_data.angle        # Angle vers la cible

        print(f"target distance : {target_distance}\n")

        # Contrôler la rotation pour s'aligner avec la cible
        angle_tolerance = 0.05
        command["rotation"] = self.rotate_to_angle(target_angle, angular_vel_controller=0.3, angle_tolerance=angle_tolerance)

        # Avancer vers la cible si aligné
        if abs(target_angle) <= angle_tolerance:
            command["forward"] = min(min_speed, target_distance / 100)  # Réduire la vitesse près de la cible

        # Vérifier si la cible est atteinte
        if target_distance < 30:  # Seuil pour attraper la cible
            print("Personne blessée attrapée!")
            command["forward"] = 0.0
            self.state = DroneState.RETURN
            self.target = DroneSemanticSensor.TypeEntity.RESCUE_CENTER
            command["grasper"] = 1

        return command

    def follow_path(self):
        command = {"forward": 0.0,
                  "lateral": 0.0,
                  "rotation": 0.0,
                  "grasper": 1}

        # Si on peut perdre le grasp
        if not self.grasped_entities():
            # self.state = DroneState.EXPLORE
            # return command
            pass

        # Commence par le dernier point du chemin
        if self.path_id is None:
            self.path_id = len(self.path) - 1

        # Récupère le prochain point du chemin
        too_close_threshold = 50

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
        command["forward"] = 0.4

        # Vérifier si on est arrivé au dernier point du chemin
        if self.path_id == 0:
            self.state = DroneState.STOPPED
            self.path_id = None

        return command

    def rotate_to_target(self, target_pos, angular_vel_contoller=0.2, angle_tolerance=0.1) -> float:
        """
        Fonction de rotation vers une cible.

        Args:
            target_pos (tuple): La position GPS de la cible.
            angular_vel_contoller (float, optional:0.2): La vitesse de rotation du drone.
            angle_tolerance (float, optional:0.1): La precision de l'angle.

        Returns:
            float: La valeur de rotation.
        """
        # Calculer l'angle vers la cible
        target_angle = math.atan2(target_pos[1] - self.gps_values()[1], target_pos[0] - self.gps_values()[0])
        target_angle -= self.compass_values()

        # Rotaion vers la cible
        return self.rotate_to_angle(target_angle, angular_vel_controller=angular_vel_contoller, angle_tolerance=angle_tolerance)

    def rotate_to_angle(self, target_angle, angular_vel_controller=0.2, angle_tolerance=0.1) -> float:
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
            rotation = angular_vel_controller if target_angle > 0 else -angular_vel_controller
        else:
            rotation = 0.0

        return rotation


class DroneState(Enum):
    EXPLORE = 1
    RESCUE = 2
    STOPPED = 3
    GRASP = 4
    RETURN = 5
    TO_RESCUE_CENTER = 6
    LOAD_RESCUE_CENTER = 7
