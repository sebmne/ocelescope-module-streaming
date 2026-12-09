# Evaluation: shapley

Generated 2026-12-08 09:52 UTC from commit(s) b3334f5.

- Logs: container-logistics, order-management, procure-to-pay
- Heuristics: FIFO, LRU, LFU, LFU-DA, Random, Lifecycle
- Levels f: 0.005, 0.01, 0.02, 0.05, 0.1

In the loss game at the level f, every bounded stream-sized buffer keeps max(1, ⌊f · peak⌋) entries, relative to its own peak in the unbounded run; all other buffers never evict.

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

### Mean contributions of the buffers over f ∈ {0.005, 0.01, 0.02, 0.05, 0.1}

![Mean contributions of the buffers of OCPN (Liss)](figures/ocpn-liss-shapley.png)

PDF: [figures/ocpn-liss-shapley.pdf](figures/ocpn-liss-shapley.pdf)

The Shapley values of the mean loss over the levels, i.e., the mean of the contributions at the single levels; for a heuristic and log, they add up to the mean loss when all stream-sized buffers are bounded. One dot per heuristic and log; buffers ordered by their mean absolute contribution. A value below 0 means that bounding the buffer lowers the loss caused by bounding others.

Mean interaction Ī(a, b) over the levels, with I(a, b) = L({a, b}) − L({a}) − L({b}): above 0, bounding both buffers costs more than the sum of bounding each; below 0, the losses overlap or one bound mitigates the other.

| Heuristic | Log | arcs × event_activity | objects × arcs | objects × event_activity |
|---|---|---|---|---|
| FIFO | container-logistics | -0.046 | 0.037 | -0.027 |
| LRU | container-logistics | -0.046 | 0.032 | -0.026 |
| LFU | container-logistics | -0.046 | 0.176 | -0.021 |
| LFU-DA | container-logistics | -0.046 | 0.040 | -0.027 |
| Random | container-logistics | 0.001 | 0.030 | -0.019 |
| Lifecycle | container-logistics | -0.046 | 0.018 | -0.026 |
| FIFO | order-management | -0.020 | 0.016 | -0.000 |
| LRU | order-management | -0.020 | 0.022 | -0.000 |
| LFU | order-management | -0.020 | 0.107 | 0.002 |
| LFU-DA | order-management | -0.020 | 0.016 | -0.000 |
| Random | order-management | 0.001 | 0.023 | -0.000 |
| Lifecycle | order-management | -0.020 | 0.022 | -0.000 |
| FIFO | procure-to-pay | -0.076 | 0.036 | -0.001 |
| LRU | procure-to-pay | -0.076 | 0.038 | -0.001 |
| LFU | procure-to-pay | -0.076 | 0.264 | 0.003 |
| LFU-DA | procure-to-pay | -0.076 | 0.043 | -0.001 |
| Random | procure-to-pay | -0.017 | 0.027 | -0.001 |
| Lifecycle | procure-to-pay | -0.076 | 0.038 | -0.001 |

Per level f: the loss L(N) of Structural F1 when all stream-sized buffers are bounded, the contribution (Shapley value) of every buffer to it, which add up to L(N), and the interaction I(a, b) of every pair.

### f = 0.005

