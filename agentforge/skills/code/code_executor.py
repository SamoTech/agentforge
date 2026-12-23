"""Compatibility import for the maintained subprocess executor."""
from agentforge.skills.catalog.code_executor import CodeExecutorSkill
from agentforge.skills.registry import register

register(CodeExecutorSkill)

__all__ = ["CodeExecutorSkill"]
