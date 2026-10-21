"""
Safe mathematical expression evaluator using Python's Abstract Syntax Tree (ast).
Guarantees security by completely avoiding unrestricted eval().
Only arithmetic operators, numbers, and parentheses are parsed and evaluated.
"""

import ast
import operator
import re
from typing import Optional, Tuple, Union


class SafeCalculator:
    """
    Evaluates arithmetic expressions safely using AST node traversal.
    Whitelists only safe numerical operations and guards against
    arbitrary code execution, recursion issues, and numerical overflow.
    """

    # Mapping supported AST binary operators to standard operator functions
    _OPERATORS = {
        ast.Add: operator.add,
        ast.Sub: operator.sub,
        ast.Mult: operator.mul,
        ast.Div: operator.truediv,
        ast.FloorDiv: operator.floordiv,
        ast.Mod: operator.mod,
        ast.Pow: operator.pow,
    }

    # Mapping supported AST unary operators
    _UNARY_OPERATORS = {
        ast.UAdd: operator.pos,
        ast.USub: operator.neg,
    }

    # Maximum power exponent to prevent denial-of-service via huge numbers
    MAX_EXPONENT = 1000

    @classmethod
    def evaluate(cls, expression: str) -> Tuple[bool, str]:
        """
        Safely evaluates an arithmetic expression.
        
        Returns:
            Tuple[bool, str]: (Success boolean, result string or error message)
        """
        clean_expr = expression.strip()
        if not clean_expr:
            return False, "Empty expression."

        # Replace caret '^' with standard Python exponentiation '**'
        clean_expr = clean_expr.replace("^", "**")

        # Basic character check: allow only digits, operators, dots, parentheses, and spaces
        if not re.match(r"^[\d\s\+\-\*\/\%\(\)\.]+$", clean_expr):
            return False, "Expression contains invalid characters."

        # Must contain at least one digit
        if not re.search(r"\d", clean_expr):
            return False, "Expression must contain numbers."

        try:
            tree = ast.parse(clean_expr, mode="eval")
            result = cls._eval_node(tree.body)

            # Check for excessive result length
            if isinstance(result, (int, float)):
                if abs(result) > 1e100:
                    return True, f"{result:.4e} (scientific notation)"
                # Format float with integer representation if it's a whole number
                if isinstance(result, float) and result.is_integer():
                    return True, str(int(result))
                if isinstance(result, float):
                    # Round nicely up to 6 decimal places if needed
                    formatted = f"{result:.6f}".rstrip("0").rstrip(".")
                    return True, formatted
                return True, str(result)
            return False, "Unable to compute result."

        except ZeroDivisionError:
            return False, "Error: Division by zero is undefined."
        except OverflowError:
            return False, "Error: Calculation resulted in numerical overflow."
        except ValueError as ve:
            return False, f"Error: {ve}"
        except Exception:
            return False, "Invalid math expression syntax."

    @classmethod
    def _eval_node(cls, node: ast.AST) -> Union[int, float]:
        """Recursively evaluates only whitelisted AST nodes."""
        # Numbers (ast.Constant in Python 3.8+)
        if isinstance(node, ast.Constant):
            if isinstance(node.value, (int, float)):
                return node.value
            raise ValueError(f"Unsupported constant type: {type(node.value).__name__}")

        # Binary operations: a + b, a * b, etc.
        if isinstance(node, ast.BinOp):
            left = cls._eval_node(node.left)
            right = cls._eval_node(node.right)
            op_type = type(node.op)

            if op_type not in cls._OPERATORS:
                raise ValueError(f"Operator '{op_type.__name__}' is not permitted.")

            # Safety guard against extreme power exponent
            if op_type is ast.Pow:
                if abs(right) > cls.MAX_EXPONENT:
                    raise ValueError(f"Exponent exceeds safe limit ({cls.MAX_EXPONENT}).")
                if abs(left) > 1000 and right > 100:
                    raise ValueError("Calculation exceeds safe complexity.")

            return cls._OPERATORS[op_type](left, right)

        # Unary operations: +a, -a
        if isinstance(node, ast.UnaryOp):
            operand = cls._eval_node(node.operand)
            op_type = type(node.op)
            if op_type not in cls._UNARY_OPERATORS:
                raise ValueError(f"Unary operator '{op_type.__name__}' is not permitted.")
            return cls._UNARY_OPERATORS[op_type](operand)

        raise ValueError(f"Unsafe operation node detected: {type(node).__name__}")

    @classmethod
    def process_calculation_request(cls, text: str) -> Tuple[bool, Optional[str], Optional[str]]:
        """
        Detects if input is a calculation request (either direct expression or natural language).
        
        Returns:
            Tuple[bool, Optional[str], Optional[str]]:
                - is_calc_intent: bool (True if this was intended as a calculation)
                - expression_or_error: Optional[str] (clean expr on success, error message on failure)
                - result: Optional[str] (computed answer on success, None on failure)
        """
        raw = text.strip()
        lowered = raw.lower()

        # Calculation trigger prefixes
        calc_prefixes = [
            r"^(?:can you\s+)?(?:please\s+)?calculate\s+",
            r"^(?:can you\s+)?(?:please\s+)?solve\s+",
            r"^(?:can you\s+)?(?:please\s+)?evaluate\s+",
            r"^(?:can you\s+)?(?:please\s+)?compute\s+",
            r"^what is\s+",
            r"^what's\s+",
            r"^how much is\s+",
        ]

        has_prefix = False
        candidate = lowered

        for pref in calc_prefixes:
            match = re.search(pref, lowered)
            if match:
                has_prefix = True
                candidate = lowered[match.end():].strip()
                break

        # Clean trailing punctuation
        candidate = re.sub(r"[\?\.!\s]+$", "", candidate).strip()

        # Check for word-based operators like 'plus', 'minus', 'times', 'divided by'
        word_operators = {
            r"\bplus\b": "+",
            r"\bminus\b": "-",
            r"\btimes\b": "*",
            r"\bmultiplied by\b": "*",
            r"\bdivided by\b": "/",
            r"\bover\b": "/",
            r"\bto the power of\b": "**",
        }
        for w_pat, w_sym in word_operators.items():
            candidate = re.sub(w_pat, w_sym, candidate)

        # Check if the candidate contains mathematical operators and digits
        has_math_chars = bool(re.search(r"[\+\-\*\/\%\^]", candidate) and re.search(r"\d", candidate))

        # 1. If explicit calculation prefix was used:
        if has_prefix:
            # If the user asked "what is your name", "what is today's date", "what is pychat" etc.,
            # ignore it so intent matcher handles general conversation!
            non_math_queries = ["your name", "today", "date", "time", "pychat", "nexabot", "ai", "python", "weather", "this app"]
            if any(nm in candidate for nm in non_math_queries):
                return False, None, None

            # Attempt evaluation
            success, res = cls.evaluate(candidate)
            if success:
                return True, candidate, res
            else:
                # User clearly intended a calculation but expression was invalid
                error_msg = (
                    "🤖 I couldn't calculate that expression.\n"
                    "Please try something like: 25 + 10 or 100 / 4"
                )
                return True, error_msg, None

        # 2. Direct mathematical expression without prefix (e.g. "2 + 5", "100 / 4", "2 ** 5")
        if has_math_chars:
            success, res = cls.evaluate(candidate)
            if success:
                return True, candidate, res

        return False, None, None

    @classmethod
    def extract_and_evaluate(cls, text: str) -> Optional[Tuple[str, str]]:
        """
        Legacy compatibility helper.
        Returns (expression, result) if valid calculation, else None.
        """
        is_calc, expr_or_err, res = cls.process_calculation_request(text)
        if is_calc and res is not None:
            return expr_or_err, res
        return None
