# Evaluation: budget_sweep

Generated 2026-12-09 10:08 UTC from commit(s) 653f21b+dirty, 449524e+dirty.

- Logs: container-logistics, order-management, procure-to-pay
- Heuristics: FIFO, LRU, LFU, LFU-DA, Random, Lifecycle
- Budget fractions f: 0.005, 0.01, 0.02, 0.05, 0.1, 0.2, 0.5, 1, 1.5, 2

Each budgeted run has the memory f · M_100, where M_100 is the sum of the buffer peaks of the unbounded run. Plots show the memory the run actually had relative to M_100; the dashed line marks M_100.

## A_ocpt (OCPT)

Unbounded run against the offline model:

| Log | M_100 | Footprint F1 (control flow) | Footprint F1 (multiplicity) | Structural F1 | peak arc | peak div | peak end | peak obj | peak rel | peak start |
|---|---|---|---|---|---|---|---|---|---|---|
| container-logistics | 50802 | 1.000 | 1.000 | 1.000 | 45 | 36811 | 28 | 13882 | 29 | 7 |
| order-management | 41981 | 1.000 | 1.000 | 1.000 | 225 | 30829 | 39 | 10840 | 40 | 8 |
| procure-to-pay | 24696 | 1.000 | 1.000 | 1.000 | 34 | 15556 | 22 | 9054 | 22 | 8 |

Precision and recall of the unbounded run against the offline model:

| Log | Footprint precision (control flow) | Footprint fitness (control flow) | Footprint precision (multiplicity) | Footprint fitness (multiplicity) | Structural precision | Structural recall |
|---|---|---|---|---|---|---|
| container-logistics | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| order-management | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| procure-to-pay | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |

### Footprint F1 (control flow)

Per heuristic, one line per log:

![Footprint F1 (control flow) of A_ocpt per heuristic](figures/a-ocpt-footprint-control-f1.png)

PDF: [figures/a-ocpt-footprint-control-f1.pdf](figures/a-ocpt-footprint-control-f1.pdf)

Per log, one line per heuristic:

![Footprint F1 (control flow) of A_ocpt per log](figures/a-ocpt-footprint-control-f1-by-log.png)

PDF: [figures/a-ocpt-footprint-control-f1-by-log.pdf](figures/a-ocpt-footprint-control-f1-by-log.pdf)

Smallest memory relative to M_100 with Footprint F1 (control flow) ≥ 0.95:

| Heuristic | container-logistics | order-management | procure-to-pay |
|---|---|---|---|
| FIFO | 0.05 | 0.0199 | 0.0199 |
| LRU | 0.1 | 0.0499 | 0.0199 |
| LFU | 0.02 | 0.0499 | 0.0199 |
| LFU-DA | 0.1 | 0.0499 | 0.0199 |
| Random | 1 | 0.00993 | 0.00996 |
| Lifecycle | 0.05 | 0.0199 | 0.0199 |

Footprint precision (control flow) / Footprint fitness (control flow) of the budgeted runs at the budget f · M_100 (mean over the seeds of a randomized heuristic):

| Heuristic | Log | f = 0.1 | f = 0.01 | f = 0.005 |
|---|---|---|---|---|
| FIFO | container-logistics | 1.000 / 1.000 | 0.883 / 0.926 | 0.840 / 0.557 |
| FIFO | order-management | 0.964 / 1.000 | 1.000 / 0.732 | 1.000 / 0.270 |
| FIFO | procure-to-pay | 1.000 / 1.000 | 0.870 / 0.827 | 1.000 / 0.358 |
| LRU | container-logistics | 1.000 / 1.000 | 0.917 / 0.902 | 0.877 / 0.582 |
| LRU | order-management | 0.964 / 1.000 | 1.000 / 0.617 | 1.000 / 0.297 |
| LRU | procure-to-pay | 1.000 / 1.000 | 0.880 / 0.901 | 1.000 / 0.457 |
| LFU | container-logistics | 1.000 / 0.951 | 1.000 / 0.828 | 0.883 / 0.557 |
| LFU | order-management | 1.000 / 1.000 | 1.000 / 0.565 | 0.947 / 0.221 |
| LFU | procure-to-pay | 1.000 / 1.000 | 0.893 / 0.926 | 0.679 / 0.235 |
| LFU-DA | container-logistics | 1.000 / 1.000 | 0.912 / 0.934 | 0.807 / 0.582 |
| LFU-DA | order-management | 0.964 / 1.000 | 1.000 / 0.799 | 1.000 / 0.280 |
| LFU-DA | procure-to-pay | 0.920 / 1.000 | 0.880 / 0.901 | 1.000 / 0.469 |
| Random | container-logistics | 0.917 / 0.921 | 0.917 / 0.948 | 0.895 / 0.933 |
| Random | order-management | 0.986 / 1.000 | 0.971 / 0.989 | 1.000 / 0.726 |
| Random | procure-to-pay | 0.976 / 0.985 | 0.956 / 0.970 | 0.933 / 0.891 |
| Lifecycle | container-logistics | 1.000 / 1.000 | 0.917 / 0.902 | 0.811 / 0.598 |
| Lifecycle | order-management | 0.964 / 1.000 | 1.000 / 0.715 | 1.000 / 0.297 |
| Lifecycle | procure-to-pay | 1.000 / 1.000 | 0.918 / 0.827 | 1.000 / 0.469 |

