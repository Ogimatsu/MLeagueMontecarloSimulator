from common import const
from common.config import SimulationConfig
from simulate.schedule import create_schedule
from simulate.simulate_phase import carry_over_points, simulate_phase
from create_csv.create_csv import create_csv
from copy import deepcopy
from pathlib import Path
from datetime import datetime
import argparse
import random

parser = argparse.ArgumentParser()

parser.add_argument(
    "--season-count",
    type=int,
    default=SimulationConfig.season_count,
)

parser.add_argument(
    "--regular-first-carryover-rate",
    type=float,
    default=SimulationConfig.regular_first_carryover_rate,
)

parser.add_argument(
    "--semifinal-first-carryover-rate",
    type=float,
    default=SimulationConfig.semifinal_first_carryover_rate,
)

parser.add_argument(
    "--seed",
    type=int,
    default=SimulationConfig.seed,
)

def main(config: SimulationConfig):
    """指定シーズン数を実行してその結果を返す"""
    # 同じ乱数の下でシミュレーションを実行するために、乱数のシードを設定する
    random.seed(config.seed)

    team_names = [
        "Ａチーム",
        "Ｂチーム",
        "Ｃチーム",
        "Ｄチーム",
        "Ｅチーム",
        "Ｆチーム",
        "Ｇチーム",
        "Ｈチーム",
        "Ｉチーム",
        "Ｊチーム",
    ]

    teams_template = {
        name: {
            "weight": 1.0,
            "point": 0.0,
            "overall_rank": None,
            "regular_end_rank": None,
            "regular_end_points": None,
            "semifinal_start_points": None,
            "semifinal_end_rank": None,
            "semifinal_end_points": None,
            "final_start_points": None,
            "final_end_rank": None,
            "final_end_points": None,
        }
        for name in team_names
    }

    # チームの強さは全チーム同じで対戦チームの影響を受けないため、
    # 予めスケジュールを作成し、それを全シーズンで行う。
    regular_schedule = create_schedule(
        const.REGULAR_GAMES_PER_TEAM, const.REGULAR_TEAM_COUNT, teams_template.keys()
    )

    # セミファイナルのスケジュールについても、予めデフォルトのチーム名で作成する
    semifinal_teams_default = [f"REGULAR_{i}" for i in range(1, const.SEMIFINAL_TEAM_COUNT + 1)]

    semifinal_schedule_template = create_schedule(
        const.SEMIFINAL_GAMES_PER_TEAM, const.SEMIFINAL_TEAM_COUNT, semifinal_teams_default
    )

    # 全シーズンを格納
    simulate_result = []

    # ここから指定シーズン分実行する
    for season_number in range(1, config.season_count + 1):
        # 1シーズン分を格納
        season_result = {
            "season": season_number,
            "teams": None,
            }
        teams = deepcopy(teams_template)

        # 1シーズンの各フェーズの結果を格納
        team_results = {}

        regular_result = simulate_phase(teams, const.REGULAR_PHASE, regular_schedule)

        semifinal_teams = dict(regular_result[:const.SEMIFINAL_TEAM_COUNT])

        # セミファイナルのスケジュールをセミファイナル進出チームに置き換える
        semifinal_mapping = {
            f"REGULAR_{rank}": team_name
            for rank, team_name in enumerate(semifinal_teams, start=1)
        }
        semifinal_schedule = [
            [semifinal_mapping[team] for team in card] for card in semifinal_schedule_template
        ]

        semifinal_teams = carry_over_points(
            const.SEMIFINAL_PHASE,
            const.REGULAR_PHASE,
            semifinal_teams,
            config.regular_first_carryover_rate
        )
        semifinal_result = simulate_phase(
            semifinal_teams,
            const.SEMIFINAL_PHASE,
            semifinal_schedule
        )

        final_teams = dict(semifinal_result[:const.FINAL_TEAM_COUNT])
        final_teams = carry_over_points(
            const.FINAL_PHASE,
            const.SEMIFINAL_PHASE,
            final_teams,
            config.semifinal_first_carryover_rate
        )
        final_result = simulate_phase(final_teams, const.FINAL_PHASE)

        # 全チームのシーズン成績を集約する
        team_results.update(dict(final_result))
        # セミ敗退チームを追加
        team_results.update(
            dict(semifinal_result[-(const.SEMIFINAL_TEAM_COUNT - const.FINAL_TEAM_COUNT):])
        )
        # レギュラー敗退チームを追加
        team_results.update(
            dict(regular_result[-(const.REGULAR_TEAM_COUNT - const.SEMIFINAL_TEAM_COUNT):])
        )

        for _, team_data in team_results.items():
            # シーズン結果に関係しないweight、point欄は削除する
            del team_data["weight"]
            del team_data["point"]

            # 総合順位を追加する
            if team_data["semifinal_end_points"] is None and team_data["final_end_points"] is None:
                team_data["overall_rank"] = team_data["regular_end_rank"]
            elif team_data["final_end_points"] is None:
                team_data["overall_rank"] = team_data["semifinal_end_rank"]
            else:
                team_data["overall_rank"] = team_data["final_end_rank"]

        season_result["teams"] = team_results
        simulate_result.append(season_result)

    return simulate_result


if __name__ == "__main__":
    # 引数を設定してシミュレーションできるようにする
    args = parser.parse_args()

    config = SimulationConfig(
        season_count=args.season_count,
        regular_first_carryover_rate=(
            args.regular_first_carryover_rate
        ),
        semifinal_first_carryover_rate=(
            args.semifinal_first_carryover_rate
        ),
        seed=args.seed,
    )

    result = main(config)

    # CSV出力のためのパスの指定
    project_root = Path(__file__).resolve().parent.parent
    now = datetime.now()
    file_name = f"m_league_simulate_result_{now.strftime('%Y%m%d%H%M%S%f')}.csv"
    output_path = project_root / "output" / file_name

    create_csv(result, output_path)
