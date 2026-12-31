import tracemalloc
from pathlib import Path

from simulate.main import main
from create_csv.create_csv import create_csv


def measure_memory():
    output_path = Path("output/benchmark_memory.csv")
    output_path.parent.mkdir(parents=True, exist_ok=True)

    tracemalloc.start()

    # シミュレーション実行
    result = main()

    current, peak = tracemalloc.get_traced_memory()

    print(f"シミュレーション終了時: {current / 1024**2:.3f} MiB")
    print(f"シミュレーションピーク: {peak / 1024**2:.3f} MiB")

    # ピーク値のリセット
    tracemalloc.reset_peak()

    # CSV出力
    create_csv(result, output_path)

    current, peak = tracemalloc.get_traced_memory()

    print(f"CSV出力終了時: {current / 1024**2:.3f} MiB")
    print(f"CSV出力フェーズピーク: {peak / 1024**2:.3f} MiB")

    tracemalloc.stop()

    # CSVファイル容量
    csv_size = output_path.stat().st_size / 1024**2

    print(f"CSVファイル容量: {csv_size:.3f} MiB")


if __name__ == "__main__":
    measure_memory()