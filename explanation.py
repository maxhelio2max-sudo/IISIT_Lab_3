"""
Компонента объяснения для семантической ЭС.
Модернизирована под путь активации узлов семантической сети, но по-прежнему
получает всю информацию исключительно из рабочей памяти (WorkingMemory).
"""

from typing import Dict
from working_memory import WorkingMemory


FACT_NAMES_RU: Dict[str, str] = {
    "required_labs": "Требуется лабораторных работ",
    "attendance_threshold": "Порог посещаемости (%)",
    "min_prep_hours": "Минимум часов подготовки",
    "attendance_percent": "Посещаемость (%)",
    "labs_completed": "Сдано лабораторных",
    "prep_hours": "Часов подготовки",
    "teacher_strictness": "Строгость преподавателя",
    "auditorium_noise": "Обстановка в аудитории",
}


class ExplanationModule:
    """Формирует итоговое заключение и трассу активации узлов сети."""

    def __init__(self, working_memory: WorkingMemory) -> None:
        self.wm = working_memory

    def build_summary(self) -> str:
        """Формирует итоговый прогноз по данным из рабочей памяти."""
        base = self.wm.get_fact("study_base", "не определена")
        potential = self.wm.get_fact("answer_potential", "не определён")
        conditions = self.wm.get_fact("exam_conditions", "не определены")
        grade = self.wm.get_fact("grade_label", "не определена")
        props = self.wm.get_fact("grade_properties", "нет")

        lines = [
            "================================================",
            "РЕЗУЛЬТАТ ПРОГНОЗА (СЕМАНТИЧЕСКАЯ СЕТЬ):",
            f"  Учебная база:          {base}",
            f"  Потенциал ответа:      {potential}",
            f"  Условия экзамена:      {conditions}",
            f"  Ожидаемая оценка:      {grade}",
            f"  Свойства (по IS-A/AKO): {props}",
            "================================================",
        ]
        return "\n".join(lines)

    def build_explanation(self) -> str:
        """Формирует пошаговое объяснение активации узлов графа."""
        trace = self.wm.get_trace_log()
        inputs = self.wm.get_fact("activated_inputs", "")

        lines = ["=== Объяснение логического вывода (Семантическая сеть) ==="]
        lines.append("Исходные данные в РП:")
        for k, v in self.wm.get_user_facts().items():
            label = FACT_NAMES_RU.get(k, k)
            lines.append(f"  * {label}: {v}")

        lines.append(f"\nАктивированы стартовые узлы: {inputs}\n")
        lines.append("Последовательность активации узлов графа:")
        for step in trace:
            causes = ", ".join(step.matched_facts.keys())
            target = step.added_facts.get("активирован_узел", "")
            lines.append(f"{step.step_number}. Узел '{target}' активирован (основание: {causes})")

        return "\n".join(lines)