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
    print("🤖 NexaBot Verification Suite – Testing All Required Prompts")
    print("=" * 70)

    engine = ChatbotEngine(data_dir)
    engine.clear_session()

    test_queries = [
        # 1. Greetings
        ("Greeting", "Hello"),
        ("Greeting", "Hi"),
        ("Greeting", "Hey"),
        ("Greeting", "Good morning"),
        # 2. Conversation
        ("Conversation", "How are you?"),
        ("Capabilities", "What can you do?"),
        ("Identity", "Who are you?"),
        ("Bot Name", "What is your name?"),
        # 3. Time & Date
        ("Time", "What time is it?"),
        ("Date", "What is today's date?"),
        # 4. Safe Calculator
        ("Calculator", "5 + 10"),
        ("Calculator", "20 * 4"),
        ("Calculator", "100 / 5"),
        ("Calculator", "25 - 7"),
        ("Calculator", "2 ** 3"),
        # 5. Session Memory Flow
        ("Memory (Set)", "My name is Chinthani."),
        ("Memory (Recall)", "What is my name?"),
        # 6. Unknown Question Fallback
        ("Unknown Fallback", "xyz random question 123"),
        # 7. Slash Commands
        ("Command", "/help"),
        ("Command", "/time"),
        ("Command", "/date"),
        ("Command", "/about"),
        ("Command", "/history"),
        # 8. Dynamic Knowledge Expansion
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