| Heuristic | Log | L(N) | arcs | event_activity | objects | I(arcs × event_activity) | I(objects × arcs) | I(objects × event_activity) |
|---|---|---|---|---|---|---|---|---|
| FIFO | container-logistics | 0.436 | 0.261 | 0.295 | -0.120 | -0.236 | 0.055 | -0.108 |
| LRU | container-logistics | 0.436 | 0.259 | 0.295 | -0.118 | -0.236 | 0.052 | -0.106 |
| LFU | container-logistics | 0.651 | 0.339 | 0.316 | -0.004 | -0.236 | 0.194 | -0.082 |
| LFU-DA | container-logistics | 0.436 | 0.261 | 0.295 | -0.120 | -0.236 | 0.055 | -0.108 |
| Random | container-logistics | 0.222 | 0.078 | 0.273 | -0.128 | -0.000 | 0.042 | -0.074 |
| Lifecycle | container-logistics | 0.429 | 0.259 | 0.294 | -0.124 | -0.236 | 0.048 | -0.112 |
| FIFO | order-management | 0.289 | 0.230 | 0.030 | 0.029 | -0.060 | 0.050 | 0.000 |
| LRU | order-management | 0.318 | 0.245 | 0.030 | 0.044 | -0.060 | 0.080 | 0.000 |
| LFU | order-management | 0.331 | 0.241 | 0.031 | 0.059 | -0.060 | 0.077 | 0.006 |
| LFU-DA | order-management | 0.287 | 0.229 | 0.030 | 0.028 | -0.060 | 0.049 | 0.000 |
| Random | order-management | 0.147 | 0.082 | 0.026 | 0.040 | 0.003 | 0.070 | 0.000 |
| Lifecycle | order-management | 0.318 | 0.245 | 0.030 | 0.044 | -0.060 | 0.080 | 0.000 |
| FIFO | procure-to-pay | 0.452 | 0.207 | 0.191 | 0.054 | -0.242 | 0.097 | -0.002 |
| LRU | procure-to-pay | 0.452 | 0.207 | 0.191 | 0.054 | -0.242 | 0.097 | -0.002 |
| LFU | procure-to-pay | 0.693 | 0.296 | 0.179 | 0.218 | -0.242 | 0.312 | 0.012 |
| LFU-DA | procure-to-pay | 0.452 | 0.207 | 0.191 | 0.054 | -0.242 | 0.097 | -0.002 |
| Random | procure-to-pay | 0.318 | 0.103 | 0.172 | 0.042 | -0.048 | 0.107 | -0.002 |
| Lifecycle | procure-to-pay | 0.452 | 0.207 | 0.191 | 0.054 | -0.242 | 0.097 | -0.002 |

### f = 0.01

| Heuristic | Log | L(N) | arcs | event_activity | objects | I(arcs × event_activity) | I(objects × arcs) | I(objects × event_activity) |
|---|---|---|---|---|---|---|---|---|
| FIFO | container-logistics | 0.035 | 0.036 | 0.108 | -0.109 | 0.005 | 0.046 | -0.027 |
| LRU | container-logistics | 0.075 | 0.047 | 0.109 | -0.082 | 0.005 | 0.068 | -0.024 |
| LFU | container-logistics | 0.225 | 0.117 | 0.120 | -0.012 | 0.005 | 0.187 | -0.024 |
| LFU-DA | container-logistics | 0.035 | 0.036 | 0.108 | -0.109 | 0.005 | 0.046 | -0.027 |
| Random | container-logistics | 0.054 | 0.038 | 0.125 | -0.109 | 0.005 | 0.046 | -0.024 |
| Lifecycle | container-logistics | 0.071 | 0.031 | 0.110 | -0.071 | 0.005 | 0.040 | -0.020 |
| FIFO | order-management | 0.215 | 0.170 | 0.033 | 0.013 | -0.040 | 0.033 | -0.000 |
| LRU | order-management | 0.214 | 0.169 | 0.033 | 0.012 | -0.040 | 0.032 | -0.000 |
| LFU | order-management | 0.297 | 0.216 | 0.033 | 0.048 | -0.040 | 0.127 | 0.002 |
| LFU-DA | order-management | 0.215 | 0.170 | 0.033 | 0.013 | -0.040 | 0.033 | -0.000 |
| Random | order-management | 0.052 | 0.023 | 0.003 | 0.026 | -0.000 | 0.046 | -0.000 |
| Lifecycle | order-management | 0.214 | 0.169 | 0.033 | 0.012 | -0.040 | 0.032 | -0.000 |
| FIFO | procure-to-pay | 0.260 | 0.080 | 0.150 | 0.031 | -0.067 | 0.093 | -0.001 |
| LRU | procure-to-pay | 0.260 | 0.080 | 0.150 | 0.031 | -0.067 | 0.093 | -0.001 |
| LFU | procure-to-pay | 0.539 | 0.213 | 0.137 | 0.189 | -0.067 | 0.389 | 0.001 |
| LFU-DA | procure-to-pay | 0.260 | 0.080 | 0.150 | 0.031 | -0.067 | 0.093 | -0.001 |
| Random | procure-to-pay | 0.242 | 0.067 | 0.157 | 0.017 | -0.035 | 0.023 | -0.001 |
| Lifecycle | procure-to-pay | 0.260 | 0.080 | 0.150 | 0.031 | -0.067 | 0.093 | -0.001 |

