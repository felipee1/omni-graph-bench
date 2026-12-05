## Scoreboard

| driver | n | file Acc@1 | file Acc@3 | file Acc@5 | modu Acc@10 | func Acc@5 | func Acc@10 | func Recall@10 | func MRR |
|---|---|---|---|---|---|---|---|---|---|
| bm25 | 221 | 0.398 | 0.579 | 0.643 | 0.507 | 0.299 | 0.357 | 0.375 | 0.244 |
| dense | 221 | 0.367 | 0.624 | 0.692 | 0.561 | 0.312 | 0.376 | 0.391 | 0.188 |
| codebase_memory | 221 | 0.186 | 0.344 | 0.421 | 0.385 | 0.158 | 0.195 | 0.207 | 0.113 |
| graphify | 221 | 0.181 | 0.416 | 0.557 | 0.439 | 0.131 | 0.167 | 0.178 | 0.076 |
| omnigraph_brief | 221 | 0.448 | 0.629 | 0.729 | 0.692 | 0.267 | 0.471 | 0.490 | 0.256 |
| omnigraph_search | 221 | 0.448 | 0.661 | 0.783 | 0.697 | 0.330 | 0.466 | 0.492 | 0.277 |
| bm25 (tests-dropped) | 221 | 0.448 | 0.647 | 0.719 | 0.557 | 0.335 | 0.416 | 0.431 | 0.274 |
| dense (tests-dropped) | 221 | 0.439 | 0.701 | 0.783 | 0.584 | 0.335 | 0.412 | 0.431 | 0.207 |
| codebase_memory (tests-dropped) | 221 | 0.267 | 0.448 | 0.507 | 0.421 | 0.186 | 0.226 | 0.243 | 0.145 |
| graphify (tests-dropped) | 221 | 0.204 | 0.452 | 0.584 | 0.448 | 0.140 | 0.167 | 0.178 | 0.085 |

## Primary family (Holm across these rows)

