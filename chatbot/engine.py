"""
ChatbotEngine orchestrator for NexaBot.
Coordinates natural text preprocessing, intent matching, memory management,
safe mathematical computation, and local JSON persistence.
Guarantees 100% offline execution with zero network or cloud API dependencies.
"""

import logging
from pathlib import Path
from typing import Any, Dict, List, Optional

from utils.helpers import (
    get_current_timestamp,
    get_date_string,
    get_time_string,
    load_json_file,
    save_json_file,
)
from .calculator import SafeCalculator
from .intents import IntentMatcher
from .memory import ConversationMemory

logger = logging.getLogger("NexaBot.Engine")


class ChatbotEngine:
    """
    Core engine for NexaBot processing.
    Ensures complete offline execution with zero external network or API calls.
    """

    def __init__(self, data_dir: Path):
        self.data_dir = Path(data_dir)
        self.intents_file = self.data_dir / "intents.json"
        self.history_file = self.data_dir / "chat_history.json"

        # Initialize core sub-systems
        self.memory = ConversationMemory()
        self.matcher = IntentMatcher(self.intents_file)
        self.calculator = SafeCalculator()

        # Ensure history storage exists
        self._ensure_history_file()

    def _ensure_history_file(self) -> None:
        """Ensures the chat history file exists locally."""
        if not self.history_file.exists():
            save_json_file(self.history_file, [])

    def process_message(self, user_text: str) -> Dict[str, Any]:
        """
        Processes incoming user text and produces a comprehensive response.
        
        Returns:
            Dict containing:
                - response: str (the text to display to user)
                - intent: str (detected intent or command)
                - confidence: float (0.0 - 1.0)
                - is_command: bool
                - action: Optional[str] (e.g. 'clear', 'exit', 'about')
        """
        raw_text = user_text.strip()
        timestamp = get_current_timestamp()

        # Empty input guard
        if not raw_text:
            return {
                "response": "Please type a message or command so I can assist you!",
                "intent": "empty_input",
                "confidence": 1.0,
                "is_command": False,
                "action": None,
            }

        # 1. Slash Commands (/help, /clear, /time, /date, /about, /exit, etc.)
        if raw_text.startswith("/"):
            return self._handle_command(raw_text)

        # 2. Name Introduction (Session Memory Storage)
        name_candidate = self.memory.extract_name_introduction(raw_text)
        if name_candidate:
            self.memory.user_name = name_candidate
            response_text = (
                f"Nice to meet you, {name_candidate}! "
                f"I have saved your name in local session memory. 😊"
            )
            self._record_turn(raw_text, response_text, timestamp)
            return {
                "response": response_text,
                "intent": "introduce_name",
                "confidence": 1.0,
                "is_command": False,
                "action": None,
            }

        # 3. Name Inquiry (Session Memory Retrieval)
        if self.memory.is_asking_for_user_name(raw_text):
            if self.memory.user_name:
                response_text = f"Your name is {self.memory.user_name}! 👤"
            else:
                response_text = (
                    "I don't think you've introduced yourself yet! "
                    "You can tell me your name by saying 'My name is [Your Name]'."
                )
            self._record_turn(raw_text, response_text, timestamp)
            return {
                "response": response_text,
                "intent": "user_name",
                "confidence": 1.0,
                "is_command": False,
                "action": None,
            }

        # 4. Safe Mathematical Calculation (Direct or Natural Language)
        is_calc, expr_or_err, calc_result = self.calculator.process_calculation_request(raw_text)
        if is_calc:
            if calc_result is not None:
                response_text = f"🧮 Result: {expr_or_err} = {calc_result}"
                self._record_turn(raw_text, response_text, timestamp)
                return {
                    "response": response_text,
                    "intent": "calculator",
                    "confidence": 1.0,
                    "is_command": False,
                    "action": None,
                }
            else:
                # Explicit calculation requested but invalid expression
                response_text = expr_or_err or (
                    "🤖 I couldn't calculate that expression.\n"
                    "Please try something like: 25 + 10 or 100 / 4"
                )
                self._record_turn(raw_text, response_text, timestamp)
                return {
                    "response": response_text,
                    "intent": "calculator_error",
                    "confidence": 1.0,
                    "is_command": False,
                    "action": None,
                }

        # 5. Intent Matching via Rule-Based NLP & Token Scoring
        intent, confidence = self.matcher.match(raw_text)

        # 6. Dynamic Response Generation based on Intent
        if intent == "time":
            time_now = get_time_string()
            response_text = self.matcher.get_response("time", time=time_now)
        elif intent == "date":
            date_today = get_date_string()
            response_text = self.matcher.get_response("date", date=date_today)
        elif intent == "user_name":
            if self.memory.user_name:
                response_text = f"Your name is {self.memory.user_name}! 👤"
            else:
                response_text = "You haven't told me your name yet! Tell me by saying 'My name is [Name]'."
        elif intent == "goodbye":
            response_text = self.matcher.get_response("goodbye")
        elif intent == "unknown":
            response_text = (
                "🤖 I'm not sure how to answer that yet.\n\n"
                "Try asking me about:\n"
                "• My capabilities ('What can you do?')\n"
                "• The current time ('What time is it?' or /time)\n"
                "• Today's date ('What is today's date?' or /date)\n"
                "• Safe calculations (e.g., 25 + 30, 100 / 4, 2 ** 5)\n"
                "• Basic conversation or introducing yourself ('My name is [Name]')\n\n"
                "You can also type /help."
            )
        else:
            response_text = self.matcher.get_response(intent)

        # Record turns in memory and persistence
        self._record_turn(raw_text, response_text, timestamp)

        return {
            "response": response_text,
            "intent": intent,
            "confidence": confidence,
            "is_command": False,
            "action": None,
        }

    def _handle_command(self, command_text: str) -> Dict[str, Any]:
        """Processes slash commands."""
        parts = command_text.strip().split(maxsplit=1)
        cmd = parts[0].lower()
        args = parts[1] if len(parts) > 1 else ""

        if cmd == "/help":
            help_message = (
                "🤖 NexaBot - Offline Commands Guide:\n\n"
                "• /help           - Show this help reference\n"
                "• /time           - Display current system time\n"
                "• /date           - Display current system date\n"
                "• /calc <expr>    - Evaluate a math expression safely (e.g., /calc 100 / 4)\n"
                "• /teach          - Learn new pattern/response: /teach <intent> | <pattern> | <response>\n"
                "• /clear          - Clear current conversation window\n"
                "• /about          - View offline architecture details\n"
                "• /history        - View session messages count\n"
                "• /exit           - Close the application\n\n"
                "Natural conversation also works! Try:\n"
                "• 'My name is Chinthani' then 'What is my name?'\n"
                "• 'What time is it?' or 'What is today's date?'\n"
                "• '2 + 5', '10 - 4', '5 * 8', '100 / 4', or '2 ** 5'\n"
                "• 'Tell me a joke' or 'Tell me a fact'"
            )
            return {
                "response": help_message,
                "intent": "command_help",
                "confidence": 1.0,
                "is_command": True,
                "action": None,
            }

        if cmd == "/time":
            time_now = get_time_string()
            return {
                "response": f"Current local system time: {time_now} ⏰",
                "intent": "command_time",
                "confidence": 1.0,
                "is_command": True,
                "action": None,
            }

        if cmd == "/date":
            date_today = get_date_string()
            return {
                "response": f"Current local system date: {date_today} 📅",
                "intent": "command_date",
                "confidence": 1.0,
                "is_command": True,
                "action": None,
            }

        if cmd == "/clear":
            return {
                "response": "Clearing chat session...",
                "intent": "command_clear",
                "confidence": 1.0,
                "is_command": True,
                "action": "clear",
            }

        if cmd == "/about":
            about_msg = (
                "🤖 NexaBot – Offline Python Assistant\n\n"
                "Built by: Chinthani Munasinghe\n\n"
                "A rule-based chatbot built using:\n"
                "🐍 Python 3 Standard Library\n"
                "🖥 Tkinter & ttk GUI Framework\n"
                "📄 Local JSON Knowledge Base\n"
                "🧠 Rule-Based NLP & Pattern Matching\n"
                "🧮 Safe AST Mathematical Evaluator\n\n"
                "━━━━━━━━━━━━━━━━━━\n"
                "✓ Works 100% offline\n"
                "✓ No API required\n"
                "✓ No internet required\n"
                "✓ Local conversation processing"
            )
            return {
                "response": about_msg,
                "intent": "command_about",
                "confidence": 1.0,
                "is_command": True,
                "action": "about",
            }

        if cmd == "/exit":
            return {
                "response": "Exiting NexaBot. Goodbye!",
                "intent": "command_exit",
                "confidence": 1.0,
                "is_command": True,
                "action": "exit",
            }

        if cmd == "/calc":
            if not args:
                return {
                    "response": "Please provide an expression to calculate, e.g.: /calc 25 * 4",
                    "intent": "command_calc",
                    "confidence": 1.0,
                    "is_command": True,
                    "action": None,
                }
            success, result = self.calculator.evaluate(args)
            if success:
                res_str = f"🧮 Result: {args} = {result}"
            else:
                res_str = (
                    "🤖 I couldn't calculate that expression.\n"
                    "Please try something like: /calc 25 + 10"
                )
            return {
                "response": res_str,
                "intent": "command_calc",
                "confidence": 1.0,
                "is_command": True,
                "action": None,
            }

        if cmd == "/teach":
            if "|" in args:
                segments = [s.strip() for s in args.split("|")]
                if len(segments) >= 3:
                    intent_name, pattern, resp = segments[0], segments[1], segments[2]
                    added = self.teach_pattern(intent_name, pattern, resp)
                    if added:
                        return {
                            "response": f"Successfully taught new response for '{pattern}' in intent '{intent_name}'! 📚",
                            "intent": "command_teach",
                            "confidence": 1.0,
                            "is_command": True,
                            "action": None,
                        }
            return {
                "response": (
                    "To teach via command, use syntax:\n"
                    "/teach <intent> | <pattern> | <response>\n"
                    "Example: /teach python_info | what is python | Python is a great programming language!"
                ),
                "intent": "command_teach",
                "confidence": 1.0,
                "is_command": True,
                "action": None,
            }

        if cmd == "/history":
            total = len(self.memory.get_history())
            saved = len(self.load_history_from_disk())
            return {
                "response": f"Session messages count: {total} turns.\nPersisted history count: {saved} messages.",
                "intent": "command_history",
                "confidence": 1.0,
                "is_command": True,
                "action": None,
            }

        return {
            "response": f"Unknown command '{cmd}'. Type /help to see all available commands.",
            "intent": "unknown_command",
            "confidence": 1.0,
            "is_command": True,
            "action": None,
        }

    def _record_turn(self, user_msg: str, bot_msg: str, timestamp: str) -> None:
        """Records the turn in memory and appends to local JSON storage."""
        user_turn = self.memory.add_turn("user", user_msg, timestamp)
        bot_turn = self.memory.add_turn("bot", bot_msg, timestamp)

        # Append to persistent chat history
        history = self.load_history_from_disk()
        history.append(user_turn)
        history.append(bot_turn)
        save_json_file(self.history_file, history)

    def load_history_from_disk(self) -> List[Dict[str, str]]:
        """Reads persisted conversation history from disk."""
        data = load_json_file(self.history_file, default=[])
        return data if isinstance(data, list) else []

    def clear_history_on_disk(self) -> bool:
        """Clears persistent history file."""
        return save_json_file(self.history_file, [])

    def clear_session(self) -> None:
        """Resets memory state for the active session."""
        self.memory.clear()

    def teach_pattern(self, intent_name: str, pattern: str, response: str) -> bool:
        """Expands the knowledge base with a new rule."""
        return self.matcher.add_intent_rule(intent_name, pattern, response)