### f = 0.02

| Heuristic | Log | L(N) | arcs | event_activity | objects | I(arcs × event_activity) | I(objects × arcs) | I(objects × event_activity) |
|---|---|---|---|---|---|---|---|---|
| FIFO | container-logistics | -0.076 | 0.027 | 0.000 | -0.103 | 0.000 | 0.039 | 0.000 |
| LRU | container-logistics | -0.036 | 0.027 | 0.000 | -0.063 | 0.000 | 0.040 | 0.000 |
| LFU | container-logistics | 0.070 | 0.092 | 0.000 | -0.022 | 0.000 | 0.170 | 0.000 |
| LFU-DA | container-logistics | -0.076 | 0.019 | 0.000 | -0.095 | 0.000 | 0.025 | 0.000 |
| Random | container-logistics | -0.073 | 0.023 | 0.012 | -0.108 | -0.000 | 0.025 | 0.003 |
| Lifecycle | container-logistics | 0.011 | 0.008 | 0.000 | 0.004 | 0.000 | 0.001 | 0.000 |
| FIFO | order-management | 0.003 | 0.000 | 0.000 | 0.003 | 0.000 | 0.000 | 0.000 |
| LRU | order-management | 0.001 | -0.001 | 0.000 | 0.002 | 0.000 | -0.002 | 0.000 |
| LFU | order-management | 0.131 | 0.063 | 0.000 | 0.068 | 0.000 | 0.127 | 0.000 |
| LFU-DA | order-management | 0.003 | 0.000 | 0.000 | 0.003 | 0.000 | 0.000 | 0.000 |
| Random | order-management | 0.003 | -0.000 | 0.000 | 0.003 | -0.000 | -0.000 | -0.000 |
| Lifecycle | order-management | 0.001 | -0.001 | 0.000 | 0.002 | 0.000 | -0.002 | 0.000 |
| FIFO | procure-to-pay | 0.154 | 0.052 | 0.091 | 0.011 | -0.069 | -0.001 | 0.000 |
| LRU | procure-to-pay | 0.154 | 0.052 | 0.091 | 0.011 | -0.069 | -0.001 | 0.000 |
| LFU | procure-to-pay | 0.373 | 0.166 | 0.082 | 0.125 | -0.069 | 0.246 | 0.000 |
| LFU-DA | procure-to-pay | 0.178 | 0.065 | 0.090 | 0.024 | -0.069 | 0.027 | 0.000 |
| Random | procure-to-pay | 0.070 | 0.021 | 0.037 | 0.012 | 0.000 | 0.003 | -0.000 |
| Lifecycle | procure-to-pay | 0.154 | 0.052 | 0.091 | 0.011 | -0.069 | -0.001 | 0.000 |

### f = 0.05

