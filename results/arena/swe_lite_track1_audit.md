# Track 1 arena audit: `swe_lite_track1.jsonl`

100 runs, 0 unresolved infrastructure failures.

## Per-run audit

| issue | gold fns | cond | auth | model | servers | 1st MCP | mcp | mcp err | grep/glob | read | whole reads | bash | total tok | non-cached tok | 1st-turn prompt | turns | wall s | File@1 | File@5 | Func@5 | parsed | ws clean |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| django__django-11019 | 3 | C0 | subscription | claude-sonnet-5-5 | - | no | 0 | 0 | 1 | 1 | 0 | 1 | 48559 | 11882 | 8772 | 4 | 16 | 1 | 1 | 1 | yes | yes |
| django__django-11019 | 3 | C1 | subscription | claude-sonnet-5-5 | codebase-memory-mcp:connected | yes | 2 | 0 | 1 | 1 | 0 | 1 | 105947 | 13998 | 17671 | 6 | 19.4 | 1 | 1 | 1 | yes | yes |
| django__django-11019 | 3 | C2 | subscription | claude-sonnet-5-5 | graphify:connected | yes | 1 | 0 | 1 | 1 | 0 | 1 | 68442 | 13648 | 12466 | 5 | 19 | 1 | 1 | 1 | yes | yes |
| django__django-11019 | 3 | C3 | subscription | claude-sonnet-5-5 | omni:connected | yes | 1 | 0 | 1 | 1 | 0 | 0 | 50427 | 10672 | 14340 | 4 | 15.9 | 1 | 1 | 1 | yes | yes |
| django__django-11019 | 3 | C6 | subscription | claude-sonnet-5-5 | - | no | 0 | 0 | 1 | 1 | 0 | 1 | 35663 | 11145 | 9132 | 4 | 15.3 | 1 | 1 | 1 | yes | yes |
| django__django-11815 | 1 | C0 | subscription | claude-sonnet-5-5 | - | no | 0 | 0 | 1 | 1 | 1 | 0 | 32476 | 10155 | 8611 | 3 | 9.3 | 1 | 1 | 1 | yes | yes |
| django__django-11815 | 1 | C1 | subscription | claude-sonnet-5-5 | codebase-memory-mcp:connected | yes | 2 | 0 | 0 | 1 | 1 | 0 | 80176 | 12409 | 17510 | 4 | 14 | 1 | 1 | 1 | yes | yes |
| django__django-11815 | 1 | C2 | subscription | claude-sonnet-5-5 | graphify:connected | yes | 1 | 0 | 0 | 1 | 0 | 0 | 49209 | 13375 | 12305 | 3 | 13.1 | 1 | 1 | 1 | yes | yes |
| django__django-11815 | 1 | C3 | subscription | claude-sonnet-5-5 | omni:connected | yes | 1 | 0 | 0 | 1 | 0 | 0 | 48284 | 7732 | 14179 | 3 | 11.8 | 1 | 1 | 1 | yes | yes |
| django__django-11815 | 1 | C6 | subscription | claude-sonnet-5-5 | - | no | 0 | 0 | 0 | 1 | 0 | 1 | 35945 | 11033 | 8971 | 3 | 11.4 | 1 | 1 | 1 | yes | yes |
| django__django-11910 | 1 | C0 | subscription | claude-sonnet-5-5 | - | no | 0 | 0 | 2 | 4 | 0 | 0 | 56459 | 16400 | 8605 | 7 | 17.8 | 1 | 1 | 1 | yes | yes |
| django__django-11910 | 1 | C1 | subscription | claude-sonnet-5-5 | codebase-memory-mcp:connected | yes | 3 | 0 | 0 | 0 | 0 | 2 | 114432 | 20775 | 17504 | 6 | 21.2 | 1 | 1 | 1 | yes | yes |
| django__django-11910 | 1 | C2 | subscription | claude-sonnet-5-5 | graphify:connected | yes | 1 | 0 | 2 | 2 | 1 | 0 | 68742 | 17601 | 12299 | 6 | 23.5 | 1 | 1 | 1 | yes | yes |
| django__django-11910 | 1 | C3 | subscription | claude-sonnet-5-5 | omni:connected | yes | 1 | 0 | 0 | 3 | 1 | 0 | 54294 | 14401 | 14173 | 5 | 18.5 | 1 | 1 | 1 | yes | yes |
| django__django-11910 | 1 | C6 | subscription | claude-sonnet-5-5 | - | no | 0 | 0 | 0 | 0 | 0 | 3 | 56701 | 14971 | 8965 | 4 | 18.3 | 1 | 1 | 1 | yes | yes |
| django__django-13158 | 2 | C0 | subscription | claude-sonnet-5-5 | - | no | 0 | 0 | 1 | 4 | 0 | 0 | 34787 | 11942 | 8580 | 6 | 15.1 | 1 | 1 | 1 | yes | yes |
| django__django-13158 | 2 | C1 | subscription | claude-sonnet-5-5 | codebase-memory-mcp:connected | yes | 2 | 0 | 0 | 0 | 0 | 2 | 102389 | 8402 | 17479 | 5 | 18.1 | 1 | 1 | 1 | yes | yes |
| django__django-13158 | 2 | C2 | subscription | claude-sonnet-5-5 | graphify:connected | yes | 1 | 0 | 1 | 3 | 0 | 0 | 58231 | 6939 | 12274 | 6 | 19.8 | 1 | 1 | 1 | yes | yes |
| django__django-13158 | 2 | C3 | subscription | claude-sonnet-5-5 | omni:connected | yes | 1 | 0 | 1 | 3 | 0 | 0 | 68589 | 21837 | 14148 | 6 | 18.2 | 1 | 1 | 1 | yes | yes |
| django__django-13158 | 2 | C6 | subscription | claude-sonnet-5-5 | - | no | 0 | 0 | 0 | 0 | 0 | 3 | 65500 | 20988 | 8940 | 4 | 17.6 | 1 | 1 | 1 | yes | yes |
| django__django-13265 | 2 | C0 | subscription | claude-sonnet-5-5 | - | no | 0 | 0 | 1 | 3 | 0 | 0 | 39122 | 14553 | 8868 | 5 | 14.1 | 1 | 1 | 1 | yes | yes |
| django__django-13265 | 2 | C1 | subscription | claude-sonnet-5-5 | codebase-memory-mcp:connected | yes | 3 | 0 | 0 | 1 | 0 | 0 | 92785 | 23189 | 17767 | 5 | 17.2 | 1 | 1 | 1 | yes | yes |
| django__django-13265 | 2 | C2 | subscription | claude-sonnet-5-5 | graphify:connected | yes | 1 | 0 | 0 | 3 | 0 | 0 | 56587 | 20270 | 12562 | 5 | 19.8 | 1 | 1 | 1 | yes | yes |
| django__django-13265 | 2 | C3 | subscription | claude-sonnet-5-5 | omni:connected | yes | 1 | 0 | 0 | 3 | 0 | 0 | 74751 | 13226 | 14436 | 5 | 15.7 | 1 | 1 | 1 | yes | yes |
| django__django-13265 | 2 | C6 | subscription | claude-sonnet-5-5 | - | no | 0 | 0 | 0 | 3 | 0 | 2 | 54526 | 14909 | 9228 | 6 | 16.4 | 1 | 1 | 1 | yes | yes |
| django__django-13315 | 1 | C0 | subscription | claude-sonnet-5-5 | - | no | 0 | 0 | 1 | 0 | 0 | 1 | 35863 | 11607 | 8167 | 3 | 13 | 1 | 1 | 1 | yes | yes |
| django__django-13315 | 1 | C1 | subscription | claude-sonnet-5-5 | codebase-memory-mcp:connected | yes | 2 | 0 | 0 | 0 | 0 | 2 | 105365 | 15039 | 17066 | 5 | 18.6 | 1 | 1 | 1 | yes | yes |
| django__django-13315 | 1 | C2 | subscription | claude-sonnet-5-5 | graphify:connected | yes | 1 | 0 | 1 | 4 | 0 | 0 | 69725 | 15272 | 11861 | 7 | 19.3 | 1 | 1 | 1 | yes | yes |
| django__django-13315 | 1 | C3 | subscription | claude-sonnet-5-5 | omni:connected | yes | 1 | 0 | 1 | 1 | 0 | 0 | 49056 | 8968 | 13735 | 4 | 15.6 | 1 | 1 | 1 | yes | yes |
| django__django-13315 | 1 | C6 | subscription | claude-sonnet-5-5 | - | no | 0 | 0 | 1 | 1 | 0 | 1 | 30616 | 7601 | 8527 | 4 | 15.3 | 1 | 1 | 1 | yes | yes |
| django__django-13658 | 1 | C0 | subscription | claude-sonnet-5-5 | - | no | 0 | 0 | 1 | 0 | 0 | 0 | 18795 | 5274 | 8593 | 2 | 7.9 | 1 | 1 | 1 | yes | yes |
| django__django-13658 | 1 | C1 | subscription | claude-sonnet-5-5 | codebase-memory-mcp:connected | yes | 3 | 0 | 1 | 0 | 0 | 0 | 76690 | 9432 | 17492 | 5 | 14 | 1 | 1 | 1 | yes | yes |
| django__django-13658 | 1 | C2 | subscription | claude-sonnet-5-5 | graphify:connected | yes | 1 | 0 | 0 | 2 | 0 | 0 | 48031 | 12435 | 12287 | 4 | 13.1 | 1 | 1 | 1 | yes | yes |
| django__django-13658 | 1 | C3 | subscription | claude-sonnet-5-5 | omni:connected | yes | 1 | 0 | 0 | 1 | 0 | 0 | 50873 | 10677 | 14161 | 3 | 11.1 | 1 | 1 | 1 | yes | yes |
| django__django-13658 | 1 | C6 | subscription | claude-sonnet-5-5 | - | no | 0 | 0 | 0 | 1 | 0 | 1 | 36097 | 11077 | 8953 | 3 | 10.1 | 1 | 1 | 1 | yes | yes |
| django__django-14608 | 1 | C0 | subscription | claude-sonnet-5-5 | - | no | 0 | 0 | 3 | 2 | 0 | 0 | 34582 | 10569 | 8281 | 6 | 13.2 | 1 | 1 | 1 | yes | yes |
| django__django-14608 | 1 | C1 | subscription | claude-sonnet-5-5 | codebase-memory-mcp:connected | yes | 2 | 0 | 1 | 1 | 0 | 0 | 81792 | 13456 | 17180 | 5 | 14.5 | 1 | 1 | 1 | yes | yes |
| django__django-14608 | 1 | C2 | subscription | claude-sonnet-5-5 | graphify:connected | yes | 1 | 0 | 1 | 2 | 0 | 0 | 47064 | 11953 | 11975 | 5 | 14.9 | 1 | 1 | 1 | yes | yes |
| django__django-14608 | 1 | C3 | subscription | claude-sonnet-5-5 | omni:connected | yes | 1 | 0 | 0 | 0 | 0 | 1 | 49347 | 10008 | 13849 | 3 | 13.6 | 1 | 1 | 1 | yes | yes |
| django__django-14608 | 1 | C6 | subscription | claude-sonnet-5-5 | - | no | 0 | 0 | 2 | 1 | 0 | 2 | 48586 | 11315 | 8641 | 6 | 15.2 | 1 | 1 | 1 | yes | yes |
| matplotlib__matplotlib-23314 | 1 | C0 | subscription | claude-sonnet-5-5 | - | no | 0 | 0 | 3 | 2 | 0 | 0 | 35680 | 10525 | 8437 | 6 | 14.5 | 1 | 1 | 1 | yes | yes |
| matplotlib__matplotlib-23314 | 1 | C1 | subscription | claude-sonnet-5-5 | codebase-memory-mcp:connected | yes | 3 | 0 | 2 | 0 | 0 | 0 | 105676 | 14732 | 17348 | 6 | 16.5 | 1 | 1 | 1 | yes | yes |
| matplotlib__matplotlib-23314 | 1 | C2 | subscription | claude-sonnet-5-5 | graphify:connected | yes | 1 | 0 | 3 | 2 | 0 | 0 | 71051 | 16392 | 12143 | 7 | 15.9 | 1 | 1 | 1 | yes | yes |
| matplotlib__matplotlib-23314 | 1 | C3 | subscription | claude-sonnet-5-5 | omni:connected | yes | 2 | 0 | 1 | 0 | 0 | 0 | 50065 | 9278 | 14017 | 4 | 12.4 | 1 | 1 | 1 | yes | yes |
| matplotlib__matplotlib-23314 | 1 | C6 | subscription | claude-sonnet-5-5 | - | no | 0 | 0 | 0 | 0 | 0 | 3 | 48949 | 10657 | 8809 | 4 | 13.7 | 1 | 1 | 1 | yes | yes |
| matplotlib__matplotlib-24265 | 2 | C0 | subscription | claude-sonnet-5-5 | - | no | 0 | 0 | 1 | 1 | 1 | 0 | 23919 | 10384 | 8607 | 3 | 11.5 | 1 | 1 | 1 | yes | yes |
| matplotlib__matplotlib-24265 | 2 | C1 | subscription | claude-sonnet-5-5 | codebase-memory-mcp:connected | yes | 2 | 0 | 0 | 2 | 2 | 0 | 81650 | 12995 | 17518 | 5 | 16.3 | 1 | 1 | 1 | yes | yes |
| matplotlib__matplotlib-24265 | 2 | C2 | subscription | claude-sonnet-5-5 | graphify:connected | yes | 1 | 0 | 1 | 1 | 1 | 0 | 49502 | 13443 | 12313 | 4 | 15.6 | 1 | 1 | 1 | yes | yes |
| matplotlib__matplotlib-24265 | 2 | C3 | subscription | claude-sonnet-5-5 | omni:connected | yes | 1 | 0 | 0 | 1 | 1 | 0 | 53892 | 12400 | 14187 | 3 | 14.3 | 1 | 1 | 1 | yes | yes |
| matplotlib__matplotlib-24265 | 2 | C6 | subscription | claude-sonnet-5-5 | - | no | 0 | 0 | 0 | 0 | 0 | 2 | 37677 | 12528 | 8979 | 3 | 13 | 1 | 1 | 1 | yes | yes |
| matplotlib__matplotlib-24970 | 1 | C0 | subscription | claude-sonnet-5-5 | - | no | 0 | 0 | 1 | 1 | 0 | 0 | 30086 | 7038 | 8770 | 3 | 10.8 | 1 | 1 | 1 | yes | yes |
| matplotlib__matplotlib-24970 | 1 | C1 | subscription | claude-sonnet-5-5 | codebase-memory-mcp:connected | yes | 2 | 0 | 1 | 1 | 0 | 0 | 99265 | 10101 | 17681 | 5 | 16.1 | 1 | 1 | 1 | yes | yes |
| matplotlib__matplotlib-24970 | 1 | C2 | subscription | claude-sonnet-5-5 | graphify:connected | yes | 1 | 0 | 1 | 1 | 0 | 0 | 63892 | 11018 | 12476 | 4 | 15.8 | 1 | 1 | 1 | yes | yes |
| matplotlib__matplotlib-24970 | 1 | C3 | subscription | claude-sonnet-5-5 | omni:connected | yes | 2 | 0 | 0 | 0 | 0 | 0 | 48938 | 8645 | 14350 | 3 | 14 | 1 | 1 | 1 | yes | yes |
| matplotlib__matplotlib-24970 | 1 | C6 | subscription | claude-sonnet-5-5 | - | no | 0 | 0 | 0 | 1 | 0 | 1 | 33746 | 8666 | 9142 | 3 | 12.5 | 1 | 1 | 1 | yes | yes |
| scikit-learn__scikit-learn-11281 | 1 | C0 | subscription | claude-sonnet-5-5 | - | no | 0 | 0 | 0 | 0 | 0 | 1 | 26883 | 13696 | 8259 | 2 | 10.8 | 1 | 1 | 1 | yes | yes |
| scikit-learn__scikit-learn-11281 | 1 | C1 | subscription | claude-sonnet-5-5 | codebase-memory-mcp:connected | yes | 2 | 0 | 1 | 1 | 0 | 0 | 82374 | 13612 | 17173 | 5 | 16.5 | 1 | 1 | 1 | yes | yes |
| scikit-learn__scikit-learn-11281 | 1 | C2 | subscription | claude-sonnet-5-5 | graphify:connected | yes | 1 | 0 | 1 | 1 | 0 | 0 | 52408 | 17056 | 11968 | 4 | 15.4 | 1 | 1 | 1 | yes | yes |
| scikit-learn__scikit-learn-11281 | 1 | C3 | subscription | claude-sonnet-5-5 | omni:connected | yes | 1 | 0 | 0 | 1 | 0 | 0 | 53660 | 12385 | 13842 | 3 | 13.4 | 1 | 1 | 1 | yes | yes |
| scikit-learn__scikit-learn-11281 | 1 | C6 | subscription | claude-sonnet-5-5 | - | no | 0 | 0 | 0 | 1 | 0 | 2 | 37994 | 14211 | 8634 | 4 | 14.5 | 1 | 1 | 1 | yes | yes |
| scikit-learn__scikit-learn-14092 | 1 | C0 | subscription | claude-sonnet-5-5 | - | no | 0 | 0 | 1 | 2 | 1 | 0 | 38363 | 11506 | 9199 | 4 | 12.3 | 1 | 1 | 1 | yes | yes |
| scikit-learn__scikit-learn-14092 | 1 | C1 | subscription | claude-sonnet-5-5 | codebase-memory-mcp:connected | yes | 5 | 0 | 0 | 0 | 0 | 0 | 83651 | 13182 | 18113 | 6 | 16.9 | 1 | 1 | 1 | yes | yes |
| scikit-learn__scikit-learn-14092 | 1 | C2 | subscription | claude-sonnet-5-5 | graphify:connected | yes | 1 | 0 | 1 | 2 | 0 | 0 | 66211 | 12087 | 12908 | 5 | 13.9 | 1 | 1 | 1 | yes | yes |
| scikit-learn__scikit-learn-14092 | 1 | C3 | subscription | claude-sonnet-5-5 | omni:connected | yes | 3 | 0 | 1 | 0 | 0 | 0 | 55481 | 12720 | 14782 | 5 | 14.6 | 1 | 1 | 1 | yes | yes |
| scikit-learn__scikit-learn-14092 | 1 | C6 | subscription | claude-sonnet-5-5 | - | no | 0 | 0 | 1 | 0 | 0 | 2 | 36642 | 10926 | 9574 | 4 | 13.9 | 1 | 1 | 1 | yes | yes |
| scikit-learn__scikit-learn-15512 | 2 | C0 | subscription | claude-sonnet-5-5 | - | no | 0 | 0 | 0 | 1 | 1 | 0 | 25913 | 12057 | 8928 | 2 | 10.4 | 1 | 1 | 1 | yes | yes |
| scikit-learn__scikit-learn-15512 | 2 | C1 | subscription | claude-sonnet-5-5 | codebase-memory-mcp:connected | yes | 2 | 0 | 1 | 2 | 0 | 0 | 86693 | 17390 | 17842 | 6 | 17.7 | 1 | 1 | 1 | yes | yes |
| scikit-learn__scikit-learn-15512 | 2 | C2 | subscription | claude-sonnet-5-5 | graphify:connected | yes | 1 | 0 | 0 | 1 | 1 | 0 | 47648 | 13230 | 12637 | 3 | 12.4 | 1 | 1 | 1 | yes | yes |
| scikit-learn__scikit-learn-15512 | 2 | C3 | subscription | claude-sonnet-5-5 | omni:connected | yes | 1 | 0 | 0 | 1 | 0 | 0 | 54728 | 13869 | 14511 | 3 | 13.7 | 1 | 1 | 1 | yes | yes |
| scikit-learn__scikit-learn-15512 | 2 | C6 | subscription | claude-sonnet-5-5 | - | no | 0 | 0 | 0 | 1 | 0 | 1 | 38629 | 13657 | 9303 | 3 | 12.9 | 1 | 1 | 0 | yes | yes |
| scikit-learn__scikit-learn-25638 | 2 | C0 | subscription | claude-sonnet-5-5 | - | no | 0 | 0 | 1 | 2 | 1 | 0 | 43677 | 20782 | 8753 | 4 | 16.9 | 1 | 1 | 1 | yes | yes |
| scikit-learn__scikit-learn-25638 | 2 | C1 | subscription | claude-sonnet-5-5 | codebase-memory-mcp:connected | yes | 4 | 0 | 1 | 2 | 0 | 0 | 118267 | 21190 | 17667 | 8 | 26.4 | 1 | 1 | 1 | yes | yes |
| scikit-learn__scikit-learn-25638 | 2 | C2 | subscription | claude-sonnet-5-5 | graphify:connected | yes | 1 | 0 | 1 | 2 | 1 | 0 | 76611 | 23498 | 12462 | 5 | 19.5 | 1 | 1 | 1 | yes | yes |
| scikit-learn__scikit-learn-25638 | 2 | C3 | subscription | claude-sonnet-5-5 | omni:connected | yes | 2 | 0 | 1 | 2 | 0 | 0 | 76776 | 17602 | 14336 | 6 | 19.5 | 1 | 1 | 1 | yes | yes |
| scikit-learn__scikit-learn-25638 | 2 | C6 | subscription | claude-sonnet-5-5 | - | no | 0 | 0 | 0 | 0 | 0 | 3 | 62954 | 19779 | 9128 | 4 | 20.2 | 1 | 1 | 1 | yes | yes |
| sympy__sympy-11870 | 1 | C0 | subscription | claude-sonnet-5-5 | - | no | 0 | 0 | 3 | 4 | 0 | 1 | 72692 | 27681 | 8245 | 9 | 26.5 | 0 | 1 | 1 | yes | yes |
| sympy__sympy-11870 | 1 | C1 | subscription | claude-sonnet-5-5 | codebase-memory-mcp:connected | yes | 3 | 0 | 0 | 0 | 0 | 5 | 199195 | 31015 | 17150 | 9 | 36.8 | 0 | 1 | 0 | yes | yes |
| sympy__sympy-11870 | 1 | C2 | subscription | claude-sonnet-5-5 | graphify:connected | yes | 1 | 0 | 2 | 4 | 0 | 0 | 98803 | 31888 | 11945 | 8 | 26.2 | 0 | 1 | 0 | yes | yes |
| sympy__sympy-11870 | 1 | C3 | subscription | claude-sonnet-5-5 | omni:connected | yes | 5 | 0 | 4 | 2 | 0 | 1 | 108099 | 23656 | 13819 | 13 | 43 | 0 | 1 | 0 | yes | yes |
| sympy__sympy-11870 | 1 | C6 | subscription | claude-sonnet-5-5 | - | no | 0 | 0 | 1 | 0 | 0 | 4 | 106103 | 31791 | 8611 | 6 | 42.6 | 0 | 0 | 0 | yes | yes |
| sympy__sympy-14317 | 1 | C0 | subscription | claude-sonnet-5-5 | - | no | 0 | 0 | 1 | 3 | 0 | 0 | 31893 | 9051 | 8413 | 5 | 10.7 | 1 | 1 | 1 | yes | yes |
| sympy__sympy-14317 | 1 | C1 | subscription | claude-sonnet-5-5 | codebase-memory-mcp:connected | yes | 2 | 0 | 0 | 2 | 0 | 0 | 77565 | 9796 | 17318 | 5 | 13.4 | 1 | 1 | 1 | yes | yes |
| sympy__sympy-14317 | 1 | C2 | subscription | claude-sonnet-5-5 | graphify:connected | yes | 1 | 0 | 1 | 2 | 0 | 0 | 48804 | 13014 | 12113 | 5 | 13.2 | 1 | 1 | 1 | yes | yes |
| sympy__sympy-14317 | 1 | C3 | subscription | claude-sonnet-5-5 | omni:connected | yes | 3 | 0 | 0 | 0 | 0 | 0 | 50953 | 9747 | 13987 | 4 | 21.4 | 1 | 1 | 1 | yes | yes |
| sympy__sympy-14317 | 1 | C6 | subscription | claude-sonnet-5-5 | - | no | 0 | 0 | 0 | 0 | 0 | 2 | 34182 | 9256 | 8779 | 3 | 10.3 | 1 | 1 | 1 | yes | yes |
| sympy__sympy-15609 | 1 | C0 | subscription | claude-sonnet-5-5 | - | no | 0 | 0 | 2 | 3 | 0 | 0 | 51897 | 12714 | 8242 | 6 | 13.8 | 1 | 1 | 1 | yes | yes |
| sympy__sympy-15609 | 1 | C1 | subscription | claude-sonnet-5-5 | codebase-memory-mcp:connected | yes | 2 | 0 | 0 | 0 | 0 | 1 | 78314 | 10461 | 17147 | 4 | 14.9 | 1 | 1 | 1 | yes | yes |
| sympy__sympy-15609 | 1 | C2 | subscription | claude-sonnet-5-5 | graphify:connected | yes | 1 | 0 | 2 | 2 | 0 | 0 | 66973 | 13789 | 11942 | 6 | 17.2 | 1 | 1 | 1 | yes | yes |
| sympy__sympy-15609 | 1 | C3 | subscription | claude-sonnet-5-5 | omni:connected | yes | 1 | 0 | 0 | 0 | 0 | 1 | 51625 | 10580 | 13816 | 3 | 12.6 | 1 | 1 | 1 | yes | yes |
| sympy__sympy-15609 | 1 | C6 | subscription | claude-sonnet-5-5 | - | no | 0 | 0 | 0 | 0 | 0 | 2 | 32371 | 8152 | 8608 | 3 | 11 | 1 | 1 | 1 | yes | yes |
| sympy__sympy-18087 | 2 | C0 | subscription | claude-sonnet-5-5 | - | no | 0 | 0 | 3 | 1 | 0 | 1 | 56405 | 18983 | 8171 | 6 | 21 | 1 | 1 | 1 | yes | yes |
| sympy__sympy-18087 | 2 | C1 | subscription | claude-sonnet-5-5 | codebase-memory-mcp:connected | yes | 4 | 0 | 0 | 2 | 0 | 3 | 168847 | 23296 | 17076 | 10 | 34.4 | 1 | 1 | 1 | yes | yes |
| sympy__sympy-18087 | 2 | C2 | subscription | claude-sonnet-5-5 | graphify:connected | yes | 1 | 0 | 2 | 1 | 0 | 1 | 67602 | 14869 | 11871 | 6 | 25.8 | 1 | 1 | 1 | yes | yes |
| sympy__sympy-18087 | 2 | C3 | subscription | claude-sonnet-5-5 | omni:connected | yes | 1 | 0 | 1 | 1 | 0 | 1 | 72132 | 13417 | 13745 | 5 | 20.2 | 1 | 1 | 0 | yes | yes |
| sympy__sympy-18087 | 2 | C6 | subscription | claude-sonnet-5-5 | - | no | 0 | 0 | 0 | 0 | 0 | 4 | 71716 | 21636 | 8537 | 5 | 25.3 | 1 | 1 | 1 | yes | yes |
| sympy__sympy-24909 | 2 | C0 | subscription | claude-sonnet-5-5 | - | no | 0 | 0 | 0 | 1 | 1 | 0 | 20737 | 7546 | 8263 | 2 | 8.7 | 1 | 1 | 1 | yes | yes |
| sympy__sympy-24909 | 2 | C1 | subscription | claude-sonnet-5-5 | codebase-memory-mcp:connected | yes | 4 | 0 | 1 | 1 | 1 | 0 | 105498 | 14313 | 17168 | 7 | 18.7 | 1 | 1 | 1 | yes | yes |
| sympy__sympy-24909 | 2 | C2 | subscription | claude-sonnet-5-5 | graphify:connected | yes | 1 | 0 | 1 | 1 | 1 | 0 | 68244 | 14689 | 11963 | 4 | 17.9 | 1 | 1 | 1 | yes | yes |
| sympy__sympy-24909 | 2 | C3 | subscription | claude-sonnet-5-5 | omni:connected | yes | 1 | 0 | 0 | 1 | 0 | 0 | 47530 | 8689 | 13837 | 3 | 14.1 | 1 | 1 | 1 | yes | yes |
| sympy__sympy-24909 | 2 | C6 | subscription | claude-sonnet-5-5 | - | no | 0 | 0 | 0 | 1 | 0 | 1 | 32048 | 8569 | 8629 | 3 | 11.8 | 1 | 1 | 1 | yes | yes |

