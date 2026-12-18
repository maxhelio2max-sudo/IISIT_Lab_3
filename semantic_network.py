"""
Ядро семантической сети.
Поддерживает иерархические связи (IS-A, AKO), свойства (имеет_свойство)
и именные связи условий/причин для всех оценок.
"""

from collections import deque
from dataclasses import dataclass
from typing import Dict, List, Optional, Set, Tuple


CONDITION_PREFIXES = ("требует", "желательно", "допускает", "причина", "в сумме")


@dataclass(frozen=True)
class SemanticNode:
    """Узел семантической сети."""

    name: str
    node_type: str


@dataclass(frozen=True)
class SemanticRelation:
    """Направленная связь между двумя узлами сети."""

    source: str
    relation_type: str
    target: str


class SemanticNetwork:
    """Графовая модель представления знаний."""

    def __init__(self) -> None:
        self.nodes: Dict[str, SemanticNode] = {}
        self.relations: List[SemanticRelation] = []

    def add_node(self, name: str, node_type: str = "instance") -> None:
        self.nodes[name] = SemanticNode(name=name, node_type=node_type)

    def add_relation(self, source: str, relation_type: str, target: str) -> None:
        if source not in self.nodes:
            self.add_node(source)
        if target not in self.nodes:
            self.add_node(target)
        rel = SemanticRelation(source=source, relation_type=relation_type, target=target)
        if rel not in self.relations:
            self.relations.append(rel)

    def resolve_node(self, name: str) -> Optional[str]:
        """Находит точное имя узла без учёта регистра и разницы 'е'/'ё'."""
        norm = name.strip().lower().replace("ё", "е")
        for node_name in self.nodes:
            if node_name.lower().replace("ё", "е") == norm:
                return node_name
        return None

    def get_outgoing(
        self, node_name: str, relation_types: Optional[Tuple[str, ...]] = None
    ) -> List[SemanticRelation]:
        return [
            r
            for r in self.relations
            if r.source == node_name
            and (relation_types is None or r.relation_type in relation_types)
        ]

    def get_incoming(
        self, node_name: str, relation_types: Optional[Tuple[str, ...]] = None
    ) -> List[SemanticRelation]:
        return [
            r
            for r in self.relations
            if r.target == node_name
            and (relation_types is None or r.relation_type in relation_types)
        ]

    def query_is_a(self, entity: str, target_class: str) -> Tuple[bool, List[str]]:
        """Запрос 1: «Является ли [entity] экземпляром/подклассом [target_class]?»"""
        src = self.resolve_node(entity)
        dst = self.resolve_node(target_class)
        if not src or not dst:
            return False, []
        if src == dst:
            return True, [src]

        queue = deque([(src, [src])])
        visited: Set[str] = {src}

        while queue:
            current, path = queue.popleft()
            for rel in self.get_outgoing(current, ("IS-A", "AKO")):
                step = f"--[{rel.relation_type}]--> {rel.target}"
                if rel.target == dst:
                    return True, path + [step]
                if rel.target not in visited:
                    visited.add(rel.target)
                    queue.append((rel.target, path + [step]))

        return False, []

    def get_inherited_properties(self, entity: str) -> List[Tuple[str, str]]:
        """Возвращает прямые и унаследованные по IS-A / AKO свойства узла."""
        src = self.resolve_node(entity)
        if not src:
            return []

        props: List[Tuple[str, str]] = []
        seen: Set[str] = set()
        queue = deque([src])
        visited: Set[str] = {src}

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
        """Запрос 2: «Имеет ли [entity] свойство/условие [prop_name]?»"""
        src = self.resolve_node(entity)
        prop_target = self.resolve_node(prop_name)
        if not src or not prop_target:
            return False, ""

        for prop, owner in self.get_inherited_properties(src):
            if prop == prop_target:
                if owner == src:
                    return True, f"Прямая связь 'имеет_свойство' от '{src}'"
                return True, f"Унаследовано от класса '{owner}' через IS-A / AKO"

        for rel in self.get_outgoing(src):
            if rel.relation_type.startswith(CONDITION_PREFIXES) and rel.target == prop_target:
                return True, f"Прямая связь '{rel.relation_type}' для '{src}'"

        return False, ""

    def query_subtypes(self, target_class: str) -> List[str]:
        """Запрос 3: «Какие есть подтипы / экземпляры у класса [target_class]?»"""
        dst = self.resolve_node(target_class)
        if not dst:
            return []

        subtypes: List[str] = []
        queue = deque([dst])
        visited: Set[str] = {dst}

        while queue:
            current = queue.popleft()
            for rel in self.get_incoming(current, ("IS-A", "AKO")):
                if rel.source not in visited:
                    visited.add(rel.source)
                    subtypes.append(rel.source)
                    queue.append(rel.source)

        return subtypes

    def query_requirements(
        self, grade_name: str
    ) -> Tuple[List[Tuple[str, str]], List[Tuple[str, str]]]:
        """
        Запрос 4: «Что нужно / характерно для оценки [grade_name]?»
        Возвращает:
          - primary: обязательные требования ('требует ...') или прямые причины ('причина ...');
          - secondary: дополнительные ('желательно ...', 'допускает ...', 'в сумме ...').
        """
        node = self.resolve_node(grade_name)
        if not node:
            return [], []

        primary = [
            (r.relation_type, r.target)
            for r in self.get_outgoing(node)
            if r.relation_type.startswith(("требует", "причина"))
        ]
        secondary = [
            (r.relation_type, r.target)
            for r in self.get_outgoing(node)
            if r.relation_type.startswith(("желательно", "допускает", "в сумме"))
        ]
        return primary, secondary

    def query_by_relation(self, entity: str, relation_query: str) -> List[Tuple[str, str]]:
        """Запрос 5: ответ по объекту и имени связи (или ключевому слову)."""
        src = self.resolve_node(entity)
        if not src:
            return []
        q = relation_query.strip().lower().replace("ё", "е")
        return [
            (r.relation_type, r.target)
            for r in self.get_outgoing(src)
            if q in r.relation_type.lower().replace("ё", "е")
        ]

    def query_find_path(self, start: str, end: str) -> Optional[List[str]]:
        """Запрос 6: поиск кратчайшего пути связей между узлами (BFS)."""
        src = self.resolve_node(start)
        dst = self.resolve_node(end)
        if not src or not dst:
            return None
        if src == dst:
            return [src]

        queue = deque([(src, [src])])
        visited: Set[str] = {src}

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
                if nxt == dst:
                    return path + [label]
                if nxt not in visited:
                    visited.add(nxt)
                    queue.append((nxt, path + [label]))

        return None