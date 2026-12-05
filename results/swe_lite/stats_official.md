## Scoreboard

| driver | n | file Acc@1 | file Acc@3 | file Acc@5 | modu Acc@10 | func Acc@5 | func Acc@10 | func Recall@10 | func MRR |
|---|---|---|---|---|---|---|---|---|---|
| bm25 | 224 | 0.393 | 0.571 | 0.634 | 0.500 | 0.295 | 0.353 | 0.370 | 0.241 |
| dense | 224 | 0.362 | 0.616 | 0.683 | 0.554 | 0.308 | 0.371 | 0.386 | 0.185 |
| codebase_memory | 224 | 0.183 | 0.344 | 0.420 | 0.384 | 0.161 | 0.196 | 0.208 | 0.114 |
| graphify | 224 | 0.179 | 0.411 | 0.549 | 0.433 | 0.129 | 0.165 | 0.176 | 0.075 |
| omnigraph_brief | 224 | 0.442 | 0.625 | 0.728 | 0.692 | 0.268 | 0.473 | 0.493 | 0.254 |
| omnigraph_search | 224 | 0.442 | 0.661 | 0.781 | 0.696 | 0.330 | 0.469 | 0.494 | 0.275 |
| bm25 (tests-dropped) | 224 | 0.442 | 0.638 | 0.710 | 0.554 | 0.330 | 0.415 | 0.430 | 0.271 |
| dense (tests-dropped) | 224 | 0.433 | 0.692 | 0.772 | 0.576 | 0.330 | 0.406 | 0.425 | 0.204 |
| codebase_memory (tests-dropped) | 224 | 0.263 | 0.446 | 0.504 | 0.420 | 0.188 | 0.228 | 0.244 | 0.145 |
| graphify (tests-dropped) | 224 | 0.201 | 0.446 | 0.580 | 0.442 | 0.138 | 0.165 | 0.176 | 0.084 |

## Primary family (Holm across these rows)

