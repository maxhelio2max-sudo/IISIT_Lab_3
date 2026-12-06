"""
Модуль рабочей памяти (РП).
Хранит текущие факты предметной области, временные метки их добавления
и журнал вывода, выступая связующим звеном между МЛВ и компонентой объяснения.
"""

from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional


@dataclass
class TraceStep:
    """Запись об одном шаге логического вывода, сохранённая в рабочей памяти."""

    step_number: int
    rule_id: int
    rule_name: str
    strategy_name: str
    matched_facts: Dict[str, Any]
    added_facts: Dict[str, Any]


class WorkingMemory:
    """Глобальная база текущих фактов и истории их появления."""

    def __init__(self) -> None:
        self._facts: Dict[str, Any] = {}
        self._timestamps: Dict[str, int] = {}
        self._tick: int = 0
        self._initial_keys: List[str] = []
        self._user_facts: Dict[str, Any] = {}
        self._trace_log: List[TraceStep] = []

    def set_fact(self, name: str, value: Any, source: str = "derived") -> None:
        """
        Добавляет или обновляет факт в рабочей памяти.
        Параметр source может принимать значения: 'initial', 'user', 'derived'.
        """
        self._tick += 1
        self._facts[name] = value
        self._timestamps[name] = self._tick

        if source == "initial" and name not in self._initial_keys:
            self._initial_keys.append(name)
        elif source == "user":
            self._user_facts[name] = value

    def has_fact(self, name: str) -> bool:
        """Проверяет наличие факта в рабочей памяти."""
        return name in self._facts

    def get_fact(self, name: str, default: Any = None) -> Any:
        """Возвращает значение факта или значение по умолчанию."""
        return self._facts.get(name, default)

    def get_timestamp(self, name: str) -> int:
        """Возвращает логическую метку времени добавления факта."""
        return self._timestamps.get(name, 0)

    def get_all_facts(self) -> Dict[str, Any]:
        """Возвращает копию всех текущих фактов рабочей памяти."""
        return dict(self._facts)

    def get_initial_facts(self) -> Dict[str, Any]:
        """Возвращает факты, инициализированные при старте."""
        return {k: self._facts[k] for k in self._initial_keys if k in self._facts}

    def get_user_facts(self) -> Dict[str, Any]:
        """Возвращает факты, введённые пользователем."""
        return dict(self._user_facts)

    def record_step(
        self,
        rule_id: int,
        rule_name: str,
        strategy_name: str,
        matched_facts: Dict[str, Any],
        added_facts: Dict[str, Any],
    ) -> None:
        """Фиксирует в РП факт срабатывания правила (для компоненты объяснения)."""
        step = TraceStep(
            step_number=len(self._trace_log) + 1,
            rule_id=rule_id,
            rule_name=rule_name,
            strategy_name=strategy_name,
            matched_facts=dict(matched_facts),
            added_facts=dict(added_facts),
        )
        self._trace_log.append(step)

    def get_trace_log(self) -> List[TraceStep]:
        """Возвращает историю срабатывания правил из рабочей памяти."""
        return list(self._trace_log)

    def clear(self) -> None:
        """Полностью очищает рабочую память."""
        self._facts.clear()
        self._timestamps.clear()
        self._tick = 0
        self._initial_keys.clear()
        self._user_facts.clear()
        self._trace_log.clear()