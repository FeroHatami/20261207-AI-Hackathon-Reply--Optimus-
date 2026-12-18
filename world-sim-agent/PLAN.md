# Implementation plan: World-Sim agent

Written 7 December 2026. Read `CHALLENGE.md` first. This plan covers the whole solution, the order of work, and what is different about our approach.

## 0. Starting position

- Nothing from the organisers is in the project folder: no World-Sim endpoint, no `run(w, params)` documentation, no Semvec access, no template assignment. The user has been asked for it.
- Until it arrives, everything is built behind two thin adapters (`WorldAdapter`, `MemoryAdapter`) and exercised against a **stand-in company that we wrote ourselves** (`wsa/standin/`). The stand-in copies the mechanics the brief names for `nordbrot`: quarantine until lab release, CoA blocks, expired-stock write-offs, 60 days of history, six systems in different formats, a helpdesk that rejects requests.
- **Stand-in results are not World-Sim results.** Every output file produced against the stand-in carries the label `STAND-IN`.

## 1. The idea (what makes it different)

Most teams will log everything and ask a language model for an automation at the end. We do four things differently:

1. **Memory is compiled, not consulted.** The oracle runs `run(w, params)` without us and without our memory. So the agent writes what it learned into the automation itself: the calendar of slow lab periods, the supplier risk table, the meaning of the HR mail that announces reduced lab staffing. The automation keeps no state of its own; each day it works out what it has already done from the company's systems. That makes it safe to fork.
2. **Hypotheses are registered before the data exists.** When the agent sees a pattern it writes down a prediction about a future period ("the lab will be slow again around day-of-year 196 to 226"). Only predictions that later come true switch on a rule in the automation. This is the brief's "test hypotheses against new data", done as a ledger with dates.
3. **A pocket oracle.** The agent fits a small model of the company from its memory and forks that model itself, with and without the automation, to choose settings, drop rules that do not help, and predict the KPI delta before the real oracle is asked. If teams get few or no oracle runs, this is our only pre-check.
4. **Every claim carries its age.** Each fact in the process map states the day range of its evidence and whether that evidence is older than what the systems still hold. The memory effect is then visible claim by claim: the map built without memory simply lacks those lines.

The process flow itself is not hard-coded. It is discovered from the event stream by linking records of the same lot, purchase order or customer order across systems and counting which activity follows which (process mining, kept simple).

## 2. Parts

| # | Part | File | What it does |
|---|---|---|---|
| 1 | World adapter | `wsa/adapters.py` | `now`, `wait_until`, `helpdesk_request`, `helpdesk_status`, `resources`, `read`. One implementation for the stand-in, one stub for the real World-Sim. |
| 2 | Raw recorder | `wsa/recorder.py` | Stores every readable resource unparsed. Needs only `read`. **First thing to run against the real simulation.** |
| 3 | Access agent | `wsa/access.py` | Files helpdesk requests, reads each rejection for hints (role, approver, cost centre, prerequisite), retries, and stores each rule as process knowledge. |
| 4 | Parsers and collectors | `wsa/parsers.py`, `wsa/collect.py` | One parser per system format (JSON, CSV with two dialects, two log formats, mailbox). Collectors run every few simulated days, de-duplicate, and record gaps. |
| 5 | Raw archive | `wsa/archive.py` | SQLite. Compressed raw snapshots plus normalised events. Independent of the memory layer; used for audit and for rebuilding memory if Semvec fails. |
| 6 | Memory | `wsa/memory.py` | `remember` / `recall` of patterns with text, data and evidence day range. Local SQLite implementation now, Semvec stub with the same interface. **Off switch**: with memory off the agent keeps nothing between cycles and reasons only over what the systems still hold at the end. |
| 7 | Digest | `wsa/digest.py` | Turns each 10-day slice of events into one pattern record: lab throughput, quarantine times, supplier CoA blocks, write-offs, late orders, cross-system links, and directly-follows counts. Looks back at most 60 days, in both modes. |
| 8 | Hypothesis ledger | `wsa/hypotheses.py` | Proposes, registers predictions, tests them when the target period arrives, marks confirmed / refuted / untested. |
| 9 | Knowledge | `wsa/knowledge.py` | Consolidates memory into one structure used by the map, the twin and the automation. |
| 10 | Process map | `wsa/processmap.py` | JSON, Markdown with a Mermaid diagram, built only from memory. |
| 11 | Pocket oracle | `wsa/twin.py` | Company model with parameters learned from memory; runs the automation in it. |
| 12 | Automation writer | `wsa/automation.py` | Writes `out/.../automation.py` containing `run(w, params)` with all imports inside the function and the knowledge embedded. |
| 13 | Stand-in oracle | `wsa/standin/oracle.py` | Forks the stand-in company with and without the automation, reports KPI deltas, scores the map against the stand-in's true mechanics. |
| 14 | Pipeline and comparison | `wsa/pipeline.py` | End-to-end run; with-memory versus without-memory comparison. |
| 15 | Tests | `tests/` | Parsers, retention, `run` contract (imports inside, no crash on an empty world, idempotent), end-to-end smoke. |
| 16 | Interface (last) | `wsa/report.py` | One HTML page generated from the real output files. |
| 17 | Live runner | `wsa/live.py` | The loop for the day: observes continuously, rewrites the deliverables at every checkpoint, commits every cycle and resumes after a crash. |
| 18 | Preflight | `wsa/automation.py` (`preflight`) | Checks the generated function before hand-in: imports inside, standard library only, no state, never raises on a useless `w` or `params`. |

