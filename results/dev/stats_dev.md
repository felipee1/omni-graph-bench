## Scoreboard

| driver | n | file Acc@1 | file Acc@3 | file Acc@5 | modu Acc@10 | func Acc@5 | func Acc@10 | func Recall@10 | func MRR |
|---|---|---|---|---|---|---|---|---|---|
| bm25 | 50 | 0.380 | 0.720 | 0.720 | 0.620 | 0.320 | 0.440 | 0.453 | 0.256 |
| dense | 50 | 0.380 | 0.680 | 0.780 | 0.680 | 0.260 | 0.380 | 0.403 | 0.174 |
| codebase_memory | 50 | 0.220 | 0.360 | 0.440 | 0.440 | 0.200 | 0.240 | 0.250 | 0.174 |
| graphify | 50 | 0.420 | 0.540 | 0.640 | 0.580 | 0.160 | 0.180 | 0.190 | 0.143 |
| omnigraph_v12_search | 50 | 0.340 | 0.580 | 0.640 | 0.580 | 0.260 | 0.280 | 0.303 | 0.210 |
| omnigraph_v13_search | 50 | 0.540 | 0.780 | 0.800 | 0.780 | 0.480 | 0.620 | 0.633 | 0.373 |
| omnigraph_v13_brief | 50 | 0.540 | 0.780 | 0.800 | 0.760 | 0.440 | 0.580 | 0.603 | 0.353 |
| bm25 (tests-dropped) | 50 | 0.520 | 0.720 | 0.760 | 0.700 | 0.420 | 0.580 | 0.593 | 0.333 |
| dense (tests-dropped) | 50 | 0.520 | 0.740 | 0.820 | 0.680 | 0.340 | 0.480 | 0.490 | 0.202 |
| codebase_memory (tests-dropped) | 50 | 0.260 | 0.460 | 0.520 | 0.460 | 0.220 | 0.320 | 0.320 | 0.199 |
| graphify (tests-dropped) | 50 | 0.420 | 0.560 | 0.640 | 0.580 | 0.160 | 0.180 | 0.190 | 0.143 |

## Primary family (Holm across these rows)