## Condition means

| metric | C0 | C1 | C2 | C3 | C6 |
|---|---|---|---|---|---|
| total_tokens | 3.79e+04 (n=20) | 1.02e+05 (n=20) | 6.22e+04 (n=20) | 5.85e+04 (n=20) | 4.68e+04 (n=20) |
| non_cached_tokens | 1.27e+04 (n=20) | 1.54e+04 (n=20) | 1.53e+04 (n=20) | 1.25e+04 (n=20) | 1.36e+04 (n=20) |
| first_turn_prompt_tokens | 8.54e+03 (n=20) | 1.74e+04 (n=20) | 1.22e+04 (n=20) | 1.41e+04 (n=20) | 8.9e+03 (n=20) |
| peak_prompt_tokens | 1.61e+04 (n=20) | 2.71e+04 (n=20) | 2.2e+04 (n=20) | 2.05e+04 (n=20) | 1.69e+04 (n=20) |
| turns | 4.4 (n=20) | 5.85 (n=20) | 5.1 (n=20) | 4.4 (n=20) | 3.95 (n=20) |
| wall_seconds | 13.7 (n=20) | 19.1 (n=20) | 17.6 (n=20) | 16.7 (n=20) | 16.1 (n=20) |
| mcp_calls | 0 (n=20) | 2.7 (n=20) | 1 (n=20) | 1.55 (n=20) | 0 (n=20) |
| grep_glob_calls | 1.35 (n=20) | 0.5 (n=20) | 1.1 (n=20) | 0.55 (n=20) | 0.3 (n=20) |
| read_calls | 1.8 (n=20) | 0.85 (n=20) | 1.9 (n=20) | 1.1 (n=20) | 0.6 (n=20) |
| whole_file_reads | 0.3 (n=20) | 0.2 (n=20) | 0.25 (n=20) | 0.1 (n=20) | 0 (n=20) |
| file_acc@1 | 0.95 (n=20) | 0.95 (n=20) | 0.95 (n=20) | 0.95 (n=20) | 0.95 (n=20) |
| file_acc@3 | 1 (n=20) | 0.95 (n=20) | 0.95 (n=20) | 0.95 (n=20) | 0.95 (n=20) |
| file_acc@5 | 1 (n=20) | 1 (n=20) | 1 (n=20) | 1 (n=20) | 0.95 (n=20) |
| module_acc@5 | 1 (n=20) | 0.95 (n=20) | 0.95 (n=20) | 0.95 (n=20) | 0.95 (n=20) |
| func_acc@1 | 0.95 (n=20) | 0.95 (n=20) | 0.95 (n=20) | 0.95 (n=20) | 0.95 (n=20) |
| func_acc@5 | 1 (n=20) | 0.95 (n=20) | 0.95 (n=20) | 0.9 (n=20) | 0.9 (n=20) |
| file_hit@5 | 1 (n=20) | 1 (n=20) | 1 (n=20) | 1 (n=20) | 0.95 (n=20) |
| func_hit@5 | 1 (n=20) | 0.95 (n=20) | 0.95 (n=20) | 0.95 (n=20) | 0.95 (n=20) |