| Heuristic | Log | L(N) | arcs | event_activity | objects | I(arcs × event_activity) | I(objects × arcs) | I(objects × event_activity) |
|---|---|---|---|---|---|---|---|---|
| FIFO | container-logistics | -0.107 | 0.002 | 0.000 | -0.109 | 0.000 | 0.026 | 0.000 |
| LRU | container-logistics | -0.054 | -0.011 | 0.000 | -0.043 | 0.000 | 0.001 | 0.000 |
| LFU | container-logistics | 0.070 | 0.083 | 0.000 | -0.013 | 0.000 | 0.188 | 0.000 |
| LFU-DA | container-logistics | -0.043 | 0.027 | 0.000 | -0.070 | 0.000 | 0.075 | 0.000 |
| Random | container-logistics | -0.100 | 0.013 | 0.000 | -0.113 | 0.000 | 0.018 | 0.000 |
| Lifecycle | container-logistics | -0.008 | -0.011 | 0.000 | 0.003 | 0.000 | -0.000 | 0.000 |
| FIFO | order-management | 0.002 | -0.001 | 0.000 | 0.002 | 0.000 | -0.002 | 0.000 |
| LRU | order-management | 0.002 | 0.000 | 0.000 | 0.002 | 0.000 | 0.000 | 0.000 |
| LFU | order-management | 0.126 | 0.061 | 0.000 | 0.065 | 0.000 | 0.123 | 0.000 |
| LFU-DA | order-management | 0.002 | -0.001 | 0.000 | 0.002 | 0.000 | -0.002 | 0.000 |
| Random | order-management | 0.003 | 0.000 | 0.000 | 0.003 | -0.000 | -0.000 | -0.000 |
| Lifecycle | order-management | 0.002 | 0.000 | 0.000 | 0.002 | 0.000 | 0.000 | 0.000 |
| FIFO | procure-to-pay | 0.067 | -0.005 | 0.066 | 0.005 | 0.000 | -0.011 | -0.001 |
| LRU | procure-to-pay | 0.067 | 0.000 | 0.067 | 0.000 | 0.000 | 0.000 | 0.000 |
| LFU | procure-to-pay | 0.313 | 0.113 | 0.077 | 0.123 | 0.000 | 0.203 | -0.001 |
| LFU-DA | procure-to-pay | 0.076 | 0.000 | 0.066 | 0.010 | 0.000 | 0.000 | -0.001 |
| Random | procure-to-pay | 0.043 | 0.000 | 0.032 | 0.011 | 0.000 | 0.000 | 0.001 |
| Lifecycle | procure-to-pay | 0.067 | 0.000 | 0.067 | 0.000 | 0.000 | 0.000 | 0.000 |

### f = 0.1

| Heuristic | Log | L(N) | arcs | event_activity | objects | I(arcs × event_activity) | I(objects × arcs) | I(objects × event_activity) |
|---|---|---|---|---|---|---|---|---|
| FIFO | container-logistics | -0.011 | -0.002 | 0.000 | -0.009 | 0.000 | 0.018 | 0.000 |
| LRU | container-logistics | -0.011 | -0.011 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| LFU | container-logistics | 0.022 | 0.059 | 0.000 | -0.037 | 0.000 | 0.141 | 0.000 |
| LFU-DA | container-logistics | -0.011 | -0.011 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| Random | container-logistics | -0.111 | 0.003 | 0.000 | -0.114 | 0.000 | 0.016 | 0.000 |
| Lifecycle | container-logistics | -0.011 | -0.011 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| FIFO | order-management | 0.002 | 0.000 | 0.000 | 0.002 | 0.000 | 0.000 | 0.000 |
| LRU | order-management | 0.000 | -0.001 | 0.000 | 0.001 | 0.000 | -0.002 | 0.000 |
| LFU | order-management | 0.086 | 0.041 | 0.000 | 0.045 | 0.000 | 0.083 | 0.000 |
| LFU-DA | order-management | 0.002 | 0.000 | 0.000 | 0.002 | 0.000 | 0.000 | 0.000 |
| Random | order-management | 0.003 | 0.000 | 0.000 | 0.003 | -0.000 | -0.000 | -0.000 |
| Lifecycle | order-management | 0.000 | -0.001 | 0.000 | 0.001 | 0.000 | -0.002 | 0.000 |
| FIFO | procure-to-pay | 0.053 | 0.000 | 0.053 | 0.000 | 0.000 | 0.000 | 0.000 |
| LRU | procure-to-pay | 0.053 | 0.000 | 0.053 | 0.000 | 0.000 | 0.000 | 0.000 |
| LFU | procure-to-pay | 0.217 | 0.079 | 0.047 | 0.091 | 0.000 | 0.170 | 0.001 |
| LFU-DA | procure-to-pay | 0.065 | 0.000 | 0.053 | 0.012 | 0.000 | 0.000 | 0.001 |
| Random | procure-to-pay | 0.011 | 0.000 | 0.000 | 0.011 | 0.000 | 0.000 | 0.000 |
| Lifecycle | procure-to-pay | 0.053 | 0.000 | 0.053 | 0.000 | 0.000 | 0.000 | 0.000 |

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