| treatment | baseline | metric | n | treat | base | diff [95% CI] | test | p | p_holm |
|---|---|---|---|---|---|---|---|---|---|
| omnigraph_brief | bm25 | file Acc@5 | 224 | 0.728 | 0.634 | +0.094 [+0.027, +0.161] | mcnemar_exact | 0.0099 | 0.0222 |
| omnigraph_brief | bm25 | module Acc@10 | 224 | 0.692 | 0.500 | +0.192 [+0.125, +0.259] | mcnemar_exact | 0.0000 | 0.0000 |
| omnigraph_brief | bm25 | function Acc@10 | 224 | 0.473 | 0.353 | +0.121 [+0.054, +0.188] | mcnemar_exact | 0.0007 | 0.0051 |
| omnigraph_brief | dense | file Acc@5 | 224 | 0.728 | 0.683 | +0.045 [-0.022, +0.112] | mcnemar_exact | 0.2288 | 0.2288 |
| omnigraph_brief | dense | module Acc@10 | 224 | 0.692 | 0.554 | +0.138 [+0.076, +0.201] | mcnemar_exact | 0.0000 | 0.0002 |
| omnigraph_brief | dense | function Acc@10 | 224 | 0.473 | 0.371 | +0.103 [+0.036, +0.170] | mcnemar_exact | 0.0044 | 0.0222 |
| omnigraph_brief | codebase_memory | file Acc@5 | 224 | 0.728 | 0.420 | +0.308 [+0.241, +0.379] | mcnemar_exact | 0.0000 | 0.0000 |
| omnigraph_brief | codebase_memory | module Acc@10 | 224 | 0.692 | 0.384 | +0.308 [+0.241, +0.375] | mcnemar_exact | 0.0000 | 0.0000 |
| omnigraph_brief | codebase_memory | function Acc@10 | 224 | 0.473 | 0.196 | +0.277 [+0.205, +0.344] | mcnemar_exact | 0.0000 | 0.0000 |
| omnigraph_brief | graphify | file Acc@5 | 224 | 0.728 | 0.549 | +0.179 [+0.107, +0.250] | mcnemar_exact | 0.0000 | 0.0000 |
| omnigraph_brief | graphify | module Acc@10 | 224 | 0.692 | 0.433 | +0.259 [+0.183, +0.335] | mcnemar_exact | 0.0000 | 0.0000 |
| omnigraph_brief | graphify | function Acc@10 | 224 | 0.473 | 0.165 | +0.308 [+0.241, +0.375] | mcnemar_exact | 0.0000 | 0.0000 |
| omnigraph_search | bm25 | file Acc@5 | 224 | 0.781 | 0.634 | +0.147 [+0.085, +0.214] | mcnemar_exact | 0.0000 | 0.0002 |
| omnigraph_search | bm25 | module Acc@10 | 224 | 0.696 | 0.500 | +0.196 [+0.129, +0.263] | mcnemar_exact | 0.0000 | 0.0000 |
| omnigraph_search | bm25 | function Acc@10 | 224 | 0.469 | 0.353 | +0.116 [+0.054, +0.179] | mcnemar_exact | 0.0011 | 0.0064 |
| omnigraph_search | dense | file Acc@5 | 224 | 0.781 | 0.683 | +0.098 [+0.031, +0.165] | mcnemar_exact | 0.0046 | 0.0222 |
| omnigraph_search | dense | module Acc@10 | 224 | 0.696 | 0.554 | +0.143 [+0.080, +0.205] | mcnemar_exact | 0.0000 | 0.0001 |
| omnigraph_search | dense | function Acc@10 | 224 | 0.469 | 0.371 | +0.098 [+0.036, +0.161] | mcnemar_exact | 0.0046 | 0.0222 |
| omnigraph_search | codebase_memory | file Acc@5 | 224 | 0.781 | 0.420 | +0.362 [+0.295, +0.429] | mcnemar_exact | 0.0000 | 0.0000 |
| omnigraph_search | codebase_memory | module Acc@10 | 224 | 0.696 | 0.384 | +0.312 [+0.246, +0.379] | mcnemar_exact | 0.0000 | 0.0000 |
| omnigraph_search | codebase_memory | function Acc@10 | 224 | 0.469 | 0.196 | +0.272 [+0.205, +0.339] | mcnemar_exact | 0.0000 | 0.0000 |
| omnigraph_search | graphify | file Acc@5 | 224 | 0.781 | 0.549 | +0.232 [+0.161, +0.304] | mcnemar_exact | 0.0000 | 0.0000 |
| omnigraph_search | graphify | module Acc@10 | 224 | 0.696 | 0.433 | +0.263 [+0.192, +0.335] | mcnemar_exact | 0.0000 | 0.0000 |
| omnigraph_search | graphify | function Acc@10 | 224 | 0.469 | 0.165 | +0.304 [+0.237, +0.371] | mcnemar_exact | 0.0000 | 0.0000 |

## Secondary and post-hoc tests-dropped reference

