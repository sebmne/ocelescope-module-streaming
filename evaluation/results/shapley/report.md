# Evaluation: shapley

Generated 2026-12-12 09:47 UTC from commit(s) 988b68f+dirty.

- Logs: age-of-empires, angular, container-logistics, hinge, order-management, procure-to-pay
- Heuristics: FIFO, LRU, LFU, LFU-DA, Random, Lifecycle
- Levels f: 0.005, 0.01, 0.02, 0.05, 0.1

In the loss game at the level f, every bounded stream-sized buffer keeps max(1, ⌊f · peak⌋) entries, relative to its own peak in the unbounded run; all other buffers never evict.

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

### Mean contributions of the buffers over f ∈ {0.005, 0.01, 0.02, 0.05, 0.1}

![Mean contributions of the buffers of A_ocpt](figures/a-ocpt-shapley.png)

PDF: [figures/a-ocpt-shapley.pdf](figures/a-ocpt-shapley.pdf)

The Shapley values of the mean loss over the levels, i.e., the mean of the contributions at the single levels; for a heuristic and log, they add up to the mean loss when all stream-sized buffers are bounded. One dot per heuristic and log; buffers ordered by their mean absolute contribution. A value below 0 means that bounding the buffer lowers the loss caused by bounding others.

Mean interaction Ī(a, b) over the levels, with I(a, b) = L({a, b}) − L({a}) − L({b}): above 0, bounding both buffers costs more than the sum of bounding each; below 0, the losses overlap or one bound mitigates the other.

| Heuristic | Log | obj × div |
|---|---|---|
| FIFO | container-logistics | 0.000 |
| LRU | container-logistics | 0.000 |
| LFU | container-logistics | -0.042 |
| LFU-DA | container-logistics | 0.000 |
| Random | container-logistics | 0.000 |
| Lifecycle | container-logistics | 0.000 |
| FIFO | order-management | -0.009 |
| LRU | order-management | -0.009 |
| LFU | order-management | -0.035 |
| LFU-DA | order-management | -0.009 |
| Random | order-management | -0.011 |
| Lifecycle | order-management | -0.009 |
| FIFO | procure-to-pay | 0.000 |
| LRU | procure-to-pay | 0.000 |
| LFU | procure-to-pay | 0.000 |
| LFU-DA | procure-to-pay | 0.000 |
| Random | procure-to-pay | 0.000 |
| Lifecycle | procure-to-pay | 0.000 |
| FIFO | hinge | 0.000 |
| LRU | hinge | 0.000 |
| LFU | hinge | -0.038 |
| LFU-DA | hinge | 0.000 |
| Random | hinge | 0.000 |
| Lifecycle | hinge | 0.000 |
| FIFO | age-of-empires | -0.000 |
| LRU | age-of-empires | -0.000 |
| LFU | age-of-empires | -0.000 |
| LFU-DA | age-of-empires | -0.000 |
| Random | age-of-empires | 0.000 |
| Lifecycle | age-of-empires | -0.000 |
| FIFO | angular | 0.000 |
| LRU | angular | -0.001 |
| LFU | angular | -0.028 |
| LFU-DA | angular | -0.003 |
| Random | angular | 0.000 |
| Lifecycle | angular | -0.001 |

Per level f: the loss L(N) of Footprint F1 (control flow) when all stream-sized buffers are bounded, the contribution (Shapley value) of every buffer to it, which add up to L(N), and the interaction I(a, b) of every pair.

### f = 0.005

| Heuristic | Log | L(N) | div | obj | I(obj × div) |
|---|---|---|---|---|---|
| FIFO | container-logistics | 0.083 | 0.000 | 0.083 | 0.000 |
| LRU | container-logistics | 0.069 | 0.000 | 0.069 | 0.000 |
| LFU | container-logistics | 0.112 | 0.053 | 0.059 | -0.106 |
| LFU-DA | container-logistics | 0.083 | 0.000 | 0.083 | 0.000 |
| Random | container-logistics | 0.083 | 0.000 | 0.083 | 0.000 |
| Lifecycle | container-logistics | 0.047 | 0.000 | 0.047 | 0.000 |
| FIFO | order-management | 0.028 | 0.002 | 0.026 | -0.004 |
| LRU | order-management | 0.032 | 0.002 | 0.031 | -0.004 |
| LFU | order-management | 0.000 | 0.027 | -0.027 | -0.055 |
| LFU-DA | order-management | 0.000 | 0.002 | -0.002 | -0.004 |
| Random | order-management | 0.015 | 0.006 | 0.009 | -0.012 |
| Lifecycle | order-management | 0.032 | 0.002 | 0.031 | -0.004 |
| FIFO | procure-to-pay | 0.064 | 0.000 | 0.064 | 0.000 |
| LRU | procure-to-pay | 0.064 | 0.000 | 0.064 | 0.000 |
| LFU | procure-to-pay | 0.064 | 0.000 | 0.064 | 0.000 |
| LFU-DA | procure-to-pay | 0.064 | 0.000 | 0.064 | 0.000 |
| Random | procure-to-pay | 0.064 | 0.000 | 0.064 | 0.000 |
| Lifecycle | procure-to-pay | 0.064 | 0.000 | 0.064 | 0.000 |
| FIFO | hinge | 0.032 | 0.000 | 0.032 | 0.000 |
| LRU | hinge | 0.032 | 0.000 | 0.032 | 0.000 |
| LFU | hinge | 0.266 | 0.028 | 0.238 | -0.056 |
| LFU-DA | hinge | 0.032 | 0.000 | 0.032 | 0.000 |
| Random | hinge | 0.012 | 0.000 | 0.012 | 0.000 |
| Lifecycle | hinge | 0.032 | 0.000 | 0.032 | 0.000 |
| FIFO | age-of-empires | 0.000 | 0.000 | 0.000 | -0.000 |
| LRU | age-of-empires | 0.000 | 0.000 | 0.000 | -0.000 |
| LFU | age-of-empires | 0.079 | 0.000 | 0.079 | -0.000 |
| LFU-DA | age-of-empires | 0.000 | 0.000 | 0.000 | -0.000 |
| Random | age-of-empires | 0.000 | 0.000 | 0.000 | 0.000 |
| Lifecycle | age-of-empires | 0.000 | 0.000 | 0.000 | -0.000 |
| FIFO | angular | 0.007 | 0.000 | 0.007 | 0.000 |
| LRU | angular | 0.004 | 0.000 | 0.004 | 0.000 |
| LFU | angular | 0.080 | -0.066 | 0.146 | -0.131 |
| LFU-DA | angular | 0.018 | -0.002 | 0.020 | -0.004 |
| Random | angular | 0.000 | 0.000 | 0.000 | 0.000 |
| Lifecycle | angular | 0.004 | 0.000 | 0.004 | 0.000 |

### f = 0.01

| Heuristic | Log | L(N) | div | obj | I(obj × div) |
|---|---|---|---|---|---|
| FIFO | container-logistics | 0.083 | 0.000 | 0.083 | 0.000 |
| LRU | container-logistics | 0.047 | 0.000 | 0.047 | 0.000 |
| LFU | container-logistics | 0.083 | 0.053 | 0.030 | -0.106 |
| LFU-DA | container-logistics | 0.083 | 0.000 | 0.083 | 0.000 |
| Random | container-logistics | 0.083 | 0.000 | 0.083 | 0.000 |
| Lifecycle | container-logistics | 0.047 | 0.000 | 0.047 | 0.000 |
| FIFO | order-management | 0.009 | 0.002 | 0.007 | -0.004 |
| LRU | order-management | 0.001 | 0.002 | -0.001 | -0.004 |
| LFU | order-management | 0.000 | 0.027 | -0.027 | -0.055 |
| LFU-DA | order-management | 0.000 | 0.002 | -0.002 | -0.004 |
| Random | order-management | 0.040 | 0.001 | 0.038 | -0.003 |
| Lifecycle | order-management | 0.001 | 0.002 | -0.001 | -0.004 |
| FIFO | procure-to-pay | 0.064 | 0.000 | 0.064 | 0.000 |
| LRU | procure-to-pay | 0.064 | 0.000 | 0.064 | 0.000 |
| LFU | procure-to-pay | 0.064 | 0.000 | 0.064 | 0.000 |
| LFU-DA | procure-to-pay | 0.064 | 0.000 | 0.064 | 0.000 |
| Random | procure-to-pay | 0.064 | 0.000 | 0.064 | 0.000 |
| Lifecycle | procure-to-pay | 0.064 | 0.000 | 0.064 | 0.000 |
| FIFO | hinge | 0.007 | 0.000 | 0.007 | 0.000 |
| LRU | hinge | 0.007 | 0.000 | 0.007 | 0.000 |
| LFU | hinge | 0.197 | 0.017 | 0.180 | -0.034 |
| LFU-DA | hinge | 0.007 | 0.000 | 0.007 | 0.000 |
| Random | hinge | 0.000 | 0.000 | 0.000 | 0.000 |
| Lifecycle | hinge | 0.007 | 0.000 | 0.007 | 0.000 |
| FIFO | age-of-empires | 0.000 | 0.000 | 0.000 | 0.000 |
| LRU | age-of-empires | 0.000 | 0.000 | 0.000 | 0.000 |
| LFU | age-of-empires | 0.079 | 0.000 | 0.079 | -0.000 |
| LFU-DA | age-of-empires | 0.000 | 0.000 | 0.000 | 0.000 |
| Random | age-of-empires | 0.000 | 0.000 | 0.000 | 0.000 |
| Lifecycle | age-of-empires | 0.000 | 0.000 | 0.000 | 0.000 |
| FIFO | angular | 0.004 | 0.000 | 0.004 | 0.000 |
| LRU | angular | 0.000 | -0.002 | 0.002 | -0.004 |
| LFU | angular | 0.052 | -0.002 | 0.054 | -0.004 |
| LFU-DA | angular | 0.004 | -0.004 | 0.007 | -0.007 |
| Random | angular | 0.000 | 0.000 | 0.000 | 0.000 |
| Lifecycle | angular | 0.000 | -0.002 | 0.002 | -0.004 |

### f = 0.02

| Heuristic | Log | L(N) | div | obj | I(obj × div) |
|---|---|---|---|---|---|
| FIFO | container-logistics | 0.083 | 0.000 | 0.083 | 0.000 |
| LRU | container-logistics | 0.047 | 0.000 | 0.047 | 0.000 |
| LFU | container-logistics | 0.083 | 0.000 | 0.083 | 0.000 |
| LFU-DA | container-logistics | 0.069 | 0.000 | 0.069 | 0.000 |
| Random | container-logistics | 0.083 | 0.000 | 0.083 | 0.000 |
| Lifecycle | container-logistics | 0.000 | 0.000 | 0.000 | 0.000 |
| FIFO | order-management | 0.004 | 0.009 | -0.005 | -0.018 |
| LRU | order-management | 0.000 | 0.009 | -0.009 | -0.018 |
| LFU | order-management | 0.000 | 0.027 | -0.027 | -0.055 |
| LFU-DA | order-management | 0.000 | 0.009 | -0.009 | -0.018 |
| Random | order-management | 0.003 | 0.007 | -0.004 | -0.015 |
| Lifecycle | order-management | 0.000 | 0.009 | -0.009 | -0.018 |
| FIFO | procure-to-pay | 0.064 | 0.000 | 0.064 | 0.000 |
| LRU | procure-to-pay | 0.064 | 0.000 | 0.064 | 0.000 |
| LFU | procure-to-pay | 0.064 | 0.000 | 0.064 | 0.000 |
| LFU-DA | procure-to-pay | 0.064 | 0.000 | 0.064 | 0.000 |
| Random | procure-to-pay | 0.064 | 0.000 | 0.064 | 0.000 |
| Lifecycle | procure-to-pay | 0.064 | 0.000 | 0.064 | 0.000 |
| FIFO | hinge | 0.000 | 0.000 | 0.000 | 0.000 |
| LRU | hinge | 0.000 | 0.000 | 0.000 | 0.000 |
| LFU | hinge | 0.129 | -0.018 | 0.146 | -0.103 |
| LFU-DA | hinge | 0.000 | 0.000 | 0.000 | 0.000 |
| Random | hinge | 0.000 | 0.000 | 0.000 | 0.000 |
| Lifecycle | hinge | 0.000 | 0.000 | 0.000 | 0.000 |
| FIFO | age-of-empires | 0.000 | 0.000 | 0.000 | 0.000 |
| LRU | age-of-empires | 0.000 | 0.000 | 0.000 | 0.000 |
| LFU | age-of-empires | 0.079 | 0.000 | 0.079 | -0.000 |
| LFU-DA | age-of-empires | 0.000 | 0.000 | 0.000 | 0.000 |
| Random | age-of-empires | 0.000 | 0.000 | 0.000 | 0.000 |
| Lifecycle | age-of-empires | 0.000 | 0.000 | 0.000 | 0.000 |
| FIFO | angular | 0.000 | 0.000 | 0.000 | 0.000 |
| LRU | angular | 0.000 | 0.000 | 0.000 | 0.000 |
| LFU | angular | 0.060 | -0.002 | 0.062 | -0.004 |
| LFU-DA | angular | 0.000 | -0.002 | 0.002 | -0.004 |
| Random | angular | 0.000 | 0.000 | 0.000 | 0.000 |
| Lifecycle | angular | 0.000 | 0.000 | 0.000 | 0.000 |

