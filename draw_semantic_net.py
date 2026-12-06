"""
Скрипт визуализации семантической сети в стиле методички (рис. 1.7) и отчёта ЛР3.
Сохраняет изображение semantic_network.png.
Зависимость: pip install matplotlib
"""

import matplotlib.pyplot as plt
from matplotlib.patches import Ellipse


def draw_oval(ax, x, y, text, w=2.7, h=1.15, fc="white", fontsize=7.5):
    oval = Ellipse((x, y), width=w, height=h, facecolor=fc, edgecolor="black", linewidth=1.1, zorder=3)
    ax.add_patch(oval)
    ax.text(x, y, text, ha="center", va="center", fontsize=fontsize, color="black", zorder=4)


def draw_edge(ax, p1, p2, label, label_pos=0.5, rad=0.0):
    x1, y1 = p1
    x2, y2 = p2
    ax.annotate(
        "",
        xy=(x2, y2),
        xytext=(x1, y1),
        arrowprops=dict(
            arrowstyle="-|>",
            color="black",
            lw=0.95,
            shrinkA=18,
            shrinkB=18,
            connectionstyle=f"arc3,rad={rad}",
        ),
        zorder=2,
    )
    lx = x1 + (x2 - x1) * label_pos
    ly = y1 + (y2 - y1) * label_pos + (0.22 if rad > 0 else (-0.22 if rad < 0 else 0.0))
    ax.text(
        lx, ly, label,
        ha="center", va="center",
        fontsize=6.5,
        bbox=dict(boxstyle="round,pad=0.12", fc="white", ec="none", alpha=0.9),
        zorder=5,
    )


