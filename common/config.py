from dataclasses import dataclass
import math

@dataclass(frozen=True)
class SimulationConfig:
    season_count: int = 10000
    regular_first_carryover_rate: float = 0.5
    semifinal_first_carryover_rate: float = 0.5
    seed: int | None = 1

    def __post_init__(self):
        if (
            isinstance(self.season_count, bool)
            or not isinstance(self.season_count, int)
            or self.season_count <= 0
        ):
            raise ValueError("試行回数は1以上の整数とする")

        regular_first_carryover_rate = self.regular_first_carryover_rate
        semifinal_first_carryover_rate = self.semifinal_first_carryover_rate

        if (
            (not math.isfinite(regular_first_carryover_rate) or regular_first_carryover_rate < 0)
            or (not math.isfinite(semifinal_first_carryover_rate) or semifinal_first_carryover_rate < 0)
        ):
            raise ValueError("持越率は0以上の有限値とする")
        