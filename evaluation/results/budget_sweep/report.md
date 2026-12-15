# Evaluation: budget_sweep

Generated 2026-12-15 12:55 UTC from commit(s) a9b7b71+dirty, 7100d61+dirty.

- Logs: age-of-empires, angular, container-logistics, hinge, order-management, procure-to-pay
- Heuristics: FIFO, LRU, LFU, LFU-DA, Random, Lifecycle
- Budget fractions f: 0.005, 0.01, 0.02, 0.05, 0.1, 0.2, 0.5, 1

Each budgeted run of a heuristic H has the memory f · M_H, where M_H is the memory H needs to hold the peak of every buffer of the unbounded run (see the table below). Plots show the memory the run actually had relative to M_H; the dashed line marks M_H, at which nothing is evicted.

## Memory needed by each heuristic

M_H is the memory heuristic H needs to hold the peak of every buffer of the unbounded run: the capacities plus the private buffers of H (and of the fallback, for buffers H cannot serve). Σ peaks is the capacity alone, which is what random replacement needs. Every budgeted run of H has the memory f · M_H.

| Algorithm | Log | Σ peaks | M_H FIFO | M_H LRU | M_H LFU | M_H LFU-DA | M_H Random | M_H Lifecycle |
|---|---|---|---|---|---|---|---|---|
| A_ocpt | age-of-empires | 34218 | 68436 | 68436 | 68436 | 68436 | 34218 | 70794 |
| A_ocpt | angular | 32014 | 64028 | 64028 | 64028 | 64028 | 32014 | 64292 |
| A_ocpt | container-logistics | 50802 | 101604 | 101604 | 101604 | 101604 | 50802 | 101662 |
| A_ocpt | hinge | 83175 | 166350 | 166350 | 166350 | 166350 | 83175 | 166430 |
| A_ocpt | order-management | 41981 | 83962 | 83962 | 83962 | 83962 | 41981 | 84042 |
| A_ocpt | procure-to-pay | 24696 | 49392 | 49392 | 49392 | 49392 | 24696 | 49436 |
| OC-DFG (Liss) | age-of-empires | 154576 | 309152 | 309152 | 309152 | 309152 | 154576 | 311510 |
| OC-DFG (Liss) | angular | 2479417 | 4958834 | 4958834 | 4958834 | 4958834 | 2479417 | 4959098 |
| OC-DFG (Liss) | container-logistics | 88154 | 176308 | 176308 | 176308 | 176308 | 88154 | 176366 |
| OC-DFG (Liss) | hinge | 168598 | 337196 | 337196 | 337196 | 337196 | 168598 | 337276 |
| OC-DFG (Liss) | order-management | 158225 | 316450 | 316450 | 316450 | 316450 | 158225 | 316530 |
| OC-DFG (Liss) | procure-to-pay | 44981 | 89962 | 89962 | 89962 | 89962 | 44981 | 90006 |
| OCPN (Liss) | age-of-empires | 288637 | 577274 | 577274 | 577274 | 577274 | 288637 | 579632 |
| OCPN (Liss) | angular | 2535062 | 5070124 | 5070124 | 5070124 | 5070124 | 2535062 | 5070388 |
| OCPN (Liss) | container-logistics | 158399 | 316798 | 316798 | 316798 | 316798 | 158399 | 316856 |
| OCPN (Liss) | hinge | 310815 | 621630 | 621630 | 621630 | 621630 | 310815 | 621710 |
| OCPN (Liss) | order-management | 230944 | 461888 | 461888 | 461888 | 461888 | 230944 | 461968 |
| OCPN (Liss) | procure-to-pay | 76655 | 153310 | 153310 | 153310 | 153310 | 76655 | 153354 |
| TOTeM (Liss) | age-of-empires | 677279 | 1354558 | 1354558 | 1354558 | 1354558 | 677279 | 1356916 |
| TOTeM (Liss) | angular | 15652514 | 31305028 | 31305028 | 31305028 | 31305028 | 15652514 | 31305292 |
| TOTeM (Liss) | container-logistics | 203234 | 406468 | 406468 | 406468 | 406468 | 203234 | 406526 |
| TOTeM (Liss) | hinge | 664861 | 1329722 | 1329722 | 1329722 | 1329722 | 664861 | 1329802 |
| TOTeM (Liss) | order-management | 748926 | 1497852 | 1497852 | 1497852 | 1497852 | 748926 | 1497932 |
| TOTeM (Liss) | procure-to-pay | 97511 | 195022 | 195022 | 195022 | 195022 | 97511 | 195066 |

## A_ocpt (OCPT)

Peaks of the unbounded run, the reference of every budgeted run:

| Log | Σ peaks | peak arc | peak div | peak end | peak obj | peak rel | peak start |
|---|---|---|---|---|---|---|---|
| age-of-empires | 34218 | 9302 | 18491 | 127 | 5054 | 1179 | 65 |
| angular | 32014 | 815 | 2671 | 47 | 28317 | 132 | 32 |
| container-logistics | 50802 | 45 | 36811 | 28 | 13882 | 29 | 7 |
| hinge | 83175 | 62 | 59252 | 30 | 23771 | 40 | 20 |
| order-management | 41981 | 225 | 30829 | 39 | 10840 | 40 | 8 |
| procure-to-pay | 24696 | 34 | 15556 | 22 | 9054 | 22 | 8 |

### Footprint F1 (control flow)

Per log, one line per heuristic:

