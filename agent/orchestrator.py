"""
LLM, validator, engine ve logger modüllerini çagırıp birbiri arasında
veri taşıma işlemi gerçekleştirir.
"""
from agent.llm_client import build_initial_contents, call_gemini, append_function_call, append_function_result, interpret_response
from logging_.logger import log_entry
from safety.validator import validate
from simulation.engine import SimulationEngine

engine = SimulationEngine()

TOOL_FUNCTIONS = {
    "get_telemetry": lambda **kwargs: engine.get_telemetry(),
    "takeoff": lambda **kwargs: engine.takeoff(kwargs["target_altitude"]),
    "land": lambda **kwargs: engine.land(),
    "return_to_home": lambda **kwargs: engine.return_to_home(),
    "go_to": lambda **kwargs: engine.go_to(kwargs["x"], kwargs["y"], kwargs["altitude"]),
}

MAX_STEPS = 8


def handle_command(user_command: str) -> str:
    telemetry = engine.get_telemetry().state
    contents = build_initial_contents(user_command, telemetry)
    yapilan_islemler = []

    for step in range(1, MAX_STEPS + 1):
        response = call_gemini(contents)
        decision = interpret_response(response)

        if not decision.wants_tool:
            log_entry(command=user_command, tool_name=None, params=None,
                      validation_reason="LLM arac cagirmadi.", success=True,
                      result_message=decision.text_response, step=step)
            print(f"  [{step}/{MAX_STEPS}] Tamamlandı: {decision.text_response}")
            return decision.text_response

        validation = validate(decision.tool_name, decision.tool_args, engine.state.to_dict())

        if not validation.accepted:
            log_entry(command=user_command, tool_name=decision.tool_name,
                      params=decision.tool_args, validation_reason=validation.reason,
                      success=False, result_message="Guvenlik kontrolunden gecemedi.", step=step)
            msg = f"Komut reddedildi: {validation.reason}"
            print(f"  [{step}/{MAX_STEPS}] Red: {msg}")
            return msg

        tool_func = TOOL_FUNCTIONS[decision.tool_name]
        try:
            result = tool_func(**decision.tool_args)
        except Exception as e:
            log_entry(command=user_command, tool_name=decision.tool_name,
                      params=decision.tool_args, validation_reason=validation.reason,
                      success=False, result_message=f"Beklenmeyen hata: {e}", step=step)
            return f"Araç çalıştırılırken beklenmeyen bir hata oluştu: {e}"

        log_entry(command=user_command, tool_name=decision.tool_name,
                  params=decision.tool_args, validation_reason=validation.reason,
                  success=result.success, result_message=result.message, step=step)
        print(f"  [{step}/{MAX_STEPS}] {decision.tool_name} -> {result.message}")
        yapilan_islemler.append(result.message)

        contents = append_function_call(contents, response)
        contents = append_function_result(
            contents, decision.tool_name,
            {"success": result.success, "message": result.message, "state": result.state},
        )

    ozet = " ".join(yapilan_islemler)
    return f"Maksimum adım sayısına ulaşıldı (LLM son onayı veremedi). Tamamlanan işlemler: {ozet}"