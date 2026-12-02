import tkinter as tk
from tkinter import messagebox


class Timer:
    def __init__(self, root):
        self.root = root
        self.root.title("Таймер")
        self.root.geometry("350x300")
        self.root.resizable(False, False)
        self.root.configure(bg="#222831")

        self.remaining = 0
        self.total_time = 0
        self.running = False
        self.paused = False
        self.after_id = None

        self.title_label = tk.Label(
            root,
            text="Таймер",
            font=("Arial", 20, "bold"),
            bg="#222831",
            fg="white"
        )
        self.title_label.pack(pady=10)

        # Поля настройки времени
        settings_frame = tk.Frame(root, bg="#222831")
        settings_frame.pack(pady=10)

        tk.Label(
            settings_frame,
            text="Минуты:",
            font=("Arial", 12),
            bg="#222831",
            fg="white"
        ).grid(row=0, column=0, padx=5)

        self.minutes_entry = tk.Entry(
            settings_frame,
            width=5,
            font=("Arial", 14),
            justify="center"
        )
        self.minutes_entry.grid(row=0, column=1, padx=5)
        self.minutes_entry.insert(0, "1")

        tk.Label(
            settings_frame,
            text="Секунды:",
            font=("Arial", 12),
            bg="#222831",
            fg="white"
        ).grid(row=0, column=2, padx=5)

        self.seconds_entry = tk.Entry(
            settings_frame,
            width=5,
            font=("Arial", 14),
            justify="center"
        )
        self.seconds_entry.grid(row=0, column=3, padx=5)
        self.seconds_entry.insert(0, "0")

        # Отображение времени
        self.timer_label = tk.Label(
            root,
            text="01:00",
            font=("Arial", 40, "bold"),
            bg="#222831",
            fg="#00ADB5"
        )
        self.timer_label.pack(pady=15)

        buttons_frame = tk.Frame(root, bg="#222831")
        buttons_frame.pack(pady=10)

        self.start_button = tk.Button(
            buttons_frame,
            text="Старт",
            command=self.start,
            width=10
        )
        self.start_button.grid(row=0, column=0, padx=5)

        self.pause_button = tk.Button(
            buttons_frame,
            text="Пауза",
            command=self.pause,
            width=10
        )
        self.pause_button.grid(row=0, column=1, padx=5)

        self.reset_button = tk.Button(
            buttons_frame,
            text="Сброс",
            command=self.reset,
            width=10
        )
        self.reset_button.grid(row=0, column=2, padx=5)

        self.root.protocol("WM_DELETE_WINDOW", self.close)

    def start(self):
        if self.running:
            return

        if not self.paused:
            try:
                minutes = int(self.minutes_entry.get())
                seconds = int(self.seconds_entry.get())

                if minutes < 0 or seconds < 0 or seconds > 59:
                    raise ValueError

                self.total_time = minutes * 60 + seconds

                if self.total_time == 0:
                    messagebox.showwarning(
                        "Ошибка",
                        "Установите время больше нуля."
                    )
                    return

                self.remaining = self.total_time

            except ValueError:
                messagebox.showerror(
                    "Ошибка",
                    "Введите корректные минуты и секунды."
                )
                return

        self.running = True
        self.paused = False
        self.update_timer()

    def pause(self):
        if self.running:
            self.running = False
            self.paused = True

            if self.after_id is not None:
                self.root.after_cancel(self.after_id)
                self.after_id = None

        elif self.paused:
            self.start()

    def reset(self):
        if self.after_id is not None:
            self.root.after_cancel(self.after_id)
            self.after_id = None

        self.running = False
        self.paused = False

        try:
            minutes = int(self.minutes_entry.get())
            seconds = int(self.seconds_entry.get())

            if minutes < 0 or seconds < 0 or seconds > 59:
                raise ValueError

            self.remaining = minutes * 60 + seconds
            self.total_time = self.remaining

            self.display_time()
            self.timer_label.config(fg="#00ADB5")

        except ValueError:
            self.timer_label.config(text="00:00")

    def update_timer(self):
        if not self.running:
            return

        self.display_time()
        self.update_color()

        if self.remaining <= 0:
            self.running = False
            self.paused = False
            self.after_id = None

            messagebox.showinfo(
                "Таймер",
                "Время вышло!"
            )
            return

        self.remaining -= 1
        self.after_id = self.root.after(1000, self.update_timer)

    def display_time(self):
        minutes = self.remaining // 60
        seconds = self.remaining % 60

        self.timer_label.config(
            text=f"{minutes:02d}:{seconds:02d}"
        )

    def update_color(self):
        if self.total_time <= 0:
            return

        ratio = self.remaining / self.total_time

        if ratio > 0.5:
            color = "#00ADB5"
        elif ratio > 0.2:
            color = "#FFA500"
        else:
            color = "#FF4444"

        self.timer_label.config(fg=color)

    def close(self):
        if self.after_id is not None:
            self.root.after_cancel(self.after_id)

        self.root.destroy()


root = tk.Tk()
timer = Timer(root)
root.mainloop()