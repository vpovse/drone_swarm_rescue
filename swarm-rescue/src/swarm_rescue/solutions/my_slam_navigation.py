import math
from typing import Optional
import matplotlib.pyplot as plt

from solutions.my_drone_state import DroneState
from solutions.my_wall_detection import update_walls
from solutions.my_dwa import DWA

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


    def control(self):
        """
        Perform SLAM with detection of walls and frontier based exploration
        """
        command = {"forward": 0.0, "lateral": 0.0, "rotation": 0.0, "grasper": 0}

        # Step 1: Fetch data
        # print("S1: Fetch data")
        lidar_sensor = self.lidar()
        compass_sensor = self.compass()
        semantic_sensor = self.semantic_values()
        odometer_sensor = self.odometer_values()
        gps_values = self.gps_values()

        # Step 2: Transform Lidar points to global frame
        # Get the gps position of walls based on the lidar values
        if lidar_sensor is not None:
            self.walls = update_walls(self.walls, lidar_sensor.get_sensor_values(), gps_values, compass_sensor.get_sensor_values())

        # Step 3: add cases to the known map for frontier based exploration
        # Add free case
        # Add occupied cases according to gps wall position
        # Add frontier cases
        self.update_map(gps_values, lidar_sensor.get_sensor_values())
        #self.display_map_as_table()

        self.goal = (-310, -180)
        speed, rot, _ = self.dwa.next_step(self.measured_gps_position(), compass_sensor.get_sensor_values(), self.goal, lidar_sensor.get_sensor_values())

        command = {"forward": speed, "lateral": 0.0, "rotation": rot, "grasper": 0}

        return command

    def update_map(self, gps_pos, lidar_values, cell_size=30, lidar_range=300):
        """
        Met à jour la carte en fonction des murs et du LiDAR.
        """
        def discretize(pos, cell_size):
            """ Convertit une position en coordonnées de grille carrée. """
            # Vérifier si les coordonnées sont des NaN
            if math.isnan(pos[0]) or math.isnan(pos[1]):
                print(f"Coordonnée NaN détectée : {pos}")
                return None  # Ou retourner un "dummy" si tu veux ignorer cette position

            # Sinon, procéder à la conversion comme d'habitude
            return (round(pos[0] / cell_size) * cell_size,
                    round(pos[1] / cell_size) * cell_size)

        # 1️⃣ Discrétisation de la position du drone
        drone_cell = discretize(gps_pos, cell_size)
        if drone_cell is None:
            return  # Si la discrétisation échoue, on arrête la mise à jour

        # Ajouter la cellule actuelle comme "free"
        self.map[drone_cell] = "free"

        # 🔹 2️⃣ Ajouter les murs détectés comme "occupied"
        for wall_pos in list(self.walls.keys()):
            # Ne pas ajouter un mur si la case est déjà occupée
            if wall_pos not in self.map or self.map[wall_pos] != "occupied":
                self.map[wall_pos] = "occupied"

        # 🔹 3️⃣ Détection des cases "free" dans le rayon du LiDAR
        angle_step = 2 * math.pi / (len(lidar_values) - 1) # Résolution angulaire du LiDAR
        for i, distance in enumerate(lidar_values):
            if distance > lidar_range:  # Ignorer les valeurs hors de portée
                continue

            # Calculer la position en coordonnées globales
            angle = i * angle_step
            fx = gps_pos[0] + distance * math.cos(angle)
            fy = gps_pos[1] + distance * math.sin(angle)
            free_cell = discretize((fx, fy), cell_size)

            if free_cell is None:
                continue  # Si la discrétisation échoue, on passe à la prochaine

            # Ajouter la case comme "free" si elle n'est pas occupée
            if free_cell not in self.map or self.map[free_cell] != "occupied":
                self.map[free_cell] = "free"

        # 🔹 4️⃣ Ajouter les frontières (cases inconnues adjacentes aux "free")
        directions = [(cell_size, 0), (-cell_size, 0), (0, cell_size), (0, -cell_size)]
        for (fx, fy), typ in list(self.map.items()):
            if typ == "free":
                for dx, dy in directions:
                    neighbor = (fx + dx, fy + dy)
                    # La case voisine est une frontière si elle est inconnue
                    if neighbor not in self.map:
                        self.map[neighbor] = "frontier"


    def display_map_as_table(self):
        """
        Affiche la carte sous forme de tableau avec 3 colonnes :
        - Colonne 1 : 'free' cases
        - Colonne 2 : 'occupied' cases
        - Colonne 3 : 'frontier' cases
        """
        # Créer des listes pour chaque type de case
        free_cases = []
        occupied_cases = []
        frontier_cases = []

        # Parcourir la carte et ajouter les cases dans les bonnes listes
        for (x, y), typ in self.map.items():
            if typ == "free":
                free_cases.append(f"({x}, {y})")
            elif typ == "occupied":
                occupied_cases.append(f"({x}, {y})")
            elif typ == "frontier":
                frontier_cases.append(f"({x}, {y})")

        # Affichage du tableau
        print(f"{'Free Cases':<20} {'Occupied Cases':<20} {'Frontier Cases':<20}")
        print("-" * 60)  # Ligne séparatrice

        # Nombre maximum de lignes à afficher
        max_lines = max(len(free_cases), len(occupied_cases), len(frontier_cases))

        for i in range(max_lines):
            # Afficher les éléments de chaque colonne (si la ligne existe, sinon vide)
            free_case = free_cases[i] if i < len(free_cases) else ""
            occupied_case = occupied_cases[i] if i < len(occupied_cases) else ""
            frontier_case = frontier_cases[i] if i < len(frontier_cases) else ""

            # Afficher la ligne
            print(f"{free_case:<20} {occupied_case:<20} {frontier_case:<20}")


        print("__________________________________________________________\n")

    def display_map(self):
        """
        Affiche la carte actuelle sous forme de grille.
        - "free" en vert 🟩
        - "occupied" en noir ⬛
        - "frontier" en bleu 🟦
        """
        if not self.map:
            print("📭 La carte est vide !")
            return

        # Récupérer toutes les coordonnées
        x_vals = [pos[0] for pos in self.map.keys()]
        y_vals = [pos[1] for pos in self.map.keys()]

        # Déterminer les limites de la carte
        min_x, max_x = min(x_vals), max(x_vals)
        min_y, max_y = min(y_vals), max(y_vals)

        # Créer une figure
        fig, ax = plt.subplots(figsize=(8, 8))

        # Couleurs pour chaque type de case
        colors = {"free": "green", "occupied": "black", "frontier": "blue"}

        # Afficher chaque case
        for (x, y), typ in self.map.items():
            ax.add_patch(plt.Rectangle((x, y), 1, 1, color=colors.get(typ, "gray")))

        # Ajuster les axes
        ax.set_xlim(min_x - 1, max_x + 1)
        ax.set_ylim(min_y - 1, max_y + 1)
        ax.set_xticks(range(min_x, max_x + 1, 1))
        ax.set_yticks(range(min_y, max_y + 1, 1))
        ax.grid(True, which="both", linestyle="--", linewidth=0.5)
        ax.set_aspect("equal")

        # Afficher le résultat
        plt.title("Carte du drone 🛰️")
        plt.show()


    def define_message_for_all(self):
        """
        No communication needed for this single drone scenario.
        """
        pass
