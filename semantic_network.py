"""
Ядро семантической сети.
Реализует хранение узлов и направленных связей (IS-A, AKO, HAS-PROPERTY,
CAUSES, REQUIRES), а также 4 типа запросов с обходом графа в ширину (BFS).
"""

from collections import deque
from dataclasses import dataclass
from typing import Dict, List, Optional, Set, Tuple


@dataclass(frozen=True)
class SemanticNode:
    """Узел семантической сети (класс, экземпляр, ситуация, свойство)."""

    name: str
    node_type: str  # 'class', 'instance', 'condition', 'situation', 'property'


@dataclass(frozen=True)
class SemanticRelation:
    """Направленная дуга семантической сети."""

    source: str
    relation_type: str  # 'IS-A', 'AKO', 'HAS-PROPERTY', 'CAUSES', 'REQUIRES'
    target: str


class SemanticNetwork:
    """Графовая структура для представления знаний в виде семантической сети."""

    def __init__(self) -> None:
        self.nodes: Dict[str, SemanticNode] = {}
        self.relations: List[SemanticRelation] = []

    def add_node(self, name: str, node_type: str = "concept") -> None:
        """Добавляет узел в семантическую сеть."""
        self.nodes[name] = SemanticNode(name=name, node_type=node_type)

    def add_relation(self, source: str, relation_type: str, target: str) -> None:
        """Добавляет направленную связь между двумя узлами."""
        if source not in self.nodes:
            self.add_node(source)
        if target not in self.nodes:
            self.add_node(target)
        rel = SemanticRelation(source=source, relation_type=relation_type, target=target)
        if rel not in self.relations:
            self.relations.append(rel)

    def get_outgoing(
        self, node_name: str, relation_types: Optional[Tuple[str, ...]] = None
    ) -> List[SemanticRelation]:
        """Возвращает исходящие связи из узла."""
        return [
            r
            for r in self.relations
            if r.source == node_name
            and (relation_types is None or r.relation_type in relation_types)
        ]

    def get_incoming(
        self, node_name: str, relation_types: Optional[Tuple[str, ...]] = None
    ) -> List[SemanticRelation]:
        """Возвращает входящие связи в узел."""
        return [
            r
            for r in self.relations
            if r.target == node_name
            and (relation_types is None or r.relation_type in relation_types)
        ]

    # -------------------------------------------------------------------------
    # Запросы к БЗ (требование №3 методички: не менее 3 типов запросов)
    # -------------------------------------------------------------------------

    def query_is_a(self, entity: str, target_class: str) -> Tuple[bool, List[str]]:
        """
        Тип запроса 1: «Является ли [entity] экземпляром/подклассом [target_class]?»
        Выполняет BFS по иерархическим связям IS-A и AKO.
        """
        if entity not in self.nodes or target_class not in self.nodes:
            return False, []
        if entity == target_class:
            return True, [entity]

        queue = deque([(entity, [entity])])
        visited: Set[str] = {entity}

        while queue:
            current, path = queue.popleft()
            for rel in self.get_outgoing(current, ("IS-A", "AKO")):
                if rel.target == target_class:
                    return True, path + [f"--[{rel.relation_type}]--> {rel.target}"]
                if rel.target not in visited:
                    visited.add(rel.target)
                    queue.append((rel.target, path + [f"--[{rel.relation_type}]--> {rel.target}"]))

        return False, []

    def get_inherited_properties(self, entity: str) -> List[Tuple[str, str]]:
        """
        Возвращает список (свойство, откуда_унаследовано) для узла
        с учётом наследования по связям IS-A и AKO.
        """
        if entity not in self.nodes:
            return []

        result: List[Tuple[str, str]] = []
        seen_props: Set[str] = set()
        queue = deque([entity])
        visited: Set[str] = {entity}

        while queue:
            current = queue.popleft()
            for rel in self.get_outgoing(current, ("HAS-PROPERTY", "REQUIRES")):
                if rel.target not in seen_props:
                    seen_props.add(rel.target)
                    result.append((rel.target, current))
            for rel in self.get_outgoing(current, ("IS-A", "AKO")):
                if rel.target not in visited:
                    visited.add(rel.target)
                    queue.append(rel.target)

        return result

    def query_has_property(self, entity: str, prop_name: str) -> Tuple[bool, str]:
        """
        Тип запроса 2: «Имеет ли [entity] свойство/требование [prop_name]?»
        Учитывает наследование свойств от родительских классов.
        """
        if entity not in self.nodes or prop_name not in self.nodes:
            return False, ""

        for prop, source_node in self.get_inherited_properties(entity):
            if prop == prop_name:
                if source_node == entity:
                    return True, f"Прямая связь от '{entity}' к '{prop_name}'"
                return True, f"Унаследовано от класса '{source_node}' (через IS-A / AKO)"

        return False, ""

    def query_subtypes(self, target_class: str) -> List[str]:
        """
        Тип запроса 3: «Какие есть типы / экземпляры у класса [target_class]?»
        Выполняет обратный BFS по связям AKO и IS-A.
        """
        if target_class not in self.nodes:
            return []

        subtypes: List[str] = []
        queue = deque([target_class])
        visited: Set[str] = {target_class}

        while queue:
            current = queue.popleft()
            for rel in self.get_incoming(current, ("IS-A", "AKO")):
                if rel.source not in visited:
                    visited.add(rel.source)
                    subtypes.append(rel.source)
                    queue.append(rel.source)

        return subtypes

    def query_find_path(self, start: str, end: str) -> Optional[List[str]]:
        """
        Тип запроса 4: поиск кратчайшей цепочки связей между двумя узлами (BFS).
        """
        if start not in self.nodes or end not in self.nodes:
            return None
        if start == end:
            return [start]

        queue = deque([(start, [start])])
        visited: Set[str] = {start}

        while queue:
            current, path = queue.popleft()
            # Просматриваем исходящие и входящие связи для поиска пути в графе
            neighbors = [
                (rel.target, f"--[{rel.relation_type}]--> {rel.target}")
                for rel in self.get_outgoing(current)
            ] + [
                (rel.source, f"<--[{rel.relation_type}]-- {rel.source}")
                for rel in self.get_incoming(current)
            ]
            for next_node, step_label in neighbors:
                if next_node == end:
                    return path + [step_label]
                if next_node not in visited:
                    visited.add(next_node)
                    queue.append((next_node, path + [step_label]))

        return None