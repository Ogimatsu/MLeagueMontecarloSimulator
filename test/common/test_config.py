import pytest

from common.config import SimulationConfig


def test_default_config():
    """引数を省略した場合はデフォルトの設定を使用する。"""
    config = SimulationConfig()

    assert config.season_count == 10000
    assert config.regular_first_carryover_rate == 0.5
    assert config.semifinal_first_carryover_rate == 0.5
    assert config.seed == 1


def test_explicit_config():
    """明示的に指定した設定値を保持する。"""
    config = SimulationConfig(
        season_count=2,
        regular_first_carryover_rate=0.8,
        semifinal_first_carryover_rate=0.6,
        seed=42,
    )

    assert config.season_count == 2
    assert config.regular_first_carryover_rate == 0.8
    assert config.semifinal_first_carryover_rate == 0.6
    assert config.seed == 42


@pytest.mark.parametrize("season_count", [1, 10000])
def test_valid_season_count(season_count):
    """試行回数は1以上の整数を受け付ける。"""
    config = SimulationConfig(season_count=season_count)

    assert config.season_count == season_count


@pytest.mark.parametrize("season_count", [0, -1, 1.5, 1.0, "1", None, True, False])
def test_invalid_season_count(season_count):
    """0以下、整数以外、真偽値の試行回数を拒否する。"""
    with pytest.raises(ValueError, match="^試行回数は1以上の整数とする$"):
        SimulationConfig(season_count=season_count)


@pytest.mark.parametrize(
    "field_name",
    ["regular_first_carryover_rate", "semifinal_first_carryover_rate"],
)
@pytest.mark.parametrize("rate", [0.0, 0.5, 1.0, 1.2])
def test_valid_carryover_rate(field_name, rate):
    """両方の持ち越し率で、0と1を超える値を含む非負の有限値を受け付ける。"""
    config = SimulationConfig(**{field_name: rate})

    assert getattr(config, field_name) == rate


@pytest.mark.parametrize(
    "field_name",
    ["regular_first_carryover_rate", "semifinal_first_carryover_rate"],
)
@pytest.mark.parametrize("rate", [-0.1, float("inf"), float("-inf"), float("nan")])
def test_invalid_carryover_rate(field_name, rate):
    """片方ずつ不正にし、どちらの持ち越し率でも負数・無限大・NaNを拒否する。"""
    with pytest.raises(ValueError, match="^持越率は0以上の有限値とする$"):
        SimulationConfig(**{field_name: rate})
