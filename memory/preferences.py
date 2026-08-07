"""User-preference operations built on the memory repository."""

from memory.models import Preference
from memory.repository import MemoryRepository


class PreferencesMemory:
    """Store and retrieve named user preferences."""

    def __init__(self, repository: MemoryRepository) -> None:
        self._repository = repository

    def set_preference(self, key: str, value: str) -> Preference:
        return self._repository.set_preference(key, value)

    def get_preference(self, key: str) -> Preference | None:
        return self._repository.get_preference(key)
