import matplotlib.pyplot as plt
import numpy as np

# Dictionnaire de la carte
# A ajouter tu peux recopier le dernier qui est print sur le terminal
map_data = ...


# Déterminer les dimensions de la grille
x_coords = [coord[0] for coord in map_data.keys()]
y_coords = [coord[1] for coord in map_data.keys()]
min_x, max_x = min(x_coords), max(x_coords)
min_y, max_y = min(y_coords), max(y_coords)

# Créer une grille vide
grid = np.full((max_y - min_y + 1, max_x - min_x + 1), 'unknown')

# Remplir la grille avec les données de la carte
for (x, y), state in map_data.items():
    grid[y - min_y, x - min_x] = state

# Convertir les états en valeurs numériques
grid = np.where(grid == 'occupied', 1, np.where(grid == 'free', 0, np.where(grid == 'frontier', 2, -1)))

# Afficher la grille
plt.figure(figsize=(5, 5))
plt.imshow(grid, cmap='viridis', interpolation='nearest')
plt.colorbar()
plt.title('Carte de la grille')
plt.xlabel('X')
plt.ylabel('Y')
plt.xticks(np.arange(min_x, max_x + 1, 1.0))
plt.yticks(np.arange(min_y, max_y + 1, 1.0))
plt.gca().invert_yaxis()
plt.show()