### Mean contributions of the buffers over f ∈ {0.005, 0.01, 0.02, 0.05, 0.1}

![Mean contributions of the buffers of TOTeM (Liss)](figures/totem-liss-shapley.png)

PDF: [figures/totem-liss-shapley.pdf](figures/totem-liss-shapley.pdf)

The Shapley values of the mean loss over the levels, i.e., the mean of the contributions at the single levels; for a heuristic and log, they add up to the mean loss when all stream-sized buffers are bounded. One dot per heuristic and log; buffers ordered by their mean absolute contribution. A value below 0 means that bounding the buffer lowers the loss caused by bounding others.

Mean interaction Ī(a, b) over the levels, with I(a, b) = L({a, b}) − L({a}) − L({b}): above 0, bounding both buffers costs more than the sum of bounding each; below 0, the losses overlap or one bound mitigates the other.

| Heuristic | Log | lifespans × event_cardinality | lifespans × log_cardinality | log_cardinality × event_cardinality |
|---|---|---|---|---|
| FIFO | container-logistics | 0.000 | -0.113 | 0.003 |
| LRU | container-logistics | 0.000 | -0.109 | 0.003 |
| LFU | container-logistics | 0.000 | -0.047 | 0.003 |
| LFU-DA | container-logistics | -0.000 | -0.104 | 0.003 |
| Random | container-logistics | 0.000 | -0.067 | -0.000 |
| Lifecycle | container-logistics | -0.000 | -0.082 | 0.003 |
| FIFO | order-management | -0.000 | -0.058 | 0.016 |
| LRU | order-management | 0.000 | -0.058 | 0.016 |
| LFU | order-management | -0.000 | 0.020 | 0.016 |
| LFU-DA | order-management | 0.000 | -0.058 | 0.016 |
| Random | order-management | -0.000 | -0.011 | -0.000 |
| Lifecycle | order-management | 0.000 | -0.058 | 0.016 |
| FIFO | procure-to-pay | 0.000 | -0.063 | -0.001 |
| LRU | procure-to-pay | 0.000 | -0.093 | -0.001 |
| LFU | procure-to-pay | 0.000 | 0.133 | -0.001 |
| LFU-DA | procure-to-pay | 0.000 | -0.043 | -0.001 |
| Random | procure-to-pay | -0.000 | -0.005 | -0.000 |
| Lifecycle | procure-to-pay | 0.000 | -0.078 | -0.001 |

Per level f: the loss L(N) of Structural F1 when all stream-sized buffers are bounded, the contribution (Shapley value) of every buffer to it, which add up to L(N), and the interaction I(a, b) of every pair.

### f = 0.005

| Heuristic | Log | L(N) | event_cardinality | lifespans | log_cardinality | I(lifespans × event_cardinality) | I(lifespans × log_cardinality) | I(log_cardinality × event_cardinality) |
|---|---|---|---|---|---|---|---|---|
| FIFO | container-logistics | 0.258 | 0.107 | 0.027 | 0.124 | 0.000 | -0.100 | 0.015 |
| LRU | container-logistics | 0.235 | 0.107 | 0.005 | 0.123 | 0.000 | -0.100 | 0.015 |
| LFU | container-logistics | 0.282 | 0.108 | 0.039 | 0.135 | 0.000 | -0.078 | 0.015 |
| LFU-DA | container-logistics | 0.305 | 0.108 | 0.062 | 0.136 | -0.000 | -0.078 | 0.015 |
| Random | container-logistics | 0.189 | 0.049 | -0.002 | 0.142 | -0.000 | -0.102 | -0.000 |
| Lifecycle | container-logistics | 0.235 | 0.107 | 0.005 | 0.123 | 0.000 | -0.100 | 0.015 |
| FIFO | order-management | 0.310 | 0.122 | 0.002 | 0.187 | -0.000 | -0.054 | 0.078 |
| LRU | order-management | 0.272 | 0.119 | -0.031 | 0.184 | 0.000 | -0.054 | 0.078 |
| LFU | order-management | 0.368 | 0.125 | 0.052 | 0.191 | -0.000 | -0.054 | 0.078 |
| LFU-DA | order-management | 0.291 | 0.120 | -0.015 | 0.186 | 0.000 | -0.054 | 0.078 |
| Random | order-management | 0.306 | 0.094 | 0.022 | 0.191 | 0.000 | -0.052 | -0.000 |
| Lifecycle | order-management | 0.282 | 0.120 | -0.023 | 0.185 | 0.000 | -0.054 | 0.078 |
| FIFO | procure-to-pay | 0.243 | 0.047 | 0.058 | 0.138 | 0.000 | -0.117 | -0.007 |
| LRU | procure-to-pay | 0.226 | 0.046 | 0.041 | 0.138 | 0.000 | -0.117 | -0.007 |
| LFU | procure-to-pay | 0.374 | 0.048 | 0.106 | 0.219 | 0.000 | 0.042 | -0.007 |
| LFU-DA | procure-to-pay | 0.287 | 0.047 | 0.080 | 0.160 | 0.000 | -0.075 | -0.007 |
| Random | procure-to-pay | 0.352 | 0.063 | 0.112 | 0.177 | 0.000 | -0.023 | 0.000 |
| Lifecycle | procure-to-pay | 0.226 | 0.046 | 0.041 | 0.138 | 0.000 | -0.117 | -0.007 |