### Footprint F1 (multiplicity)

Per heuristic, one line per log:

![Footprint F1 (multiplicity) of A_ocpt per heuristic](figures/a-ocpt-footprint-multiplicity-f1.png)

PDF: [figures/a-ocpt-footprint-multiplicity-f1.pdf](figures/a-ocpt-footprint-multiplicity-f1.pdf)

Per log, one line per heuristic:

![Footprint F1 (multiplicity) of A_ocpt per log](figures/a-ocpt-footprint-multiplicity-f1-by-log.png)

PDF: [figures/a-ocpt-footprint-multiplicity-f1-by-log.pdf](figures/a-ocpt-footprint-multiplicity-f1-by-log.pdf)

Smallest memory relative to M_100 with Footprint F1 (multiplicity) ≥ 0.95:

| Heuristic | container-logistics | order-management | procure-to-pay |
|---|---|---|---|
| FIFO | 0.00996 | 0.00986 | 0.0098 |
| LRU | 0.00996 | 0.00986 | 0.0098 |
| LFU | 0.00996 | 0.0199 | 0.0098 |
| LFU-DA | 0.00996 | 0.00986 | 0.0098 |
| Random | 0.00498 | 0.00493 | 0.0049 |
| Lifecycle | 0.00996 | 0.00986 | 0.0098 |

Footprint precision (multiplicity) / Footprint fitness (multiplicity) of the budgeted runs at the budget f · M_100 (mean over the seeds of a randomized heuristic):

| Heuristic | Log | f = 0.1 | f = 0.01 | f = 0.005 |
|---|---|---|---|---|
| FIFO | container-logistics | 1.000 / 1.000 | 1.000 / 1.000 | 0.773 / 0.725 |
| FIFO | order-management | 0.985 / 1.000 | 1.000 / 0.956 | 0.779 / 0.641 |
| FIFO | procure-to-pay | 1.000 / 1.000 | 1.000 / 0.984 | 0.862 / 0.575 |
| LRU | container-logistics | 1.000 / 1.000 | 1.000 / 1.000 | 0.910 / 0.808 |
| LRU | order-management | 0.985 / 1.000 | 1.000 / 0.941 | 0.872 / 0.651 |
| LRU | procure-to-pay | 1.000 / 1.000 | 1.000 / 1.000 | 0.938 / 0.645 |
| LFU | container-logistics | 1.000 / 1.000 | 1.000 / 0.963 | 0.984 / 0.810 |
| LFU | order-management | 1.000 / 1.000 | 1.000 / 0.844 | 0.966 / 0.554 |
| LFU | procure-to-pay | 1.000 / 1.000 | 1.000 / 1.000 | 0.926 / 0.505 |
| LFU-DA | container-logistics | 1.000 / 1.000 | 1.000 / 1.000 | 0.819 / 0.720 |
| LFU-DA | order-management | 0.985 / 1.000 | 1.000 / 0.963 | 0.805 / 0.632 |
| LFU-DA | procure-to-pay | 1.000 / 1.000 | 1.000 / 1.000 | 0.833 / 0.645 |
| Random | container-logistics | 1.000 / 1.000 | 1.000 / 1.000 | 1.000 / 1.000 |
| Random | order-management | 0.994 / 1.000 | 0.988 / 0.997 | 1.000 / 0.954 |
| Random | procure-to-pay | 1.000 / 1.000 | 1.000 / 1.000 | 1.000 / 0.990 |
| Lifecycle | container-logistics | 1.000 / 1.000 | 1.000 / 1.000 | 0.909 / 0.795 |
| Lifecycle | order-management | 0.985 / 1.000 | 1.000 / 0.948 | 0.872 / 0.651 |
| Lifecycle | procure-to-pay | 1.000 / 1.000 | 1.000 / 0.984 | 0.938 / 0.645 |