![Footprint F1 (control flow) of A_ocpt per log](figures/a-ocpt-footprint-control-f1-by-log.png)

PDF: [figures/a-ocpt-footprint-control-f1-by-log.pdf](figures/a-ocpt-footprint-control-f1-by-log.pdf)

Per heuristic, one line per log:

![Footprint F1 (control flow) of A_ocpt per heuristic](figures/a-ocpt-footprint-control-f1.png)

PDF: [figures/a-ocpt-footprint-control-f1.pdf](figures/a-ocpt-footprint-control-f1.pdf)

Smallest memory relative to M_H with Footprint F1 (control flow) ≥ 0.95:

| Heuristic | age-of-empires | angular | container-logistics | hinge | order-management | procure-to-pay |
|---|---|---|---|---|---|---|
| FIFO | 1 | 0.1 | 0.05 | 0.00498 | 0.00993 | 0.00996 |
| LRU | 1 | 0.1 | 0.05 | 0.00498 | 0.02 | 0.00996 |
| LFU | 1 | 0.1 | 0.00998 | 0.02 | 0.02 | 0.00996 |
| LFU-DA | 1 | 0.1 | 0.05 | 0.00498 | 0.02 | 0.00996 |
| Random | 1 | 0.1 | 1 | 0.00498 | 0.00993 | 0.00996 |
| Lifecycle | 1 | 0.1 | 0.02 | 0.005 | 0.02 | 0.00995 |

Footprint precision (control flow) / Footprint fitness (control flow) of the budgeted runs at the budget f · M_H (mean over the seeds of a randomized heuristic):

| Heuristic | Log | f = 0.1 | f = 0.01 | f = 0.005 |
|---|---|---|---|---|
| FIFO | age-of-empires | 1.000 / 0.050 | 1.000 / 0.001 | 1.000 / 0.001 |
| FIFO | angular | 1.000 / 1.000 | 1.000 / 0.029 | 1.000 / 0.015 |
| FIFO | container-logistics | 0.921 / 0.951 | 0.913 / 0.943 | 0.883 / 0.926 |
| FIFO | hinge | 1.000 / 1.000 | 1.000 / 0.960 | 1.000 / 0.967 |
| FIFO | order-management | 0.964 / 1.000 | 1.000 / 0.968 | 1.000 / 0.732 |
| FIFO | procure-to-pay | 1.000 / 1.000 | 1.000 / 1.000 | 0.870 / 0.827 |
| LRU | age-of-empires | 1.000 / 0.044 | 1.000 / 0.002 | 1.000 / 0.001 |
| LRU | angular | 1.000 / 1.000 | 1.000 / 0.030 | 1.000 / 0.019 |
| LRU | container-logistics | 1.000 / 1.000 | 0.917 / 0.902 | 0.917 / 0.902 |
| LRU | hinge | 1.000 / 0.989 | 1.000 / 0.971 | 1.000 / 0.967 |
| LRU | order-management | 0.964 / 1.000 | 1.000 / 0.870 | 1.000 / 0.617 |
| LRU | procure-to-pay | 1.000 / 1.000 | 1.000 / 0.963 | 0.880 / 0.901 |
| LFU | age-of-empires | 1.000 / 0.103 | 1.000 / 0.002 | 1.000 / 0.000 |
| LFU | angular | 1.000 / 0.986 | 1.000 / 0.052 | 1.000 / 0.017 |
| LFU | container-logistics | 1.000 / 0.951 | 1.000 / 0.943 | 1.000 / 0.828 |
| LFU | hinge | 1.000 / 1.000 | 0.960 / 0.798 | 0.988 / 0.585 |
| LFU | order-management | 0.995 / 1.000 | 1.000 / 0.828 | 1.000 / 0.565 |
| LFU | procure-to-pay | 1.000 / 1.000 | 0.920 / 1.000 | 0.893 / 0.926 |
| LFU-DA | age-of-empires | 1.000 / 0.049 | 1.000 / 0.002 | 1.000 / 0.000 |
| LFU-DA | angular | 1.000 / 1.000 | 1.000 / 0.033 | 1.000 / 0.019 |
| LFU-DA | container-logistics | 0.967 / 0.951 | 0.913 / 0.943 | 0.912 / 0.934 |
| LFU-DA | hinge | 1.000 / 1.000 | 1.000 / 0.963 | 0.971 / 0.971 |
| LFU-DA | order-management | 0.964 / 1.000 | 1.000 / 0.897 | 1.000 / 0.799 |
| LFU-DA | procure-to-pay | 1.000 / 1.000 | 1.000 / 1.000 | 0.880 / 0.901 |
| Random | age-of-empires | 1.000 / 0.085 | 1.000 / 0.002 | 1.000 / 0.001 |
| Random | angular | 1.000 / 1.000 | 1.000 / 0.032 | 1.000 / 0.015 |
| Random | container-logistics | 0.917 / 0.921 | 0.917 / 0.948 | 0.895 / 0.933 |
| Random | hinge | 1.000 / 0.996 | 1.000 / 0.979 | 1.000 / 0.965 |
| Random | order-management | 0.986 / 1.000 | 0.971 / 0.989 | 1.000 / 0.726 |
| Random | procure-to-pay | 0.976 / 0.985 | 0.956 / 0.970 | 0.933 / 0.891 |
| Lifecycle | age-of-empires | 1.000 / 0.053 | 1.000 / 0.001 | 1.000 / 0.001 |
| Lifecycle | angular | 1.000 / 1.000 | 1.000 / 0.027 | 1.000 / 0.018 |
| Lifecycle | container-logistics | 1.000 / 1.000 | 0.917 / 0.902 | 0.917 / 0.902 |
| Lifecycle | hinge | 1.000 / 1.000 | 1.000 / 0.971 | 1.000 / 0.926 |
| Lifecycle | order-management | 0.964 / 1.000 | 1.000 / 0.870 | 1.000 / 0.464 |
| Lifecycle | procure-to-pay | 1.000 / 1.000 | 1.000 / 0.963 | 0.892 / 0.716 |

