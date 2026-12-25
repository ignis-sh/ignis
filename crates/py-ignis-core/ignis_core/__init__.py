"""
Primitives shared by the `ignis_*` binding modules.
"""

from .binding import PropertyBinding
from .connection_handle import ConnectionHandle

__all__ = ["ConnectionHandle", "PropertyBinding"]
