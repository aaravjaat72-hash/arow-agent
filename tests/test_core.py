import tempfile
from pathlib import Path

from app import memory

def test_memory_round_trip(monkeypatch):
    with tempfile.TemporaryDirectory() as tmp:
        monkeypatch.setattr(memory, "DB_PATH", Path(tmp) / "test.sqlite3")
        memory.save_message("chat-1", "user", "Namaste Nova")
        memory.save_message("chat-1", "assistant", "Namaste!")
        assert memory.load_messages("chat-1") == [
            {"role": "user", "content": "Namaste Nova"},
            {"role": "assistant", "content": "Namaste!"},
        ]
        assert memory.clear_conversation("chat-1") == 2
        assert memory.load_messages("chat-1") == []
