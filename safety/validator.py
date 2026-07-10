"""
LLM'in önerdiği araç çağrısını, tamamen deterministik kurallarla denetleyen
güvenlik katmanı. Kabul/red kararı verir; reddederse hangi kuralın neden
uygulandığını da (rule_name + explanation) döndürür.
"""

from dataclasses import dataclass
from typing import Optional

MAX_ALTITUDE = 120.0
MIN_ALTITUDE = 1.0


@dataclass
class ValidationResult:
    accepted: bool
    reason: str
    rule_name: Optional[str] = None
    explanation: Optional[str] = None


def validate(tool_name: str, params: dict, current_state: dict) -> ValidationResult:
    if tool_name == "takeoff":
        return _validate_takeoff(params)
    if tool_name == "go_to":
        return _validate_go_to(params)
    if tool_name in ("land", "return_to_home", "get_telemetry"):
        return ValidationResult(True, "Parametre gerektirmeyen güvenli işlem.")
    return ValidationResult(
        False,
        f"Tanınmayan araç: '{tool_name}'.",
        rule_name="UNKNOWN_TOOL",
        explanation=(
            f"'{tool_name}' işlemi, sistemin tanımlı araç listesinde bulunmuyor. "
            f"Yalnızca önceden tanımlı ve doğrulanmış araçlar çalıştırılabilir; bu, "
            f"beklenmeyen veya güvensiz işlemlerin önüne geçen bir kısıtlamadır."
        ),
    )


def _validate_takeoff(params: dict) -> ValidationResult:
    altitude = params.get("target_altitude")

    if altitude is None:
        return ValidationResult(
            False,
            "target_altitude parametresi eksik.",
            rule_name="MISSING_PARAMETER",
            explanation=(
                "Kalkış komutu için hedef irtifa zorunlu bir parametredir. "
                "Belirtilmediği için sistem varsayım yapmak yerine komutu reddeder "
                "— bu, istenmeyen bir irtifaya çıkışı önleyen bir güvenlik davranışıdır."
            ),
        )

    if not isinstance(altitude, (int, float)):
        return ValidationResult(
            False,
            "target_altitude sayısal olmalı.",
            rule_name="INVALID_TYPE",
            explanation=(
                "Hedef irtifa sayısal bir değer olmalıdır. Sayısal olmayan bir değer, "
                "güvenli bir irtifa hesaplaması yapılmasını engellediği için reddedilir."
            ),
        )

    if altitude < MIN_ALTITUDE:
        return ValidationResult(
            False,
            f"İrtifa çok düşük (min {MIN_ALTITUDE}m).",
            rule_name="MIN_ALTITUDE",
            explanation=(
                f"Minimum irtifa {MIN_ALTITUDE} metredir. Çok düşük irtifa, yerdeki "
                f"engellerle çarpışma ve zemin etkisi (ground effect) riskini artırdığı "
                f"için güvensiz kabul edilir. Talep edilen {altitude}m bu sınırın altında "
                f"olduğu için reddedildi."
            ),
        )

    if altitude > MAX_ALTITUDE:
        return ValidationResult(
            False,
            f"İrtifa güvenli sınırı aşıyor (maks {MAX_ALTITUDE}m).",
            rule_name="MAX_ALTITUDE",
            explanation=(
                f"Maksimum irtifa {MAX_ALTITUDE} metre ile sınırlıdır. Bu sınır, aracın "
                f"güvenli görüş hattı (VLOS) içinde kalmasını ve hava sahası "
                f"kısıtlamalarına uyumu sağlamak için konulmuştur. Talep edilen {altitude}m "
                f"bu sınırı aştığı için komut reddedildi."
            ),
        )

    return ValidationResult(True, "Kalkış parametreleri güvenli sınırlar içinde.")


def _validate_go_to(params: dict) -> ValidationResult:
    altitude = params.get("altitude")

    if altitude is None or not isinstance(altitude, (int, float)):
        return ValidationResult(
            False,
            "altitude parametresi eksik veya geçersiz.",
            rule_name="INVALID_TYPE",
            explanation=(
                "Hedef nokta için irtifa geçerli sayısal bir değer olmalıdır. "
                "Eksik veya sayısal olmayan bir irtifa, güvenli bir uçuş hesaplaması "
                "yapılmasını engellediği için reddedilir."
            ),
        )

    if altitude < MIN_ALTITUDE:
        return ValidationResult(
            False,
            f"İrtifa çok düşük (min {MIN_ALTITUDE}m).",
            rule_name="MIN_ALTITUDE",
            explanation=(
                f"Minimum irtifa {MIN_ALTITUDE} metredir. Çok düşük irtifa, yerdeki "
                f"engellerle çarpışma ve zemin etkisi riskini artırdığı için güvensiz "
                f"kabul edilir. Talep edilen {altitude}m bu sınırın altında olduğu için "
                f"reddedildi."
            ),
        )

    if altitude > MAX_ALTITUDE:
        return ValidationResult(
            False,
            f"Hedef irtifa güvenli sınırı aşıyor (maks {MAX_ALTITUDE}m).",
            rule_name="MAX_ALTITUDE",
            explanation=(
                f"Maksimum irtifa {MAX_ALTITUDE} metre ile sınırlıdır. Bu sınır, aracın "
                f"güvenli görüş hattı (VLOS) içinde kalmasını ve hava sahası "
                f"kısıtlamalarına uyumu sağlamak için konulmuştur. Talep edilen {altitude}m "
                f"bu sınırı aştığı için komut reddedildi."
            ),
        )

    for coord in ("x", "y"):
        if coord not in params or not isinstance(params[coord], (int, float)):
            return ValidationResult(
                False,
                f"{coord} parametresi eksik veya geçersiz.",
                rule_name="INVALID_COORDINATE",
                explanation=(
                    f"Hedef nokta için {coord} koordinatı geçerli sayısal bir değer "
                    f"olmalıdır. Geçersiz koordinat, aracın tanımsız bir konuma "
                    f"yönlendirilmesini önlemek için reddedilir."
                ),
            )

    return ValidationResult(True, "Hedef nokta güvenli sınırlar içinde.")