| treatment | baseline | metric | n | treat | base | diff [95% CI] | test | p | p_holm |
|---|---|---|---|---|---|---|---|---|---|
| omnigraph_brief | bm25 | file Acc@1 | 224 | 0.442 | 0.393 | +0.049 [-0.031, +0.129] | mcnemar_exact | 0.2664 | secondary |
| omnigraph_brief | bm25 | file Acc@3 | 224 | 0.625 | 0.571 | +0.054 [-0.022, +0.125] | mcnemar_exact | 0.1945 | secondary |
| omnigraph_brief | bm25 | function Acc@5 | 224 | 0.268 | 0.295 | -0.027 [-0.094, +0.040] | mcnemar_exact | 0.5118 | secondary |
| omnigraph_brief | bm25 | function Recall@10 | 224 | 0.493 | 0.370 | +0.123 [+0.058, +0.188] | wilcoxon | 0.0004 | secondary |
| omnigraph_brief | bm25 | function MRR | 224 | 0.254 | 0.241 | +0.013 [-0.040, +0.068] | wilcoxon | 0.5619 | secondary |
| omnigraph_brief | dense | file Acc@1 | 224 | 0.442 | 0.362 | +0.080 [+0.018, +0.147] | mcnemar_exact | 0.0222 | secondary |
| omnigraph_brief | dense | file Acc@3 | 224 | 0.625 | 0.616 | +0.009 [-0.058, +0.076] | mcnemar_exact | 0.8974 | secondary |
| omnigraph_brief | dense | function Acc@5 | 224 | 0.268 | 0.308 | -0.040 [-0.107, +0.022] | mcnemar_exact | 0.2717 | secondary |
| omnigraph_brief | dense | function Recall@10 | 224 | 0.493 | 0.386 | +0.106 [+0.038, +0.173] | wilcoxon | 0.0028 | secondary |
| omnigraph_brief | dense | function MRR | 224 | 0.254 | 0.185 | +0.069 [+0.024, +0.114] | wilcoxon | 0.0148 | secondary |
| omnigraph_brief | codebase_memory | file Acc@1 | 224 | 0.442 | 0.183 | +0.259 [+0.192, +0.330] | mcnemar_exact | 0.0000 | secondary |
| omnigraph_brief | codebase_memory | file Acc@3 | 224 | 0.625 | 0.344 | +0.281 [+0.214, +0.353] | mcnemar_exact | 0.0000 | secondary |
| omnigraph_brief | codebase_memory | function Acc@5 | 224 | 0.268 | 0.161 | +0.107 [+0.040, +0.174] | mcnemar_exact | 0.0022 | secondary |
| omnigraph_brief | codebase_memory | function Recall@10 | 224 | 0.493 | 0.208 | +0.284 [+0.216, +0.351] | wilcoxon | 0.0000 | secondary |
| omnigraph_brief | codebase_memory | function MRR | 224 | 0.254 | 0.114 | +0.140 [+0.090, +0.191] | wilcoxon | 0.0000 | secondary |
| omnigraph_brief | graphify | file Acc@1 | 224 | 0.442 | 0.179 | +0.263 [+0.188, +0.339] | mcnemar_exact | 0.0000 | secondary |
| omnigraph_brief | graphify | file Acc@3 | 224 | 0.625 | 0.411 | +0.214 [+0.134, +0.295] | mcnemar_exact | 0.0000 | secondary |
| omnigraph_brief | graphify | function Acc@5 | 224 | 0.268 | 0.129 | +0.138 [+0.076, +0.201] | mcnemar_exact | 0.0000 | secondary |
| omnigraph_brief | graphify | function Recall@10 | 224 | 0.493 | 0.176 | +0.317 [+0.250, +0.385] | wilcoxon | 0.0000 | secondary |
| omnigraph_brief | graphify | function MRR | 224 | 0.254 | 0.075 | +0.179 [+0.130, +0.228] | wilcoxon | 0.0000 | secondary |
| omnigraph_brief | bm25 (tests-dropped) | file Acc@5 | 224 | 0.728 | 0.710 | +0.018 [-0.049, +0.085] | mcnemar_exact | 0.6940 | post-hoc |
| omnigraph_brief | bm25 (tests-dropped) | module Acc@10 | 224 | 0.692 | 0.554 | +0.138 [+0.076, +0.201] | mcnemar_exact | 0.0000 | post-hoc |
| omnigraph_brief | bm25 (tests-dropped) | function Acc@10 | 224 | 0.473 | 0.415 | +0.058 [-0.009, +0.125] | mcnemar_exact | 0.1237 | post-hoc |
| omnigraph_brief | bm25 (tests-dropped) | file Acc@1 | 224 | 0.442 | 0.442 | +0.000 [-0.076, +0.076] | mcnemar_exact | 1.0000 | post-hoc |
| omnigraph_brief | bm25 (tests-dropped) | file Acc@3 | 224 | 0.625 | 0.638 | -0.013 [-0.085, +0.058] | mcnemar_exact | 0.8072 | post-hoc |
| omnigraph_brief | bm25 (tests-dropped) | function Acc@5 | 224 | 0.268 | 0.330 | -0.062 [-0.129, +0.004] | mcnemar_exact | 0.0925 | post-hoc |
| omnigraph_brief | bm25 (tests-dropped) | function Recall@10 | 224 | 0.493 | 0.430 | +0.062 [-0.004, +0.129] | wilcoxon | 0.0833 | post-hoc |
| omnigraph_brief | bm25 (tests-dropped) | function MRR | 224 | 0.254 | 0.271 | -0.017 [-0.072, +0.038] | wilcoxon | 0.6073 | post-hoc |
| omnigraph_brief | dense (tests-dropped) | file Acc@5 | 224 | 0.728 | 0.772 | -0.045 [-0.103, +0.013] | mcnemar_exact | 0.1742 | post-hoc |
| omnigraph_brief | dense (tests-dropped) | module Acc@10 | 224 | 0.692 | 0.576 | +0.116 [+0.054, +0.179] | mcnemar_exact | 0.0004 | post-hoc |
| omnigraph_brief | dense (tests-dropped) | function Acc@10 | 224 | 0.473 | 0.406 | +0.067 [+0.000, +0.134] | mcnemar_exact | 0.0722 | post-hoc |
| omnigraph_brief | dense (tests-dropped) | file Acc@1 | 224 | 0.442 | 0.433 | +0.009 [-0.054, +0.071] | mcnemar_exact | 0.8899 | post-hoc |
| omnigraph_brief | dense (tests-dropped) | file Acc@3 | 224 | 0.625 | 0.692 | -0.067 [-0.134, +0.000] | mcnemar_exact | 0.0722 | post-hoc |
| omnigraph_brief | dense (tests-dropped) | function Acc@5 | 224 | 0.268 | 0.330 | -0.062 [-0.125, +0.000] | mcnemar_exact | 0.0704 | post-hoc |
| omnigraph_brief | dense (tests-dropped) | function Recall@10 | 224 | 0.493 | 0.425 | +0.068 [-0.001, +0.136] | wilcoxon | 0.0493 | post-hoc |
| omnigraph_brief | dense (tests-dropped) | function MRR | 224 | 0.254 | 0.204 | +0.050 [+0.003, +0.097] | wilcoxon | 0.0872 | post-hoc |
| omnigraph_brief | codebase_memory (tests-dropped) | file Acc@5 | 224 | 0.728 | 0.504 | +0.223 [+0.156, +0.295] | mcnemar_exact | 0.0000 | post-hoc |
| omnigraph_brief | codebase_memory (tests-dropped) | module Acc@10 | 224 | 0.692 | 0.420 | +0.272 [+0.205, +0.344] | mcnemar_exact | 0.0000 | post-hoc |
| omnigraph_brief | codebase_memory (tests-dropped) | function Acc@10 | 224 | 0.473 | 0.228 | +0.246 [+0.174, +0.317] | mcnemar_exact | 0.0000 | post-hoc |
| omnigraph_brief | codebase_memory (tests-dropped) | file Acc@1 | 224 | 0.442 | 0.263 | +0.179 [+0.116, +0.246] | mcnemar_exact | 0.0000 | post-hoc |
| omnigraph_brief | codebase_memory (tests-dropped) | file Acc@3 | 224 | 0.625 | 0.446 | +0.179 [+0.112, +0.250] | mcnemar_exact | 0.0000 | post-hoc |
| omnigraph_brief | codebase_memory (tests-dropped) | function Acc@5 | 224 | 0.268 | 0.188 | +0.080 [+0.018, +0.143] | mcnemar_exact | 0.0198 | post-hoc |
| omnigraph_brief | codebase_memory (tests-dropped) | function Recall@10 | 224 | 0.493 | 0.244 | +0.249 [+0.179, +0.319] | wilcoxon | 0.0000 | post-hoc |
| omnigraph_brief | codebase_memory (tests-dropped) | function MRR | 224 | 0.254 | 0.145 | +0.109 [+0.060, +0.160] | wilcoxon | 0.0000 | post-hoc |
| omnigraph_brief | graphify (tests-dropped) | file Acc@5 | 224 | 0.728 | 0.580 | +0.147 [+0.076, +0.219] | mcnemar_exact | 0.0001 | post-hoc |
| omnigraph_brief | graphify (tests-dropped) | module Acc@10 | 224 | 0.692 | 0.442 | +0.250 [+0.174, +0.326] | mcnemar_exact | 0.0000 | post-hoc |
| omnigraph_brief | graphify (tests-dropped) | function Acc@10 | 224 | 0.473 | 0.165 | +0.308 [+0.241, +0.375] | mcnemar_exact | 0.0000 | post-hoc |
| omnigraph_brief | graphify (tests-dropped) | file Acc@1 | 224 | 0.442 | 0.201 | +0.241 [+0.165, +0.317] | mcnemar_exact | 0.0000 | post-hoc |
| omnigraph_brief | graphify (tests-dropped) | file Acc@3 | 224 | 0.625 | 0.446 | +0.179 [+0.098, +0.259] | mcnemar_exact | 0.0000 | post-hoc |
| omnigraph_brief | graphify (tests-dropped) | function Acc@5 | 224 | 0.268 | 0.138 | +0.129 [+0.067, +0.192] | mcnemar_exact | 0.0001 | post-hoc |
| omnigraph_brief | graphify (tests-dropped) | function Recall@10 | 224 | 0.493 | 0.176 | +0.317 [+0.250, +0.385] | wilcoxon | 0.0000 | post-hoc |
| omnigraph_brief | graphify (tests-dropped) | function MRR | 224 | 0.254 | 0.084 | +0.170 [+0.120, +0.220] | wilcoxon | 0.0000 | post-hoc |
| omnigraph_search | bm25 | file Acc@1 | 224 | 0.442 | 0.393 | +0.049 [-0.031, +0.129] | mcnemar_exact | 0.2664 | secondary |
| omnigraph_search | bm25 | file Acc@3 | 224 | 0.661 | 0.571 | +0.089 [+0.018, +0.161] | mcnemar_exact | 0.0187 | secondary |
| omnigraph_search | bm25 | function Acc@5 | 224 | 0.330 | 0.295 | +0.036 [-0.031, +0.103] | mcnemar_exact | 0.3581 | secondary |
| omnigraph_search | bm25 | function Recall@10 | 224 | 0.494 | 0.370 | +0.124 [+0.060, +0.189] | wilcoxon | 0.0005 | secondary |
| omnigraph_search | bm25 | function MRR | 224 | 0.275 | 0.241 | +0.035 [-0.018, +0.088] | wilcoxon | 0.1077 | secondary |
| omnigraph_search | dense | file Acc@1 | 224 | 0.442 | 0.362 | +0.080 [+0.018, +0.147] | mcnemar_exact | 0.0222 | secondary |
| omnigraph_search | dense | file Acc@3 | 224 | 0.661 | 0.616 | +0.045 [-0.018, +0.107] | mcnemar_exact | 0.2203 | secondary |
| omnigraph_search | dense | function Acc@5 | 224 | 0.330 | 0.308 | +0.022 [-0.045, +0.085] | mcnemar_exact | 0.5831 | secondary |
| omnigraph_search | dense | function Recall@10 | 224 | 0.494 | 0.386 | +0.108 [+0.045, +0.172] | wilcoxon | 0.0025 | secondary |
| omnigraph_search | dense | function MRR | 224 | 0.275 | 0.185 | +0.090 [+0.046, +0.134] | wilcoxon | 0.0005 | secondary |
| omnigraph_search | codebase_memory | file Acc@1 | 224 | 0.442 | 0.183 | +0.259 [+0.192, +0.330] | mcnemar_exact | 0.0000 | secondary |
| omnigraph_search | codebase_memory | file Acc@3 | 224 | 0.661 | 0.344 | +0.317 [+0.250, +0.384] | mcnemar_exact | 0.0000 | secondary |
| omnigraph_search | codebase_memory | function Acc@5 | 224 | 0.330 | 0.161 | +0.170 [+0.103, +0.237] | mcnemar_exact | 0.0000 | secondary |
| omnigraph_search | codebase_memory | function Recall@10 | 224 | 0.494 | 0.208 | +0.286 [+0.219, +0.351] | wilcoxon | 0.0000 | secondary |
| omnigraph_search | codebase_memory | function MRR | 224 | 0.275 | 0.114 | +0.161 [+0.112, +0.212] | wilcoxon | 0.0000 | secondary |
| omnigraph_search | graphify | file Acc@1 | 224 | 0.442 | 0.179 | +0.263 [+0.188, +0.339] | mcnemar_exact | 0.0000 | secondary |
| omnigraph_search | graphify | file Acc@3 | 224 | 0.661 | 0.411 | +0.250 [+0.170, +0.330] | mcnemar_exact | 0.0000 | secondary |
| omnigraph_search | graphify | function Acc@5 | 224 | 0.330 | 0.129 | +0.201 [+0.138, +0.263] | mcnemar_exact | 0.0000 | secondary |
| omnigraph_search | graphify | function Recall@10 | 224 | 0.494 | 0.176 | +0.318 [+0.252, +0.385] | wilcoxon | 0.0000 | secondary |
| omnigraph_search | graphify | function MRR | 224 | 0.275 | 0.075 | +0.200 [+0.152, +0.249] | wilcoxon | 0.0000 | secondary |
| omnigraph_search | bm25 (tests-dropped) | file Acc@5 | 224 | 0.781 | 0.710 | +0.071 [+0.009, +0.134] | mcnemar_exact | 0.0365 | post-hoc |
| omnigraph_search | bm25 (tests-dropped) | module Acc@10 | 224 | 0.696 | 0.554 | +0.143 [+0.080, +0.210] | mcnemar_exact | 0.0000 | post-hoc |
| omnigraph_search | bm25 (tests-dropped) | function Acc@10 | 224 | 0.469 | 0.415 | +0.054 [-0.013, +0.121] | mcnemar_exact | 0.1550 | post-hoc |
| omnigraph_search | bm25 (tests-dropped) | file Acc@1 | 224 | 0.442 | 0.442 | +0.000 [-0.076, +0.076] | mcnemar_exact | 1.0000 | post-hoc |
| omnigraph_search | bm25 (tests-dropped) | file Acc@3 | 224 | 0.661 | 0.638 | +0.022 [-0.045, +0.089] | mcnemar_exact | 0.6089 | post-hoc |
| omnigraph_search | bm25 (tests-dropped) | function Acc@5 | 224 | 0.330 | 0.330 | +0.000 [-0.067, +0.067] | mcnemar_exact | 1.0000 | post-hoc |
| omnigraph_search | bm25 (tests-dropped) | function Recall@10 | 224 | 0.494 | 0.430 | +0.064 [-0.001, +0.129] | wilcoxon | 0.0782 | post-hoc |
| omnigraph_search | bm25 (tests-dropped) | function MRR | 224 | 0.275 | 0.271 | +0.004 [-0.050, +0.058] | wilcoxon | 0.6806 | post-hoc |
| omnigraph_search | dense (tests-dropped) | file Acc@5 | 224 | 0.781 | 0.772 | +0.009 [-0.049, +0.067] | mcnemar_exact | 0.8804 | post-hoc |
| omnigraph_search | dense (tests-dropped) | module Acc@10 | 224 | 0.696 | 0.576 | +0.121 [+0.058, +0.183] | mcnemar_exact | 0.0003 | post-hoc |
| omnigraph_search | dense (tests-dropped) | function Acc@10 | 224 | 0.469 | 0.406 | +0.062 [+0.000, +0.125] | mcnemar_exact | 0.0814 | post-hoc |
| omnigraph_search | dense (tests-dropped) | file Acc@1 | 224 | 0.442 | 0.433 | +0.009 [-0.054, +0.071] | mcnemar_exact | 0.8899 | post-hoc |
| omnigraph_search | dense (tests-dropped) | file Acc@3 | 224 | 0.661 | 0.692 | -0.031 [-0.094, +0.031] | mcnemar_exact | 0.4101 | post-hoc |
| omnigraph_search | dense (tests-dropped) | function Acc@5 | 224 | 0.330 | 0.330 | +0.000 [-0.062, +0.062] | mcnemar_exact | 1.0000 | post-hoc |
| omnigraph_search | dense (tests-dropped) | function Recall@10 | 224 | 0.494 | 0.425 | +0.069 [+0.005, +0.135] | wilcoxon | 0.0490 | post-hoc |
| omnigraph_search | dense (tests-dropped) | function MRR | 224 | 0.275 | 0.204 | +0.071 [+0.025, +0.118] | wilcoxon | 0.0072 | post-hoc |
| omnigraph_search | codebase_memory (tests-dropped) | file Acc@5 | 224 | 0.781 | 0.504 | +0.277 [+0.214, +0.344] | mcnemar_exact | 0.0000 | post-hoc |
| omnigraph_search | codebase_memory (tests-dropped) | module Acc@10 | 224 | 0.696 | 0.420 | +0.277 [+0.205, +0.348] | mcnemar_exact | 0.0000 | post-hoc |
| omnigraph_search | codebase_memory (tests-dropped) | function Acc@10 | 224 | 0.469 | 0.228 | +0.241 [+0.170, +0.312] | mcnemar_exact | 0.0000 | post-hoc |
| omnigraph_search | codebase_memory (tests-dropped) | file Acc@1 | 224 | 0.442 | 0.263 | +0.179 [+0.116, +0.246] | mcnemar_exact | 0.0000 | post-hoc |
| omnigraph_search | codebase_memory (tests-dropped) | file Acc@3 | 224 | 0.661 | 0.446 | +0.214 [+0.147, +0.281] | mcnemar_exact | 0.0000 | post-hoc |
| omnigraph_search | codebase_memory (tests-dropped) | function Acc@5 | 224 | 0.330 | 0.188 | +0.143 [+0.080, +0.205] | mcnemar_exact | 0.0000 | post-hoc |
| omnigraph_search | codebase_memory (tests-dropped) | function Recall@10 | 224 | 0.494 | 0.244 | +0.250 [+0.182, +0.319] | wilcoxon | 0.0000 | post-hoc |
| omnigraph_search | codebase_memory (tests-dropped) | function MRR | 224 | 0.275 | 0.145 | +0.130 [+0.081, +0.181] | wilcoxon | 0.0000 | post-hoc |
| omnigraph_search | graphify (tests-dropped) | file Acc@5 | 224 | 0.781 | 0.580 | +0.201 [+0.129, +0.272] | mcnemar_exact | 0.0000 | post-hoc |
| omnigraph_search | graphify (tests-dropped) | module Acc@10 | 224 | 0.696 | 0.442 | +0.254 [+0.179, +0.326] | mcnemar_exact | 0.0000 | post-hoc |
| omnigraph_search | graphify (tests-dropped) | function Acc@10 | 224 | 0.469 | 0.165 | +0.304 [+0.237, +0.371] | mcnemar_exact | 0.0000 | post-hoc |
| omnigraph_search | graphify (tests-dropped) | file Acc@1 | 224 | 0.442 | 0.201 | +0.241 [+0.165, +0.317] | mcnemar_exact | 0.0000 | post-hoc |
| omnigraph_search | graphify (tests-dropped) | file Acc@3 | 224 | 0.661 | 0.446 | +0.214 [+0.134, +0.295] | mcnemar_exact | 0.0000 | post-hoc |
| omnigraph_search | graphify (tests-dropped) | function Acc@5 | 224 | 0.330 | 0.138 | +0.192 [+0.125, +0.254] | mcnemar_exact | 0.0000 | post-hoc |
| omnigraph_search | graphify (tests-dropped) | function Recall@10 | 224 | 0.494 | 0.176 | +0.318 [+0.252, +0.385] | wilcoxon | 0.0000 | post-hoc |
| omnigraph_search | graphify (tests-dropped) | function MRR | 224 | 0.275 | 0.084 | +0.191 [+0.142, +0.241] | wilcoxon | 0.0000 | post-hoc |