### Footprint F1 (multiplicity)

Per log, one line per heuristic:

![Footprint F1 (multiplicity) of A_ocpt per log](figures/a-ocpt-footprint-multiplicity-f1-by-log.png)

PDF: [figures/a-ocpt-footprint-multiplicity-f1-by-log.pdf](figures/a-ocpt-footprint-multiplicity-f1-by-log.pdf)

Per heuristic, one line per log:

![Footprint F1 (multiplicity) of A_ocpt per heuristic](figures/a-ocpt-footprint-multiplicity-f1.png)

PDF: [figures/a-ocpt-footprint-multiplicity-f1.pdf](figures/a-ocpt-footprint-multiplicity-f1.pdf)

Smallest memory relative to M_H with Footprint F1 (multiplicity) ≥ 0.95:

| Heuristic | age-of-empires | angular | container-logistics | hinge | order-management | procure-to-pay |
|---|---|---|---|---|---|---|
| FIFO | 0.5 | 0.1 | 0.00498 | 0.00498 | 0.00493 | 0.0049 |
| LRU | 0.5 | 0.1 | 0.00498 | 0.00498 | 0.00493 | 0.0049 |
| LFU | 0.5 | 0.05 | 0.00498 | 0.00498 | 0.00993 | 0.0049 |
| LFU-DA | 0.5 | 0.1 | 0.00498 | 0.00498 | 0.00493 | 0.0049 |
| Random | 0.5 | 0.05 | 0.00498 | 0.00498 | 0.00493 | 0.0049 |
| Lifecycle | 1 | 0.1 | 0.005 | 0.005 | 0.00995 | 0.00995 |

Footprint precision (multiplicity) / Footprint fitness (multiplicity) of the budgeted runs at the budget f · M_H (mean over the seeds of a randomized heuristic):

| Heuristic | Log | f = 0.1 | f = 0.01 | f = 0.005 |
|---|---|---|---|---|
| FIFO | age-of-empires | 0.976 / 0.500 | 0.956 / 0.067 | 0.979 / 0.049 |
| FIFO | angular | 1.000 / 1.000 | 0.988 / 0.468 | 1.000 / 0.313 |
| FIFO | container-logistics | 1.000 / 1.000 | 1.000 / 1.000 | 1.000 / 1.000 |
| FIFO | hinge | 1.000 / 1.000 | 1.000 / 1.000 | 1.000 / 0.991 |
| FIFO | order-management | 0.985 / 1.000 | 1.000 / 1.000 | 1.000 / 0.956 |
| FIFO | procure-to-pay | 1.000 / 1.000 | 1.000 / 1.000 | 1.000 / 0.984 |
| LRU | age-of-empires | 1.000 / 0.488 | 1.000 / 0.081 | 0.989 / 0.048 |
| LRU | angular | 1.000 / 1.000 | 1.000 / 0.471 | 1.000 / 0.319 |
| LRU | container-logistics | 1.000 / 1.000 | 1.000 / 1.000 | 1.000 / 1.000 |
| LRU | hinge | 1.000 / 1.000 | 1.000 / 1.000 | 1.000 / 1.000 |
| LRU | order-management | 0.985 / 1.000 | 1.000 / 0.970 | 1.000 / 0.941 |
| LRU | procure-to-pay | 1.000 / 1.000 | 1.000 / 1.000 | 1.000 / 1.000 |
| LFU | age-of-empires | 0.994 / 0.583 | 0.983 / 0.089 | 0.943 / 0.026 |
| LFU | angular | 1.000 / 0.998 | 0.995 / 0.510 | 0.965 / 0.339 |
| LFU | container-logistics | 1.000 / 1.000 | 1.000 / 1.000 | 1.000 / 0.963 |
| LFU | hinge | 1.000 / 1.000 | 0.962 / 0.962 | 1.000 / 0.943 |
| LFU | order-management | 1.000 / 1.000 | 1.000 / 0.963 | 1.000 / 0.844 |
| LFU | procure-to-pay | 1.000 / 1.000 | 1.000 / 1.000 | 1.000 / 1.000 |
| LFU-DA | age-of-empires | 0.987 / 0.493 | 0.952 / 0.091 | 0.989 / 0.047 |
| LFU-DA | angular | 1.000 / 1.000 | 1.000 / 0.471 | 1.000 / 0.300 |
| LFU-DA | container-logistics | 1.000 / 1.000 | 1.000 / 1.000 | 1.000 / 1.000 |
| LFU-DA | hinge | 1.000 / 1.000 | 1.000 / 1.000 | 0.964 / 1.000 |
| LFU-DA | order-management | 0.985 / 1.000 | 1.000 / 0.985 | 1.000 / 0.963 |
| LFU-DA | procure-to-pay | 1.000 / 1.000 | 1.000 / 1.000 | 1.000 / 1.000 |
| Random | age-of-empires | 0.834 / 0.525 | 0.868 / 0.079 | 0.869 / 0.044 |
| Random | angular | 1.000 / 1.000 | 0.921 / 0.432 | 0.881 / 0.310 |
| Random | container-logistics | 1.000 / 1.000 | 1.000 / 1.000 | 1.000 / 1.000 |
| Random | hinge | 1.000 / 1.000 | 1.000 / 1.000 | 1.000 / 1.000 |
| Random | order-management | 0.994 / 1.000 | 0.988 / 0.997 | 1.000 / 0.954 |
| Random | procure-to-pay | 1.000 / 1.000 | 1.000 / 1.000 | 1.000 / 0.990 |
| Lifecycle | age-of-empires | 1.000 / 0.438 | 0.967 / 0.074 | 0.988 / 0.044 |
| Lifecycle | angular | 1.000 / 1.000 | 1.000 / 0.466 | 1.000 / 0.289 |
| Lifecycle | container-logistics | 1.000 / 1.000 | 1.000 / 1.000 | 1.000 / 1.000 |
| Lifecycle | hinge | 1.000 / 1.000 | 1.000 / 1.000 | 1.000 / 0.962 |
| Lifecycle | order-management | 0.985 / 1.000 | 1.000 / 0.970 | 0.945 / 0.798 |
| Lifecycle | procure-to-pay | 1.000 / 1.000 | 1.000 / 1.000 | 0.864 / 0.872 |