def main():
    fig, ax = plt.subplots(figsize=(22, 13.5), dpi=200)
    fig.patch.set_facecolor("white")
    ax.set_facecolor("white")
    ax.set_xlim(0.0, 29.0)
    ax.set_ylim(0.0, 17.5)
    ax.axis("off")

    # Координаты узлов
    pos = {
        # Таксономия (верх)
        "Экзаменационная\nоценка": (14.5, 16.3),
        "Положительная\nоценка": (9.8, 14.3),
        "Неудовл.\nоценка": (22.5, 14.3),
        "Зачёт\nэкзамена": (4.0, 14.3),
        "Пересдача\nэкзамена": (27.0, 14.3),
        "Повышенная\nстипендия": (1.8, 11.7),

        # Итоговые оценки
        "Отлично (5)": (5.5, 11.7),
        "Хорошо (4)": (11.2, 11.7),
        "Удовл. (3)": (16.5, 11.7),
        "Неуд. (2)": (22.5, 11.7),

        # Сценарии для оценки 4
        "Сцен. 4а": (8.6, 9.7),
        "Сцен. 4б": (13.6, 9.7),

        # Потенциал и условия
        "Высокий\nпотенциал": (4.5, 7.8),
        "Средний\nпотенциал": (11.2, 7.8),
        "Низкий\nпотенциал": (17.5, 7.8),
        "Благоприятные\nусловия": (22.8, 7.8),
        "Напряжённые\nусловия": (26.6, 7.8),

        # Сценарии для потенциала
        "Сцен. Ср1": (8.2, 6.2),
        "Сцен. Ср2": (11.6, 6.2),
        "Сцен. Низ": (15.0, 6.2),

        # База и подготовка
        "Сильная\nбаза": (3.2, 4.7),
        "Средняя\nбаза": (7.8, 4.7),
        "Слабая\nбаза": (17.5, 4.7),
        "Достат.\nподгот.": (10.5, 4.2),
        "Недостат.\nподгот.": (14.0, 4.2),

        # Первичные состояния
        "Высокая\nпосещ.": (1.8, 2.7),
        "Низкая\nпосещ.": (5.0, 2.7),
        "Полный\nдопуск": (8.2, 2.7),
        "Неполный\nдопуск": (17.5, 2.7),

        # Входные наблюдения
        "Посещ.\n>= 75%": (1.8, 0.9),
        "Посещ.\n< 75%": (5.0, 0.9),
        "Лаб.\n>= 5": (8.2, 0.9),
        "Лаб.\n< 5": (17.5, 0.9),
        "Подгот.\n>= 12 ч": (10.5, 1.5),
        "Подгот.\n< 12 ч": (14.0, 1.5),
        "Препод.\nмягкий": (21.2, 3.8),
        "Аудит.\nтихо": (24.0, 3.8),
        "Препод.\nстрогий": (26.0, 3.8),
        "Аудит.\nшумно": (28.0, 3.8),
    }

    small_nodes = {"Сцен. 4а", "Сцен. 4б", "Сцен. Ср1", "Сцен. Ср2", "Сцен. Низ"}
    for name, (x, y) in pos.items():
        if name in small_nodes:
            draw_oval(ax, x, y, name, w=1.9, h=0.85, fc="#F7FAFC", fontsize=6.8)
        else:
            draw_oval(ax, x, y, name, w=2.55, h=1.08, fc="white", fontsize=7.4)

    # Таксономия и свойства
    draw_edge(ax, pos["Положительная\nоценка"], pos["Экзаменационная\nоценка"], "AKO")
    draw_edge(ax, pos["Неудовл.\nоценка"], pos["Экзаменационная\nоценка"], "AKO")
    draw_edge(ax, pos["Положительная\nоценка"], pos["Зачёт\nэкзамена"], "HAS-PROPERTY")
    draw_edge(ax, pos["Неудовл.\nоценка"], pos["Пересдача\nэкзамена"], "HAS-PROPERTY")
    draw_edge(ax, pos["Отлично (5)"], pos["Повышенная\nстипендия"], "HAS-PROPERTY")

    for g in ("Отлично (5)", "Хорошо (4)", "Удовл. (3)"):
        draw_edge(ax, pos[g], pos["Положительная\nоценка"], "IS-A")
    draw_edge(ax, pos["Неуд. (2)"], pos["Неудовл.\nоценка"], "IS-A")

    # Входы -> первичные состояния
    draw_edge(ax, pos["Посещ.\n>= 75%"], pos["Высокая\nпосещ."], "CAUSES")
    draw_edge(ax, pos["Посещ.\n< 75%"], pos["Низкая\nпосещ."], "CAUSES")
    draw_edge(ax, pos["Лаб.\n>= 5"], pos["Полный\nдопуск"], "CAUSES")
    draw_edge(ax, pos["Лаб.\n< 5"], pos["Неполный\nдопуск"], "CAUSES")
    draw_edge(ax, pos["Подгот.\n>= 12 ч"], pos["Достат.\nподгот."], "CAUSES")
    draw_edge(ax, pos["Подгот.\n< 12 ч"], pos["Недостат.\nподгот."], "CAUSES")

    # Условия
    draw_edge(ax, pos["Благоприятные\nусловия"], pos["Препод.\nмягкий"], "REQUIRES")
    draw_edge(ax, pos["Благоприятные\nусловия"], pos["Аудит.\nтихо"], "REQUIRES")
    draw_edge(ax, pos["Препод.\nстрогий"], pos["Напряжённые\nусловия"], "CAUSES")
    draw_edge(ax, pos["Аудит.\nшумно"], pos["Напряжённые\nусловия"], "CAUSES")

    # База
    draw_edge(ax, pos["Сильная\nбаза"], pos["Высокая\nпосещ."], "REQUIRES")
    draw_edge(ax, pos["Сильная\nбаза"], pos["Полный\nдопуск"], "REQUIRES")
    draw_edge(ax, pos["Средняя\nбаза"], pos["Низкая\nпосещ."], "REQUIRES")
    draw_edge(ax, pos["Средняя\nбаза"], pos["Полный\nдопуск"], "REQUIRES")
    draw_edge(ax, pos["Неполный\nдопуск"], pos["Слабая\nбаза"], "CAUSES")

    # Потенциал
    draw_edge(ax, pos["Высокий\nпотенциал"], pos["Сильная\nбаза"], "REQUIRES")
    draw_edge(ax, pos["Высокий\nпотенциал"], pos["Достат.\nподгот."], "REQUIRES")

    draw_edge(ax, pos["Сцен. Ср1"], pos["Сильная\nбаза"], "REQUIRES")
    draw_edge(ax, pos["Сцен. Ср1"], pos["Недостат.\nподгот."], "REQUIRES")
    draw_edge(ax, pos["Сцен. Ср1"], pos["Средний\nпотенциал"], "CAUSES")

    draw_edge(ax, pos["Сцен. Ср2"], pos["Средняя\nбаза"], "REQUIRES")
    draw_edge(ax, pos["Сцен. Ср2"], pos["Достат.\nподгот."], "REQUIRES")
    draw_edge(ax, pos["Сцен. Ср2"], pos["Средний\nпотенциал"], "CAUSES")

    draw_edge(ax, pos["Сцен. Низ"], pos["Средняя\nбаза"], "REQUIRES")
    draw_edge(ax, pos["Сцен. Низ"], pos["Недостат.\nподгот."], "REQUIRES")
    draw_edge(ax, pos["Сцен. Низ"], pos["Низкий\nпотенциал"], "CAUSES")
    draw_edge(ax, pos["Слабая\nбаза"], pos["Низкий\nпотенциал"], "CAUSES")

    # Оценки
    draw_edge(ax, pos["Отлично (5)"], pos["Высокий\nпотенциал"], "REQUIRES")
    draw_edge(ax, pos["Отлично (5)"], pos["Благоприятные\nусловия"], "REQUIRES", label_pos=0.35)

    draw_edge(ax, pos["Сцен. 4а"], pos["Высокий\nпотенциал"], "REQUIRES")
    draw_edge(ax, pos["Сцен. 4а"], pos["Напряжённые\nусловия"], "REQUIRES", label_pos=0.25)
    draw_edge(ax, pos["Сцен. 4а"], pos["Хорошо (4)"], "CAUSES")

    draw_edge(ax, pos["Сцен. 4б"], pos["Средний\nпотенциал"], "REQUIRES")
    draw_edge(ax, pos["Сцен. 4б"], pos["Благоприятные\nусловия"], "REQUIRES", label_pos=0.35)
    draw_edge(ax, pos["Сцен. 4б"], pos["Хорошо (4)"], "CAUSES")

    draw_edge(ax, pos["Удовл. (3)"], pos["Средний\nпотенциал"], "REQUIRES")
    draw_edge(ax, pos["Удовл. (3)"], pos["Напряжённые\nусловия"], "REQUIRES", label_pos=0.35)

    draw_edge(ax, pos["Низкий\nпотенциал"], pos["Неуд. (2)"], "CAUSES")

    plt.tight_layout()
    plt.savefig("semantic_network.png", dpi=200, bbox_inches="tight", facecolor="white")
    print("Семантическая сеть сохранена в файл semantic_network.png")


if __name__ == "__main__":
    main()