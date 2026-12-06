"""
Машина логического вывода (МЛВ) на основе семантической сети.
Преобразует факты из рабочей памяти в активные узлы сети и распространяет
активацию по связям CAUSES (логическое ИЛИ) и REQUIRES (логическое И).
"""

from typing import Dict, List, Set

from semantic_network import SemanticNetwork
from working_memory import WorkingMemory


GRADE_NODES = (
    "Отлично (5)",
    "Хорошо (4)",
    "Удовлетворительно (3)",
    "Неудовлетворительно (2)",
)


class SemanticInferenceEngine:
    """Механизм логического вывода по семантической сети."""

    def __init__(self, network: SemanticNetwork, wm: WorkingMemory) -> None:
        self.network = network
        self.wm = wm
        self.active_nodes: Set[str] = set()

    def _map_working_memory_to_nodes(self) -> List[str]:
        """Сопоставляет факты пользователя из РП с входными концепциями сети."""
        initial_active: List[str] = []

        att = self.wm.get_fact("attendance_percent")
        att_thr = self.wm.get_fact("attendance_threshold", 75)
        initial_active.append("Посещаемость >= 75%" if att >= att_thr else "Посещаемость < 75%")

        labs = self.wm.get_fact("labs_completed")
        req_labs = self.wm.get_fact("required_labs", 5)
        initial_active.append("Лабораторные >= 5" if labs >= req_labs else "Лабораторные < 5")

        prep = self.wm.get_fact("prep_hours")
        min_prep = self.wm.get_fact("min_prep_hours", 12)
        initial_active.append("Подготовка >= 12 ч" if prep >= min_prep else "Подготовка < 12 ч")

        teacher = self.wm.get_fact("teacher_strictness")
        initial_active.append(
            "Преподаватель: мягкий" if teacher == "мягкий" else "Преподаватель: строгий"
        )

        noise = self.wm.get_fact("auditorium_noise")
        initial_active.append("Аудитория: тихо" if noise == "тихо" else "Аудитория: шумно")

        return initial_active

    def _sync_derived_fact_to_wm(self, node_name: str) -> None:
        """Сохраняет активированный концепт в понятном виде в рабочей памяти."""
        if node_name in ("Сильная база", "Средняя база", "Слабая база"):
            self.wm.set_fact("study_base", node_name, source="derived")
        elif node_name in ("Высокий потенциал", "Средний потенциал", "Низкий потенциал"):
            self.wm.set_fact("answer_potential", node_name, source="derived")
        elif node_name in ("Благоприятные условия", "Напряжённые условия"):
            self.wm.set_fact("exam_conditions", node_name, source="derived")
        elif node_name in GRADE_NODES:
            self.wm.set_fact("grade_label", node_name, source="derived")
            props = [p for p, _ in self.network.get_inherited_properties(node_name)]
            self.wm.set_fact("grade_properties", ", ".join(props) if props else "нет", source="derived")

    def run(self) -> None:
        """Выполняет волновой логический вывод по графу семантической сети."""
        self.active_nodes.clear()
        step_counter = 0

        # 1. Активация стартовых узлов из фактов РП
        start_nodes = self._map_working_memory_to_nodes()
        for node_name in start_nodes:
            self.active_nodes.add(node_name)

        self.wm.set_fact("activated_inputs", ", ".join(start_nodes), source="derived")

        # 2. Волновое распространение активации по связям CAUSES и REQUIRES
        changed = True
        while changed:
            changed = False
            for node_name in self.network.nodes:
                if node_name in self.active_nodes:
                    continue

                # Проверка активации по связи CAUSES (достаточно одной активной причины)
                incoming_causes = self.network.get_incoming(node_name, ("CAUSES",))
                active_causes = [r.source for r in incoming_causes if r.source in self.active_nodes]

                if active_causes:
                    self.active_nodes.add(node_name)
                    changed = True
                    step_counter += 1
                    self._sync_derived_fact_to_wm(node_name)
                    self.wm.record_step(
                        rule_id=step_counter,
                        rule_name=f"Активация узла '{node_name}' (связь CAUSES)",
                        strategy_name="Обход семантической сети",
                        matched_facts={src: "активен" for src in active_causes},
                        added_facts={"активирован_узел": node_name},
                    )
                    continue

                # Проверка активации по связям REQUIRES (нужны ВСЕ требуемые узлы)
                outgoing_requires = self.network.get_outgoing(node_name, ("REQUIRES",))
                if outgoing_requires:
                    required_targets = [r.target for r in outgoing_requires]
                    if all(req in self.active_nodes for req in required_targets):
                        self.active_nodes.add(node_name)
                        changed = True
                        step_counter += 1
                        self._sync_derived_fact_to_wm(node_name)
                        self.wm.record_step(
                            rule_id=step_counter,
                            rule_name=f"Активация узла '{node_name}' (конъюнкция REQUIRES)",
                            strategy_name="Обход семантической сети",
                            matched_facts={req: "активен" for req in required_targets},
                            added_facts={"активирован_узел": node_name},
                        )