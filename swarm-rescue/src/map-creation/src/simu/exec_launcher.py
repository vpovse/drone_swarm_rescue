from PyQt5.QtCore import QThread

from simu.jinja_launcher import render_launcher

class LauncherThread(QThread):
    def __init__(self, parent=None, context=None):
        super().__init__(parent)
        
        self.context = context

    def run(self):
        rendered_launcher = render_launcher("src/simu/launcher.jinja", self.context)
        exec(rendered_launcher)

        exit(0)