## Preregistered tests (PREREGISTRATION_ARENA.md section 6)

| treatment | baseline | metric | n | treat | base | diff [95% CI] | test | p | p_holm |
|---|---|---|---|---|---|---|---|---|---|
| C1 | C0 | total_tokens | 20 | 1.023e+05 | 3.794e+04 | +6.439e+04 [+5.549e+04, +7.495e+04] | wilcoxon | 0.0000 | 0.0000 |
| C1 | C0 | turns | 20 | 5.85 | 4.4 | +1.45 [+0.6, +2.3] | wilcoxon | 0.0057 | 0.0514 |
| C1 | C0 | file_acc@5 | 20 | 1 | 1 | +0 [+0, +0] | mcnemar_exact | 1.0000 | 1.0000 |
| C1 | C0 | func_acc@5 | 20 | 0.95 | 1 | -0.05 [-0.15, +0] | mcnemar_exact | 1.0000 | 1.0000 |
| C2 | C0 | total_tokens | 20 | 6.219e+04 | 3.794e+04 | +2.425e+04 [+2.04e+04, +2.839e+04] | wilcoxon | 0.0000 | 0.0000 |
| C2 | C0 | turns | 20 | 5.1 | 4.4 | +0.7 [+0.2, +1.25] | wilcoxon | 0.0183 | 0.1461 |
| C2 | C0 | file_acc@5 | 20 | 1 | 1 | +0 [+0, +0] | mcnemar_exact | 1.0000 | 1.0000 |
| C2 | C0 | func_acc@5 | 20 | 0.95 | 1 | -0.05 [-0.15, +0] | mcnemar_exact | 1.0000 | 1.0000 |
| C3 | C0 | total_tokens | 20 | 5.848e+04 | 3.794e+04 | +2.054e+04 [+1.545e+04, +2.543e+04] | wilcoxon | 0.0000 | 0.0001 |
| C3 | C0 | turns | 20 | 4.4 | 4.4 | +0 [-0.7, +0.75] | wilcoxon | 0.9233 | 1.0000 |
| C3 | C0 | file_acc@5 | 20 | 1 | 1 | +0 [+0, +0] | mcnemar_exact | 1.0000 | 1.0000 |
| C3 | C0 | func_acc@5 | 20 | 0.9 | 1 | -0.1 [-0.25, +0] | mcnemar_exact | 0.5000 | 1.0000 |
| C3 | C1 | total_tokens | 20 | 5.848e+04 | 1.023e+05 | -4.385e+04 [-5.367e+04, -3.516e+04] | wilcoxon | 0.0000 | secondary |
| C3 | C1 | turns | 20 | 4.4 | 5.85 | -1.45 [-2.2, -0.65] | wilcoxon | 0.0027 | secondary |
| C3 | C1 | file_acc@5 | 20 | 1 | 1 | +0 [+0, +0] | mcnemar_exact | 1.0000 | secondary |
| C3 | C1 | func_acc@5 | 20 | 0.9 | 0.95 | -0.05 [-0.15, +0] | mcnemar_exact | 1.0000 | secondary |
| C3 | C2 | total_tokens | 20 | 5.848e+04 | 6.219e+04 | -3714 [-8828, +1422] | wilcoxon | 0.3884 | secondary |
| C3 | C2 | turns | 20 | 4.4 | 5.1 | -0.7 [-1.35, +0.1] | wilcoxon | 0.0201 | secondary |
| C3 | C2 | file_acc@5 | 20 | 1 | 1 | +0 [+0, +0] | mcnemar_exact | 1.0000 | secondary |
| C3 | C2 | func_acc@5 | 20 | 0.9 | 0.95 | -0.05 [-0.15, +0] | mcnemar_exact | 1.0000 | secondary |
| C1 | C0 | non_cached_tokens | 20 | 1.544e+04 | 1.272e+04 | +2722 [+1505, +3922] | wilcoxon | 0.0007 | secondary |
| C1 | C0 | first_turn_prompt_tokens | 20 | 1.744e+04 | 8538 | +8905 [+8903, +8908] | wilcoxon | 0.0001 | secondary |
| C1 | C0 | wall_seconds | 20 | 19.08 | 13.71 | +5.365 [+4.06, +6.84] | wilcoxon | 0.0001 | secondary |
| C1 | C0 | file_acc@1 | 20 | 0.95 | 0.95 | +0 [+0, +0] | mcnemar_exact | 1.0000 | secondary |
| C1 | C0 | func_acc@1 | 20 | 0.95 | 0.95 | +0 [+0, +0] | mcnemar_exact | 1.0000 | secondary |
| C2 | C0 | non_cached_tokens | 20 | 1.532e+04 | 1.272e+04 | +2606 [+1203, +3879] | wilcoxon | 0.0037 | secondary |
| C2 | C0 | first_turn_prompt_tokens | 20 | 1.224e+04 | 8538 | +3700 [+3698, +3703] | wilcoxon | 0.0001 | secondary |
| C2 | C0 | wall_seconds | 20 | 17.57 | 13.71 | +3.85 [+2.945, +4.81] | wilcoxon | 0.0000 | secondary |
| C2 | C0 | file_acc@1 | 20 | 0.95 | 0.95 | +0 [+0, +0] | mcnemar_exact | 1.0000 | secondary |
| C2 | C0 | func_acc@1 | 20 | 0.95 | 0.95 | +0 [+0, +0] | mcnemar_exact | 1.0000 | secondary |
| C3 | C0 | non_cached_tokens | 20 | 1.253e+04 | 1.272e+04 | -191.8 [-1550, +1372] | wilcoxon | 0.3488 | secondary |
| C3 | C0 | first_turn_prompt_tokens | 20 | 1.411e+04 | 8538 | +5574 [+5572, +5577] | wilcoxon | 0.0001 | secondary |
| C3 | C0 | wall_seconds | 20 | 16.68 | 13.71 | +2.965 [+1.395, +4.94] | wilcoxon | 0.0010 | secondary |
| C3 | C0 | file_acc@1 | 20 | 0.95 | 0.95 | +0 [+0, +0] | mcnemar_exact | 1.0000 | secondary |
| C3 | C0 | func_acc@1 | 20 | 0.95 | 0.95 | +0 [+0, +0] | mcnemar_exact | 1.0000 | secondary |

