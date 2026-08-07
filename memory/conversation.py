"""Conversation-history operations built on the memory repository."""

from memory.models import ConversationRecord
from memory.repository import MemoryRepository


class ConversationMemory:
    """Store and retrieve user-assistant conversation exchanges."""

    def __init__(self, repository: MemoryRepository) -> None:
        self._repository = repository

    def save_conversation(self, user_message: str, assistant_response: str) -> ConversationRecord:
        return self._repository.save_conversation(user_message, assistant_response)

    def get_recent_conversations(self, limit: int = 10) -> list[ConversationRecord]:
        return self._repository.get_recent_conversations(limit)

    def search_conversations(self, keyword: str) -> list[ConversationRecord]:
        return self._repository.search_conversations(keyword)

    def delete_history(self) -> int:
        return self._repository.delete_history()
