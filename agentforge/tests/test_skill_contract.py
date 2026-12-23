import asyncio

import pytest

from agentforge.skills.base import BaseSkill, SkillInput, SkillOutput
from agentforge.skills.registry import SkillRegistry


class Echo(BaseSkill):
    name = "test_echo"

    async def _execute(self, **kwargs):
        return kwargs["value"]


class Legacy(BaseSkill):
    name = "legacy_echo"

    async def handle_input(self, request: SkillInput, /) -> SkillOutput:
        return SkillOutput.ok(request.data["value"])


@pytest.mark.parametrize("skill_type", [Echo, Legacy])
def test_both_input_forms(skill_type):
    instance = skill_type()
    assert asyncio.run(instance.execute(SkillInput(data={"value": 12}))).data == 12
    assert asyncio.run(instance.execute(value=34)).data == 34
    with pytest.raises(TypeError):
        asyncio.run(instance.execute(SkillInput(), value=34))


def test_registry_export():
    registry = SkillRegistry()
    registry.register(Echo)
    assert registry.get("test_echo") is registry.get("test_echo")
    assert registry.to_openai_tools()[0]["function"]["name"] == "test_echo"


def test_failed_results():
    result = SkillOutput.fail("invalid input")
    assert not result.success
    assert result.error == "invalid input"
    assert result.data is None
