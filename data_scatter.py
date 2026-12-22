"""Окно выбора осей и точечная диаграмма."""
from datetime import datetime
from pathlib import Path
import tkinter as tk
from tkinter import ttk

from matplotlib.backends.backend_agg import FigureCanvasAgg
from matplotlib.figure import Figure
from PIL import Image

from dataset import LABELS, df, numeric_columns

MARKER = "o"  # Маркер № 3 в таблице задания.


def label(column):
    return LABELS.get(column, column)


def plot_scatter(axes, frame, x, y, color="#20639B"):
    values = frame[x].notna() & frame[y].notna()
    axes.scatter(frame.loc[values, x].astype(float), frame.loc[values, y].astype(float),
                 marker=MARKER, color=color, s=12, alpha=0.48, linewidths=0)
    axes.set(title="Точечная диаграмма", xlabel=label(x), ylabel=label(y))


class ScatterApp:
    title = "Первичная визуализация данных"
    columns = numeric_columns

    def __init__(self, root):
        self.root = root
        root.title(self.title)
        root.geometry("1000x720")
        root.minsize(630, 520)
        root.columnconfigure(1, weight=1)
        root.rowconfigure(1, weight=1)

        self.x = tk.StringVar(root, numeric_columns[0])
        self.y = tk.StringVar(root, numeric_columns[1])
        self.status = tk.StringVar(root)
        self.figure = Figure(figsize=(7, 5), dpi=100, layout="constrained")
        self.axes = self.figure.add_subplot()
        self.renderer = FigureCanvasAgg(self.figure)
        self.base_image = None
        self.photo = None
        self.resize_job = None

        self.toolbar = ttk.Frame(root, padding=(10, 8))
        self.toolbar.grid(row=0, column=0, columnspan=2, sticky="ew")
        ttk.Button(self.toolbar, text="Сохранить PNG", command=self.save).pack(side="right")
        self.build_toolbar()

        left = ttk.LabelFrame(root, text="Ось Y", padding=5)
        left.grid(row=1, column=0, sticky="ns", padx=(8, 0), pady=4)
        bottom = ttk.LabelFrame(root, text="Ось X", padding=5)
        bottom.grid(row=2, column=1, sticky="ew", padx=8)
        for i, column in enumerate(self.columns):
            for parent, variable, row, col in ((left, self.y, i, 0), (bottom, self.x, i//4, i%4)):
                tk.Radiobutton(parent, text=label(column), variable=variable, value=column,
                               indicatoron=False, padx=4, pady=1,
                               command=self.axes_changed).grid(row=row, column=col, sticky="ew", padx=1, pady=1)

        self.canvas = tk.Canvas(root, bg="white", borderwidth=0, highlightthickness=0)
        self.canvas.grid(row=1, column=1, sticky="nsew", padx=8, pady=4)
        self.picture = self.canvas.create_image(0, 0, anchor="nw")
        self.canvas.bind("<Configure>", self.schedule_render)
        ttk.Label(root, textvariable=self.status, padding=(10, 6)).grid(
            row=3, column=0, columnspan=2, sticky="ew")

    def build_toolbar(self):
        ttk.Label(self.toolbar, text="Выберите столбцы для осей").pack(side="left")

    def axes_changed(self):
        self.render()

    def schedule_render(self, _event):
        if self.resize_job is not None:
            self.root.after_cancel(self.resize_job)
        self.resize_job = self.root.after(120, self.render)

    def plot(self, axes):
        plot_scatter(axes, df, self.x.get(), self.y.get())

    def render(self):
        if self.resize_job is not None:
            self.root.after_cancel(self.resize_job)
            self.resize_job = None
        width, height = self.canvas.winfo_width(), self.canvas.winfo_height()
        if width < 100 or height < 100:
            return
        self.figure.set_size_inches(width / self.figure.dpi, height / self.figure.dpi)
        self.axes.clear()
        self.axes.grid(alpha=0.20)
        self.plot(self.axes)
        self.renderer.draw()
        self.base_image = Image.frombytes("RGBA", self.renderer.get_width_height(),
                                          self.renderer.buffer_rgba().tobytes())
        self.refresh_picture()

    def image(self):
        return self.base_image

    def refresh_picture(self):
        image = self.image().convert("RGB")
        width, height = image.size
        # PPM keeps full RGB and is supported by both Tk 8.5 and Tk 8.6.
        ppm = f"P6\n{width} {height}\n255\n".encode() + image.tobytes()
        self.photo = tk.PhotoImage(master=self.root, data=ppm, format="PPM")
        self.canvas.itemconfigure(self.picture, image=self.photo)

    def save(self):
        if self.base_image is None:
            return
        target = Path.cwd() / datetime.now().strftime("graph%H_%M_%S.png")
        try:
            self.image().save(target)
        except OSError as error:
            self.status.set(f"Ошибка записи: {error}")
        else:
            self.status.set(f"Сохранено: {target.name}")


if __name__ == "__main__":
    window = tk.Tk()
    ScatterApp(window)
    window.mainloop()