| treatment | baseline | metric | n | treat | base | diff [95% CI] | test | p | p_holm |
|---|---|---|---|---|---|---|---|---|---|
| omnigraph_v12_search | bm25 | file Acc@5 | 50 | 0.640 | 0.720 | -0.080 [-0.200, +0.040] | mcnemar_exact | 0.3438 | 1.0000 |
| omnigraph_v12_search | bm25 | module Acc@10 | 50 | 0.580 | 0.620 | -0.040 [-0.120, +0.040] | mcnemar_exact | 0.6250 | 1.0000 |
| omnigraph_v12_search | bm25 | function Acc@10 | 50 | 0.280 | 0.440 | -0.160 [-0.280, -0.040] | mcnemar_exact | 0.0215 | 0.5156 |
| omnigraph_v12_search | dense | file Acc@5 | 50 | 0.640 | 0.780 | -0.140 [-0.260, -0.020] | mcnemar_exact | 0.0654 | 1.0000 |
| omnigraph_v12_search | dense | module Acc@10 | 50 | 0.580 | 0.680 | -0.100 [-0.240, +0.020] | mcnemar_exact | 0.2266 | 1.0000 |
| omnigraph_v12_search | dense | function Acc@10 | 50 | 0.280 | 0.380 | -0.100 [-0.260, +0.060] | mcnemar_exact | 0.3323 | 1.0000 |
| omnigraph_v12_search | codebase_memory | file Acc@5 | 50 | 0.640 | 0.440 | +0.200 [+0.080, +0.320] | mcnemar_exact | 0.0063 | 0.1777 |
| omnigraph_v12_search | codebase_memory | module Acc@10 | 50 | 0.580 | 0.440 | +0.140 [+0.000, +0.280] | mcnemar_exact | 0.0923 | 1.0000 |
| omnigraph_v12_search | codebase_memory | function Acc@10 | 50 | 0.280 | 0.240 | +0.040 [-0.080, +0.160] | mcnemar_exact | 0.7539 | 1.0000 |
| omnigraph_v12_search | graphify | file Acc@5 | 50 | 0.640 | 0.640 | +0.000 [-0.120, +0.120] | mcnemar_exact | 1.0000 | 1.0000 |
| omnigraph_v12_search | graphify | module Acc@10 | 50 | 0.580 | 0.580 | +0.000 [-0.120, +0.120] | mcnemar_exact | 1.0000 | 1.0000 |
| omnigraph_v12_search | graphify | function Acc@10 | 50 | 0.280 | 0.180 | +0.100 [-0.020, +0.220] | mcnemar_exact | 0.2266 | 1.0000 |
| omnigraph_v13_search | bm25 | file Acc@5 | 50 | 0.800 | 0.720 | +0.080 [-0.020, +0.180] | mcnemar_exact | 0.2188 | 1.0000 |
| omnigraph_v13_search | bm25 | module Acc@10 | 50 | 0.780 | 0.620 | +0.160 [+0.060, +0.260] | mcnemar_exact | 0.0078 | 0.2031 |
| omnigraph_v13_search | bm25 | function Acc@10 | 50 | 0.620 | 0.440 | +0.180 [+0.040, +0.320] | mcnemar_exact | 0.0352 | 0.7734 |
| omnigraph_v13_search | dense | file Acc@5 | 50 | 0.800 | 0.780 | +0.020 [-0.080, +0.120] | mcnemar_exact | 1.0000 | 1.0000 |
| omnigraph_v13_search | dense | module Acc@10 | 50 | 0.780 | 0.680 | +0.100 [-0.020, +0.220] | mcnemar_exact | 0.1797 | 1.0000 |
| omnigraph_v13_search | dense | function Acc@10 | 50 | 0.620 | 0.380 | +0.240 [+0.080, +0.400] | mcnemar_exact | 0.0118 | 0.2954 |
| omnigraph_v13_search | codebase_memory | file Acc@5 | 50 | 0.800 | 0.440 | +0.360 [+0.200, +0.520] | mcnemar_exact | 0.0001 | 0.0039 |
| omnigraph_v13_search | codebase_memory | module Acc@10 | 50 | 0.780 | 0.440 | +0.340 [+0.200, +0.480] | mcnemar_exact | 0.0001 | 0.0025 |
| omnigraph_v13_search | codebase_memory | function Acc@10 | 50 | 0.620 | 0.240 | +0.380 [+0.220, +0.540] | mcnemar_exact | 0.0001 | 0.0022 |
| omnigraph_v13_search | graphify | file Acc@5 | 50 | 0.800 | 0.640 | +0.160 [+0.040, +0.300] | mcnemar_exact | 0.0386 | 0.8101 |
| omnigraph_v13_search | graphify | module Acc@10 | 50 | 0.780 | 0.580 | +0.200 [+0.080, +0.340] | mcnemar_exact | 0.0063 | 0.1777 |
| omnigraph_v13_search | graphify | function Acc@10 | 50 | 0.620 | 0.180 | +0.440 [+0.300, +0.580] | mcnemar_exact | 0.0000 | 0.0000 |
| omnigraph_v13_brief | bm25 | file Acc@5 | 50 | 0.800 | 0.720 | +0.080 [-0.020, +0.180] | mcnemar_exact | 0.2188 | 1.0000 |
| omnigraph_v13_brief | bm25 | module Acc@10 | 50 | 0.760 | 0.620 | +0.140 [+0.040, +0.260] | mcnemar_exact | 0.0391 | 0.8101 |
| omnigraph_v13_brief | bm25 | function Acc@10 | 50 | 0.580 | 0.440 | +0.140 [+0.000, +0.300] | mcnemar_exact | 0.1185 | 1.0000 |
| omnigraph_v13_brief | dense | file Acc@5 | 50 | 0.800 | 0.780 | +0.020 [-0.080, +0.120] | mcnemar_exact | 1.0000 | 1.0000 |
| omnigraph_v13_brief | dense | module Acc@10 | 50 | 0.760 | 0.680 | +0.080 [-0.040, +0.200] | mcnemar_exact | 0.3438 | 1.0000 |
| omnigraph_v13_brief | dense | function Acc@10 | 50 | 0.580 | 0.380 | +0.200 [+0.040, +0.360] | mcnemar_exact | 0.0414 | 0.8101 |
| omnigraph_v13_brief | codebase_memory | file Acc@5 | 50 | 0.800 | 0.440 | +0.360 [+0.200, +0.520] | mcnemar_exact | 0.0001 | 0.0039 |
| omnigraph_v13_brief | codebase_memory | module Acc@10 | 50 | 0.760 | 0.440 | +0.320 [+0.180, +0.460] | mcnemar_exact | 0.0004 | 0.0117 |
| omnigraph_v13_brief | codebase_memory | function Acc@10 | 50 | 0.580 | 0.240 | +0.340 [+0.180, +0.500] | mcnemar_exact | 0.0002 | 0.0066 |
| omnigraph_v13_brief | graphify | file Acc@5 | 50 | 0.800 | 0.640 | +0.160 [+0.040, +0.300] | mcnemar_exact | 0.0386 | 0.8101 |
| omnigraph_v13_brief | graphify | module Acc@10 | 50 | 0.760 | 0.580 | +0.180 [+0.040, +0.320] | mcnemar_exact | 0.0225 | 0.5166 |
| omnigraph_v13_brief | graphify | function Acc@10 | 50 | 0.580 | 0.180 | +0.400 [+0.260, +0.540] | mcnemar_exact | 0.0000 | 0.0001 |

## Secondary and post-hoc tests-dropped reference

