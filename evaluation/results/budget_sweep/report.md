# Evaluation: budget_sweep

Generated 2026-12-10 14:14 UTC from commit(s) aa30333+dirty.

- Logs: container-logistics, order-management, procure-to-pay
- Heuristics: FIFO, LRU, LFU, LFU-DA, Random, Lifecycle
- Budget fractions f: 0.005, 0.01, 0.02, 0.05, 0.1, 0.2, 0.5, 1

Each budgeted run of a heuristic H has the memory f · M_H, where M_H is the memory H needs to hold the peak of every buffer of the unbounded run (see the table below). Plots show the memory the run actually had relative to M_H; the dashed line marks M_H, at which nothing is evicted.

## Memory needed by each heuristic

M_H is the memory heuristic H needs to hold the peak of every buffer of the unbounded run: the capacities plus the private buffers of H (and of the fallback, for buffers H cannot serve). Σ peaks is the capacity alone, which is what random replacement needs. Every budgeted run of H has the memory f · M_H.

| Algorithm | Log | Σ peaks | M_H FIFO | M_H LRU | M_H LFU | M_H LFU-DA | M_H Random | M_H Lifecycle |
|---|---|---|---|---|---|---|---|---|
| A_ocpt | container-logistics | 50802 | 101604 | 101604 | 101604 | 101604 | 50802 | 101662 |
| A_ocpt | order-management | 41981 | 83962 | 83962 | 83962 | 83962 | 41981 | 84042 |
| A_ocpt | procure-to-pay | 24696 | 49392 | 49392 | 49392 | 49392 | 24696 | 49436 |
| OC-DFG (Liss) | container-logistics | 88154 | 176308 | 176308 | 176308 | 176308 | 88154 | 176366 |
| OC-DFG (Liss) | order-management | 158225 | 316450 | 316450 | 316450 | 316450 | 158225 | 316530 |
| OC-DFG (Liss) | procure-to-pay | 44981 | 89962 | 89962 | 89962 | 89962 | 44981 | 90006 |
| OCPN (Liss) | container-logistics | 158399 | 316798 | 316798 | 316798 | 316798 | 158399 | 316856 |
| OCPN (Liss) | order-management | 230944 | 461888 | 461888 | 461888 | 461888 | 230944 | 461968 |
| OCPN (Liss) | procure-to-pay | 76655 | 153310 | 153310 | 153310 | 153310 | 76655 | 153354 |
| TOTeM (Liss) | container-logistics | 203234 | 406468 | 406468 | 406468 | 406468 | 203234 | 406526 |
| TOTeM (Liss) | order-management | 748926 | 1497852 | 1497852 | 1497852 | 1497852 | 748926 | 1497932 |
| TOTeM (Liss) | procure-to-pay | 97511 | 195022 | 195022 | 195022 | 195022 | 97511 | 195066 |

## A_ocpt (OCPT)

Unbounded run against the offline model:

| Log | Σ peaks | Footprint F1 (control flow) | Footprint F1 (multiplicity) | Structural F1 | peak arc | peak div | peak end | peak obj | peak rel | peak start |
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

Per log, one line per heuristic:

![Footprint F1 (control flow) of A_ocpt per log](figures/a-ocpt-footprint-control-f1-by-log.png)

PDF: [figures/a-ocpt-footprint-control-f1-by-log.pdf](figures/a-ocpt-footprint-control-f1-by-log.pdf)

Per heuristic, one line per log:

![Footprint F1 (control flow) of A_ocpt per heuristic](figures/a-ocpt-footprint-control-f1.png)

PDF: [figures/a-ocpt-footprint-control-f1.pdf](figures/a-ocpt-footprint-control-f1.pdf)

Smallest memory relative to M_H with Footprint F1 (control flow) ≥ 0.95:

| Heuristic | container-logistics | order-management | procure-to-pay |
|---|---|---|---|
| FIFO | 0.05 | 0.00993 | 0.00996 |
| LRU | 0.05 | 0.02 | 0.00996 |
| LFU | 0.00998 | 0.02 | 0.00996 |
| LFU-DA | 0.05 | 0.02 | 0.00996 |
| Random | 1 | 0.00993 | 0.00996 |
| Lifecycle | 0.02 | 0.01 | 0.00995 |