### f = 0.05

| Heuristic | Log | L(N) | div | obj | I(obj × div) |
|---|---|---|---|---|---|
| FIFO | container-logistics | 0.083 | 0.000 | 0.083 | 0.000 |
| LRU | container-logistics | 0.047 | 0.000 | 0.047 | 0.000 |
| LFU | container-logistics | 0.083 | 0.000 | 0.083 | 0.000 |
| LFU-DA | container-logistics | 0.069 | 0.000 | 0.069 | 0.000 |
| Random | container-logistics | 0.083 | 0.000 | 0.083 | 0.000 |
| Lifecycle | container-logistics | 0.000 | 0.000 | 0.000 | 0.000 |
| FIFO | order-management | 0.004 | 0.009 | -0.005 | -0.018 |
| LRU | order-management | 0.000 | 0.009 | -0.009 | -0.018 |
| LFU | order-management | 0.000 | 0.004 | -0.004 | -0.007 |
| LFU-DA | order-management | 0.000 | 0.009 | -0.009 | -0.018 |
| Random | order-management | 0.002 | 0.007 | -0.005 | -0.014 |
| Lifecycle | order-management | 0.000 | 0.009 | -0.009 | -0.018 |
| FIFO | procure-to-pay | 0.000 | 0.000 | 0.000 | 0.000 |
| LRU | procure-to-pay | 0.000 | 0.000 | 0.000 | 0.000 |
| LFU | procure-to-pay | 0.064 | 0.000 | 0.064 | 0.000 |
| LFU-DA | procure-to-pay | 0.064 | 0.000 | 0.064 | 0.000 |
| Random | procure-to-pay | 0.064 | 0.000 | 0.064 | 0.000 |
| Lifecycle | procure-to-pay | 0.000 | 0.000 | 0.000 | 0.000 |
| FIFO | hinge | 0.000 | 0.000 | 0.000 | 0.000 |
| LRU | hinge | 0.000 | 0.000 | 0.000 | 0.000 |
| LFU | hinge | 0.000 | 0.000 | 0.000 | 0.000 |
| LFU-DA | hinge | 0.000 | 0.000 | 0.000 | 0.000 |
| Random | hinge | 0.000 | 0.000 | 0.000 | 0.000 |
| Lifecycle | hinge | 0.000 | 0.000 | 0.000 | 0.000 |
| FIFO | age-of-empires | 0.000 | 0.000 | 0.000 | 0.000 |
| LRU | age-of-empires | 0.000 | 0.000 | 0.000 | 0.000 |
| LFU | age-of-empires | 0.079 | 0.000 | 0.079 | -0.000 |
| LFU-DA | age-of-empires | 0.000 | 0.000 | 0.000 | 0.000 |
| Random | age-of-empires | 0.000 | 0.000 | 0.000 | 0.000 |
| Lifecycle | age-of-empires | 0.000 | 0.000 | 0.000 | 0.000 |
| FIFO | angular | 0.000 | 0.000 | 0.000 | 0.000 |
| LRU | angular | 0.000 | 0.000 | 0.000 | 0.000 |
| LFU | angular | 0.007 | 0.000 | 0.007 | 0.000 |
| LFU-DA | angular | 0.000 | 0.000 | 0.000 | 0.000 |
| Random | angular | 0.000 | 0.000 | 0.000 | 0.000 |
| Lifecycle | angular | 0.000 | 0.000 | 0.000 | 0.000 |

### f = 0.1

| Heuristic | Log | L(N) | div | obj | I(obj × div) |
|---|---|---|---|---|---|
| FIFO | container-logistics | 0.079 | 0.000 | 0.079 | 0.000 |
| LRU | container-logistics | 0.000 | 0.000 | 0.000 | 0.000 |
| LFU | container-logistics | 0.083 | 0.000 | 0.083 | 0.000 |
| LFU-DA | container-logistics | 0.020 | 0.000 | 0.020 | 0.000 |
| Random | container-logistics | 0.077 | 0.000 | 0.077 | 0.000 |
| Lifecycle | container-logistics | 0.000 | 0.000 | 0.000 | 0.000 |
| FIFO | order-management | 0.001 | 0.000 | 0.001 | 0.000 |
| LRU | order-management | 0.000 | 0.000 | 0.000 | 0.000 |
| LFU | order-management | 0.000 | 0.001 | -0.001 | -0.002 |
| LFU-DA | order-management | 0.000 | 0.000 | 0.000 | 0.000 |
| Random | order-management | 0.001 | 0.005 | -0.004 | -0.011 |
| Lifecycle | order-management | 0.000 | 0.000 | 0.000 | 0.000 |
| FIFO | procure-to-pay | 0.000 | 0.000 | 0.000 | 0.000 |
| LRU | procure-to-pay | 0.000 | 0.000 | 0.000 | 0.000 |
| LFU | procure-to-pay | 0.064 | 0.000 | 0.064 | 0.000 |
| LFU-DA | procure-to-pay | 0.064 | 0.000 | 0.064 | 0.000 |
| Random | procure-to-pay | 0.064 | 0.000 | 0.064 | 0.000 |
| Lifecycle | procure-to-pay | 0.000 | 0.000 | 0.000 | 0.000 |
| FIFO | hinge | 0.000 | 0.000 | 0.000 | 0.000 |
| LRU | hinge | 0.000 | 0.000 | 0.000 | 0.000 |
| LFU | hinge | 0.000 | 0.000 | 0.000 | 0.000 |
| LFU-DA | hinge | 0.000 | 0.000 | 0.000 | 0.000 |
| Random | hinge | 0.000 | 0.000 | 0.000 | 0.000 |
| Lifecycle | hinge | 0.000 | 0.000 | 0.000 | 0.000 |
| FIFO | age-of-empires | 0.000 | 0.000 | 0.000 | 0.000 |
| LRU | age-of-empires | 0.000 | 0.000 | 0.000 | 0.000 |
| LFU | age-of-empires | 0.055 | 0.000 | 0.055 | -0.000 |
| LFU-DA | age-of-empires | 0.000 | 0.000 | 0.000 | 0.000 |
| Random | age-of-empires | 0.000 | 0.000 | 0.000 | 0.000 |
| Lifecycle | age-of-empires | 0.000 | 0.000 | 0.000 | 0.000 |
| FIFO | angular | 0.000 | 0.000 | 0.000 | 0.000 |
| LRU | angular | 0.000 | 0.000 | 0.000 | 0.000 |
| LFU | angular | 0.000 | 0.000 | 0.000 | 0.000 |
| LFU-DA | angular | 0.000 | 0.000 | 0.000 | 0.000 |
| Random | angular | 0.000 | 0.000 | 0.000 | 0.000 |
| Lifecycle | angular | 0.000 | 0.000 | 0.000 | 0.000 |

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

### Mean contributions of the buffers over f ∈ {0.005, 0.01, 0.02, 0.05, 0.1}

![Mean contributions of the buffers of OC-DFG (Liss)](figures/oc-dfg-liss-shapley.png)

PDF: [figures/oc-dfg-liss-shapley.pdf](figures/oc-dfg-liss-shapley.pdf)

The Shapley values of the mean loss over the levels, i.e., the mean of the contributions at the single levels; for a heuristic and log, they add up to the mean loss when all stream-sized buffers are bounded. One dot per heuristic and log; buffers ordered by their mean absolute contribution. A value below 0 means that bounding the buffer lowers the loss caused by bounding others.

Mean interaction Ī(a, b) over the levels, with I(a, b) = L({a, b}) − L({a}) − L({b}): above 0, bounding both buffers costs more than the sum of bounding each; below 0, the losses overlap or one bound mitigates the other.

| Heuristic | Log | objects × arcs |
|---|---|---|
| FIFO | container-logistics | -0.085 |
| LRU | container-logistics | -0.040 |
| LFU | container-logistics | 0.096 |
| LFU-DA | container-logistics | -0.058 |
| Random | container-logistics | -0.053 |
| Lifecycle | container-logistics | -0.031 |
| FIFO | order-management | -0.109 |
| LRU | order-management | -0.111 |
| LFU | order-management | 0.003 |
| LFU-DA | order-management | -0.104 |
| Random | order-management | -0.076 |
| Lifecycle | order-management | -0.108 |
| FIFO | procure-to-pay | -0.003 |
| LRU | procure-to-pay | -0.000 |
| LFU | procure-to-pay | 0.156 |
| LFU-DA | procure-to-pay | 0.009 |
| Random | procure-to-pay | 0.006 |
| Lifecycle | procure-to-pay | 0.000 |
| FIFO | hinge | -0.057 |
| LRU | hinge | -0.036 |
| LFU | hinge | 0.004 |
| LFU-DA | hinge | -0.051 |
| Random | hinge | -0.045 |
| Lifecycle | hinge | -0.033 |
| FIFO | age-of-empires | -0.297 |
| LRU | age-of-empires | -0.233 |
| LFU | age-of-empires | -0.540 |
| LFU-DA | age-of-empires | -0.272 |
| Random | age-of-empires | -0.320 |
| Lifecycle | age-of-empires | -0.228 |
| FIFO | angular | -0.277 |
| LRU | angular | -0.252 |
| LFU | angular | -0.270 |
| LFU-DA | angular | -0.260 |
| Random | angular | -0.328 |
| Lifecycle | angular | -0.252 |

Per level f: the loss L(N) of Structural F1 when all stream-sized buffers are bounded, the contribution (Shapley value) of every buffer to it, which add up to L(N), and the interaction I(a, b) of every pair.

### f = 0.005