### Structural F1

Per log, one line per heuristic:

![Structural F1 of A_ocpt per log](figures/a-ocpt-structural-f1-by-log.png)

PDF: [figures/a-ocpt-structural-f1-by-log.pdf](figures/a-ocpt-structural-f1-by-log.pdf)

Per heuristic, one line per log:

![Structural F1 of A_ocpt per heuristic](figures/a-ocpt-structural-f1.png)

PDF: [figures/a-ocpt-structural-f1.pdf](figures/a-ocpt-structural-f1.pdf)

Smallest memory relative to M_H with Structural F1 ≥ 0.95:

| Heuristic | age-of-empires | angular | container-logistics | hinge | order-management | procure-to-pay |
|---|---|---|---|---|---|---|
| FIFO | 0.5 | 0.5 | 0.05 | 0.05 | 1 | 0.00996 |
| LRU | 0.5 | 0.2 | 0.05 | 0.00998 | 0.1 | 0.0199 |
| LFU | 1 | 0.5 | 0.00498 | 0.05 | 1 | 0.0199 |
| LFU-DA | 0.5 | 0.5 | 0.05 | 0.02 | 0.5 | 0.00996 |
| Random | 0.5 | 0.5 | 0.5 | 0.02 | 1 | 0.05 |
| Lifecycle | 0.5 | 0.2 | 0.02 | 0.01 | 0.2 | 0.02 |

Structural precision / Structural recall of the budgeted runs at the budget f · M_H (mean over the seeds of a randomized heuristic):

| Heuristic | Log | f = 0.1 | f = 0.01 | f = 0.005 |
|---|---|---|---|---|
| FIFO | age-of-empires | 0.874 / 0.607 | 0.853 / 0.078 | 0.898 / 0.057 |
| FIFO | angular | 0.879 / 0.829 | 0.774 / 0.439 | 0.824 / 0.270 |
| FIFO | container-logistics | 0.980 / 0.980 | 0.941 / 0.939 | 0.884 / 0.877 |
| FIFO | hinge | 0.974 / 1.000 | 0.952 / 0.911 | 0.952 / 0.860 |
| FIFO | order-management | 0.836 / 0.936 | 0.801 / 0.828 | 0.831 / 0.765 |
| FIFO | procure-to-pay | 1.000 / 1.000 | 0.943 / 0.976 | 0.907 / 0.866 |
| LRU | age-of-empires | 0.991 / 0.703 | 0.931 / 0.091 | 0.838 / 0.048 |
| LRU | angular | 0.910 / 0.895 | 0.798 / 0.462 | 0.824 / 0.310 |
| LRU | container-logistics | 1.000 / 1.000 | 0.952 / 0.939 | 0.918 / 0.904 |
| LRU | hinge | 0.971 / 0.984 | 0.968 / 0.936 | 0.964 / 0.888 |
| LRU | order-management | 0.948 / 0.993 | 0.835 / 0.826 | 0.821 / 0.776 |
| LRU | procure-to-pay | 1.000 / 1.000 | 0.943 / 0.952 | 0.907 / 0.866 |
| LFU | age-of-empires | 0.809 / 0.584 | 0.851 / 0.109 | 0.750 / 0.034 |
| LFU | angular | 0.944 / 0.902 | 0.808 / 0.472 | 0.807 / 0.309 |
| LFU | container-logistics | 0.959 / 0.980 | 0.956 / 0.939 | 0.959 / 0.945 |
| LFU | hinge | 0.971 / 0.984 | 0.903 / 0.913 | 0.945 / 0.886 |
| LFU | order-management | 0.852 / 0.953 | 0.878 / 0.852 | 0.886 / 0.796 |
| LFU | procure-to-pay | 0.943 / 1.000 | 0.919 / 0.958 | 0.857 / 0.836 |
| LFU-DA | age-of-empires | 0.923 / 0.626 | 0.860 / 0.106 | 0.821 / 0.054 |
| LFU-DA | angular | 0.888 / 0.874 | 0.798 / 0.450 | 0.824 / 0.244 |
| LFU-DA | container-logistics | 0.980 / 0.980 | 0.952 / 0.939 | 0.918 / 0.897 |
| LFU-DA | hinge | 0.974 / 1.000 | 0.964 / 0.930 | 0.964 / 0.882 |
| LFU-DA | order-management | 0.836 / 0.936 | 0.851 / 0.835 | 0.851 / 0.788 |
| LFU-DA | procure-to-pay | 0.943 / 0.976 | 0.943 / 0.976 | 0.907 / 0.884 |
| Random | age-of-empires | 0.765 / 0.628 | 0.749 / 0.096 | 0.783 / 0.053 |
| Random | angular | 0.915 / 0.832 | 0.702 / 0.444 | 0.741 / 0.296 |
| Random | container-logistics | 0.939 / 0.951 | 0.923 / 0.931 | 0.904 / 0.909 |
| Random | hinge | 0.971 / 0.981 | 0.962 / 0.933 | 0.954 / 0.894 |
| Random | order-management | 0.857 / 0.946 | 0.803 / 0.830 | 0.817 / 0.762 |
| Random | procure-to-pay | 0.924 / 0.971 | 0.909 / 0.943 | 0.904 / 0.883 |
| Lifecycle | age-of-empires | 0.989 / 0.601 | 0.874 / 0.083 | 0.871 / 0.046 |
| Lifecycle | angular | 0.910 / 0.895 | 0.798 / 0.424 | 0.831 / 0.278 |
| Lifecycle | container-logistics | 1.000 / 1.000 | 0.939 / 0.939 | 0.918 / 0.911 |
| Lifecycle | hinge | 1.000 / 1.000 | 0.968 / 0.936 | 0.964 / 0.869 |
| Lifecycle | order-management | 0.914 / 0.936 | 0.818 / 0.828 | 0.704 / 0.660 |
| Lifecycle | procure-to-pay | 1.000 / 1.000 | 0.943 / 0.952 | 0.758 / 0.748 |