Footprint precision (control flow) / Footprint fitness (control flow) of the budgeted runs at the budget f · M_H (mean over the seeds of a randomized heuristic):

| Heuristic | Log | f = 0.1 | f = 0.01 | f = 0.005 |
|---|---|---|---|---|
| FIFO | container-logistics | 0.921 / 0.951 | 0.913 / 0.943 | 0.883 / 0.926 |
| FIFO | order-management | 0.964 / 1.000 | 1.000 / 0.968 | 1.000 / 0.732 |
| FIFO | procure-to-pay | 1.000 / 1.000 | 1.000 / 1.000 | 0.870 / 0.827 |
| LRU | container-logistics | 1.000 / 1.000 | 0.917 / 0.902 | 0.917 / 0.902 |
| LRU | order-management | 0.964 / 1.000 | 1.000 / 0.870 | 1.000 / 0.617 |
| LRU | procure-to-pay | 1.000 / 1.000 | 1.000 / 0.963 | 0.880 / 0.901 |
| LFU | container-logistics | 1.000 / 0.951 | 1.000 / 0.943 | 1.000 / 0.828 |
| LFU | order-management | 0.995 / 1.000 | 1.000 / 0.828 | 1.000 / 0.565 |
| LFU | procure-to-pay | 1.000 / 1.000 | 0.920 / 1.000 | 0.893 / 0.926 |
| LFU-DA | container-logistics | 0.967 / 0.951 | 0.913 / 0.943 | 0.912 / 0.934 |
| LFU-DA | order-management | 0.964 / 1.000 | 1.000 / 0.897 | 1.000 / 0.799 |
| LFU-DA | procure-to-pay | 1.000 / 1.000 | 1.000 / 1.000 | 0.880 / 0.901 |
| Random | container-logistics | 0.917 / 0.921 | 0.917 / 0.948 | 0.895 / 0.933 |
| Random | order-management | 0.986 / 1.000 | 0.971 / 0.989 | 1.000 / 0.726 |
| Random | procure-to-pay | 0.976 / 0.985 | 0.956 / 0.970 | 0.933 / 0.891 |
| Lifecycle | container-logistics | 1.000 / 1.000 | 0.917 / 0.902 | 0.917 / 0.902 |
| Lifecycle | order-management | 0.964 / 1.000 | 1.000 / 0.968 | 1.000 / 0.715 |
| Lifecycle | procure-to-pay | 1.000 / 1.000 | 1.000 / 0.963 | 0.918 / 0.827 |

### Footprint F1 (multiplicity)

Per log, one line per heuristic:

![Footprint F1 (multiplicity) of A_ocpt per log](figures/a-ocpt-footprint-multiplicity-f1-by-log.png)

PDF: [figures/a-ocpt-footprint-multiplicity-f1-by-log.pdf](figures/a-ocpt-footprint-multiplicity-f1-by-log.pdf)

Per heuristic, one line per log:

![Footprint F1 (multiplicity) of A_ocpt per heuristic](figures/a-ocpt-footprint-multiplicity-f1.png)

PDF: [figures/a-ocpt-footprint-multiplicity-f1.pdf](figures/a-ocpt-footprint-multiplicity-f1.pdf)

Smallest memory relative to M_H with Footprint F1 (multiplicity) ≥ 0.95:

| Heuristic | container-logistics | order-management | procure-to-pay |
|---|---|---|---|
| FIFO | 0.00498 | 0.00493 | 0.0049 |
| LRU | 0.00498 | 0.00493 | 0.0049 |
| LFU | 0.00498 | 0.00993 | 0.0049 |
| LFU-DA | 0.00498 | 0.00493 | 0.0049 |
| Random | 0.00498 | 0.00493 | 0.0049 |
| Lifecycle | 0.00498 | 0.005 | 0.0049 |

Footprint precision (multiplicity) / Footprint fitness (multiplicity) of the budgeted runs at the budget f · M_H (mean over the seeds of a randomized heuristic):

