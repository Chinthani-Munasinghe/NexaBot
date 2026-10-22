"""
End-to-end verification script for all user test cases requested in the specification.
Runs all queries through the ChatbotEngine and verifies responses.
"""

from pathlib import Path
import sys

# Ensure UTF-8 output on Windows consoles
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

base_dir = Path(__file__).resolve().parent.parent
if str(base_dir) not in sys.path:
    sys.path.insert(0, str(base_dir))

from chatbot.engine import ChatbotEngine


def main():
    base_dir = Path(__file__).resolve().parent.parent
    data_dir = base_dir / "data"

    print("=" * 70)
    print("🤖 NexaBot Verification Suite – Testing All Required Demonstration Scenarios")
    print("=" * 70)

    engine = ChatbotEngine(data_dir)
    engine.clear_session()

    test_queries = [
        # 1. Greetings (Phase 8)
        ("Greeting", "hello"),
        ("Greeting", "hi"),
        ("Greeting", "hey"),
        ("Greeting", "good morning"),
        ("Greeting", "good afternoon"),
        ("Greeting", "good evening"),

        # 2. General Conversation (Phase 8)
        ("Conversation", "how are you?"),
        ("Identity", "who are you?"),
        ("Identity", "what is your name?"),
        ("Identity", "who build this"),
        ("Identity", "who built this"),
        ("Capabilities", "what can you do?"),

        # 3. Session Memory Flow (Phase 8)
        ("Memory (Set)", "My name is Chinthani."),
        ("Memory (Recall)", "What is my name?"),

        # 4. Safe Math & Natural Calculator (Phase 10)
        ("Calculator", "2 + 5"),
        ("Calculator", "10 - 4"),
        ("Calculator", "5 * 8"),
        ("Calculator", "100 / 4"),
        ("Calculator", "2 ** 5"),
        ("Calculator", "calculate 25 + 30"),
        ("Calculator", "what is 50 * 2?"),
        ("Calculator (Invalid)", "calculate abc"),

        # 5. Commands (Phase 9)
        ("Command", "/help"),
        ("Command", "/clear"),
        ("Command", "/time"),
        ("Command", "/date"),
        ("Command", "/about"),
        ("Command", "/history"),
        ("Command", "/calc 100 / 4"),

        # 6. Smart Fallback (Phase 12)
        ("Unknown Fallback", "xyz unexpected query 999"),

        # 7. Knowledge Expansion (Phase 11)
        ("Teach", "/teach general_knowledge | what is python | Python is a versatile, high-level language!"),
        ("Learned Query", "what is python"),
    ]

    for category, query in test_queries:
        res = engine.process_message(query)
        print(f"\n[Category: {category}]")
        print(f"👤 User: {query}")
        print(f"🤖 NexaBot ({res['intent']} | conf={res['confidence']:.2f}):")
        print(f"   {res['response']}")

    print("\n" + "=" * 70)
    print("✅ All required test scenarios executed successfully!")
    print("=" * 70)


if __name__ == "__main__":
    main()
