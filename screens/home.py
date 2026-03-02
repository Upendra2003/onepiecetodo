from kivy.uix.screenmanager import Screen
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.image import Image
from kivy.graphics import Color, Rectangle, RoundedRectangle

from services.task_service import TaskService, get_level_info


class TaskItem(BoxLayout):
    """A single task row: [checkbox] [title + xp] [delete]"""

    def __init__(self, task, on_toggle, on_delete, **kwargs):
        super().__init__(**kwargs)
        self.orientation = "horizontal"
        self.size_hint_y = None
        self.height = 52
        self.spacing = 8
        self.padding = [8, 4, 8, 4]
        self.task = task

        # Parchment-row background
        with self.canvas.before:
            Color(1, 0.97, 0.88, 0.85)
            self._bg = RoundedRectangle(pos=self.pos, size=self.size, radius=[8])
        self.bind(pos=self._update_bg, size=self._update_bg)

        # Checkbox button (image toggle)
        cb_src = (
            "assets/ui/checkbox_onn.png"
            if task["completed"]
            else "assets/ui/checkbox_off.png"
        )
        cb_btn = Button(
            background_normal=cb_src,
            background_down=cb_src,
            background_color=(1, 1, 1, 1),
            size_hint=(None, None),
            size=(36, 36),
            border=(0, 0, 0, 0),
        )
        cb_btn.bind(on_release=lambda _: on_toggle(task))

        # Title label
        done = task["completed"]
        title_text = f"[s]{task['title']}[/s]" if done else task["title"]
        title_color = (0.45, 0.45, 0.45, 1) if done else (0.15, 0.06, 0, 1)
        title_lbl = Label(
            text=title_text,
            markup=True,
            color=title_color,
            halign="left",
            valign="middle",
            font_size=15,
        )
        title_lbl.bind(size=title_lbl.setter("text_size"))

        # XP badge
        xp_lbl = Label(
            text=f"+{task.get('xp', 10)}",
            size_hint_x=None,
            width=38,
            font_size=12,
            bold=True,
            color=(0.7, 0.4, 0.0, 1),
        )

        # Delete (X) button
        del_btn = Button(
            text="✕",
            size_hint=(None, None),
            size=(28, 28),
            background_color=(0.75, 0.18, 0.18, 1),
            color=(1, 1, 1, 1),
            bold=True,
            font_size=13,
        )
        del_btn.bind(on_release=lambda _: on_delete(task["_id"]))

        self.add_widget(cb_btn)
        self.add_widget(title_lbl)
        self.add_widget(xp_lbl)
        self.add_widget(del_btn)

    def _update_bg(self, *_):
        self._bg.pos = self.pos
        self._bg.size = self.size


class HomeScreen(Screen):

    def on_enter(self):
        self.load_tasks()

    def load_tasks(self):
        data = TaskService.fetch_data()
        tasks = data.get("tasks", [])
        total_xp = data.get("xp", 0)

        level, progress, level_max, rank = get_level_info(total_xp)

        # Update header labels
        self.ids.rank_label.text = rank
        self.ids.level_label.text = f"Haki Level  {total_xp} / {level * level_max}"
        self.ids.xp_bar.value = progress
        self.ids.xp_bar.max = level_max

        # Rebuild task list
        task_list = self.ids.task_list
        task_list.clear_widgets()
        for task in tasks:
            item = TaskItem(
                task=task,
                on_toggle=self._toggle_task,
                on_delete=self._delete_task,
            )
            task_list.add_widget(item)

    def _toggle_task(self, task):
        TaskService.toggle(task["_id"], not task["completed"])
        self.load_tasks()

    def _delete_task(self, task_id):
        TaskService.delete(task_id)
        self.load_tasks()

    def add_task(self):
        inp = self.ids.task_input
        title = inp.text.strip()
        if title:
            TaskService.add(title)
            inp.text = ""
            self.load_tasks()