## OC-DFG (Liss) (OC-DFG)

Peaks of the unbounded run, the reference of every budgeted run:

| Log | Σ peaks | peak arcs | peak objects |
|---|---|---|---|
| age-of-empires | 154576 | 149522 | 5054 |
| angular | 2479417 | 2451100 | 28317 |
| container-logistics | 88154 | 74272 | 13882 |
| hinge | 168598 | 144827 | 23771 |
| order-management | 158225 | 147385 | 10840 |
| procure-to-pay | 44981 | 35927 | 9054 |

### Structural F1

Per log, one line per heuristic:

![Structural F1 of OC-DFG (Liss) per log](figures/oc-dfg-liss-structural-f1-by-log.png)

PDF: [figures/oc-dfg-liss-structural-f1-by-log.pdf](figures/oc-dfg-liss-structural-f1-by-log.pdf)

Per heuristic, one line per log:

![Structural F1 of OC-DFG (Liss) per heuristic](figures/oc-dfg-liss-structural-f1.png)

PDF: [figures/oc-dfg-liss-structural-f1.pdf](figures/oc-dfg-liss-structural-f1.pdf)

Smallest memory relative to M_H with Structural F1 ≥ 0.95:

| Heuristic | age-of-empires | angular | container-logistics | hinge | order-management | procure-to-pay |
|---|---|---|---|---|---|---|
| FIFO | 1 | 1 | 1 | 0.5 | 1 | 0.05 |
| LRU | 1 | 1 | 1 | 0.5 | 1 | 0.05 |
| LFU | 1 | 1 | 1 | 0.5 | 1 | 0.5 |
| LFU-DA | 1 | 1 | 1 | 0.5 | 1 | 0.1 |
| Random | 1 | 1 | 1 | 1 | 0.5 | 0.5 |
| Lifecycle | 1 | 1 | 1 | 0.5 | 1 | 0.05 |

Structural precision / Structural recall of the budgeted runs at the budget f · M_H (mean over the seeds of a randomized heuristic):

