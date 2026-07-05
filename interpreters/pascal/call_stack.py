# Activation records

from typing import Any
from enum import Enum


class ARType(Enum):
    PROCEDURE = "PROCEDURE"
    FUNCTION = "FUNCTION"
    PROGRAM = "PROGRAM"
    BLOCK = "BLOCK"
    CALL = "CALL"
    RETURN = "RETURN"
    IF = "IF"
    ELSE = "ELSE"
    WHILE = "WHILE"


class ActivationRecord:
    def __init__(
        self,
        name: str,
        type: ARType,
        nesting_level: int,
        static_link: "ActivationRecord | None" = None,
    ):
        self.name: str = name
        self.type: ARType = type
        self.nesting_level: int = nesting_level
        self.members: dict[str, Any] = {}
        self.static_link: "ActivationRecord | None" = static_link

    def __setitem__(self, key: str, value: Any):
        self.members[key] = value

    def __getitem__(self, key: str) -> Any:
        return self.members[key]

    def get(self, key: str) -> Any | None:
        return self.members.get(key)

    def __str__(self) -> str:
        lines = [
            "{level}: {type} {name}".format(
                level=self.nesting_level,
                type=self.type.value,
                name=self.name,
            )
        ]
        for name, val in self.members.items():
            lines.append(f"   {name:<20}: {val}")

        s = "\n".join(lines)
        return s

    def __repr__(self) -> str:
        return self.__str__()


class CallStack:
    def __init__(self) -> None:
        self._records: list[ActivationRecord] = []

    def push(self, ar: ActivationRecord) -> None:
        self._records.append(ar)

    def pop(self) -> ActivationRecord:
        return self._records.pop()

    def peek(self) -> ActivationRecord | None:
        if len(self._records) == 0:
            return None
        return self._records[-1]

    def __str__(self) -> str:
        s = "\n".join(repr(ar) for ar in reversed(self._records))
        s = f"CALL STACK\n{s}\n"
        return s

    def __repr__(self) -> str:
        return self.__str__()
