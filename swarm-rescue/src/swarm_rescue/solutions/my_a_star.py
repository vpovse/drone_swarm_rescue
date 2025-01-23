import math
import random
from queue import PriorityQueue
from typing import Dict, List, Tuple, Optional
from solutions.my_drone_state import DroneState
from spg_overlay.utils.utils import normalize_angle


def heuristic(a: Tuple[float, float], b: Tuple[float, float]) -> float:
    """Heuristique de distance Manhattan pour l'algorithme A*."""
    return abs(a[0] - b[0]) + abs(a[1] - b[1])


class AStar:
    def __init__(self):
        self.path: List[Tuple[float, float]] = []
        self.path_id: Optional[int] = None
        self.state: DroneState = DroneState.EXPLORE

        self.position: Tuple[float, float] = (0, 0)
        self.orientation: float = 0.0
        self.MAX_SPEED: float = 0.3

    def get_neighbors(self, walls: Dict[Tuple[float, float], bool], pos: Tuple[float, float]) -> List[Tuple[float, float]]:
        neighbors = []
        x, y = pos
        directions = [(1, 0), (0, 1), (-1, 0), (0, -1)]
        for dx, dy in directions:
            nx, ny = x + dx, y + dy
            if (nx, ny) not in walls:
                neighbors.append((nx, ny))
        return neighbors

    def plan_path_with_a_star(self, walls: Dict[Tuple[float, float], bool], start: Tuple[float, float], goal: Tuple[float, float]) -> List[Tuple[float, float]]:
        frontier = PriorityQueue()
        frontier.put((0, start))
        came_from = {start: None}
        cost_so_far = {start: 0}

        while not frontier.empty():
            _, current = frontier.get()

            if current == goal:
                break

            for next_pos in self.get_neighbors(walls, current):
                new_cost = cost_so_far[current] + 1
                if next_pos not in cost_so_far or new_cost < cost_so_far[next_pos]:
                    cost_so_far[next_pos] = new_cost
                    priority = new_cost + heuristic(goal, next_pos)
                    frontier.put((priority, next_pos))
                    came_from[next_pos] = current

        path = []
        current = goal
        while current != start:
            path.append(current)
            current = came_from.get(current)
            if current is None:
                return []
        path.reverse()
        return path

    def follow_path(self, position: Tuple[float, float], orientation: float, walls: Dict[Tuple[float, float], bool]) -> dict:
        """
        Suit le chemin planifié en mettant à jour le goal à chaque itération.
        """
        command = {"forward": 0.0, "lateral": 0.0, "rotation": 0.0, "grasper": 1}

        self.position = position
        self.orientation = orientation

        # Recalculer le goal à chaque itération
        goal = self.get_goal_position(walls)  # Dynamique : goal mis à jour à chaque cycle

        if goal is None:
            print("Aucun objectif valide trouvé.")
            return command

        print(f"Goal mis à jour : {goal}")

        # Si le chemin est vide ou si nous avons atteint la cible
        if self.path_id is None or not self.path or self.is_close_to_target(self.path[self.path_id]):
            # Planifier un nouveau chemin vers le goal
            start = (round(position[0]), round(position[1]))
            self.path = self.plan_path_with_a_star(walls, start, goal)
            self.path_id = 0

        if not self.path:
            print("Chemin vide après recalcul.")
            return command

        # Mouvement vers le prochain point
        target_pos = self.path[self.path_id]
        command["rotation"] = self.rotate_to_target(target_pos)

        if abs(self.calculate_target_angle(target_pos)) > 0.2:
            command["forward"] = 0.0
        else:
            command["forward"] = min(0.3, self.MAX_SPEED)

        # Vérifiez si le drone est proche de la cible
        if self.is_close_to_target(target_pos):
            self.path_id += 1  # Passe au point suivant du chemin

        return command



    def get_goal_position(self, walls: Dict[Tuple[float, float], bool]) -> Optional[Tuple[float, float]]:
        if self.state == DroneState.EXPLORE:
            goal_candidates = [
                (x, y) for x in range(-10, 10) for y in range(-10, 10) if (x, y) not in walls
            ]
            return random.choice(goal_candidates) if goal_candidates else None
        elif self.state == DroneState.TO_RESCUE_CENTER:
            return (0, 0)
        else:
            return None

    def is_close_to_target(self, target_pos: Tuple[float, float]) -> bool:
        return math.sqrt((self.position[0] - target_pos[0]) ** 2 + (self.position[1] - target_pos[1]) ** 2) < 1.0

    def calculate_target_angle(self, target_pos: Tuple[float, float]) -> float:
        gps_x, gps_y = self.position
        target_angle = math.atan2(target_pos[1] - gps_y, target_pos[0] - gps_x)
        normalized_angle = normalize_angle(target_angle - self.orientation)
        return normalized_angle

    def rotate_to_target(self, target_pos: Tuple[float, float], angular_vel_controller=0.15, angle_tolerance=0.2) -> float:
        target_angle = self.calculate_target_angle(target_pos)
        return self.rotate_to_angle(target_angle, angular_vel_controller=angular_vel_controller, angle_tolerance=angle_tolerance)

    def rotate_to_angle(self, target_angle: float, angular_vel_controller=0.15, angle_tolerance=0.2) -> float:
        if abs(target_angle) > angle_tolerance:
            if target_angle > 0:
                rotation = angular_vel_controller + target_angle * 0.01
            else:
                rotation = - angular_vel_controller + target_angle * 0.01
        else:
            rotation = 0.0
        return rotation