| Heuristic | Log | f = 0.1 | f = 0.01 | f = 0.005 |
|---|---|---|---|---|
| FIFO | container-logistics | 1.000 / 1.000 | 1.000 / 1.000 | 1.000 / 1.000 |
| FIFO | order-management | 0.985 / 1.000 | 1.000 / 1.000 | 1.000 / 0.956 |
| FIFO | procure-to-pay | 1.000 / 1.000 | 1.000 / 1.000 | 1.000 / 0.984 |
| LRU | container-logistics | 1.000 / 1.000 | 1.000 / 1.000 | 1.000 / 1.000 |
| LRU | order-management | 0.985 / 1.000 | 1.000 / 0.970 | 1.000 / 0.941 |
| LRU | procure-to-pay | 1.000 / 1.000 | 1.000 / 1.000 | 1.000 / 1.000 |
| LFU | container-logistics | 1.000 / 1.000 | 1.000 / 1.000 | 1.000 / 0.963 |
| LFU | order-management | 1.000 / 1.000 | 1.000 / 0.963 | 1.000 / 0.844 |
| LFU | procure-to-pay | 1.000 / 1.000 | 1.000 / 1.000 | 1.000 / 1.000 |
| LFU-DA | container-logistics | 1.000 / 1.000 | 1.000 / 1.000 | 1.000 / 1.000 |
| LFU-DA | order-management | 0.985 / 1.000 | 1.000 / 0.985 | 1.000 / 0.963 |
| LFU-DA | procure-to-pay | 1.000 / 1.000 | 1.000 / 1.000 | 1.000 / 1.000 |
| Random | container-logistics | 1.000 / 1.000 | 1.000 / 1.000 | 1.000 / 1.000 |
| Random | order-management | 0.994 / 1.000 | 0.988 / 0.997 | 1.000 / 0.954 |
| Random | procure-to-pay | 1.000 / 1.000 | 1.000 / 1.000 | 1.000 / 0.990 |
| Lifecycle | container-logistics | 1.000 / 1.000 | 1.000 / 1.000 | 1.000 / 1.000 |
| Lifecycle | order-management | 0.985 / 1.000 | 1.000 / 1.000 | 1.000 / 0.948 |
| Lifecycle | procure-to-pay | 1.000 / 1.000 | 1.000 / 1.000 | 1.000 / 0.984 |

### Structural F1

Per log, one line per heuristic:

![Structural F1 of A_ocpt per log](figures/a-ocpt-structural-f1-by-log.png)

PDF: [figures/a-ocpt-structural-f1-by-log.pdf](figures/a-ocpt-structural-f1-by-log.pdf)

Per heuristic, one line per log:

![Structural F1 of A_ocpt per heuristic](figures/a-ocpt-structural-f1.png)

PDF: [figures/a-ocpt-structural-f1.pdf](figures/a-ocpt-structural-f1.pdf)

Smallest memory relative to M_H with Structural F1 ≥ 0.95:

| Heuristic | container-logistics | order-management | procure-to-pay |
|---|---|---|---|
| FIFO | 0.05 | 1 | 0.00996 |
| LRU | 0.05 | 0.1 | 0.0199 |
| LFU | 0.00498 | 1 | 0.0199 |
| LFU-DA | 0.05 | 0.5 | 0.00996 |
| Random | 0.5 | 1 | 0.05 |
| Lifecycle | 0.02 | 0.2 | 0.02 |

Structural precision / Structural recall of the budgeted runs at the budget f · M_H (mean over the seeds of a randomized heuristic):

