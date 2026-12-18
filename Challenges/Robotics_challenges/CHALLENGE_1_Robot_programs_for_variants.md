# Challenge 1: Robot programs for part variants

Reference file for building the Challenge 1 solution. It combines two sources and keeps them apart:

- **Meeting**: the conversation with the challenge provider on 2026-12-07, two recordings. Timestamps are written as `R1 mm:ss` (recording "Luise-Ullrich-Straße", 8:22) and `R2 mm:ss` (recording "New Recording 2", 18:48). Full transcripts: [meeting_transcripts/](meeting_transcripts/).
- **Written brief**: [Challenge_1_Robot_programs_for_variants.docx](Challenge_1_Robot_programs_for_variants.docx).

Where the two differ, the difference is listed in section 7. Items marked `[?]` were not clearly audible.

---

## 1. The challenge in one paragraph

A robot cell runs one program for a part. Then a variant of the part arrives and someone has to change the program by hand, test it and release it. The team has to build something that proposes the changed program for the variant. In the meeting this was framed as: an orchestration of agents that does the programming, the time-consuming task of the people who today program the variable tasks, for a KUKA robot, a CNC or any other machine (R1 02:00).

## 2. What was said in the meeting

### 2.1 How the challenge was defined (R1 00:00 to 02:15)

- Challenge 1 is the **variability** challenge. It is the same problem as the carbon fibre example and as the surface coating example (both below). The provider confirmed: "that's kind of the solution to that".
- Farbod's framing, confirmed by the provider ("yeah, exactly"): come up with the right orchestration of agents that programs the KUKA to do the variable task every time, **as specifically and as reliably as possible**, at the highest quality possible.
- The provider added a second ask: can the solution **already in simulation provide a visual validation step**, where a person can look at it and say whether it is right.
- The machine is not fixed: "for the KUKA robots or the CNC or any kind of machine, it doesn't matter what."

### 2.2 Human in the loop (R1 00:50 to 02:00)

The provider wants the solution to be realistic in the practical sense:

- Should it work fully autonomously in reality right now? "Probably not at a factory setting."
- There must be a human in the loop, and not only for quality reasons: the people **want to still be involved**.
- "We're in that long transitionary phase." Whoever implements this on a real production line or KUKA system still has to deal with the people who do the job today, for roughly the next 10 years, until they retire.
- So there has to be a **validation step where they can step in and understand what is happening**.
- Running fully autonomously "can be a solution", but it is not the realistic one.

Farbod's point, which the provider did not contradict: **the creative part is where the human is placed in the loop**. Putting the confirmation after all agents have finished and before the robot acts is a good option, but there may be other, deeper options. Finding the most effective and reasonable place is part of the challenge.

### 2.3 Real use case: carbon fibre cutting (R2 04:30 to 06:10)

Farbod described a real case from a company he worked at:

- An automotive Mittelstand supplier produces carbon fibre parts for Porsche: parts for the 911, for example a hood, and bumpers.
- The parts are cut with KUKA robots. CNC machines are also used, but even the biggest CNC is too small for a part like the hood of a G-Class, so KUKAs do it.
- The carbon fibre is placed, and the KUKA is programmed with the exact values to cut it exactly.
- **Every time, they have to change the program just a little bit** to cut the next part.

The provider called this "a good scenario". Asked what solution a provider would offer such a company, the answer was that you **ask questions first**:

- How many parts are actually being cut?
- How high is the variance?

### 2.4 Comparable case: surface coating (R2 06:30 to 08:30)

The provider gave a second real case, a robotics company whose name was not clearly audible ("M kind" `[?]`; funding "maybe eight to ten million, I don't know" `[?]`). They do **coating** (German: Lackierung; also called paint job or spray paint):

- The situation is similar: a lot of different variations.
- They set up a robot arm based on an existing system, a UR or maybe a KUKA; it may be interchangeable.
- They added a **computer vision model that scans the surface and the dimensions**. From that information it derives the differences: different sizes, different surface bendings, different coating layer strengths.
- "This is a really good case": high variance, many parts that are always a little bit different in shape, so **traditional programs don't really work**.
- They work directly with a system integrator. That makes them more open to bringing the technology to their existing customers, mostly automotive companies that do coating or need it.
- The first step is often just to understand **whether there is enough feasibility to use an AI solution at all**. For these cases it is "absolutely feasible", but a lot of times it is not.

Later detail on the same company (R2 09:40 to 10:25):

- They also use a **force mechanism** that pushes on the surface and senses how much pressure to apply, and sends that information back.
- With touch, the robot can follow a changing surface much more smoothly and flexibly than with a camera alone. With only a camera it is hard to know the distance between the spray system and the surface.
- Farbod: depth cameras are needed. Provider: depth cameras would be the solution.

### 2.5 The three ways to make a robot do a task (R2 08:40 to 10:35)

Farbod listed the three ways available in robotics today:

1. **Programming** the robot, including autonomous programming and faster programming.
2. **Tele-operation**, including VR.
3. **VLM and VLA models** trained for object detection and for the task.

The provider's view:

- Doubts that the third way has high viability in the long run. Generalised LLMs are reaching the stage where specialised robotics models may not be that necessary (model names mentioned were not clearly audible: "GPD Astra" `[?]`).
- It is becoming much more about **force, contact and grip strength**.
- Farbod agreed.