| Heuristic | Log | f = 0.1 | f = 0.01 | f = 0.005 |
|---|---|---|---|---|
| FIFO | age-of-empires | 0.742 / 0.351 | 0.615 / 0.093 | 0.565 / 0.056 |
| FIFO | angular | 0.803 / 0.358 | 0.796 / 0.308 | 0.759 / 0.289 |
| FIFO | container-logistics | 0.911 / 0.923 | 0.756 / 0.794 | 0.635 / 0.471 |
| FIFO | hinge | 0.918 / 0.902 | 0.872 / 0.389 | 0.867 / 0.345 |
| FIFO | order-management | 0.952 / 0.905 | 0.578 / 0.279 | 0.578 / 0.275 |
| FIFO | procure-to-pay | 1.000 / 1.000 | 0.917 / 0.765 | 0.790 / 0.539 |
| LRU | age-of-empires | 0.742 / 0.351 | 0.615 / 0.093 | 0.565 / 0.056 |
| LRU | angular | 0.803 / 0.358 | 0.796 / 0.308 | 0.759 / 0.289 |
| LRU | container-logistics | 0.905 / 0.875 | 0.722 / 0.746 | 0.635 / 0.471 |
| LRU | hinge | 0.918 / 0.902 | 0.889 / 0.389 | 0.867 / 0.345 |
| LRU | order-management | 0.952 / 0.905 | 0.578 / 0.279 | 0.578 / 0.233 |
| LRU | procure-to-pay | 1.000 / 1.000 | 1.000 / 0.765 | 0.833 / 0.591 |
| LFU | age-of-empires | 0.742 / 0.351 | 0.407 / 0.207 | 0.413 / 0.158 |
| LFU | angular | 0.803 / 0.358 | 0.767 / 0.305 | 0.742 / 0.295 |
| LFU | container-logistics | 0.547 / 0.764 | 0.504 / 0.613 | 0.440 / 0.327 |
| LFU | hinge | 0.748 / 0.854 | 0.765 / 0.329 | 0.754 / 0.312 |
| LFU | order-management | 0.545 / 0.779 | 0.458 / 0.293 | 0.471 / 0.262 |
| LFU | procure-to-pay | 0.611 / 0.794 | 0.576 / 0.559 | 0.557 / 0.434 |
| LFU-DA | age-of-empires | 0.742 / 0.351 | 0.615 / 0.093 | 0.565 / 0.056 |
| LFU-DA | angular | 0.803 / 0.358 | 0.792 / 0.297 | 0.759 / 0.289 |
| LFU-DA | container-logistics | 0.905 / 0.875 | 0.722 / 0.746 | 0.635 / 0.471 |
| LFU-DA | hinge | 0.918 / 0.902 | 0.872 / 0.389 | 0.867 / 0.345 |
| LFU-DA | order-management | 0.952 / 0.905 | 0.578 / 0.279 | 0.610 / 0.275 |
| LFU-DA | procure-to-pay | 1.000 / 1.000 | 0.773 / 0.745 | 0.857 / 0.591 |
| Random | age-of-empires | 0.464 / 0.359 | 0.465 / 0.104 | 0.442 / 0.079 |
| Random | angular | 0.684 / 0.377 | 0.773 / 0.328 | 0.765 / 0.314 |
| Random | container-logistics | 0.767 / 0.869 | 0.699 / 0.783 | 0.647 / 0.673 |
| Random | hinge | 0.854 / 0.915 | 0.840 / 0.455 | 0.846 / 0.362 |
| Random | order-management | 0.783 / 0.897 | 0.570 / 0.476 | 0.522 / 0.280 |
| Random | procure-to-pay | 0.809 / 0.975 | 0.807 / 0.839 | 0.760 / 0.662 |
| Lifecycle | age-of-empires | 0.729 / 0.314 | 0.561 / 0.058 | 0.472 / 0.030 |
| Lifecycle | angular | 0.803 / 0.358 | 0.796 / 0.308 | 0.759 / 0.288 |
| Lifecycle | container-logistics | 0.905 / 0.875 | 0.794 / 0.746 | 0.667 / 0.471 |
| Lifecycle | hinge | 0.918 / 0.902 | 0.889 / 0.389 | 0.867 / 0.345 |
| Lifecycle | order-management | 0.952 / 0.905 | 0.578 / 0.279 | 0.578 / 0.233 |
| Lifecycle | procure-to-pay | 1.000 / 1.000 | 0.905 / 0.713 | 0.857 / 0.581 |

## OCPN (Liss) (OCPN)

Peaks of the unbounded run, the reference of every budgeted run:

| Log | Σ peaks | peak arcs | peak event_activity | peak objects |
|---|---|---|---|---|
| age-of-empires | 288637 | 149522 | 134061 | 5054 |
| angular | 2535062 | 2451100 | 55645 | 28317 |
| container-logistics | 158399 | 74272 | 70245 | 13882 |
| hinge | 310815 | 144827 | 142217 | 23771 |
| order-management | 230944 | 147385 | 72719 | 10840 |
| procure-to-pay | 76655 | 35927 | 31674 | 9054 |

### Structural F1

Per log, one line per heuristic:

![Structural F1 of OCPN (Liss) per log](figures/ocpn-liss-structural-f1-by-log.png)

PDF: [figures/ocpn-liss-structural-f1-by-log.pdf](figures/ocpn-liss-structural-f1-by-log.pdf)

Per heuristic, one line per log:

![Structural F1 of OCPN (Liss) per heuristic](figures/ocpn-liss-structural-f1.png)

PDF: [figures/ocpn-liss-structural-f1.pdf](figures/ocpn-liss-structural-f1.pdf)

Smallest memory relative to M_H with Structural F1 ≥ 0.95:

| Heuristic | age-of-empires | angular | container-logistics | hinge | order-management | procure-to-pay |
|---|---|---|---|---|---|---|
| FIFO | 1 | 1 | 0.1 | 0.1 | 0.05 | 0.05 |
| LRU | 1 | 1 | 0.1 | 0.1 | 0.05 | 0.05 |
| LFU | 1 | 1 | 0.5 | 0.1 | 0.2 | 0.5 |
| LFU-DA | 1 | 1 | 0.1 | 0.1 | 0.05 | 0.05 |
| Random | 1 | 1 | 0.5 | 0.02 | 0.02 | 0.1 |
| Lifecycle | 1 | 1 | 0.1 | 0.1 | 0.05 | 0.05 |

Structural precision / Structural recall of the budgeted runs at the budget f · M_H (mean over the seeds of a randomized heuristic):

