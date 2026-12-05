## Scoreboard

| driver | n | file Acc@1 | file Acc@3 | file Acc@5 | modu Acc@10 | func Acc@5 | func Acc@10 | func Recall@10 | func MRR |
|---|---|---|---|---|---|---|---|---|---|
| bm25 | 224 | 0.393 | 0.571 | 0.634 | 0.500 | 0.290 | 0.353 | 0.374 | 0.243 |
| dense | 224 | 0.362 | 0.616 | 0.683 | 0.554 | 0.308 | 0.371 | 0.394 | 0.200 |
| codebase_memory | 224 | 0.183 | 0.344 | 0.420 | 0.379 | 0.156 | 0.188 | 0.204 | 0.120 |
| graphify | 224 | 0.179 | 0.411 | 0.549 | 0.424 | 0.125 | 0.156 | 0.173 | 0.078 |
| omnigraph_brief | 224 | 0.442 | 0.625 | 0.728 | 0.688 | 0.254 | 0.469 | 0.487 | 0.252 |
| omnigraph_search | 224 | 0.442 | 0.661 | 0.781 | 0.692 | 0.312 | 0.455 | 0.484 | 0.273 |
| bm25 (tests-dropped) | 224 | 0.442 | 0.638 | 0.710 | 0.554 | 0.326 | 0.415 | 0.432 | 0.274 |
| dense (tests-dropped) | 224 | 0.433 | 0.692 | 0.772 | 0.576 | 0.330 | 0.406 | 0.433 | 0.222 |
| codebase_memory (tests-dropped) | 224 | 0.263 | 0.446 | 0.504 | 0.411 | 0.183 | 0.219 | 0.239 | 0.150 |
| graphify (tests-dropped) | 224 | 0.201 | 0.446 | 0.580 | 0.433 | 0.134 | 0.156 | 0.175 | 0.088 |

## Primary family (Holm across these rows)