### Structural F1

Per heuristic, one line per log:

![Structural F1 of A_ocpt per heuristic](figures/a-ocpt-structural-f1.png)

PDF: [figures/a-ocpt-structural-f1.pdf](figures/a-ocpt-structural-f1.pdf)

Per log, one line per heuristic:

![Structural F1 of A_ocpt per log](figures/a-ocpt-structural-f1-by-log.png)

PDF: [figures/a-ocpt-structural-f1-by-log.pdf](figures/a-ocpt-structural-f1-by-log.pdf)

Smallest memory relative to M_100 with Structural F1 ≥ 0.95:

| Heuristic | container-logistics | order-management | procure-to-pay |
|---|---|---|---|
| FIFO | 0.05 | 0.5 | 0.0199 |
| LRU | 0.05 | 0.2 | 0.0499 |
| LFU | 0.00996 | 1.5 | 0.0499 |
| LFU-DA | 0.05 | 0.5 | 0.0199 |
| Random | 0.5 | 1 | 0.05 |
| Lifecycle | 0.05 | 0.5 | 0.0499 |

Structural precision / Structural recall of the budgeted runs at the budget f · M_100 (mean over the seeds of a randomized heuristic):

| Heuristic | Log | f = 0.1 | f = 0.01 | f = 0.005 |
|---|---|---|---|---|
| FIFO | container-logistics | 0.989 / 1.000 | 0.884 / 0.877 | 0.713 / 0.543 |
| FIFO | order-management | 0.843 / 0.936 | 0.831 / 0.765 | 0.718 / 0.498 |
| FIFO | procure-to-pay | 1.000 / 1.000 | 0.907 / 0.866 | 0.857 / 0.506 |
| LRU | container-logistics | 1.000 / 1.000 | 0.918 / 0.904 | 0.797 / 0.626 |
| LRU | order-management | 0.873 / 0.936 | 0.821 / 0.776 | 0.718 / 0.504 |
| LRU | procure-to-pay | 1.000 / 1.000 | 0.907 / 0.866 | 0.810 / 0.515 |
| LFU | container-logistics | 0.959 / 0.967 | 0.959 / 0.945 | 0.938 / 0.687 |
| LFU | order-management | 0.894 / 0.956 | 0.886 / 0.796 | 0.833 / 0.451 |
| LFU | procure-to-pay | 0.943 / 1.000 | 0.857 / 0.836 | 0.757 / 0.529 |
| LFU-DA | container-logistics | 1.000 / 1.000 | 0.918 / 0.897 | 0.754 / 0.638 |
| LFU-DA | order-management | 0.851 / 0.936 | 0.851 / 0.788 | 0.702 / 0.503 |
| LFU-DA | procure-to-pay | 0.922 / 1.000 | 0.907 / 0.884 | 0.810 / 0.515 |
| Random | container-logistics | 0.939 / 0.951 | 0.923 / 0.931 | 0.904 / 0.909 |
| Random | order-management | 0.857 / 0.946 | 0.803 / 0.830 | 0.817 / 0.762 |
| Random | procure-to-pay | 0.924 / 0.971 | 0.909 / 0.943 | 0.904 / 0.883 |
| Lifecycle | container-logistics | 1.000 / 1.000 | 0.908 / 0.897 | 0.797 / 0.600 |
| Lifecycle | order-management | 0.873 / 0.936 | 0.848 / 0.770 | 0.729 / 0.507 |
| Lifecycle | procure-to-pay | 0.980 / 1.000 | 0.943 / 0.875 | 0.810 / 0.515 |

