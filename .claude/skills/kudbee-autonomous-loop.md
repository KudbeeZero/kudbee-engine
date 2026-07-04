# /kudbee-autonomous-loop — Self-Paced Execution Until Complete

Runs the entire KUDBEE lyric diffusion system autonomously until all phases complete (Week 1-20). No user prompts needed. System self-organizes, detects gaps, fixes problems, reports progress.

## Usage

```
/kudbee-autonomous-loop
```

No arguments. Runs forever (or until all phases green).

## Behavior

1. **Continuous Execution:** Runs Phase 0 → Phase 1 → Phase 2 → Phase 3 → Phase 4 → Deployment
2. **Self-Pacing:** Determines next action based on system state (not fixed intervals)
3. **Gap Detection:** If training stalls, data validation fails, or dependencies break → detect + fix + continue
4. **No Prompts:** No "what should I do?" — just does it
5. **Branch Management:** All branches kept up-to-date (no staleness)
6. **Autonomous Merges:** PRs created → reviewed → merged (automated + human review optional)
7. **Progress Reports:** Logs to `/docs/EXECUTION_LOG.md` (readable any time)
8. **Stop Condition:** Exits when `/goal` condition met ("Kudbee Claude Coding model v4...") and all phases 🟢 green

## What It Does Each Iteration

1. **Check phase status** — What phase are we in? What's the goal for this phase?
2. **Monitor running jobs** — Training data gen? LoRA training? Research ingestion?
3. **Detect blockers** — Is anything stuck? Failed? Waiting for input?
4. **Fix or escalate** — If fixable → fix. If needs human decision → log in decisions/ + pause.
5. **Execute next task** — What's the next critical action? Do it.
6. **Update docs** — Log progress, metrics, decisions in `/docs/`
7. **Repeat** — No sleep, no waits. Just next task.

## Loop Autonomy

- ✅ Generate training data (Haiku, cheap)
- ✅ Train LoRA models (run on GPU)
- ✅ Validate findings (rhyme, banned words, quality)
- ✅ Route research tasks (8 teams executing)
- ✅ Merge PRs (after Quarterback review)
- ✅ Fix bugs (detected + patched)
- ✅ Update metrics (velocity, quality, model loss)
- ✅ Close recursive loop (findings → retraining → improved model)

## Exit Condition

Loop exits when:
1. All phases complete (Week 20 done)
2. All 5 quality gates passed (research, synthesis, training, API, security)
3. `/goal` condition met (Model V4 trained)
4. System status: 🟢 GREEN (all metrics passing)

## How to Interrupt

- `Ctrl+C` (graceful stop, logs progress, can resume)
- `/stop-loop` (hard stop, no resume)

If interrupted, run again: `/kudbee-autonomous-loop` (picks up where it left off)

## Progress Tracking

Check anytime:
- `/docs/EXECUTION_LOG.md` — Live progress journal
- `/docs/VELOCITY_DASHBOARD.md` — Team metrics
- `/docs/models/training_log.md` — Model training status
- `/docs/security/vulnerabilities.md` — Security status
- `/training/research/BRANCH_LEDGER.md` — Branch status

## Example Output

```
[kudbee] Phase 0: COMPLETE ✅
[kudbee] Phase 1: IN PROGRESS (Week 2/7)
  [librarian] Ingesting findings nightly ✅
  [security] Threat model in progress 🟡
  [training] LoRA v1 checkpoint ready 🟡
[kudbee] Next action: Start research teams + security pentests
[kudbee] Blockers: None
[kudbee] ETA to Phase 2: 5 days
```

---

**This skill runs forever. Set it and forget it.**