## Addendum: C6 (PREREGISTRATION_ARENA.md section 9)

| treatment | baseline | metric | n | treat | base | diff [95% CI] | test | p | p_holm |
|---|---|---|---|---|---|---|---|---|---|
| C6 | C3 | total_tokens | 20 | 4.683e+04 | 5.848e+04 | -1.164e+04 [-1.477e+04, -8331] | wilcoxon | 0.0000 | 0.0001 |
| C6 | C3 | non_cached_tokens | 20 | 1.364e+04 | 1.253e+04 | +1118 [+36.25, +2400] | wilcoxon | 0.1327 | 0.2655 |
| C6 | C0 | total_tokens | 20 | 4.683e+04 | 3.794e+04 | +8893 [+3425, +1.439e+04] | wilcoxon | 0.0083 | 0.0249 |
| C6 | C0 | non_cached_tokens | 20 | 1.364e+04 | 1.272e+04 | +926.1 [-332.4, +2285] | wilcoxon | 0.1429 | 0.2655 |
| C6 | C3 | file_acc@5 | 20 | 0.95 | 1 | -0.05 [-0.15, +0] | mcnemar_exact | 1.0000 | secondary |
| C6 | C3 | func_acc@5 | 20 | 0.9 | 0.9 | +0 [-0.15, +0.15] | mcnemar_exact | 1.0000 | secondary |
| C6 | C3 | turns | 20 | 3.95 | 4.4 | -0.45 [-1.35, +0.25] | wilcoxon | 0.3359 | secondary |
| C6 | C3 | first_turn_prompt_tokens | 20 | 8904 | 1.411e+04 | -5208 [-5208, -5208] | wilcoxon | 0.0000 | secondary |
| C6 | C0 | file_acc@5 | 20 | 0.95 | 1 | -0.05 [-0.15, +0] | mcnemar_exact | 1.0000 | secondary |
| C6 | C0 | func_acc@5 | 20 | 0.9 | 1 | -0.1 [-0.25, +0] | mcnemar_exact | 0.5000 | secondary |
| C6 | C0 | turns | 20 | 3.95 | 4.4 | -0.45 [-1.1, +0.2] | wilcoxon | 0.1733 | secondary |
| C6 | C0 | first_turn_prompt_tokens | 20 | 8904 | 8538 | +366.3 [+363.8, +369] | wilcoxon | 0.0001 | secondary |

