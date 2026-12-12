"""
Ядро семантической сети.
Хранит узлы (классы, экземпляры, свойства) и направленные отношения
(IS-A, AKO, имеет_свойство, повышает, снижает, приводит_к).
Реализует 4 типа запросов к БЗ на основе обхода графа в ширину (BFS).
"""

from collections import deque
from dataclasses import dataclass
from typing import Dict, List, Optional, Set, Tuple


@dataclass(frozen=True)
class SemanticNode:
    """Узел семантической сети."""

    name: str
    node_type: str  # 'class', 'instance', 'property'


@dataclass(frozen=True)
class SemanticRelation:
    """Направленная связь между двумя узлами сети."""

    source: str
    relation_type: str  # 'IS-A', 'AKO', 'имеет_свойство', 'повышает', 'снижает', 'приводит_к'
    target: str


class SemanticNetwork:
    """Графовая модель представления знаний."""

    def __init__(self) -> None:
        self.nodes: Dict[str, SemanticNode] = {}
        self.relations: List[SemanticRelation] = []

    def add_node(self, name: str, node_type: str = "instance") -> None:
        """Добавляет узел в сеть."""
        self.nodes[name] = SemanticNode(name=name, node_type=node_type)

    def add_relation(self, source: str, relation_type: str, target: str) -> None:
        """Добавляет направленную дугу между узлами."""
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
        """Возвращает исходящие связи узла."""
        return [
            r
            for r in self.relations
            if r.source == node_name
            and (relation_types is None or r.relation_type in relation_types)
        ]

    def get_incoming(
        self, node_name: str, relation_types: Optional[Tuple[str, ...]] = None
    ) -> List[SemanticRelation]:
        """Возвращает входящие связи узла."""
        return [
            r
            for r in self.relations
            if r.target == node_name
            and (relation_types is None or r.relation_type in relation_types)
        ]

    # -------------------------------------------------------------------------
    # Запросы к базе знаний (требование №3 методички)
    # -------------------------------------------------------------------------

    def query_is_a(self, entity: str, target_class: str) -> Tuple[bool, List[str]]:
        """Запрос 1: «Является ли [entity] экземпляром/подклассом [target_class]?»"""
        if entity not in self.nodes or target_class not in self.nodes:
            return False, []
        if entity == target_class:
            return True, [entity]

        queue = deque([(entity, [entity])])
        visited: Set[str] = {entity}

        while queue:
            current, path = queue.popleft()
            for rel in self.get_outgoing(current, ("IS-A", "AKO")):
                step = f"--[{rel.relation_type}]--> {rel.target}"
                if rel.target == target_class:
                    return True, path + [step]
                if rel.target not in visited:
                    visited.add(rel.target)
                    queue.append((rel.target, path + [step]))

        return False, []

    def get_inherited_properties(self, entity: str) -> List[Tuple[str, str]]:
        """Возвращает прямые и унаследованные по IS-A / AKO свойства узла."""
        if entity not in self.nodes:
            return []

        props: List[Tuple[str, str]] = []
        seen: Set[str] = set()
        queue = deque([entity])
        visited: Set[str] = {entity}

        while queue:
            current = queue.popleft()
            for rel in self.get_outgoing(current, ("имеет_свойство",)):
                if rel.target not in seen:
                    seen.add(rel.target)
                    props.append((rel.target, current))
            for rel in self.get_outgoing(current, ("IS-A", "AKO")):
                if rel.target not in visited:
                    visited.add(rel.target)
                    queue.append(rel.target)

        return props

    def query_has_property(self, entity: str, prop_name: str) -> Tuple[bool, str]:
        """Запрос 2: «Имеет ли [entity] свойство [prop_name]?» (с наследованием)."""
        if entity not in self.nodes or prop_name not in self.nodes:
            return False, ""

        for prop, owner in self.get_inherited_properties(entity):
            if prop == prop_name:
                if owner == entity:
                    return True, f"Прямая связь от '{entity}' к '{prop_name}'"
                return True, f"Унаследовано от класса '{owner}' через IS-A / AKO"

        return False, ""

    def query_subtypes(self, target_class: str) -> List[str]:
        """Запрос 3: «Какие есть подтипы / экземпляры у класса [target_class]?»"""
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
        """Запрос 4: поиск кратчайшего пути связей между узлами (BFS)."""
        if start not in self.nodes or end not in self.nodes:
            return None
        if start == end:
            return [start]

        queue = deque([(start, [start])])
        visited: Set[str] = {start}

        while queue:
            current, path = queue.popleft()
            neighbors = [
                (rel.target, f"--[{rel.relation_type}]--> {rel.target}")
                for rel in self.get_outgoing(current)
            ] + [
                (rel.source, f"<--[{rel.relation_type}]-- {rel.source}")
                for rel in self.get_incoming(current)
            ]
            for nxt, label in neighbors:
                if nxt == end:
                    return path + [label]
                if nxt not in visited:
                    visited.add(nxt)
                    queue.append((nxt, path + [label]))

        return None