| Heuristic | Log | f = 0.1 | f = 0.01 | f = 0.005 |
|---|---|---|---|---|
| FIFO | container-logistics | 0.980 / 0.980 | 0.941 / 0.939 | 0.884 / 0.877 |
| FIFO | order-management | 0.836 / 0.936 | 0.801 / 0.828 | 0.831 / 0.765 |
| FIFO | procure-to-pay | 1.000 / 1.000 | 0.943 / 0.976 | 0.907 / 0.866 |
| LRU | container-logistics | 1.000 / 1.000 | 0.952 / 0.939 | 0.918 / 0.904 |
| LRU | order-management | 0.948 / 0.993 | 0.835 / 0.826 | 0.821 / 0.776 |
| LRU | procure-to-pay | 1.000 / 1.000 | 0.943 / 0.952 | 0.907 / 0.866 |
| LFU | container-logistics | 0.959 / 0.980 | 0.956 / 0.939 | 0.959 / 0.945 |
| LFU | order-management | 0.852 / 0.953 | 0.878 / 0.852 | 0.886 / 0.796 |
| LFU | procure-to-pay | 0.943 / 1.000 | 0.919 / 0.958 | 0.857 / 0.836 |
| LFU-DA | container-logistics | 0.980 / 0.980 | 0.952 / 0.939 | 0.918 / 0.897 |
| LFU-DA | order-management | 0.836 / 0.936 | 0.851 / 0.835 | 0.851 / 0.788 |
| LFU-DA | procure-to-pay | 0.943 / 0.976 | 0.943 / 0.976 | 0.907 / 0.884 |
| Random | container-logistics | 0.939 / 0.951 | 0.923 / 0.931 | 0.904 / 0.909 |
| Random | order-management | 0.857 / 0.946 | 0.803 / 0.830 | 0.817 / 0.762 |
| Random | procure-to-pay | 0.924 / 0.971 | 0.909 / 0.943 | 0.904 / 0.883 |
| Lifecycle | container-logistics | 1.000 / 1.000 | 0.939 / 0.939 | 0.908 / 0.897 |
| Lifecycle | order-management | 0.914 / 0.936 | 0.832 / 0.830 | 0.848 / 0.770 |
| Lifecycle | procure-to-pay | 1.000 / 1.000 | 0.943 / 0.952 | 0.943 / 0.875 |

## OC-DFG (Liss) (OC-DFG)

Unbounded run against the offline model:

| Log | Σ peaks | Structural F1 | peak arcs | peak objects |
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

Per log, one line per heuristic:

![Structural F1 of OC-DFG (Liss) per log](figures/oc-dfg-liss-structural-f1-by-log.png)

PDF: [figures/oc-dfg-liss-structural-f1-by-log.pdf](figures/oc-dfg-liss-structural-f1-by-log.pdf)

Per heuristic, one line per log:

![Structural F1 of OC-DFG (Liss) per heuristic](figures/oc-dfg-liss-structural-f1.png)

PDF: [figures/oc-dfg-liss-structural-f1.pdf](figures/oc-dfg-liss-structural-f1.pdf)

Smallest memory relative to M_H with Structural F1 ≥ 0.95:

| Heuristic | container-logistics | order-management | procure-to-pay |
|---|---|---|---|
| FIFO | 1 | 1 | 0.05 |
| LRU | 1 | 1 | 0.05 |
| LFU | 1 | 1 | 0.5 |
| LFU-DA | 1 | 1 | 0.1 |
| Random | 1 | 0.5 | 0.5 |
| Lifecycle | 1 | 1 | 0.05 |

Structural precision / Structural recall of the budgeted runs at the budget f · M_H (mean over the seeds of a randomized heuristic):

| Heuristic | Log | f = 0.1 | f = 0.01 | f = 0.005 |
|---|---|---|---|---|
| FIFO | container-logistics | 0.911 / 0.923 | 0.756 / 0.794 | 0.635 / 0.471 |
| FIFO | order-management | 0.952 / 0.905 | 0.578 / 0.279 | 0.578 / 0.275 |
| FIFO | procure-to-pay | 1.000 / 1.000 | 0.917 / 0.765 | 0.790 / 0.539 |
| LRU | container-logistics | 0.905 / 0.875 | 0.722 / 0.746 | 0.635 / 0.471 |
| LRU | order-management | 0.952 / 0.905 | 0.578 / 0.279 | 0.578 / 0.233 |
| LRU | procure-to-pay | 1.000 / 1.000 | 1.000 / 0.765 | 0.833 / 0.591 |
| LFU | container-logistics | 0.547 / 0.764 | 0.504 / 0.613 | 0.440 / 0.327 |
| LFU | order-management | 0.545 / 0.779 | 0.458 / 0.293 | 0.471 / 0.262 |
| LFU | procure-to-pay | 0.611 / 0.794 | 0.576 / 0.559 | 0.557 / 0.434 |
| LFU-DA | container-logistics | 0.905 / 0.875 | 0.722 / 0.746 | 0.635 / 0.471 |
| LFU-DA | order-management | 0.952 / 0.905 | 0.578 / 0.279 | 0.610 / 0.275 |
| LFU-DA | procure-to-pay | 1.000 / 1.000 | 0.773 / 0.745 | 0.857 / 0.591 |
| Random | container-logistics | 0.767 / 0.869 | 0.699 / 0.783 | 0.647 / 0.673 |
| Random | order-management | 0.783 / 0.897 | 0.570 / 0.476 | 0.522 / 0.280 |
| Random | procure-to-pay | 0.809 / 0.975 | 0.807 / 0.839 | 0.760 / 0.662 |
| Lifecycle | container-logistics | 0.905 / 0.875 | 0.794 / 0.746 | 0.667 / 0.471 |
| Lifecycle | order-management | 0.952 / 0.905 | 0.578 / 0.279 | 0.578 / 0.233 |
| Lifecycle | procure-to-pay | 1.000 / 1.000 | 0.958 / 0.858 | 0.833 / 0.591 |