| Heuristic | Log | L(N) | arcs | objects | I(objects × arcs) |
|---|---|---|---|---|---|
| FIFO | container-logistics | 0.397 | 0.272 | 0.125 | -0.153 |
| LRU | container-logistics | 0.419 | 0.312 | 0.107 | -0.074 |
| LFU | container-logistics | 0.557 | 0.363 | 0.194 | 0.028 |
| LFU-DA | container-logistics | 0.424 | 0.287 | 0.136 | -0.122 |
| Random | container-logistics | 0.332 | 0.218 | 0.114 | -0.065 |
| Lifecycle | container-logistics | 0.386 | 0.305 | 0.081 | -0.088 |
| FIFO | order-management | 0.617 | 0.540 | 0.077 | -0.161 |
| LRU | order-management | 0.617 | 0.540 | 0.077 | -0.161 |
| LFU | order-management | 0.590 | 0.484 | 0.107 | -0.273 |
| LFU-DA | order-management | 0.611 | 0.537 | 0.074 | -0.167 |
| Random | order-management | 0.503 | 0.379 | 0.123 | -0.067 |
| Lifecycle | order-management | 0.617 | 0.540 | 0.077 | -0.161 |
| FIFO | procure-to-pay | 0.319 | 0.194 | 0.125 | 0.013 |
| LRU | procure-to-pay | 0.312 | 0.190 | 0.121 | 0.006 |
| LFU | procure-to-pay | 0.425 | 0.210 | 0.215 | 0.046 |
| LFU-DA | procure-to-pay | 0.326 | 0.197 | 0.129 | 0.020 |
| Random | procure-to-pay | 0.314 | 0.160 | 0.154 | 0.071 |
| Lifecycle | procure-to-pay | 0.312 | 0.190 | 0.121 | 0.006 |
| FIFO | hinge | 0.510 | 0.414 | 0.096 | -0.075 |
| LRU | hinge | 0.510 | 0.420 | 0.090 | -0.063 |
| LFU | hinge | 0.558 | 0.432 | 0.126 | -0.038 |
| LFU-DA | hinge | 0.510 | 0.420 | 0.090 | -0.063 |
| Random | hinge | 0.485 | 0.407 | 0.079 | -0.044 |
| Lifecycle | hinge | 0.507 | 0.418 | 0.089 | -0.066 |
| FIFO | age-of-empires | 0.799 | 0.619 | 0.180 | -0.482 |
| LRU | age-of-empires | 0.817 | 0.643 | 0.173 | -0.434 |
| LFU | age-of-empires | 0.730 | 0.539 | 0.191 | -0.642 |
| LFU-DA | age-of-empires | 0.818 | 0.640 | 0.178 | -0.441 |
| Random | age-of-empires | 0.794 | 0.609 | 0.185 | -0.466 |
| Lifecycle | age-of-empires | 0.817 | 0.644 | 0.173 | -0.432 |
| FIFO | angular | 0.565 | 0.346 | 0.219 | -0.419 |
| LRU | angular | 0.573 | 0.356 | 0.217 | -0.399 |
| LFU | angular | 0.799 | 0.474 | 0.325 | -0.163 |
| LFU-DA | angular | 0.574 | 0.357 | 0.217 | -0.396 |
| Random | angular | 0.555 | 0.321 | 0.234 | -0.439 |
| Lifecycle | angular | 0.573 | 0.356 | 0.217 | -0.399 |

### f = 0.01

| Heuristic | Log | L(N) | arcs | objects | I(objects × arcs) |
|---|---|---|---|---|---|
| FIFO | container-logistics | 0.258 | 0.146 | 0.113 | -0.052 |
| LRU | container-logistics | 0.229 | 0.146 | 0.083 | -0.052 |
| LFU | container-logistics | 0.421 | 0.224 | 0.197 | 0.104 |
| LFU-DA | container-logistics | 0.270 | 0.154 | 0.116 | -0.036 |
| Random | container-logistics | 0.263 | 0.147 | 0.116 | -0.057 |
| Lifecycle | container-logistics | 0.225 | 0.150 | 0.076 | -0.044 |
| FIFO | order-management | 0.597 | 0.491 | 0.106 | -0.100 |
| LRU | order-management | 0.533 | 0.459 | 0.074 | -0.163 |
| LFU | order-management | 0.605 | 0.464 | 0.141 | -0.153 |
| LFU-DA | order-management | 0.588 | 0.487 | 0.101 | -0.109 |
| Random | order-management | 0.360 | 0.239 | 0.122 | -0.069 |
| Lifecycle | order-management | 0.533 | 0.459 | 0.074 | -0.163 |
| FIFO | procure-to-pay | 0.215 | 0.082 | 0.133 | 0.044 |
| LRU | procure-to-pay | 0.187 | 0.068 | 0.119 | 0.016 |
| LFU | procure-to-pay | 0.409 | 0.146 | 0.263 | 0.173 |
| LFU-DA | procure-to-pay | 0.195 | 0.068 | 0.127 | 0.017 |
| Random | procure-to-pay | 0.185 | 0.070 | 0.114 | -0.008 |
| Lifecycle | procure-to-pay | 0.215 | 0.086 | 0.129 | 0.053 |
| FIFO | hinge | 0.507 | 0.428 | 0.079 | -0.046 |
| LRU | hinge | 0.507 | 0.434 | 0.073 | -0.034 |
| LFU | hinge | 0.558 | 0.441 | 0.117 | -0.019 |
| LFU-DA | hinge | 0.507 | 0.433 | 0.074 | -0.037 |
| Random | hinge | 0.251 | 0.186 | 0.065 | -0.056 |
| Lifecycle | hinge | 0.507 | 0.434 | 0.073 | -0.034 |
| FIFO | age-of-empires | 0.767 | 0.597 | 0.169 | -0.400 |
| LRU | age-of-empires | 0.755 | 0.613 | 0.142 | -0.369 |
| LFU | age-of-empires | 0.695 | 0.492 | 0.203 | -0.610 |
| LFU-DA | age-of-empires | 0.771 | 0.614 | 0.157 | -0.368 |
| Random | age-of-empires | 0.718 | 0.550 | 0.168 | -0.409 |
| Lifecycle | age-of-empires | 0.755 | 0.614 | 0.141 | -0.366 |
| FIFO | angular | 0.560 | 0.355 | 0.205 | -0.354 |
| LRU | angular | 0.559 | 0.358 | 0.201 | -0.349 |
| LFU | angular | 0.565 | 0.356 | 0.209 | -0.352 |
| LFU-DA | angular | 0.559 | 0.358 | 0.202 | -0.350 |
| Random | angular | 0.583 | 0.369 | 0.214 | -0.404 |
| Lifecycle | angular | 0.559 | 0.358 | 0.201 | -0.349 |

### f = 0.02

| Heuristic | Log | L(N) | arcs | objects | I(objects × arcs) |
|---|---|---|---|---|---|
| FIFO | container-logistics | 0.213 | 0.124 | 0.089 | -0.095 |
| LRU | container-logistics | 0.225 | 0.150 | 0.076 | -0.044 |
| LFU | container-logistics | 0.406 | 0.217 | 0.190 | 0.090 |
| LFU-DA | container-logistics | 0.241 | 0.144 | 0.097 | -0.056 |
| Random | container-logistics | 0.232 | 0.114 | 0.118 | -0.050 |
| Lifecycle | container-logistics | 0.189 | 0.161 | 0.028 | -0.021 |
| FIFO | order-management | 0.215 | 0.121 | 0.094 | -0.123 |
| LRU | order-management | 0.203 | 0.118 | 0.086 | -0.130 |
| LFU | order-management | 0.442 | 0.239 | 0.203 | 0.114 |
| LFU-DA | order-management | 0.223 | 0.125 | 0.098 | -0.115 |
| Random | order-management | 0.195 | 0.085 | 0.110 | -0.090 |
| Lifecycle | order-management | 0.203 | 0.118 | 0.086 | -0.130 |
| FIFO | procure-to-pay | 0.117 | 0.047 | 0.070 | -0.053 |
| LRU | procure-to-pay | 0.147 | 0.062 | 0.085 | -0.023 |
| LFU | procure-to-pay | 0.355 | 0.151 | 0.204 | 0.155 |
| LFU-DA | procure-to-pay | 0.213 | 0.084 | 0.129 | 0.021 |
| Random | procure-to-pay | 0.134 | 0.021 | 0.114 | -0.009 |
| Lifecycle | procure-to-pay | 0.112 | 0.044 | 0.068 | -0.058 |
| FIFO | hinge | 0.462 | 0.413 | 0.050 | -0.077 |
| LRU | hinge | 0.459 | 0.422 | 0.037 | -0.057 |
| LFU | hinge | 0.558 | 0.450 | 0.108 | -0.002 |
| LFU-DA | hinge | 0.462 | 0.419 | 0.044 | -0.065 |
| Random | hinge | 0.146 | 0.077 | 0.069 | -0.045 |
| Lifecycle | hinge | 0.459 | 0.429 | 0.030 | -0.044 |
| FIFO | age-of-empires | 0.700 | 0.563 | 0.136 | -0.328 |
| LRU | age-of-empires | 0.701 | 0.618 | 0.083 | -0.218 |
| LFU | age-of-empires | 0.681 | 0.451 | 0.230 | -0.553 |
| LFU-DA | age-of-empires | 0.700 | 0.575 | 0.124 | -0.304 |
| Random | age-of-empires | 0.652 | 0.507 | 0.145 | -0.331 |
| Lifecycle | age-of-empires | 0.700 | 0.622 | 0.079 | -0.211 |
| FIFO | angular | 0.547 | 0.374 | 0.172 | -0.309 |
| LRU | angular | 0.555 | 0.380 | 0.174 | -0.297 |
| LFU | angular | 0.560 | 0.358 | 0.202 | -0.342 |
| LFU-DA | angular | 0.555 | 0.377 | 0.178 | -0.304 |
| Random | angular | 0.574 | 0.381 | 0.194 | -0.359 |
| Lifecycle | angular | 0.555 | 0.380 | 0.174 | -0.297 |

### f = 0.05

| Heuristic | Log | L(N) | arcs | objects | I(objects × arcs) |
|---|---|---|---|---|---|
| FIFO | container-logistics | 0.158 | 0.072 | 0.086 | -0.078 |
| LRU | container-logistics | 0.142 | 0.094 | 0.048 | -0.033 |
| LFU | container-logistics | 0.407 | 0.186 | 0.221 | 0.152 |
| LFU-DA | container-logistics | 0.164 | 0.083 | 0.081 | -0.055 |
| Random | container-logistics | 0.190 | 0.061 | 0.129 | -0.028 |
| Lifecycle | container-logistics | 0.128 | 0.108 | 0.019 | -0.004 |
| FIFO | order-management | 0.144 | 0.031 | 0.112 | -0.081 |
| LRU | order-management | 0.139 | 0.052 | 0.087 | -0.039 |
| LFU | order-management | 0.367 | 0.152 | 0.215 | 0.160 |
| LFU-DA | order-management | 0.146 | 0.033 | 0.113 | -0.079 |
| Random | order-management | 0.177 | 0.066 | 0.112 | -0.084 |
| Lifecycle | order-management | 0.145 | 0.055 | 0.090 | -0.033 |
| FIFO | procure-to-pay | 0.000 | -0.009 | 0.009 | -0.019 |
| LRU | procure-to-pay | 0.000 | 0.000 | 0.000 | 0.000 |
| LFU | procure-to-pay | 0.318 | 0.100 | 0.219 | 0.200 |
| LFU-DA | procure-to-pay | 0.115 | -0.002 | 0.117 | -0.004 |
| Random | procure-to-pay | 0.116 | 0.004 | 0.112 | -0.009 |
| Lifecycle | procure-to-pay | 0.034 | 0.000 | 0.034 | 0.000 |
| FIFO | hinge | 0.263 | 0.201 | 0.063 | -0.033 |
| LRU | hinge | 0.245 | 0.206 | 0.039 | -0.023 |
| LFU | hinge | 0.304 | 0.230 | 0.074 | 0.025 |
| LFU-DA | hinge | 0.248 | 0.198 | 0.050 | -0.038 |
| Random | hinge | 0.130 | 0.060 | 0.069 | -0.040 |
| Lifecycle | hinge | 0.241 | 0.212 | 0.029 | -0.011 |
| FIFO | age-of-empires | 0.593 | 0.500 | 0.093 | -0.186 |
| LRU | age-of-empires | 0.593 | 0.540 | 0.053 | -0.106 |
| LFU | age-of-empires | 0.604 | 0.345 | 0.258 | -0.495 |
| LFU-DA | age-of-empires | 0.593 | 0.508 | 0.085 | -0.171 |
| Random | age-of-empires | 0.598 | 0.497 | 0.100 | -0.240 |
| Lifecycle | age-of-empires | 0.593 | 0.541 | 0.052 | -0.104 |
| FIFO | angular | 0.532 | 0.385 | 0.147 | -0.273 |
| LRU | angular | 0.545 | 0.406 | 0.138 | -0.230 |
| LFU | angular | 0.548 | 0.392 | 0.156 | -0.259 |
| LFU-DA | angular | 0.545 | 0.397 | 0.147 | -0.248 |
| Random | angular | 0.541 | 0.375 | 0.166 | -0.222 |
| Lifecycle | angular | 0.545 | 0.406 | 0.138 | -0.230 |

### f = 0.1

