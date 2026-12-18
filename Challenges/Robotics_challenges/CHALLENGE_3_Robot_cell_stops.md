# Challenge 3: Why did the robot cell stop?

Reference file for building the Challenge 3 solution. It combines two sources and keeps them apart:

- **Meeting**: the conversation with the challenge provider on 2026-12-07, two recordings. Timestamps are written as `R1 mm:ss` (recording "Luise-Ullrich-Straße", 8:22) and `R2 mm:ss` (recording "New Recording 2", 18:48). Full transcripts: [meeting_transcripts/](meeting_transcripts/).
- **Written brief**: [Challenge_3_Robot_cell_stops.docx](Challenge_3_Robot_cell_stops.docx).

**Read section 7 before building.** The meeting and the written brief disagree on how much the system may do on its own. Items marked `[?]` were not clearly audible.

---

## 1. The challenge in one paragraph

A machine in a factory stops during the night shift with an error code. Nobody who knows the cause is on site. The team has to build an agentic layer that reads the error, works out the most likely cause and gets the machine back to work, or tells the operator the safe next step. Most of the meeting was about this challenge.

## 2. What was said in the meeting

### 2.1 The scenario (R2 00:00 to 01:00)

Farbod summarised the scenario and the provider confirmed it ("Exactly") and added the machine types:

- There is a factory with different machines. It is **not only KUKAs and not only robot arms**. It could even be humanoids ("not yet").
- It also covers **non-autonomous machines**. Example: a CNC is left to run during the night on a six-hour task.
- When an error occurs, **the agent or agentic layer must be able to read the error code and act accordingly** to revive the machine, get it back to work and continue the job.
- It can be autonomous, but in most cases today nobody is standing by.
- The machines are mainly **CNCs and KUKAs**, also **UR robots** for the cheaper cells, maybe Chinese robots, and production lines with robots.

### 2.2 Why it matters (R2 01:00 to 02:00)

- The agentic layer is being introduced into the physical world more often, because there is a strong push toward physical AI. **That introduces new errors.**
- Even with classic programmed machines the question is: how do you prevent outages?
- It is **not about one particular outage, but the many that happen during those hours**. They are really expensive.
- The cost of the risk has changed. In the past there was a fixed program, and when something happened you "pulled a lever" `[?]` and it worked again. Now companies rely much more on autonomy, so **the error itself leads to higher outage costs**.
- "That's why these kind of challenges are quite important to solve."

### 2.3 How Farbod described the target solution (R2 13:30 to 14:55)

Not contradicted by the provider, who then added the points in 2.4:

- The solution is installed; there is a **digital twin** of the cell or factory, and the AI agent is connected to it.
- The agent runs **on a schedule**, for example **every 15 minutes, every 30 minutes or every hour** during the night, checks the whole system for errors and identifies them.
- Example: at **3:00 a.m.** there is **error code 304**.
- The agent reports: the CNC or the KUKA in this section of the company has stopped because of this error code.
- It then works out what the problem is, corrects it, **reprograms the machine and restarts the job from where it left off, without any human**.

### 2.4 The provider's answer: sandbox first (R2 14:55 to 17:30)

"We skip the step in between": between the digital twin and actually running it there is a **safe sandbox environment**.

- Most companies, especially in Germany, are very risk aware and **want to start with a sandboxed environment**.
- There are startups that work on **individual cells that do, on a smaller scale, what the production line already does**.
- So the order is: digital twin, then a **hardware sandbox**, to prove the solution can be reproduced in the real environment **without touching the production line that is already in place**.
- During the night, the real production line (CNC, KUKA, whatever) **still has its outage** if something goes wrong. In parallel, the individual cell runs your solution.
- In the morning the customer has the **direct comparison**. The head of production can say: we had the outage, but what you promised us kept working.
- Then the solution is moved step by step further into the actual production.

Why:

- You are an external service provider who needs to be trusted. If you go straight into production and something goes wrong at the start, you lose that trust.
- China is different, "they are just going to use it". In Germany, especially with the Mittelstand and SMEs, you have to go through **every single step and make sure every risk is covered**. That is slower and needs patience.
- Farbod asked whether this is the best way to gain trust. Provider: "Yeah, absolutely."