| treatment | baseline | metric | n | treat | base | diff [95% CI] | test | p | p_holm |
|---|---|---|---|---|---|---|---|---|---|
| omnigraph_v12_search | bm25 | file Acc@1 | 50 | 0.340 | 0.380 | -0.040 [-0.200, +0.120] | mcnemar_exact | 0.8036 | secondary |
| omnigraph_v12_search | bm25 | file Acc@3 | 50 | 0.580 | 0.720 | -0.140 [-0.260, -0.020] | mcnemar_exact | 0.0654 | secondary |
| omnigraph_v12_search | bm25 | function Acc@5 | 50 | 0.260 | 0.320 | -0.060 [-0.180, +0.060] | mcnemar_exact | 0.5078 | secondary |
| omnigraph_v12_search | bm25 | function Recall@10 | 50 | 0.303 | 0.453 | -0.150 [-0.270, -0.040] | wilcoxon | 0.0215 | secondary |
| omnigraph_v12_search | bm25 | function MRR | 50 | 0.210 | 0.256 | -0.046 [-0.147, +0.056] | wilcoxon | 0.1238 | secondary |
| omnigraph_v12_search | dense | file Acc@1 | 50 | 0.340 | 0.380 | -0.040 [-0.200, +0.120] | mcnemar_exact | 0.8145 | secondary |
| omnigraph_v12_search | dense | file Acc@3 | 50 | 0.580 | 0.680 | -0.100 [-0.240, +0.020] | mcnemar_exact | 0.2266 | secondary |
| omnigraph_v12_search | dense | function Acc@5 | 50 | 0.260 | 0.260 | +0.000 [-0.140, +0.140] | mcnemar_exact | 1.0000 | secondary |
| omnigraph_v12_search | dense | function Recall@10 | 50 | 0.303 | 0.403 | -0.100 [-0.260, +0.060] | wilcoxon | 0.2253 | secondary |
| omnigraph_v12_search | dense | function MRR | 50 | 0.210 | 0.174 | +0.036 [-0.068, +0.147] | wilcoxon | 0.9478 | secondary |
| omnigraph_v12_search | codebase_memory | file Acc@1 | 50 | 0.340 | 0.220 | +0.120 [-0.040, +0.280] | mcnemar_exact | 0.2101 | secondary |
| omnigraph_v12_search | codebase_memory | file Acc@3 | 50 | 0.580 | 0.360 | +0.220 [+0.080, +0.360] | mcnemar_exact | 0.0074 | secondary |
| omnigraph_v12_search | codebase_memory | function Acc@5 | 50 | 0.260 | 0.200 | +0.060 [-0.040, +0.160] | mcnemar_exact | 0.4531 | secondary |
| omnigraph_v12_search | codebase_memory | function Recall@10 | 50 | 0.303 | 0.250 | +0.053 [-0.060, +0.173] | wilcoxon | 0.5078 | secondary |
| omnigraph_v12_search | codebase_memory | function MRR | 50 | 0.210 | 0.174 | +0.036 [-0.047, +0.130] | wilcoxon | 0.5728 | secondary |
| omnigraph_v12_search | graphify | file Acc@1 | 50 | 0.340 | 0.420 | -0.080 [-0.260, +0.100] | mcnemar_exact | 0.5034 | secondary |
| omnigraph_v12_search | graphify | file Acc@3 | 50 | 0.580 | 0.540 | +0.040 [-0.080, +0.160] | mcnemar_exact | 0.7539 | secondary |
| omnigraph_v12_search | graphify | function Acc@5 | 50 | 0.260 | 0.160 | +0.100 [-0.020, +0.220] | mcnemar_exact | 0.1797 | secondary |
| omnigraph_v12_search | graphify | function Recall@10 | 50 | 0.303 | 0.190 | +0.113 [-0.020, +0.240] | wilcoxon | 0.1460 | secondary |
| omnigraph_v12_search | graphify | function MRR | 50 | 0.210 | 0.143 | +0.067 [-0.028, +0.165] | wilcoxon | 0.1465 | secondary |
| omnigraph_v12_search | bm25 (tests-dropped) | file Acc@5 | 50 | 0.640 | 0.760 | -0.120 [-0.240, +0.000] | mcnemar_exact | 0.1094 | post-hoc |
| omnigraph_v12_search | bm25 (tests-dropped) | module Acc@10 | 50 | 0.580 | 0.700 | -0.120 [-0.240, -0.020] | mcnemar_exact | 0.0703 | post-hoc |
| omnigraph_v12_search | bm25 (tests-dropped) | function Acc@10 | 50 | 0.280 | 0.580 | -0.300 [-0.440, -0.160] | mcnemar_exact | 0.0003 | post-hoc |
| omnigraph_v12_search | bm25 (tests-dropped) | file Acc@1 | 50 | 0.340 | 0.520 | -0.180 [-0.340, -0.020] | mcnemar_exact | 0.0636 | post-hoc |
| omnigraph_v12_search | bm25 (tests-dropped) | file Acc@3 | 50 | 0.580 | 0.720 | -0.140 [-0.260, -0.020] | mcnemar_exact | 0.0654 | post-hoc |
| omnigraph_v12_search | bm25 (tests-dropped) | function Acc@5 | 50 | 0.260 | 0.420 | -0.160 [-0.300, -0.020] | mcnemar_exact | 0.0574 | post-hoc |
| omnigraph_v12_search | bm25 (tests-dropped) | function Recall@10 | 50 | 0.303 | 0.593 | -0.290 [-0.430, -0.150] | wilcoxon | 0.0003 | post-hoc |
| omnigraph_v12_search | bm25 (tests-dropped) | function MRR | 50 | 0.210 | 0.333 | -0.123 [-0.225, -0.017] | wilcoxon | 0.0103 | post-hoc |
| omnigraph_v12_search | dense (tests-dropped) | file Acc@5 | 50 | 0.640 | 0.820 | -0.180 [-0.300, -0.060] | mcnemar_exact | 0.0117 | post-hoc |
| omnigraph_v12_search | dense (tests-dropped) | module Acc@10 | 50 | 0.580 | 0.680 | -0.100 [-0.240, +0.020] | mcnemar_exact | 0.2266 | post-hoc |
| omnigraph_v12_search | dense (tests-dropped) | function Acc@10 | 50 | 0.280 | 0.480 | -0.200 [-0.360, -0.020] | mcnemar_exact | 0.0414 | post-hoc |
| omnigraph_v12_search | dense (tests-dropped) | file Acc@1 | 50 | 0.340 | 0.520 | -0.180 [-0.340, -0.020] | mcnemar_exact | 0.0636 | post-hoc |
| omnigraph_v12_search | dense (tests-dropped) | file Acc@3 | 50 | 0.580 | 0.740 | -0.160 [-0.300, -0.040] | mcnemar_exact | 0.0386 | post-hoc |
| omnigraph_v12_search | dense (tests-dropped) | function Acc@5 | 50 | 0.260 | 0.340 | -0.080 [-0.240, +0.080] | mcnemar_exact | 0.4545 | post-hoc |
| omnigraph_v12_search | dense (tests-dropped) | function Recall@10 | 50 | 0.303 | 0.490 | -0.187 [-0.347, -0.020] | wilcoxon | 0.0371 | post-hoc |
| omnigraph_v12_search | dense (tests-dropped) | function MRR | 50 | 0.210 | 0.202 | +0.008 [-0.097, +0.120] | wilcoxon | 0.7080 | post-hoc |
| omnigraph_v12_search | codebase_memory (tests-dropped) | file Acc@5 | 50 | 0.640 | 0.520 | +0.120 [+0.000, +0.260] | mcnemar_exact | 0.1460 | post-hoc |
| omnigraph_v12_search | codebase_memory (tests-dropped) | module Acc@10 | 50 | 0.580 | 0.460 | +0.120 [-0.020, +0.260] | mcnemar_exact | 0.1796 | post-hoc |
| omnigraph_v12_search | codebase_memory (tests-dropped) | function Acc@10 | 50 | 0.280 | 0.320 | -0.040 [-0.160, +0.080] | mcnemar_exact | 0.7539 | post-hoc |
| omnigraph_v12_search | codebase_memory (tests-dropped) | file Acc@1 | 50 | 0.340 | 0.260 | +0.080 [-0.060, +0.220] | mcnemar_exact | 0.4240 | post-hoc |
| omnigraph_v12_search | codebase_memory (tests-dropped) | file Acc@3 | 50 | 0.580 | 0.460 | +0.120 [+0.000, +0.260] | mcnemar_exact | 0.1460 | post-hoc |
| omnigraph_v12_search | codebase_memory (tests-dropped) | function Acc@5 | 50 | 0.260 | 0.220 | +0.040 [-0.060, +0.160] | mcnemar_exact | 0.7266 | post-hoc |
| omnigraph_v12_search | codebase_memory (tests-dropped) | function Recall@10 | 50 | 0.303 | 0.320 | -0.017 [-0.130, +0.100] | wilcoxon | 0.8633 | post-hoc |
| omnigraph_v12_search | codebase_memory (tests-dropped) | function MRR | 50 | 0.210 | 0.199 | +0.011 [-0.075, +0.105] | wilcoxon | 0.9811 | post-hoc |
| omnigraph_v12_search | graphify (tests-dropped) | file Acc@5 | 50 | 0.640 | 0.640 | +0.000 [-0.120, +0.120] | mcnemar_exact | 1.0000 | post-hoc |
| omnigraph_v12_search | graphify (tests-dropped) | module Acc@10 | 50 | 0.580 | 0.580 | +0.000 [-0.120, +0.120] | mcnemar_exact | 1.0000 | post-hoc |
| omnigraph_v12_search | graphify (tests-dropped) | function Acc@10 | 50 | 0.280 | 0.180 | +0.100 [-0.020, +0.220] | mcnemar_exact | 0.2266 | post-hoc |
| omnigraph_v12_search | graphify (tests-dropped) | file Acc@1 | 50 | 0.340 | 0.420 | -0.080 [-0.260, +0.100] | mcnemar_exact | 0.5034 | post-hoc |
| omnigraph_v12_search | graphify (tests-dropped) | file Acc@3 | 50 | 0.580 | 0.560 | +0.020 [-0.100, +0.140] | mcnemar_exact | 1.0000 | post-hoc |
| omnigraph_v12_search | graphify (tests-dropped) | function Acc@5 | 50 | 0.260 | 0.160 | +0.100 [-0.020, +0.220] | mcnemar_exact | 0.1797 | post-hoc |
| omnigraph_v12_search | graphify (tests-dropped) | function Recall@10 | 50 | 0.303 | 0.190 | +0.113 [-0.020, +0.240] | wilcoxon | 0.1460 | post-hoc |
| omnigraph_v12_search | graphify (tests-dropped) | function MRR | 50 | 0.210 | 0.143 | +0.067 [-0.028, +0.165] | wilcoxon | 0.1522 | post-hoc |
| omnigraph_v13_search | bm25 | file Acc@1 | 50 | 0.540 | 0.380 | +0.160 [-0.020, +0.320] | mcnemar_exact | 0.1153 | secondary |
| omnigraph_v13_search | bm25 | file Acc@3 | 50 | 0.780 | 0.720 | +0.060 [-0.040, +0.160] | mcnemar_exact | 0.4531 | secondary |
| omnigraph_v13_search | bm25 | function Acc@5 | 50 | 0.480 | 0.320 | +0.160 [+0.040, +0.280] | mcnemar_exact | 0.0386 | secondary |
| omnigraph_v13_search | bm25 | function Recall@10 | 50 | 0.633 | 0.453 | +0.180 [+0.040, +0.320] | wilcoxon | 0.0201 | secondary |
| omnigraph_v13_search | bm25 | function MRR | 50 | 0.373 | 0.256 | +0.117 [+0.012, +0.224] | wilcoxon | 0.0331 | secondary |
| omnigraph_v13_search | dense | file Acc@1 | 50 | 0.540 | 0.380 | +0.160 [+0.000, +0.320] | mcnemar_exact | 0.1153 | secondary |
| omnigraph_v13_search | dense | file Acc@3 | 50 | 0.780 | 0.680 | +0.100 [-0.020, +0.220] | mcnemar_exact | 0.1797 | secondary |
| omnigraph_v13_search | dense | function Acc@5 | 50 | 0.480 | 0.260 | +0.220 [+0.080, +0.360] | mcnemar_exact | 0.0127 | secondary |
| omnigraph_v13_search | dense | function Recall@10 | 50 | 0.633 | 0.403 | +0.230 [+0.070, +0.390] | wilcoxon | 0.0110 | secondary |
| omnigraph_v13_search | dense | function MRR | 50 | 0.373 | 0.174 | +0.199 [+0.079, +0.322] | wilcoxon | 0.0033 | secondary |
| omnigraph_v13_search | codebase_memory | file Acc@1 | 50 | 0.540 | 0.220 | +0.320 [+0.140, +0.500] | mcnemar_exact | 0.0025 | secondary |
| omnigraph_v13_search | codebase_memory | file Acc@3 | 50 | 0.780 | 0.360 | +0.420 [+0.280, +0.560] | mcnemar_exact | 0.0000 | secondary |
| omnigraph_v13_search | codebase_memory | function Acc@5 | 50 | 0.480 | 0.200 | +0.280 [+0.140, +0.420] | mcnemar_exact | 0.0005 | secondary |
| omnigraph_v13_search | codebase_memory | function Recall@10 | 50 | 0.633 | 0.250 | +0.383 [+0.240, +0.530] | wilcoxon | 0.0000 | secondary |
| omnigraph_v13_search | codebase_memory | function MRR | 50 | 0.373 | 0.174 | +0.199 [+0.096, +0.309] | wilcoxon | 0.0005 | secondary |
| omnigraph_v13_search | graphify | file Acc@1 | 50 | 0.540 | 0.420 | +0.120 [-0.060, +0.300] | mcnemar_exact | 0.2863 | secondary |
| omnigraph_v13_search | graphify | file Acc@3 | 50 | 0.780 | 0.540 | +0.240 [+0.080, +0.400] | mcnemar_exact | 0.0075 | secondary |
| omnigraph_v13_search | graphify | function Acc@5 | 50 | 0.480 | 0.160 | +0.320 [+0.180, +0.460] | mcnemar_exact | 0.0001 | secondary |
| omnigraph_v13_search | graphify | function Recall@10 | 50 | 0.633 | 0.190 | +0.443 [+0.307, +0.580] | wilcoxon | 0.0000 | secondary |
| omnigraph_v13_search | graphify | function MRR | 50 | 0.373 | 0.143 | +0.230 [+0.104, +0.354] | wilcoxon | 0.0003 | secondary |
| omnigraph_v13_search | bm25 (tests-dropped) | file Acc@5 | 50 | 0.800 | 0.760 | +0.040 [-0.060, +0.140] | mcnemar_exact | 0.6875 | post-hoc |
| omnigraph_v13_search | bm25 (tests-dropped) | module Acc@10 | 50 | 0.780 | 0.700 | +0.080 [-0.020, +0.200] | mcnemar_exact | 0.2891 | post-hoc |
| omnigraph_v13_search | bm25 (tests-dropped) | function Acc@10 | 50 | 0.620 | 0.580 | +0.040 [-0.100, +0.180] | mcnemar_exact | 0.7744 | post-hoc |
| omnigraph_v13_search | bm25 (tests-dropped) | file Acc@1 | 50 | 0.540 | 0.520 | +0.020 [-0.140, +0.180] | mcnemar_exact | 1.0000 | post-hoc |
| omnigraph_v13_search | bm25 (tests-dropped) | file Acc@3 | 50 | 0.780 | 0.720 | +0.060 [-0.040, +0.160] | mcnemar_exact | 0.4531 | post-hoc |
| omnigraph_v13_search | bm25 (tests-dropped) | function Acc@5 | 50 | 0.480 | 0.420 | +0.060 [-0.060, +0.180] | mcnemar_exact | 0.5078 | post-hoc |
| omnigraph_v13_search | bm25 (tests-dropped) | function Recall@10 | 50 | 0.633 | 0.593 | +0.040 [-0.100, +0.180] | wilcoxon | 0.7744 | post-hoc |
| omnigraph_v13_search | bm25 (tests-dropped) | function MRR | 50 | 0.373 | 0.333 | +0.040 [-0.046, +0.130] | wilcoxon | 0.4116 | post-hoc |
| omnigraph_v13_search | dense (tests-dropped) | file Acc@5 | 50 | 0.800 | 0.820 | -0.020 [-0.100, +0.060] | mcnemar_exact | 1.0000 | post-hoc |
| omnigraph_v13_search | dense (tests-dropped) | module Acc@10 | 50 | 0.780 | 0.680 | +0.100 [-0.020, +0.220] | mcnemar_exact | 0.1797 | post-hoc |
| omnigraph_v13_search | dense (tests-dropped) | function Acc@10 | 50 | 0.620 | 0.480 | +0.140 [-0.020, +0.300] | mcnemar_exact | 0.1435 | post-hoc |
| omnigraph_v13_search | dense (tests-dropped) | file Acc@1 | 50 | 0.540 | 0.520 | +0.020 [-0.140, +0.180] | mcnemar_exact | 1.0000 | post-hoc |
| omnigraph_v13_search | dense (tests-dropped) | file Acc@3 | 50 | 0.780 | 0.740 | +0.040 [-0.060, +0.140] | mcnemar_exact | 0.6875 | post-hoc |
| omnigraph_v13_search | dense (tests-dropped) | function Acc@5 | 50 | 0.480 | 0.340 | +0.140 [+0.000, +0.280] | mcnemar_exact | 0.0923 | post-hoc |
| omnigraph_v13_search | dense (tests-dropped) | function Recall@10 | 50 | 0.633 | 0.490 | +0.143 [-0.007, +0.293] | wilcoxon | 0.0672 | post-hoc |
| omnigraph_v13_search | dense (tests-dropped) | function MRR | 50 | 0.373 | 0.202 | +0.171 [+0.057, +0.286] | wilcoxon | 0.0070 | post-hoc |
| omnigraph_v13_search | codebase_memory (tests-dropped) | file Acc@5 | 50 | 0.800 | 0.520 | +0.280 [+0.140, +0.420] | mcnemar_exact | 0.0013 | post-hoc |
| omnigraph_v13_search | codebase_memory (tests-dropped) | module Acc@10 | 50 | 0.780 | 0.460 | +0.320 [+0.180, +0.460] | mcnemar_exact | 0.0001 | post-hoc |
| omnigraph_v13_search | codebase_memory (tests-dropped) | function Acc@10 | 50 | 0.620 | 0.320 | +0.300 [+0.120, +0.460] | mcnemar_exact | 0.0026 | post-hoc |
| omnigraph_v13_search | codebase_memory (tests-dropped) | file Acc@1 | 50 | 0.540 | 0.260 | +0.280 [+0.100, +0.460] | mcnemar_exact | 0.0066 | post-hoc |
| omnigraph_v13_search | codebase_memory (tests-dropped) | file Acc@3 | 50 | 0.780 | 0.460 | +0.320 [+0.180, +0.460] | mcnemar_exact | 0.0001 | post-hoc |
| omnigraph_v13_search | codebase_memory (tests-dropped) | function Acc@5 | 50 | 0.480 | 0.220 | +0.260 [+0.120, +0.400] | mcnemar_exact | 0.0023 | post-hoc |
| omnigraph_v13_search | codebase_memory (tests-dropped) | function Recall@10 | 50 | 0.633 | 0.320 | +0.313 [+0.147, +0.473] | wilcoxon | 0.0007 | post-hoc |
| omnigraph_v13_search | codebase_memory (tests-dropped) | function MRR | 50 | 0.373 | 0.199 | +0.174 [+0.066, +0.286] | wilcoxon | 0.0047 | post-hoc |
| omnigraph_v13_search | graphify (tests-dropped) | file Acc@5 | 50 | 0.800 | 0.640 | +0.160 [+0.040, +0.300] | mcnemar_exact | 0.0386 | post-hoc |
| omnigraph_v13_search | graphify (tests-dropped) | module Acc@10 | 50 | 0.780 | 0.580 | +0.200 [+0.080, +0.340] | mcnemar_exact | 0.0063 | post-hoc |
| omnigraph_v13_search | graphify (tests-dropped) | function Acc@10 | 50 | 0.620 | 0.180 | +0.440 [+0.300, +0.580] | mcnemar_exact | 0.0000 | post-hoc |
| omnigraph_v13_search | graphify (tests-dropped) | file Acc@1 | 50 | 0.540 | 0.420 | +0.120 [-0.060, +0.300] | mcnemar_exact | 0.2863 | post-hoc |
| omnigraph_v13_search | graphify (tests-dropped) | file Acc@3 | 50 | 0.780 | 0.560 | +0.220 [+0.080, +0.380] | mcnemar_exact | 0.0127 | post-hoc |
| omnigraph_v13_search | graphify (tests-dropped) | function Acc@5 | 50 | 0.480 | 0.160 | +0.320 [+0.180, +0.460] | mcnemar_exact | 0.0001 | post-hoc |
| omnigraph_v13_search | graphify (tests-dropped) | function Recall@10 | 50 | 0.633 | 0.190 | +0.443 [+0.307, +0.580] | wilcoxon | 0.0000 | post-hoc |
| omnigraph_v13_search | graphify (tests-dropped) | function MRR | 50 | 0.373 | 0.143 | +0.230 [+0.104, +0.354] | wilcoxon | 0.0003 | post-hoc |
| omnigraph_v13_brief | bm25 | file Acc@1 | 50 | 0.540 | 0.380 | +0.160 [-0.020, +0.320] | mcnemar_exact | 0.1153 | secondary |
| omnigraph_v13_brief | bm25 | file Acc@3 | 50 | 0.780 | 0.720 | +0.060 [-0.040, +0.160] | mcnemar_exact | 0.4531 | secondary |
| omnigraph_v13_brief | bm25 | function Acc@5 | 50 | 0.440 | 0.320 | +0.120 [-0.020, +0.260] | mcnemar_exact | 0.1796 | secondary |
| omnigraph_v13_brief | bm25 | function Recall@10 | 50 | 0.603 | 0.453 | +0.150 [+0.000, +0.300] | wilcoxon | 0.0665 | secondary |
| omnigraph_v13_brief | bm25 | function MRR | 50 | 0.353 | 0.256 | +0.097 [-0.011, +0.207] | wilcoxon | 0.0882 | secondary |
| omnigraph_v13_brief | dense | file Acc@1 | 50 | 0.540 | 0.380 | +0.160 [+0.000, +0.320] | mcnemar_exact | 0.1153 | secondary |
| omnigraph_v13_brief | dense | file Acc@3 | 50 | 0.780 | 0.680 | +0.100 [-0.020, +0.220] | mcnemar_exact | 0.2266 | secondary |
| omnigraph_v13_brief | dense | function Acc@5 | 50 | 0.440 | 0.260 | +0.180 [+0.020, +0.340] | mcnemar_exact | 0.0636 | secondary |
| omnigraph_v13_brief | dense | function Recall@10 | 50 | 0.603 | 0.403 | +0.200 [+0.030, +0.360] | wilcoxon | 0.0340 | secondary |
| omnigraph_v13_brief | dense | function MRR | 50 | 0.353 | 0.174 | +0.180 [+0.056, +0.304] | wilcoxon | 0.0131 | secondary |
| omnigraph_v13_brief | codebase_memory | file Acc@1 | 50 | 0.540 | 0.220 | +0.320 [+0.140, +0.500] | mcnemar_exact | 0.0025 | secondary |
| omnigraph_v13_brief | codebase_memory | file Acc@3 | 50 | 0.780 | 0.360 | +0.420 [+0.260, +0.580] | mcnemar_exact | 0.0000 | secondary |
| omnigraph_v13_brief | codebase_memory | function Acc@5 | 50 | 0.440 | 0.200 | +0.240 [+0.100, +0.380] | mcnemar_exact | 0.0042 | secondary |
| omnigraph_v13_brief | codebase_memory | function Recall@10 | 50 | 0.603 | 0.250 | +0.353 [+0.210, +0.500] | wilcoxon | 0.0001 | secondary |
| omnigraph_v13_brief | codebase_memory | function MRR | 50 | 0.353 | 0.174 | +0.180 [+0.072, +0.293] | wilcoxon | 0.0018 | secondary |
| omnigraph_v13_brief | graphify | file Acc@1 | 50 | 0.540 | 0.420 | +0.120 [-0.060, +0.300] | mcnemar_exact | 0.2863 | secondary |
| omnigraph_v13_brief | graphify | file Acc@3 | 50 | 0.780 | 0.540 | +0.240 [+0.080, +0.400] | mcnemar_exact | 0.0075 | secondary |
| omnigraph_v13_brief | graphify | function Acc@5 | 50 | 0.440 | 0.160 | +0.280 [+0.120, +0.440] | mcnemar_exact | 0.0026 | secondary |
| omnigraph_v13_brief | graphify | function Recall@10 | 50 | 0.603 | 0.190 | +0.413 [+0.283, +0.543] | wilcoxon | 0.0000 | secondary |
| omnigraph_v13_brief | graphify | function MRR | 50 | 0.353 | 0.143 | +0.210 [+0.080, +0.339] | wilcoxon | 0.0011 | secondary |
| omnigraph_v13_brief | bm25 (tests-dropped) | file Acc@5 | 50 | 0.800 | 0.760 | +0.040 [-0.060, +0.140] | mcnemar_exact | 0.6875 | post-hoc |
| omnigraph_v13_brief | bm25 (tests-dropped) | module Acc@10 | 50 | 0.760 | 0.700 | +0.060 [-0.040, +0.160] | mcnemar_exact | 0.4531 | post-hoc |
| omnigraph_v13_brief | bm25 (tests-dropped) | function Acc@10 | 50 | 0.580 | 0.580 | +0.000 [-0.140, +0.140] | mcnemar_exact | 1.0000 | post-hoc |
| omnigraph_v13_brief | bm25 (tests-dropped) | file Acc@1 | 50 | 0.540 | 0.520 | +0.020 [-0.140, +0.180] | mcnemar_exact | 1.0000 | post-hoc |
| omnigraph_v13_brief | bm25 (tests-dropped) | file Acc@3 | 50 | 0.780 | 0.720 | +0.060 [-0.040, +0.160] | mcnemar_exact | 0.4531 | post-hoc |
| omnigraph_v13_brief | bm25 (tests-dropped) | function Acc@5 | 50 | 0.440 | 0.420 | +0.020 [-0.100, +0.140] | mcnemar_exact | 1.0000 | post-hoc |
| omnigraph_v13_brief | bm25 (tests-dropped) | function Recall@10 | 50 | 0.603 | 0.593 | +0.010 [-0.120, +0.150] | wilcoxon | 1.0000 | post-hoc |
| omnigraph_v13_brief | bm25 (tests-dropped) | function MRR | 50 | 0.353 | 0.333 | +0.021 [-0.068, +0.111] | wilcoxon | 0.7456 | post-hoc |
| omnigraph_v13_brief | dense (tests-dropped) | file Acc@5 | 50 | 0.800 | 0.820 | -0.020 [-0.100, +0.060] | mcnemar_exact | 1.0000 | post-hoc |
| omnigraph_v13_brief | dense (tests-dropped) | module Acc@10 | 50 | 0.760 | 0.680 | +0.080 [-0.040, +0.200] | mcnemar_exact | 0.3438 | post-hoc |
| omnigraph_v13_brief | dense (tests-dropped) | function Acc@10 | 50 | 0.580 | 0.480 | +0.100 [-0.060, +0.260] | mcnemar_exact | 0.3323 | post-hoc |
| omnigraph_v13_brief | dense (tests-dropped) | file Acc@1 | 50 | 0.540 | 0.520 | +0.020 [-0.140, +0.180] | mcnemar_exact | 1.0000 | post-hoc |
| omnigraph_v13_brief | dense (tests-dropped) | file Acc@3 | 50 | 0.780 | 0.740 | +0.040 [-0.060, +0.160] | mcnemar_exact | 0.7266 | post-hoc |
| omnigraph_v13_brief | dense (tests-dropped) | function Acc@5 | 50 | 0.440 | 0.340 | +0.100 [-0.060, +0.260] | mcnemar_exact | 0.3323 | post-hoc |
| omnigraph_v13_brief | dense (tests-dropped) | function Recall@10 | 50 | 0.603 | 0.490 | +0.113 [-0.037, +0.267] | wilcoxon | 0.1677 | post-hoc |
| omnigraph_v13_brief | dense (tests-dropped) | function MRR | 50 | 0.353 | 0.202 | +0.151 [+0.033, +0.270] | wilcoxon | 0.0291 | post-hoc |
| omnigraph_v13_brief | codebase_memory (tests-dropped) | file Acc@5 | 50 | 0.800 | 0.520 | +0.280 [+0.140, +0.420] | mcnemar_exact | 0.0013 | post-hoc |
| omnigraph_v13_brief | codebase_memory (tests-dropped) | module Acc@10 | 50 | 0.760 | 0.460 | +0.300 [+0.160, +0.440] | mcnemar_exact | 0.0007 | post-hoc |
| omnigraph_v13_brief | codebase_memory (tests-dropped) | function Acc@10 | 50 | 0.580 | 0.320 | +0.260 [+0.100, +0.420] | mcnemar_exact | 0.0072 | post-hoc |
| omnigraph_v13_brief | codebase_memory (tests-dropped) | file Acc@1 | 50 | 0.540 | 0.260 | +0.280 [+0.100, +0.460] | mcnemar_exact | 0.0066 | post-hoc |
| omnigraph_v13_brief | codebase_memory (tests-dropped) | file Acc@3 | 50 | 0.780 | 0.460 | +0.320 [+0.180, +0.480] | mcnemar_exact | 0.0004 | post-hoc |
| omnigraph_v13_brief | codebase_memory (tests-dropped) | function Acc@5 | 50 | 0.440 | 0.220 | +0.220 [+0.080, +0.360] | mcnemar_exact | 0.0074 | post-hoc |
| omnigraph_v13_brief | codebase_memory (tests-dropped) | function Recall@10 | 50 | 0.603 | 0.320 | +0.283 [+0.123, +0.443] | wilcoxon | 0.0017 | post-hoc |
| omnigraph_v13_brief | codebase_memory (tests-dropped) | function MRR | 50 | 0.353 | 0.199 | +0.154 [+0.044, +0.271] | wilcoxon | 0.0145 | post-hoc |
| omnigraph_v13_brief | graphify (tests-dropped) | file Acc@5 | 50 | 0.800 | 0.640 | +0.160 [+0.040, +0.300] | mcnemar_exact | 0.0386 | post-hoc |
| omnigraph_v13_brief | graphify (tests-dropped) | module Acc@10 | 50 | 0.760 | 0.580 | +0.180 [+0.040, +0.320] | mcnemar_exact | 0.0225 | post-hoc |
| omnigraph_v13_brief | graphify (tests-dropped) | function Acc@10 | 50 | 0.580 | 0.180 | +0.400 [+0.260, +0.540] | mcnemar_exact | 0.0000 | post-hoc |
| omnigraph_v13_brief | graphify (tests-dropped) | file Acc@1 | 50 | 0.540 | 0.420 | +0.120 [-0.060, +0.300] | mcnemar_exact | 0.2863 | post-hoc |
| omnigraph_v13_brief | graphify (tests-dropped) | file Acc@3 | 50 | 0.780 | 0.560 | +0.220 [+0.080, +0.380] | mcnemar_exact | 0.0127 | post-hoc |
| omnigraph_v13_brief | graphify (tests-dropped) | function Acc@5 | 50 | 0.440 | 0.160 | +0.280 [+0.120, +0.440] | mcnemar_exact | 0.0026 | post-hoc |
| omnigraph_v13_brief | graphify (tests-dropped) | function Recall@10 | 50 | 0.603 | 0.190 | +0.413 [+0.283, +0.543] | wilcoxon | 0.0000 | post-hoc |
| omnigraph_v13_brief | graphify (tests-dropped) | function MRR | 50 | 0.353 | 0.143 | +0.210 [+0.080, +0.339] | wilcoxon | 0.0011 | post-hoc |
