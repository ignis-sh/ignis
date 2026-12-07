from dataclasses import dataclass


@dataclass(frozen=True)
class ConnectionHandle:
    """
    A handle returned by `connect_*` methods, used to disconnect the callback.
    """

    connection_id: int
