"""
LLM'den gelecek olan tool_name + params'ı deterministik olarak kontrol etme.
"""

from dataclasses import dataclass

MAX_ALTITUDE = 120.0  # metre - örnek güvenli görüş hattı sınırı
MIN_ALTITUDE = 1.0

@dataclass
class ValidationResult:
    accepted: bool
    reason: str

def validate(tool_name: str, params: dict, current_state: dict) -> ValidationResult:
    if tool_name == "takeoff":
        return _validate_takeoff(params)
    if tool_name == "go_to":
        return _validate_go_to(params)
    if tool_name in ("land", "return_to_home", "get_telemetry"):
        return ValidationResult(True, "Parametre gerektirmeyen güvenli işlem.")
    return ValidationResult(False, f"Tanınmayan araç: '{tool_name}'.")


def _validate_takeoff(params: dict) -> ValidationResult:
    altitude = params.get("target_altitude")
    if altitude is None:
        return ValidationResult(False, "target_altitude parametresi eksik.")
    if not isinstance(altitude, (int, float)):
        return ValidationResult(False, "target_altitude sayısal olmalı.")
    if altitude < MIN_ALTITUDE:
        return ValidationResult(False, f"İrtifa çok düşük (min {MIN_ALTITUDE}m).")
    if altitude > MAX_ALTITUDE:
        return ValidationResult(False, f"İrtifa güvenli sınırı aşıyor (maks {MAX_ALTITUDE}m).")
    return ValidationResult(True, "Kalkış parametreleri güvenli sınırlar içinde.")


def _validate_go_to(params: dict) -> ValidationResult:
    altitude = params.get("altitude")
    if altitude is None or not isinstance(altitude, (int, float)):
        return ValidationResult(False, "altitude parametresi eksik veya geçersiz.")
    if altitude < MIN_ALTITUDE:
        return ValidationResult(False, f"İrtifa çok düşük (min {MIN_ALTITUDE}m).")
    if altitude > MAX_ALTITUDE:
        return ValidationResult(False, f"Hedef irtifa güvenli sınırı aşıyor (maks {MAX_ALTITUDE}m).")
    for coord in ("x", "y"):
        if coord not in params or not isinstance(params[coord], (int, float)):
            return ValidationResult(False, f"{coord} parametresi eksik veya geçersiz.")
    return ValidationResult(True, "Hedef nokta güvenli sınırlar içinde.")