| Heuristic | Log | f = 0.1 | f = 0.01 | f = 0.005 |
|---|---|---|---|---|
| FIFO | age-of-empires | 1.000 / 0.237 | 0.875 / 0.144 | 0.786 / 0.064 |
| FIFO | angular | 1.000 / 0.121 | 1.000 / 0.087 | 1.000 / 0.092 |
| FIFO | container-logistics | 0.953 / 0.980 | 0.850 / 0.683 | 0.816 / 0.310 |
| FIFO | hinge | 1.000 / 1.000 | 0.975 / 0.646 | 1.000 / 0.631 |
| FIFO | order-management | 1.000 / 1.000 | 1.000 / 0.628 | 1.000 / 0.452 |
| FIFO | procure-to-pay | 1.000 / 1.000 | 0.810 / 0.705 | 0.723 / 0.523 |
| LRU | age-of-empires | 1.000 / 0.237 | 0.875 / 0.144 | 0.786 / 0.064 |
| LRU | angular | 1.000 / 0.121 | 1.000 / 0.087 | 1.000 / 0.092 |
| LRU | container-logistics | 0.953 / 0.980 | 0.973 / 0.683 | 0.816 / 0.310 |
| LRU | hinge | 1.000 / 1.000 | 1.000 / 0.646 | 1.000 / 0.631 |
| LRU | order-management | 1.000 / 1.000 | 1.000 / 0.628 | 1.000 / 0.452 |
| LRU | procure-to-pay | 1.000 / 1.000 | 0.833 / 0.705 | 0.750 / 0.523 |
| LFU | age-of-empires | 1.000 / 0.237 | 0.875 / 0.137 | 0.786 / 0.061 |
| LFU | angular | 1.000 / 0.121 | 1.000 / 0.087 | 1.000 / 0.091 |
| LFU | container-logistics | 0.811 / 0.780 | 0.944 / 0.493 | 0.881 / 0.160 |
| LFU | hinge | 1.000 / 0.931 | 1.000 / 0.615 | 1.000 / 0.577 |
| LFU | order-management | 0.995 / 0.810 | 0.987 / 0.513 | 0.989 / 0.398 |
| LFU | procure-to-pay | 1.000 / 0.682 | 0.833 / 0.318 | 0.750 / 0.193 |
| LFU-DA | age-of-empires | 1.000 / 0.237 | 0.875 / 0.144 | 0.786 / 0.064 |
| LFU-DA | angular | 1.000 / 0.121 | 1.000 / 0.087 | 1.000 / 0.092 |
| LFU-DA | container-logistics | 0.953 / 0.980 | 0.973 / 0.683 | 0.816 / 0.310 |
| LFU-DA | hinge | 1.000 / 1.000 | 0.975 / 0.646 | 1.000 / 0.631 |
| LFU-DA | order-management | 1.000 / 1.000 | 1.000 / 0.628 | 1.000 / 0.452 |
| LFU-DA | procure-to-pay | 1.000 / 1.000 | 0.808 / 0.682 | 0.723 / 0.523 |
| Random | age-of-empires | 0.990 / 0.313 | 0.814 / 0.104 | 0.803 / 0.081 |
| Random | angular | 1.000 / 0.144 | 1.000 / 0.092 | 1.000 / 0.089 |
| Random | container-logistics | 0.785 / 0.966 | 0.774 / 0.721 | 0.810 / 0.426 |
| Random | hinge | 0.965 / 0.986 | 0.985 / 0.752 | 0.990 / 0.640 |
| Random | order-management | 0.996 / 1.000 | 0.997 / 0.883 | 1.000 / 0.576 |
| Random | procure-to-pay | 0.978 / 1.000 | 0.826 / 0.755 | 0.756 / 0.564 |
| Lifecycle | age-of-empires | 1.000 / 0.237 | 0.875 / 0.142 | 0.786 / 0.063 |
| Lifecycle | angular | 1.000 / 0.121 | 1.000 / 0.087 | 1.000 / 0.092 |
| Lifecycle | container-logistics | 0.953 / 0.980 | 0.973 / 0.683 | 0.931 / 0.310 |
| Lifecycle | hinge | 1.000 / 1.000 | 1.000 / 0.646 | 1.000 / 0.631 |
| Lifecycle | order-management | 1.000 / 1.000 | 1.000 / 0.628 | 1.000 / 0.452 |
| Lifecycle | procure-to-pay | 1.000 / 1.000 | 0.833 / 0.705 | 0.750 / 0.523 |

## TOTeM (Liss) (TOTeM)

Peaks of the unbounded run, the reference of every budgeted run:

| Log | Σ peaks | peak event_cardinality | peak lifespans | peak log_cardinality |
|---|---|---|---|---|
| age-of-empires | 677279 | 396982 | 5054 | 275243 |
| angular | 15652514 | 55645 | 28317 | 15568552 |
| container-logistics | 203234 | 108258 | 13882 | 81094 |
| hinge | 664861 | 408466 | 23771 | 232624 |
| order-management | 748926 | 188218 | 10840 | 549868 |
| procure-to-pay | 97511 | 41002 | 9054 | 47455 |

### Structural F1

Per log, one line per heuristic:

![Structural F1 of TOTeM (Liss) per log](figures/totem-liss-structural-f1-by-log.png)

PDF: [figures/totem-liss-structural-f1-by-log.pdf](figures/totem-liss-structural-f1-by-log.pdf)

Per heuristic, one line per log:

![Structural F1 of TOTeM (Liss) per heuristic](figures/totem-liss-structural-f1.png)

PDF: [figures/totem-liss-structural-f1.pdf](figures/totem-liss-structural-f1.pdf)

Smallest memory relative to M_H with Structural F1 ≥ 0.95:

