from __future__ import annotations

from dataclasses import dataclass
from math import exp

from app.schemas.strategy import (
    BatteryForecast,
    LapPlan,
    LiftCoastPoint,
    RegenerationZone,
    StrategyRequest,
    StrategyResponse,
    StrategySummary,
    TrackInfo,
)


@dataclass(frozen=True)
class Segment:
    name: str
    distance_m: int
    speed_kph: float
    braking_intensity: float
    acceleration_intensity: float
    elevation_grade: float = 0


@dataclass(frozen=True)
class Track:
    id: str
    name: str
    country: str
    turns: int
    character: str
    segments: tuple[Segment, ...]

    @property
    def length_km(self) -> float:
        return sum(segment.distance_m for segment in self.segments) / 1000


@dataclass(frozen=True)
class Action:
    lift: float
    regen: float


@dataclass
class Transition:
    energy_kwh: float
    recovered_kwh: float
    time_s: float
    heat_c: float
    degradation: float


TRACKS: dict[str, Track] = {
    "berlin": Track(
        "berlin",
        "Berlin Tempelhof",
        "Germany",
        15,
        "Technical, abrasive and regeneration-heavy",
        (
            Segment("Start straight", 420, 205, 0.82, 0.72),
            Segment("Turn 1 complex", 245, 112, 0.92, 0.62),
            Segment("Hangar straight", 480, 220, 0.88, 0.80),
            Segment("Turns 6–7", 280, 128, 0.74, 0.66),
            Segment("Back straight", 510, 225, 0.96, 0.84),
            Segment("Turn 10", 225, 104, 0.90, 0.58),
            Segment("Infield", 330, 132, 0.62, 0.70),
            Segment("Final corner", 260, 118, 0.78, 0.76),
        ),
    ),
    "monaco": Track(
        "monaco",
        "Monaco E-Prix",
        "Monaco",
        19,
        "Elevation changes, low-grip corners and short straights",
        (
            Segment("Sainte Dévote", 360, 188, 0.88, 0.72, 0.02),
            Segment("Beau Rivage", 430, 174, 0.42, 0.82, 0.055),
            Segment("Massenet", 290, 126, 0.70, 0.58, 0.01),
            Segment("Hairpin", 250, 78, 0.94, 0.54, -0.02),
            Segment("Tunnel", 470, 210, 0.90, 0.86, -0.01),
            Segment("Nouvelle Chicane", 260, 98, 0.96, 0.61),
            Segment("Swimming Pool", 410, 142, 0.74, 0.78),
            Segment("Rascasse", 320, 104, 0.86, 0.68),
        ),
    ),
    "london": Track(
        "london",
        "London ExCeL",
        "United Kingdom",
        20,
        "Mixed indoor-outdoor surface with frequent braking",
        (
            Segment("ExCeL straight", 390, 190, 0.84, 0.78),
            Segment("Indoor entry", 280, 108, 0.91, 0.58),
            Segment("Hall complex", 310, 96, 0.68, 0.64),
            Segment("Outdoor ramp", 260, 122, 0.60, 0.76, 0.035),
            Segment("Dock straight", 450, 202, 0.92, 0.84),
            Segment("Turn 16", 245, 102, 0.95, 0.60),
            Segment("Indoor return", 330, 112, 0.72, 0.68, -0.02),
            Segment("Final sector", 300, 124, 0.78, 0.74),
        ),
    ),
    "diriyah": Track(
        "diriyah",
        "Diriyah Street Circuit",
        "Saudi Arabia",
        21,
        "Fast, flowing and thermally demanding",
        (
            Segment("Main straight", 520, 226, 0.92, 0.86),
            Segment("Turns 1–4", 390, 148, 0.75, 0.76, 0.018),
            Segment("Fast sweepers", 560, 181, 0.55, 0.84, 0.012),
            Segment("Turn 9 braking", 280, 118, 0.94, 0.63),
            Segment("Middle sector", 470, 156, 0.68, 0.78, -0.01),
            Segment("Turn 14", 260, 106, 0.90, 0.60),
            Segment("Back straight", 590, 218, 0.96, 0.88),
            Segment("Final complex", 430, 132, 0.82, 0.74),
        ),
    ),
}

