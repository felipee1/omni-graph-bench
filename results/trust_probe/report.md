# Trust-first probe: before (committed rows) vs after (trust-first directive, OmniGraph v1.3.2)

| task | cond | run | total tokens | non-cached | turns | MCP | Grep/Glob | Reads (whole) | accuracy | tool sequence |
|---|---|---|---|---|---|---|---|---|---|---|
| django__django-13158 | C0 | before | 34,787 | 11,942 | 6 | 0 | 1 | 4 (0) | File@5 1, Func@5 1 | Grep > Read(L280+80) > Read(L1770+30) > Read(L428+100) > Read(L915+100) |
| django__django-13158 | C0 | after | 33,202 | 10,130 | 5 | 0 | 1 | 3 (0) | File@5 1, Func@5 1 | Grep > Read(L428+90) > Read(L280+80) > Read(L1770+20) |
| django__django-13158 | C1 | before | 102,389 | 8,402 | 5 | 2 | 0 | 0 (0) | File@5 1, Func@5 1 | codebase-memory-mcp__list_projects > codebase-memory-mcp__search_graph > Bash > Bash |
| django__django-13158 | C1 | after | 109,534 | 16,946 | 11 | 10 | 0 | 0 (0) | File@5 1, Func@5 1 | codebase-memory-mcp__list_projects > codebase-memory-mcp__search_graph > codebase-memory-mcp__trace_path > codebase-memory-mcp__get_code_snippet > codebase-memory-mcp__get_code_snippet > codebase-memory-mcp__get_code_snippet > codebase-memory-mcp__search_graph > codebase-memory-mcp__get_code_snippet > codebase-memory-mcp__get_code_snippet > codebase-memory-mcp__search_code |
| django__django-13158 | C2 | before | 58,231 | 6,939 | 6 | 1 | 1 | 3 (0) | File@5 1, Func@5 1 | graphify__query_graph > Grep > Read(L428+90) > Read(L290+70) > Read(L1775+15) |
| django__django-13158 | C2 | after | 64,793 | 12,751 | 6 | 2 | 1 | 2 (0) | File@5 1, Func@5 1 | graphify__query_graph > graphify__get_neighbors > Grep > Read(L285+75) > Read(L428+80) |
| django__django-13158 | C3 | before | 68,589 | 21,837 | 6 | 1 | 1 | 3 (0) | File@5 1, Func@5 1 | omni__omni_brief > Grep > Read(L285+65) > Read(L1770+18) > Read(L428+70) |
| django__django-13158 | C3 | after | 68,308 | 11,544 | 6 | 2 | 1 | 2 (0) | File@5 1, Func@5 1 | omni__omni_brief > omni__omni_impact > Grep > Read(L285+65) > Read(L420+80) |
| T2 | C0 | before | 95,476 | 31,307 | 7 | 0 | 3 | 3 (1) | svc 1.00, file 1.00, func 0.92, complete | Grep > Read(whole) > Grep > Read(L225+215) > Read(L40+70) > Grep |
| T2 | C0 | after | 89,991 | 30,106 | 8 | 0 | 4 | 3 (0) | svc 1.00, file 1.00, func 0.92, complete | Grep > Read(L1+130) > Read(L230+200) > Grep > Grep > Read(L65+45) > Grep |
| T2 | C1 | before | 252,228 | 35,167 | 13 | 2 | 5 | 5 (1) | svc 1.00, file 1.00, func 0.92, complete | codebase-memory-mcp__list_projects > codebase-memory-mcp__search_graph > Grep > Grep > Read(L1+130) > Read(L50+70) > Read(L535+35) > Grep > Read(whole) > Read(L225+216) > Grep > Grep |
| T2 | C1 | after | 202,694 | 35,524 | 14 | 5 | 3 | 5 (1) | svc 1.00, file 1.00, func 1.00, complete | codebase-memory-mcp__list_projects > codebase-memory-mcp__search_graph > codebase-memory-mcp__trace_path > codebase-memory-mcp__trace_path > codebase-memory-mcp__search_code > Grep > Read(L1+120) > Grep > Read(L200+240) > Read(L68+45) > Read(L535+35) > Read(whole) > Grep |
| T2 | C2 | before | 79,964 | 21,683 | 7 | 1 | 2 | 3 (1) | svc 1.00, file 0.89, func 1.00, incomplete | graphify__query_graph > Grep > Grep > Read(L1+120) > Read(L65+60) > Read(whole) |
| T2 | C2 | after | 97,388 | 18,505 | 7 | 1 | 2 | 3 (1) | svc 1.00, file 0.89, func 1.00, incomplete | graphify__query_graph > Grep > Read(L1+120) > Read(L55+70) > Grep > Read(whole) |
| T2 | C3 | before | 123,852 | 27,166 | 8 | 2 | 2 | 3 (0) | svc 1.00, file 0.89, func 1.00, incomplete | omni__omni_brief > omni__omni_impact > Grep > Read(L1+120) > Read(L70+50) > Read(L220+210) > Grep |
| T2 | C3 | after | 175,489 | 27,588 | 10 | 3 | 4 | 0 (0) | svc 1.00, file 0.89, func 1.00, incomplete | omni__omni_brief > omni__omni_impact > omni__omni_impact > Grep > Grep > Bash > Grep > Grep > Bash |
| T3 | C0 | before | 70,713 | 24,186 | 9 | 0 | 4 | 4 (3) | svc 1.00, file 1.00, func 1.00, complete | Grep > Grep > Grep > Read(L220+500) > Read(whole) > Read(whole) > Read(whole) > Grep |
| T3 | C0 | after | 87,583 | 26,993 | 6 | 0 | 2 | 3 (2) | svc 1.00, file 1.00, func 1.00, complete | Grep > Read(L340+420) > Read(whole) > Read(whole) > Grep |
| T3 | C1 | before | 184,878 | 24,080 | 11 | 2 | 3 | 5 (2) | svc 1.00, file 1.00, func 1.00, complete | codebase-memory-mcp__list_projects > codebase-memory-mcp__search_graph > Grep > Read(L370+60) > Read(L655+100) > Read(whole) > Read(whole) > Grep > Grep > Read(L200+42) |
| T3 | C1 | after | 196,761 | 20,870 | 11 | 4 | 3 | 3 (1) | svc 1.00, file 1.00, func 1.00, complete | codebase-memory-mcp__list_projects > codebase-memory-mcp__search_graph > codebase-memory-mcp__trace_path > codebase-memory-mcp__search_code > Grep > Read(whole) > Read(L370+70) > Read(L53+103) > Grep > Grep |
| T3 | C2 | before | 114,061 | 24,749 | 7 | 1 | 2 | 3 (1) | svc 1.00, file 1.00, func 1.00, complete | graphify__query_graph > Grep > Read(L375+355) > Read(whole) > Read(L50+100) > Grep |
| T3 | C2 | after | 114,082 | 25,072 | 8 | 2 | 2 | 3 (2) | svc 1.00, file 1.00, func 1.00, complete | graphify__query_graph > graphify__get_neighbors > Grep > Read(whole) > Read(whole) > Read(L375+360) > Grep |
| T3 | C3 | before | 109,077 | 19,202 | 8 | 2 | 2 | 3 (2) | svc 1.00, file 0.86, func 1.00, incomplete | omni__omni_brief > omni__omni_impact > Grep > Read(whole) > Read(whole) > Read(L320+420) > Grep |
| T3 | C3 | after | 119,197 | 24,055 | 9 | 3 | 2 | 3 (2) | svc 1.00, file 1.00, func 1.00, complete | omni__omni_brief > omni__omni_impact > omni__omni_impact > Grep > Read(whole) > Read(whole) > Read(L370+60) > Grep |
