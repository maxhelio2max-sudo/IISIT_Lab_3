"""
Диалоговый интерфейс пользователя для ЭС на основе семантической сети.
Поддерживает прогноз оценки и ответы на вопросы по объектам и связям сети.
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
    if mode == "2":
        entity = input("Проверяемый узел (например, Отлично (5)): ").strip()
        target = input("Целевой класс (например, Экзаменационная оценка): ").strip()
        ok, path = network.query_is_a(entity, target)
        if ok:
            print("Ответ: ДА.", " ".join(path))
        else:
            print(f"Ответ: НЕТ ('{entity}' не относится к классу '{target}').")

    elif mode == "3":
        entity = input("Узел (например, Хорошо (4)): ").strip()
        prop = input("Свойство (например, Зачёт экзамена): ").strip()
        ok, reason = network.query_has_property(entity, prop)
        if ok:
            print(f"Ответ: ДА. ({reason})")
        else:
            print(f"Ответ: НЕТ (у '{entity}' нет свойства '{prop}').")

    elif mode == "4":
        target = input("Класс (например, Положительная оценка): ").strip()
        subtypes = network.query_subtypes(target)
        if subtypes:
            print(f"Подтипы / экземпляры '{target}': {', '.join(subtypes)}")
        else:
            print(f"У узла '{target}' не найдено подтипов.")


    elif mode == "5":
        grade = input(
            "Оценка (например, Отлично (5), Хорошо (4), Удовлетворительно (3), Неудовлетворительно (2)): ").strip()
        primary, secondary = network.query_requirements(grade)
        if not primary and not secondary:
            print(f"Для '{grade}' не заданы связи условий.")
        else:
            for rel_type, target in primary:
                print(f"  [{rel_type}] -> {target}")
            for rel_type, target in secondary:
                print(f"  [{rel_type}] -> {target}")


    elif mode == "6":
        entity = input("Узел (например, Отлично (5)): ").strip()
        rel_q = input("Связь или слово (например, требует посещаемость или посещаемость): ").strip()
        matches = network.query_by_relation(entity, rel_q)
        if matches:
            for rel_type, target in matches:
                print(f"  {entity} --[{rel_type}]--> {target}")
        else:
            print("Подходящих связей не найдено.")

    elif mode == "7":
        start = input("Начальный узел: ").strip()
        end = input("Конечный узел: ").strip()
        path = network.query_find_path(start, end)
        if path:
            print("Найден путь:", " ".join(path))
        else:
            print("Путь между указанными узлами не найден.")

    elif mode == "8":
        print("\nВсе узлы семантической сети:")
        for i, (name, node) in enumerate(network.nodes.items(), start=1):
            print(f"  {i}. {name} ({node.node_type})")


def main() -> None:
    network = build_exam_network()
    print("============================================================")
    print("  ЭС «ПРОГНОЗ ОЦЕНКИ НА ЭКЗАМЕНЕ» (СЕМАНТИЧЕСКАЯ СЕТЬ)")
    print(f"  Узлов: {len(network.nodes)}, связей: {len(network.relations)}")
    print("============================================================")

    while True:
        print("\nВыберите режим работы:")
        print("  1 - Прогноз оценки студента")
        print("  2 - Запрос 1: Является ли X чем-то (IS-A / AKO)?")
        print("  3 - Запрос 2: Имеет ли X свойство Y?")
        print("  4 - Запрос 3: Какие есть типы / элементы у класса X?")
        print("  5 - Запрос 4: Что нужно / характерно для оценки (5 / 4 / 3 / 2)?")
        print("  6 - Запрос 5: Ответ по конкретной связи (например, 'требует посещаемость')")
        print("  7 - Запрос 6: Найти цепочку связей между X и Y")
        print("  8 - Показать все узлы сети")
        print("  0 - Выход")

        choice = ask_choice("Ваш выбор", ("0", "1", "2", "3", "4", "5", "6", "7", "8"))
        if choice == "0":
            print("Работа завершена.")
            break
        if choice == "1":
            run_prediction(network)
        else:
            handle_queries(network, choice)


if __name__ == "__main__":
    main()