ACTIONS = tuple(
    Action(lift, regen)
    for lift in (0.0, 0.04, 0.08, 0.12)
    for regen in (0.45, 0.62, 0.78)
)


def list_tracks() -> list[TrackInfo]:
    return [_track_info(track) for track in TRACKS.values()]


def optimize_strategy(request: StrategyRequest) -> StrategyResponse:
    track = TRACKS[request.track_id]
    actions = (
        _dynamic_programming_policy(track, request)
        if request.algorithm == "dynamic_programming"
        else _heuristic_policy(track, request)
    )
    return _build_response(track, request, actions)


def _segment_transition(
    segment: Segment,
    action: Action,
    temperature_c: float,
    attack_mode: bool,
) -> Transition:
    mass_kg = 850
    gravity = 9.81
    air_density = 1.2
    drag_area = 0.72
    rolling_coefficient = 0.012
    drivetrain_efficiency = 0.91

    speed_ms = segment.speed_kph / 3.6
    drag_force = 0.5 * air_density * drag_area * speed_ms**2
    rolling_force = rolling_coefficient * mass_kg * gravity
    climbing_force = max(0, mass_kg * gravity * segment.elevation_grade)
    road_work = (
        (drag_force + rolling_force + climbing_force)
        * segment.distance_m
        / 3_600_000
        / drivetrain_efficiency
    )
    acceleration_energy = 0.055 * segment.acceleration_intensity
    attack_multiplier = 1.075 if attack_mode else 1
    lift_saving = road_work * action.lift * 1.65
    # Calibration factor represents inverter, auxiliaries and transient losses omitted
    # from the steady-state road-load equations.
    gross_energy = max(
        0.015,
        (road_work + acceleration_energy - lift_saving) * attack_multiplier * 1.24,
    )

    available_braking = 0.09 * segment.braking_intensity
    regen_temperature_factor = max(0.72, 1 - max(0, temperature_c - 38) * 0.018)
    recovered = available_braking * action.regen * regen_temperature_factor
    net_energy = max(0.008, gross_energy - recovered)

    base_time = segment.distance_m / speed_ms
    lift_time = base_time * action.lift * 0.31
    attack_gain = base_time * 0.018 if attack_mode else 0
    time_s = base_time + lift_time - attack_gain

    power_factor = (segment.speed_kph / 220) ** 2 * (1 - action.lift)
    heat = 0.018 * power_factor + 0.008 * action.regen * segment.braking_intensity
    degradation = net_energy * (1 + max(0, temperature_c - 35) * 0.035) * (1 + power_factor) * 0.000018
    return Transition(net_energy, recovered, time_s, heat, degradation)


