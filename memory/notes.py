"""Note-management operations built on the memory repository."""

from memory.models import Note
from memory.repository import MemoryRepository


class NotesMemory:
    """Create, update, remove, search, and list user notes."""

    def __init__(self, repository: MemoryRepository) -> None:
        self._repository = repository

    def create_note(self, title: str, content: str) -> Note:
        return self._repository.create_note(title, content)

    def update_note(self, note_id: int, title: str, content: str) -> Note | None:
        return self._repository.update_note(note_id, title, content)

    def delete_note(self, note_id: int) -> bool:
        return self._repository.delete_note(note_id)

    def search_notes(self, keyword: str) -> list[Note]:
        return self._repository.search_notes(keyword)

    def list_notes(self) -> list[Note]:
        return self._repository.list_notes()
