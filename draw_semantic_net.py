"""
Визуализация семантической сети с именованными связями
для всех 4 оценок: Отлично (5), Хорошо (4), Удовлетворительно (3), Неудовлетворительно (2).
Сохраняет файл semantic_network.png.
"""

import math
import matplotlib.pyplot as plt
from matplotlib.patches import Ellipse


def draw_oval(ax, x, y, text, w=3.3, h=1.25, fc="white", fontsize=9.8):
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


def draw_edge(ax, pos, sizes, src, dst, label, label_pos=0.5, linestyle="-", color="black", lw=1.1):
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
            color=color,
            lw=lw,
            linestyle=linestyle,
            shrinkA=0,
            shrinkB=1,
            mutation_scale=13,
        ),
        zorder=2,
    )

    lx = sx + (ex - sx) * label_pos
    ly = sy + (ey - sy) * label_pos
    ax.text(
        lx, ly, label,
        ha="center", va="center",
        fontsize=8.0,
        color=color,
        bbox=dict(boxstyle="round,pad=0.14", fc="white", ec="none", alpha=0.92),
        zorder=5,
    )


def main():
    fig, ax = plt.subplots(figsize=(17.0, 10.5), dpi=220)
    fig.patch.set_facecolor("white")
    ax.set_facecolor("white")
    ax.set_xlim(1.0, 28.2)
    ax.set_ylim(0.0, 16.2)
    ax.axis("off")

    pos = {
        # Левый столбец: 4 положительных фактора (верх) и 4 отрицательных (низ)
        "Высокая\nпосещаемость": (3.5, 15.0),
        "Лабораторные\nсданы": (3.5, 13.0),
        "Хорошая\nподготовка": (3.5, 11.0),
        "Благоприятные\nусловия": (3.5, 9.0),

        "Низкая\nпосещаемость": (3.5, 6.7),
        "Слабая\nподготовка": (3.5, 4.7),
        "Напряжённые\nусловия": (3.5, 2.7),
        "Долги по\nлабораторным": (3.5, 0.8),

        # Центр: все 4 оценки
        "Отлично (5)": (14.2, 14.8),
        "Хорошо (4)": (16.8, 11.6),
        "Удовл. (3)": (16.8, 6.6),
        "Неуд. (2)": (14.2, 1.4),

        # Правый блок: классы оценок и свойства
        "Повышенная\nстипендия": (22.2, 14.8),
        "Зачёт\nэкзамена": (26.0, 12.6),
        "Положительная\nоценка": (22.2, 10.2),
        "Экзаменац.\nоценка": (25.8, 6.8),
        "Неудовлетворит.\nоценка": (22.2, 3.4),
        "Пересдача": (25.8, 1.4),
    }

    sizes = {name: (3.3, 1.25) for name in pos}
    for name, (x, y) in pos.items():
        draw_oval(ax, x, y, name, w=3.3, h=1.25, fc="white", fontsize=9.8)

    # 1. Отлично (5)
    draw_edge(ax, pos, sizes, "Отлично (5)", "Высокая\nпосещаемость", "требует посещаемость", label_pos=0.46, color="#1A365D", lw=1.3)
    draw_edge(ax, pos, sizes, "Отлично (5)", "Лабораторные\nсданы", "требует лабораторные", label_pos=0.42, color="#1A365D", lw=1.3)
    draw_edge(ax, pos, sizes, "Отлично (5)", "Хорошая\nподготовка", "требует подготовку", label_pos=0.35, color="#1A365D", lw=1.3)
    draw_edge(ax, pos, sizes, "Отлично (5)", "Благоприятные\nусловия", "требует условия", label_pos=0.25, color="#1A365D", lw=1.3)

    # 2. Хорошо (4)
    draw_edge(ax, pos, sizes, "Хорошо (4)", "Лабораторные\nсданы", "требует лабораторные", label_pos=0.24, color="#2B6CB0", lw=1.3)
    draw_edge(ax, pos, sizes, "Хорошо (4)", "Высокая\nпосещаемость", "желательно посещаемость", label_pos=0.28, linestyle="--", color="#2B6CB0")
    draw_edge(ax, pos, sizes, "Хорошо (4)", "Хорошая\nподготовка", "желательно подготовку", label_pos=0.30, linestyle="--", color="#2B6CB0")
    draw_edge(ax, pos, sizes, "Хорошо (4)", "Благоприятные\nусловия", "желательно условия", label_pos=0.24, linestyle="--", color="#2B6CB0")

    # 3. Удовлетворительно (3)
    draw_edge(ax, pos, sizes, "Удовлетворительно (3)" if False else "Удовл. (3)", "Лабораторные\nсданы", "требует лабораторные", label_pos=0.26, color="#975A16", lw=1.3)
    draw_edge(ax, pos, sizes, "Удовл. (3)", "Низкая\nпосещаемость", "допускает посещаемость", label_pos=0.30, linestyle="--", color="#975A16")
    draw_edge(ax, pos, sizes, "Удовл. (3)", "Слабая\nподготовка", "допускает подготовку", label_pos=0.34, linestyle="--", color="#975A16")
    draw_edge(ax, pos, sizes, "Удовл. (3)", "Напряжённые\nусловия", "допускает условия", label_pos=0.26, linestyle="--", color="#975A16")

    # 4. Неудовлетворительно (2)
    draw_edge(ax, pos, sizes, "Неуд. (2)", "Долги по\nлабораторным", "причина лабораторные", label_pos=0.48, color="#9B2C2C", lw=1.3)
    draw_edge(ax, pos, sizes, "Неуд. (2)", "Низкая\nпосещаемость", "в сумме посещаемость", label_pos=0.26, linestyle="--", color="#9B2C2C")
    draw_edge(ax, pos, sizes, "Неуд. (2)", "Слабая\nподготовка", "в сумме подготовка", label_pos=0.38, linestyle="--", color="#9B2C2C")
    draw_edge(ax, pos, sizes, "Неуд. (2)", "Напряжённые\nусловия", "в сумме условия", label_pos=0.56, linestyle="--", color="#9B2C2C")

    # Иерархия оценок (IS-A, AKO) и свойства
    draw_edge(ax, pos, sizes, "Отлично (5)", "Положительная\nоценка", "IS-A")
    draw_edge(ax, pos, sizes, "Хорошо (4)", "Положительная\nоценка", "IS-A")
    draw_edge(ax, pos, sizes, "Удовл. (3)", "Положительная\nоценка", "IS-A")

    draw_edge(ax, pos, sizes, "Неуд. (2)", "Неудовлетворит.\nоценка", "IS-A")
    draw_edge(ax, pos, sizes, "Положительная\nоценка", "Экзаменац.\nоценка", "AKO")
    draw_edge(ax, pos, sizes, "Неудовлетворит.\nоценка", "Экзаменац.\nоценка", "AKO")

    draw_edge(ax, pos, sizes, "Положительная\nоценка", "Зачёт\nэкзамена", "имеет_свойство")
    draw_edge(ax, pos, sizes, "Отлично (5)", "Повышенная\nстипендия", "имеет_свойство")
    draw_edge(ax, pos, sizes, "Неудовлетворит.\nоценка", "Пересдача", "имеет_свойство")

    plt.subplots_adjust(left=0.01, right=0.99, top=0.99, bottom=0.01)
    plt.savefig("semantic_network.png", dpi=220, bbox_inches="tight", pad_inches=0.08, facecolor="white")
    print("Семантическая сеть сохранена в файл semantic_network.png")


if __name__ == "__main__":
    main()