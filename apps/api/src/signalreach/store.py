from signalreach.schemas import Prospect, Workspace


class MemoryStore:
    """Development-only store. Replace with PostgreSQL before production use."""

    def __init__(self) -> None:
        self.workspaces: dict[str, Workspace] = {}
        self.prospects: dict[str, Prospect] = {}


store = MemoryStore()
