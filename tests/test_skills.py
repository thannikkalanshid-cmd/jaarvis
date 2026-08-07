"""Unit tests for safe skill selection and execution."""

from brain.router import Intent, IntentRouter, IntentType
from intent.executor import IntentExecutor
from skills.base import BaseSkill, SkillResult
from skills.calculator import CalculatorSkill
from skills.registry import SkillRegistry
from skills.terminal import TerminalSkill


def test_calculator_evaluates_expression_without_eval() -> None:
    """Calculator returns the expected result for permitted arithmetic."""
    result = CalculatorSkill().execute(
        Intent(IntentType.GENERAL_CHAT, confidence=0.6, text="Calculate (5 * 8) - 2")
    )

    assert result.success is True
    assert result.data["result"] == 38


def test_calculator_rejects_python_code() -> None:
    """Calculator does not accept executable Python expressions."""
    intent = Intent(IntentType.GENERAL_CHAT, confidence=0.6, text="__import__('os')")

    assert CalculatorSkill().can_handle(intent) is False


def test_terminal_blocks_destructive_command() -> None:
    """Terminal rejects destructive commands without starting a process."""
    result = TerminalSkill().execute(
        Intent(IntentType.GENERAL_CHAT, confidence=0.6, text="run shutdown /s")
    )

    assert result.success is False
    assert "blocked" in result.message.lower()


def test_executor_returns_timed_structured_result() -> None:
    """Executor adds timing and selected-skill metadata to a skill outcome."""
    registry = SkillRegistry(auto_discover=False)
    registry.register(EchoSkill())
    result = IntentExecutor(registry).execute(IntentRouter().route("hello"))

    assert result.success is True
    assert result.data["skill"] == "echo"
    assert result.execution_time >= 0


class EchoSkill(BaseSkill):
    """Minimal test skill that handles every intent."""

    @property
    def name(self) -> str:
        return "echo"

    @property
    def description(self) -> str:
        return "Return a fixed result for tests."

    def can_handle(self, intent: Intent) -> bool:
        return True

    def execute(self, intent: Intent) -> SkillResult:
        return SkillResult(True, "Handled")
