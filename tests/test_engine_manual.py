"""
LLM ve güvenlik katmanı olmadan, motor
mantığının doğru çalıştığını manuel senaryolarla kontrol eder.
"""

import sys
from pathlib import Path

#test_engine_manual.py -> tests -> IHAPILOTASISTAN
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from simulation.engine import SimulationEngine  # noqa: E402

def check(condition: bool, label: str) -> None:
    status = "OK " if condition else "FAIL"
    print(f"[{status}] {label}")
    assert condition, label

def main() -> None:
    eng = SimulationEngine()

    # Başlangıç durumu
    check(eng.state.in_air is False, "Başlangıçta yerde")
    check(eng.state.battery == 100.0, "Başlangıç bataryası %100")

    r = eng.takeoff(10)
    check(r.success, "İlk kalkış başarılı")
    check(eng.state.in_air is True, "Kalkış sonrası havada")
    check(eng.state.altitude == 10, "İrtifa 10m")

    r2 = eng.takeoff(20)
    check(r2.success is False, "Havadayken ikinci kalkış reddedildi")

    tel = eng.get_telemetry()
    check(tel.state["in_air"] is True, "Telemetri güncel durumu yansıtıyor")

    r3 = eng.go_to(50, 30, 15)
    check(r3.success, "go_to başarılı")
    check(eng.state.x == 50 and eng.state.y == 30, "Konum güncellendi")

    r4 = eng.return_to_home()
    check(r4.success, "Eve dönüş başarılı")
    check(eng.state.in_air is False, "Eve dönüş sonunda yerde")
    check(eng.state.x == 0 and eng.state.y == 0, "Home konumuna dönüldü")

    r5 = eng.land()
    check(r5.success is False, "Yerdeyken iniş reddedildi")

    check(eng.state.battery < 100.0, f"Batarya düştü: {eng.state.battery}")

    print("\nTüm manuel senaryolar geçti.")


if __name__ == "__main__":
    main()