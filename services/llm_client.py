import anthropic
import json
from config import ANTHROPIC_API_KEY, MODEL_NAME, MAX_TOKENS


client = anthropic.AsyncAnthropic(api_key=ANTHROPIC_API_KEY)


async def chat(prompt: str, system: str = "", json_mode: bool = False) -> str:
    messages = [{"role": "user", "content": prompt}]
    system_prompt = system or "你是一个专业的舆情分析师。请用中文回答。"

    if json_mode:
        system_prompt += "\n请严格以JSON格式输出，不要包含任何其他文字。"

    response = await client.messages.create(
        model=MODEL_NAME,
        max_tokens=MAX_TOKENS,
        system=system_prompt,
        messages=messages,
    )
    return response.content[0].text


async def chat_json(prompt: str, system: str = "") -> dict:
    text = await chat(prompt, system, json_mode=True)
    text = text.strip()
    if text.startswith("```"):
        text = text.split("\n", 1)[1]
        text = text.rsplit("```", 1)[0]
    return json.loads(text)
