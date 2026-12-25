import sys

from kivymd.app import MDApp  # KivyMD first
from kivy.clock import Clock
from kivy.core.window import Window
from kivy.lang import Builder
from kivy.tests.common import UnitTestTouch

from kivymd.app import MDApp

KV = """
MDScreen:
    MDButton:
        id: button
        pos_hint: {"center_x": .5, "center_y": .5}
        MDButtonText:
            text: "Tap me"
"""


class Example(MDApp):
    def build(self):
        return Builder.load_string(KV)

    def on_start(self):
        Clock.schedule_once(self.tap, 1)

    def tap(self, *args):
        button = self.root.ids.button
        touch = UnitTestTouch(*button.to_window(*button.center))
        touch.touch_down()
        Clock.schedule_once(lambda *_: touch.touch_up(), 0.2)
        Clock.schedule_once(self.done, 1)

    def done(self, *args):
        print("TAP WORKED", flush=True)
        self.stop()


Example().run()
