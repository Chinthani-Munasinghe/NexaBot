"""
Session memory management for PyChat.
Maintains user identity, preferences, and session context locally.
No data leaves the user's computer.
"""

from datetime import datetime
import re
from typing import Any, Dict, List, Optional

from utils.helpers import get_current_timestamp


class ConversationMemory:
    """
    Maintains in-memory context during the active chatbot session.
    Tracks user details (e.g. name), turn history, and recent interactions.
    """

    def __init__(self):
        self._user_name: Optional[str] = None
        self._custom_attributes: Dict[str, Any] = {}
        self._session_turns: List[Dict[str, str]] = []
        self._session_start: str = get_current_timestamp()

    @property
    def user_name(self) -> Optional[str]:
        return self._user_name

    @user_name.setter
    def user_name(self, name: Optional[str]) -> None:
        if name:
            # Capitalize name cleanly
            clean_name = name.strip().strip(".!?,")
            self._user_name = clean_name.capitalize()
        else:
            self._user_name = None

    def set_attribute(self, key: str, value: Any) -> None:
        """Store an arbitrary session attribute."""
        self._custom_attributes[key] = value

    def get_attribute(self, key: str, default: Any = None) -> Any:
        """Retrieve an arbitrary session attribute."""
        return self._custom_attributes.get(key, default)

    def add_turn(self, sender: str, message: str, timestamp: Optional[str] = None) -> Dict[str, str]:
        """Record a chat turn in session history."""
        ts = timestamp or get_current_timestamp()
        entry = {
            "sender": sender,
            "message": message,
            "timestamp": ts,
        }
        self._session_turns.append(entry)
        return entry

    def get_history(self) -> List[Dict[str, str]]:
        """Return full session history."""
        return list(self._session_turns)

    def clear(self) -> None:
        """Reset session memory and state."""
        self._user_name = None
        self._custom_attributes.clear()
        self._session_turns.clear()
        self._session_start = get_current_timestamp()

    # --- Name Detection & Inquiry Utilities ---

    @staticmethod
    def extract_name_introduction(text: str) -> Optional[str]:
        """
        Extracts a person's name if the message introduces themselves.
        Examples:
        - "My name is Chinthani"
        - "My name is Chinthani."
        - "call me Alex"
        - "I am Chinthani"
        - "I'm Chinthani"
        """
        # Patterns for name introductions
        patterns = [
            r"\bmy name is\s+([A-Za-z]+)",
            r"\bcall me\s+([A-Za-z]+)",
            r"\bi am\s+([A-Za-z]+)",
            r"\bi'm\s+([A-Za-z]+)",
            r"\bi m\s+([A-Za-z]+)",
        ]

        # Exclude common false positives like "i am happy", "i am fine", "i am good"
        exclusions = {
            "happy", "fine", "good", "great", "okay", "ok", "sad", "tired",
            "bored", "ready", "here", "back", "testing", "asking", "wondering",
            "sorry", "a", "an", "the", "not", "doing", "just", "very", "looking"
        }

        for pat in patterns:
            match = re.search(pat, text, re.IGNORECASE)
            if match:
                candidate = match.group(1).strip()
                if candidate.lower() not in exclusions and len(candidate) > 1:
                    return candidate.capitalize()

        return None

    @staticmethod
    def is_asking_for_user_name(text: str) -> bool:
        """
        Checks whether the user is asking about their own name.
        Examples:
        - "What is my name?"
        - "What's my name"
        - "Do you remember my name?"
        - "Who am I?"
        - "Tell me my name"
        """
        patterns = [
            r"\bwhat is my name\b",
            r"\bwhat's my name\b",
            r"\bwhats my name\b",
            r"\bwho am i\b",
            r"\bdo you know my name\b",
            r"\bdo you remember my name\b",
            r"\btell me my name\b",
            r"\bremember my name\b",
            r"\bmy name\?\b",
        ]
        lowered = text.lower()
        return any(re.search(pat, lowered) for pat in patterns)