### f = 0.01

| Heuristic | Log | L(N) | event_cardinality | lifespans | log_cardinality | I(lifespans × event_cardinality) | I(lifespans × log_cardinality) | I(log_cardinality × event_cardinality) |
|---|---|---|---|---|---|---|---|---|
| FIFO | container-logistics | 0.056 | 0.011 | -0.050 | 0.094 | 0.000 | -0.144 | 0.000 |
| LRU | container-logistics | 0.111 | 0.011 | -0.006 | 0.106 | 0.000 | -0.122 | 0.000 |
| LFU | container-logistics | 0.144 | 0.011 | 0.022 | 0.111 | 0.000 | -0.111 | 0.000 |
| LFU-DA | container-logistics | 0.100 | 0.011 | -0.017 | 0.106 | -0.000 | -0.122 | 0.000 |
| Random | container-logistics | 0.151 | 0.036 | -0.007 | 0.122 | -0.000 | -0.084 | -0.000 |
| Lifecycle | container-logistics | 0.133 | 0.011 | 0.000 | 0.122 | -0.000 | -0.089 | 0.000 |
| FIFO | order-management | 0.177 | 0.023 | 0.019 | 0.135 | 0.000 | -0.054 | 0.000 |
| LRU | order-management | 0.131 | 0.023 | -0.027 | 0.135 | 0.000 | -0.054 | 0.000 |
| LFU | order-management | 0.231 | 0.023 | 0.046 | 0.162 | 0.000 | 0.000 | 0.000 |
| LFU-DA | order-management | 0.131 | 0.023 | -0.027 | 0.135 | 0.000 | -0.054 | 0.000 |
| Random | order-management | 0.283 | 0.092 | 0.056 | 0.135 | 0.000 | -0.005 | 0.000 |
| Lifecycle | order-management | 0.131 | 0.023 | -0.027 | 0.135 | 0.000 | -0.054 | 0.000 |
| FIFO | procure-to-pay | 0.100 | 0.000 | -0.021 | 0.121 | 0.000 | -0.075 | 0.000 |
| LRU | procure-to-pay | 0.183 | 0.000 | 0.062 | 0.121 | 0.000 | -0.075 | 0.000 |
| LFU | procure-to-pay | 0.317 | 0.000 | 0.112 | 0.204 | 0.000 | 0.092 | 0.000 |
| LFU-DA | procure-to-pay | 0.208 | 0.000 | 0.075 | 0.133 | 0.000 | -0.050 | 0.000 |
| Random | procure-to-pay | 0.318 | 0.033 | 0.119 | 0.166 | -0.000 | 0.012 | -0.000 |
| Lifecycle | procure-to-pay | 0.183 | 0.000 | 0.062 | 0.121 | 0.000 | -0.075 | 0.000 |

### f = 0.02

