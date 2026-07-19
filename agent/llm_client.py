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

def append_user_turn(contents: list, user_command: str, telemetry: dict) -> list:
    text = f"Güncel telemetri: {telemetry}\n\nKullanıcı komutu: {user_command}"
    contents.append(types.Content(role="user", parts=[types.Part.from_text(text=text)]))
    return contents


def call_gemini(contents: list, max_retries: int = 3) -> types.GenerateContentResponse:
    system_instruction = (
        "Sen bir İHA pilot asistanısın. Kullanıcının doğal dil komutunu yorumlayıp, "
        "elindeki araçlardan uygun olanı çağır. Komut belirsizse veya güvensizse "
        "hiçbir araç çağırma, açıklama iste. Kullanıcının isteği birden fazla adım "
        "gerektiriyorsa (örn. 'kalk ve eve dön'), adımları SIRAYLA, tek tek araç "
        "çağırarak gerçekleştir — her çağrının sonucu sana bildirilecek, ona göre "
        "bir sonraki adıma karar ver. Tüm adımlar bittiğinde normal metinle özetle. "
        "Sana gönderilen mesaj geçmişi, bu oturumdaki TÜM önceki komutları ve "
        "sonuçlarını içerir — bunu gerçek bir hafıza gibi kullan. Kullanıcı önceki "
        "bir işlemi sorarsa (örn. 'az önce ne yaptım', 'kaç metreye çıkmıştım'), "
        "'hatırlamıyorum' deme; geçmişe bakıp gerçek cevabı ver. ÖNEMLİ: eğer "
        "geçmişte gerçekten kayıtlı bir eylem yoksa, mevcut telemetriden bir "
        "geçmiş eylem UYDURMA — sadece telemetriyi bir gerçek olarak bildir ve "
        "bu oturumda henüz bir eylem gerçekleştirilmediğini açıkça belirt.""TELEMETRİ RAPORLAMA: get_telemetry aracını çağırdığında veya bir görev "
        "özetinde telemetriden bahsederken, 'durum bildirildi' gibi belirsiz "
        "ifadeler KULLANMA — dönen gerçek değerleri (konum, irtifa, batarya, mod) "
        "açıkça, sayılarla belirt. Örnek: 'Mevcut durum: (50, 20) konumunda, "
        "20 metre irtifada, batarya %98.5, havada.'"
    )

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
                raise RuntimeError("Günlük kota doldu.") from e
            if is_rate_limit and attempt < max_retries - 1:
                time.sleep(15 * (attempt + 1))
            else:
                raise


def append_function_call(contents: list, response: types.GenerateContentResponse) -> list:
    contents.append(response.candidates[0].content)
    return contents


def append_function_result(contents: list, tool_name: str, result: dict) -> list:
    part = types.Part.from_function_response(name=tool_name, response=result)
    contents.append(types.Content(role="user", parts=[part]))
    return contents