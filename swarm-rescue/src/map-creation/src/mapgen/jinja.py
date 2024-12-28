import os

from jinja2 import Template

# DEPRECATED
example_data = {
    "name" : "MyMapIntermediate01",
    "timestep_limit" : 2000,
    "walltime_limit" : 120,
    "size_area" : {
        "width" : 800,
        "height" : 500
    },
    "return_area" : {
        "width" : 90,
        "height" : 90,
        "x" : 295,
        "y" : 118,
    },
    "rescue_center" : {
        "width" : 90,
        "height" : 90,
        "x" : 295,
        "y" : 118,
    },
    "no_gps_zone" : {
        "width" : 90,
        "height" : 90,
        "x" : 295,
        "y" : 118,
    },
    "no_com_zone" : {
        "width" : 90,
        "height" : 90,
        "x" : 295,
        "y" : 118,
    },
    "kill_zone" : {
        "width" : 90,
        "height" : 90,
        "x" : 295,
        "y" : 118,
    },
    "persons" : {
        "nb_wounded_persons" : 2,
        "wounded_persons" : [
            {
                "x" : -310,
                "y" : -180,
                "path" : [
                    {
                        "x" : -260,
                        "y" : -170
                    },
                    {
                        "x" : -360,
                        "y" : -190
                    }
                ]
            },
            {
                "x" : -320,
                "y" : -180,
                "path" : []
            }
        ]
    },
    "drones" : [
        {
            "x" : 295,
            "y" : 118,
            "a" : 0
        },
        {
            "x" : 300,
            "y" : 125,
            "a" : 90
        }
    ],
    "boxes": [
        {
            "x" : 295,
            "y" : 118,
            "width" : 90,
            "height" : 90
        },
        {
            "x" : 300,
            "y" : 125,
            "width" : 90,
            "height" : 90
        }
    ],
    "walls": [
        {
            "x1" : 295,
            "y1" : 118,
            "x2" : 295,
            "y2" : 118
        },
        {
            "x1" : 300,
            "y1" : 125,
            "x2" : 300,
            "y2" : 125
        },
        {
            "x1" : 295,
            "y1" : 118,
            "x2" : 300,
            "y2" : 125
        }
    ]
}

def check_json(dictionnary : dict):
        if "name" not in dictionnary:
            return "Le nom de la map est manquant"
        if dictionnary["name"] == "":
            return "Le nom de la map ne peut pas être vide"
        
        if "timestep_limit" not in dictionnary:
            return "La limite de temps est manquante"
        if not dictionnary["timestep_limit"]:
            return "La limite de temps n'est pas valide"
        
        if "walltime_limit" not in dictionnary:
            return "La limite de temps est manquante"
        if not dictionnary["walltime_limit"]:
            return "La limite de temps n'est pas valide"

        if "size_area" not in dictionnary:
            return "La taille de la map est manquante"
        if not dictionnary["size_area"]:
            return "La taille de la map n'est pas valide"
        
        if "return_area" not in dictionnary:
            return "La zone de retour est manquante"
        if not dictionnary["return_area"]["width"] or not dictionnary["return_area"]["height"]:
            return "La zone de retour n'est pas valide"

        if "rescue_center" not in dictionnary:
            return "Le centre de secours est manquant"
        if not dictionnary["rescue_center"]["width"] or not dictionnary["rescue_center"]["height"]:
            return "Le centre de secours n'est pas valide"
        
        if len(dictionnary["drones"]) == 0:
            return "Aucun drone placé"
        if len(dictionnary["persons"]) == 0:
            return "Aucune personne à sauver"

        return True  # All good
        

def generate_map(dictionnary : dict, output : str):
    # Load template and render it
    with open("src/mapgen/template.jinja", "r") as file:
        template = Template(file.read())

    try:
        rendered_code = template.render(dictionnary)
    except Exception as e:
        print("Error rendering template: " + str(e))
        print(dictionnary)

    if os.path.exists(output):
        os.remove(output)

    with open(output, 'a') as file:
        file.write(rendered_code)
