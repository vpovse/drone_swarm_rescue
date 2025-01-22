import numpy as np

points = np.loadtxt("lidar_points.txt")


import matplotlib.pyplot as plt

plt.scatter([p[0] for p in points], [p[1] for p in points])
plt.axis('equal')
plt.show()

points = np.loadtxt("lidar_polar_points.txt")
plt.polar(np.linspace(0, 2 * np.pi, len(points)), points, 'ro')
plt.grid(True)
plt.show()