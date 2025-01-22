import math
import random  # Only for test purposes
from queue import PriorityQueue
from enum import Enum

from spg_overlay.utils.utils import normalize_angle


class DroneState(Enum):
    EXPLORE = 1
    RESCUE = 2
    RETURN = 3
    TO_RESCUE_CENTER = 4
    STOPPED = 5
    BACK_HOME = 6

def heuristic(a, b):
    return abs(a[0] - b[0]) + abs(a[1] - b[1])

class AStar:
    def __init__(self):
        self.path = []
        self.path_id = None
        self.state = DroneState.EXPLORE

        self.position = (0, 0)
        self.orientation = 0
        self.MAX_SPEED = 0.3

    def get_neighbors(self, grid_map, pos):
        neighbors = []
        x, y = pos
        directions = [(1, 0), (0, 1), (-1, 0), (0, -1)]
        for dx, dy in directions:
            nx, ny = x + dx, y + dy
            if (nx, ny) not in grid_map:  # Equivalent to 0 in the map
                neighbors.append((nx, ny))
        return neighbors

    def plan_path_with_a_star(self, grid_map, start, goal):
        """
        Implements A* pathfinding algorithm.
        Args:
            grid_map (list): Map of the environment.
            start (tuple): Starting position (x, y).
            goal (tuple): Goal position (x, y).

        Returns:
            list: List of points (x, y) representing the optimal path.
        """
        frontier = PriorityQueue()
        frontier.put((0, start))
        came_from = {}
        cost_so_far = {}
        came_from[start] = None
        cost_so_far[start] = 0

        print(len(grid_map))

        while not frontier.empty():
            _, current = frontier.get()

            if current == goal:
                break

            for next in self.get_neighbors(grid_map, current):
                new_cost = cost_so_far[current] + 1  # Uniform cost
                if next not in cost_so_far or new_cost < cost_so_far[next]:
                    cost_so_far[next] = new_cost
                    priority = new_cost + heuristic(goal, next)
                    frontier.put((priority, next))
                    came_from[next] = current

        # Reconstruct path
        path = []
        current = goal
        while current != start:
            path.append(current)
            try:
                current = came_from[current]
            except KeyError as err:
                print(came_from)
                raise err
            # current = came_from[current]
        path.reverse()
        return path

    def follow_path(self, position, orientation, grid_map) -> dict[str, float]:
        command = {"forward": 0.0, "lateral": 0.0, "rotation": 0.0, "grasper": 1}

        self.position = position
        self.orientation = orientation

        if self.path_id is None or not self.path:
            # Vérifiez si la carte est initialisée
            if grid_map is None:
                print("Grid map is not initialized. Cannot plan a path.")
                self.state = DroneState.EXPLORE
                return command

            # Planifier un chemin avec A*
            start = (position[0], position[1])
            goal = self.get_goal_position()
            if start is None or goal is None:
                print("Invalid start or goal position.")
                self.state = DroneState.EXPLORE
                return command

            self.path = self.plan_path_with_a_star(grid_map, start, goal)
            self.path_id = 0

        if self.path_id >= len(self.path):
            self.state = DroneState.TO_RESCUE_CENTER
            self.path_id = None
            return command

        # Mouvement vers le prochain point
        target_pos = self.path[self.path_id]
        command["rotation"] = self.rotate_to_target(target_pos)

        if abs(self.calculate_target_angle(target_pos)) > 0.2:
            command["forward"] = 0.0
        else:
            command["forward"] = min(0.1, self.MAX_SPEED)

        # Vérifiez si le drone est proche de la cible
        if self.is_close_to_target(target_pos):
            self.path_id += 1

        return command

    def get_current_grid_position(self) -> tuple[int, int]:  # DEPRECATED
        """Converts GPS position to grid position."""
        gps_x, gps_y = self.gps_values()
        return int(gps_x), int(gps_y)

    def get_goal_position(self) -> tuple[float, float]:  # TODO Constant target
        """Retourne la position cible basée sur l'état."""
        if self.state == DroneState.EXPLORE:
            return (10, 10)
        if self.state == DroneState.RETURN:
            return (0, 0)  # Retour au point d'origine
        if self.state == DroneState.TO_RESCUE_CENTER:
            return (10, 10)  # Exemple de position du centre de secours
        print(f"Goal position not defined for state {self.state}.")
        return None

    def is_close_to_target(self, target_pos : list[float, float]) -> bool:
        """
        Checks if the drone is close to the target position.
        Used to end the mission.
        """
        gps_x, gps_y = self.position
        return math.sqrt((gps_x - target_pos[0]) ** 2 + (gps_y - target_pos[1]) ** 2) < 50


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

        # Rotation vers la cible
        return self.rotate_to_angle(target_angle, angular_vel_controller=angular_vel_contoller, angle_tolerance=angle_tolerance)

    def calculate_target_angle(self, target_pos):
        """
        Calcule l'angle cible entre la position actuelle et une position cible,
        puis le normalise par rapport à la boussole.

        Args:
            target_pos (tuple): La position cible sous la forme (x, y).

        Returns:
            float: L'angle normalisé vers la cible.
        """
        gps_x, gps_y = self.position
        target_angle = math.atan2(target_pos[1] - gps_y, target_pos[0] - gps_x)

        normalized_angle = normalize_angle(target_angle - self.orientation)

        return normalized_angle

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

            print(f"Rotating: Target angle={target_angle}")

            if target_angle > 0:
                rotation = angular_vel_controller + target_angle * 0.01
            else:
                rotation = - angular_vel_controller + target_angle * 0.01
        else:
            rotation = 0.0

        return rotation