## Tool sequences

- **django__django-11019 C0** (3 calls): Grep -> Read(L1+200) -> Bash
- **django__django-11019 C1** (5 calls): codebase-memory-mcp__list_projects -> codebase-memory-mcp__search_graph -> Read(L35+180) -> Grep -> Bash
- **django__django-11019 C2** (4 calls): graphify__query_graph -> Read(L35+150) -> Grep -> Bash
- **django__django-11019 C3** (3 calls): omni__omni_brief -> Read(L35+170) -> Grep
- **django__django-11019 C6** (3 calls): Bash -> Read(L34+175) -> Grep
- **django__django-11815 C0** (2 calls): Grep -> Read(whole)
- **django__django-11815 C1** (3 calls): codebase-memory-mcp__list_projects -> codebase-memory-mcp__search_graph -> Read(whole)
- **django__django-11815 C2** (2 calls): graphify__query_graph -> Read(L1+340)
- **django__django-11815 C3** (2 calls): omni__omni_brief -> Read(L110+30)
- **django__django-11815 C6** (2 calls): Bash -> Read(L115+225)
- **django__django-11910 C0** (6 calls): Grep -> Read(L270+110) -> Read(L800+190) -> Grep -> Read(L560+60) -> Read(L810+80)
- **django__django-11910 C1** (5 calls): codebase-memory-mcp__list_projects -> codebase-memory-mcp__search_graph -> codebase-memory-mcp__get_code_snippet -> Bash -> Bash
- **django__django-11910 C2** (5 calls): graphify__query_graph -> Read(whole) -> Grep -> Read(L805+175) -> Grep
- **django__django-11910 C3** (4 calls): omni__omni_brief -> Read(L274+130) -> Read(L800+182) -> Read(whole)
- **django__django-11910 C6** (3 calls): Bash -> Bash -> Bash
- **django__django-13158 C0** (5 calls): Grep -> Read(L280+80) -> Read(L1770+30) -> Read(L428+100) -> Read(L915+100)
- **django__django-13158 C1** (4 calls): codebase-memory-mcp__list_projects -> codebase-memory-mcp__search_graph -> Bash -> Bash
- **django__django-13158 C2** (5 calls): graphify__query_graph -> Grep -> Read(L428+90) -> Read(L290+70) -> Read(L1775+15)
- **django__django-13158 C3** (5 calls): omni__omni_brief -> Grep -> Read(L285+65) -> Read(L1770+18) -> Read(L428+70)
- **django__django-13158 C6** (3 calls): Bash -> Bash -> Bash
- **django__django-13265 C0** (4 calls): Grep -> Read(L170+70) -> Read(L540+140) -> Read(L1050+180)
- **django__django-13265 C1** (4 calls): codebase-memory-mcp__list_projects -> codebase-memory-mcp__search_graph -> codebase-memory-mcp__get_code_snippet -> Read(L520+720)
- **django__django-13265 C2** (4 calls): graphify__query_graph -> Read(L160+230) -> Read(L509+180) -> Read(L1015+215)
- **django__django-13265 C3** (4 calls): omni__omni_brief -> Read(L180+20) -> Read(L439+200) -> Read(L638+80)
- **django__django-13265 C6** (5 calls): Bash -> Read(L170+30) -> Bash -> Read(L545+137) -> Read(L356+80)
- **django__django-13315 C0** (2 calls): Grep -> Bash
- **django__django-13315 C1** (4 calls): codebase-memory-mcp__list_projects -> codebase-memory-mcp__search_graph -> Bash -> Bash
- **django__django-13315 C2** (6 calls): graphify__query_graph -> Read(L95+105) -> Grep -> Read(L968+20) -> Read(L864+30) -> Read(L912+20)
- **django__django-13315 C3** (3 calls): omni__omni_brief -> Grep -> Read(L95+10)
- **django__django-13315 C6** (3 calls): Bash -> Grep -> Read(L95+10)
- **django__django-13658 C0** (1 calls): Grep
- **django__django-13658 C1** (4 calls): codebase-memory-mcp__list_projects -> codebase-memory-mcp__search_graph -> codebase-memory-mcp__get_code_snippet -> Grep
- **django__django-13658 C2** (3 calls): graphify__query_graph -> Read(L184+232) -> Read(L45+35)
- **django__django-13658 C3** (2 calls): omni__omni_brief -> Read(L186+229)
- **django__django-13658 C6** (2 calls): Bash -> Read(L184+231)
- **django__django-14608 C0** (5 calls): Grep -> Grep -> Read(L285+105) -> Read(L75+75) -> Grep
- **django__django-14608 C1** (4 calls): codebase-memory-mcp__list_projects -> codebase-memory-mcp__search_graph -> Read(L280+150) -> Grep
- **django__django-14608 C2** (4 calls): graphify__query_graph -> Read(L285+100) -> Read(L75+75) -> Grep
- **django__django-14608 C3** (2 calls): omni__omni_brief -> Bash
- **django__django-14608 C6** (5 calls): Bash -> Bash -> Grep -> Grep -> Read(L75+75)
- **matplotlib__matplotlib-23314 C0** (5 calls): Grep -> Grep -> Grep -> Read(L365+100) -> Read(L3015+30)
- **matplotlib__matplotlib-23314 C1** (5 calls): codebase-memory-mcp__list_projects -> codebase-memory-mcp__search_graph -> codebase-memory-mcp__get_code_snippet -> Grep -> Grep
- **matplotlib__matplotlib-23314 C2** (6 calls): graphify__query_graph -> Read(L385+75) -> Grep -> Grep -> Grep -> Read(L3018+12)
- **matplotlib__matplotlib-23314 C3** (3 calls): omni__omni_brief -> omni__omni_read_symbol -> Grep
- **matplotlib__matplotlib-23314 C6** (3 calls): Bash -> Bash -> Bash
- **matplotlib__matplotlib-24265 C0** (2 calls): Read(whole) -> Grep
- **matplotlib__matplotlib-24265 C1** (4 calls): codebase-memory-mcp__list_projects -> codebase-memory-mcp__search_graph -> Read(whole) -> Read(whole)
- **matplotlib__matplotlib-24265 C2** (3 calls): graphify__query_graph -> Read(whole) -> Grep
- **matplotlib__matplotlib-24265 C3** (2 calls): omni__omni_brief -> Read(whole)
- **matplotlib__matplotlib-24265 C6** (2 calls): Bash -> Bash
- **matplotlib__matplotlib-24970 C0** (2 calls): Grep -> Read(L680+70)
- **matplotlib__matplotlib-24970 C1** (4 calls): codebase-memory-mcp__list_projects -> codebase-memory-mcp__search_graph -> Grep -> Read(L683+75)
- **matplotlib__matplotlib-24970 C2** (3 calls): graphify__query_graph -> Grep -> Read(L683+70)
- **matplotlib__matplotlib-24970 C3** (2 calls): omni__omni_brief -> omni__omni_read_symbol
- **matplotlib__matplotlib-24970 C6** (2 calls): Bash -> Read(L683+77)
- **scikit-learn__scikit-learn-11281 C0** (1 calls): Bash
- **scikit-learn__scikit-learn-11281 C1** (4 calls): codebase-memory-mcp__list_projects -> codebase-memory-mcp__search_graph -> Read(L170+265) -> Grep
- **scikit-learn__scikit-learn-11281 C2** (3 calls): graphify__query_graph -> Read(L60+420) -> Grep
- **scikit-learn__scikit-learn-11281 C3** (2 calls): omni__omni_brief -> Read(L170+290)
- **scikit-learn__scikit-learn-11281 C6** (3 calls): Bash -> Read(L170+240) -> Bash
- **scikit-learn__scikit-learn-14092 C0** (3 calls): Grep -> Read(L255+90) -> Read(whole)
- **scikit-learn__scikit-learn-14092 C1** (5 calls): codebase-memory-mcp__list_projects -> codebase-memory-mcp__search_graph -> codebase-memory-mcp__get_code_snippet -> codebase-memory-mcp__get_code_snippet -> codebase-memory-mcp__search_code
- **scikit-learn__scikit-learn-14092 C2** (4 calls): graphify__query_graph -> Grep -> Read(L260+70) -> Read(L940+50)
- **scikit-learn__scikit-learn-14092 C3** (4 calls): omni__omni_brief -> omni__omni_read_symbol -> omni__omni_read_symbol -> Grep
- **scikit-learn__scikit-learn-14092 C6** (3 calls): Bash -> Bash -> Grep
- **scikit-learn__scikit-learn-15512 C0** (1 calls): Read(whole)
- **scikit-learn__scikit-learn-15512 C1** (5 calls): codebase-memory-mcp__list_projects -> codebase-memory-mcp__search_graph -> Read(L33+415) -> Read(L95+95) -> Grep
- **scikit-learn__scikit-learn-15512 C2** (2 calls): graphify__query_graph -> Read(whole)
- **scikit-learn__scikit-learn-15512 C3** (2 calls): omni__omni_brief -> Read(L30+415)
- **scikit-learn__scikit-learn-15512 C6** (2 calls): Bash -> Read(L30+415)
- **scikit-learn__scikit-learn-25638 C0** (3 calls): Grep -> Read(whole) -> Read(L590+380)
- **scikit-learn__scikit-learn-25638 C1** (7 calls): codebase-memory-mcp__list_projects -> codebase-memory-mcp__search_graph -> codebase-memory-mcp__get_code_snippet -> Read(L1+208) -> codebase-memory-mcp__get_code_snippet -> Grep -> Read(L755+150)
- **scikit-learn__scikit-learn-25638 C2** (4 calls): graphify__query_graph -> Grep -> Read(whole) -> Read(L585+290)
- **scikit-learn__scikit-learn-25638 C3** (5 calls): omni__omni_brief -> omni__omni_read_symbol -> Grep -> Read(L585+280) -> Read(L100+110)
- **scikit-learn__scikit-learn-25638 C6** (3 calls): Bash -> Bash -> Bash
- **sympy__sympy-11870 C0** (8 calls): Grep -> Read(L420+610) -> Read(L1740+100) -> Grep -> Read(L420+230) -> Read(L420+40) -> Grep -> Bash
- **sympy__sympy-11870 C1** (8 calls): codebase-memory-mcp__list_projects -> codebase-memory-mcp__search_graph -> codebase-memory-mcp__get_code_snippet -> Bash -> Bash -> Bash -> Bash -> Bash
- **sympy__sympy-11870 C2** (7 calls): graphify__query_graph -> Read(L425+610) -> Read(L1740+90) -> Grep -> Read(L505+135) -> Read(L1066+130) -> Grep
- **sympy__sympy-11870 C3** (12 calls): omni__omni_brief -> omni__omni_read_symbol -> omni__omni_read_symbol -> Grep -> Grep -> Grep -> Grep -> omni__omni_search -> Read(L425+28) -> Read(L1775+46) -> omni__omni_read_symbol -> Bash
- **sympy__sympy-11870 C6** (5 calls): Bash -> Bash -> Bash -> Bash -> Grep
- **sympy__sympy-14317 C0** (4 calls): Grep -> Read(L1830+75) -> Read(L430+65) -> Read(L300+40)
- **sympy__sympy-14317 C1** (4 calls): codebase-memory-mcp__list_projects -> codebase-memory-mcp__search_graph -> Read(L1835+62) -> Read(L435+65)
- **sympy__sympy-14317 C2** (4 calls): graphify__query_graph -> Read(L1855+100) -> Grep -> Read(L300+40)
- **sympy__sympy-14317 C3** (3 calls): omni__omni_brief -> omni__omni_read_symbol -> omni__omni_read_symbol
- **sympy__sympy-14317 C6** (2 calls): Bash -> Bash
- **sympy__sympy-15609 C0** (5 calls): Grep -> Read(L1425+40) -> Grep -> Read(L1725+30) -> Read(L1345+45)
- **sympy__sympy-15609 C1** (3 calls): codebase-memory-mcp__list_projects -> codebase-memory-mcp__search_graph -> Bash
- **sympy__sympy-15609 C2** (5 calls): graphify__query_graph -> Grep -> Grep -> Read(L1340+120) -> Read(L600+40)
- **sympy__sympy-15609 C3** (2 calls): omni__omni_brief -> Bash
- **sympy__sympy-15609 C6** (2 calls): Bash -> Bash
- **sympy__sympy-18087 C0** (5 calls): Grep -> Bash -> Grep -> Grep -> Read(L210+500)
- **sympy__sympy-18087 C1** (9 calls): codebase-memory-mcp__list_projects -> codebase-memory-mcp__search_graph -> Bash -> codebase-memory-mcp__search_graph -> codebase-memory-mcp__get_code_snippet -> Read(L292+170) -> Read(L1837+237) -> Bash -> Bash
- **sympy__sympy-18087 C2** (5 calls): graphify__query_graph -> Grep -> Grep -> Read(L287+175) -> Bash
- **sympy__sympy-18087 C3** (4 calls): omni__omni_brief -> Grep -> Read(L292+175) -> Bash
- **sympy__sympy-18087 C6** (4 calls): Bash -> Bash -> Bash -> Bash
- **sympy__sympy-24909 C0** (1 calls): Read(whole)
- **sympy__sympy-24909 C1** (6 calls): codebase-memory-mcp__list_projects -> codebase-memory-mcp__search_graph -> Read(whole) -> codebase-memory-mcp__get_code_snippet -> Grep -> codebase-memory-mcp__get_code_snippet
- **sympy__sympy-24909 C2** (3 calls): graphify__query_graph -> Read(whole) -> Grep
- **sympy__sympy-24909 C3** (2 calls): omni__omni_brief -> Read(L11+170)
- **sympy__sympy-24909 C6** (2 calls): Bash -> Read(L1+160)

