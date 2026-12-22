"""Визуализация количественных и категориальных столбцов."""
import tkinter as tk
from tkinter import ttk

from matplotlib import colormaps

from data_scatter import ScatterApp, label, plot_scatter
from dataset import df, numeric_columns

PALETTES = (
    "viridis", "plasma", "inferno", "magma", "cividis", "Greys", "Purples", "Blues",
    "Greens", "Oranges", "Reds", "YlOrBr", "YlOrRd", "OrRd", "PuRd", "RdPu",
    "BuPu", "GnBu", "PuBu", "YlGnBu", "PuBuGn", "BuGn", "YlGn", "binary",
    "gist_yarg", "spring", "summer", "autumn", "winter",
)
DEFAULT_PALETTE = "cividis"


ITEM_LABELS = {
    "Anise, badian, coriander, cumin, caraway, fennel and juniper berries, raw":
        "Анис и другие пряности",
    "Chillies and peppers, dry (Capsicum spp., Pimenta spp.), raw": "Сушёный чили и перец",
    "Chillies and peppers, green (Capsicum spp. and Pimenta spp.)": "Зелёный чили и перец",
    "Cinnamon and cinnamon-tree flowers, raw": "Корица и её цветки",
    "Cloves (whole stems), raw": "Гвоздика",
    "Ginger, raw": "Имбирь",
    "Nutmeg, mace, cardamoms, raw": "Мускат, мацис, кардамон",
    "Pepper (Piper spp.), raw": "Перец рода Piper",
    "Vanilla, raw": "Ваниль",
}


def category_label(column, value):
    name = str(value)
    return ITEM_LABELS.get(name, name) if column == "Item" else name


def plot_visual(axes, frame, x, y, palette=DEFAULT_PALETTE):
    cmap = colormaps[palette]
    x_number = x in numeric_columns
    y_number = y in numeric_columns
    if x_number and y_number and x != y:
        plot_scatter(axes, frame, x, y, cmap(0.55))
        return
    if x_number and x == y:
        _, _, bars = axes.hist(frame[x].dropna().astype(float), bins=10, edgecolor="white")
        for i, bar in enumerate(bars):
            bar.set_facecolor(cmap(0.2 + 0.65 * i / 9))
        axes.set(title="Распределение значений", xlabel=label(x), ylabel="Число записей")
        return
    if not x_number and x == y:
        counts = frame[x].dropna().value_counts()
        if not counts.empty:
            colors = [cmap(0.15 + 0.75*i/max(1,len(counts)-1)) for i in range(len(counts))]
            wedges, _ = axes.pie(counts, colors=colors, startangle=90)
            if len(counts) <= 12:
                names = [f"{category_label(x, name)} — {count}" for name, count in counts.items()]
                axes.legend(wedges, names, fontsize=6.5, loc="center left", bbox_to_anchor=(0.97, 0.5))
        axes.set(title=f"Доли категорий: {label(x)}")
        return
    if not x_number:
        counts = frame[x].dropna().value_counts()
        colors = [cmap(0.15 + 0.75*i/max(1,len(counts)-1)) for i in range(len(counts))]
        axes.bar(range(len(counts)), counts, color=colors)
        positions = range(0,len(counts),max(1,(len(counts)+11)//12))
        axes.set_xticks(list(positions), [category_label(x, counts.index[i])[:26] for i in positions],
                       rotation=28, ha="right", fontsize=7)
        axes.set(title="Число записей по категориям", xlabel=label(x), ylabel="Число записей")
        return
    groups = list(frame[[x, y]].dropna().groupby(y, sort=True, observed=True)[x])
    if groups:
        parts = axes.boxplot([values.astype(float) for _, values in groups],
                             vert=False, patch_artist=True, showfliers=True,
                             flierprops={"markersize":2}, manage_ticks=False)
        for i, box in enumerate(parts["boxes"]):
            box.set_facecolor(cmap(0.2 + 0.65*i/max(1,len(groups)-1)))
        positions = range(0,len(groups),max(1,(len(groups)+11)//12))
        axes.set_yticks([i+1 for i in positions], [category_label(y, groups[i][0])[:27] for i in positions], fontsize=7)
        axes.set_ylim(0.5, len(groups)+0.5)
    axes.set(title="Распределение по категориям", xlabel=label(x), ylabel=label(y))


class VisualApp(ScatterApp):
    title = "Визуализация данных"
    columns = tuple(column for column in df if column != "Индекс записи")

    def build_toolbar(self):
        self.palette = tk.StringVar(self.root, DEFAULT_PALETTE)
        ttk.Label(self.toolbar, text="Цветовая схема").pack(side="left", padx=(0, 6))
        choice = ttk.Combobox(self.toolbar, state="readonly", textvariable=self.palette,
                              values=PALETTES, width=12)
        choice.pack(side="left")
        choice.bind("<<ComboboxSelected>>", lambda _event: self.render())

    def plot(self, axes):
        plot_visual(axes, df, self.x.get(), self.y.get(), self.palette.get())


if __name__ == "__main__":
    window = tk.Tk()
    VisualApp(window)
    window.mainloop()
