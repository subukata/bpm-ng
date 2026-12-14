"""Run every numerical experiment without plotting."""

from __future__ import annotations

from experiments.ablation_sensitivity.run import main as run_ablation
from experiments.conditional_mean.run import main as run_mean
from experiments.conditional_mse.run import main as run_mse
from experiments.efficiency.run import main as run_efficiency
from experiments.large_scale_learning.run import main as run_large_scale
from experiments.online_learning.run import main as run_online
from experiments.prototype_layout.run import main as run_prototype_layout


def main() -> None:
    for runner in (
        run_mean,
        run_mse,
        run_efficiency,
        run_online,
        run_large_scale,
        run_ablation,
        run_prototype_layout,
    ):
        runner()


if __name__ == "__main__":
    main()
