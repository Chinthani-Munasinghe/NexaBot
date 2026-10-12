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
    MAX_RESULT_DIGITS = 100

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
        except Exception as e:
            return False, f"Invalid math expression ({str(e)})."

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
    def extract_and_evaluate(cls, text: str) -> Optional[Tuple[str, str]]:
        """
        Attempts to detect and evaluate a mathematical expression embedded in user input.
        
        Examples handled:
        - "2 + 5"
        - "what is 10 * 4"
        - "calculate 100 / 5"
        - "can you solve 25 - 7?"
        - "2 ** 3"
        - "(15 + 5) * 3"
        
        Returns:
            Tuple[str, str]: (Expression, Result) if successful, otherwise None.
        """
        # Strip conversational prefixes
        cleaned = text.strip().lower()
        cleaned = re.sub(r"^(?:can you\s+)?(?:please\s+)?(?:calculate|solve|what is|what's|evaluate)\s+", "", cleaned)
        cleaned = re.sub(r"[\?\.!\s]+$", "", cleaned)
        cleaned = cleaned.strip()

        # If it looks like a math expression with at least one operator and numbers
        # Require at least one math operator: +, -, *, /, %, ^
        if re.search(r"[\+\-\*\/\%\^]", cleaned) and re.search(r"\d", cleaned):
            success, result = cls.evaluate(cleaned)
            if success:
                return cleaned, result

        return None
