import math
from typing import Optional
import numpy as np
from enum import Enum
from collections import deque

from solutions.my_drone_state import DroneState
from solutions.my_wall_detection import update_walls
from solutions.my_dwa import DWA
from solutions.my_kalman_filter import KalmanFilter
from spg_overlay.utils.utils import normalize_angle

from spg_overlay.entities.drone_abstract import DroneAbstract
from spg_overlay.utils.misc_data import MiscData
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
        gps_values = self.gps_values()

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
        self.update_map(position, compass_data)
        
        #print(self.map)

        # Determine the command based on the map and state
        command = self.determine_command(compass_sensor, lidar_sensor)

        return command


    def update_map(self, gps_pos, compass_data, cell_size=8, unknown_ratio_threshold=0.1, min_frontier_size=8):
        """
        Met à jour la carte (self.map) en utilisant les coordonnées des murs déjà détectées (self.walls).

        Chaque case de la carte représente un carré de taille 'cell_size'. Pour chaque mur connu,
        la case correspondante est marquée comme 'OCCUPIED'. Les cases situées le long de la ligne reliant
        la position du drone (gps_pos) au mur sont marquées comme 'FREE', sauf si elles ont déjà été définies 
        (par exemple en tant qu'OCCUPIED). Lorsqu'on définit une case comme libre, on vérifie immédiatement si
        toutes ses cases voisines déjà définies sont occupées, auquel cas la case est reclassée en 'OCCUPIED'.

        Ensuite, pour toutes les cases FREE, si la proportion de voisins (sur 8) qui sont unknown (non définis dans self.map)
        dépasse le seuil unknown_ratio_threshold, la case est considérée comme candidate frontier.
        Seules les régions connexes (8-connectivité) de frontier d'au moins min_frontier_size cases sont 
        définitivement marquées comme 'FRONTIER'. Les autres restent FREE.

        Finalement, pour chaque groupe frontier, le centroïde (centre de masse) est calculé et un coût est évalué
        en fonction de sa taille, de sa distance (euclidienne entre le drone et le centroïde) et de son orientation
        (l’angle entre la direction du drone et le centroïde). Le centroïde du groupe ayant le coût minimal devient la cible
        (self.goal).

        Parameters:
            gps_pos (tuple): Position du drone sous la forme (x, y).
            cell_size (int): Taille d'une case de la grille.
            unknown_ratio_threshold (float): Ratio minimal de voisins unknown pour qu'une case FREE devienne candidate frontier.
            min_frontier_size (int): Nombre minimal de cases dans une région pour être considérée comme frontier.
        """
        if gps_pos is None:
            raise ValueError("La position GPS du drone est invalide.")
                    
        drone_x, drone_y = gps_pos
        # On suppose que l'orientation du drone (en degrés) est obtenue via la boussole.
        robot_heading = compass_data  # Exemple: 0 à 360 degrés

        def get_cell(x, y):
            """Convertit des coordonnées réelles en coordonnées de case (discrétisation)."""
            return (int(x // cell_size), int(y // cell_size))
        
        # 1. Réinitialiser les anciennes FRONTIER en FREE
        for cell, state in list(self.map.items()):
            if state == CaseState.FRONTIER:
                self.map[cell] = CaseState.FREE

        # 2. Mettre à jour la carte à partir des murs et tracer la ligne entre le drone et le mur
        for wall_x, wall_y in self.walls.items():
            # Détermine la case occupée par le mur
            wall_cell = get_cell(wall_x, wall_y)
            if wall_cell not in self.map:
                self.map[wall_cell] = CaseState.OCCUPIED
            
            # Calcule le vecteur reliant la position du drone au mur
            dx = wall_x - drone_x
            dy = wall_y - drone_y
            distance = math.hypot(dx, dy)
            
            # Nombre de pas (chaque pas correspond à cell_size)
            num_steps = int(distance // cell_size)
            if num_steps < 1:
                continue  # Si le mur est trop proche, pas de cases intermédiaires
            
            step_dx = dx / num_steps
            step_dy = dy / num_steps
            
            # Marquer les cases intermédiaires entre le drone et le mur
            for step in range(num_steps):
                intermediate_x = drone_x + step * step_dx
                intermediate_y = drone_y + step * step_dy
                cell = get_cell(intermediate_x, intermediate_y)
                
                if cell not in self.map:
                    # Vérifier ses voisins définis pour potentiellement le marquer comme OCCUPIED
                    neighbors = [(cell[0] + ddx, cell[1] + ddy)
                                for ddx in [-1, 0, 1]
                                for ddy in [-1, 0, 1]
                                if not (ddx == 0 and ddy == 0)]
                    defined_neighbors = [self.map[n] for n in neighbors if n in self.map]
                    if defined_neighbors and all(status == CaseState.OCCUPIED for status in defined_neighbors):
                        self.map[cell] = CaseState.OCCUPIED
                    else:
                        self.map[cell] = CaseState.FREE

        # 3. Identifier les cases FREE dont la proportion de voisins unknown (non définis) dépasse le seuil.
        candidate_frontier = set()
        total_neighbors = 8  # Voisinage 8-connecté
        for cell, state in self.map.items():
            if state == CaseState.FREE:
                neighbors = [(cell[0] + ddx, cell[1] + ddy)
                            for ddx in [-1, 0, 1]
                            for ddy in [-1, 0, 1]
                            if not (ddx == 0 and ddy == 0)]
                unknown_count = sum(1 for n in neighbors if n not in self.map)
                if unknown_count / total_neighbors >= unknown_ratio_threshold:
                    candidate_frontier.add(cell)
        
        # 4. Regrouper les candidates frontier en composantes connexes (8-connectivité) via BFS.
        frontier_groups = []
        visited = set()
        for cell in candidate_frontier:
            if cell in visited:
                continue
            group = set()
            queue = deque([cell])
            while queue:
                current = queue.popleft()
                if current in visited:
                    continue
                visited.add(current)
                if current in candidate_frontier:
                    group.add(current)
                    for ddx in [-1, 0, 1]:
                        for ddy in [-1, 0, 1]:
                            if ddx == 0 and ddy == 0:
                                continue
                            neighbor = (current[0] + ddx, current[1] + ddy)
                            if neighbor in candidate_frontier and neighbor not in visited:
                                queue.append(neighbor)
            frontier_groups.append(group)
        
        # 5. Pour chaque groupe frontier de taille suffisante, marquer les cases comme FRONTIER.
        frontier_candidates = []  # Pour stocker (centroïde, coût, taille, distance, orientation)
        for group in frontier_groups:
            if len(group) >= min_frontier_size:
                for cell in group:
                    self.map[cell] = CaseState.FRONTIER
                # Calculer le centroïde du groupe en coordonnées de case
                sum_x = sum(cell[0] for cell in group)
                sum_y = sum(cell[1] for cell in group)
                count = len(group)
                centroid_cell = (sum_x / count, sum_y / count)
                # Convertir le centroïde en coordonnées réelles (approximativement au centre de la case)
                centroid_world = (centroid_cell[0] * cell_size + cell_size / 2,
                                centroid_cell[1] * cell_size + cell_size / 2)
                # Calculer la distance entre le drone et le centroïde
                dist = math.hypot(centroid_world[0] - drone_x, centroid_world[1] - drone_y)
                # Calculer l'angle (en degrés) du centroïde par rapport au drone
                candidate_angle = math.degrees(math.atan2(centroid_world[1] - drone_y, centroid_world[0] - drone_x))
                orientation_diff = abs(normalize_angle(candidate_angle - robot_heading))
                # Définir une fonction de coût : on favorise les frontiers proches, bien alignées et de grande taille.
                # Vous pouvez ajuster les coefficients (ici: 1.0 pour distance, 1.0 pour orientation, 0.1 pour la taille)
                cost = dist + orientation_diff - 0.1 * count
                frontier_candidates.append((centroid_world, cost, count, dist, orientation_diff))
        
        # 6. Choisir la frontier candidate avec le coût minimal et définir le centroid comme nouvelle cible.
        if frontier_candidates:
            chosen = min(frontier_candidates, key=lambda x: x[1])
            self.goal = chosen[0]
            print("Selected frontier centroid:", self.goal,
                "Cost:", chosen[1],
                "Size:", chosen[2],
                "Distance:", chosen[3],
                "Orientation diff:", chosen[4])
        else:
            print("Aucune frontier candidate suffisante détectée.")


    def determine_command(self, compass_sensor, lidar_sensor):
        """
        Determine the command based on the map and state.
        """
        #self.goal = (-310, -180)
        speed, rot, _ = self.dwa.next_step(self.measured_gps_position(), compass_sensor.get_sensor_values(), self.goal, lidar_sensor.get_sensor_values())
        # Placeholder for command determination logic
        command = {"forward": speed, "lateral": 0.0, "rotation": rot, "grasper": 0}

        return command

    def define_message_for_all(self):
        """
        No communication needed for this single drone scenario.
        """
        pass

class CaseState(Enum):
    UNKNOWN = -1
    OCCUPIED = 0
    FREE = 1
    FRONTIER = 2