### 2.5 Build on top of what the company already has (R2 02:10 to 04:15)

Farbod asked whether the provider builds an agent orchestration on top of the customer's platform or brings its own system.

- "It's definitely going on top."
- In the first few iterations they tried their own system, out of ego and because you can ask for more money. It did not hold.
- Companies **want to stick to their own system**, for safety reasons and many others. Most use **SAP** as their ERP. SAP has its own agent builder now, "which is terrible but still functional", and companies say they want something built on top of what they already have.
- Delivery is either through an **API** or as a **local setup at the customer's factory**, so it is more cost-efficient and does not rely on outside API keys.
- Customers are often limited in which outside tools, tech stacks and API keys they can realistically use.

### 2.6 What to build at the hackathon (R2 03:50 to 04:15, 17:30 to 18:30)

Farbod asked directly: should we build that sandbox?

- "In a one-day hackathon I think it's good enough if you have a **simulation first, a simulated demo**."
- Robotics hardware would have been the ambitious version, but none is available.
- Two paths exist: real hardware, or digital twin and simulation. **Simulation is the path here.**
- Isaac Sim was considered by the organisers but needs better GPUs than are available. "You can't go any further than that" without a good GPU.
- Farbod wondered about a CNC machine or a KUKA arm in Isaac Sim; this was left open.
- The organisers cannot provide a full SAP setup, so building on top of an ERP cannot be shown for real.

### 2.7 Trust and the people on site (R2 11:00 to 13:30)

Said about customer projects in general, and it applies here:

- People at the production line, especially in Germany, are often opposed to an AI solution. **They want to see it first.**
- Show a simulation first, including **how high the error rate is**.
- You build trust first and then build on top of it.
- The simulation has to be **based on the real world**: go on site, shadow the process, talk to the people who work there, collect the issues that usually occur and turn them into a priority list.

## 3. What the written brief adds

### 3.1 The problem

A robot cell stops on the night shift. The panel shows an error code and a one-line message. The operator does not know whether it is a gripper that lost vacuum, a part lying wrong in the tray, a safety door not closed properly or a fault that needs a technician. The manual has hundreds of pages. The integrator's hotline answers in the morning.

Most stops have a small number of recurring causes, and the people who know them are not on site at 3 a.m.

**The missing piece is not a chatbot on top of a manual.** It is the logic that connects an error, the state of the cell and the history of past stops to the most likely cause and a safe next step.

### 3.2 What a stop produces

- an error code with a short text
- a timestamp
- the cell's state at that moment: program line, signals, gripper vacuum, door states
- later, a note of what fixed it: free text, in different languages, often short

### 3.3 Why the manual is not enough

The manual says what a code means, not why it happens in this cell. "Vacuum not reached" can be a worn suction cup, a part placed crooked by the previous machine, or dust on the sensor. Which one follows from the cell's history: what fixed it the last ten times, and under which conditions.

### 3.4 The real question: what has happened before

Most stops are repeats. A useful system:

- recognises that this stop looks like stops it has seen,
- ranks the likely causes,
- proposes checks in a sensible order, **starting with the quick and safe ones**,
- **learns from every resolved stop**, so a cause found by one shift is known to the next.

### 3.5 What a naive solution gets wrong

A language model with a manual gives a fluent, generic answer for every code. It does not know which cause is common in this cell, it does not ask for the one signal that would decide it, and it may suggest actions that are not allowed with the cell running.

### 3.6 The safety line

- The system **never instructs anyone to enter a running cell, bridge a safety device or change safety settings**.
- Any step that needs the cell stopped and secured **says so first**.
- Anything beyond the operator's permitted actions is **handed to a technician**.

### 3.7 Roles

- **Machine operators** are first at the cell. They can reset, clear a part or call for help, and need to know which is right and what they must not do.
- **Maintenance technicians** handle what operators cannot, and lose time on stops an operator could have cleared or that a colleague already solved last month.
- **Integrator service teams** run hotlines; many calls are known, recurring causes. They need a better first diagnosis on site and better information when a call reaches them.
- **Production leads** care about availability.
- **Safety** has one firm interest: no diagnosis may lead someone to enter a running cell, bridge a door switch or bypass a safety function.