| treatment | baseline | metric | n | treat | base | diff [95% CI] | test | p | p_holm |
|---|---|---|---|---|---|---|---|---|---|
| omnigraph_brief | bm25 | file Acc@5 | 224 | 0.728 | 0.634 | +0.094 [+0.027, +0.161] | mcnemar_exact | 0.0099 | 0.0296 |
| omnigraph_brief | bm25 | module Acc@10 | 224 | 0.688 | 0.500 | +0.188 [+0.125, +0.254] | mcnemar_exact | 0.0000 | 0.0000 |
| omnigraph_brief | bm25 | function Acc@10 | 224 | 0.469 | 0.353 | +0.116 [+0.049, +0.183] | mcnemar_exact | 0.0013 | 0.0091 |
| omnigraph_brief | dense | file Acc@5 | 224 | 0.728 | 0.683 | +0.045 [-0.022, +0.107] | mcnemar_exact | 0.2288 | 0.2288 |
| omnigraph_brief | dense | module Acc@10 | 224 | 0.688 | 0.554 | +0.134 [+0.071, +0.196] | mcnemar_exact | 0.0000 | 0.0003 |
| omnigraph_brief | dense | function Acc@10 | 224 | 0.469 | 0.371 | +0.098 [+0.031, +0.165] | mcnemar_exact | 0.0062 | 0.0274 |
| omnigraph_brief | codebase_memory | file Acc@5 | 224 | 0.728 | 0.420 | +0.308 [+0.237, +0.379] | mcnemar_exact | 0.0000 | 0.0000 |
| omnigraph_brief | codebase_memory | module Acc@10 | 224 | 0.688 | 0.379 | +0.308 [+0.241, +0.375] | mcnemar_exact | 0.0000 | 0.0000 |
| omnigraph_brief | codebase_memory | function Acc@10 | 224 | 0.469 | 0.188 | +0.281 [+0.214, +0.348] | mcnemar_exact | 0.0000 | 0.0000 |
| omnigraph_brief | graphify | file Acc@5 | 224 | 0.728 | 0.549 | +0.179 [+0.107, +0.250] | mcnemar_exact | 0.0000 | 0.0000 |
| omnigraph_brief | graphify | module Acc@10 | 224 | 0.688 | 0.424 | +0.263 [+0.188, +0.339] | mcnemar_exact | 0.0000 | 0.0000 |
| omnigraph_brief | graphify | function Acc@10 | 224 | 0.469 | 0.156 | +0.312 [+0.246, +0.379] | mcnemar_exact | 0.0000 | 0.0000 |
| omnigraph_search | bm25 | file Acc@5 | 224 | 0.781 | 0.634 | +0.147 [+0.085, +0.210] | mcnemar_exact | 0.0000 | 0.0002 |
| omnigraph_search | bm25 | module Acc@10 | 224 | 0.692 | 0.500 | +0.192 [+0.125, +0.259] | mcnemar_exact | 0.0000 | 0.0000 |
| omnigraph_search | bm25 | function Acc@10 | 224 | 0.455 | 0.353 | +0.103 [+0.036, +0.170] | mcnemar_exact | 0.0052 | 0.0274 |
| omnigraph_search | dense | file Acc@5 | 224 | 0.781 | 0.683 | +0.098 [+0.036, +0.161] | mcnemar_exact | 0.0046 | 0.0274 |
| omnigraph_search | dense | module Acc@10 | 224 | 0.692 | 0.554 | +0.138 [+0.076, +0.201] | mcnemar_exact | 0.0000 | 0.0002 |
| omnigraph_search | dense | function Acc@10 | 224 | 0.455 | 0.371 | +0.085 [+0.022, +0.152] | mcnemar_exact | 0.0145 | 0.0296 |
| omnigraph_search | codebase_memory | file Acc@5 | 224 | 0.781 | 0.420 | +0.362 [+0.295, +0.429] | mcnemar_exact | 0.0000 | 0.0000 |
| omnigraph_search | codebase_memory | module Acc@10 | 224 | 0.692 | 0.379 | +0.312 [+0.246, +0.384] | mcnemar_exact | 0.0000 | 0.0000 |
| omnigraph_search | codebase_memory | function Acc@10 | 224 | 0.455 | 0.188 | +0.268 [+0.201, +0.335] | mcnemar_exact | 0.0000 | 0.0000 |
| omnigraph_search | graphify | file Acc@5 | 224 | 0.781 | 0.549 | +0.232 [+0.161, +0.304] | mcnemar_exact | 0.0000 | 0.0000 |
| omnigraph_search | graphify | module Acc@10 | 224 | 0.692 | 0.424 | +0.268 [+0.196, +0.339] | mcnemar_exact | 0.0000 | 0.0000 |
| omnigraph_search | graphify | function Acc@10 | 224 | 0.455 | 0.156 | +0.299 [+0.232, +0.366] | mcnemar_exact | 0.0000 | 0.0000 |

## Secondary and post-hoc tests-dropped reference