| Heuristic | Log | L(N) | event_cardinality | lifespans | log_cardinality | I(lifespans × event_cardinality) | I(lifespans × log_cardinality) | I(log_cardinality × event_cardinality) |
|---|---|---|---|---|---|---|---|---|
| FIFO | container-logistics | 0.078 | 0.000 | -0.011 | 0.089 | 0.000 | -0.111 | 0.000 |
| LRU | container-logistics | 0.078 | 0.000 | -0.011 | 0.089 | 0.000 | -0.111 | 0.000 |
| LFU | container-logistics | 0.144 | 0.000 | 0.039 | 0.106 | 0.000 | -0.078 | 0.000 |
| LFU-DA | container-logistics | 0.100 | 0.000 | 0.011 | 0.089 | 0.000 | -0.111 | 0.000 |
| Random | container-logistics | 0.147 | 0.027 | 0.010 | 0.110 | 0.000 | -0.060 | -0.000 |
| Lifecycle | container-logistics | 0.133 | 0.000 | 0.028 | 0.106 | 0.000 | -0.078 | 0.000 |
| FIFO | order-management | 0.108 | 0.000 | 0.015 | 0.092 | 0.000 | -0.092 | 0.000 |
| LRU | order-management | 0.046 | 0.000 | -0.046 | 0.092 | 0.000 | -0.092 | 0.000 |
| LFU | order-management | 0.200 | 0.000 | 0.046 | 0.154 | 0.000 | 0.031 | 0.000 |
| LFU-DA | order-management | 0.077 | 0.000 | -0.015 | 0.092 | 0.000 | -0.092 | 0.000 |
| Random | order-management | 0.285 | 0.092 | 0.082 | 0.111 | -0.000 | 0.003 | -0.000 |
| Lifecycle | order-management | 0.046 | 0.000 | -0.046 | 0.092 | 0.000 | -0.092 | 0.000 |
| FIFO | procure-to-pay | 0.183 | 0.017 | 0.029 | 0.138 | 0.000 | -0.042 | 0.000 |
| LRU | procure-to-pay | 0.108 | 0.017 | -0.025 | 0.117 | 0.000 | -0.083 | 0.000 |
| LFU | procure-to-pay | 0.358 | 0.017 | 0.092 | 0.250 | 0.000 | 0.183 | 0.000 |
| LFU-DA | procure-to-pay | 0.283 | 0.017 | 0.121 | 0.146 | 0.000 | -0.025 | 0.000 |
| Random | procure-to-pay | 0.278 | 0.033 | 0.092 | 0.153 | -0.000 | -0.010 | -0.000 |
| Lifecycle | procure-to-pay | 0.108 | 0.017 | -0.033 | 0.125 | 0.000 | -0.067 | 0.000 |

### f = 0.05

| Heuristic | Log | L(N) | event_cardinality | lifespans | log_cardinality | I(lifespans × event_cardinality) | I(lifespans × log_cardinality) | I(log_cardinality × event_cardinality) |
|---|---|---|---|---|---|---|---|---|
| FIFO | container-logistics | 0.022 | 0.000 | -0.050 | 0.072 | 0.000 | -0.100 | 0.000 |
| LRU | container-logistics | 0.067 | 0.000 | -0.006 | 0.072 | 0.000 | -0.100 | 0.000 |
| LFU | container-logistics | 0.144 | 0.000 | 0.050 | 0.094 | 0.000 | -0.056 | 0.000 |
| LFU-DA | container-logistics | 0.044 | 0.000 | -0.028 | 0.072 | 0.000 | -0.100 | 0.000 |
| Random | container-logistics | 0.122 | 0.022 | -0.000 | 0.100 | 0.000 | -0.044 | 0.000 |
| Lifecycle | container-logistics | 0.122 | 0.000 | 0.033 | 0.089 | 0.000 | -0.067 | 0.000 |
| FIFO | order-management | 0.108 | 0.000 | 0.038 | 0.069 | 0.000 | -0.046 | 0.000 |
| LRU | order-management | 0.062 | 0.000 | -0.008 | 0.069 | 0.000 | -0.046 | 0.000 |
| LFU | order-management | 0.169 | 0.000 | 0.046 | 0.123 | 0.000 | 0.062 | 0.000 |
| LFU-DA | order-management | 0.092 | 0.000 | 0.023 | 0.069 | 0.000 | -0.046 | 0.000 |
| Random | order-management | 0.246 | 0.092 | 0.062 | 0.092 | 0.000 | 0.000 | 0.000 |
| Lifecycle | order-management | 0.046 | 0.000 | -0.023 | 0.069 | 0.000 | -0.046 | 0.000 |
| FIFO | procure-to-pay | 0.083 | 0.000 | -0.038 | 0.121 | 0.000 | -0.075 | 0.000 |
| LRU | procure-to-pay | 0.042 | 0.000 | -0.058 | 0.100 | 0.000 | -0.117 | 0.000 |
| LFU | procure-to-pay | 0.342 | 0.000 | 0.100 | 0.242 | 0.000 | 0.167 | 0.000 |
| LFU-DA | procure-to-pay | 0.175 | 0.000 | 0.033 | 0.142 | 0.000 | -0.033 | 0.000 |
| Random | procure-to-pay | 0.288 | 0.033 | 0.098 | 0.157 | -0.000 | -0.003 | -0.000 |
| Lifecycle | procure-to-pay | 0.092 | 0.000 | -0.033 | 0.125 | 0.000 | -0.067 | 0.000 |