| treatment | baseline | metric | n | treat | base | diff [95% CI] | test | p | p_holm |
|---|---|---|---|---|---|---|---|---|---|
| omnigraph_brief | bm25 | file Acc@5 | 221 | 0.729 | 0.643 | +0.086 [+0.018, +0.154] | mcnemar_exact | 0.0183 | 0.0432 |
| omnigraph_brief | bm25 | module Acc@10 | 221 | 0.692 | 0.507 | +0.186 [+0.122, +0.249] | mcnemar_exact | 0.0000 | 0.0000 |
| omnigraph_brief | bm25 | function Acc@10 | 221 | 0.471 | 0.357 | +0.113 [+0.050, +0.181] | mcnemar_exact | 0.0015 | 0.0108 |
| omnigraph_brief | dense | file Acc@5 | 221 | 0.729 | 0.692 | +0.036 [-0.027, +0.104] | mcnemar_exact | 0.3409 | 0.3409 |
| omnigraph_brief | dense | module Acc@10 | 221 | 0.692 | 0.561 | +0.131 [+0.072, +0.195] | mcnemar_exact | 0.0001 | 0.0005 |
| omnigraph_brief | dense | function Acc@10 | 221 | 0.471 | 0.376 | +0.095 [+0.027, +0.163] | mcnemar_exact | 0.0086 | 0.0432 |
| omnigraph_brief | codebase_memory | file Acc@5 | 221 | 0.729 | 0.421 | +0.308 [+0.235, +0.380] | mcnemar_exact | 0.0000 | 0.0000 |
| omnigraph_brief | codebase_memory | module Acc@10 | 221 | 0.692 | 0.385 | +0.308 [+0.240, +0.376] | mcnemar_exact | 0.0000 | 0.0000 |
| omnigraph_brief | codebase_memory | function Acc@10 | 221 | 0.471 | 0.195 | +0.276 [+0.204, +0.348] | mcnemar_exact | 0.0000 | 0.0000 |
| omnigraph_brief | graphify | file Acc@5 | 221 | 0.729 | 0.557 | +0.172 [+0.100, +0.240] | mcnemar_exact | 0.0000 | 0.0001 |
| omnigraph_brief | graphify | module Acc@10 | 221 | 0.692 | 0.439 | +0.253 [+0.176, +0.330] | mcnemar_exact | 0.0000 | 0.0000 |
| omnigraph_brief | graphify | function Acc@10 | 221 | 0.471 | 0.167 | +0.303 [+0.235, +0.371] | mcnemar_exact | 0.0000 | 0.0000 |
| omnigraph_search | bm25 | file Acc@5 | 221 | 0.783 | 0.643 | +0.140 [+0.077, +0.208] | mcnemar_exact | 0.0000 | 0.0004 |
| omnigraph_search | bm25 | module Acc@10 | 221 | 0.697 | 0.507 | +0.190 [+0.122, +0.258] | mcnemar_exact | 0.0000 | 0.0000 |
| omnigraph_search | bm25 | function Acc@10 | 221 | 0.466 | 0.357 | +0.109 [+0.041, +0.172] | mcnemar_exact | 0.0022 | 0.0134 |
| omnigraph_search | dense | file Acc@5 | 221 | 0.783 | 0.692 | +0.090 [+0.027, +0.154] | mcnemar_exact | 0.0091 | 0.0432 |
| omnigraph_search | dense | module Acc@10 | 221 | 0.697 | 0.561 | +0.136 [+0.077, +0.199] | mcnemar_exact | 0.0000 | 0.0004 |
| omnigraph_search | dense | function Acc@10 | 221 | 0.466 | 0.376 | +0.090 [+0.027, +0.154] | mcnemar_exact | 0.0091 | 0.0432 |
| omnigraph_search | codebase_memory | file Acc@5 | 221 | 0.783 | 0.421 | +0.362 [+0.294, +0.430] | mcnemar_exact | 0.0000 | 0.0000 |
| omnigraph_search | codebase_memory | module Acc@10 | 221 | 0.697 | 0.385 | +0.312 [+0.244, +0.380] | mcnemar_exact | 0.0000 | 0.0000 |
| omnigraph_search | codebase_memory | function Acc@10 | 221 | 0.466 | 0.195 | +0.271 [+0.204, +0.339] | mcnemar_exact | 0.0000 | 0.0000 |
| omnigraph_search | graphify | file Acc@5 | 221 | 0.783 | 0.557 | +0.226 [+0.154, +0.299] | mcnemar_exact | 0.0000 | 0.0000 |
| omnigraph_search | graphify | module Acc@10 | 221 | 0.697 | 0.439 | +0.258 [+0.186, +0.330] | mcnemar_exact | 0.0000 | 0.0000 |
| omnigraph_search | graphify | function Acc@10 | 221 | 0.466 | 0.167 | +0.299 [+0.231, +0.367] | mcnemar_exact | 0.0000 | 0.0000 |

## Secondary and post-hoc tests-dropped reference

