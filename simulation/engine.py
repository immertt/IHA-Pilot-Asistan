from dataclasses import dataclass
from .state import FlightMode, SimulationState #aynı simulation paketi içinden '.'

BATTERY_DRAIN_PER_ACTION = 0.5 # her aksiyonda batarya ne kadar azalacak kontrolü

# araçtan dönecek cevabı alıyoruz, başarılı mı, mesaj ne, güncel durumu ne
@dataclass
class ToolResult:
    success: bool
    message: str
    state: dict

class SimulationEngine:
    def __init__(self) -> None:
        self.state = SimulationState()

    def reset(self) -> None:
        """Simülasyonu sıfırdan başlatır (yeni oturum)"""
        self.state = SimulationState()
        
    def get_telemetry(self) -> ToolResult:
        return ToolResult(True, "Telemetri okundu.", self.state.to_dict())

    def takeoff(self, target_altitude: float) -> ToolResult:
        if self.state.in_air:
            return ToolResult(
                False, "Araç zaten havada; tekrar kalkış yapılamaz.", self.state.to_dict()
            )
        if self.state.battery <= 10:
            return ToolResult(
                False, "Batarya seviyesi kalkış için yetersiz.", self.state.to_dict()
            )

        self.state.mode = FlightMode.TAKEOFF
        self.state.altitude = target_altitude
        self.state.in_air = True
        self.state.mode = FlightMode.AIRBORNE # havada sabit uçuş moduna aldık.
        self._drain_battery() #kalkış oldugu için bataryayı düşürüyoruz.

        return ToolResult(
            True, f"{target_altitude} metreye kalkış tamamlandı.", self.state.to_dict()
        )
    def land(self) -> ToolResult:
        if not self.state.in_air:
            return ToolResult(False, "Araç zaten yerde; iniş gereksiz.", self.state.to_dict())

        self.state.mode = FlightMode.LANDING
        self.state.altitude = 0.0
        self.state.in_air = False
        self.state.mode = FlightMode.IDLE
        self._drain_battery()

        return ToolResult(True, "İniş tamamlandı.", self.state.to_dict())

    def return_to_home(self) -> ToolResult:
        if not self.state.in_air:
            return ToolResult(
                False, "Araç havada değil; eve dönüş uygulanamaz.", self.state.to_dict()
            )

        self.state.mode = FlightMode.RETURNING
        self.state.x = self.state.home_x
        self.state.y = self.state.home_y
        self._drain_battery()

        return self.land()
    
    def go_to(self, x: float, y: float, altitude: float) -> ToolResult:
        if not self.state.in_air:
            return ToolResult(
                False, "Araç havada değil; önce kalkış yapılmalı.", self.state.to_dict()
            )

        self.state.x = x
        self.state.y = y
        self.state.altitude = altitude
        self._drain_battery()

        return ToolResult(
            True,
            f"({x}, {y}) noktasına, {altitude} metre irtifada ulaşıldı.",
            self.state.to_dict(),
        )

    def _drain_battery(self) -> None:
        self.state.battery = max(0.0, self.state.battery - BATTERY_DRAIN_PER_ACTION)

