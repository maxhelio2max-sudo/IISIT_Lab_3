"""
Компонента объяснения для семантической ЭС.
Получает всю информацию исключительно из рабочей памяти (WorkingMemory).
"""

from typing import Dict
from working_memory import WorkingMemory


FACT_NAMES_RU: Dict[str, str] = {
    "attendance_percent": "Посещаемость (%)",
    "labs_completed": "Сдано лабораторных",
    "prep_hours": "Часов подготовки",
    "teacher_strictness": "Строгость преподавателя",
    "auditorium_noise": "Обстановка в аудитории",
}


class ExplanationModule:
    """Формирует итоговый прогноз и объяснение по шагам обхода сети."""

    def __init__(self, working_memory: WorkingMemory) -> None:
        self.wm = working_memory

    def build_summary(self) -> str:
        """Формирует итоговую сводку на основе данных из РП."""
        factors = self.wm.get_fact("active_factors", "нет")
        grade = self.wm.get_fact("grade_label", "не определена")
        reason = self.wm.get_fact("grade_reason", "")
        props = self.wm.get_fact("grade_properties", "нет")

        lines = [
            "======================================================",
            "РЕЗУЛЬТАТ ПРОГНОЗА (СЕМАНТИЧЕСКАЯ СЕТЬ):",
            f"  Активные факторы:     {factors}",
            f"  Обоснование:          {reason}",
            f"  Ожидаемая оценка:     {grade}",
            f"  Свойства (IS-A/AKO):  {props}",
            "======================================================",
        ]
        return "\n".join(lines)

    def build_explanation(self) -> str:
        """Формирует пошаговое объяснение хода рассуждений из журнала РП."""
        trace = self.wm.get_trace_log()
        lines = ["=== Объяснение логического вывода ==="]
        lines.append("Исходные данные от пользователя:")
        for k, v in self.wm.get_user_facts().items():
            lines.append(f"  * {FACT_NAMES_RU.get(k, k)}: {v}")

        lines.append("\nПройденные связи семантической сети:")
        for step in trace:
            src = ", ".join(step.matched_facts.keys())
            dst = ", ".join(f"{k} -> {v}" for k, v in step.added_facts.items())
            lines.append(f"  {step.step_number}. [{src}] ({step.rule_name}): {dst}")

        return "\n".join(lines)