## Provenance

- models: ['claude-sonnet-5-5']
- omni_graph_commit: ['81d5d580749e67851747e9fd01529ca93c5bc8f9', '9af93199f0f7bf691975ce89fbb578457851d6b4']
- C0 instruction sha256 None (~0 tokens)
- C1 instruction sha256 e6f3e0edd45f4c432330d3ab091a111da8b2bb99a3125c845bd61528dcc60c41 (~127 tokens)
- C2 instruction sha256 a2e4405683fd7da7a2222c35afe5de9694e16a084cb7289430f5c73ada4b529d (~124 tokens)
- C3 instruction sha256 11017bda340161e3a0ca1b4a16567e00d720da536909b27d7c14cd1a0cc75b9b (~136 tokens)
- C6 instruction sha256 337815b871905cf298f1c240e5b2b769bc2e860fd4c7705a83f1ee0e1c0c347a (~137 tokens)

## Tools offered to the model (from the CLI init event)

- C0: Bash, Glob, Grep, Read
- C1: Bash, Glob, Grep, Read, mcp__codebase-memory-mcp__check_index_coverage, mcp__codebase-memory-mcp__compare_graphs, mcp__codebase-memory-mcp__delete_project, mcp__codebase-memory-mcp__detect_changes, mcp__codebase-memory-mcp__get_architecture, mcp__codebase-memory-mcp__get_code_snippet, mcp__codebase-memory-mcp__get_file_outline, mcp__codebase-memory-mcp__get_graph_schema, mcp__codebase-memory-mcp__index_repository, mcp__codebase-memory-mcp__index_status, mcp__codebase-memory-mcp__ingest_traces, mcp__codebase-memory-mcp__list_projects, mcp__codebase-memory-mcp__manage_adr, mcp__codebase-memory-mcp__query_graph, mcp__codebase-memory-mcp__search_code, mcp__codebase-memory-mcp__search_graph, mcp__codebase-memory-mcp__trace_path
- C2: Bash, Glob, Grep, Read, mcp__graphify__affected, mcp__graphify__get_community, mcp__graphify__get_neighbors, mcp__graphify__get_node, mcp__graphify__get_pr_impact, mcp__graphify__get_section, mcp__graphify__god_nodes, mcp__graphify__graph_stats, mcp__graphify__import_cycles, mcp__graphify__list_prs, mcp__graphify__query_graph, mcp__graphify__shortest_path, mcp__graphify__triage_prs
- C3: Bash, Glob, Grep, Read, mcp__omni__omni_brief, mcp__omni__omni_commit_knowledge, mcp__omni__omni_feedback, mcp__omni__omni_get, mcp__omni__omni_impact, mcp__omni__omni_ingest_external, mcp__omni__omni_propose_knowledge, mcp__omni__omni_read_symbol, mcp__omni__omni_review_queue, mcp__omni__omni_search, mcp__omni__omni_trace, mcp__omni__omni_write_skill
- C6: Bash, Glob, Grep, Read