| Heuristic | Log | L(N) | arcs | objects | I(objects × arcs) |
|---|---|---|---|---|---|
| FIFO | container-logistics | 0.128 | 0.087 | 0.041 | -0.047 |
| LRU | container-logistics | 0.110 | 0.110 | 0.000 | 0.000 |
| LFU | container-logistics | 0.360 | 0.164 | 0.196 | 0.108 |
| LFU-DA | container-logistics | 0.110 | 0.100 | 0.011 | -0.021 |
| Random | container-logistics | 0.168 | 0.060 | 0.108 | -0.065 |
| Lifecycle | container-logistics | 0.110 | 0.110 | 0.000 | 0.000 |
| FIFO | order-management | 0.130 | 0.027 | 0.103 | -0.083 |
| LRU | order-management | 0.086 | 0.038 | 0.047 | -0.059 |
| LFU | order-management | 0.362 | 0.151 | 0.211 | 0.166 |
| LFU-DA | order-management | 0.152 | 0.042 | 0.111 | -0.053 |
| Random | order-management | 0.151 | 0.033 | 0.118 | -0.071 |
| Lifecycle | order-management | 0.086 | 0.043 | 0.043 | -0.051 |
| FIFO | procure-to-pay | 0.000 | 0.000 | 0.000 | 0.000 |
| LRU | procure-to-pay | 0.000 | 0.000 | 0.000 | 0.000 |
| LFU | procure-to-pay | 0.325 | 0.103 | 0.222 | 0.206 |
| LFU-DA | procure-to-pay | 0.111 | -0.004 | 0.115 | -0.008 |
| Random | procure-to-pay | 0.129 | 0.019 | 0.110 | -0.012 |
| Lifecycle | procure-to-pay | 0.019 | 0.000 | 0.019 | 0.000 |
| FIFO | hinge | 0.096 | 0.057 | 0.039 | -0.055 |
| LRU | hinge | 0.109 | 0.082 | 0.026 | -0.004 |
| LFU | hinge | 0.198 | 0.112 | 0.086 | 0.054 |
| LFU-DA | hinge | 0.096 | 0.059 | 0.037 | -0.051 |
| Random | hinge | 0.137 | 0.071 | 0.066 | -0.039 |
| Lifecycle | hinge | 0.091 | 0.080 | 0.011 | -0.009 |
| FIFO | age-of-empires | 0.456 | 0.415 | 0.041 | -0.087 |
| LRU | age-of-empires | 0.455 | 0.439 | 0.016 | -0.040 |
| LFU | age-of-empires | 0.567 | 0.260 | 0.307 | -0.398 |
| LFU-DA | age-of-empires | 0.455 | 0.421 | 0.033 | -0.075 |
| Random | age-of-empires | 0.547 | 0.481 | 0.067 | -0.156 |
| Lifecycle | age-of-empires | 0.459 | 0.446 | 0.013 | -0.025 |
| FIFO | angular | 0.531 | 0.488 | 0.043 | -0.032 |
| LRU | angular | 0.540 | 0.512 | 0.028 | 0.015 |
| LFU | angular | 0.519 | 0.387 | 0.131 | -0.233 |
| LFU-DA | angular | 0.544 | 0.504 | 0.040 | -0.000 |
| Random | angular | 0.628 | 0.501 | 0.126 | -0.216 |
| Lifecycle | angular | 0.540 | 0.512 | 0.028 | 0.015 |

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

### Mean contributions of the buffers over f ∈ {0.005, 0.01, 0.02, 0.05, 0.1}

![Mean contributions of the buffers of OCPN (Liss)](figures/ocpn-liss-shapley.png)

PDF: [figures/ocpn-liss-shapley.pdf](figures/ocpn-liss-shapley.pdf)

The Shapley values of the mean loss over the levels, i.e., the mean of the contributions at the single levels; for a heuristic and log, they add up to the mean loss when all stream-sized buffers are bounded. One dot per heuristic and log; buffers ordered by their mean absolute contribution. A value below 0 means that bounding the buffer lowers the loss caused by bounding others.

Mean interaction Ī(a, b) over the levels, with I(a, b) = L({a, b}) − L({a}) − L({b}): above 0, bounding both buffers costs more than the sum of bounding each; below 0, the losses overlap or one bound mitigates the other.

| Heuristic | Log | arcs × event_activity | objects × arcs | objects × event_activity |
|---|---|---|---|---|
| FIFO | container-logistics | -0.032 | -0.039 | -0.017 |
| LRU | container-logistics | -0.032 | -0.038 | -0.017 |
| LFU | container-logistics | -0.032 | 0.027 | -0.012 |
| LFU-DA | container-logistics | -0.032 | -0.040 | -0.017 |
| Random | container-logistics | 0.004 | -0.023 | -0.012 |
| Lifecycle | container-logistics | -0.032 | -0.029 | -0.017 |
| FIFO | order-management | -0.021 | 0.016 | -0.000 |
| LRU | order-management | -0.021 | 0.019 | -0.000 |
| LFU | order-management | -0.021 | 0.093 | 0.002 |
| LFU-DA | order-management | -0.021 | 0.017 | -0.000 |
| Random | order-management | 0.001 | 0.023 | -0.000 |
| Lifecycle | order-management | -0.021 | 0.019 | -0.000 |
| FIFO | procure-to-pay | -0.076 | 0.036 | -0.001 |
| LRU | procure-to-pay | -0.076 | 0.038 | -0.001 |
| LFU | procure-to-pay | -0.076 | 0.264 | 0.003 |
| LFU-DA | procure-to-pay | -0.076 | 0.043 | -0.001 |
| Random | procure-to-pay | -0.017 | 0.027 | -0.001 |
| Lifecycle | procure-to-pay | -0.076 | 0.038 | -0.001 |
| FIFO | hinge | 0.000 | -0.017 | 0.000 |
| LRU | hinge | 0.000 | -0.018 | 0.000 |
| LFU | hinge | 0.000 | 0.005 | 0.000 |
| LFU-DA | hinge | 0.000 | -0.018 | 0.000 |
| Random | hinge | 0.000 | -0.006 | 0.000 |
| Lifecycle | hinge | 0.000 | -0.015 | 0.000 |
| FIFO | age-of-empires | -0.090 | -0.006 | 0.002 |
| LRU | age-of-empires | -0.090 | -0.002 | 0.001 |
| LFU | age-of-empires | -0.090 | -0.114 | 0.074 |
| LFU-DA | age-of-empires | -0.090 | -0.003 | 0.001 |
| Random | age-of-empires | -0.029 | -0.003 | 0.002 |
| Lifecycle | age-of-empires | -0.090 | -0.002 | 0.001 |
| FIFO | angular | -0.248 | -0.018 | 0.017 |
| LRU | angular | -0.248 | -0.016 | 0.016 |
| LFU | angular | -0.248 | -0.055 | 0.041 |
| LFU-DA | angular | -0.248 | -0.018 | 0.018 |
| Random | angular | -0.221 | -0.021 | 0.018 |
| Lifecycle | angular | -0.248 | -0.016 | 0.016 |

Per level f: the loss L(N) of Structural F1 when all stream-sized buffers are bounded, the contribution (Shapley value) of every buffer to it, which add up to L(N), and the interaction I(a, b) of every pair.

### f = 0.005

| Heuristic | Log | L(N) | arcs | event_activity | objects | I(arcs × event_activity) | I(objects × arcs) | I(objects × event_activity) |
|---|---|---|---|---|---|---|---|---|
| FIFO | container-logistics | 0.563 | 0.252 | 0.235 | 0.076 | -0.168 | -0.102 | -0.064 |
| LRU | container-logistics | 0.563 | 0.257 | 0.235 | 0.071 | -0.168 | -0.093 | -0.065 |
| LFU | container-logistics | 0.729 | 0.312 | 0.256 | 0.162 | -0.168 | -0.002 | -0.042 |
| LFU-DA | container-logistics | 0.563 | 0.252 | 0.235 | 0.076 | -0.168 | -0.102 | -0.064 |
| Random | container-logistics | 0.446 | 0.129 | 0.219 | 0.098 | 0.013 | -0.029 | -0.049 |
| Lifecycle | container-logistics | 0.551 | 0.254 | 0.233 | 0.064 | -0.168 | -0.102 | -0.070 |
| FIFO | order-management | 0.283 | 0.227 | 0.031 | 0.025 | -0.062 | 0.042 | 0.000 |
| LRU | order-management | 0.307 | 0.239 | 0.031 | 0.037 | -0.062 | 0.067 | 0.000 |
| LFU | order-management | 0.357 | 0.238 | 0.032 | 0.087 | -0.062 | 0.068 | 0.006 |
| LFU-DA | order-management | 0.289 | 0.230 | 0.031 | 0.027 | -0.062 | 0.048 | 0.000 |
| Random | order-management | 0.157 | 0.090 | 0.027 | 0.040 | 0.003 | 0.072 | -0.000 |
| Lifecycle | order-management | 0.307 | 0.239 | 0.031 | 0.037 | -0.062 | 0.067 | 0.000 |
| FIFO | procure-to-pay | 0.452 | 0.207 | 0.191 | 0.054 | -0.242 | 0.097 | -0.002 |
| LRU | procure-to-pay | 0.452 | 0.207 | 0.191 | 0.054 | -0.242 | 0.097 | -0.002 |
| LFU | procure-to-pay | 0.693 | 0.296 | 0.179 | 0.218 | -0.242 | 0.312 | 0.012 |
| LFU-DA | procure-to-pay | 0.452 | 0.207 | 0.191 | 0.054 | -0.242 | 0.097 | -0.002 |
| Random | procure-to-pay | 0.318 | 0.103 | 0.172 | 0.042 | -0.048 | 0.107 | -0.002 |
| Lifecycle | procure-to-pay | 0.452 | 0.207 | 0.191 | 0.054 | -0.242 | 0.097 | -0.002 |
| FIFO | hinge | 0.226 | 0.195 | 0.000 | 0.032 | 0.000 | -0.040 | 0.000 |
| LRU | hinge | 0.226 | 0.195 | 0.000 | 0.032 | 0.000 | -0.040 | 0.000 |
| LFU | hinge | 0.268 | 0.213 | 0.000 | 0.055 | 0.000 | -0.004 | 0.000 |
| LFU-DA | hinge | 0.226 | 0.195 | 0.000 | 0.032 | 0.000 | -0.040 | 0.000 |
| Random | hinge | 0.204 | 0.183 | 0.000 | 0.021 | 0.000 | -0.013 | 0.000 |
| Lifecycle | hinge | 0.226 | 0.195 | 0.000 | 0.032 | 0.000 | -0.040 | 0.000 |
| FIFO | age-of-empires | 0.755 | 0.599 | 0.146 | 0.010 | -0.236 | -0.016 | 0.006 |
| LRU | age-of-empires | 0.755 | 0.606 | 0.146 | 0.003 | -0.236 | -0.005 | 0.002 |
| LFU | age-of-empires | 0.764 | 0.517 | 0.156 | 0.091 | -0.236 | -0.142 | 0.062 |
| LFU-DA | age-of-empires | 0.755 | 0.603 | 0.146 | 0.006 | -0.236 | -0.009 | 0.003 |
| Random | age-of-empires | 0.802 | 0.607 | 0.188 | 0.007 | -0.209 | -0.012 | 0.004 |
| Lifecycle | age-of-empires | 0.755 | 0.606 | 0.146 | 0.003 | -0.236 | -0.005 | 0.002 |
| FIFO | angular | 0.847 | 0.639 | 0.158 | 0.050 | -0.258 | -0.072 | 0.050 |
| LRU | angular | 0.847 | 0.638 | 0.158 | 0.051 | -0.258 | -0.073 | 0.051 |
| LFU | angular | 0.850 | 0.625 | 0.160 | 0.065 | -0.258 | -0.091 | 0.065 |
| LFU-DA | angular | 0.847 | 0.637 | 0.158 | 0.053 | -0.258 | -0.076 | 0.053 |
| Random | angular | 0.848 | 0.644 | 0.156 | 0.048 | -0.249 | -0.068 | 0.049 |
| Lifecycle | angular | 0.847 | 0.638 | 0.158 | 0.051 | -0.258 | -0.073 | 0.051 |

### f = 0.01

