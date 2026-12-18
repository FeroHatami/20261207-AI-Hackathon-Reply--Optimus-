# Challenge 2: From customer enquiry to robot cell concept

Reference file for building the Challenge 2 solution. It combines two sources and keeps them apart:

- **Meeting**: the conversation with the challenge provider on 2026-12-07, two recordings. Timestamps are written as `R1 mm:ss` (recording "Luise-Ullrich-Straße", 8:22) and `R2 mm:ss` (recording "New Recording 2", 18:48). Full transcripts: [meeting_transcripts/](meeting_transcripts/).
- **Written brief**: [Challenge_2_Robot_cell_concept.docx](Challenge_2_Robot_cell_concept.docx).

Where the two differ, the difference is listed in section 7. Items marked `[?]` were not clearly audible.

---

## 1. The challenge in one paragraph

A customer sends a list of requirements for a robot cell. Today an engineer starts from a blank page and needs one to several days to turn it into a cell concept. The team has to build something that takes only that list as input and produces a cell concept that is as close as possible to the real use case. In the meeting the core question was: **can the road from the list of specifications to the cell be structured so that it becomes repeatable** (R1 05:50).

## 2. What was said in the meeting

### 2.1 How the challenge was defined (R1 02:20 to 03:20)

- The challenge is "customer inquiry to robot cell".
- It can be **a new cell, or an existing cell where the customer wants something specific**.
- The input is the customer's requirements. In Germany this document is the **Lastenheft**: a list of requirements, a requirements specification. "It's very typical."
- Farbod's framing: with only those requirements as input, the agents should be **as precise as possible** in creating the output the customer wants.

### 2.2 The use case is free, but it must be one cell (R1 03:20 to 05:00)

- Farbod: the pipeline is different for different use cases, for example carbon production differs from another use case, so the use case has to be known first.
- Provider: **it does not really matter which use case you pick, as long as it is contained in a cell.** "The actual use case is interchangeable."
- The one exception: it has to be contained in a cell. A long production line "of like 10 KUKAs" goes too broad, because the requirements of the environment become too broad at some point. "A cell is much more contained."
- So the team **picks its own use case** and contains it in one cell.

### 2.3 What the system has to do (R1 03:40 to 04:30)

- It is "much more about understanding what the steps are".
- The Lastenheft is "really just a list of text", natural language without exact context.
- The task is to **translate that text into the real-world setting**: understand the real-world requirements of that cell and everything it contains.
- There the agentic system helps by **speeding up the process, feeding in the necessary requirements and bringing them all together**, so that what comes out in the end is as close as possible to the actual use case.

### 2.4 Why this matters: everyone starts from scratch (R1 05:20 to 07:30)

- Many companies either already deploy traditionally programmed robotics or are looking for solutions. They usually do not talk about AI, they talk about **automation**. That is the main focus.
- The interesting question of this challenge: for one specific set of tasks, one use case, **can there be a way to structure the road from the list of specifications to the cell?**
- Companies always start from scratch, even system integrators that work closely with the OEMs or the automotive suppliers. Every new enquiry, every new specification: from scratch.
- The provider has not seen a really good tool for this yet ("I don't know if that exists, to be honest").

### 2.5 The idea the provider described (R1 06:30 to 07:30)

- You have the list, you put it in, and the system **structures the output differently depending on the requirements**.
- Example: there are **five main use cases**, and they all differ in structure. But **within one use case the approach is always the same**:
  - one process always uses two CNC machines with a pick-and-place cobot;
  - another always uses a spray paint system and then moves along the line to another station that coats the whole surface.
- That makes it **repeatable**, and then it becomes **more cost-efficient**.
- Today these enquiries start from a blank paper, and that is really expensive because every point is gone through individually again.

### 2.6 What is expected of the result: infrastructure, not perfection (R1 07:40 to 08:20)

- The main problem in automation, robotics and factories right now is "much more about **streamlining and scaling**".
- "It's more of an **infrastructural challenge** rather than: it needs to be perfect on the production, on the deployment level."
- What matters now is to **provide the infrastructure, a baseline that others can scale on**. The companies themselves then "solve the nitty-gritty, solve the detail".

### 2.7 How the provider handles a customer in practice (R2 06:10 to 06:25, 10:30 to 13:20)

Asked what they do when a company comes with a problem, the provider described their own process. It shows what a realistic path from enquiry to solution looks like:

1. **Ask questions first.** For the carbon cutting case: how many parts are cut, how high is the variance.
2. **Do not just plug in an AI solution quickly.** They tried that in the past and "it never works", because many people at the production line, especially in Germany, are opposed to an AI solution and want to see it first. Risk and security matter. A lot starts with quality assurance.
3. **Go to the factory and shadow the process**: record it on video and understand the whole process from start to finish, not only the first part, because these companies base their whole system on a full process. Understand what quality is necessary.
4. **Talk to the people** and collect the main issues that usually occur.
5. **Turn that into a priority list.**
6. Based on it, start with a **digital twin or a simulation to show it to them first**, including how high the error rate is.
7. If needed, build a **real prototype**.
8. Often it does not go further than that. Not because the technology fails, but because the customer decides to **push it back in the budget schedule**.

Further points:

- A digital twin is good, but "you spend money first before you actually get the money back".
- **Trust comes first**, and then you build on top of it. If the customer finds the simulation accurate, they give it a try.
- The simulation has to be **based on the real world**. Being on site and talking to the people who work there is always more useful than a quick call or a simulation set up from a distance.

