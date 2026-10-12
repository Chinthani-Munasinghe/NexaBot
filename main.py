"""
Main entry point for NexaBot – Offline Python Assistant.

Usage:
    python main.py          # Launches the Tkinter Desktop Application
    python main.py --cli    # Runs in interactive command-line terminal mode
"""

import argparse
import logging
from pathlib import Path
import sys

# Ensure UTF-8 output on Windows consoles
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8")

# Configure basic logging for debugging and diagnosis
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger("NexaBot")


def run_cli_mode(data_dir: Path):
    """
    Command-line terminal mode for testing, headless environments,
    or academic grading scripts.
    """
    from chatbot.engine import ChatbotEngine

    print("=" * 60)
    print("🤖 NexaBot – Offline Python Assistant (CLI Terminal Mode)")
    print("100% Offline • Zero APIs • Pure Python Standard Library")
    print("Type '/help' for command list, or '/exit' to quit.")
    print("=" * 60)

    engine = ChatbotEngine(data_dir)

    while True:
        try:
            user_input = input("\nYou: ").strip()
            if not user_input:
                continue

            result = engine.process_message(user_input)
            print(f"\nNexaBot: {result['response']}")

            if result.get("action") == "exit":
                print("Session terminated. Goodbye!")
                break
            elif result.get("action") == "clear":
                engine.clear_session()
                print("Session memory cleared successfully.")

        except (KeyboardInterrupt, EOFError):
            print("\nExiting NexaBot. Goodbye!")
            break
        except Exception as e:
            print(f"\nAn error occurred: {e}")


def run_gui_mode(data_dir: Path):
    """
    Launches the modern Tkinter desktop graphical interface.
    """
    try:
        from gui.app import ChatApplication

        app = ChatApplication(data_dir)
        app.mainloop()
    except Exception as e:
        logger.error(f"Failed to start GUI application: {e}", exc_info=True)
        # Fallback to friendly console message if display server unavailable
        print(f"\n[Error launching GUI]: {e}")
        print("Tip: If you are running in a headless environment, use 'python main.py --cli'")
        sys.exit(1)


def main():
    parser = argparse.ArgumentParser(
        description="NexaBot – Offline Python Assistant desktop application."
    )
    parser.add_argument(
        "--cli",
        action="store_true",
        help="Run in terminal CLI mode instead of GUI.",
    )
    args = parser.parse_args()

    # Determine base project directories using pathlib (no hardcoded absolute paths)
    base_dir = Path(__file__).resolve().parent
    data_dir = base_dir / "data"
    data_dir.mkdir(parents=True, exist_ok=True)

    if args.cli:
        run_cli_mode(data_dir)
    else:
        run_gui_mode(data_dir)


if __name__ == "__main__":
    main()