| Heuristic | Log | L(N) | arcs | event_activity | objects | I(arcs × event_activity) | I(objects × arcs) | I(objects × event_activity) |
|---|---|---|---|---|---|---|---|---|
| FIFO | container-logistics | 0.269 | 0.075 | 0.086 | 0.108 | 0.006 | -0.029 | -0.021 |
| LRU | container-logistics | 0.241 | 0.065 | 0.087 | 0.089 | 0.006 | -0.050 | -0.020 |
| LFU | container-logistics | 0.353 | 0.116 | 0.098 | 0.140 | 0.006 | 0.030 | -0.020 |
| LFU-DA | container-logistics | 0.269 | 0.075 | 0.086 | 0.108 | 0.006 | -0.029 | -0.021 |
| Random | container-logistics | 0.296 | 0.079 | 0.106 | 0.111 | 0.006 | -0.025 | -0.017 |
| Lifecycle | container-logistics | 0.234 | 0.070 | 0.087 | 0.077 | 0.006 | -0.038 | -0.017 |
| FIFO | order-management | 0.215 | 0.165 | 0.035 | 0.015 | -0.042 | 0.038 | -0.000 |
| LRU | order-management | 0.207 | 0.162 | 0.035 | 0.011 | -0.042 | 0.030 | -0.000 |
| LFU | order-management | 0.316 | 0.204 | 0.035 | 0.077 | -0.042 | 0.117 | 0.002 |
| LFU-DA | order-management | 0.215 | 0.165 | 0.035 | 0.015 | -0.042 | 0.038 | -0.000 |
| Random | order-management | 0.051 | 0.023 | 0.003 | 0.025 | 0.000 | 0.045 | -0.000 |
| Lifecycle | order-management | 0.207 | 0.162 | 0.035 | 0.011 | -0.042 | 0.030 | -0.000 |
| FIFO | procure-to-pay | 0.260 | 0.080 | 0.150 | 0.031 | -0.067 | 0.093 | -0.001 |
| LRU | procure-to-pay | 0.260 | 0.080 | 0.150 | 0.031 | -0.067 | 0.093 | -0.001 |
| LFU | procure-to-pay | 0.539 | 0.213 | 0.137 | 0.189 | -0.067 | 0.389 | 0.001 |
| LFU-DA | procure-to-pay | 0.260 | 0.080 | 0.150 | 0.031 | -0.067 | 0.093 | -0.001 |
| Random | procure-to-pay | 0.242 | 0.067 | 0.157 | 0.017 | -0.035 | 0.023 | -0.001 |
| Lifecycle | procure-to-pay | 0.260 | 0.080 | 0.150 | 0.031 | -0.067 | 0.093 | -0.001 |
| FIFO | hinge | 0.226 | 0.208 | 0.000 | 0.019 | 0.000 | -0.015 | 0.000 |
| LRU | hinge | 0.226 | 0.208 | 0.000 | 0.019 | 0.000 | -0.015 | 0.000 |
| LFU | hinge | 0.268 | 0.216 | 0.000 | 0.053 | 0.000 | 0.001 | 0.000 |
| LFU-DA | hinge | 0.226 | 0.208 | 0.000 | 0.019 | 0.000 | -0.015 | 0.000 |
| Random | hinge | 0.108 | 0.086 | 0.000 | 0.021 | 0.000 | -0.009 | 0.000 |
| Lifecycle | hinge | 0.226 | 0.208 | 0.000 | 0.019 | 0.000 | -0.015 | 0.000 |
| FIFO | age-of-empires | 0.751 | 0.595 | 0.151 | 0.004 | -0.245 | -0.006 | 0.002 |
| LRU | age-of-empires | 0.750 | 0.597 | 0.151 | 0.002 | -0.245 | -0.003 | 0.001 |
| LFU | age-of-empires | 0.763 | 0.511 | 0.161 | 0.092 | -0.245 | -0.139 | 0.057 |
| LFU-DA | age-of-empires | 0.751 | 0.598 | 0.151 | 0.001 | -0.245 | -0.002 | 0.001 |
| Random | age-of-empires | 0.805 | 0.564 | 0.238 | 0.004 | -0.115 | -0.005 | 0.002 |
| Lifecycle | age-of-empires | 0.750 | 0.597 | 0.151 | 0.002 | -0.245 | -0.003 | 0.001 |
| FIFO | angular | 0.839 | 0.669 | 0.144 | 0.026 | -0.254 | -0.032 | 0.026 |
| LRU | angular | 0.839 | 0.675 | 0.143 | 0.021 | -0.254 | -0.024 | 0.020 |
| LFU | angular | 0.840 | 0.639 | 0.148 | 0.052 | -0.254 | -0.073 | 0.053 |
| LFU-DA | angular | 0.839 | 0.671 | 0.143 | 0.024 | -0.254 | -0.029 | 0.023 |
| Random | angular | 0.837 | 0.667 | 0.147 | 0.023 | -0.247 | -0.027 | 0.022 |
| Lifecycle | angular | 0.839 | 0.675 | 0.143 | 0.021 | -0.254 | -0.024 | 0.020 |

### f = 0.02

| Heuristic | Log | L(N) | arcs | event_activity | objects | I(arcs × event_activity) | I(objects × arcs) | I(objects × event_activity) |
|---|---|---|---|---|---|---|---|---|
| FIFO | container-logistics | 0.178 | 0.066 | 0.000 | 0.112 | 0.000 | -0.037 | 0.000 |
| LRU | container-logistics | 0.149 | 0.065 | 0.000 | 0.084 | 0.000 | -0.038 | 0.000 |
| LFU | container-logistics | 0.216 | 0.090 | 0.000 | 0.126 | 0.000 | 0.011 | 0.000 |
| LFU-DA | container-logistics | 0.178 | 0.071 | 0.000 | 0.107 | 0.000 | -0.027 | 0.000 |
| Random | container-logistics | 0.194 | 0.058 | 0.015 | 0.121 | -0.001 | -0.023 | 0.004 |
| Lifecycle | container-logistics | 0.106 | 0.083 | 0.000 | 0.023 | 0.000 | -0.001 | 0.000 |
| FIFO | order-management | 0.003 | 0.000 | 0.000 | 0.003 | 0.000 | 0.000 | 0.000 |
| LRU | order-management | 0.001 | -0.001 | 0.000 | 0.002 | 0.000 | -0.002 | 0.000 |
| LFU | order-management | 0.111 | 0.054 | 0.000 | 0.058 | 0.000 | 0.107 | 0.000 |
| LFU-DA | order-management | 0.003 | 0.000 | 0.000 | 0.003 | 0.000 | 0.000 | 0.000 |
| Random | order-management | 0.003 | -0.000 | 0.000 | 0.003 | 0.000 | -0.000 | 0.000 |
| Lifecycle | order-management | 0.001 | -0.001 | 0.000 | 0.002 | 0.000 | -0.002 | 0.000 |
| FIFO | procure-to-pay | 0.154 | 0.052 | 0.091 | 0.011 | -0.069 | -0.001 | 0.000 |
| LRU | procure-to-pay | 0.154 | 0.052 | 0.091 | 0.011 | -0.069 | -0.001 | 0.000 |
| LFU | procure-to-pay | 0.373 | 0.166 | 0.082 | 0.125 | -0.069 | 0.246 | 0.000 |
| LFU-DA | procure-to-pay | 0.178 | 0.065 | 0.090 | 0.024 | -0.069 | 0.027 | 0.000 |
| Random | procure-to-pay | 0.070 | 0.021 | 0.037 | 0.012 | 0.000 | 0.003 | -0.000 |
| Lifecycle | procure-to-pay | 0.154 | 0.052 | 0.091 | 0.011 | -0.069 | -0.001 | 0.000 |
| FIFO | hinge | 0.223 | 0.206 | 0.000 | 0.016 | 0.000 | -0.017 | 0.000 |
| LRU | hinge | 0.215 | 0.202 | 0.000 | 0.012 | 0.000 | -0.025 | 0.000 |
| LFU | hinge | 0.268 | 0.214 | 0.000 | 0.054 | 0.000 | -0.002 | 0.000 |
| LFU-DA | hinge | 0.223 | 0.206 | 0.000 | 0.016 | 0.000 | -0.017 | 0.000 |
| Random | hinge | 0.037 | 0.015 | 0.000 | 0.022 | 0.000 | -0.005 | 0.000 |
| Lifecycle | hinge | 0.215 | 0.204 | 0.000 | 0.011 | 0.000 | -0.022 | 0.000 |
| FIFO | age-of-empires | 0.806 | 0.555 | 0.248 | 0.003 | -0.094 | -0.006 | 0.003 |
| LRU | age-of-empires | 0.806 | 0.558 | 0.247 | 0.001 | -0.094 | -0.001 | 0.000 |
| LFU | age-of-empires | 0.831 | 0.473 | 0.255 | 0.103 | -0.094 | -0.110 | 0.076 |
| LFU-DA | age-of-empires | 0.806 | 0.558 | 0.248 | 0.001 | -0.094 | -0.002 | 0.001 |
| Random | age-of-empires | 0.781 | 0.481 | 0.297 | 0.003 | 0.023 | -0.000 | 0.002 |
| Lifecycle | age-of-empires | 0.806 | 0.558 | 0.247 | 0.001 | -0.094 | -0.001 | 0.000 |
| FIFO | angular | 0.839 | 0.690 | 0.141 | 0.008 | -0.254 | -0.003 | 0.007 |
| LRU | angular | 0.839 | 0.689 | 0.141 | 0.009 | -0.254 | -0.004 | 0.008 |
| LFU | angular | 0.839 | 0.651 | 0.147 | 0.042 | -0.254 | -0.057 | 0.042 |
| LFU-DA | angular | 0.839 | 0.689 | 0.141 | 0.009 | -0.254 | -0.004 | 0.008 |
| Random | angular | 0.830 | 0.667 | 0.150 | 0.014 | -0.235 | -0.012 | 0.012 |
| Lifecycle | angular | 0.839 | 0.689 | 0.141 | 0.009 | -0.254 | -0.004 | 0.008 |

### f = 0.05

