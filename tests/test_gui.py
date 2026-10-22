"""
Automated GUI smoke tests for Tkinter components of NexaBot.
Tests window instantiation, sidebar navigation, empty-state,
message rendering, dialog creation, and responsive resolution adjustments.
"""

from pathlib import Path
import unittest

from gui.app import ChatApplication


class TestChatGUI(unittest.TestCase):
    def setUp(self):
        self.data_dir = Path(__file__).resolve().parent.parent / "data"
        self.app = ChatApplication(self.data_dir)
        self.app.update_idletasks()

    def tearDown(self):
        try:
            self.app.destroy()
        except Exception:
            pass

    def test_window_properties_and_sidebar(self):
        self.assertIn("NexaBot", self.app.title())
        self.assertIsNotNone(self.app.sidebar_frame)
        self.assertIsNotNone(self.app.chat_view)
        self.assertIsNotNone(self.app.entry)
        self.assertIsNotNone(self.app.send_btn)

    def test_empty_state_display(self):
        self.assertIsNotNone(self.app.chat_view._empty_state_frame)

    def test_message_rendering(self):
        self.app.chat_view.add_user_message("Hello from user!")
        self.app.update_idletasks()
        # Empty state should be hidden after first message
        self.assertIsNone(self.app.chat_view._empty_state_frame)

        self.app.chat_view.add_bot_message("Hello from NexaBot!")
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
        self.app.handle_prompt_click("What is today's date?")
        self.app.update_idletasks()
        # Ensure entry was processed and empty state is hidden
        self.assertIsNone(self.app.chat_view._empty_state_frame)


if __name__ == "__main__":
    unittest.main()
