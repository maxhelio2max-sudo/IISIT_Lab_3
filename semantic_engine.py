"""
Машина логического вывода (МЛВ) на семантической сети.
Выполняет вывод оценки напрямую по именным связям оценок:
'Отлично (5)', 'Хорошо (4)', 'Удовлетворительно (3)' и 'Неудовлетворительно (2)'.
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
        att = self.wm.get_fact("attendance_percent")
        att_thr = self.wm.get_fact("attendance_threshold", 75)

        labs = self.wm.get_fact("labs_completed")
        req_labs = self.wm.get_fact("required_labs", 5)

        prep = self.wm.get_fact("prep_hours")
        min_prep = self.wm.get_fact("min_prep_hours", 12)

        teacher = self.wm.get_fact("teacher_strictness")
        noise = self.wm.get_fact("auditorium_noise")

        return [
            "Высокая посещаемость" if att >= att_thr else "Низкая посещаемость",
            "Лабораторные сданы" if labs >= req_labs else "Долги по лабораторным",
            "Хорошая подготовка" if prep >= min_prep else "Слабая подготовка",
            "Благоприятные условия"
            if (teacher == "мягкий" and noise == "тихо")
            else "Напряжённые условия",
        ]

    def run(self) -> None:
        active_factors = self._map_facts_to_nodes()
        active_set = set(active_factors)
        self.wm.set_fact("active_factors", ", ".join(active_factors), source="derived")

        # Получаем условия для каждой оценки напрямую из графа
        req_5, _ = self.network.query_requirements("Отлично (5)")
        req_4, des_4 = self.network.query_requirements("Хорошо (4)")
        req_3, allow_3 = self.network.query_requirements("Удовлетворительно (3)")
        crit_2, sum_2 = self.network.query_requirements("Неудовлетворительно (2)")

        step = 0

        # 1. Проверка критической причины для 'Неудовлетворительно (2)'
        crit_hits = [(rel, tgt) for rel, tgt in crit_2 if tgt in active_set]
        if crit_hits:
            final_grade = "Неудовлетворительно (2)"
            reason = f"Сработала критическая связь '{crit_hits[0][0]} -> {crit_hits[0][1]}'"
            matched_edges = crit_hits

        # 2. Проверка всех требований для 'Отлично (5)'
        elif req_5 and all(tgt in active_set for _, tgt in req_5):
            final_grade = "Отлично (5)"
            reason = "Выполнены все 4 обязательные связи 'требует ...' для 'Отлично (5)'"
            matched_edges = req_5

        # 3. Проверка для 'Хорошо (4)': обязательные + минимум 2 из 3 желательных
        elif (
            req_4
            and all(tgt in active_set for _, tgt in req_4)
            and sum(tgt in active_set for _, tgt in des_4) >= 2
        ):
            final_grade = "Хорошо (4)"
            reason = "Выполнено 'требует лабораторные' и минимум 2 из 3 'желательно ...' для 'Хорошо (4)'"
            matched_edges = req_4 + [(rel, tgt) for rel, tgt in des_4 if tgt in active_set]

        # 4. Проверка для 'Удовлетворительно (3)': лабораторные сданы + не все 3 фактора провалены
        elif (
            req_3
            and all(tgt in active_set for _, tgt in req_3)
            and sum(tgt in active_set for _, tgt in allow_3) <= 2
        ):
            final_grade = "Удовлетворительно (3)"
            reason = "Лабораторные сданы; допущены отдельные слабые факторы (связи 'допускает ...')"
            matched_edges = req_3 + [(rel, tgt) for rel, tgt in allow_3 if tgt in active_set]

        # 5. Иначе совокупный провал по всем 3 факторам -> 'Неудовлетворительно (2)'
        else:
            final_grade = "Неудовлетворительно (2)"
            reason = "Совокупность всех 3 отрицательных факторов (связи 'в сумме ...')"
            matched_edges = [(rel, tgt) for rel, tgt in sum_2 if tgt in active_set]

        # Фиксируем пройденные связи в рабочей памяти для компоненты объяснения
        for rel_type, target in matched_edges:
            step += 1
            self.wm.record_step(
                rule_id=step,
                rule_name=f"Связь '{rel_type}'",
                strategy_name="Семантический вывод",
                matched_facts={final_grade: "кандидат"},
                added_facts={rel_type: target},
            )

        self.wm.set_fact("grade_label", final_grade, source="derived")
        self.wm.set_fact("grade_reason", reason, source="derived")

        props = self.network.get_inherited_properties(final_grade)
        props_text = ", ".join(f"{prop} (от '{owner}')" for prop, owner in props)
        self.wm.set_fact("grade_properties", props_text if props_text else "нет", source="derived")

        step += 1
        self.wm.record_step(
            rule_id=step,
            rule_name="Итоговый вывод и наследование свойств",
            strategy_name="Семантический вывод",
            matched_facts={"основание": reason},
            added_facts={"итоговая_оценка": final_grade},
        )