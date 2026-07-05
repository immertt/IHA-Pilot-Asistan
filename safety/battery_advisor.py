"""
Batarya seviyesine göre proaktif eve dönüş (RTH) önerisi üretir.
Bu bir GÜVENLİK KURALI değil, bir ÖNERİdir — hiçbir aracı otomatik
çalıştırmaz, sadece pilotu bilgilendirir. Karar hâlâ pilotta.
"""

BATTERY_WARNING_THRESHOLD = 20.0
BATTERY_CRITICAL_THRESHOLD = 10.0


def check_battery_warning(state: dict) -> str | None:
    if not state["in_air"]:
        return None

    battery = state["battery"]

    if battery <= BATTERY_CRITICAL_THRESHOLD:
        return f"[kritik] Batarya %{battery} — hemen eve dönüş yapmanızı öneririm."
    if battery <= BATTERY_WARNING_THRESHOLD:
        return f"[uyarı] Batarya %{battery} — eve dönüşü planlamanızı öneririm."
    return None