| treatment | baseline | metric | n | treat | base | diff [95% CI] | test | p | p_holm |
|---|---|---|---|---|---|---|---|---|---|
| omnigraph_brief | bm25 | file Acc@1 | 221 | 0.448 | 0.398 | +0.050 [-0.032, +0.131] | mcnemar_exact | 0.2664 | secondary |
| omnigraph_brief | bm25 | file Acc@3 | 221 | 0.629 | 0.579 | +0.050 [-0.027, +0.122] | mcnemar_exact | 0.2351 | secondary |
| omnigraph_brief | bm25 | function Acc@5 | 221 | 0.267 | 0.299 | -0.032 [-0.100, +0.036] | mcnemar_exact | 0.4270 | secondary |
| omnigraph_brief | bm25 | function Recall@10 | 221 | 0.490 | 0.375 | +0.115 [+0.050, +0.181] | wilcoxon | 0.0009 | secondary |
| omnigraph_brief | bm25 | function MRR | 221 | 0.256 | 0.244 | +0.012 [-0.042, +0.068] | wilcoxon | 0.6186 | secondary |
| omnigraph_brief | dense | file Acc@1 | 221 | 0.448 | 0.367 | +0.081 [+0.018, +0.149] | mcnemar_exact | 0.0222 | secondary |
| omnigraph_brief | dense | file Acc@3 | 221 | 0.629 | 0.624 | +0.005 [-0.063, +0.072] | mcnemar_exact | 1.0000 | secondary |
| omnigraph_brief | dense | function Acc@5 | 221 | 0.267 | 0.312 | -0.045 [-0.109, +0.018] | mcnemar_exact | 0.2116 | secondary |
| omnigraph_brief | dense | function Recall@10 | 221 | 0.490 | 0.391 | +0.099 [+0.032, +0.166] | wilcoxon | 0.0055 | secondary |
| omnigraph_brief | dense | function MRR | 221 | 0.256 | 0.188 | +0.068 [+0.023, +0.115] | wilcoxon | 0.0193 | secondary |
| omnigraph_brief | codebase_memory | file Acc@1 | 221 | 0.448 | 0.186 | +0.262 [+0.195, +0.330] | mcnemar_exact | 0.0000 | secondary |
| omnigraph_brief | codebase_memory | file Acc@3 | 221 | 0.629 | 0.344 | +0.285 [+0.213, +0.357] | mcnemar_exact | 0.0000 | secondary |
| omnigraph_brief | codebase_memory | function Acc@5 | 221 | 0.267 | 0.158 | +0.109 [+0.045, +0.176] | mcnemar_exact | 0.0018 | secondary |
| omnigraph_brief | codebase_memory | function Recall@10 | 221 | 0.490 | 0.207 | +0.284 [+0.215, +0.354] | wilcoxon | 0.0000 | secondary |
| omnigraph_brief | codebase_memory | function MRR | 221 | 0.256 | 0.113 | +0.143 [+0.094, +0.193] | wilcoxon | 0.0000 | secondary |
| omnigraph_brief | graphify | file Acc@1 | 221 | 0.448 | 0.181 | +0.267 [+0.190, +0.344] | mcnemar_exact | 0.0000 | secondary |
| omnigraph_brief | graphify | file Acc@3 | 221 | 0.629 | 0.416 | +0.213 [+0.131, +0.290] | mcnemar_exact | 0.0000 | secondary |
| omnigraph_brief | graphify | function Acc@5 | 221 | 0.267 | 0.131 | +0.136 [+0.072, +0.199] | mcnemar_exact | 0.0001 | secondary |
| omnigraph_brief | graphify | function Recall@10 | 221 | 0.490 | 0.178 | +0.312 [+0.245, +0.378] | wilcoxon | 0.0000 | secondary |
| omnigraph_brief | graphify | function MRR | 221 | 0.256 | 0.076 | +0.179 [+0.130, +0.229] | wilcoxon | 0.0000 | secondary |
| omnigraph_brief | bm25 (tests-dropped) | file Acc@5 | 221 | 0.729 | 0.719 | +0.009 [-0.054, +0.077] | mcnemar_exact | 0.8939 | post-hoc |
| omnigraph_brief | bm25 (tests-dropped) | module Acc@10 | 221 | 0.692 | 0.557 | +0.136 [+0.072, +0.199] | mcnemar_exact | 0.0001 | post-hoc |
| omnigraph_brief | bm25 (tests-dropped) | function Acc@10 | 221 | 0.471 | 0.416 | +0.054 [-0.014, +0.122] | mcnemar_exact | 0.1550 | post-hoc |
| omnigraph_brief | bm25 (tests-dropped) | file Acc@1 | 221 | 0.448 | 0.448 | +0.000 [-0.077, +0.081] | mcnemar_exact | 1.0000 | post-hoc |
| omnigraph_brief | bm25 (tests-dropped) | file Acc@3 | 221 | 0.629 | 0.647 | -0.018 [-0.090, +0.054] | mcnemar_exact | 0.7122 | post-hoc |
| omnigraph_brief | bm25 (tests-dropped) | function Acc@5 | 221 | 0.267 | 0.335 | -0.068 [-0.136, +0.000] | mcnemar_exact | 0.0674 | post-hoc |
| omnigraph_brief | bm25 (tests-dropped) | function Recall@10 | 221 | 0.490 | 0.431 | +0.059 [-0.009, +0.127] | wilcoxon | 0.1061 | post-hoc |
| omnigraph_brief | bm25 (tests-dropped) | function MRR | 221 | 0.256 | 0.274 | -0.018 [-0.074, +0.038] | wilcoxon | 0.5518 | post-hoc |
| omnigraph_brief | dense (tests-dropped) | file Acc@5 | 221 | 0.729 | 0.783 | -0.054 [-0.109, +0.005] | mcnemar_exact | 0.0884 | post-hoc |
| omnigraph_brief | dense (tests-dropped) | module Acc@10 | 221 | 0.692 | 0.584 | +0.109 [+0.050, +0.172] | mcnemar_exact | 0.0009 | post-hoc |
| omnigraph_brief | dense (tests-dropped) | function Acc@10 | 221 | 0.471 | 0.412 | +0.059 [-0.009, +0.127] | mcnemar_exact | 0.1175 | post-hoc |
| omnigraph_brief | dense (tests-dropped) | file Acc@1 | 221 | 0.448 | 0.439 | +0.009 [-0.054, +0.072] | mcnemar_exact | 0.8899 | post-hoc |
| omnigraph_brief | dense (tests-dropped) | file Acc@3 | 221 | 0.629 | 0.701 | -0.072 [-0.140, -0.005] | mcnemar_exact | 0.0519 | post-hoc |
| omnigraph_brief | dense (tests-dropped) | function Acc@5 | 221 | 0.267 | 0.335 | -0.068 [-0.131, -0.005] | mcnemar_exact | 0.0489 | post-hoc |
| omnigraph_brief | dense (tests-dropped) | function Recall@10 | 221 | 0.490 | 0.431 | +0.060 [-0.008, +0.128] | wilcoxon | 0.0826 | post-hoc |
| omnigraph_brief | dense (tests-dropped) | function MRR | 221 | 0.256 | 0.207 | +0.049 [+0.003, +0.097] | wilcoxon | 0.1064 | post-hoc |
| omnigraph_brief | codebase_memory (tests-dropped) | file Acc@5 | 221 | 0.729 | 0.507 | +0.222 [+0.154, +0.290] | mcnemar_exact | 0.0000 | post-hoc |
| omnigraph_brief | codebase_memory (tests-dropped) | module Acc@10 | 221 | 0.692 | 0.421 | +0.271 [+0.204, +0.344] | mcnemar_exact | 0.0000 | post-hoc |
| omnigraph_brief | codebase_memory (tests-dropped) | function Acc@10 | 221 | 0.471 | 0.226 | +0.244 [+0.172, +0.317] | mcnemar_exact | 0.0000 | post-hoc |
| omnigraph_brief | codebase_memory (tests-dropped) | file Acc@1 | 221 | 0.448 | 0.267 | +0.181 [+0.118, +0.249] | mcnemar_exact | 0.0000 | post-hoc |
| omnigraph_brief | codebase_memory (tests-dropped) | file Acc@3 | 221 | 0.629 | 0.448 | +0.181 [+0.109, +0.253] | mcnemar_exact | 0.0000 | post-hoc |
| omnigraph_brief | codebase_memory (tests-dropped) | function Acc@5 | 221 | 0.267 | 0.186 | +0.081 [+0.018, +0.145] | mcnemar_exact | 0.0175 | post-hoc |
| omnigraph_brief | codebase_memory (tests-dropped) | function Recall@10 | 221 | 0.490 | 0.243 | +0.247 [+0.176, +0.319] | wilcoxon | 0.0000 | post-hoc |
| omnigraph_brief | codebase_memory (tests-dropped) | function MRR | 221 | 0.256 | 0.145 | +0.111 [+0.061, +0.162] | wilcoxon | 0.0000 | post-hoc |
| omnigraph_brief | graphify (tests-dropped) | file Acc@5 | 221 | 0.729 | 0.584 | +0.145 [+0.072, +0.213] | mcnemar_exact | 0.0001 | post-hoc |
| omnigraph_brief | graphify (tests-dropped) | module Acc@10 | 221 | 0.692 | 0.448 | +0.244 [+0.167, +0.321] | mcnemar_exact | 0.0000 | post-hoc |
| omnigraph_brief | graphify (tests-dropped) | function Acc@10 | 221 | 0.471 | 0.167 | +0.303 [+0.235, +0.371] | mcnemar_exact | 0.0000 | post-hoc |
| omnigraph_brief | graphify (tests-dropped) | file Acc@1 | 221 | 0.448 | 0.204 | +0.244 [+0.167, +0.321] | mcnemar_exact | 0.0000 | post-hoc |
| omnigraph_brief | graphify (tests-dropped) | file Acc@3 | 221 | 0.629 | 0.452 | +0.176 [+0.095, +0.253] | mcnemar_exact | 0.0000 | post-hoc |
| omnigraph_brief | graphify (tests-dropped) | function Acc@5 | 221 | 0.267 | 0.140 | +0.127 [+0.063, +0.190] | mcnemar_exact | 0.0002 | post-hoc |
| omnigraph_brief | graphify (tests-dropped) | function Recall@10 | 221 | 0.490 | 0.178 | +0.312 [+0.245, +0.378] | wilcoxon | 0.0000 | post-hoc |
| omnigraph_brief | graphify (tests-dropped) | function MRR | 221 | 0.256 | 0.085 | +0.171 [+0.121, +0.221] | wilcoxon | 0.0000 | post-hoc |
| omnigraph_search | bm25 | file Acc@1 | 221 | 0.448 | 0.398 | +0.050 [-0.032, +0.131] | mcnemar_exact | 0.2664 | secondary |
| omnigraph_search | bm25 | file Acc@3 | 221 | 0.661 | 0.579 | +0.081 [+0.009, +0.154] | mcnemar_exact | 0.0328 | secondary |
| omnigraph_search | bm25 | function Acc@5 | 221 | 0.330 | 0.299 | +0.032 [-0.036, +0.100] | mcnemar_exact | 0.4270 | secondary |
| omnigraph_search | bm25 | function Recall@10 | 221 | 0.492 | 0.375 | +0.117 [+0.051, +0.183] | wilcoxon | 0.0011 | secondary |
| omnigraph_search | bm25 | function MRR | 221 | 0.277 | 0.244 | +0.034 [-0.020, +0.089] | wilcoxon | 0.1241 | secondary |
| omnigraph_search | dense | file Acc@1 | 221 | 0.448 | 0.367 | +0.081 [+0.018, +0.149] | mcnemar_exact | 0.0222 | secondary |
| omnigraph_search | dense | file Acc@3 | 221 | 0.661 | 0.624 | +0.036 [-0.032, +0.100] | mcnemar_exact | 0.3317 | secondary |
| omnigraph_search | dense | function Acc@5 | 221 | 0.330 | 0.312 | +0.018 [-0.045, +0.081] | mcnemar_exact | 0.6778 | secondary |
| omnigraph_search | dense | function Recall@10 | 221 | 0.492 | 0.391 | +0.100 [+0.037, +0.165] | wilcoxon | 0.0050 | secondary |
| omnigraph_search | dense | function MRR | 221 | 0.277 | 0.188 | +0.089 [+0.045, +0.135] | wilcoxon | 0.0006 | secondary |
| omnigraph_search | codebase_memory | file Acc@1 | 221 | 0.448 | 0.186 | +0.262 [+0.195, +0.330] | mcnemar_exact | 0.0000 | secondary |
| omnigraph_search | codebase_memory | file Acc@3 | 221 | 0.661 | 0.344 | +0.317 [+0.249, +0.385] | mcnemar_exact | 0.0000 | secondary |
| omnigraph_search | codebase_memory | function Acc@5 | 221 | 0.330 | 0.158 | +0.172 [+0.109, +0.235] | mcnemar_exact | 0.0000 | secondary |
| omnigraph_search | codebase_memory | function Recall@10 | 221 | 0.492 | 0.207 | +0.285 [+0.218, +0.352] | wilcoxon | 0.0000 | secondary |
| omnigraph_search | codebase_memory | function MRR | 221 | 0.277 | 0.113 | +0.164 [+0.116, +0.215] | wilcoxon | 0.0000 | secondary |
| omnigraph_search | graphify | file Acc@1 | 221 | 0.448 | 0.181 | +0.267 [+0.190, +0.344] | mcnemar_exact | 0.0000 | secondary |
| omnigraph_search | graphify | file Acc@3 | 221 | 0.661 | 0.416 | +0.244 [+0.167, +0.321] | mcnemar_exact | 0.0000 | secondary |
| omnigraph_search | graphify | function Acc@5 | 221 | 0.330 | 0.131 | +0.199 [+0.136, +0.262] | mcnemar_exact | 0.0000 | secondary |
| omnigraph_search | graphify | function Recall@10 | 221 | 0.492 | 0.178 | +0.314 [+0.247, +0.379] | wilcoxon | 0.0000 | secondary |
| omnigraph_search | graphify | function MRR | 221 | 0.277 | 0.076 | +0.201 [+0.152, +0.249] | wilcoxon | 0.0000 | secondary |
| omnigraph_search | bm25 (tests-dropped) | file Acc@5 | 221 | 0.783 | 0.719 | +0.063 [+0.000, +0.127] | mcnemar_exact | 0.0649 | post-hoc |
| omnigraph_search | bm25 (tests-dropped) | module Acc@10 | 221 | 0.697 | 0.557 | +0.140 [+0.072, +0.204] | mcnemar_exact | 0.0001 | post-hoc |
| omnigraph_search | bm25 (tests-dropped) | function Acc@10 | 221 | 0.466 | 0.416 | +0.050 [-0.018, +0.118] | mcnemar_exact | 0.1925 | post-hoc |
| omnigraph_search | bm25 (tests-dropped) | file Acc@1 | 221 | 0.448 | 0.448 | +0.000 [-0.077, +0.081] | mcnemar_exact | 1.0000 | post-hoc |
| omnigraph_search | bm25 (tests-dropped) | file Acc@3 | 221 | 0.661 | 0.647 | +0.014 [-0.054, +0.081] | mcnemar_exact | 0.7948 | post-hoc |
| omnigraph_search | bm25 (tests-dropped) | function Acc@5 | 221 | 0.330 | 0.335 | -0.005 [-0.072, +0.063] | mcnemar_exact | 1.0000 | post-hoc |
| omnigraph_search | bm25 (tests-dropped) | function Recall@10 | 221 | 0.492 | 0.431 | +0.060 [-0.007, +0.128] | wilcoxon | 0.1002 | post-hoc |
| omnigraph_search | bm25 (tests-dropped) | function MRR | 221 | 0.277 | 0.274 | +0.003 [-0.052, +0.058] | wilcoxon | 0.7276 | post-hoc |
| omnigraph_search | dense (tests-dropped) | file Acc@5 | 221 | 0.783 | 0.783 | +0.000 [-0.059, +0.059] | mcnemar_exact | 1.0000 | post-hoc |
| omnigraph_search | dense (tests-dropped) | module Acc@10 | 221 | 0.697 | 0.584 | +0.113 [+0.050, +0.176] | mcnemar_exact | 0.0006 | post-hoc |
| omnigraph_search | dense (tests-dropped) | function Acc@10 | 221 | 0.466 | 0.412 | +0.054 [-0.009, +0.118] | mcnemar_exact | 0.1337 | post-hoc |
| omnigraph_search | dense (tests-dropped) | file Acc@1 | 221 | 0.448 | 0.439 | +0.009 [-0.054, +0.072] | mcnemar_exact | 0.8899 | post-hoc |
| omnigraph_search | dense (tests-dropped) | file Acc@3 | 221 | 0.661 | 0.701 | -0.041 [-0.104, +0.023] | mcnemar_exact | 0.2624 | post-hoc |
| omnigraph_search | dense (tests-dropped) | function Acc@5 | 221 | 0.330 | 0.335 | -0.005 [-0.068, +0.059] | mcnemar_exact | 1.0000 | post-hoc |
| omnigraph_search | dense (tests-dropped) | function Recall@10 | 221 | 0.492 | 0.431 | +0.061 [-0.002, +0.127] | wilcoxon | 0.0834 | post-hoc |
| omnigraph_search | dense (tests-dropped) | function MRR | 221 | 0.277 | 0.207 | +0.071 [+0.025, +0.118] | wilcoxon | 0.0095 | post-hoc |
| omnigraph_search | codebase_memory (tests-dropped) | file Acc@5 | 221 | 0.783 | 0.507 | +0.276 [+0.208, +0.339] | mcnemar_exact | 0.0000 | post-hoc |
| omnigraph_search | codebase_memory (tests-dropped) | module Acc@10 | 221 | 0.697 | 0.421 | +0.276 [+0.208, +0.344] | mcnemar_exact | 0.0000 | post-hoc |
| omnigraph_search | codebase_memory (tests-dropped) | function Acc@10 | 221 | 0.466 | 0.226 | +0.240 [+0.167, +0.312] | mcnemar_exact | 0.0000 | post-hoc |
| omnigraph_search | codebase_memory (tests-dropped) | file Acc@1 | 221 | 0.448 | 0.267 | +0.181 [+0.118, +0.249] | mcnemar_exact | 0.0000 | post-hoc |
| omnigraph_search | codebase_memory (tests-dropped) | file Acc@3 | 221 | 0.661 | 0.448 | +0.213 [+0.145, +0.285] | mcnemar_exact | 0.0000 | post-hoc |
| omnigraph_search | codebase_memory (tests-dropped) | function Acc@5 | 221 | 0.330 | 0.186 | +0.145 [+0.086, +0.208] | mcnemar_exact | 0.0000 | post-hoc |
| omnigraph_search | codebase_memory (tests-dropped) | function Recall@10 | 221 | 0.492 | 0.243 | +0.249 [+0.179, +0.319] | wilcoxon | 0.0000 | post-hoc |
| omnigraph_search | codebase_memory (tests-dropped) | function MRR | 221 | 0.277 | 0.145 | +0.132 [+0.084, +0.183] | wilcoxon | 0.0000 | post-hoc |
| omnigraph_search | graphify (tests-dropped) | file Acc@5 | 221 | 0.783 | 0.584 | +0.199 [+0.131, +0.267] | mcnemar_exact | 0.0000 | post-hoc |
| omnigraph_search | graphify (tests-dropped) | module Acc@10 | 221 | 0.697 | 0.448 | +0.249 [+0.172, +0.321] | mcnemar_exact | 0.0000 | post-hoc |
| omnigraph_search | graphify (tests-dropped) | function Acc@10 | 221 | 0.466 | 0.167 | +0.299 [+0.231, +0.367] | mcnemar_exact | 0.0000 | post-hoc |
| omnigraph_search | graphify (tests-dropped) | file Acc@1 | 221 | 0.448 | 0.204 | +0.244 [+0.167, +0.321] | mcnemar_exact | 0.0000 | post-hoc |
| omnigraph_search | graphify (tests-dropped) | file Acc@3 | 221 | 0.661 | 0.452 | +0.208 [+0.131, +0.285] | mcnemar_exact | 0.0000 | post-hoc |
| omnigraph_search | graphify (tests-dropped) | function Acc@5 | 221 | 0.330 | 0.140 | +0.190 [+0.127, +0.253] | mcnemar_exact | 0.0000 | post-hoc |
| omnigraph_search | graphify (tests-dropped) | function Recall@10 | 221 | 0.492 | 0.178 | +0.314 [+0.247, +0.379] | wilcoxon | 0.0000 | post-hoc |
| omnigraph_search | graphify (tests-dropped) | function MRR | 221 | 0.277 | 0.085 | +0.192 [+0.143, +0.242] | wilcoxon | 0.0000 | post-hoc |
