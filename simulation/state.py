from dataclasses import dataclass
from enum import Enum


#aracın olabileceği durumlar
class FlightMode(str, Enum):
    IDLE = "IDLE"            # Yerde, motor kapalı
    TAKEOFF = "TAKEOFF"      # Kalkış manevrası sırasında (anlık)
    AIRBORNE = "AIRBORNE"    # Havada, sabit uçuş
    LANDING = "LANDING"      # İniş manevrası sırasında (anlık)
    RETURNING = "RETURNING"  # Eve dönüş manevrası sırasında (anlık)

# aracın o anki tüm durumunu tek bir nesnede topluyor
@dataclass
class SimulationState:
    x: float = 0.0
    y: float = 0.0
    altitude: float = 0.0
    battery: float = 100.0
    mode: FlightMode = FlightMode.IDLE
    in_air: bool = False
    home_x: float = 0.0
    home_y: float = 0.0

    #LLM'e telemetri olarak göndereceğiz (JSON bekliyor.)
    def to_dict(self) -> dict:
        return {
            "x": round(self.x, 2),
            "y": round(self.y, 2),
            "altitude": round(self.altitude, 2),
            "battery": round(self.battery, 2),
            "mode": self.mode.value,
            "in_air": self.in_air,
            "home": [self.home_x, self.home_y],
        }