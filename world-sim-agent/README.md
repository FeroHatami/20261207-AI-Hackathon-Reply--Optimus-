# World-Sim agent

An agent that enters a company with no access and no documentation, gets access through the helpdesk, watches six unconnected systems for about 900 simulated days, remembers what it learns, and turns that memory into a Python automation `run(w, params)` and a process map.

## Read this first: what is real and what is a stand-in

**Nothing in this folder has run against the a4sx World-Sim.** We had no connection details, no `run(w, params)` documentation and no Semvec access. So the whole pipeline was built behind thin adapters and run against a company we wrote ourselves (`wsa/standin/`), modelled on the mechanics in the brief. Every result file and the report page carry a STAND-IN label.

| Part | State |
|---|---|
| Access agent, collectors, parsers, archive, digest, hypothesis ledger, knowledge, automation writer with preflight, process map, comparison, live runner with crash recovery, report page | Finished and run end to end against the stand-in |
| KPI improvement, memory effect, map score | Measured **only in the stand-in**, by our own oracle. Not evidence of what the real oracle will say |
| World-Sim connection (`RealWorldSimAdapter` in `wsa/adapters.py`) | Stub. Needs the organisers' interface |
| Semvec (`SemvecMemory` in `wsa/memory.py`) | Stub. Memory currently lives in a local SQLite file with the same four calls |
| The object `w` passed to `run` | Assumed: `w.read(system, resource)`, `w.act(system, action, **kw)`, `w.date`, called once per simulated day. Only two inner helpers in the generated function touch `w` |
| Parsers | Written for the stand-in's six formats. Real formats will differ; raw text is always archived so parsers can be fixed and re-run |
| Pocket oracle (`wsa/twin.py`) | Reuses the stand-in's engine with parameters learned from memory. Its structure is right by construction here; for the real simulation it would have to be rebuilt |

## Run it

```bash
python3 -m wsa.pipeline
```

About one minute, Python 3 standard library only. It runs the agent twice (memory on, memory off), then writes:

- `out/memory_on/automation.py`: the deliverable `run(w, params)`, imports inside the function
- `out/memory_on/process_map.md` and `.json`: the process map, built from memory only
- `out/comparison.json`: with memory against without memory
- `out/report.html`: one page drawn from these files
- `out/memory_off/...`: the same for the agent without memory

```bash
python3 -m wsa.live --standin
```

The loop for the day itself, shown here on the stand-in's fast clock. It observes continuously and every 90 simulated days rewrites `out/live/automation.py`, `process_map.md` and `status.json` (confirmed claims, rules on, pocket-oracle prediction, preflight). So there is always something to hand in. It commits every cycle; started again with the same folder it resumes, and history lost while it was down is recorded as a gap in the map.

```bash
python3 -W ignore -m unittest discover -s tests
```

12 tests: parsers for all formats, 60-day forgetting, the `run` contract (imports inside, survives any `w` and any `params`, keeps no state, does not repeat actions), preflight, crash and resume, live runner, end to end with and without memory.

Before hand-in, `automation.preflight` checks the generated function: only a docstring and `run` in the module, no import outside it, standard library only, no global state, and no exception on seven useless worlds (`w` is `None`, every access raises, reads return broken JSON, and so on). The result is in `result.json` and on the report page.

## The idea

1. **Memory is compiled into a function that keeps no state.** The oracle runs `run` without us, so the knowledge is written into the function body. Each day it works out from the company's own systems what is already done, which makes it safe to fork.
2. **Claims are registered before they are tested.** The agent writes down a claim with a prediction about data that does not exist yet ("the lab will be slow again around day 560"). Only claims whose prediction came true may switch on a rule.
3. **A pocket oracle.** Before asking the real oracle, the agent forks its own model of the company with and without the automation, picks settings, and drops rules that do not help.
4. **Every claim carries its evidence days** and a flag for "older than the systems still remember". That flag is the memory effect made visible: the yearly lab slowdown cannot be seen in any 60-day window.

## Stand-in results (last run, 900 days observed, 12 forks of 180 days)

| | With memory | Without memory |
|---|---|---|
| Claims confirmed on later data | 10 | 0 |
| Rules switched on | CoA request ahead of delivery, stock build before slow lab periods (triggered by date and by the HR mail), first-expired-first-out | none |
| On-time delivery, change | +23.9 points (std. error 3.3) | 0 |
| Days in quarantine, change | -0.77 | 0 |
| Scrap, change | -39 kg (std. error 196, so no clear change) | 0 |
| Forks where the automation helped | 12 of 12 | 0 of 12 |
| True mechanics found in the map | 18 of 18 | 5 of 18 |
| Preflight of the generated function | 13 of 13 checks | 13 of 13 checks (the function does nothing) |

The pocket oracle predicted the direction and the choice of rules correctly but underestimated the on-time gain (+10.6 predicted, +23.9 measured).

Without memory the agent does nothing, on purpose: with only the last 60 days it can propose three links but cannot test any of them, and untested claims do not switch on rules.

## When real access arrives

1. Fill in `RealWorldSimAdapter` (`now`, `wait_until`, `helpdesk_request`, `helpdesk_status`, `resources`, `read`).
   Then `wsa.live.live(adapter, "out/live", until_day=900)` is the loop for the whole day.
2. Start the recorder at once: `record(RealWorldSimAdapter(...), "out/raw.sqlite", systems)` in `wsa/recorder.py`. It stores raw text only and needs no parser. The systems forget after about 30 real minutes, so every minute without it is lost for good.
3. Adjust the helpdesk hints in `wsa/access.py` and the parsers in `wsa/parsers.py` to the real formats; re-parse from the raw archive.
4. Fill in `SemvecMemory` (`remember`, `recall`, `wipe`, `count`).
5. Adjust the two helpers `read` and `act` in the template in `wsa/automation.py` to the real `w`, and the rule actions to what the real company allows.

## Layout

`wsa/standin/company.py` stand-in company · `wsa/standin/oracle.py` stand-in oracle and map score · `wsa/adapters.py` world adapters · `wsa/access.py` helpdesk · `wsa/collect.py`, `wsa/recorder.py`, `wsa/parsers.py`, `wsa/archive.py` observation · `wsa/memory.py` memory · `wsa/digest.py` 10-day pattern records · `wsa/hypotheses.py` claim ledger · `wsa/knowledge.py` consolidation · `wsa/automation.py` writer for `run` · `wsa/twin.py` pocket oracle · `wsa/processmap.py` map · `wsa/pipeline.py` end to end · `wsa/live.py` loop for the day, with checkpoints and resume · `wsa/report.py` report page · `PLAN.md` the plan
