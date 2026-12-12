"""
Визуализация чистой семантической сети предметной области
«Прогнозирование оценки на экзамене» с крупным читаемым шрифтом.
Сохраняет файл semantic_network.png.
"""

import math
import matplotlib.pyplot as plt
from matplotlib.patches import Ellipse


def draw_oval(ax, x, y, text, w=3.15, h=1.25, fc="white", fontsize=9.8):
    oval = Ellipse(
        (x, y),
        width=w,
        height=h,
        facecolor=fc,
        edgecolor="black",
        linewidth=1.25,
        zorder=3,
    )
    ax.add_patch(oval)
    ax.text(x, y, text, ha="center", va="center", fontsize=fontsize, color="black", zorder=4)


def ellipse_edge_point(cx, cy, w, h, tx, ty):
    dx = tx - cx
    dy = ty - cy
    if dx == 0 and dy == 0:
        return cx, cy
    a = w / 2.0
    b = h / 2.0
    t = 1.0 / math.hypot(dx / a, dy / b)
    return cx + dx * t, cy + dy * t


def draw_edge(ax, pos, sizes, src, dst, label, label_pos=0.5, dy_offset=0.0):
    x1, y1 = pos[src]
    x2, y2 = pos[dst]
    w1, h1 = sizes[src]
    w2, h2 = sizes[dst]

    sx, sy = ellipse_edge_point(x1, y1, w1, h1, x2, y2)
    ex, ey = ellipse_edge_point(x2, y2, w2, h2, x1, y1)

    ax.annotate(
        "",
        xy=(ex, ey),
        xytext=(sx, sy),
        arrowprops=dict(
            arrowstyle="-|>",
            color="black",
            lw=1.1,
            shrinkA=0,
            shrinkB=1,
            mutation_scale=13,
        ),
        zorder=2,
    )

    lx = sx + (ex - sx) * label_pos
    ly = sy + (ey - sy) * label_pos + dy_offset
    ax.text(
        lx, ly, label,
        ha="center", va="center",
        fontsize=8.3,
        color="black",
        bbox=dict(boxstyle="round,pad=0.14", fc="white", ec="none", alpha=0.92),
        zorder=5,
    )


