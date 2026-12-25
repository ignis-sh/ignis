from dataclasses import dataclass
from typing import Any, Callable, Optional


@dataclass(frozen=True)
class PropertyBinding:
    """
    A binding to a property, returned by `bind_*` methods.
    """

    change_func: Any
    transform: Optional[Callable[[Any], Any]] = None