| Heuristic | Log | L(N) | arcs | event_activity | objects | I(arcs × event_activity) | I(objects × arcs) | I(objects × event_activity) |
|---|---|---|---|---|---|---|---|---|
| FIFO | container-logistics | 0.158 | 0.031 | 0.000 | 0.128 | 0.000 | -0.006 | 0.000 |
| LRU | container-logistics | 0.097 | 0.030 | 0.000 | 0.067 | 0.000 | -0.008 | 0.000 |
| LFU | container-logistics | 0.216 | 0.064 | 0.000 | 0.152 | 0.000 | 0.061 | 0.000 |
| LFU-DA | container-logistics | 0.114 | 0.013 | 0.000 | 0.100 | 0.000 | -0.041 | 0.000 |
| Random | container-logistics | 0.152 | 0.029 | 0.000 | 0.123 | 0.000 | -0.016 | 0.000 |
| Lifecycle | container-logistics | 0.054 | 0.032 | 0.000 | 0.022 | 0.000 | -0.003 | 0.000 |
| FIFO | order-management | 0.002 | -0.001 | 0.000 | 0.003 | 0.000 | -0.002 | 0.000 |
| LRU | order-management | 0.002 | 0.000 | 0.000 | 0.002 | 0.000 | 0.000 | 0.000 |
| LFU | order-management | 0.107 | 0.052 | 0.000 | 0.055 | 0.000 | 0.104 | 0.000 |
| LFU-DA | order-management | 0.002 | -0.001 | 0.000 | 0.003 | 0.000 | -0.002 | 0.000 |
| Random | order-management | 0.003 | 0.000 | 0.000 | 0.003 | 0.000 | 0.000 | 0.000 |
| Lifecycle | order-management | 0.002 | 0.000 | 0.000 | 0.002 | 0.000 | 0.000 | 0.000 |
| FIFO | procure-to-pay | 0.067 | -0.005 | 0.066 | 0.005 | 0.000 | -0.011 | -0.001 |
| LRU | procure-to-pay | 0.067 | 0.000 | 0.067 | 0.000 | 0.000 | 0.000 | 0.000 |
| LFU | procure-to-pay | 0.313 | 0.113 | 0.077 | 0.123 | 0.000 | 0.203 | -0.001 |
| LFU-DA | procure-to-pay | 0.076 | 0.000 | 0.066 | 0.010 | 0.000 | 0.000 | -0.001 |
| Random | procure-to-pay | 0.043 | 0.000 | 0.032 | 0.011 | 0.000 | 0.000 | 0.001 |
| Lifecycle | procure-to-pay | 0.067 | 0.000 | 0.067 | 0.000 | 0.000 | 0.000 | 0.000 |
| FIFO | hinge | 0.090 | 0.067 | 0.000 | 0.023 | 0.000 | 0.003 | 0.000 |
| LRU | hinge | 0.078 | 0.061 | 0.000 | 0.017 | 0.000 | -0.009 | 0.000 |
| LFU | hinge | 0.102 | 0.073 | 0.000 | 0.029 | 0.000 | 0.014 | 0.000 |
| LFU-DA | hinge | 0.082 | 0.063 | 0.000 | 0.019 | 0.000 | -0.005 | 0.000 |
| Random | hinge | 0.030 | 0.006 | 0.000 | 0.024 | 0.000 | -0.001 | 0.000 |
| Lifecycle | hinge | 0.078 | 0.066 | 0.000 | 0.012 | 0.000 | 0.002 | 0.000 |
| FIFO | age-of-empires | 0.761 | 0.484 | 0.275 | 0.001 | 0.036 | -0.001 | 0.001 |
| LRU | age-of-empires | 0.761 | 0.485 | 0.275 | 0.000 | 0.036 | -0.001 | 0.000 |
| LFU | age-of-empires | 0.825 | 0.407 | 0.298 | 0.120 | 0.036 | -0.106 | 0.097 |
| LFU-DA | age-of-empires | 0.761 | 0.485 | 0.275 | 0.000 | 0.036 | -0.001 | 0.000 |
| Random | age-of-empires | 0.632 | 0.374 | 0.255 | 0.003 | 0.094 | 0.002 | 0.000 |
| Lifecycle | age-of-empires | 0.761 | 0.485 | 0.275 | 0.000 | 0.036 | -0.001 | 0.000 |
| FIFO | angular | 0.835 | 0.685 | 0.144 | 0.006 | -0.247 | 0.001 | 0.005 |
| LRU | angular | 0.835 | 0.686 | 0.144 | 0.005 | -0.247 | 0.003 | 0.003 |
| LFU | angular | 0.835 | 0.658 | 0.148 | 0.029 | -0.247 | -0.037 | 0.029 |
| LFU-DA | angular | 0.835 | 0.685 | 0.144 | 0.006 | -0.247 | 0.001 | 0.005 |
| Random | angular | 0.815 | 0.655 | 0.155 | 0.005 | -0.218 | -0.002 | 0.004 |
| Lifecycle | angular | 0.835 | 0.686 | 0.144 | 0.005 | -0.247 | 0.003 | 0.003 |

### f = 0.1

| Heuristic | Log | L(N) | arcs | event_activity | objects | I(arcs × event_activity) | I(objects × arcs) | I(objects × event_activity) |
|---|---|---|---|---|---|---|---|---|
| FIFO | container-logistics | 0.034 | 0.022 | 0.000 | 0.012 | 0.000 | -0.023 | 0.000 |
| LRU | container-logistics | 0.034 | 0.034 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| LFU | container-logistics | 0.190 | 0.051 | 0.000 | 0.139 | 0.000 | 0.035 | 0.000 |
| LFU-DA | container-logistics | 0.034 | 0.034 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| Random | container-logistics | 0.144 | 0.023 | 0.000 | 0.121 | 0.000 | -0.020 | 0.000 |
| Lifecycle | container-logistics | 0.034 | 0.034 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| FIFO | order-management | 0.002 | 0.000 | 0.000 | 0.002 | 0.000 | 0.000 | 0.000 |
| LRU | order-management | 0.000 | -0.001 | 0.000 | 0.001 | 0.000 | -0.002 | 0.000 |
| LFU | order-management | 0.074 | 0.035 | 0.000 | 0.039 | 0.000 | 0.070 | 0.000 |
| LFU-DA | order-management | 0.002 | 0.000 | 0.000 | 0.002 | 0.000 | 0.000 | 0.000 |
| Random | order-management | 0.003 | 0.000 | 0.000 | 0.003 | 0.000 | 0.000 | 0.000 |
| Lifecycle | order-management | 0.000 | -0.001 | 0.000 | 0.001 | 0.000 | -0.002 | 0.000 |
| FIFO | procure-to-pay | 0.053 | 0.000 | 0.053 | 0.000 | 0.000 | 0.000 | 0.000 |
| LRU | procure-to-pay | 0.053 | 0.000 | 0.053 | 0.000 | 0.000 | 0.000 | 0.000 |
| LFU | procure-to-pay | 0.217 | 0.079 | 0.047 | 0.091 | 0.000 | 0.170 | 0.001 |
| LFU-DA | procure-to-pay | 0.065 | 0.000 | 0.053 | 0.012 | 0.000 | 0.000 | 0.001 |
| Random | procure-to-pay | 0.011 | 0.000 | 0.000 | 0.011 | 0.000 | 0.000 | 0.000 |
| Lifecycle | procure-to-pay | 0.053 | 0.000 | 0.053 | 0.000 | 0.000 | 0.000 | 0.000 |
| FIFO | hinge | 0.008 | -0.007 | 0.000 | 0.015 | 0.000 | -0.014 | 0.000 |
| LRU | hinge | 0.008 | 0.000 | 0.000 | 0.008 | 0.000 | 0.000 | 0.000 |
| LFU | hinge | 0.036 | 0.009 | 0.000 | 0.027 | 0.000 | 0.018 | 0.000 |
| LFU-DA | hinge | 0.008 | -0.007 | 0.000 | 0.015 | 0.000 | -0.014 | 0.000 |
| Random | hinge | 0.024 | -0.000 | 0.000 | 0.025 | 0.000 | -0.001 | 0.000 |
| Lifecycle | hinge | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| FIFO | age-of-empires | 0.600 | 0.345 | 0.255 | 0.000 | 0.089 | -0.000 | 0.000 |
| LRU | age-of-empires | 0.600 | 0.345 | 0.255 | 0.000 | 0.089 | -0.000 | 0.000 |
| LFU | age-of-empires | 0.717 | 0.295 | 0.282 | 0.140 | 0.089 | -0.074 | 0.077 |
| LFU-DA | age-of-empires | 0.600 | 0.345 | 0.255 | 0.000 | 0.089 | -0.000 | 0.000 |
| Random | age-of-empires | 0.478 | 0.288 | 0.189 | 0.001 | 0.065 | -0.001 | 0.000 |
| Lifecycle | age-of-empires | 0.600 | 0.345 | 0.255 | 0.000 | 0.089 | -0.000 | 0.000 |
| FIFO | angular | 0.831 | 0.675 | 0.152 | 0.004 | -0.225 | 0.017 | 0.000 |
| LRU | angular | 0.831 | 0.675 | 0.152 | 0.004 | -0.225 | 0.017 | 0.000 |
| LFU | angular | 0.829 | 0.654 | 0.157 | 0.018 | -0.225 | -0.019 | 0.017 |
| LFU-DA | angular | 0.831 | 0.675 | 0.152 | 0.004 | -0.225 | 0.017 | 0.000 |
| Random | angular | 0.780 | 0.592 | 0.185 | 0.004 | -0.155 | 0.001 | 0.002 |
| Lifecycle | angular | 0.831 | 0.675 | 0.152 | 0.004 | -0.225 | 0.017 | 0.000 |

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

### Mean contributions of the buffers over f ∈ {0.005, 0.01, 0.02, 0.05, 0.1}

![Mean contributions of the buffers of TOTeM (Liss)](figures/totem-liss-shapley.png)

PDF: [figures/totem-liss-shapley.pdf](figures/totem-liss-shapley.pdf)

The Shapley values of the mean loss over the levels, i.e., the mean of the contributions at the single levels; for a heuristic and log, they add up to the mean loss when all stream-sized buffers are bounded. One dot per heuristic and log; buffers ordered by their mean absolute contribution. A value below 0 means that bounding the buffer lowers the loss caused by bounding others.

Mean interaction Ī(a, b) over the levels, with I(a, b) = L({a, b}) − L({a}) − L({b}): above 0, bounding both buffers costs more than the sum of bounding each; below 0, the losses overlap or one bound mitigates the other.

| Heuristic | Log | lifespans × event_cardinality | lifespans × log_cardinality | log_cardinality × event_cardinality |
|---|---|---|---|---|
| FIFO | container-logistics | -0.000 | -0.113 | 0.003 |
| LRU | container-logistics | 0.000 | -0.113 | 0.003 |
| LFU | container-logistics | 0.000 | -0.073 | 0.003 |
| LFU-DA | container-logistics | -0.000 | -0.113 | 0.003 |
| Random | container-logistics | -0.000 | -0.070 | -0.000 |
| Lifecycle | container-logistics | -0.000 | -0.073 | 0.003 |
| FIFO | order-management | 0.000 | -0.058 | 0.016 |
| LRU | order-management | 0.000 | -0.058 | 0.016 |
| LFU | order-management | 0.000 | -0.008 | 0.016 |
| LFU-DA | order-management | 0.000 | -0.058 | 0.016 |
| Random | order-management | -0.000 | -0.011 | -0.000 |
| Lifecycle | order-management | 0.000 | -0.058 | 0.016 |
| FIFO | procure-to-pay | -0.000 | -0.090 | -0.001 |
| LRU | procure-to-pay | -0.000 | -0.150 | -0.001 |
| LFU | procure-to-pay | -0.000 | -0.017 | -0.001 |
| LFU-DA | procure-to-pay | -0.000 | -0.050 | -0.001 |
| Random | procure-to-pay | -0.000 | -0.004 | -0.000 |
| Lifecycle | procure-to-pay | -0.000 | -0.105 | -0.001 |
| FIFO | hinge | -0.000 | -0.091 | 0.035 |
| LRU | hinge | -0.000 | -0.098 | 0.035 |
| LFU | hinge | -0.000 | -0.084 | 0.035 |
| LFU-DA | hinge | -0.000 | -0.097 | 0.035 |
| Random | hinge | -0.000 | -0.040 | 0.010 |
| Lifecycle | hinge | -0.000 | -0.094 | 0.035 |
| FIFO | age-of-empires | -0.000 | -0.162 | 0.092 |
| LRU | age-of-empires | -0.000 | -0.172 | 0.092 |
| LFU | age-of-empires | -0.000 | -0.112 | 0.092 |
| LFU-DA | age-of-empires | -0.000 | -0.163 | 0.092 |
| Random | age-of-empires | -0.000 | -0.098 | 0.056 |
| Lifecycle | age-of-empires | -0.000 | -0.179 | 0.092 |
| FIFO | angular | 0.000 | -0.200 | 0.000 |
| LRU | angular | 0.000 | -0.200 | 0.000 |
| LFU | angular | 0.000 | 0.000 | 0.000 |
| LFU-DA | angular | 0.000 | -0.200 | 0.000 |
| Random | angular | 0.000 | -0.200 | 0.000 |
| Lifecycle | angular | 0.000 | -0.200 | 0.000 |

Per level f: the loss L(N) of Structural F1 when all stream-sized buffers are bounded, the contribution (Shapley value) of every buffer to it, which add up to L(N), and the interaction I(a, b) of every pair.

### f = 0.005

