"""
LLM, validator, engine ve logger modüllerini çagırıp birbiri arasında
veri taşıma işlemi gerçekleştirir.
"""

from agent.llm_client import ask_llm, interpret_response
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

def handle_command(user_command: str) -> str:
    telemetry = engine.get_telemetry().state
    response = ask_llm(user_command, telemetry)
    decision = interpret_response(response)

    if not decision.wants_tool:
        log_entry(
            command=user_command,
            tool_name=None,
            params=None,
            validation_reason="LLM araç çağırmadı (belirsiz veya bilgi amaçlı).",
            success=True,
            result_message=decision.text_response,
        )
        return decision.text_response

    validation = validate(decision.tool_name, decision.tool_args, engine.state.to_dict())

    if not validation.accepted:
        log_entry(
            command=user_command,
            tool_name=decision.tool_name,
            params=decision.tool_args,
            validation_reason=validation.reason,
            success=False,
            result_message="Komut güvenlik kontrolünden geçemedi.",
        )
        return f"Komut reddedildi: {validation.reason}"

    tool_func = TOOL_FUNCTIONS[decision.tool_name]
    result = tool_func(**decision.tool_args)

    log_entry(
        command=user_command,
        tool_name=decision.tool_name,
        params=decision.tool_args,
        validation_reason=validation.reason,
        success=result.success,
        result_message=result.message,
    )

    return result.message