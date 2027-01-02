from decimal import Decimal, ROUND_CEILING

from common import const
from simulate.game import game


def round_up(prev_points):
    """小数第二位以下について、ポイントが増える方向へ調整して小数第一位までとする"""
    return float(
        Decimal(str(prev_points)).quantize(
            Decimal("0.1"), rounding=ROUND_CEILING
        )
    )


def carry_over_points(
        next_phase: str,
        prev_phase: str,
        teams: dict,
        prev_phase_rank_top_carryover_rate: float = const.CARRY_OVER_RATE
    ):
    """
        前フェーズ終了時点のMリーグポイントの50%を次フェーズに持ち越す
        ただし、各フェーズの1位チームについては、別途設定した持越率（デフォルトは50%）に変更する
    """
    for _, team_data in teams.items():
        carry_over_rate = (
            prev_phase_rank_top_carryover_rate
            if team_data[f"{prev_phase}_end_rank"] == const.PHASE_RANK_TOP
            else const.CARRY_OVER_RATE
        )
        team_data[f"{next_phase}_start_points"] = round_up(
            Decimal(str(team_data[f"{prev_phase}_end_points"]))
            * Decimal(str(carry_over_rate))
        )
    return teams


def simulate_phase(
    teams: dict,
    phase: str,
    schedule: list | None = None,
):
    """スケジュールに基づいてフェーズを実行する"""
    # セミファイナル・ファイナルの場合は、前フェーズの持越ポイントをポイントに加算する
    if phase in (const.SEMIFINAL_PHASE, const.FINAL_PHASE):
        for _, team_data in teams.items():
            team_data["point"] = team_data[f"{phase}_start_points"]

    # 当該フェーズのスケジュールに基づいて対戦を実行する
    if phase in (const.REGULAR_PHASE, const.SEMIFINAL_PHASE):
        # レギュラー・セミファイナルの場合は、スケジュールのカードを順番に実行する
        for card in schedule:
            # 対戦カード
            card_teams = {name: teams[name] for name in card}
            # print("対戦カード：", card_teams)

            # 1カードの結果を集計する
            card_result = {name: 0.0 for name in card}
            # print("カード結果：", card_result)

            # 1カードにつき2半荘実行する
            for _ in range(const.GAMES_PER_CARD):
                game_result = game(card_teams)
                # print("1半荘結果：", game_result)

                # 1半荘分をカード結果へ加算
                for team_name, team_point in game_result.items():
                    card_result[team_name] = round(
                        card_result[team_name] + team_point, 1
                    )

            # print("1カード実行結果：", card_result)

            # 2半荘が終了してからteamsへ加算
            for team_name, card_point in card_result.items():
                teams[team_name]["point"] = round(
                    teams[team_name]["point"] + card_point, 1
                )
            # print("1カード実行後全体成績", teams)
    elif phase == const.FINAL_PHASE:
        # ファイナルの場合は4チームしかないのでそのまま対戦を実行する
        for _ in range(const.FINAL_GAMES_PER_TEAM):
            game_result = game(teams)

            # 1半荘分をteamsへ加算
            for team_name, team_point in game_result.items():
                teams[team_name]["point"] = round(
                    teams[team_name]["point"] + team_point, 1
                )
    else:
        raise ValueError(f"不正なフェーズ名が指定されました: {phase}")

    # 全カード消化後、Mリーグポイント順にチームを並べ替える
    phase_result = sorted(teams.items(), key=lambda x: x[1]["point"], reverse=True)

    # 当該フェーズの順位及びMリーグポイントを当該項目に格納する
    for rank, (team_name, team_data) in enumerate(phase_result, start=1):
        team_data[f"{phase}_end_points"] = team_data["point"]
        team_data[f"{phase}_end_rank"] = rank
        # 集計用ポイントをリセットする
        team_data["point"] = 0.0
    return phase_result
