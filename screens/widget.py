from kivy.uix.screenmanager import Screen
from kivy.uix.label import Label

from services.task_service import TaskService, get_level_info


class WidgetScreen(Screen):

    def on_enter(self):
        self.load_data()

    def load_data(self):
        data = TaskService.fetch_data()
        tasks = data.get("tasks", [])[:3]
        total_xp = data.get("xp", 0)

        _, _, _, rank = get_level_info(total_xp)
        self.ids.widget_xp_label.text = f"Total Bounty: {total_xp} XP  |  {rank}"

        task_list = self.ids.widget_task_list
        task_list.clear_widgets()
        for i, task in enumerate(tasks, 1):
            done = task["completed"]
            icon = "✓" if done else "○"
            color = (0.2, 0.65, 0.2, 1) if done else (0.2, 0.08, 0.0, 1)
            lbl = Label(
                text=f"{icon}  {i}. {task['title']}   +{task.get('xp', 10)} XP",
                color=color,
                font_size=15,
                size_hint_y=None,
                height=40,
                halign="left",
                valign="middle",
            )
            lbl.bind(size=lbl.setter("text_size"))
            task_list.add_widget(lbl)
