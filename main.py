"""
Диалоговый интерфейс пользователя для ЭС на основе семантической сети.
Поддерживает:
  1) Прогнозирование оценки студента (прямой вывод по сети);
  2) 4 типа запросов к базе знаний (IS-A/AKO, свойства, подтипы, путь в графе).
"""

from explanation import ExplanationModule
from knowledge_base import DEFAULT_THRESHOLDS, build_exam_network
from semantic_engine import SemanticInferenceEngine
from semantic_network import SemanticNetwork
from working_memory import WorkingMemory


def ask_int(prompt: str, min_val: int, max_val: int) -> int:
    while True:
        raw = input(f"{prompt} [{min_val}..{max_val}]: ").strip()
        try:
            value = int(raw)
            if min_val <= value <= max_val:
                return value
            print(f"  Ошибка: введите число от {min_val} до {max_val}.")
        except ValueError:
            print("  Ошибка: введите целое число.")


def ask_choice(prompt: str, options: tuple[str, ...]) -> str:
    opts_text = " / ".join(options)
    while True:
        answer = input(f"{prompt} ({opts_text}): ").strip().lower()
        if answer in options:
            return answer
        print(f"  Ошибка: выберите из вариантов: {opts_text}.")


def run_prediction(network: SemanticNetwork) -> None:
    """Режим прогнозирования экзаменационной оценки."""
    wm = WorkingMemory()
    for key, val in DEFAULT_THRESHOLDS.items():
        wm.set_fact(key, val, source="initial")

    print("\n--- Ввод данных студента и условий экзамена ---")
    att = ask_int("Процент посещаемости занятий", 0, 100)
    labs = ask_int("Количество сданных лабораторных работ", 0, 5)
    prep = ask_int("Часов подготовки к экзамену", 0, 100)
    teacher = ask_choice("Строгость преподавателя", ("мягкий", "строгий"))
    noise = ask_choice("Обстановка в аудитории", ("тихо", "шумно"))

    wm.set_fact("attendance_percent", att, source="user")
    wm.set_fact("labs_completed", labs, source="user")
    wm.set_fact("prep_hours", prep, source="user")
    wm.set_fact("teacher_strictness", teacher, source="user")
    wm.set_fact("auditorium_noise", noise, source="user")

    engine = SemanticInferenceEngine(network=network, wm=wm)
    engine.run()

    explainer = ExplanationModule(working_memory=wm)
    print()
    print(explainer.build_summary())
    print()
    print(explainer.build_explanation())


def handle_queries(network: SemanticNetwork, mode: str) -> None:
    """Обработка 4 типов запросов к семантической БЗ."""
    if mode == "2":
        entity = input("Введите проверяемый узел (например, Отлично (5)): ").strip()
        target = input("Введите целевой класс (например, Экзаменационная оценка): ").strip()
        ok, path = network.query_is_a(entity, target)
        if ok:
            print("Ответ: ДА.", " ".join(path))
        else:
            print(f"Ответ: НЕТ (узел '{entity}' не относится к классу '{target}').")

    elif mode == "3":
        entity = input("Введите узел (например, Хорошо (4) или Сильная база): ").strip()
        prop = input("Введите свойство/требование (например, Зачёт экзамена): ").strip()
        ok, reason = network.query_has_property(entity, prop)
        if ok:
            print(f"Ответ: ДА. ({reason})")
        else:
            print(f"Ответ: НЕТ (у '{entity}' не найдено свойство '{prop}').")

    elif mode == "4":
        target = input("Введите класс (например, Положительная оценка): ").strip()
        subtypes = network.query_subtypes(target)
        if subtypes:
            print(f"Типы / экземпляры '{target}': {', '.join(subtypes)}")
        else:
            print(f"У узла '{target}' не найдено подтипов (или узел отсутствует в БЗ).")

    elif mode == "5":
        start = input("Начальный узел: ").strip()
        end = input("Конечный узел: ").strip()
        path = network.query_find_path(start, end)
        if path:
            print("Найден путь:", " ".join(path))
        else:
            print("Путь между указанными узлами не найден.")

    elif mode == "6":
        print("\nВсе узлы семантической сети:")
        for i, name in enumerate(network.nodes.keys(), start=1):
            print(f"  {i}. {name}")


def main() -> None:
    network = build_exam_network()
    print("============================================================")
    print("  ЭС «ПРОГНОЗ ОЦЕНКИ НА ЭКЗАМЕНЕ» (СЕМАНТИЧЕСКАЯ СЕТЬ)")
    print(f"  Загружено узлов: {len(network.nodes)}, связей: {len(network.relations)}")
    print("============================================================")

    while True:
        print("\nВыберите режим работы:")
        print("  1 - Прогноз оценки студента (логический вывод по сети)")
        print("  2 - Запрос 1: Является ли X чем-то (IS-A / AKO)?")
        print("  3 - Запрос 2: Имеет ли X свойство / требование Y?")
        print("  4 - Запрос 3: Какие есть типы / экземпляры у класса X?")
        print("  5 - Запрос 4: Найти цепочку связей между X и Y")
        print("  6 - Показать все узлы сети")
        print("  0 - Выход")

        choice = ask_choice("Ваш выбор", ("0", "1", "2", "3", "4", "5", "6"))
        if choice == "0":
            print("Работа завершена.")
            break
        if choice == "1":
            run_prediction(network)
        else:
            handle_queries(network, choice)


if __name__ == "__main__":
    main()