Challenge 1 is the first way: faster, partly automatic programming.

### 2.6 Constraints for the hackathon (R2 03:50 to 04:15, 17:30 to 18:30)

- No robotics hardware is available on site. The organisers considered providing hardware or an Isaac Sim environment, but that needs better GPUs, which they do not have.
- There are two paths: real hardware, or a digital twin and simulation. Without hardware, simulation is the path.
- For a one-day hackathon **a simulated demo is good enough**.
- "You can't go any further than that" without a good GPU. Farbod asked about Isaac Sim with a CNC machine or a KUKA arm; this was left open.

## 3. What the written brief adds

### 3.1 The problem

- A variant arrives: two millimetres longer, a different hole pattern, a new tray. The motion sequence stays almost the same, yet someone has to change points, offsets and approach heights, test slowly on the real cell and release it.
- In companies with many variants this happens every week, on every cell, and only a few people can do it. The cell waits, production waits, and every change is made from scratch.
- **The missing piece is the logic, not another programming tool**: which parts of a robot program follow from the part geometry, which from the gripper and the fixture, and which are house convention.

### 3.2 What a robot program is

A list of positions and actions: move to a safe point, approach the tray, open the gripper, move down, close, lift, move to the fixture, place, release, retract. Positions are coordinates, often relative to a tray, fixture or part frame.

### 3.3 The variant case

Old housing 80 mm tall, new one 92 mm. The sequence, the safe positions and the signals stay. What changes: the grip height, the approach height above the tray, the place position in the fixture and perhaps the tray pattern.

### 3.4 Where each program element comes from

| Source | Examples | How to get it |
|---|---|---|
| Part geometry | grip height, approach height | computed from the old and new part |
| Gripper | finger length, opening width | from gripper data |
| Fixture and tray | place position, tray pattern | from fixture and tray data |
| House convention | an extra 20 mm above every approach | **learned from existing programs**, it has no derivation |

Written down, this is a rule set that can propose a changed program and explain every change.

### 3.5 What a naive solution gets wrong

A language model asked to "adapt the program" changes numbers that look related and leaves others alone. It does not know that a place position depends on the fixture, not on the part, and it does not say why it changed what it changed. "In robotics a plausible-looking program is the dangerous kind."

### 3.6 Format and safety line

- Build against a **simple, documented, neutral text format** for positions and actions, defined by the team. No robot, no simulator licence and no vendor software are needed.
- Nothing runs on a robot unchecked.
- Every proposed change carries its reason.
- Every proposed position is checked against the allowed working area and the robot's reach before a person sees it.
- A technician releases it.

### 3.7 Roles

- **Robot programmers and automation engineers** make the changes. Their knowledge is in their heads and in old programs.
- **Production and shift leads** wait for the cell.
- **Design engineering** creates the variant. If the change is machine-readable, the difference can be computed; if it is only a drawing, someone has to interpret it.
- **Safety and quality** own the risk. A wrong point gives no error message, it moves the robot into the fixture, the part or the edge of the working area.
- **System integrators** get the same request from many customers after handover.

### 3.8 Business benefit

Variants stop waiting for one person; smaller lots become economical; experience is captured as a rule set the company owns; the same change is made the same way across cells and plants; less test time on the real cell. The value depends on figures only a company has: variants per month, minutes per program change, how long a cell waits.

## 4. Requirements for the build

From the meeting (M) and the brief (B):

1. Take an existing program plus the description of a new variant and **propose the changed program** (M, B).
2. Use an **orchestration of agents**, built for quality and reliability, not one model call (M).
3. Know for each program element what it depends on: part, gripper, fixture or tray, house convention (B).
4. **Learn house conventions from existing programs** (B).
5. **Explain every change** with its reason (B).
6. **Check every proposed position** against the working area and the robot's reach before a person sees it (B).
7. Provide a **visual validation step in simulation** so a person can see what the robot will do (M).
8. Keep a **human in the loop** who can step in and understand what is happening; choose deliberately where that person sits in the flow (M). A technician releases the program (B).
9. Work without robot hardware and without vendor software, in a neutral text format (B, M).
10. Do not tie the solution to one machine: KUKA, CNC or any other (M).

## 5. Use cases to demonstrate with

- **Carbon fibre cutting** with a KUKA: hood, bumper, small program changes per part (meeting, real case).
- **Surface coating** with high shape variance (meeting, real case).
- **Housing 80 mm to 92 mm**, pick from tray and place in fixture (written brief).

## 6. Where creativity is expected

- The placement of the human in the loop (R1 01:35).
- The visual validation in simulation (R1 00:40).
- The quality of the agent orchestration (R1 00:20).

## 7. Differences between meeting and brief

- The brief describes a **pick-and-place** program with tray, gripper and fixture. The meeting examples are **cutting and coating** paths. Both are "small change to an existing program for a new variant", but the program elements differ.
- The brief says no simulator is needed. The provider asked for a **visual validation in simulation** if possible. Treat the simulation view as an extra on top of the brief's checks, not a replacement.
- The brief asks for a written rule set. The meeting talks about an orchestration of agents. These fit together: the agents produce and apply the rule set.

## 8. Not covered in the meeting

- No input data, sample programs or part files were promised by the provider.
- No judging criteria were mentioned.
- Which simulator to use was left open.