### f = 0.1

| Heuristic | Log | L(N) | event_cardinality | lifespans | log_cardinality | I(lifespans × event_cardinality) | I(lifespans × log_cardinality) | I(log_cardinality × event_cardinality) |
|---|---|---|---|---|---|---|---|---|
| FIFO | container-logistics | 0.033 | 0.000 | -0.033 | 0.067 | 0.000 | -0.111 | 0.000 |
| LRU | container-logistics | 0.056 | 0.000 | -0.011 | 0.067 | 0.000 | -0.111 | 0.000 |
| LFU | container-logistics | 0.244 | 0.000 | 0.078 | 0.167 | 0.000 | 0.089 | 0.000 |
| LFU-DA | container-logistics | 0.033 | 0.000 | -0.033 | 0.067 | 0.000 | -0.111 | 0.000 |
| Random | container-logistics | 0.122 | 0.022 | -0.000 | 0.100 | 0.000 | -0.044 | 0.000 |
| Lifecycle | container-logistics | 0.089 | 0.000 | 0.006 | 0.083 | 0.000 | -0.078 | 0.000 |
| FIFO | order-management | 0.108 | 0.015 | 0.023 | 0.069 | 0.000 | -0.046 | -0.000 |
| LRU | order-management | 0.062 | 0.015 | -0.023 | 0.069 | 0.000 | -0.046 | -0.000 |
| LFU | order-management | 0.185 | 0.015 | 0.046 | 0.123 | 0.000 | 0.062 | -0.000 |
| LFU-DA | order-management | 0.092 | 0.015 | 0.008 | 0.069 | 0.000 | -0.046 | -0.000 |
| Random | order-management | 0.246 | 0.092 | 0.062 | 0.092 | 0.000 | 0.000 | 0.000 |
| Lifecycle | order-management | 0.062 | 0.015 | -0.023 | 0.069 | 0.000 | -0.046 | -0.000 |
| FIFO | procure-to-pay | 0.150 | 0.000 | -0.004 | 0.154 | 0.000 | -0.008 | 0.000 |
| LRU | procure-to-pay | 0.083 | 0.000 | -0.038 | 0.121 | 0.000 | -0.075 | 0.000 |
| LFU | procure-to-pay | 0.342 | 0.000 | 0.092 | 0.250 | 0.000 | 0.183 | 0.000 |
| LFU-DA | procure-to-pay | 0.175 | 0.000 | 0.033 | 0.142 | 0.000 | -0.033 | 0.000 |
| Random | procure-to-pay | 0.295 | 0.033 | 0.103 | 0.158 | -0.000 | -0.000 | -0.000 |
| Lifecycle | procure-to-pay | 0.108 | 0.000 | -0.017 | 0.125 | 0.000 | -0.067 | 0.000 |
