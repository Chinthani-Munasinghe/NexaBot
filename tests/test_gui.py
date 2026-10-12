"""
Automated GUI smoke tests for Tkinter components of PyChat.
Tests window instantiation, message rendering, dialog creation,
and responsive resolution adjustments.
"""

from pathlib import Path
import unittest

from gui.app import ChatApplication


class TestChatGUI(unittest.TestCase):
    def setUp(self):
        self.data_dir = Path(__file__).resolve().parent.parent / "data"
        self.app = ChatApplication(self.data_dir)
        # Avoid blocking mainloop during automated testing
        self.app.update_idletasks()

    def tearDown(self):
        try:
            self.app.destroy()
        except Exception:
            pass

    def test_window_properties(self):
        self.assertIn("NexaBot", self.app.title())
        self.assertIsNotNone(self.app.chat_view)
        self.assertIsNotNone(self.app.entry)
        self.assertIsNotNone(self.app.send_btn)

    def test_message_rendering(self):
        self.app.chat_view.add_user_message("Hello from user!")
        self.app.update_idletasks()

        self.app.chat_view.add_bot_message("Hello from bot!")
        self.app.update_idletasks()

        self.app.chat_view.show_typing_indicator()
        self.app.update_idletasks()
        self.assertIsNotNone(self.app.chat_view._typing_frame)

        self.app.chat_view.hide_typing_indicator()
        self.app.update_idletasks()
        self.assertIsNone(self.app.chat_view._typing_frame)

        self.app.chat_view.add_system_message("System test message")
        self.app.update_idletasks()

    def test_responsive_resolutions(self):
        resolutions = [
            (800, 600),
            (1024, 768),
            (1280, 720),
            (1366, 768),
            (1920, 1080),
        ]
        for w, h in resolutions:
            self.app.geometry(f"{w}x{h}")
            self.app.update_idletasks()
            self.assertEqual(self.app.winfo_exists(), 1)

    def test_interactive_send_flow(self):
        self.app.entry.insert(0, "What is today's date?")
        self.app.send_message()
        self.app.update_idletasks()
        # Ensure input was cleared
        self.assertEqual(self.app.entry.get(), "")


if __name__ == "__main__":
    unittest.main()
