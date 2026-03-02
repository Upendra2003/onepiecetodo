from kivy.app import App
from kivy.lang import Builder
from kivy.uix.screenmanager import ScreenManager

from screens.home import HomeScreen
from screens.widget import WidgetScreen

Builder.load_file("ui.kv")


class PirateApp(App):
    def build(self):
        sm = ScreenManager()
        sm.add_widget(HomeScreen(name="home"))
        sm.add_widget(WidgetScreen(name="widget"))
        return sm


if __name__ == "__main__":
    PirateApp().run()