"""
Automated unit tests for NexaBot – Offline Python Assistant.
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
        # Phase 10 required test cases:
        # 2 + 5
        ok, res = SafeCalculator.evaluate("2 + 5")
        self.assertTrue(ok)
        self.assertEqual(res, "7")

        # 10 - 4
        ok, res = SafeCalculator.evaluate("10 - 4")
        self.assertTrue(ok)
        self.assertEqual(res, "6")

        # 5 * 8
        ok, res = SafeCalculator.evaluate("5 * 8")
        self.assertTrue(ok)
        self.assertEqual(res, "40")

        # 100 / 4
        ok, res = SafeCalculator.evaluate("100 / 4")
        self.assertTrue(ok)
        self.assertEqual(res, "25")

        # 2 ** 5
        ok, res = SafeCalculator.evaluate("2 ** 5")
        self.assertTrue(ok)
        self.assertEqual(res, "32")

    def test_caret_exponent(self):
        ok, res = SafeCalculator.evaluate("2 ^ 5")
        self.assertTrue(ok)
        self.assertEqual(res, "32")

    def test_order_of_operations_and_parentheses(self):
        ok, res = SafeCalculator.evaluate("(10 + 5) * 2")
        self.assertTrue(ok)
        self.assertEqual(res, "30")

    def test_division_by_zero(self):
        ok, res = SafeCalculator.evaluate("50 / 0")
        self.assertFalse(ok)
        self.assertIn("Division by zero", res)

    def test_security_rejections(self):
        ok, res = SafeCalculator.evaluate("__import__('os').system('dir')")
        self.assertFalse(ok)

        ok, res = SafeCalculator.evaluate("exit()")
        self.assertFalse(ok)

        ok, res = SafeCalculator.evaluate("a + b")
        self.assertFalse(ok)

    def test_natural_calculation_requests(self):
        # calculate 25 + 30
        is_calc, expr, ans = SafeCalculator.process_calculation_request("calculate 25 + 30")
        self.assertTrue(is_calc)
        self.assertEqual(ans, "55")

        # what is 50 * 2?
        is_calc, expr, ans = SafeCalculator.process_calculation_request("what is 50 * 2?")
        self.assertTrue(is_calc)
        self.assertEqual(ans, "100")

        # word-based operators
        is_calc, expr, ans = SafeCalculator.process_calculation_request("calculate 20 plus 15")
        self.assertTrue(is_calc)
        self.assertEqual(ans, "35")

    def test_invalid_calculation_graceful_handling(self):
        is_calc, err_msg, ans = SafeCalculator.process_calculation_request("calculate invalid_expression")
        self.assertTrue(is_calc)
        self.assertIsNone(ans)
        self.assertIn("couldn't calculate that expression", err_msg)


class TestMemory(unittest.TestCase):
    def setUp(self):
        self.memory = ConversationMemory()

    def test_name_extraction(self):
        # Phase 8 required test cases:
        name = self.memory.extract_name_introduction("My name is Chinthani.")
        self.assertEqual(name, "Chinthani")

        name2 = self.memory.extract_name_introduction("call me Alex")
        self.assertEqual(name2, "Alex")

        name3 = self.memory.extract_name_introduction("I am Sarah")
        self.assertEqual(name3, "Sarah")

        name4 = self.memory.extract_name_introduction("My name's Chinthani Munasinghe")
        self.assertEqual(name4, "Chinthani Munasinghe")

    def test_name_inquiry(self):
        self.assertTrue(self.memory.is_asking_for_user_name("What is my name?"))
        self.assertTrue(self.memory.is_asking_for_user_name("what's my name"))
        self.assertTrue(self.memory.is_asking_for_user_name("who am i"))
        self.assertTrue(self.memory.is_asking_for_user_name("do you remember my name?"))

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

    def test_greetings(self):
        # Phase 8 greetings:
        greetings = [
            "hello",
            "hi",
            "hey",
            "good morning",
            "good afternoon",
            "good evening",
        ]
        for msg in greetings:
            res = self.engine.process_message(msg)
            self.assertEqual(res["intent"], "greeting", f"Failed for {msg}")
            self.assertTrue(len(res["response"]) > 0)

    def test_general_conversation(self):
        # Phase 8 general conversation:
        # how are you?
        res1 = self.engine.process_message("how are you?")
        self.assertEqual(res1["intent"], "how_are_you")

        # who are you?
        res2 = self.engine.process_message("who are you?")
        self.assertEqual(res2["intent"], "bot_name")
        self.assertIn("NexaBot", res2["response"])

        # what is your name?
        res3 = self.engine.process_message("what is your name?")
        self.assertEqual(res3["intent"], "bot_name")
        self.assertIn("NexaBot", res3["response"])

        # what can you do?
        res4 = self.engine.process_message("what can you do?")
        self.assertIn(res4["intent"], ["help", "capabilities"])

    def test_user_name_memory_flow(self):
        # 1. Introduce
        res1 = self.engine.process_message("My name is Chinthani.")
        self.assertEqual(res1["intent"], "introduce_name")
        self.assertIn("Chinthani", res1["response"])

        # 2. Ask name
        res2 = self.engine.process_message("What is my name?")
        self.assertEqual(res2["intent"], "user_name")
        self.assertIn("Chinthani", res2["response"])

    def test_calculator_flow(self):
        # 2 + 5
        r1 = self.engine.process_message("2 + 5")
        self.assertEqual(r1["intent"], "calculator")
        self.assertIn("7", r1["response"])

        # 10 - 4
        r2 = self.engine.process_message("10 - 4")
        self.assertEqual(r2["intent"], "calculator")
        self.assertIn("6", r2["response"])

        # 5 * 8
        r3 = self.engine.process_message("5 * 8")
        self.assertEqual(r3["intent"], "calculator")
        self.assertIn("40", r3["response"])

        # 100 / 4
        r4 = self.engine.process_message("100 / 4")
        self.assertEqual(r4["intent"], "calculator")
        self.assertIn("25", r4["response"])

        # 2 ** 5
        r5 = self.engine.process_message("2 ** 5")
        self.assertEqual(r5["intent"], "calculator")
        self.assertIn("32", r5["response"])

        # calculate 25 + 30
        r6 = self.engine.process_message("calculate 25 + 30")
        self.assertEqual(r6["intent"], "calculator")
        self.assertIn("55", r6["response"])

        # what is 50 * 2?
        r7 = self.engine.process_message("what is 50 * 2?")
        self.assertEqual(r7["intent"], "calculator")
        self.assertIn("100", r7["response"])

        # Invalid expression
        r8 = self.engine.process_message("calculate foo + bar")
        self.assertEqual(r8["intent"], "calculator_error")
        self.assertIn("couldn't calculate that expression", r8["response"])

    def test_commands(self):
        # /help
        res_help = self.engine.process_message("/help")
        self.assertTrue(res_help["is_command"])
        self.assertIn("/help", res_help["response"])

        # /time
        res_time = self.engine.process_message("/time")
        self.assertTrue(res_time["is_command"])
        self.assertIn("time:", res_time["response"].lower())

        # /date
        res_date = self.engine.process_message("/date")
        self.assertTrue(res_date["is_command"])
        self.assertIn("date:", res_date["response"].lower())

        # /clear
        res_clear = self.engine.process_message("/clear")
        self.assertEqual(res_clear["action"], "clear")

        # /about
        res_about = self.engine.process_message("/about")
        self.assertEqual(res_about["action"], "about")
        self.assertIn("NexaBot", res_about["response"])

        # /exit
        res_exit = self.engine.process_message("/exit")
        self.assertEqual(res_exit["action"], "exit")

        # /calc
        res_calc = self.engine.process_message("/calc 100 / 4")
        self.assertTrue(res_calc["is_command"])
        self.assertIn("25", res_calc["response"])

    def test_creator_intent(self):
        # Query: who build this
        res1 = self.engine.process_message("who build this")
        self.assertEqual(res1["intent"], "creator")
        self.assertIn("Chinthani Munasinghe build this", res1["response"])

        # Query: who built this
        res2 = self.engine.process_message("who built this")
        self.assertEqual(res2["intent"], "creator")
        self.assertIn("Chinthani Munasinghe build this", res2["response"])

        # Query: who build you
        res3 = self.engine.process_message("who build you")
        self.assertEqual(res3["intent"], "creator")
        self.assertIn("Chinthani Munasinghe", res3["response"])

    def test_smart_fallback(self):
        res = self.engine.process_message("abracadabra non-existent phrase 987")
        self.assertEqual(res["intent"], "unknown")
        self.assertIn("not sure how to answer", res["response"])
        self.assertIn("/help", res["response"])


if __name__ == "__main__":
    unittest.main()
