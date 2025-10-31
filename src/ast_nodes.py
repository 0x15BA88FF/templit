from __future__ import annotations

from enum import Enum, auto
from dataclasses import dataclass
from typing import List, Optional


@dataclass(frozen=True)
class NodeMetadata:
    source: str
    start_line: int
    start_column: int
    end_line: int
    end_column: int


class ASTNode:
    def __init__(self, metadata: NodeMetadata):
        self.metadata: NodeMetadata = metadata


class StatementNode(ASTNode):
    pass


class DataType(Enum):
    BOOLEAN = auto()
    INTEGER = auto()
    STRING = auto()
    FLOAT = auto()
    NULL = auto()


class DataNode(ASTNode):
    def __init__(self, _type: DataType, value: str = ""):
        self.type = _type

        if self.type == DataType.BOOLEAN:
            self.value = bool(value)
        elif self.type == DataType.INTEGER:
            self.value = int(value)
        elif self.type == DataType.FLOAT:
            self.value = float(value)
        elif self.type == DataType.STRING:
            self.value = str(value)
        elif self.type == DataType.NULL:
            self.value = None
        else:
            self.value = value


@dataclass(frozen=True)
class FunctionParameter:
    name: str
    default: DataNode = DataNode(DataType.NULL)
    capture_arguments: bool = False


class FunctionDefinationNode(StatementNode):
    def __init__(
        self,
        name: str,
        parameters: List[FunctionParameter],
        statements: List[StatementNode],
    ):
        self.name: str = name
        self.params: List[FunctionParameter] = parameters
        self.statements: List[StatementNode] = statements


@dataclass(frozen=True)
class FunctionArgument:
    value: DataNode
    name: Optional[str] = None


class FunctionCallNode(StatementNode):
    def __init__(self, name: str, arguments: List[FunctionArgument]):
        self.name: str = name
        self.args: List[FunctionArgument] = arguments


class EventNode(StatementNode):
    def __init__(self, name: str, statements: List[StatementNode]):
        self.name: str = name
        self.statements: List[StatementNode] = statements


class ProgramNode(StatementNode):
    def __init__(self, statements: List[StatementNode]):
        self.statements: List[StatementNode] = statements