Disallowed for every condition: `Edit,MultiEdit,Write,NotebookEdit,WebFetch,WebSearch,Agent,Task,TaskCreate,TaskGet,TaskList,TaskUpdate,TaskOutput,TaskStop,TodoWrite,CronCreate,CronDelete,CronList,DesignSync,EnterWorktree,ExitWorktree,EnterPlanMode,ExitPlanMode,AskUserQuestion,ListAgents,ListMcpResourcesTool,ReadMcpResourceTool,ReadMcpResourceDirTool,McpTaskCheck,Monitor,PowerShell,PushNotification,RemoteTrigger,ReportFindings,ScheduleWakeup,SendMessage,Skill,ToolSearch`
Agent env: {'ENABLE_TOOL_SEARCH': 'false'}

## Instruction texts (CLAUDE.md written into the workspace, verbatim)

### C0

Source: none

(no CLAUDE.md)

### C1

Source: C3's workflow template with codebase-memory-mcp v0.12.1 tool names (search_graph query, get_code_snippet, trace_path, query_graph); the verbatim upstream reminder in arena_instructions/upstream/C1.md got 0 MCP calls in smoke2_v2

sha256 `e6f3e0edd45f4c432330d3ab091a111da8b2bb99a3125c845bd61528dcc60c41`

