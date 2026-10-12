"""
Automated unit tests for PyChat – Offline Python Assistant.
Tests text normalization, safe calculation, session memory, intent matching,
and the full ChatbotEngine pipeline.
"""

from pathlib import Path
import unittest

from chatbot.calculator import SafeCalculator
from chatbot.engine import ChatbotEngine
from chatbot.intents import IntentMatcher
from chatbot.memory import ConversationMemory
from utils.helpers import normalize_text, tokenize


class TestHelpers(unittest.TestCase):
    def test_normalize_text(self):
        # Case insensitive & punctuation removal
        self.assertEqual(normalize_text("Hello!!!"), "hello")
        self.assertEqual(normalize_text("HELLO"), "hello")
        self.assertEqual(normalize_text("  hello   there  "), "hello there")

    def test_contraction_expansion(self):
        self.assertEqual(normalize_text("what's your name?"), "what is your name")
        self.assertEqual(normalize_text("I'm happy"), "i am happy")
        self.assertEqual(normalize_text("don't do that"), "do not do that")

    def test_tokenize(self):
        tokens = tokenize("Hello, how are you today?")
        self.assertIn("hello", tokens)
        self.assertIn("today", tokens)


class TestSafeCalculator(unittest.TestCase):
    def test_basic_arithmetic(self):
        ok, res = SafeCalculator.evaluate("2 + 5")
        self.assertTrue(ok)
        self.assertEqual(res, "7")

        ok, res = SafeCalculator.evaluate("10 * 4")
        self.assertTrue(ok)
        self.assertEqual(res, "40")

        ok, res = SafeCalculator.evaluate("100 / 5")
        self.assertTrue(ok)
        self.assertEqual(res, "20")

        ok, res = SafeCalculator.evaluate("25 - 7")
        self.assertTrue(ok)
        self.assertEqual(res, "18")

        ok, res = SafeCalculator.evaluate("2 ** 3")
        self.assertTrue(ok)
        self.assertEqual(res, "8")

    def test_caret_exponent(self):
        ok, res = SafeCalculator.evaluate("2 ^ 4")
        self.assertTrue(ok)
        self.assertEqual(res, "16")

    def test_order_of_operations_and_parentheses(self):
        ok, res = SafeCalculator.evaluate("(10 + 5) * 2")
        self.assertTrue(ok)
        self.assertEqual(res, "30")

    def test_division_by_zero(self):
        ok, res = SafeCalculator.evaluate("50 / 0")
        self.assertFalse(ok)
        self.assertIn("Division by zero", res)

    def test_security_rejections(self):
        # Disallow arbitrary code execution or variable lookups
        ok, res = SafeCalculator.evaluate("__import__('os').system('dir')")
        self.assertFalse(ok)

        ok, res = SafeCalculator.evaluate("exit()")
        self.assertFalse(ok)

        ok, res = SafeCalculator.evaluate("a + b")
        self.assertFalse(ok)

    def test_extract_and_evaluate(self):
        result = SafeCalculator.extract_and_evaluate("can you please calculate 25 * 4?")
        self.assertIsNotNone(result)
        expr, ans = result
        self.assertEqual(ans, "100")

        result2 = SafeCalculator.extract_and_evaluate("what is 5 + 10")
        self.assertIsNotNone(result2)
        expr, ans = result2
        self.assertEqual(ans, "15")


class TestMemory(unittest.TestCase):
    def setUp(self):
        self.memory = ConversationMemory()

    def test_name_extraction(self):
        name = self.memory.extract_name_introduction("My name is Chinthani.")
        self.assertEqual(name, "Chinthani")

        name2 = self.memory.extract_name_introduction("call me Alex")
        self.assertEqual(name2, "Alex")

        name3 = self.memory.extract_name_introduction("I am Sarah")
        self.assertEqual(name3, "Sarah")

    def test_name_inquiry(self):
        self.assertTrue(self.memory.is_asking_for_user_name("What is my name?"))
        self.assertTrue(self.memory.is_asking_for_user_name("what's my name"))
        self.assertTrue(self.memory.is_asking_for_user_name("who am i"))

    def test_session_state(self):
        self.memory.user_name = "Chinthani"
        self.assertEqual(self.memory.user_name, "Chinthani")

        self.memory.add_turn("user", "Hello")
        self.memory.add_turn("bot", "Hi")
        self.assertEqual(len(self.memory.get_history()), 2)

        self.memory.clear()
        self.assertIsNone(self.memory.user_name)
        self.assertEqual(len(self.memory.get_history()), 0)


class TestChatbotEngine(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data_dir = Path(__file__).resolve().parent.parent / "data"
        cls.engine = ChatbotEngine(cls.data_dir)

    def setUp(self):
        self.engine.clear_session()

    def test_greeting_intent(self):
        for msg in ["Hello", "Hi", "Hey", "good morning", "HELLO!!!"]:
            res = self.engine.process_message(msg)
            self.assertEqual(res["intent"], "greeting", f"Failed for {msg}")
            self.assertTrue(len(res["response"]) > 0)

    def test_bot_identity(self):
        res = self.engine.process_message("What is your name?")
        self.assertEqual(res["intent"], "bot_name")
        self.assertIn("NexaBot", res["response"])

    def test_time_and_date(self):
        res_time = self.engine.process_message("What time is it?")
        self.assertEqual(res_time["intent"], "time")
        self.assertTrue(":" in res_time["response"] or "time" in res_time["response"].lower())

        res_date = self.engine.process_message("What is today's date?")
        self.assertEqual(res_date["intent"], "date")
        self.assertTrue(len(res_date["response"]) > 5)

    def test_calculator_queries(self):
        res1 = self.engine.process_message("5 + 10")
        self.assertEqual(res1["intent"], "calculator")
        self.assertIn("15", res1["response"])

        res2 = self.engine.process_message("20 * 4")
        self.assertEqual(res2["intent"], "calculator")
        self.assertIn("80", res2["response"])

        res3 = self.engine.process_message("100 / 5")
        self.assertEqual(res3["intent"], "calculator")
        self.assertIn("20", res3["response"])

    def test_memory_flow(self):
        # 1. Introduce
        res1 = self.engine.process_message("My name is Chinthani.")
        self.assertEqual(res1["intent"], "introduce_name")
        self.assertIn("Chinthani", res1["response"])

        # 2. Ask name
        res2 = self.engine.process_message("What is my name?")
        self.assertEqual(res2["intent"], "user_name")
        self.assertIn("Chinthani", res2["response"])

    def test_unknown_fallback(self):
        res = self.engine.process_message("xyz random question 123 999")
        self.assertEqual(res["intent"], "unknown")
        self.assertTrue(len(res["response"]) > 10)

    def test_commands(self):
        res_help = self.engine.process_message("/help")
        self.assertTrue(res_help["is_command"])
        self.assertIn("/help", res_help["response"])

        res_time = self.engine.process_message("/time")
        self.assertTrue(res_time["is_command"])

        res_date = self.engine.process_message("/date")
        self.assertTrue(res_date["is_command"])

        res_calc = self.engine.process_message("/calc 12 * 12")
        self.assertTrue(res_calc["is_command"])
        self.assertIn("144", res_calc["response"])


if __name__ == "__main__":
    unittest.main()
