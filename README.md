# Fast-RUA on NVIDIA A100

I deployed the released [Fast-RUA-27B-RL checkpoint](https://huggingface.co/Haodong082399/Fast-RUA-27B-RL) on A100 GPUs and tested it across all 40 LIBERO tasks. I then built a separate evaluation in LIBERO-PRO to ask **when should a robot correct its action, and when should it simply continue?**

[Measured results](data/libero.csv) · [A100 setup](A100.md) · [Paired evaluation](compare.py) · [Upstream paper](https://arxiv.org/abs/2612.06021)

## 1. Reproducing inference and evaluation

**71 of 80 completed episodes succeeded (88.75%).** I used two initial states per task, selected by seeds 0 and 20. Fast-RUA is the work of Guo et al. My work here covers serving, benchmark integration, evaluation and error analysis. I used the authors’ published weights.

![LIBERO outcomes. Spatial 18 of 20, Object 20 of 20, Goal 18 of 20 and LIBERO-10 15 of 20. A dash marks a failed episode.](libero.svg)

| Seed | Successes | Median reply time¹ |
| --- | ---: | ---: |
| 0 | 36 / 40 | 2.51 s |
| 20 | 35 / 40 | 2.47 s |

¹ Each episode contributes one median reply time. The table reports the median across episodes. The server used standard vLLM with two-way tensor parallelism and speculative decoding disabled.

Only one task changed outcome between seeds. The same four tasks failed twice. Two initial states are too few to estimate generalization. This small evaluation uses a different checkpoint and protocol from the paper’s training curve.

**Run locally** with Python 3.10+ and the standard library. The following commands read the published tables and require no GPU.

```sh
python benchmark.py
python compare.py
python -m unittest -v
```

The [evaluation table](data/libero.csv) includes seed, task index, success, turns, simulator steps and median reply time. [benchmark.py](benchmark.py) checks task coverage, duplicates, step limits and outcomes. Run `python plot.py` to redraw the chart.

## 2. Measuring the cost of intervention

In my [LIBERO-PRO](https://github.com/Zxy-MLlab/LIBERO-PRO) extension, I compared continuing the current plan with intervening at a shared decision point. I observed both directions of change. Some corrections rescued failures, while others disrupted trajectories that would have succeeded. A single aggregate success rate hides this trade-off.

I built [a paired evaluator](compare.py) that counts both effects. It reports unpaired cases and mismatched starting states separately. It keeps failures after the decision in the denominator. This comparison describes matched decisions only. Evaluation from the beginning of each task is still needed to measure end-to-end performance.

| Continue | Intervene | Interpretation |
| --- | --- | --- |
| Failure | Success | Gain |
| Success | Failure | Loss |
| Success | Success | Both succeed |
| Failure | Failure | Both fail |

**Synthetic example.** In [the demo](examples/synthetic.csv), the two choices each succeed in four of six matched cases. The outcomes change in two cases, one gain and one loss. A further two cases are excluded and reported. These example rows are invented for testing. The 80 measured LIBERO episodes above are separate.

To audit your own simulation, supply a CSV with columns `case,arm,start,success`. Use one row per arm (`continue` or `intervene`), a shared identifier for the saved pre-decision state and a binary outcome. Choose state identifiers that reflect the simulator state, task and relevant history. Equal IDs alone cannot verify that a replay is faithful.

```sh
python compare.py examples/synthetic.csv
```

The public release contains my analysis code, selected evaluation fields and a synthetic intervention example. The ongoing study’s control policies, experimental records and trajectories remain private.

## Attribution

- Guo et al., [Fast-RUA](https://arxiv.org/abs/2612.06021) · [upstream implementation](https://github.com/roboterax/Fast-RUA)
- [LIBERO](https://github.com/Lifelong-Robot-Learning/LIBERO) · [LIBERO-PRO](https://arxiv.org/abs/2510.03827)

This independent project distributes no upstream source, model weights, simulator assets or videos.
