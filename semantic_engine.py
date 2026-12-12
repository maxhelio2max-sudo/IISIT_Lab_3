"""
Машина логического вывода (МЛВ) на семантической сети.
Сопоставляет факты из рабочей памяти с узлами факторов, анализирует связи
'приводит_к', 'повышает' и 'снижает', выбирает оценку и её унаследованные
свойства по IS-A / AKO, сохраняя результат и шаги вывода в WorkingMemory.
"""

from typing import List

from semantic_network import SemanticNetwork
from working_memory import WorkingMemory


class SemanticInferenceEngine:
    """Механизм логического вывода по семантической сети."""

    def __init__(self, network: SemanticNetwork, wm: WorkingMemory) -> None:
        self.network = network
        self.wm = wm

    def _map_facts_to_nodes(self) -> List[str]:
        """Преобразует входные параметры из РП в активные узлы-признаки сети."""
        att = self.wm.get_fact("attendance_percent")
        att_thr = self.wm.get_fact("attendance_threshold", 75)

        labs = self.wm.get_fact("labs_completed")
        req_labs = self.wm.get_fact("required_labs", 5)

        prep = self.wm.get_fact("prep_hours")
        min_prep = self.wm.get_fact("min_prep_hours", 12)

        teacher = self.wm.get_fact("teacher_strictness")
        noise = self.wm.get_fact("auditorium_noise")

        active = [
            "Высокая посещаемость" if att >= att_thr else "Низкая посещаемость",
            "Лабораторные сданы" if labs >= req_labs else "Долги по лабораторным",
            "Хорошая подготовка" if prep >= min_prep else "Слабая подготовка",
            "Благоприятные условия"
            if (teacher == "мягкий" and noise == "тихо")
            else "Напряжённые условия",
        ]
        return active

    def run(self) -> None:
        """Выполняет логический вывод по связям семантической сети."""
        active_factors = self._map_facts_to_nodes()
        self.wm.set_fact("active_factors", ", ".join(active_factors), source="derived")

        step = 0
        direct_grades: List[str] = []
        positive_factors: List[str] = []
        negative_factors: List[str] = []

        # 1. Анализ исходящих связей влияния от активных факторов
        for factor in active_factors:
            for rel in self.network.get_outgoing(factor, ("приводит_к", "повышает", "снижает")):
                step += 1
                if rel.relation_type == "приводит_к":
                    direct_grades.append(rel.target)
                elif rel.relation_type == "повышает":
                    positive_factors.append(factor)
                elif rel.relation_type == "снижает":
                    negative_factors.append(factor)

                self.wm.record_step(
                    rule_id=step,
                    rule_name=f"Связь '{rel.relation_type}'",
                    strategy_name="Семантический вывод",
                    matched_facts={factor: "активен"},
                    added_facts={rel.relation_type: rel.target},
                )

        # 2. Определение итоговой оценки
        if direct_grades:
            final_grade = direct_grades[0]
            reason = "Есть блокирующий фактор (долги по лабораторным работам)"
        else:
            pos_count = len(positive_factors)
            if pos_count >= 4:
                final_grade = "Отлично (5)"
            elif pos_count == 3:
                final_grade = "Хорошо (4)"
            elif pos_count == 2:
                final_grade = "Удовлетворительно (3)"
            else:
                final_grade = "Неудовлетворительно (2)"
            reason = (
                f"Повышающих факторов: {len(positive_factors)}, "
                f"снижающих факторов: {len(negative_factors)}"
            )

        self.wm.set_fact("grade_label", final_grade, source="derived")
        self.wm.set_fact("grade_reason", reason, source="derived")

        # 3. Получение прямых и унаследованных свойств оценки (по IS-A / AKO)
        props = self.network.get_inherited_properties(final_grade)
        props_text = ", ".join(f"{prop} (от '{owner}')" for prop, owner in props)
        self.wm.set_fact("grade_properties", props_text if props_text else "нет", source="derived")

        step += 1
        self.wm.record_step(
            rule_id=step,
            rule_name="Выбор итоговой оценки и наследование свойств",
            strategy_name="Семантический вывод",
            matched_facts={"основание": reason},
            added_facts={"итоговая_оценка": final_grade},
        )