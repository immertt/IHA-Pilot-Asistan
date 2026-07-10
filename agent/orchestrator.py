"""
LLM, validator, engine ve logger modüllerini çağırıp aralarında veri taşır.
Çok adımlı planlama, konuşma hafızası, batarya önerisi ve red açıklaması içerir.
"""
from agent.llm_client import (
    append_user_turn, call_gemini, append_function_call,
    append_function_result, interpret_response,
)
from logging_.logger import log_entry
from safety.validator import validate
from safety.battery_advisor import check_battery_warning
from simulation.engine import SimulationEngine


MAX_STEPS = 8
MAX_HISTORY_ENTRIES = 40

conversation_history: list = []
last_rejection: dict | None = None

engine = SimulationEngine()


TOOL_FUNCTIONS = {
    "get_telemetry": lambda **kwargs: engine.get_telemetry(),
    "takeoff": lambda **kwargs: engine.takeoff(kwargs["target_altitude"]),
    "land": lambda **kwargs: engine.land(),
    "return_to_home": lambda **kwargs: engine.return_to_home(),
    "go_to": lambda **kwargs: engine.go_to(kwargs["x"], kwargs["y"], kwargs["altitude"]),
}

### "neden" sorusunu tanıyan kalıplar
WHY_KEYWORDS = ("neden", "niye", "niçin", "sebep", "açıkla", "gerekçe")

def reset_session() -> None:
    global last_rejection
    conversation_history.clear()
    engine.reset()
    last_rejection = None
    print("[bilgi] Oturum sıfırlandı: hafıza, simülasyon ve son red temizlendi.")

def _finalize(message: str) -> str:
    warning = check_battery_warning(engine.state.to_dict())
    if warning:
        return f"{message}\n\n{warning}"
    return message

def handle_command(user_command: str) -> str:
    global last_rejection
    # "neden" modu: son reddi kod tabanlı açıkla (LLM'e gitmeden)
    temiz = user_command.strip().lower()
    if last_rejection is not None and any(k in temiz for k in WHY_KEYWORDS):
        return (
            f"Son reddedilen komut: \"{last_rejection['command']}\"\n"
            f"Uygulanan kural: {last_rejection['rule_name']}\n\n"
            f"{last_rejection['explanation']}"
        )

    if len(conversation_history) > MAX_HISTORY_ENTRIES:
        conversation_history.clear()
        print("[bilgi] Konuşma geçmişi çok uzadı, hafıza otomatik sıfırlandı.")

    telemetry = engine.get_telemetry().state
    append_user_turn(conversation_history, user_command, telemetry)

    for step in range(1, MAX_STEPS + 1):
        response = call_gemini(conversation_history)
        decision = interpret_response(response)

        if not decision.wants_tool:
            append_function_call(conversation_history, response)
            log_entry(command=user_command, tool_name=None, params=None,
                      validation_reason="LLM arac cagirmadi.", success=True,
                      result_message=decision.text_response, step=step)
            print(f"  [{step}/{MAX_STEPS}] Tamamlandı: {decision.text_response}")
            return _finalize(decision.text_response)

        validation = validate(decision.tool_name, decision.tool_args, engine.state.to_dict())

        if not validation.accepted:
            last_rejection = {                ### YENİ: son reddi hafızaya al
                "command": user_command,
                "reason": validation.reason,
                "rule_name": validation.rule_name,
                "explanation": validation.explanation,
            }

            append_function_call(conversation_history, response)
            append_function_result(conversation_history, decision.tool_name,
                                    {"success": False, "message": validation.reason})
            log_entry(command=user_command, tool_name=decision.tool_name,
                      params=decision.tool_args, validation_reason=validation.reason,
                      success=False, result_message="Guvenlik kontrolunden gecemedi.", step=step)
            msg = f"Komut reddedildi: {validation.reason}"
            print(f"  [{step}/{MAX_STEPS}] Red: {msg}")
            return _finalize(msg)

        tool_func = TOOL_FUNCTIONS[decision.tool_name]
        try:
            result = tool_func(**decision.tool_args)
        except Exception as e:
            append_function_call(conversation_history, response)
            append_function_result(conversation_history, decision.tool_name,
                                    {"success": False, "message": f"Beklenmeyen hata: {e}"})
            log_entry(command=user_command, tool_name=decision.tool_name,
                      params=decision.tool_args, validation_reason=validation.reason,
                      success=False, result_message=f"Beklenmeyen hata: {e}", step=step)
            return _finalize(f"Araç çalıştırılırken beklenmeyen bir hata oluştu: {e}")

        log_entry(command=user_command, tool_name=decision.tool_name,
                  params=decision.tool_args, validation_reason=validation.reason,
                  success=result.success, result_message=result.message, step=step)
        print(f"  [{step}/{MAX_STEPS}] {decision.tool_name} -> {result.message}")

        append_function_call(conversation_history, response)
        append_function_result(conversation_history, decision.tool_name,
                                {"success": result.success, "message": result.message, "state": result.state})

    return _finalize("Maksimum adım sayısına ulaşıldı, görev tamamlanamadı.")