````markdown
Before using Grep, Glob, or Read, call `search_graph` once with a concise `query` containing the core symptom, key symbols, and any error strings. Inspect candidate functions with `get_code_snippet` (or `Read` with the exact `offset`/`limit` line range from the search results) rather than reading whole files. Use `trace_path` or `query_graph` to trace callers/callees or expand candidates instead of broad `Grep` scans. Fall back to `Grep`/`Read` only to verify details not covered by codebase-memory-mcp.
````

The server also returns MCP `instructions` at initialize; Claude Code adds them to the system prompt:

> Graph first: search_graph for symbols, trace_path for relationships, get_code_snippet for source, query_graph for multi-hop, and get_architecture for overview. Use search_code/grep for literals or coverage gaps. The session project's index auto-refreshes; re-index others. Check cited-path coverage; paginate.

### C2

Source: C3's workflow template with graphifyy 0.9.126 MCP tool names (query_graph question, get_node, get_neighbors, shortest_path); the verbatim upstream antigravity-rules.md block in arena_instructions/upstream/C2.md got 0 MCP calls in smoke2_v2

sha256 `a2e4405683fd7da7a2222c35afe5de9694e16a084cb7289430f5c73ada4b529d`

````markdown
Before using Grep, Glob, or Read, call `query_graph` once with a concise `question` containing the core symptom, key symbols, and any error strings. Inspect candidate symbols with `get_node` (or `Read` with the exact `offset`/`limit` line range from the graph results) rather than reading whole files. Use `get_neighbors` or `shortest_path` to trace callers/callees or expand candidates instead of broad `Grep` scans. Fall back to `Grep`/`Read` only to verify details not covered by Graphify.
````

### C3

Source: task specification (OmniGraph general workflow instruction)

sha256 `11017bda340161e3a0ca1b4a16567e00d720da536909b27d7c14cd1a0cc75b9b`

````markdown
Before using Grep, Glob, or Read, call `omni_brief` once with `workspace_path`, `intent="debug"`, and a concise query containing the core symptom, key symbols, and any error strings. Inspect candidate functions with `omni_read_symbol` (or `Read` with the exact `offset`/`limit` line range from the brief) rather than reading whole files. Use `omni_impact`, `omni_trace`, or `omni_search` to trace callers/callees or expand candidates instead of broad `Grep` scans. Fall back to `Grep`/`Read` only to verify details not covered by OmniGraph.
````

### C6

Source: C3's instruction rewritten for the omni-cli Bash helper (brief, read-symbol, impact, search); no MCP server

sha256 `337815b871905cf298f1c240e5b2b769bc2e860fd4c7705a83f1ee0e1c0c347a`

````markdown
Before using Grep, Glob, or Read, run `omni-cli brief "<concise query containing the core symptom, key symbols, and any error strings>"` once with the Bash tool. Inspect candidate functions with `omni-cli read-symbol <node id>` (or `Read` with the exact `offset`/`limit` line range from the brief) rather than reading whole files. Use `omni-cli impact <node id>` or `omni-cli search "<text>"` to trace callers/callees or expand candidates instead of broad `Grep` scans. Fall back to `Grep`/`Read` only to verify details not covered by OmniGraph.
````

