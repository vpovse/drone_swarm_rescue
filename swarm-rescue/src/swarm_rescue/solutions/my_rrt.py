import math
from typing import List, Tuple, Dict
import random


class RRT:
    def __init__(self, step_size=1.0, max_iterations=500, goal_tolerance=0.5):
        self.step_size = step_size
        self.max_iterations = max_iterations
        self.goal_tolerance = goal_tolerance

    def plan_path(self, start: Tuple[float, float], goal: Tuple[float, float], walls: Dict[Tuple[int, int], int]) -> List[Tuple[float, float]]:
        nodes = [start]
        edges = {}
        for _ in range(self.max_iterations):
            # Sample a random point
            random_point = self.sample_random_point(goal)

            # Find the nearest node in the tree
            nearest_node = self.nearest_node(nodes, random_point)

            # Extend towards the random point
            new_node = self.extend(nearest_node, random_point)

            # Check if the path is valid
            if not self.check_collision(nearest_node, new_node, walls):
                nodes.append(new_node)
                edges[new_node] = nearest_node

                # Check if goal is reached
                if self.distance(new_node, goal) < self.goal_tolerance:
                    return self.construct_path(edges, start, new_node)

        # If no path is found, return an empty list
        return []

    def sample_random_point(self, goal: Tuple[float, float]) -> Tuple[float, float]:
        # Favor goal to improve convergence
        if random.random() < 0.2:  # 20% chance to pick the goal
            return goal
        else:
            return (random.uniform(-10, 10), random.uniform(-10, 10))

    def nearest_node(self, nodes: List[Tuple[float, float]], point: Tuple[float, float]) -> Tuple[float, float]:
        return min(nodes, key=lambda node: self.distance(node, point))

    def extend(self, from_node: Tuple[float, float], to_point: Tuple[float, float]) -> Tuple[float, float]:
        angle = math.atan2(to_point[1] - from_node[1], to_point[0] - from_node[0])
        new_x = from_node[0] + self.step_size * math.cos(angle)
        new_y = from_node[1] + self.step_size * math.sin(angle)
        return (new_x, new_y)

    def check_collision(self, from_node: Tuple[float, float], to_node: Tuple[float, float], walls: Dict[Tuple[int, int], int]) -> bool:
        for wall in walls.keys():
            if self.line_intersects_wall(from_node, to_node, wall):
                return True
        return False

    def line_intersects_wall(self, from_node: Tuple[float, float], to_node: Tuple[float, float], wall: Tuple[int, int]) -> bool:
        """
        Check if a line segment (from_node to to_node) comes close to a wall point.
        """
        x1, y1 = from_node
        x2, y2 = to_node
        wx, wy = wall

        def distance_to_line(px, py, x1, y1, x2, y2):
            """Compute the distance from a point (px, py) to a line segment (x1, y1, x2, y2)."""
            line_mag = math.sqrt((x2 - x1)**2 + (y2 - y1)**2)
            if line_mag < 1e-6:
                return math.sqrt((px - x1)**2 + (py - y1)**2)
            u = ((px - x1) * (x2 - x1) + (py - y1) * (y2 - y1)) / (line_mag**2)
            u = max(0, min(1, u))
            closest_x = x1 + u * (x2 - x1)
            closest_y = y1 + u * (y2 - y1)
            return math.sqrt((px - closest_x)**2 + (py - closest_y)**2)

        DISTANCE_THRESHOLD = 0.1  # Adjust as needed
        return distance_to_line(wx, wy, x1, y1, x2, y2) < DISTANCE_THRESHOLD

    def distance(self, point1: Tuple[float, float], point2: Tuple[float, float]) -> float:
        return math.sqrt((point1[0] - point2[0]) ** 2 + (point1[1] - point2[1]) ** 2)

    def construct_path(self, edges: Dict[Tuple[float, float], Tuple[float, float]], start: Tuple[float, float], goal: Tuple[float, float]) -> List[Tuple[float, float]]:
        path = [goal]
        while path[-1] != start:
            path.append(edges[path[-1]])
        path.reverse()
        return path
