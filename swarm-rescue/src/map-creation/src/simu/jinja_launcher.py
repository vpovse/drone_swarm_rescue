import sys
import os
from jinja2 import Template

def render_launcher(template_path: str, context: dict) -> str:
    with open(template_path, "r") as file:
        template = Template(file.read())
    rendered_content = template.render(context)
    return rendered_content

if __name__ == "__main__":
    # Example usage:
    context = {
        "maps" : ["map_intermediate_01", "map_intermediate_02", "map_medium_01", "map_medium_02", "map_final_2022_23", "map_final_2023_24_01", "map_final_2023_24_02", "map_final_2023_24_03"],
        "drone" : "Drone",
        "has_special_zones" : True,
        "stat_saving_enabled" : True,
        "video_capture_enabled" : True,
        "stop_at_first_crash" : False,
        "hide_solution_output" : False
    }

    rendered_launcher = render_launcher("launcher.jinja", context)
    print(rendered_launcher)

    exec(rendered_launcher)