def _dynamic_programming_policy(track: Track, request: StrategyRequest) -> list[Action]:
    total_steps = request.laps * len(track.segments)
    starting_energy = request.usable_energy_kwh * request.start_soc
    reserve = request.usable_energy_kwh * request.target_finish_soc
    energy_step = 0.1
    start_bin = round(starting_energy / energy_step)
    reserve_bin = round(reserve / energy_step)
    expected_temperature = request.ambient_temperature_c + 8

    # State value is elapsed-time objective; back-pointers reconstruct the minimum-cost path.
    states: dict[int, float] = {start_bin: 0.0}
    parents: list[dict[int, tuple[int, Action]]] = []

    for step in range(total_steps):
        lap = step // len(track.segments)
        segment = track.segments[step % len(track.segments)]
        attack_mode = lap >= request.laps - request.attack_mode_laps
        next_states: dict[int, float] = {}
        next_parents: dict[int, tuple[int, Action]] = {}

        for energy_bin, objective in states.items():
            for action in ACTIONS:
                transition = _segment_transition(segment, action, expected_temperature, attack_mode)
                consumed_bins = max(1, round(transition.energy_kwh / energy_step))
                next_bin = energy_bin - consumed_bins
                if next_bin < reserve_bin:
                    continue

                energy_pressure = max(
                    0,
                    (reserve_bin + (total_steps - step) * 1.2) - next_bin,
                )
                risk_penalty = energy_pressure * (1.2 - request.risk_tolerance) * 0.018
                thermal_penalty = transition.heat_c * max(0, expected_temperature - 34) * 0.08
                score = objective + transition.time_s + risk_penalty + thermal_penalty
                if score < next_states.get(next_bin, float("inf")):
                    next_states[next_bin] = score
                    next_parents[next_bin] = (energy_bin, action)

        if not next_states:
            return _heuristic_policy(track, request)
        # Keep a dense but bounded frontier around the best objective.
        if len(next_states) > 180:
            keep = sorted(next_states, key=next_states.get)[:180]
            next_states = {key: next_states[key] for key in keep}
            next_parents = {key: next_parents[key] for key in keep}
        states = next_states
        parents.append(next_parents)

    finish_bin = min(
        states,
        key=lambda energy_bin: states[energy_bin]
        + abs(energy_bin - reserve_bin) * (0.08 + 0.18 * request.risk_tolerance),
    )
    policy: list[Action] = []
    current_bin = finish_bin
    for step in range(total_steps - 1, -1, -1):
        previous_bin, action = parents[step][current_bin]
        policy.append(action)
        current_bin = previous_bin
    return list(reversed(policy))


def _heuristic_policy(track: Track, request: StrategyRequest) -> list[Action]:
    pressure = max(0, 0.65 - request.risk_tolerance)
    policy = []
    for lap in range(request.laps):
        for segment in track.segments:
            lift = 0.12 if segment.braking_intensity > 0.85 else 0.08 if pressure > 0.2 else 0.04
            regen = 0.78 if segment.braking_intensity > 0.8 else 0.62
            if lap >= request.laps - request.attack_mode_laps:
                lift = max(0, lift - 0.04)
            policy.append(Action(lift, regen))
    return policy


