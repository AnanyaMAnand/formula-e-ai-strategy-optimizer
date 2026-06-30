from typing import Literal

from pydantic import BaseModel, Field, model_validator


class StrategyRequest(BaseModel):
    track_id: Literal["berlin", "monaco", "london", "diriyah"] = "berlin"
    laps: int = Field(default=28, ge=5, le=60)
    usable_energy_kwh: float = Field(default=38.5, ge=20, le=65)
    start_soc: float = Field(default=0.95, gt=0.2, le=1)
    target_finish_soc: float = Field(default=0.05, ge=0.01, le=0.2)
    ambient_temperature_c: float = Field(default=26, ge=0, le=50)
    attack_mode_laps: int = Field(default=4, ge=0, le=12)
    safety_car_probability: float = Field(default=0.12, ge=0, le=0.8)
    risk_tolerance: float = Field(default=0.5, ge=0, le=1)
    algorithm: Literal["dynamic_programming", "heuristic"] = "dynamic_programming"

    @model_validator(mode="after")
    def validate_energy_window(self):
        if self.target_finish_soc >= self.start_soc:
            raise ValueError("target_finish_soc must be below start_soc")
        if self.attack_mode_laps > self.laps:
            raise ValueError("attack_mode_laps cannot exceed laps")
        return self


class TrackInfo(BaseModel):
    id: str
    name: str
    country: str
    length_km: float
    turns: int
    character: str


class LapPlan(BaseModel):
    lap: int
    energy_used_kwh: float
    energy_remaining_kwh: float
    state_of_charge: float
    estimated_lap_time_s: float
    battery_temperature_c: float
    mode: Literal["save", "balanced", "push", "attack"]


class LiftCoastPoint(BaseModel):
    lap: int
    segment: str
    distance_from_start_m: int
    lift_percentage: float
    energy_saved_kwh: float
    time_cost_s: float


class RegenerationZone(BaseModel):
    segment: str
    target_regen_percentage: float
    recovered_energy_per_lap_kwh: float
    braking_intensity: float


class BatteryForecast(BaseModel):
    finish_soc: float
    peak_temperature_c: float
    degradation_percentage: float
    energy_throughput_kwh: float
    health_risk: Literal["low", "medium", "high"]


class StrategySummary(BaseModel):
    total_energy_used_kwh: float
    total_recovered_kwh: float
    predicted_race_time_s: float
    finish_probability: float
    energy_margin_kwh: float
    recommended_mode: Literal["save", "balanced", "push"]
    algorithm: str
    objective_score: float


class StrategyResponse(BaseModel):
    track: TrackInfo
    summary: StrategySummary
    battery: BatteryForecast
    lap_plan: list[LapPlan]
    lift_and_coast_points: list[LiftCoastPoint]
    regeneration_zones: list[RegenerationZone]
    assumptions: list[str]
