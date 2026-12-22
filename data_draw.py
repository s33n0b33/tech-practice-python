"""Рисование поверх графика и сохранение размеченного изображения."""
import tkinter as tk
from tkinter import colorchooser, ttk

from PIL import Image, ImageDraw

from data_visual import VisualApp

DEFAULT_WIDTH = 6
DEFAULT_COLOR = "#164E5E"


class DrawApp(VisualApp):
    title = "Визуализация и разметка графиков"

    def __init__(self, root):
        self.drawing = False
        self.brush = DEFAULT_COLOR
        self.overlay = None
        self.before_stroke = None
        self.last_point = None
        self.stroke_bounds = None
        super().__init__(root)
        self.canvas.bind("<ButtonPress-1>", self.begin_stroke)
        self.canvas.bind("<B1-Motion>", self.extend_stroke)
        self.canvas.bind("<ButtonRelease-1>", self.end_stroke)
        self.canvas.bind("<Button-2>", self.stop_drawing)
        self.canvas.bind("<Button-3>", self.stop_drawing)
        self.canvas.bind("<Control-Button-1>", self.stop_drawing)
        root.bind("<Control-z>", self.undo)
        if root.tk.call("tk", "windowingsystem") == "aqua":
            root.bind("<Command-z>", self.undo)

    def build_toolbar(self):
        super().build_toolbar()
        self.mode_button = tk.Button(self.toolbar, text="Карандаш", command=self.toggle)
        self.mode_button.pack(side="left", padx=(12, 4))
        self.width = tk.StringVar(self.root, str(DEFAULT_WIDTH))
        ttk.Label(self.toolbar, text="Толщина").pack(side="left")
        tk.Spinbox(self.toolbar, from_=1, to=40, width=3, textvariable=self.width).pack(side="left")
        ttk.Button(self.toolbar, text="Цвет", command=self.choose_color).pack(side="left", padx=(6, 2))
        self.swatch = tk.Canvas(self.toolbar, width=16, height=16, bg=self.brush, highlightthickness=1)
        self.swatch.pack(side="left")
        self.swatch.bind("<Button-1>", self.choose_color)

    def choose_color(self, _event=None):
        _, color = colorchooser.askcolor(self.brush, parent=self.root, title="Цвет карандаша")
        if color is not None:
            self.brush = color
            self.swatch.configure(bg=color)

    def toggle(self):
        if self.drawing:
            self.stop_drawing()
        else:
            self.drawing = True
            self.mode_button.configure(relief="sunken")
            try:
                self.canvas.configure(cursor="pencil")
            except tk.TclError:
                self.canvas.configure(cursor="crosshair")

    def stop_drawing(self, _event=None):
        self.end_stroke()
        self.drawing = False
        self.mode_button.configure(relief="raised")
        self.canvas.configure(cursor="")
        return "break"

    def axes_changed(self):
        self.stop_drawing()
        self.overlay = None
        self.before_stroke = None
        super().axes_changed()

    def image(self):
        if self.overlay is None:
            return self.base_image
        if self.overlay.size != self.base_image.size:
            self.overlay = self.overlay.resize(self.base_image.size, Image.Resampling.NEAREST)
            if self.before_stroke is not None:
                self.before_stroke = self.before_stroke.resize(self.base_image.size, Image.Resampling.NEAREST)
        return Image.alpha_composite(self.base_image, self.overlay)

    def chart_bounds(self):
        if self.base_image is None:
            return None
        left, bottom, right, top = self.axes.bbox.extents
        height = self.base_image.height
        return int(left), int(height-top), int(right), int(height-bottom)

    @staticmethod
    def inside(point, bounds):
        return bounds is not None and bounds[0] <= point[0] < bounds[2] and bounds[1] <= point[1] < bounds[3]

    def begin_stroke(self, event):
        point = (event.x, event.y)
        bounds = self.chart_bounds()
        if not self.drawing or not self.inside(point, bounds):
            return
        if self.overlay is None:
            self.overlay = Image.new("RGBA", self.base_image.size)
        self.before_stroke = self.overlay.copy()
        try:
            self.stroke_width = max(1, min(40, int(self.width.get())))
        except ValueError:
            self.stroke_width = DEFAULT_WIDTH
        self.width.set(str(self.stroke_width))
        self.stroke_color = self.brush
        self.stroke_bounds = bounds
        self.last_point = point
        self.paint(point, point)
        self.refresh_picture()

    def paint(self, start, end):
        fill = ImageDraw.Draw(self.overlay)
        dx, dy = end[0]-start[0], end[1]-start[1]
        steps = max(abs(dx), abs(dy), 1)
        left, top, right, bottom = self.stroke_bounds
        half = self.stroke_width//2
        for step in range(steps+1):
            x = start[0]+round(dx*step/steps)-half
            y = start[1]+round(dy*step/steps)-half
            x0, y0 = max(left,x), max(top,y)
            x1, y1 = min(right-1,x+self.stroke_width-1), min(bottom-1,y+self.stroke_width-1)
            if x0 <= x1 and y0 <= y1:
                fill.rectangle((x0,y0,x1,y1), fill=self.stroke_color)

    def extend_stroke(self, event):
        if self.last_point is None:
            return
        point = (event.x,event.y)
        if self.inside(point,self.stroke_bounds):
            self.paint(self.last_point, point)
            self.last_point = point
            self.refresh_picture()
        else:
            self.end_stroke()

    def end_stroke(self, _event=None):
        self.last_point = None
        self.stroke_bounds = None

    def undo(self, _event=None):
        if self.last_point is None and self.before_stroke is not None:
            self.overlay = self.before_stroke
            self.before_stroke = None
            self.refresh_picture()
        return "break"


if __name__ == "__main__":
    window = tk.Tk()
    DrawApp(window)
    window.mainloop()