| Heuristic | Log | L(N) | event_cardinality | lifespans | log_cardinality | I(lifespans × event_cardinality) | I(lifespans × log_cardinality) | I(log_cardinality × event_cardinality) |
|---|---|---|---|---|---|---|---|---|
| FIFO | container-logistics | 0.235 | 0.107 | 0.005 | 0.123 | 0.000 | -0.100 | 0.015 |
| LRU | container-logistics | 0.235 | 0.107 | 0.005 | 0.123 | 0.000 | -0.100 | 0.015 |
| LFU | container-logistics | 0.258 | 0.107 | 0.016 | 0.135 | 0.000 | -0.078 | 0.015 |
| LFU-DA | container-logistics | 0.235 | 0.107 | 0.005 | 0.123 | 0.000 | -0.100 | 0.015 |
| Random | container-logistics | 0.189 | 0.049 | -0.000 | 0.140 | -0.000 | -0.107 | -0.000 |
| Lifecycle | container-logistics | 0.211 | 0.106 | -0.007 | 0.112 | 0.000 | -0.122 | 0.015 |
| FIFO | order-management | 0.349 | 0.124 | 0.035 | 0.189 | 0.000 | -0.054 | 0.078 |
| LRU | order-management | 0.349 | 0.124 | 0.035 | 0.189 | 0.000 | -0.054 | 0.078 |
| LFU | order-management | 0.387 | 0.126 | 0.053 | 0.207 | 0.000 | -0.023 | 0.078 |
| LFU-DA | order-management | 0.349 | 0.124 | 0.035 | 0.189 | 0.000 | -0.054 | 0.078 |
| Random | order-management | 0.320 | 0.094 | 0.035 | 0.191 | -0.000 | -0.052 | -0.000 |
| Lifecycle | order-management | 0.349 | 0.124 | 0.035 | 0.189 | 0.000 | -0.054 | 0.078 |
| FIFO | procure-to-pay | 0.313 | 0.048 | 0.126 | 0.139 | 0.000 | -0.117 | -0.007 |
| LRU | procure-to-pay | 0.295 | 0.047 | 0.117 | 0.131 | 0.000 | -0.133 | -0.007 |
| LFU | procure-to-pay | 0.374 | 0.048 | 0.156 | 0.169 | 0.000 | -0.058 | -0.007 |
| LFU-DA | procure-to-pay | 0.339 | 0.048 | 0.139 | 0.152 | 0.000 | -0.092 | -0.007 |
| Random | procure-to-pay | 0.415 | 0.063 | 0.173 | 0.178 | 0.000 | -0.020 | 0.000 |
| Lifecycle | procure-to-pay | 0.295 | 0.047 | 0.117 | 0.131 | 0.000 | -0.133 | -0.007 |
| FIFO | hinge | 0.373 | 0.102 | 0.082 | 0.190 | 0.000 | -0.096 | 0.052 |
| LRU | hinge | 0.370 | 0.101 | 0.082 | 0.187 | -0.000 | -0.103 | 0.052 |
| LFU | hinge | 0.370 | 0.101 | 0.079 | 0.190 | -0.000 | -0.097 | 0.052 |
| LFU-DA | hinge | 0.370 | 0.101 | 0.082 | 0.187 | -0.000 | -0.103 | 0.052 |
| Random | hinge | 0.431 | 0.129 | 0.098 | 0.203 | -0.000 | -0.073 | 0.043 |
| Lifecycle | hinge | 0.370 | 0.101 | 0.082 | 0.187 | -0.000 | -0.103 | 0.052 |
| FIFO | age-of-empires | 0.584 | 0.222 | 0.061 | 0.301 | -0.000 | -0.162 | 0.159 |
| LRU | age-of-empires | 0.580 | 0.222 | 0.059 | 0.300 | -0.000 | -0.164 | 0.159 |
| LFU | age-of-empires | 0.628 | 0.227 | 0.080 | 0.321 | -0.000 | -0.132 | 0.159 |
| LFU-DA | age-of-empires | 0.588 | 0.223 | 0.063 | 0.303 | -0.000 | -0.159 | 0.159 |
| Random | age-of-empires | 0.594 | 0.227 | 0.076 | 0.291 | -0.000 | -0.138 | 0.130 |
| Lifecycle | age-of-empires | 0.580 | 0.222 | 0.059 | 0.300 | -0.000 | -0.164 | 0.159 |
| FIFO | angular | 0.200 | 0.200 | -0.100 | 0.100 | 0.000 | -0.200 | 0.000 |
| LRU | angular | 0.200 | 0.200 | -0.100 | 0.100 | 0.000 | -0.200 | 0.000 |
| LFU | angular | 0.400 | 0.200 | 0.000 | 0.200 | 0.000 | 0.000 | 0.000 |
| LFU-DA | angular | 0.200 | 0.200 | -0.100 | 0.100 | 0.000 | -0.200 | 0.000 |
| Random | angular | 0.200 | 0.200 | -0.100 | 0.100 | 0.000 | -0.200 | 0.000 |
| Lifecycle | angular | 0.200 | 0.200 | -0.100 | 0.100 | 0.000 | -0.200 | 0.000 |

### f = 0.01

| Heuristic | Log | L(N) | event_cardinality | lifespans | log_cardinality | I(lifespans × event_cardinality) | I(lifespans × log_cardinality) | I(log_cardinality × event_cardinality) |
|---|---|---|---|---|---|---|---|---|
| FIFO | container-logistics | 0.078 | 0.011 | -0.028 | 0.094 | -0.000 | -0.144 | 0.000 |
| LRU | container-logistics | 0.089 | 0.011 | -0.017 | 0.094 | 0.000 | -0.144 | 0.000 |
| LFU | container-logistics | 0.122 | 0.011 | -0.000 | 0.111 | 0.000 | -0.111 | 0.000 |
| LFU-DA | container-logistics | 0.078 | 0.011 | -0.028 | 0.094 | -0.000 | -0.144 | 0.000 |
| Random | container-logistics | 0.156 | 0.036 | 0.000 | 0.120 | -0.000 | -0.089 | -0.000 |
| Lifecycle | container-logistics | 0.133 | 0.011 | 0.000 | 0.122 | -0.000 | -0.089 | 0.000 |
| FIFO | order-management | 0.192 | 0.023 | 0.035 | 0.135 | 0.000 | -0.054 | 0.000 |
| LRU | order-management | 0.192 | 0.023 | 0.035 | 0.135 | 0.000 | -0.054 | 0.000 |
| LFU | order-management | 0.246 | 0.023 | 0.062 | 0.162 | 0.000 | 0.000 | 0.000 |
| LFU-DA | order-management | 0.192 | 0.023 | 0.035 | 0.135 | 0.000 | -0.054 | 0.000 |
| Random | order-management | 0.286 | 0.092 | 0.059 | 0.135 | 0.000 | -0.005 | 0.000 |
| Lifecycle | order-management | 0.192 | 0.023 | 0.035 | 0.135 | 0.000 | -0.054 | 0.000 |
| FIFO | procure-to-pay | 0.200 | 0.000 | 0.112 | 0.087 | 0.000 | -0.142 | 0.000 |
| LRU | procure-to-pay | 0.250 | 0.000 | 0.137 | 0.113 | 0.000 | -0.092 | 0.000 |
| LFU | procure-to-pay | 0.317 | 0.000 | 0.171 | 0.146 | 0.000 | -0.025 | 0.000 |
| LFU-DA | procure-to-pay | 0.275 | 0.000 | 0.150 | 0.125 | 0.000 | -0.067 | 0.000 |
| Random | procure-to-pay | 0.378 | 0.033 | 0.184 | 0.161 | -0.000 | 0.002 | -0.000 |
| Lifecycle | procure-to-pay | 0.250 | 0.000 | 0.137 | 0.113 | 0.000 | -0.092 | 0.000 |
| FIFO | hinge | 0.377 | 0.099 | 0.084 | 0.195 | -0.000 | -0.087 | 0.051 |
| LRU | hinge | 0.370 | 0.098 | 0.080 | 0.191 | -0.000 | -0.093 | 0.051 |
| LFU | hinge | 0.370 | 0.100 | 0.079 | 0.190 | -0.000 | -0.100 | 0.051 |
| LFU-DA | hinge | 0.377 | 0.099 | 0.087 | 0.191 | 0.000 | -0.093 | 0.051 |
| Random | hinge | 0.349 | 0.086 | 0.106 | 0.157 | -0.000 | -0.053 | 0.006 |
| Lifecycle | hinge | 0.362 | 0.098 | 0.077 | 0.188 | -0.000 | -0.100 | 0.051 |
| FIFO | age-of-empires | 0.535 | 0.199 | 0.059 | 0.277 | -0.000 | -0.166 | 0.135 |
| LRU | age-of-empires | 0.528 | 0.198 | 0.056 | 0.274 | -0.000 | -0.170 | 0.135 |
| LFU | age-of-empires | 0.589 | 0.204 | 0.083 | 0.301 | -0.000 | -0.128 | 0.135 |
| LFU-DA | age-of-empires | 0.538 | 0.199 | 0.060 | 0.279 | -0.000 | -0.163 | 0.135 |
| Random | age-of-empires | 0.564 | 0.199 | 0.089 | 0.276 | 0.000 | -0.118 | 0.089 |
| Lifecycle | age-of-empires | 0.528 | 0.198 | 0.056 | 0.274 | -0.000 | -0.170 | 0.135 |
| FIFO | angular | 0.200 | 0.200 | -0.100 | 0.100 | 0.000 | -0.200 | 0.000 |
| LRU | angular | 0.200 | 0.200 | -0.100 | 0.100 | 0.000 | -0.200 | 0.000 |
| LFU | angular | 0.400 | 0.200 | 0.000 | 0.200 | 0.000 | 0.000 | 0.000 |
| LFU-DA | angular | 0.200 | 0.200 | -0.100 | 0.100 | 0.000 | -0.200 | 0.000 |
| Random | angular | 0.200 | 0.200 | -0.100 | 0.100 | 0.000 | -0.200 | 0.000 |
| Lifecycle | angular | 0.200 | 0.200 | -0.100 | 0.100 | 0.000 | -0.200 | 0.000 |

### f = 0.02

| Heuristic | Log | L(N) | event_cardinality | lifespans | log_cardinality | I(lifespans × event_cardinality) | I(lifespans × log_cardinality) | I(log_cardinality × event_cardinality) |
|---|---|---|---|---|---|---|---|---|
| FIFO | container-logistics | 0.078 | 0.000 | -0.011 | 0.089 | 0.000 | -0.111 | 0.000 |
| LRU | container-logistics | 0.078 | 0.000 | -0.011 | 0.089 | 0.000 | -0.111 | 0.000 |
| LFU | container-logistics | 0.122 | 0.000 | 0.017 | 0.106 | 0.000 | -0.078 | 0.000 |
| LFU-DA | container-logistics | 0.078 | 0.000 | -0.011 | 0.089 | 0.000 | -0.111 | 0.000 |
| Random | container-logistics | 0.147 | 0.027 | 0.012 | 0.108 | -0.000 | -0.064 | -0.000 |
| Lifecycle | container-logistics | 0.133 | 0.000 | 0.017 | 0.117 | 0.000 | -0.056 | 0.000 |
| FIFO | order-management | 0.108 | 0.000 | 0.015 | 0.092 | 0.000 | -0.092 | 0.000 |
| LRU | order-management | 0.108 | 0.000 | 0.015 | 0.092 | 0.000 | -0.092 | 0.000 |
| LFU | order-management | 0.185 | 0.000 | 0.054 | 0.131 | 0.000 | -0.015 | 0.000 |
| LFU-DA | order-management | 0.108 | 0.000 | 0.015 | 0.092 | 0.000 | -0.092 | 0.000 |
| Random | order-management | 0.263 | 0.092 | 0.062 | 0.109 | 0.000 | -0.000 | -0.000 |
| Lifecycle | order-management | 0.108 | 0.000 | 0.015 | 0.092 | 0.000 | -0.092 | 0.000 |
| FIFO | procure-to-pay | 0.267 | 0.017 | 0.137 | 0.113 | -0.000 | -0.092 | 0.000 |
| LRU | procure-to-pay | 0.242 | 0.017 | 0.125 | 0.100 | -0.000 | -0.117 | 0.000 |
| LFU | procure-to-pay | 0.358 | 0.017 | 0.183 | 0.158 | -0.000 | -0.000 | 0.000 |
| LFU-DA | procure-to-pay | 0.333 | 0.017 | 0.171 | 0.146 | -0.000 | -0.025 | 0.000 |
| Random | procure-to-pay | 0.375 | 0.033 | 0.183 | 0.158 | -0.000 | -0.000 | -0.000 |
| Lifecycle | procure-to-pay | 0.258 | 0.017 | 0.133 | 0.108 | -0.000 | -0.100 | 0.000 |
| FIFO | hinge | 0.370 | 0.101 | 0.079 | 0.190 | -0.000 | -0.097 | 0.052 |
| LRU | hinge | 0.377 | 0.102 | 0.085 | 0.190 | -0.000 | -0.096 | 0.052 |
| LFU | hinge | 0.370 | 0.103 | 0.078 | 0.189 | -0.000 | -0.103 | 0.052 |
| LFU-DA | hinge | 0.377 | 0.102 | 0.085 | 0.190 | -0.000 | -0.096 | 0.052 |
| Random | hinge | 0.312 | 0.071 | 0.113 | 0.128 | -0.000 | -0.032 | 0.003 |
| Lifecycle | hinge | 0.399 | 0.103 | 0.096 | 0.201 | -0.000 | -0.078 | 0.052 |
| FIFO | age-of-empires | 0.468 | 0.171 | 0.049 | 0.248 | 0.000 | -0.182 | 0.095 |
| LRU | age-of-empires | 0.465 | 0.171 | 0.048 | 0.246 | 0.000 | -0.184 | 0.095 |
| LFU | age-of-empires | 0.546 | 0.177 | 0.085 | 0.283 | 0.000 | -0.123 | 0.095 |
| LFU-DA | age-of-empires | 0.477 | 0.172 | 0.053 | 0.252 | 0.000 | -0.176 | 0.095 |
| Random | age-of-empires | 0.485 | 0.159 | 0.097 | 0.229 | -0.000 | -0.101 | 0.041 |
| Lifecycle | age-of-empires | 0.465 | 0.171 | 0.048 | 0.246 | 0.000 | -0.184 | 0.095 |
| FIFO | angular | 0.200 | 0.200 | -0.100 | 0.100 | 0.000 | -0.200 | 0.000 |
| LRU | angular | 0.200 | 0.200 | -0.100 | 0.100 | 0.000 | -0.200 | 0.000 |
| LFU | angular | 0.400 | 0.200 | 0.000 | 0.200 | 0.000 | 0.000 | 0.000 |
| LFU-DA | angular | 0.200 | 0.200 | -0.100 | 0.100 | 0.000 | -0.200 | 0.000 |
| Random | angular | 0.200 | 0.200 | -0.100 | 0.100 | 0.000 | -0.200 | 0.000 |
| Lifecycle | angular | 0.200 | 0.200 | -0.100 | 0.100 | 0.000 | -0.200 | 0.000 |