| Heuristic | age-of-empires | angular | container-logistics | hinge | order-management | procure-to-pay |
|---|---|---|---|---|---|---|
| FIFO | 1 | 1 | 1 | 1 | 1 | 1 |
| LRU | 1 | 1 | 1 | 1 | 1 | 1 |
| LFU | 1 | 1 | 1 | 1 | 1 | 1 |
| LFU-DA | 1 | 1 | 1 | 1 | 1 | 1 |
| Random | 1 | 0.5 | 1 | 1 | 1 | 1 |
| Lifecycle | 1 | 1 | 1 | 1 | 1 | 1 |

Structural precision / Structural recall of the budgeted runs at the budget f · M_H (mean over the seeds of a randomized heuristic):

| Heuristic | Log | f = 0.1 | f = 0.01 | f = 0.005 |
|---|---|---|---|---|
| FIFO | age-of-empires | 0.789 / 0.652 | 0.711 / 0.300 | 0.674 / 0.222 |
| FIFO | angular | 0.800 / 0.800 | 0.800 / 0.800 | 0.800 / 0.800 |
| FIFO | container-logistics | 0.889 / 0.889 | 0.833 / 0.833 | 0.787 / 0.722 |
| FIFO | hinge | 0.778 / 0.761 | 0.805 / 0.518 | 0.781 / 0.503 |
| FIFO | order-management | 0.908 / 0.908 | 0.800 / 0.800 | 0.812 / 0.544 |
| FIFO | procure-to-pay | 0.842 / 0.842 | 0.764 / 0.717 | 0.678 / 0.530 |
| LRU | age-of-empires | 0.789 / 0.652 | 0.711 / 0.300 | 0.674 / 0.222 |
| LRU | angular | 0.800 / 0.800 | 0.800 / 0.800 | 0.800 / 0.800 |
| LRU | container-logistics | 0.867 / 0.867 | 0.767 / 0.767 | 0.713 / 0.656 |
| LRU | hinge | 0.828 / 0.809 | 0.833 / 0.536 | 0.790 / 0.509 |
| LRU | order-management | 0.908 / 0.908 | 0.815 / 0.815 | 0.812 / 0.544 |
| LRU | procure-to-pay | 0.842 / 0.842 | 0.800 / 0.750 | 0.744 / 0.580 |
| LFU | age-of-empires | 0.789 / 0.652 | 0.633 / 0.269 | 0.600 / 0.200 |
| LFU | angular | 0.800 / 0.800 | 0.800 / 0.800 | 0.800 / 0.800 |
| LFU | container-logistics | 0.856 / 0.856 | 0.811 / 0.811 | 0.775 / 0.711 |
| LFU | hinge | 0.756 / 0.739 | 0.790 / 0.509 | 0.771 / 0.497 |
| LFU | order-management | 0.908 / 0.908 | 0.754 / 0.754 | 0.713 / 0.482 |
| LFU | procure-to-pay | 0.658 / 0.658 | 0.618 / 0.583 | 0.611 / 0.480 |
| LFU-DA | age-of-empires | 0.789 / 0.652 | 0.711 / 0.300 | 0.674 / 0.222 |
| LFU-DA | angular | 0.800 / 0.800 | 0.800 / 0.800 | 0.800 / 0.800 |
| LFU-DA | container-logistics | 0.867 / 0.867 | 0.767 / 0.767 | 0.738 / 0.678 |
| LFU-DA | hinge | 0.822 / 0.803 | 0.805 / 0.518 | 0.790 / 0.509 |
| LFU-DA | order-management | 0.908 / 0.908 | 0.815 / 0.815 | 0.812 / 0.544 |
| LFU-DA | procure-to-pay | 0.842 / 0.842 | 0.636 / 0.600 | 0.633 / 0.496 |
| Random | age-of-empires | 0.752 / 0.702 | 0.631 / 0.306 | 0.619 / 0.264 |
| Random | angular | 0.800 / 0.800 | 0.800 / 0.800 | 0.800 / 0.800 |
| Random | container-logistics | 0.856 / 0.856 | 0.838 / 0.838 | 0.760 / 0.760 |
| Random | hinge | 0.738 / 0.721 | 0.695 / 0.563 | 0.698 / 0.468 |
| Random | order-management | 0.815 / 0.815 | 0.660 / 0.660 | 0.668 / 0.668 |
| Random | procure-to-pay | 0.625 / 0.625 | 0.620 / 0.620 | 0.601 / 0.577 |
| Lifecycle | age-of-empires | 0.789 / 0.652 | 0.709 / 0.288 | 0.700 / 0.181 |
| Lifecycle | angular | 0.800 / 0.800 | 0.800 / 0.800 | 0.800 / 0.800 |
| Lifecycle | container-logistics | 0.878 / 0.878 | 0.767 / 0.767 | 0.738 / 0.678 |
| Lifecycle | hinge | 0.831 / 0.812 | 0.843 / 0.542 | 0.790 / 0.509 |
| Lifecycle | order-management | 0.908 / 0.908 | 0.808 / 0.808 | 0.812 / 0.544 |
| Lifecycle | procure-to-pay | 0.842 / 0.842 | 0.800 / 0.750 | 0.733 / 0.571 |

## Processing time per event

![Processing time per event](figures/time-per-event.png)

PDF: [figures/time-per-event.pdf](figures/time-per-event.pdf)

The time of upd for every event of every budgeted run (all fractions f and seeds pooled), timed in a repetition of the run without monitors. Boxes span the quartiles with the median; whiskers reach the 5th and 95th percentiles. Times are kept in bins about 4.7 % wide, so the quantiles are exact to that width. Other stream items (object changes) are not timed.