### 2.8 Constraints for the hackathon (R2 03:50 to 04:15, 17:30 to 18:30)

- No robotics hardware is available. Isaac Sim was considered but needs better GPUs than are available.
- For a one-day hackathon **a simulated demo is good enough**.
- Customers want solutions **built on top of what they already have** (most use SAP as ERP). The organisers cannot provide an SAP setup at the hackathon, so this cannot be shown for real.

## 3. What the written brief adds

### 3.1 The example enquiry

A customer wants to automate palletising of cartons at the end of a packaging line. Cartons weigh up to 14 kg, eight arrive per minute, pallets are stacked to 1.6 metres. Can a robot do this, which one, with which gripper, at what cost, and does it pay back?

Answering takes an experienced engineer one to several days. Most enquiries never become an order, but every one needs an answer, and a slow answer loses the ones that would have.

**The missing piece is the logic, not a configurator for one robot brand**: which requirements decide the robot, which decide the gripper, which decide the cycle time, and where a person has to decide.

### 3.2 What a cell concept contains

- a robot with enough payload and reach
- a gripper that fits the product
- a layout that fits the space
- a cycle time that meets the required rate
- the safety concept
- a price range

Each element follows from the task, and each constrains the others.

### 3.3 What can be derived

| Result | Follows from |
|---|---|
| Payload | heaviest product plus the gripper |
| Reach | pallet size, stack height and the infeed position |
| Cycle time | picks per minute and the distances to travel |

Much of the robot choice is a calculation against datasheets, not a judgement.

### 3.4 What needs a person

Unusual products, unclear surfaces, tight space, special hygiene or safety requirements, and whether the customer's stated numbers are realistic. A useful system separates the derivable part from the part that needs an engineer, and **asks the customer back about missing information instead of assuming it**.

### 3.5 What a naive solution gets wrong

A language model asked to "propose a robot cell" names a well-known robot and writes a convincing paragraph. It does not check the payload including the gripper or the reach to the top layer of the pallet, and it does not notice that eight picks per minute are impossible at that distance. "A concept that sounds right and fails one calculation is worse than no concept."

### 3.6 Basis and safety line

- Build against **published datasheets** of robot and gripper manufacturers: payload, reach, speed. No vendor configurator and no licence are needed.
- Nothing replaces the engineer's feasibility check or the risk assessment of the final cell.
- **Every recommendation shows its calculation and its assumptions.**
- A person decides whether it goes to the customer.

### 3.7 Roles

- **Sales and application engineers** at integrators qualify enquiries, from memory and spreadsheets.
- **The engineering lead** decides which enquiries get engineering time.
- **Customers** in mid-sized companies often do not know what information an integrator needs and leave out things like the heaviest part or the space available.
- **Purchasing and costing** need a price range early. Feasible but twice the budget is not a lead.

### 3.8 Business benefit

A first feasible concept in minutes instead of days; engineering time on the right enquiries; better enquiries through targeted questions; the same task gets the same answer whichever engineer is available; rules of thumb become a rule set the company owns. The value depends on figures only an integrator has: enquiries per month, hours per first concept, share of enquiries that become orders.

## 4. Requirements for the build

From the meeting (M) and the brief (B):

1. Input is **only the customer's requirement text** (Lastenheft or free-text enquiry) (M, B).
2. Output is a **cell concept**: robot, gripper, layout, cycle time, safety concept, price range (B).
3. The concept stays **inside one cell**, not a production line (M).
4. Handle both a **new cell** and a **change to an existing cell** (M).
5. **Structure the road** from requirement list to cell: recognise the type of use case and apply that type's fixed approach, so the same kind of enquiry is handled the same way every time (M).
6. **Calculate** payload, reach and cycle time against datasheets, and **show the calculation and the assumptions** (B).
7. **Ask back** for missing information instead of assuming it (B, and the provider's own first step in M).
8. **Separate** what is derived from what needs an engineer (B).
9. A **person decides** whether the concept goes to the customer (B).
10. Aim for a **reusable baseline** that a company can extend, not a perfect result for one case (M).
11. Show the result in a way a customer can look at and trust; a simulated view is good enough for the hackathon (M).

## 5. Use cases to demonstrate with

The use case is the team's choice, as long as it fits in one cell. Mentioned:

- **Carton palletising**: 14 kg, 8 per minute, 1.6 m stack (written brief).
- **Carbon fibre production and cutting** (Farbod's case).
- **Two CNC machines tended by a pick-and-place cobot** (provider's example of a use-case type).
- **Spray paint and surface coating station** (provider's example of a use-case type).

Showing two types handled by the same system would demonstrate the "different structure per use case, same approach within one" idea.

## 6. Where creativity is expected

- The structure itself: the set of use-case types and the fixed approach for each (R1 06:30).
- Getting from plain text to real-world cell requirements (R1 04:00).
- Being a baseline others can build on (R1 08:00).

## 7. Differences between meeting and brief

- The brief is built around **one palletising enquiry and datasheet calculations**. The meeting is broader: **any use case in one cell**, with the weight on a repeatable structure.
- The brief names price range and payback. Neither was discussed in the meeting.
- The meeting adds the case of an **existing cell with a specific customer wish**. The brief only describes a new cell.

## 8. Not covered in the meeting

- No sample Lastenheft, datasheets or price data were promised by the provider.
- The "five main use cases" were given as an illustration; only two were described.
- No judging criteria were mentioned.