def main():
    fig, ax = plt.subplots(figsize=(16, 9.2), dpi=220)
    fig.patch.set_facecolor("white")
    ax.set_facecolor("white")
    ax.set_xlim(0.1, 29.2)
    ax.set_ylim(0.2, 15.5)
    ax.axis("off")

    pos = {
        # Левый блок: факторы
        "Фактор\nэкзамена": (2.0, 7.8),

        "Посещаемость": (6.5, 13.5),
        "Допуск к\nэкзамену": (6.5, 9.7),
        "Подготовка": (6.5, 5.9),
        "Условия\nэкзамена": (6.5, 2.1),

        "Высокая\nпосещаемость": (11.4, 14.5),
        "Низкая\nпосещаемость": (11.4, 12.6),
        "Лабораторные\nсданы": (11.4, 10.7),
        "Долги по\nлабораторным": (11.4, 8.8),
        "Хорошая\nподготовка": (11.4, 6.9),
        "Слабая\nподготовка": (11.4, 5.0),
        "Благоприятные\nусловия": (11.4, 3.1),
        "Напряжённые\nусловия": (11.4, 1.2),

        # Правый блок: оценки и свойства
        "Зачёт\nэкзамена": (18.0, 14.2),
        "Положительная\nоценка": (18.0, 10.4),
        "Неудовлетворит.\nоценка": (18.0, 3.8),
        "Пересдача": (18.0, 1.2),

        "Отлично (5)": (22.8, 13.8),
        "Хорошо (4)": (22.8, 11.4),
        "Удовл. (3)": (22.8, 9.0),
        "Экзаменац.\nоценка": (22.8, 6.5),
        "Неуд. (2)": (22.8, 3.8),

        "Повышенная\nстипендия": (27.2, 13.8),
    }

    sizes = {name: (3.15, 1.25) for name in pos}
    for name, (x, y) in pos.items():
        draw_oval(ax, x, y, name, w=3.15, h=1.25, fc="white", fontsize=9.8)

    # Иерархия факторов (AKO и IS-A)
    for cls_name in ("Посещаемость", "Допуск к\nэкзамену", "Подготовка", "Условия\nэкзамена"):
        draw_edge(ax, pos, sizes, cls_name, "Фактор\nэкзамена", "AKO")

    draw_edge(ax, pos, sizes, "Высокая\nпосещаемость", "Посещаемость", "IS-A")
    draw_edge(ax, pos, sizes, "Низкая\nпосещаемость", "Посещаемость", "IS-A")
    draw_edge(ax, pos, sizes, "Лабораторные\nсданы", "Допуск к\nэкзамену", "IS-A")
    draw_edge(ax, pos, sizes, "Долги по\nлабораторным", "Допуск к\nэкзамену", "IS-A")
    draw_edge(ax, pos, sizes, "Хорошая\nподготовка", "Подготовка", "IS-A")
    draw_edge(ax, pos, sizes, "Слабая\nподготовка", "Подготовка", "IS-A")
    draw_edge(ax, pos, sizes, "Благоприятные\nусловия", "Условия\nэкзамена", "IS-A")
    draw_edge(ax, pos, sizes, "Напряжённые\nусловия", "Условия\nэкзамена", "IS-A")

    # Влияние факторов на оценку (центральное открытое пространство)
    draw_edge(ax, pos, sizes, "Высокая\nпосещаемость", "Положительная\nоценка", "повышает", label_pos=0.40)
    draw_edge(ax, pos, sizes, "Лабораторные\nсданы", "Положительная\nоценка", "повышает", label_pos=0.58)
    draw_edge(ax, pos, sizes, "Хорошая\nподготовка", "Положительная\nоценка", "повышает", label_pos=0.38)
    draw_edge(ax, pos, sizes, "Благоприятные\nусловия", "Положительная\nоценка", "повышает", label_pos=0.62)

    draw_edge(ax, pos, sizes, "Низкая\nпосещаемость", "Положительная\nоценка", "снижает", label_pos=0.60)
    draw_edge(ax, pos, sizes, "Слабая\nподготовка", "Положительная\nоценка", "снижает", label_pos=0.38)
    draw_edge(ax, pos, sizes, "Напряжённые\nусловия", "Положительная\nоценка", "снижает", label_pos=0.45)

    draw_edge(ax, pos, sizes, "Долги по\nлабораторным", "Неуд. (2)", "приводит_к", label_pos=0.52)

    # Иерархия оценок и свойства (правая часть)
    draw_edge(ax, pos, sizes, "Положительная\nоценка", "Экзаменац.\nоценка", "AKO")
    draw_edge(ax, pos, sizes, "Неудовлетворит.\nоценка", "Экзаменац.\nоценка", "AKO")

    draw_edge(ax, pos, sizes, "Отлично (5)", "Положительная\nоценка", "IS-A")
    draw_edge(ax, pos, sizes, "Хорошо (4)", "Положительная\nоценка", "IS-A")
    draw_edge(ax, pos, sizes, "Удовл. (3)", "Положительная\nоценка", "IS-A")
    draw_edge(ax, pos, sizes, "Неуд. (2)", "Неудовлетворит.\nоценка", "IS-A")

    draw_edge(ax, pos, sizes, "Положительная\nоценка", "Зачёт\nэкзамена", "имеет_свойство")
    draw_edge(ax, pos, sizes, "Отлично (5)", "Повышенная\nстипендия", "имеет_свойство")
    draw_edge(ax, pos, sizes, "Неудовлетворит.\nоценка", "Пересдача", "имеет_свойство")

    plt.subplots_adjust(left=0.01, right=0.99, top=0.99, bottom=0.01)
    plt.savefig("semantic_network.png", dpi=220, bbox_inches="tight", pad_inches=0.08, facecolor="white")
    print("Семантическая сеть сохранена в файл semantic_network.png")


if __name__ == "__main__":
    main()