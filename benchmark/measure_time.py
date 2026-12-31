import time
from pathlib import Path

from simulate.main import main
from create_csv.create_csv import create_csv


def measure_time():
    output_path = Path("output/benchmark_time.csv")
    output_path.parent.mkdir(parents=True, exist_ok=True)

    # シミュレーション時間の計測
    start = time.perf_counter()

    result = main()

    simulation_time = time.perf_counter() - start

    # CSV出力時間の計測
    start = time.perf_counter()

    create_csv(result, output_path)

    csv_time = time.perf_counter() - start

    print(f"シミュレーション時間: {simulation_time:.3f}秒")
    print(f"CSV出力時間: {csv_time:.3f}秒")
    print(f"合計時間: {simulation_time + csv_time:.3f}秒")


if __name__ == "__main__":
    measure_time()