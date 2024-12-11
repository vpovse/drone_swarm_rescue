# TODO

- __Trois Algorithmes pour SLAM à faire:__
    1. Mapping (Lidar to grid) @Théo
    2. Path planning (D / A - STAR) @Mellila
    3. Localisation (filtre kalman / complémentaire) @Valentin
    4. Intégration @Valentin

__A faire pour 28 et 29 dec__


# Stratégie

## Stratégie Principale

Les 10 drones se répartissent des zones différentes de la map. Ils évoluent de façon indépendante pour l’exploration et le rapatriement.

## Parties
_Préambule: se familiariser avec l'algorithme SLAM et son utilisation avec PythonRobotics._ 

### Navigation
1. Exploration (explorer la map et trouver des blessés) 
2. Rapatriement des blessés
3. Retour à la navigation depuis la zone où la dernière personne a été trouvée
4. Retour du drone dans la zone de départ
5. (Détection des zones spéciales)
### Communication entre les drones
- ID du drone
- SLAM map
- Position d’un blessé en attente
- _à compléter …_

