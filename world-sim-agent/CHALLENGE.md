# Learn the Operation (World-Sim): challenge write-up

This file is the starting point for a new working session on this project. It explains the challenge, what has to be delivered, how it is judged, what is still unknown, and how we want to work.

- **Hackathon:** AI Hackathon, 7 December 2026, held in a software consulting office (no hardware).
- **Challenge:** "Hackathon Challenge 4: Learn the Operation (World-Sim)", dated 2026-11-23, written by Johannes.
- **Field on the challenge landscape:** Engineering, marked "seeking co-founder". No customer company owns this challenge.
- **Original brief:** `brief/Agentic_Company_learning.docx` (a copy; the source is in `Challenges/Engineering_manufacturing_RD/Agentic_learning_company_processes/`).
- **This project is separate** from the robotics project in `APP/robot-cell-app`. The two share nothing.

Everything under "What the brief says" comes from the brief. Everything under "Our reading" and later is our own analysis and is marked as such. Where the brief is silent, this file says so instead of guessing.

---

## 1. The challenge in one paragraph

An agent is sent into a living, simulated company. Nobody gives it a task list, documentation or access. It has to get access by itself, watch the company run for about two and a half simulated years, work out how the processes really function across several unconnected systems, remember what it learned long after the systems have forgotten it, and finally write an automation that measurably improves the company.

## 2. Why this problem exists (from the brief)

- In real companies, process knowledge is scattered: part in the ERP, part in the MES, a lot in mails and in people's heads.
- Systems keep only recent history, so the reason behind a rule is often lost.
- A new employee needs months to understand how things really run.
- Research benchmarks such as TheAgentCompany (CMU) and CEO-Bench (Princeton) test agents in simulated companies, but mostly on short, well-defined tasks. This challenge goes further: there is no task list, only a running operation the agent has to understand by itself.

## 3. The world: a4sx World-Sim (from the brief)

Each team gets its own simulated company in **a4sx World-Sim**, provided by **crossVault**, the company behind the a4sx tooling for coding-agent sessions.

| Property | What the brief says |
|---|---|
| Systems | ERP, MES, warehouse, planning, mail, and lab/quality. They are separate and do **not** share a data model. |
| Time | One simulated day takes 30 seconds of real time. |
| Length | A hackathon day of about 7.5 hours is roughly 900 simulated days, about two and a half years of operations. |
| System memory | Each system keeps only about 60 days of history. Anything older is known only to the agent. |
| Data formats | Deliberately inconsistent: JSON, logs, CSV and a mailbox. |

The brief calls the short system memory **the core of the challenge**: after a few hours, most of what happened is gone from the systems, and an agent that has not stored it cannot see long-term patterns.

### Company templates

There is no pharma company template yet. Two existing templates come closest to GMP (good manufacturing practice):

| Template | GMP-like mechanics |
|---|---|
| `nordbrot` | Incoming goods stay in quarantine until a lab test releases them; CoA (certificate of analysis) blocks; write-offs for expired stock. |
| `farbwerk` | Reactor batches; QC deviations; compliance limits. |

According to crossVault, a dedicated pharma world can be built on request.

## 4. The task (from the brief)

The agent starts like a new employee: no access, no documentation, no onboarding. Four stages:

1. **Get access.** It requests system access through the company's helpdesk. Some requests are rejected, and the agent has to work out why and what to ask for instead.
2. **Observe.** It reads along in the systems and the mailbox over many simulated months.
3. **Understand.** It detects bottlenecks and quality problems and how they connect across systems.
4. **Automate.** It writes an automation as a Python function `run(w, params)`.

### The role of memory

Process knowledge builds up across systems, mails and months. The brief names **Semvec** as the memory layer: it stores what a given mail means, which access is needed for what, and which failure patterns keep coming back, long after the systems have discarded the data.

### Ideas the brief offers as inspiration (not requirements)

- Treat rejected helpdesk requests as knowledge: "QC data needs approval from the quality lead" is itself part of the process.
- Link events across systems: a CoA block in the lab, a delay in the MES and an angry customer mail may be one story.
- Store patterns, not raw data: "quarantine time doubles when lab staff are on holiday" beats thousands of log lines.
- Let the agent test its hypotheses against new data before it commits to an automation.

## 5. Deliverables (from the brief)

1. **The automation**: a Python function `run(w, params)`.
2. **A process map** that the agent generates from its own memory.

## 6. How it is judged (from the brief)

| Metric | How it is measured |
|---|---|
| **KPI delta** | The evaluation oracle forks the company and runs it with and without the automation. Example KPIs: quarantine lead time, first-pass QC, on-time delivery, scrap. The signed receipt is the proof. |
| **Memory effect** | The same agent without Semvec, after the same observation period. |
| **Process map quality** | Compared against the jury's knowledge of the template. |

## 7. Pitfalls the brief warns about

- The systems are deliberately inconsistent (JSON, logs, CSV, mailbox). Plan for parsing early.
- Imports belong **inside** the `run` function, otherwise it fails at runtime.

## 8. Open questions listed in the brief itself