## 3. Order of work

1. Stand-in company and its oracle (needed to test anything).
2. Adapter, recorder, access agent, parsers, collectors, archive.
3. Memory with off switch, digest.
4. Hypothesis ledger, knowledge, process map.
5. Automation writer, twin, tests.
6. End-to-end run and memory comparison; check viability.
7. Interface.

**When real access arrives, stop and do this first:** fill in `RealWorldSimAdapter.read` and start `python3 -m wsa.recorder`. Each system forgets after 30 real minutes; the recorder needs no parsing and no memory, so it can run within minutes. Then adapt the parsers to the real formats while it records.

## 4. Assumptions that the organisers' material may overturn

- `run(w, params)` is called once per simulated day. In the stand-in, `w` offers `w.read(system, resource)` and `w.act(system, action, **kw)`. The real `w` is unknown; the automation touches `w` only through two small inner functions so the mapping can be changed in one place.
- The actions the stand-in allows (prioritise a lab sample, create a purchase order, send a mail, set the picking rule) are our guess at what a real automation may do.
- The KPIs follow the brief's examples: quarantine lead time, first-pass QC, on-time delivery, scrap.
- Semvec is treated as a store for text patterns with metadata. The local memory has the same shape.
- No language model is used in the loop. Collection, digest and hypothesis tests are code, which costs nothing per simulated day. A model can be added for labelling unknown mail types; the hook is marked in `parsers.py`.

## 5. Done means

The pipeline runs end to end against the stand-in; `run(w, params)` exists with imports inside; the process map is generated from memory; the with/without-memory comparison is produced; the final report separates what is finished, what is proven only against the stand-in, and what needs the organisers' interfaces.

## 6. Changes after the first end-to-end run (7 December 2026)

Found while checking viability and while auditing the result against `CHALLENGE.md`:

- **Stand-in noise.** One random stream made the two forks drift apart and random supplier rejects dominated scrap. Demand now has its own random stream, scrap counts only the company's own losses (expired stock and failed batches; supplier rejects are reported separately), the pocket oracle uses 6 seeds, the stand-in oracle 12 forks with standard errors.
- **Year-end lab slowdown** was only "proposed" after that change. The slow-lab threshold was lowered and a further claim was added: the HR notice itself returns at the same time each year.
- **Planning was missing from the process flow.** The digest now links the MRP snapshot to the purchase order that follows it ("near reorder point") and the production plan to the open customer order ("open on plan").
- **Claim wording** carries the counts seen so far, not those at proposal time.
- **Crash safety** (risk 9.1 in `CHALLENGE.md`): archive and memory are committed every cycle, the agent's bookkeeping is stored with them, and a restarted agent resumes. Part 17 above.
- **Preflight** (part 18) found one real defect: `run` raised when `params` was not a dict. Fixed.
- **Agent no longer imports system names from the stand-in.** It uses only the names the helpdesk gave it.
- **Never proposed:** "expired lots were never released by the lab". The stand-in data does not support it (lots expire after release, from over-stock), so the agent rightly does not claim it.

Still open, and why: see the README table. All of it waits for the organisers' interfaces.
