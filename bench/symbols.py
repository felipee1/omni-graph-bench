from dataclasses import dataclass
from functools import cache

import tree_sitter_python
from tree_sitter import Language, Node, Parser

DEFINITIONS = {"function_definition": "function", "class_definition": "class"}


@dataclass(frozen=True)
class Definition:
    name: str
    kind: str
    start: int
    end: int


@cache
def parser() -> Parser:
    return Parser(Language(tree_sitter_python.language()))


def definitions(source: bytes) -> list[Definition]:
    found: list[Definition] = []
    walk(parser().parse(source).root_node, "", found)
    return found


def walk(node: Node, prefix: str, found: list[Definition]) -> None:
    for child in node.children:
        target = child.child_by_field_name("definition") if child.type == "decorated_definition" else child
        if target is None or target.type not in DEFINITIONS:
            walk(child, prefix, found)
            continue
        name_node = target.child_by_field_name("name")
        name = prefix + (name_node.text or b"").decode("utf-8", "replace") if name_node else prefix
        found.append(Definition(name, DEFINITIONS[target.type], child.start_point[0] + 1, child.end_point[0] + 1))
        body = target.child_by_field_name("body")
        # LocAgent granularity: nested functions belong to their outer function; only class bodies are descended
        if target.type == "class_definition" and body is not None:
            walk(body, name + ".", found)


def innermost(defs: list[Definition], first: int, last: int) -> Definition | None:
    inside = [d for d in defs if d.start <= first and last <= d.end]
    return min(inside, key=lambda d: d.end - d.start, default=None)