## OCPN (Liss) (OCPN)

Unbounded run against the offline model:

| Log | Σ peaks | Structural F1 | peak arcs | peak event_activity | peak objects |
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

Per log, one line per heuristic:

![Structural F1 of OCPN (Liss) per log](figures/ocpn-liss-structural-f1-by-log.png)

PDF: [figures/ocpn-liss-structural-f1-by-log.pdf](figures/ocpn-liss-structural-f1-by-log.pdf)

Per heuristic, one line per log:

![Structural F1 of OCPN (Liss) per heuristic](figures/ocpn-liss-structural-f1.png)

PDF: [figures/ocpn-liss-structural-f1.pdf](figures/ocpn-liss-structural-f1.pdf)

Smallest memory relative to M_H with Structural F1 ≥ 0.95:

| Heuristic | container-logistics | order-management | procure-to-pay |
|---|---|---|---|
| FIFO | – | 0.05 | 0.05 |
| LRU | – | 0.05 | 0.05 |
| LFU | – | 0.2 | 0.5 |
| LFU-DA | – | 0.05 | 0.05 |
| Random | 0.1 | 0.02 | 0.1 |
| Lifecycle | – | 0.05 | 0.05 |

Structural precision / Structural recall of the budgeted runs at the budget f · M_H (mean over the seeds of a randomized heuristic):

| Heuristic | Log | f = 0.1 | f = 0.01 | f = 0.005 |
|---|---|---|---|---|
| FIFO | container-logistics | 0.981 / 0.790 | 1.000 / 0.617 | 1.000 / 0.278 |
| FIFO | order-management | 0.953 / 1.000 | 0.945 / 0.624 | 0.947 / 0.451 |
| FIFO | procure-to-pay | 1.000 / 1.000 | 0.810 / 0.705 | 0.723 / 0.523 |
| LRU | container-logistics | 0.981 / 0.790 | 1.000 / 0.544 | 1.000 / 0.278 |
| LRU | order-management | 0.953 / 1.000 | 0.945 / 0.624 | 0.947 / 0.451 |
| LRU | procure-to-pay | 1.000 / 1.000 | 0.833 / 0.705 | 0.750 / 0.523 |
| LFU | container-logistics | 0.956 / 0.733 | 1.000 / 0.436 | 1.000 / 0.119 |
| LFU | order-management | 0.919 / 0.790 | 0.886 / 0.497 | 0.900 / 0.391 |
| LFU | procure-to-pay | 1.000 / 0.682 | 0.833 / 0.318 | 0.750 / 0.193 |
| LFU-DA | container-logistics | 0.981 / 0.790 | 1.000 / 0.544 | 1.000 / 0.278 |
| LFU-DA | order-management | 0.953 / 1.000 | 0.945 / 0.624 | 0.947 / 0.451 |
| LFU-DA | procure-to-pay | 1.000 / 1.000 | 0.808 / 0.682 | 0.723 / 0.523 |
| Random | container-logistics | 0.972 / 0.945 | 0.979 / 0.721 | 1.000 / 0.401 |
| Random | order-management | 0.949 / 1.000 | 0.948 / 0.883 | 0.956 / 0.578 |
| Random | procure-to-pay | 0.978 / 1.000 | 0.826 / 0.755 | 0.756 / 0.564 |
| Lifecycle | container-logistics | 0.981 / 0.790 | 1.000 / 0.544 | 1.000 / 0.205 |
| Lifecycle | order-management | 0.953 / 1.000 | 0.945 / 0.624 | 0.947 / 0.451 |
| Lifecycle | procure-to-pay | 1.000 / 1.000 | 0.833 / 0.705 | 0.723 / 0.523 |