## OC-DFG (Liss) (OC-DFG)

Unbounded run against the offline model:

| Log | M_100 | Structural F1 | peak arcs | peak objects |
|---|---|---|---|---|
| container-logistics | 88154 | 1.000 | 74272 | 13882 |
| order-management | 158225 | 1.000 | 147385 | 10840 |
| procure-to-pay | 44981 | 1.000 | 35927 | 9054 |

Precision and recall of the unbounded run against the offline model:

| Log | Structural precision | Structural recall |
|---|---|---|
| container-logistics | 1.000 | 1.000 |
| order-management | 1.000 | 1.000 |
| procure-to-pay | 1.000 | 1.000 |

### Structural F1

Per heuristic, one line per log:

![Structural F1 of OC-DFG (Liss) per heuristic](figures/oc-dfg-liss-structural-f1.png)

PDF: [figures/oc-dfg-liss-structural-f1.pdf](figures/oc-dfg-liss-structural-f1.pdf)

Per log, one line per heuristic:

![Structural F1 of OC-DFG (Liss) per log](figures/oc-dfg-liss-structural-f1-by-log.png)

PDF: [figures/oc-dfg-liss-structural-f1-by-log.pdf](figures/oc-dfg-liss-structural-f1-by-log.pdf)

Smallest memory relative to M_100 with Structural F1 ≥ 0.95:

| Heuristic | container-logistics | order-management | procure-to-pay |
|---|---|---|---|
| FIFO | 2 | 2 | 0.1 |
| LRU | 2 | 2 | 0.1 |
| LFU | 2 | 2 | 1 |
| LFU-DA | 2 | 2 | 0.2 |
| Random | 1 | 0.5 | 0.5 |
| Lifecycle | 2 | 2 | 0.1 |

Structural precision / Structural recall of the budgeted runs at the budget f · M_100 (mean over the seeds of a randomized heuristic):

| Heuristic | Log | f = 0.1 | f = 0.01 | f = 0.005 |
|---|---|---|---|---|
| FIFO | container-logistics | 0.841 / 0.816 | 0.635 / 0.471 | 0.571 / 0.401 |
| FIFO | order-management | 0.857 / 0.807 | 0.578 / 0.275 | 0.592 / 0.263 |
| FIFO | procure-to-pay | 1.000 / 1.000 | 0.790 / 0.539 | 0.750 / 0.346 |
| LRU | container-logistics | 0.841 / 0.816 | 0.635 / 0.471 | 0.571 / 0.401 |
| LRU | order-management | 0.857 / 0.807 | 0.578 / 0.233 | 0.592 / 0.263 |
| LRU | procure-to-pay | 1.000 / 1.000 | 0.833 / 0.591 | 0.750 / 0.346 |
| LFU | container-logistics | 0.550 / 0.734 | 0.440 / 0.327 | 0.452 / 0.320 |
| LFU | order-management | 0.489 / 0.676 | 0.471 / 0.262 | 0.477 / 0.253 |
| LFU | procure-to-pay | 0.595 / 0.775 | 0.557 / 0.434 | 0.593 / 0.331 |
| LFU-DA | container-logistics | 0.841 / 0.816 | 0.635 / 0.471 | 0.571 / 0.401 |
| LFU-DA | order-management | 0.857 / 0.807 | 0.610 / 0.275 | 0.592 / 0.263 |
| LFU-DA | procure-to-pay | 0.751 / 0.971 | 0.857 / 0.591 | 0.700 / 0.346 |
| Random | container-logistics | 0.767 / 0.869 | 0.699 / 0.783 | 0.647 / 0.673 |
| Random | order-management | 0.783 / 0.897 | 0.570 / 0.476 | 0.522 / 0.280 |
| Random | procure-to-pay | 0.809 / 0.975 | 0.807 / 0.839 | 0.760 / 0.662 |
| Lifecycle | container-logistics | 0.841 / 0.816 | 0.667 / 0.471 | 0.611 / 0.408 |
| Lifecycle | order-management | 0.857 / 0.807 | 0.578 / 0.233 | 0.592 / 0.263 |
| Lifecycle | procure-to-pay | 1.000 / 1.000 | 0.833 / 0.591 | 0.750 / 0.346 |