def _build_response(track: Track, request: StrategyRequest, policy: list[Action]) -> StrategyResponse:
    energy = request.usable_energy_kwh * request.start_soc
    temperature = request.ambient_temperature_c + 4
    total_recovered = 0.0
    total_used = 0.0
    total_time = 0.0
    total_degradation = 0.0
    peak_temperature = temperature
    lap_plan: list[LapPlan] = []
    lift_points: list[LiftCoastPoint] = []
    regen_totals: dict[str, list[float]] = {segment.name: [] for segment in track.segments}
    distance_starts: dict[str, int] = {}
    running_distance = 0
    for segment in track.segments:
        distance_starts[segment.name] = running_distance
        running_distance += segment.distance_m

    for lap in range(request.laps):
        lap_energy = 0.0
        lap_time = 0.0
        attack_mode = lap >= request.laps - request.attack_mode_laps
        lap_actions = policy[lap * len(track.segments) : (lap + 1) * len(track.segments)]
        for segment, action in zip(track.segments, lap_actions):
            transition = _segment_transition(segment, action, temperature, attack_mode)
            energy -= transition.energy_kwh
            lap_energy += transition.energy_kwh
            lap_time += transition.time_s
            total_recovered += transition.recovered_kwh
            total_degradation += transition.degradation
            temperature += transition.heat_c - max(0, temperature - request.ambient_temperature_c) * 0.0018
            peak_temperature = max(peak_temperature, temperature)
            regen_totals[segment.name].append(transition.recovered_kwh)

            if action.lift >= 0.08:
                baseline = _segment_transition(segment, Action(0, action.regen), temperature, attack_mode)
                lift_points.append(
                    LiftCoastPoint(
                        lap=lap + 1,
                        segment=segment.name,
                        distance_from_start_m=distance_starts[segment.name],
                        lift_percentage=round(action.lift * 100, 1),
                        energy_saved_kwh=round(max(0, baseline.energy_kwh - transition.energy_kwh), 4),
                        time_cost_s=round(max(0, transition.time_s - baseline.time_s), 3),
                    )
                )

        total_used += lap_energy
        total_time += lap_time
        soc = energy / request.usable_energy_kwh
        energy_ratio = lap_energy / max(0.01, total_used / (lap + 1))
        mode = (
            "attack"
            if attack_mode
            else "save"
            if energy_ratio < 0.97
            else "push"
            if energy_ratio > 1.035
            else "balanced"
        )
        lap_plan.append(
            LapPlan(
                lap=lap + 1,
                energy_used_kwh=round(lap_energy, 3),
                energy_remaining_kwh=round(max(0, energy), 3),
                state_of_charge=round(max(0, soc), 4),
                estimated_lap_time_s=round(lap_time, 3),
                battery_temperature_c=round(temperature, 2),
                mode=mode,
            )
        )

    reserve = request.usable_energy_kwh * request.target_finish_soc
    margin = energy - reserve
    thermal_risk = max(0, peak_temperature - 44) / 9
    energy_risk = max(0, -margin) / max(0.5, reserve)
    random_event_risk = request.safety_car_probability * 0.16
    finish_probability = 1 / (1 + exp(3.2 * (energy_risk + thermal_risk + random_event_risk - 1.15)))
    finish_probability = min(0.995, max(0.02, finish_probability))

    regeneration_zones = []
    for segment in sorted(track.segments, key=lambda item: item.braking_intensity, reverse=True)[:5]:
        values = regen_totals[segment.name]
        matching_actions = [
            policy[index]
            for index in range(len(policy))
            if track.segments[index % len(track.segments)].name == segment.name
        ]
        regeneration_zones.append(
            RegenerationZone(
                segment=segment.name,
                target_regen_percentage=round(
                    sum(action.regen for action in matching_actions) / len(matching_actions) * 100,
                    1,
                ),
                recovered_energy_per_lap_kwh=round(sum(values) / len(values), 4),
                braking_intensity=segment.braking_intensity,
            )
        )

    degradation_percentage = total_degradation * 100
    health_risk = "high" if peak_temperature > 49 else "medium" if peak_temperature > 43 else "low"
    recommended_mode = "push" if margin > 1.1 else "balanced" if margin >= 0 else "save"
    lift_points = sorted(
        lift_points,
        key=lambda point: point.energy_saved_kwh / max(0.01, point.time_cost_s),
        reverse=True,
    )[:12]

    return StrategyResponse(
        track=_track_info(track),
        summary=StrategySummary(
            total_energy_used_kwh=round(total_used, 3),
            total_recovered_kwh=round(total_recovered, 3),
            predicted_race_time_s=round(total_time, 2),
            finish_probability=round(finish_probability, 4),
            energy_margin_kwh=round(margin, 3),
            recommended_mode=recommended_mode,
            algorithm=request.algorithm,
            objective_score=round(total_time + max(0, -margin) * 180 + degradation_percentage * 8, 2),
        ),
        battery=BatteryForecast(
            finish_soc=round(max(0, energy / request.usable_energy_kwh), 4),
            peak_temperature_c=round(peak_temperature, 2),
            degradation_percentage=round(degradation_percentage, 4),
            energy_throughput_kwh=round(total_used + total_recovered, 3),
            health_risk=health_risk,
        ),
        lap_plan=lap_plan,
        lift_and_coast_points=lift_points,
        regeneration_zones=regeneration_zones,
        assumptions=[
            "Physics estimates use configurable vehicle mass, drag, rolling resistance and drivetrain efficiency.",
            "Track layouts are representative segment models, not homologated telemetry.",
            "Battery degradation is a comparative race-cycle estimate, not a state-of-health warranty prediction.",
            "Safety-car probability is included as stochastic finish-risk reserve.",
        ],
    )


def _track_info(track: Track) -> TrackInfo:
    return TrackInfo(
        id=track.id,
        name=track.name,
        country=track.country,
        length_km=round(track.length_km, 3),
        turns=track.turns,
        character=track.character,
    )