## TOTeM (Liss) (TOTeM)

Unbounded run against the offline model:

| Log | Σ peaks | Structural F1 | peak event_cardinality | peak lifespans | peak log_cardinality |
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

Per log, one line per heuristic:

![Structural F1 of TOTeM (Liss) per log](figures/totem-liss-structural-f1-by-log.png)

PDF: [figures/totem-liss-structural-f1-by-log.pdf](figures/totem-liss-structural-f1-by-log.pdf)

Per heuristic, one line per log:

![Structural F1 of TOTeM (Liss) per heuristic](figures/totem-liss-structural-f1.png)

PDF: [figures/totem-liss-structural-f1.pdf](figures/totem-liss-structural-f1.pdf)

Smallest memory relative to M_H with Structural F1 ≥ 0.95:

| Heuristic | container-logistics | order-management | procure-to-pay |
|---|---|---|---|
| FIFO | 1 | 1 | 1 |
| LRU | 1 | 1 | 1 |
| LFU | 1 | 1 | 1 |
| LFU-DA | 1 | 1 | 1 |
| Random | 1 | 1 | 1 |
| Lifecycle | 1 | 1 | 1 |

Structural precision / Structural recall of the budgeted runs at the budget f · M_H (mean over the seeds of a randomized heuristic):

| Heuristic | Log | f = 0.1 | f = 0.01 | f = 0.005 |
|---|---|---|---|---|
| FIFO | container-logistics | 0.889 / 0.889 | 0.811 / 0.811 | 0.812 / 0.744 |
| FIFO | order-management | 0.908 / 0.908 | 0.800 / 0.800 | 0.812 / 0.544 |
| FIFO | procure-to-pay | 0.842 / 0.842 | 0.782 / 0.733 | 0.700 / 0.546 |
| LRU | container-logistics | 0.867 / 0.867 | 0.767 / 0.767 | 0.713 / 0.656 |
| LRU | order-management | 0.908 / 0.908 | 0.815 / 0.815 | 0.812 / 0.544 |
| LRU | procure-to-pay | 0.842 / 0.842 | 0.800 / 0.750 | 0.767 / 0.596 |
| LFU | container-logistics | 0.744 / 0.744 | 0.789 / 0.789 | 0.750 / 0.689 |
| LFU | order-management | 0.908 / 0.908 | 0.769 / 0.769 | 0.738 / 0.497 |
| LFU | procure-to-pay | 0.658 / 0.658 | 0.618 / 0.583 | 0.611 / 0.480 |
| LFU-DA | container-logistics | 0.867 / 0.867 | 0.767 / 0.767 | 0.762 / 0.700 |
| LFU-DA | order-management | 0.908 / 0.908 | 0.815 / 0.815 | 0.812 / 0.544 |
| LFU-DA | procure-to-pay | 0.842 / 0.842 | 0.691 / 0.650 | 0.722 / 0.563 |
| Random | container-logistics | 0.878 / 0.878 | 0.842 / 0.842 | 0.760 / 0.760 |
| Random | order-management | 0.815 / 0.815 | 0.669 / 0.669 | 0.683 / 0.683 |
| Random | procure-to-pay | 0.738 / 0.738 | 0.723 / 0.723 | 0.662 / 0.633 |
| Lifecycle | container-logistics | 0.878 / 0.878 | 0.767 / 0.767 | 0.738 / 0.678 |
| Lifecycle | order-management | 0.908 / 0.908 | 0.815 / 0.815 | 0.812 / 0.544 |
| Lifecycle | procure-to-pay | 0.842 / 0.842 | 0.809 / 0.758 | 0.800 / 0.621 |

## Processing time per event

![Processing time per event](figures/time-per-event.png)

PDF: [figures/time-per-event.pdf](figures/time-per-event.pdf)

The time of upd for every event of every budgeted run (all fractions f and seeds pooled), timed in a repetition of the run without monitors. Boxes span the quartiles with the median; whiskers reach the 5th and 95th percentiles. Times are kept in bins about 4.7 % wide, so the quantiles are exact to that width. Other stream items (object changes) are not timed.
