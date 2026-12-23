"""Skill: image_analyzer — analyze images using OpenAI Vision (GPT-4o)."""
from __future__ import annotations

import base64
from pathlib import Path
from typing import ClassVar

from openai import AsyncOpenAI

from agentforge.core.config import settings
from agentforge.skills.base import BaseSkill, SkillInput, SkillOutput


class ImageAnalyzerSkill(BaseSkill):
    name = "image_analyzer"
    description = "Analyze an image (URL or local path) using GPT-4o Vision and return a description."
    category = "multimodal"
    tags: ClassVar[list[str]] = ["vision", "image", "ocr", "vqa", "gpt-4o", "describe"]
    level = "intermediate"
    input_schema: ClassVar[dict] = {
        "image": {"type": "string", "required": True, "description": "Image URL or local file path"},
        "prompt": {"type": "string", "default": "Describe this image in detail."},
        "model": {"type": "string", "default": "gpt-4o"},
    }
    output_schema: ClassVar[dict] = {
        "description": {"type": "string"},
        "tokens": {"type": "integer"},
    }

    async def handle_input(self, inp: SkillInput, /) -> SkillOutput:
        image = inp.data.get("image", "")
        prompt = inp.data.get("prompt", "Describe this image in detail.")
        model = inp.data.get("model", "gpt-4o")

        if not image:
            return SkillOutput(success=False, error="image is required")

        from openai.types.chat import ChatCompletionContentPartImageParam
        image_content: ChatCompletionContentPartImageParam
        if image.startswith("http"):
            image_content = {"type": "image_url", "image_url": {"url": image}}
        else:
            path = Path(image)
            if not path.exists():
                return SkillOutput(success=False, error=f"File not found: {image}")
            b64 = base64.b64encode(path.read_bytes()).decode()
            ext = path.suffix.lstrip(".").lower() or "jpeg"
            image_content = {"type": "image_url", "image_url": {"url": f"data:image/{ext};base64,{b64}"}}

        client = AsyncOpenAI(api_key=settings.openai_api_key)
        response = await client.chat.completions.create(
            model=model,
            messages=[{"role": "user", "content": [
                {"type": "text", "text": prompt},
                image_content,
            ]}],
            max_tokens=1000,
        )
        description = (response.choices[0].message.content or "").strip()
        return SkillOutput(
            success=True,
            data={"description": description, "tokens": (response.usage.total_tokens if response.usage else 0)},
        )