### 3.8 Business benefit

Shorter recovery times; fewer unnecessary technician calls; knowledge across shifts and sites; service calls that arrive with a structured description of what was checked; recurring causes become visible and can be fixed at the root. The value depends on figures only a company has: stops per cell and week, average recovery time, cost of an hour of downtime.

## 4. Requirements for the build

From the meeting (M) and the brief (B):

1. **Read the error**: code, text, timestamp and the cell's state at that moment (M, B).
2. **Cover more than one machine type**: CNC, KUKA, UR, any robot or non-autonomous machine (M).
3. **Use the history of past stops** in this cell to rank the likely causes (B).
4. **Propose checks in order**, quick and safe ones first (B).
5. **Ask for the one signal that decides** between causes when it is missing (B).
6. **Learn from every resolved stop**, including short free-text notes in different languages (B).
7. **Check on a schedule** during the night, for example every 15, 30 or 60 minutes, and identify stops without anyone asking (M).
8. **Bring the machine back and continue the job from where it stopped** where that is safe (M); see section 7 for the limit.
9. **Hold the safety line**: no entering a running cell, no bridging of safety devices, no change to safety settings; say when a step needs the cell stopped and secured; hand over to a technician beyond the operator's permitted actions (B).
10. **Run in a simulation or digital twin** for the demo (M).
11. **Show the direct comparison**: the same night with and without the solution, so a head of production can see in the morning what it saved (M).
12. **Sit on top of existing systems** and be able to run locally, without depending on outside API keys (M).
13. **Report the error rate** of the solution openly (M).

## 5. Demo scenario from the meeting

- A cell or small factory in simulation, with a CNC on a six-hour night job and a KUKA.
- At 3:00 a.m. a stop with error code 304.
- The scheduled agent finds it on its next check, names the machine and the section, gives the cause and the fix, and the job continues from where it stopped.
- In parallel, the same night without the solution: the machine stands until the morning.
- Morning view for the head of production: the direct comparison.

## 6. Where creativity is expected

Farbod asked what would be cool and creative in the simulation (R2 18:10). The provider's answer was that without a good GPU you cannot go much further than a simulated demo. No specific creative target was set. What the provider stressed most:

- the **sandbox with a direct comparison** (R2 15:00 to 17:00),
- **trust**: every risk covered, step by step (R2 17:10).

## 7. Difference between meeting and brief: how autonomous may it be?

This is the main open point for the build.

- **In the meeting**, the target was described as fully autonomous: the agent corrects the problem, reprograms the machine and restarts the job "without any human". The provider did not object to this and described the task as reading the error code and acting to revive the machine.
- **In the written brief**, the system gives the most likely cause and a **safe next step to a person**. It never instructs unsafe actions and hands over to a technician beyond the operator's permitted actions. It does not describe automatic restarts at all.
- **The provider's own correction in the meeting** points the same way as the brief: do not run it in real production first; prove it in an isolated sandbox next to the line.

A build that respects both: the agent acts on its own only for stops whose cause and fix are known and safe, and only inside the simulated or sandboxed cell; for everything else it produces the ranked causes, the ordered checks and the handover to a person. This combination is my reading of the two sources, not something the provider stated.

Also different:

- The brief is about **one robot cell** with gripper, tray and safety door. The meeting widens it to **a factory with several machine types**, including CNCs.
- The brief centres on **history of past stops**. In the meeting, history was not mentioned; the focus was on the scheduled agent, the digital twin and the sandbox.

## 8. Not covered in the meeting

- No error logs, stop history or manuals were promised by the provider.
- Error code 304 was Farbod's example, not a real code from a specific controller.
- No judging criteria were mentioned.
- At the end the organisers mentioned they are planning a more industry-focused hackathon in Q1 of next year together with a more experienced hackathon provider (R2 18:30). The recording ends there.
