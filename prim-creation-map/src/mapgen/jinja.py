import os

from jinja2 import Template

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

def generate_map(dictionnary : dict, output : str):
    # Load template and render it
    with open("src/mapgen/template.jinja", "r") as file:
        template = Template(file.read())

    rendered_code = template.render(dictionnary)

    if os.path.exists(output):
        os.remove(output)

    with open(output, 'a') as file:
        file.write(rendered_code)