### f = 0.05

| Heuristic | Log | L(N) | event_cardinality | lifespans | log_cardinality | I(lifespans × event_cardinality) | I(lifespans × log_cardinality) | I(log_cardinality × event_cardinality) |
|---|---|---|---|---|---|---|---|---|
| FIFO | container-logistics | 0.067 | 0.000 | -0.006 | 0.072 | 0.000 | -0.100 | 0.000 |
| LRU | container-logistics | 0.067 | 0.000 | -0.006 | 0.072 | 0.000 | -0.100 | 0.000 |
| LFU | container-logistics | 0.122 | 0.000 | 0.028 | 0.094 | 0.000 | -0.056 | 0.000 |
| LFU-DA | container-logistics | 0.067 | 0.000 | -0.006 | 0.072 | 0.000 | -0.100 | 0.000 |
| Random | container-logistics | 0.144 | 0.022 | 0.022 | 0.100 | -0.000 | -0.044 | 0.000 |
| Lifecycle | container-logistics | 0.122 | 0.000 | 0.022 | 0.100 | 0.000 | -0.044 | 0.000 |
| FIFO | order-management | 0.108 | 0.000 | 0.038 | 0.069 | 0.000 | -0.046 | 0.000 |
| LRU | order-management | 0.108 | 0.000 | 0.038 | 0.069 | 0.000 | -0.046 | 0.000 |
| LFU | order-management | 0.154 | 0.000 | 0.062 | 0.092 | 0.000 | -0.000 | 0.000 |
| LFU-DA | order-management | 0.108 | 0.000 | 0.038 | 0.069 | 0.000 | -0.046 | 0.000 |
| Random | order-management | 0.246 | 0.092 | 0.062 | 0.092 | 0.000 | 0.000 | 0.000 |
| Lifecycle | order-management | 0.108 | 0.000 | 0.038 | 0.069 | 0.000 | -0.046 | 0.000 |
| FIFO | procure-to-pay | 0.267 | 0.000 | 0.146 | 0.121 | 0.000 | -0.075 | 0.000 |
| LRU | procure-to-pay | 0.142 | 0.000 | 0.083 | 0.058 | 0.000 | -0.200 | 0.000 |
| LFU | procure-to-pay | 0.342 | 0.000 | 0.183 | 0.158 | 0.000 | -0.000 | 0.000 |
| LFU-DA | procure-to-pay | 0.308 | 0.000 | 0.167 | 0.142 | 0.000 | -0.033 | 0.000 |
| Random | procure-to-pay | 0.375 | 0.033 | 0.183 | 0.158 | -0.000 | -0.000 | -0.000 |
| Lifecycle | procure-to-pay | 0.242 | 0.000 | 0.133 | 0.108 | 0.000 | -0.100 | 0.000 |
| FIFO | hinge | 0.298 | 0.060 | 0.080 | 0.157 | 0.000 | -0.097 | 0.021 |
| LRU | hinge | 0.291 | 0.060 | 0.077 | 0.154 | 0.000 | -0.103 | 0.021 |
| LFU | hinge | 0.304 | 0.060 | 0.081 | 0.164 | -0.000 | -0.084 | 0.021 |
| LFU-DA | hinge | 0.294 | 0.060 | 0.082 | 0.152 | 0.000 | -0.106 | 0.021 |
| Random | hinge | 0.304 | 0.065 | 0.119 | 0.120 | 0.000 | -0.021 | -0.000 |
| Lifecycle | hinge | 0.284 | 0.060 | 0.074 | 0.151 | 0.000 | -0.109 | 0.021 |
| FIFO | age-of-empires | 0.392 | 0.121 | 0.063 | 0.209 | 0.000 | -0.160 | 0.057 |
| LRU | age-of-empires | 0.351 | 0.118 | 0.044 | 0.189 | 0.000 | -0.193 | 0.057 |
| LFU | age-of-empires | 0.460 | 0.125 | 0.095 | 0.240 | 0.000 | -0.106 | 0.057 |
| LFU-DA | age-of-empires | 0.388 | 0.120 | 0.061 | 0.207 | 0.000 | -0.163 | 0.057 |
| Random | age-of-empires | 0.410 | 0.116 | 0.107 | 0.188 | 0.000 | -0.080 | 0.013 |
| Lifecycle | age-of-empires | 0.348 | 0.118 | 0.042 | 0.188 | 0.000 | -0.196 | 0.057 |
| FIFO | angular | 0.200 | 0.200 | -0.100 | 0.100 | 0.000 | -0.200 | 0.000 |
| LRU | angular | 0.200 | 0.200 | -0.100 | 0.100 | 0.000 | -0.200 | 0.000 |
| LFU | angular | 0.400 | 0.200 | 0.000 | 0.200 | 0.000 | 0.000 | 0.000 |
| LFU-DA | angular | 0.200 | 0.200 | -0.100 | 0.100 | 0.000 | -0.200 | 0.000 |
| Random | angular | 0.200 | 0.200 | -0.100 | 0.100 | 0.000 | -0.200 | 0.000 |
| Lifecycle | angular | 0.200 | 0.200 | -0.100 | 0.100 | 0.000 | -0.200 | 0.000 |

### f = 0.1

| Heuristic | Log | L(N) | event_cardinality | lifespans | log_cardinality | I(lifespans × event_cardinality) | I(lifespans × log_cardinality) | I(log_cardinality × event_cardinality) |
|---|---|---|---|---|---|---|---|---|
| FIFO | container-logistics | 0.056 | 0.000 | -0.011 | 0.067 | 0.000 | -0.111 | 0.000 |
| LRU | container-logistics | 0.056 | 0.000 | -0.011 | 0.067 | 0.000 | -0.111 | 0.000 |
| LFU | container-logistics | 0.133 | 0.000 | 0.033 | 0.100 | 0.000 | -0.044 | 0.000 |
| LFU-DA | container-logistics | 0.056 | 0.000 | -0.011 | 0.067 | 0.000 | -0.111 | 0.000 |
| Random | container-logistics | 0.144 | 0.022 | 0.022 | 0.100 | -0.000 | -0.044 | 0.000 |
| Lifecycle | container-logistics | 0.111 | 0.000 | 0.017 | 0.094 | 0.000 | -0.056 | 0.000 |
| FIFO | order-management | 0.123 | 0.015 | 0.038 | 0.069 | 0.000 | -0.046 | -0.000 |
| LRU | order-management | 0.123 | 0.015 | 0.038 | 0.069 | 0.000 | -0.046 | -0.000 |
| LFU | order-management | 0.169 | 0.015 | 0.062 | 0.092 | 0.000 | -0.000 | -0.000 |
| LFU-DA | order-management | 0.123 | 0.015 | 0.038 | 0.069 | 0.000 | -0.046 | -0.000 |
| Random | order-management | 0.246 | 0.092 | 0.062 | 0.092 | 0.000 | 0.000 | 0.000 |
| Lifecycle | order-management | 0.123 | 0.015 | 0.038 | 0.069 | 0.000 | -0.046 | -0.000 |
| FIFO | procure-to-pay | 0.317 | 0.000 | 0.171 | 0.146 | 0.000 | -0.025 | 0.000 |
| LRU | procure-to-pay | 0.133 | 0.000 | 0.079 | 0.054 | 0.000 | -0.208 | 0.000 |
| LFU | procure-to-pay | 0.342 | 0.000 | 0.183 | 0.158 | 0.000 | -0.000 | 0.000 |
| LFU-DA | procure-to-pay | 0.308 | 0.000 | 0.167 | 0.142 | 0.000 | -0.033 | 0.000 |
| Random | procure-to-pay | 0.375 | 0.033 | 0.183 | 0.158 | -0.000 | -0.000 | -0.000 |
| Lifecycle | procure-to-pay | 0.242 | 0.000 | 0.133 | 0.108 | 0.000 | -0.100 | 0.000 |
| FIFO | hinge | 0.188 | 0.000 | 0.094 | 0.093 | 0.000 | -0.078 | 0.000 |
| LRU | hinge | 0.154 | 0.000 | 0.068 | 0.085 | 0.000 | -0.094 | 0.000 |
| LFU | hinge | 0.209 | 0.000 | 0.096 | 0.113 | 0.000 | -0.038 | 0.000 |
| LFU-DA | hinge | 0.172 | 0.000 | 0.084 | 0.089 | 0.000 | -0.087 | 0.000 |
| Random | hinge | 0.295 | 0.061 | 0.120 | 0.114 | 0.000 | -0.020 | 0.001 |
| Lifecycle | hinge | 0.166 | 0.000 | 0.074 | 0.092 | 0.000 | -0.081 | 0.000 |
| FIFO | age-of-empires | 0.284 | 0.063 | 0.075 | 0.146 | 0.000 | -0.139 | 0.013 |
| LRU | age-of-empires | 0.272 | 0.063 | 0.069 | 0.140 | 0.000 | -0.150 | 0.013 |
| LFU | age-of-empires | 0.361 | 0.066 | 0.112 | 0.183 | 0.000 | -0.069 | 0.013 |
| LFU-DA | age-of-empires | 0.269 | 0.063 | 0.067 | 0.138 | 0.000 | -0.153 | 0.013 |
| Random | age-of-empires | 0.377 | 0.092 | 0.120 | 0.165 | 0.000 | -0.052 | 0.006 |
| Lifecycle | age-of-empires | 0.238 | 0.062 | 0.053 | 0.124 | 0.000 | -0.181 | 0.013 |
| FIFO | angular | 0.200 | 0.200 | -0.100 | 0.100 | 0.000 | -0.200 | 0.000 |
| LRU | angular | 0.200 | 0.200 | -0.100 | 0.100 | 0.000 | -0.200 | 0.000 |
| LFU | angular | 0.400 | 0.200 | 0.000 | 0.200 | 0.000 | 0.000 | 0.000 |
| LFU-DA | angular | 0.200 | 0.200 | -0.100 | 0.100 | 0.000 | -0.200 | 0.000 |
| Random | angular | 0.160 | 0.160 | -0.100 | 0.100 | 0.000 | -0.200 | 0.000 |
| Lifecycle | angular | 0.200 | 0.200 | -0.100 | 0.100 | 0.000 | -0.200 | 0.000 |