The brief ends with questions its author had not yet answered. They may have been settled since; ask the organisers on the day.

- Which world do teams get: `nordbrot`, `farbwerk`, or a purpose-built pharma world?
- How much LLM budget does each team get for about 900 simulated days?
- Do teams get oracle runs during the hackathon, or only at the end?

---

## 9. Our reading (analysis, not from the brief)

### 9.1 What follows from the numbers

- 60 days of system history at 30 seconds per day is **30 minutes of real time**. Any system the agent has not read for 30 minutes has lost data for good.
- So collection must start early and run continuously. Every minute spent before the first collector is running is two simulated days that may never be seen. Getting access quickly matters more than getting the analysis right at first.
- 900 simulated days is too much to push through a language model line by line. The LLM budget question in section 8 decides how often the agent can "think". A sensible default is cheap, code-based collection all the time and LLM reasoning only at intervals or on notable events.
- The run is effectively one-shot. If the collector crashes for an hour, 120 simulated days are gone and cannot be replayed (unless the organisers allow a restart; unknown).

### 9.2 What each metric rewards

- **KPI delta** rewards an automation that changes a real number in the forked company. An insight that is correct but does not move a KPI scores nothing here. The automation has to be safe to run unattended, because the oracle runs it without us.
- **Memory effect** is a comparison against the same agent without Semvec. This means the solution must be built so that memory can be switched off, and so that the difference is visible. Findings that depend on history older than 60 days are exactly what the no-memory agent cannot produce, so those are the ones to aim for.
- **Process map quality** is checked against what the jury knows about the template. The map should be generated from the agent's memory (the brief says so), cover all six systems, and show the links between them, including access rules learned from helpdesk rejections.

### 9.3 What a complete end-to-end solution contains

A solution is only complete when all of the following exist and work together:

1. **Access agent**: files helpdesk requests, reads rejections, adjusts and retries, and records each access rule as process knowledge.
2. **Collectors**: one per system, each parsing that system's format, running continuously and keeping everything the systems will later drop.
3. **Raw archive**: our own durable store of what was collected, independent of the memory layer, so nothing is lost if the memory layer misbehaves.
4. **Memory**: patterns, entities and cross-system links stored through Semvec, with a switch to run without it.
5. **Analysis loop**: forms hypotheses about bottlenecks and quality problems, tests them against new data, and keeps or drops them.
6. **Process map generator**: builds the map from memory.
7. **Automation writer**: produces `run(w, params)` with imports inside the function, and tests it before submission.
8. **Evidence**: the oracle's signed receipt for the KPI delta, and the with/without-memory comparison.

### 9.4 Things we do not know yet

None of the following is in the brief. Do not assume; find out from the organisers or the provided material.

- How the agent connects to World-Sim (API, SDK, CLI, MCP server) and how it authenticates.
- What `w` and `params` are in `run(w, params)`: which actions `w` allows, what the function may read and write, and what it must return.
- How the helpdesk is reached and what a request and a rejection look like.
- How Semvec is accessed, what it stores and how it is queried. From other hackathon material: Semvec is associated with Versino PsiOmega and is described there as a deterministic, auditable memory and protocol layer with integration via MCP. That description comes from a different document (a concept draft on agent assurance), not from this brief, so treat it as background only.
- Whether using Semvec is mandatory, or whether another memory can be used alongside it. The "memory effect" metric is defined against Semvec, which suggests it is expected.
- Which KPIs the oracle scores for our template, and whether it scores one or several.
- Whether the simulation can be paused, restarted or run faster for testing.
- What format the process map should have.
- Whether there is a starter kit or example automation.

### 9.5 Risks

- **Losing history** through a late start or a collector outage (see 9.1).
- **Parsing** six inconsistent formats takes longer than expected; the brief warns about this.
- **LLM budget** running out before the simulation ends.
- **An automation that makes things worse**: the KPI delta is signed, so a negative result is as visible as a positive one.
- **No oracle access before the end**: if we cannot test against the oracle during the day, we need our own way to estimate the effect.
- **Leaving too little time** for the automation because observation is open-ended. Decide early what "enough observed" means and set a time to switch.

---

## 10. How we want to work (from the team lead)

These priorities were set for our hackathon work in general, in this order:

1. **Solve the challenge completely, end to end.** Every stage in section 4 and both deliverables in section 5 must work. A partial solution is not acceptable.
2. **Check that the solution is viable.** After it works, verify it holds up: does it really move the KPI, does memory really make a difference, would it survive the oracle run.
3. **Make it creative.** The solution should not be the obvious one; look for an approach other teams will not have.
4. **Then the interface.** The UI is a visualisation connected to the real solution, and it should look impressive, but it comes last and is never a substitute for the working back end.

## 11. First steps for the next session

1. Read this file and the original brief in `brief/`.
2. Collect answers to the open questions in sections 8 and 9.4 (from the organisers, the provided World-Sim access, or any starter material) and record them here.
3. Get one collector running against one system as early as possible, before any design work, because history is being lost from the first minute.
4. Then design the rest of the pipeline in section 9.3 against what the real interfaces turn out to be.
