# G.U.I.D.E. State: Module 4

**Current Stage:** Finish (7/7)

## Stages
- [x] 1. Start
- [x] 2. Requirements (Discover)
- [x] 3. User stories (Discover) — skipped: not requested for this module
- [x] 4. Execution plan (Discover)
- [x] 5. Code generation plan (Build)
- [x] 6. Code and test run (Build)
- [x] 7. Finish (Deploy)

## Module scope
Fill in `decide_claim()` in `claim_rules.py` with three claim-decision rules: FIN-001 (meal limit by grade), FIN-003 (30-day deadline), and FIN-008 (duplicate detection).

## Completion summary
- Implemented `decide_claim()` with all three business rules
- All 11 unit tests in test_module4.py passed
- Full test suite (all modules) passed
- Code uses pure Python: no AI, no files, no database, no clock
- Duplicate detection uses O(1) set lookup with normalized vendors
- Decision priority: FIN-008 > FIN-003 > manager_review > AUTO-001
