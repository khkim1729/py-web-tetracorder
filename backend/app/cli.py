from __future__ import annotations

import argparse
import json

from .data import load_dataset
from .engine import load_result, run_analysis


def main() -> None:
    parser = argparse.ArgumentParser(description="Run py-tetracorder analysis.")
    parser.add_argument("--dataset", required=True, help="Dataset name, e.g. indian_pines or hyrank")
    parser.add_argument("--scene", default=None, help="Scene name for multi-scene datasets like HyRank")
    parser.add_argument("--max-train-per-class", type=int, default=30)
    parser.add_argument("--seed", type=int, default=13)
    args = parser.parse_args()

    bundle = load_dataset(args.dataset, args.scene)
    metadata = run_analysis(bundle, max_train_per_class=args.max_train_per_class, seed=args.seed)
    print(json.dumps(load_result(metadata["run_id"]), indent=2))


if __name__ == "__main__":
    main()