| treatment | baseline | metric | n | treat | base | diff [95% CI] | test | p | p_holm |
|---|---|---|---|---|---|---|---|---|---|
| omnigraph_brief | bm25 | file Acc@1 | 224 | 0.442 | 0.393 | +0.049 [-0.031, +0.129] | mcnemar_exact | 0.2664 | secondary |
| omnigraph_brief | bm25 | file Acc@3 | 224 | 0.625 | 0.571 | +0.054 [-0.018, +0.125] | mcnemar_exact | 0.1945 | secondary |
| omnigraph_brief | bm25 | function Acc@5 | 224 | 0.254 | 0.290 | -0.036 [-0.103, +0.031] | mcnemar_exact | 0.3581 | secondary |
| omnigraph_brief | bm25 | function Recall@10 | 224 | 0.487 | 0.374 | +0.113 [+0.047, +0.179] | wilcoxon | 0.0008 | secondary |
| omnigraph_brief | bm25 | function MRR | 224 | 0.252 | 0.243 | +0.009 [-0.043, +0.063] | wilcoxon | 0.6944 | secondary |
| omnigraph_brief | dense | file Acc@1 | 224 | 0.442 | 0.362 | +0.080 [+0.018, +0.147] | mcnemar_exact | 0.0222 | secondary |
| omnigraph_brief | dense | file Acc@3 | 224 | 0.625 | 0.616 | +0.009 [-0.058, +0.076] | mcnemar_exact | 0.8974 | secondary |
| omnigraph_brief | dense | function Acc@5 | 224 | 0.254 | 0.308 | -0.054 [-0.116, +0.009] | mcnemar_exact | 0.1263 | secondary |
| omnigraph_brief | dense | function Recall@10 | 224 | 0.487 | 0.394 | +0.093 [+0.028, +0.161] | wilcoxon | 0.0064 | secondary |
| omnigraph_brief | dense | function MRR | 224 | 0.252 | 0.200 | +0.052 [+0.006, +0.101] | wilcoxon | 0.0733 | secondary |
| omnigraph_brief | codebase_memory | file Acc@1 | 224 | 0.442 | 0.183 | +0.259 [+0.192, +0.326] | mcnemar_exact | 0.0000 | secondary |
| omnigraph_brief | codebase_memory | file Acc@3 | 224 | 0.625 | 0.344 | +0.281 [+0.210, +0.353] | mcnemar_exact | 0.0000 | secondary |
| omnigraph_brief | codebase_memory | function Acc@5 | 224 | 0.254 | 0.156 | +0.098 [+0.031, +0.161] | mcnemar_exact | 0.0046 | secondary |
| omnigraph_brief | codebase_memory | function Recall@10 | 224 | 0.487 | 0.204 | +0.283 [+0.218, +0.349] | wilcoxon | 0.0000 | secondary |
| omnigraph_brief | codebase_memory | function MRR | 224 | 0.252 | 0.120 | +0.132 [+0.080, +0.183] | wilcoxon | 0.0000 | secondary |
| omnigraph_brief | graphify | file Acc@1 | 224 | 0.442 | 0.179 | +0.263 [+0.188, +0.339] | mcnemar_exact | 0.0000 | secondary |
| omnigraph_brief | graphify | file Acc@3 | 224 | 0.625 | 0.411 | +0.214 [+0.134, +0.295] | mcnemar_exact | 0.0000 | secondary |
| omnigraph_brief | graphify | function Acc@5 | 224 | 0.254 | 0.125 | +0.129 [+0.067, +0.192] | mcnemar_exact | 0.0001 | secondary |
| omnigraph_brief | graphify | function Recall@10 | 224 | 0.487 | 0.173 | +0.315 [+0.249, +0.381] | wilcoxon | 0.0000 | secondary |
| omnigraph_brief | graphify | function MRR | 224 | 0.252 | 0.078 | +0.174 [+0.126, +0.224] | wilcoxon | 0.0000 | secondary |
| omnigraph_brief | bm25 (tests-dropped) | file Acc@5 | 224 | 0.728 | 0.710 | +0.018 [-0.049, +0.085] | mcnemar_exact | 0.6940 | post-hoc |
| omnigraph_brief | bm25 (tests-dropped) | module Acc@10 | 224 | 0.688 | 0.554 | +0.134 [+0.071, +0.196] | mcnemar_exact | 0.0001 | post-hoc |
| omnigraph_brief | bm25 (tests-dropped) | function Acc@10 | 224 | 0.469 | 0.415 | +0.054 [-0.013, +0.121] | mcnemar_exact | 0.1619 | post-hoc |
| omnigraph_brief | bm25 (tests-dropped) | file Acc@1 | 224 | 0.442 | 0.442 | +0.000 [-0.080, +0.076] | mcnemar_exact | 1.0000 | post-hoc |
| omnigraph_brief | bm25 (tests-dropped) | file Acc@3 | 224 | 0.625 | 0.638 | -0.013 [-0.085, +0.058] | mcnemar_exact | 0.8072 | post-hoc |
| omnigraph_brief | bm25 (tests-dropped) | function Acc@5 | 224 | 0.254 | 0.326 | -0.071 [-0.138, -0.004] | mcnemar_exact | 0.0559 | post-hoc |
| omnigraph_brief | bm25 (tests-dropped) | function Recall@10 | 224 | 0.487 | 0.432 | +0.055 [-0.013, +0.121] | wilcoxon | 0.1145 | post-hoc |
| omnigraph_brief | bm25 (tests-dropped) | function MRR | 224 | 0.252 | 0.274 | -0.022 [-0.075, +0.032] | wilcoxon | 0.4360 | post-hoc |
| omnigraph_brief | dense (tests-dropped) | file Acc@5 | 224 | 0.728 | 0.772 | -0.045 [-0.103, +0.013] | mcnemar_exact | 0.1742 | post-hoc |
| omnigraph_brief | dense (tests-dropped) | module Acc@10 | 224 | 0.688 | 0.576 | +0.112 [+0.054, +0.174] | mcnemar_exact | 0.0006 | post-hoc |
| omnigraph_brief | dense (tests-dropped) | function Acc@10 | 224 | 0.469 | 0.406 | +0.062 [-0.004, +0.129] | mcnemar_exact | 0.0925 | post-hoc |
| omnigraph_brief | dense (tests-dropped) | file Acc@1 | 224 | 0.442 | 0.433 | +0.009 [-0.054, +0.071] | mcnemar_exact | 0.8899 | post-hoc |
| omnigraph_brief | dense (tests-dropped) | file Acc@3 | 224 | 0.625 | 0.692 | -0.067 [-0.134, +0.000] | mcnemar_exact | 0.0722 | post-hoc |
| omnigraph_brief | dense (tests-dropped) | function Acc@5 | 224 | 0.254 | 0.330 | -0.076 [-0.138, -0.013] | mcnemar_exact | 0.0241 | post-hoc |
| omnigraph_brief | dense (tests-dropped) | function Recall@10 | 224 | 0.487 | 0.433 | +0.054 [-0.013, +0.124] | wilcoxon | 0.0941 | post-hoc |
| omnigraph_brief | dense (tests-dropped) | function MRR | 224 | 0.252 | 0.222 | +0.030 [-0.019, +0.080] | wilcoxon | 0.3152 | post-hoc |
| omnigraph_brief | codebase_memory (tests-dropped) | file Acc@5 | 224 | 0.728 | 0.504 | +0.223 [+0.152, +0.295] | mcnemar_exact | 0.0000 | post-hoc |
| omnigraph_brief | codebase_memory (tests-dropped) | module Acc@10 | 224 | 0.688 | 0.411 | +0.277 [+0.210, +0.348] | mcnemar_exact | 0.0000 | post-hoc |
| omnigraph_brief | codebase_memory (tests-dropped) | function Acc@10 | 224 | 0.469 | 0.219 | +0.250 [+0.179, +0.321] | mcnemar_exact | 0.0000 | post-hoc |
| omnigraph_brief | codebase_memory (tests-dropped) | file Acc@1 | 224 | 0.442 | 0.263 | +0.179 [+0.116, +0.241] | mcnemar_exact | 0.0000 | post-hoc |
| omnigraph_brief | codebase_memory (tests-dropped) | file Acc@3 | 224 | 0.625 | 0.446 | +0.179 [+0.107, +0.250] | mcnemar_exact | 0.0000 | post-hoc |
| omnigraph_brief | codebase_memory (tests-dropped) | function Acc@5 | 224 | 0.254 | 0.183 | +0.071 [+0.009, +0.134] | mcnemar_exact | 0.0365 | post-hoc |
| omnigraph_brief | codebase_memory (tests-dropped) | function Recall@10 | 224 | 0.487 | 0.239 | +0.249 [+0.180, +0.317] | wilcoxon | 0.0000 | post-hoc |
| omnigraph_brief | codebase_memory (tests-dropped) | function MRR | 224 | 0.252 | 0.150 | +0.102 [+0.051, +0.152] | wilcoxon | 0.0000 | post-hoc |
| omnigraph_brief | graphify (tests-dropped) | file Acc@5 | 224 | 0.728 | 0.580 | +0.147 [+0.076, +0.219] | mcnemar_exact | 0.0001 | post-hoc |
| omnigraph_brief | graphify (tests-dropped) | module Acc@10 | 224 | 0.688 | 0.433 | +0.254 [+0.179, +0.330] | mcnemar_exact | 0.0000 | post-hoc |
| omnigraph_brief | graphify (tests-dropped) | function Acc@10 | 224 | 0.469 | 0.156 | +0.312 [+0.246, +0.379] | mcnemar_exact | 0.0000 | post-hoc |
| omnigraph_brief | graphify (tests-dropped) | file Acc@1 | 224 | 0.442 | 0.201 | +0.241 [+0.165, +0.317] | mcnemar_exact | 0.0000 | post-hoc |
| omnigraph_brief | graphify (tests-dropped) | file Acc@3 | 224 | 0.625 | 0.446 | +0.179 [+0.098, +0.259] | mcnemar_exact | 0.0000 | post-hoc |
| omnigraph_brief | graphify (tests-dropped) | function Acc@5 | 224 | 0.254 | 0.134 | +0.121 [+0.058, +0.183] | mcnemar_exact | 0.0003 | post-hoc |
| omnigraph_brief | graphify (tests-dropped) | function Recall@10 | 224 | 0.487 | 0.175 | +0.312 [+0.246, +0.379] | wilcoxon | 0.0000 | post-hoc |
| omnigraph_brief | graphify (tests-dropped) | function MRR | 224 | 0.252 | 0.088 | +0.165 [+0.115, +0.214] | wilcoxon | 0.0000 | post-hoc |
| omnigraph_search | bm25 | file Acc@1 | 224 | 0.442 | 0.393 | +0.049 [-0.031, +0.129] | mcnemar_exact | 0.2664 | secondary |
| omnigraph_search | bm25 | file Acc@3 | 224 | 0.661 | 0.571 | +0.089 [+0.018, +0.161] | mcnemar_exact | 0.0187 | secondary |
| omnigraph_search | bm25 | function Acc@5 | 224 | 0.312 | 0.290 | +0.022 [-0.045, +0.089] | mcnemar_exact | 0.6029 | secondary |
| omnigraph_search | bm25 | function Recall@10 | 224 | 0.484 | 0.374 | +0.109 [+0.042, +0.176] | wilcoxon | 0.0017 | secondary |
| omnigraph_search | bm25 | function MRR | 224 | 0.273 | 0.243 | +0.030 [-0.021, +0.083] | wilcoxon | 0.1562 | secondary |
| omnigraph_search | dense | file Acc@1 | 224 | 0.442 | 0.362 | +0.080 [+0.018, +0.147] | mcnemar_exact | 0.0222 | secondary |
| omnigraph_search | dense | file Acc@3 | 224 | 0.661 | 0.616 | +0.045 [-0.018, +0.107] | mcnemar_exact | 0.2203 | secondary |
| omnigraph_search | dense | function Acc@5 | 224 | 0.312 | 0.308 | +0.004 [-0.058, +0.067] | mcnemar_exact | 1.0000 | secondary |
| omnigraph_search | dense | function Recall@10 | 224 | 0.484 | 0.394 | +0.089 [+0.028, +0.153] | wilcoxon | 0.0082 | secondary |
| omnigraph_search | dense | function MRR | 224 | 0.273 | 0.200 | +0.073 [+0.028, +0.120] | wilcoxon | 0.0055 | secondary |
| omnigraph_search | codebase_memory | file Acc@1 | 224 | 0.442 | 0.183 | +0.259 [+0.192, +0.326] | mcnemar_exact | 0.0000 | secondary |
| omnigraph_search | codebase_memory | file Acc@3 | 224 | 0.661 | 0.344 | +0.317 [+0.250, +0.384] | mcnemar_exact | 0.0000 | secondary |
| omnigraph_search | codebase_memory | function Acc@5 | 224 | 0.312 | 0.156 | +0.156 [+0.089, +0.219] | mcnemar_exact | 0.0000 | secondary |
| omnigraph_search | codebase_memory | function Recall@10 | 224 | 0.484 | 0.204 | +0.280 [+0.214, +0.344] | wilcoxon | 0.0000 | secondary |
| omnigraph_search | codebase_memory | function MRR | 224 | 0.273 | 0.120 | +0.153 [+0.102, +0.203] | wilcoxon | 0.0000 | secondary |
| omnigraph_search | graphify | file Acc@1 | 224 | 0.442 | 0.179 | +0.263 [+0.188, +0.339] | mcnemar_exact | 0.0000 | secondary |
| omnigraph_search | graphify | file Acc@3 | 224 | 0.661 | 0.411 | +0.250 [+0.170, +0.330] | mcnemar_exact | 0.0000 | secondary |
| omnigraph_search | graphify | function Acc@5 | 224 | 0.312 | 0.125 | +0.188 [+0.125, +0.250] | mcnemar_exact | 0.0000 | secondary |
| omnigraph_search | graphify | function Recall@10 | 224 | 0.484 | 0.173 | +0.311 [+0.245, +0.377] | wilcoxon | 0.0000 | secondary |
| omnigraph_search | graphify | function MRR | 224 | 0.273 | 0.078 | +0.195 [+0.147, +0.243] | wilcoxon | 0.0000 | secondary |
| omnigraph_search | bm25 (tests-dropped) | file Acc@5 | 224 | 0.781 | 0.710 | +0.071 [+0.009, +0.134] | mcnemar_exact | 0.0365 | post-hoc |
| omnigraph_search | bm25 (tests-dropped) | module Acc@10 | 224 | 0.692 | 0.554 | +0.138 [+0.071, +0.201] | mcnemar_exact | 0.0001 | post-hoc |
| omnigraph_search | bm25 (tests-dropped) | function Acc@10 | 224 | 0.455 | 0.415 | +0.040 [-0.027, +0.107] | mcnemar_exact | 0.3135 | post-hoc |
| omnigraph_search | bm25 (tests-dropped) | file Acc@1 | 224 | 0.442 | 0.442 | +0.000 [-0.080, +0.076] | mcnemar_exact | 1.0000 | post-hoc |
| omnigraph_search | bm25 (tests-dropped) | file Acc@3 | 224 | 0.661 | 0.638 | +0.022 [-0.045, +0.094] | mcnemar_exact | 0.6089 | post-hoc |
| omnigraph_search | bm25 (tests-dropped) | function Acc@5 | 224 | 0.312 | 0.326 | -0.013 [-0.080, +0.054] | mcnemar_exact | 0.7982 | post-hoc |
| omnigraph_search | bm25 (tests-dropped) | function Recall@10 | 224 | 0.484 | 0.432 | +0.051 [-0.016, +0.117] | wilcoxon | 0.1482 | post-hoc |
| omnigraph_search | bm25 (tests-dropped) | function MRR | 224 | 0.273 | 0.274 | -0.001 [-0.053, +0.052] | wilcoxon | 0.8541 | post-hoc |
| omnigraph_search | dense (tests-dropped) | file Acc@5 | 224 | 0.781 | 0.772 | +0.009 [-0.049, +0.067] | mcnemar_exact | 0.8804 | post-hoc |
| omnigraph_search | dense (tests-dropped) | module Acc@10 | 224 | 0.692 | 0.576 | +0.116 [+0.054, +0.179] | mcnemar_exact | 0.0004 | post-hoc |
| omnigraph_search | dense (tests-dropped) | function Acc@10 | 224 | 0.455 | 0.406 | +0.049 [-0.013, +0.112] | mcnemar_exact | 0.1770 | post-hoc |
| omnigraph_search | dense (tests-dropped) | file Acc@1 | 224 | 0.442 | 0.433 | +0.009 [-0.054, +0.071] | mcnemar_exact | 0.8899 | post-hoc |
| omnigraph_search | dense (tests-dropped) | file Acc@3 | 224 | 0.661 | 0.692 | -0.031 [-0.094, +0.031] | mcnemar_exact | 0.4101 | post-hoc |
| omnigraph_search | dense (tests-dropped) | function Acc@5 | 224 | 0.312 | 0.330 | -0.018 [-0.080, +0.045] | mcnemar_exact | 0.6718 | post-hoc |
| omnigraph_search | dense (tests-dropped) | function Recall@10 | 224 | 0.484 | 0.433 | +0.051 [-0.012, +0.114] | wilcoxon | 0.1229 | post-hoc |
| omnigraph_search | dense (tests-dropped) | function MRR | 224 | 0.273 | 0.222 | +0.051 [+0.002, +0.100] | wilcoxon | 0.0609 | post-hoc |
| omnigraph_search | codebase_memory (tests-dropped) | file Acc@5 | 224 | 0.781 | 0.504 | +0.277 [+0.210, +0.344] | mcnemar_exact | 0.0000 | post-hoc |
| omnigraph_search | codebase_memory (tests-dropped) | module Acc@10 | 224 | 0.692 | 0.411 | +0.281 [+0.210, +0.353] | mcnemar_exact | 0.0000 | post-hoc |
| omnigraph_search | codebase_memory (tests-dropped) | function Acc@10 | 224 | 0.455 | 0.219 | +0.237 [+0.165, +0.304] | mcnemar_exact | 0.0000 | post-hoc |
| omnigraph_search | codebase_memory (tests-dropped) | file Acc@1 | 224 | 0.442 | 0.263 | +0.179 [+0.116, +0.241] | mcnemar_exact | 0.0000 | post-hoc |
| omnigraph_search | codebase_memory (tests-dropped) | file Acc@3 | 224 | 0.661 | 0.446 | +0.214 [+0.143, +0.281] | mcnemar_exact | 0.0000 | post-hoc |
| omnigraph_search | codebase_memory (tests-dropped) | function Acc@5 | 224 | 0.312 | 0.183 | +0.129 [+0.067, +0.192] | mcnemar_exact | 0.0001 | post-hoc |
| omnigraph_search | codebase_memory (tests-dropped) | function Recall@10 | 224 | 0.484 | 0.239 | +0.245 [+0.176, +0.312] | wilcoxon | 0.0000 | post-hoc |
| omnigraph_search | codebase_memory (tests-dropped) | function MRR | 224 | 0.273 | 0.150 | +0.123 [+0.073, +0.172] | wilcoxon | 0.0000 | post-hoc |
| omnigraph_search | graphify (tests-dropped) | file Acc@5 | 224 | 0.781 | 0.580 | +0.201 [+0.129, +0.272] | mcnemar_exact | 0.0000 | post-hoc |
| omnigraph_search | graphify (tests-dropped) | module Acc@10 | 224 | 0.692 | 0.433 | +0.259 [+0.188, +0.330] | mcnemar_exact | 0.0000 | post-hoc |
| omnigraph_search | graphify (tests-dropped) | function Acc@10 | 224 | 0.455 | 0.156 | +0.299 [+0.232, +0.366] | mcnemar_exact | 0.0000 | post-hoc |
| omnigraph_search | graphify (tests-dropped) | file Acc@1 | 224 | 0.442 | 0.201 | +0.241 [+0.165, +0.317] | mcnemar_exact | 0.0000 | post-hoc |
| omnigraph_search | graphify (tests-dropped) | file Acc@3 | 224 | 0.661 | 0.446 | +0.214 [+0.134, +0.295] | mcnemar_exact | 0.0000 | post-hoc |
| omnigraph_search | graphify (tests-dropped) | function Acc@5 | 224 | 0.312 | 0.134 | +0.179 [+0.116, +0.241] | mcnemar_exact | 0.0000 | post-hoc |
| omnigraph_search | graphify (tests-dropped) | function Recall@10 | 224 | 0.484 | 0.175 | +0.309 [+0.243, +0.375] | wilcoxon | 0.0000 | post-hoc |
| omnigraph_search | graphify (tests-dropped) | function MRR | 224 | 0.273 | 0.088 | +0.185 [+0.137, +0.234] | wilcoxon | 0.0000 | post-hoc |