## OCPN (Liss) (OCPN)

Unbounded run against the offline model:

| Log | M_100 | Structural F1 | peak arcs | peak event_activity | peak objects |
|---|---|---|---|---|---|
| container-logistics | 158399 | 0.864 | 74272 | 70245 | 13882 |
| order-management | 230944 | 0.976 | 147385 | 72719 | 10840 |
| procure-to-pay | 76655 | 1.000 | 35927 | 31674 | 9054 |

Precision and recall of the unbounded run against the offline model:

| Log | Structural precision | Structural recall |
|---|---|---|
| container-logistics | 0.980 | 0.773 |
| order-management | 0.953 | 1.000 |
| procure-to-pay | 1.000 | 1.000 |

### Structural F1

Per heuristic, one line per log:

![Structural F1 of OCPN (Liss) per heuristic](figures/ocpn-liss-structural-f1.png)

PDF: [figures/ocpn-liss-structural-f1.pdf](figures/ocpn-liss-structural-f1.pdf)

Per log, one line per heuristic:

![Structural F1 of OCPN (Liss) per log](figures/ocpn-liss-structural-f1-by-log.png)

PDF: [figures/ocpn-liss-structural-f1-by-log.pdf](figures/ocpn-liss-structural-f1-by-log.pdf)

Smallest memory relative to M_100 with Structural F1 ≥ 0.95:

| Heuristic | container-logistics | order-management | procure-to-pay |
|---|---|---|---|
| FIFO | – | 0.1 | 0.1 |
| LRU | – | 0.1 | 0.1 |
| LFU | 0.5 | 0.5 | 1 |
| LFU-DA | – | 0.1 | 0.1 |
| Random | 0.1 | 0.02 | 0.1 |
| Lifecycle | – | 0.1 | 0.1 |

Structural precision / Structural recall of the budgeted runs at the budget f · M_100 (mean over the seeds of a randomized heuristic):

| Heuristic | Log | f = 0.1 | f = 0.01 | f = 0.005 |
|---|---|---|---|---|
| FIFO | container-logistics | 1.000 / 0.750 | 1.000 / 0.278 | 1.000 / 0.261 |
| FIFO | order-management | 0.953 / 1.000 | 0.947 / 0.451 | 0.961 / 0.434 |
| FIFO | procure-to-pay | 1.000 / 1.000 | 0.723 / 0.523 | 0.750 / 0.330 |
| LRU | container-logistics | 1.000 / 0.750 | 1.000 / 0.278 | 1.000 / 0.267 |
| LRU | order-management | 0.953 / 1.000 | 0.947 / 0.451 | 0.961 / 0.434 |
| LRU | procure-to-pay | 1.000 / 1.000 | 0.750 / 0.523 | 0.750 / 0.330 |
| LFU | container-logistics | 0.977 / 0.733 | 1.000 / 0.119 | 1.000 / 0.119 |
| LFU | order-management | 0.917 / 0.783 | 0.900 / 0.391 | 0.887 / 0.382 |
| LFU | procure-to-pay | 1.000 / 0.636 | 0.750 / 0.193 | 0.750 / 0.193 |
| LFU-DA | container-logistics | 1.000 / 0.750 | 1.000 / 0.278 | 1.000 / 0.261 |
| LFU-DA | order-management | 0.953 / 1.000 | 0.947 / 0.451 | 0.961 / 0.434 |
| LFU-DA | procure-to-pay | 0.977 / 0.966 | 0.723 / 0.523 | 0.750 / 0.330 |
| Random | container-logistics | 0.972 / 0.945 | 0.979 / 0.721 | 1.000 / 0.401 |
| Random | order-management | 0.949 / 1.000 | 0.948 / 0.883 | 0.956 / 0.578 |
| Random | procure-to-pay | 0.978 / 1.000 | 0.826 / 0.755 | 0.756 / 0.564 |
| Lifecycle | container-logistics | 1.000 / 0.750 | 1.000 / 0.205 | 1.000 / 0.267 |
| Lifecycle | order-management | 0.953 / 1.000 | 0.947 / 0.451 | 0.956 / 0.440 |
| Lifecycle | procure-to-pay | 1.000 / 1.000 | 0.723 / 0.523 | 0.750 / 0.330 |

