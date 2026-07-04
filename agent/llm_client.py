import os
import time

from dataclasses import dataclass
from typing import Optional

from dotenv import load_dotenv
from google import genai
from google.genai import types
from google.genai import errors as genai_errors

from tools.schemas import ALL_TOOLS

load_dotenv(override=True)

client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
MODEL_NAME = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")


@dataclass
class LLMDecision:
    wants_tool: bool
    tool_name: Optional[str]
    tool_args: Optional[dict]
    text_response: Optional[str]


def ask_llm(user_command: str, telemetry: dict, max_retries: int = 3) -> types.GenerateContentResponse:
    system_instruction = (
        "Sen bir İHA pilot asistanısın. Kullanıcının doğal dil komutunu "
        "yorumlayıp, elindeki araçlardan uygun olanı çağır. Komut belirsizse "
        "(gerekli parametre eksikse) veya güvensizse hiçbir araç çağırma; "
        "bunun yerine kullanıcıya normal metinle açıklama iste."
    )
    contents = f"Güncel telemetri: {telemetry}\n\nKullanıcı komutu: {user_command}"

    for attempt in range(max_retries):
        try:
            return client.models.generate_content(
                model=MODEL_NAME,
                contents=contents,
                config=types.GenerateContentConfig(
                    system_instruction=system_instruction,
                    tools=[types.Tool(function_declarations=ALL_TOOLS)],
                    temperature=0.2,
                ),
            )
        except genai_errors.ClientError as e:
            is_rate_limit = getattr(e, "code", None) == 429
            is_daily_quota = is_rate_limit and "PerDay" in str(e)

            if is_daily_quota:
                raise RuntimeError(
                    "Günlük Gemini API kotası doldu (gemini-2.5-flash için 20 istek/gün). "
                    "Tekrar denemek yardımcı olmaz; kota gece sıfırlanır."
                ) from e

            if is_rate_limit and attempt < max_retries - 1:
                wait = 15 * (attempt + 1)
                print(f"[uyarı] Dakikalık oran sınırına takıldı, {wait}s bekleniyor... ({attempt + 1}/{max_retries})")
                time.sleep(wait)
            else:
                raise

def interpret_response(response: types.GenerateContentResponse) -> LLMDecision:
    parts = response.candidates[0].content.parts

    for part in parts:
        if part.function_call is not None:
            return LLMDecision(
                wants_tool=True,
                tool_name=part.function_call.name,
                tool_args=dict(part.function_call.args),
                text_response=None,
            )

    return LLMDecision(
        wants_tool=False,
        tool_name=None,
        tool_args=None,
        text_response=response.text,
    )