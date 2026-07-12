"""In-memory conversation history for a single chat session."""

from app.config import settings


class ConversationMemory:
    """Holds the turns of one conversation as a list of {role, content} dicts."""

    def __init__(self) -> None:
        self.turns: list[dict] = []

    def add_turn(self, role: str, content: str) -> None:
        """Append a turn; role is typically 'user' or 'assistant'."""
        self.turns.append({"role": role, "content": content})

    def history_text(self) -> str:
        """Format the last max_history_turns exchanges (2 messages each) for a prompt."""
        recent = self.turns[-settings.max_history_turns * 2 :]
        return "\n".join(f"{turn['role']}: {turn['content']}" for turn in recent)