## TOTeM (Liss) (TOTeM)

Unbounded run against the offline model:

| Log | M_100 | Structural F1 | peak event_cardinality | peak lifespans | peak log_cardinality |
|---|---|---|---|---|---|
| container-logistics | 203234 | 1.000 | 108258 | 13882 | 81094 |
| order-management | 748926 | 1.000 | 188218 | 10840 | 549868 |
| procure-to-pay | 97511 | 1.000 | 41002 | 9054 | 47455 |

Precision and recall of the unbounded run against the offline model:

| Log | Structural precision | Structural recall |
|---|---|---|
| container-logistics | 1.000 | 1.000 |
| order-management | 1.000 | 1.000 |
| procure-to-pay | 1.000 | 1.000 |

### Structural F1

Per heuristic, one line per log:

![Structural F1 of TOTeM (Liss) per heuristic](figures/totem-liss-structural-f1.png)

PDF: [figures/totem-liss-structural-f1.pdf](figures/totem-liss-structural-f1.pdf)

Per log, one line per heuristic:

![Structural F1 of TOTeM (Liss) per log](figures/totem-liss-structural-f1-by-log.png)

PDF: [figures/totem-liss-structural-f1-by-log.pdf](figures/totem-liss-structural-f1-by-log.pdf)

Smallest memory relative to M_100 with Structural F1 ≥ 0.95:

| Heuristic | container-logistics | order-management | procure-to-pay |
|---|---|---|---|
| FIFO | 2 | 2 | 2 |
| LRU | 2 | 2 | 2 |
| LFU | 2 | 2 | 2 |
| LFU-DA | 2 | 2 | 2 |
| Random | 1 | 1 | 1 |
| Lifecycle | 2 | 2 | 2 |

Structural precision / Structural recall of the budgeted runs at the budget f · M_100 (mean over the seeds of a randomized heuristic):

| Heuristic | Log | f = 0.1 | f = 0.01 | f = 0.005 |
|---|---|---|---|---|
| FIFO | container-logistics | 0.889 / 0.889 | 0.812 / 0.744 | 0.817 / 0.583 |
| FIFO | order-management | 0.846 / 0.846 | 0.812 / 0.544 | 0.787 / 0.528 |
| FIFO | procure-to-pay | 0.842 / 0.842 | 0.700 / 0.546 | 0.767 / 0.398 |
| LRU | container-logistics | 0.867 / 0.867 | 0.713 / 0.656 | 0.750 / 0.538 |
| LRU | order-management | 0.846 / 0.846 | 0.812 / 0.544 | 0.812 / 0.544 |
| LRU | procure-to-pay | 0.842 / 0.842 | 0.767 / 0.596 | 0.767 / 0.398 |
| LFU | container-logistics | 0.722 / 0.722 | 0.750 / 0.689 | 0.767 / 0.549 |
| LFU | order-management | 0.846 / 0.846 | 0.738 / 0.497 | 0.738 / 0.497 |
| LFU | procure-to-pay | 0.658 / 0.658 | 0.611 / 0.480 | 0.683 / 0.356 |
| LFU-DA | container-logistics | 0.867 / 0.867 | 0.762 / 0.700 | 0.783 / 0.560 |
| LFU-DA | order-management | 0.846 / 0.846 | 0.812 / 0.544 | 0.812 / 0.544 |
| LFU-DA | procure-to-pay | 0.792 / 0.792 | 0.722 / 0.563 | 0.767 / 0.398 |
| Random | container-logistics | 0.878 / 0.878 | 0.842 / 0.842 | 0.760 / 0.760 |
| Random | order-management | 0.815 / 0.815 | 0.669 / 0.669 | 0.683 / 0.683 |
| Random | procure-to-pay | 0.738 / 0.738 | 0.723 / 0.723 | 0.662 / 0.633 |
| Lifecycle | container-logistics | 0.867 / 0.867 | 0.738 / 0.678 | 0.817 / 0.583 |
| Lifecycle | order-management | 0.862 / 0.862 | 0.812 / 0.544 | 0.812 / 0.544 |
| Lifecycle | procure-to-pay | 0.842 / 0.842 | 0.800 / 0.621 | 0.817 / 0.423 |
