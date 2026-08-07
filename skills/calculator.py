"""Skill for safely evaluating simple arithmetic expressions."""

import ast
import logging
import operator
import re
from numbers import Real

from brain.router import Intent
from skills.base import BaseSkill, SkillResult


logger = logging.getLogger(__name__)


class CalculatorSkill(BaseSkill):
    """Evaluate numeric arithmetic using a restricted AST visitor."""

    priority = 60
    _PREFIX_PATTERN = re.compile(r"^(calculate|what is)\s+", re.IGNORECASE)
    _BINARY_OPERATORS = {
        ast.Add: operator.add,
        ast.Sub: operator.sub,
        ast.Mult: operator.mul,
        ast.Div: operator.truediv,
        ast.FloorDiv: operator.floordiv,
        ast.Mod: operator.mod,
        ast.Pow: operator.pow,
    }
    _UNARY_OPERATORS = {ast.UAdd: operator.pos, ast.USub: operator.neg}

    @property
    def name(self) -> str:
        return "calculator"

    @property
    def description(self) -> str:
        return "Safely evaluate simple arithmetic without using eval."

    def can_handle(self, intent: Intent) -> bool:
        expression = self._extract_expression(intent.text)
        return bool(expression) and bool(re.fullmatch(r"[0-9.\s+\-*/()%]+", expression))

    def execute(self, intent: Intent) -> SkillResult:
        expression = self._extract_expression(intent.text)
        if len(expression) > 100:
            return SkillResult(False, "That calculation is too long to evaluate safely.")
        try:
            value = self._evaluate(expression)
        except (ArithmeticError, SyntaxError, TypeError, ValueError) as error:
            logger.info("Calculator rejected expression: %s", expression)
            return SkillResult(False, f"I could not calculate that expression: {error}")

        logger.info("Calculated expression: %s", expression)
        return SkillResult(True, f"{expression} = {value}", {"expression": expression, "result": value})

    def _evaluate(self, expression: str) -> Real:
        parsed = ast.parse(expression, mode="eval")
        return self._evaluate_node(parsed.body)

    def _evaluate_node(self, node: ast.AST) -> Real:
        if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
            return node.value
        if isinstance(node, ast.BinOp) and type(node.op) in self._BINARY_OPERATORS:
            left = self._evaluate_node(node.left)
            right = self._evaluate_node(node.right)
            if isinstance(node.op, ast.Pow) and abs(right) > 1_000:
                raise ValueError("Exponent values must be between -1000 and 1000")
            return self._BINARY_OPERATORS[type(node.op)](left, right)
        if isinstance(node, ast.UnaryOp) and type(node.op) in self._UNARY_OPERATORS:
            return self._UNARY_OPERATORS[type(node.op)](self._evaluate_node(node.operand))
        raise ValueError("Only numeric arithmetic operators are allowed")

    def _extract_expression(self, text: str) -> str:
        return self._PREFIX_PATTERN.sub("", text.strip()).rstrip("?").strip()
