# Robotics Challenges Meeting, recording 1 (Challenges 1 and 2) – Transkript

**Quelle:** `Luise-Ullrich-Straße.m4a` · **Datum:** 2026-12-07 · **Dauer:** 0:08:22 · **Sprachen:** English (a few German words)

> Lokal transkribiert (whisper.cpp large-v3, Sprache je Abschnitt erkannt, automatische Sprechererkennung) und sprachlich bereinigt – vollständig, in Originalsprache, nicht zusammengefasst. Zeitmarken **[HH:MM:SS]** beziehen sich auf die Audiodatei. Sprecher-Nummern stammen aus der Stimmerkennung; Namen nur, wo sie aus dem Gespräch eindeutig hervorgehen. `[?]` = unsichere Lesart, `[unverständlich]` = nicht verständlich. *DE:* = deutsche Übersetzung nicht-deutscher Passagen.

## Inhalt

- `00:00:00` [Challenge 1: Robot programs for variants](#challenge-1-robot-programs-for-variants)
- `00:02:20` [Challenge 2: Customer enquiry to robot cell](#challenge-2-customer-enquiry-to-robot-cell)
- `00:03:30` [Use case must fit in a cell](#use-case-must-fit-in-a-cell)
- `00:05:20` [From specification list to repeatable cell](#from-specification-list-to-repeatable-cell)
- `00:07:40` [Infrastructure and scaling over perfection](#infrastructure-and-scaling-over-perfection)

---

## Transkript

### Challenge 1: Robot programs for variants

**[00:00:00]** **Farbod (Sprecher 1):** For example, right now, we talk about the third one. But with the first and second one, like, first one would be the variability, exactly as the carbon things that I mentioned to you, use case for the – what was it? The coating?

**[00:00:10]** **Sprecher 2:** The coating, yeah, the surface coating.

**Farbod:** This would be like, okay, so we have kind of –

**Sprecher 2:** Exactly, that's kind of the solution to that, right? [?]

**[00:00:20]** **Farbod:** Yeah, exactly. Yeah, so you have to come up with like a right orchestration of agents that could really [unverständlich] the highest quality possible for program that KUKA [?], that do the variable task every time, as specifically and as reliable as possible.

**[00:00:40]** **Sprecher 3:** And also, are you able to already in simulation kind of provide like a visual validation step, right, where you can say – but like, again, I'm trying to be as realistic as possible in the practical sense, where, okay, is this solution supposed to be working autonomously in reality? Right now probably not at a factory setting, because usually there must be a human in the loop. Of course there must be a human in the loop, but not just for like quality reasons, but also because [unverständlich] want to still be involved. **[00:01:10]** I think we're in that long transitionary phase that if you want to implement practically in an actual production line or KUKA system, whatever, you will still have to deal with the people who do it for the next, I don't know, 10 years maybe, until they retire, right? And there you need to have a validation step so they can step in and understand what's happening, you know? If you just let it run autonomously, I mean, it can be a solution.

**[00:01:30]** **Farbod:** But the creative thing would be, where would you put the human in the loop that is much more effective and reasonable and perfect way to put the human in the loop. You want to like put it after all of the agents are [?] doing the confirmation and that robot will do the thing – that might be a good option, but there might be other options that are much deeper [?]. That's kind of the creative thing about that. **[00:02:00]** This basically would be like an orchestration of agents that will do the programming and the time-costing task for the humans that will have to program the variable task for the KUKA robots or the CNC [?] or any kind of machine, it doesn't matter what. That would be the first challenge. The second challenge would be...

### Challenge 2: Customer enquiry to robot cell

**[00:02:20]** **Sprecher 2:** Which one was it again? It was about... It was...

**Sprecher 3:** Oh, customer inquiry to robot.

**Sprecher 2:** To robot [unverständlich].

**[00:02:30]** **Sprecher 3:** So yeah, it's either like a new cell, right, or like an existing cell, but the customer wants something specific.

**Farbod:** So this would be basically like a... There would be customer requirements. The customer has like a, I want, for example, this.

**[00:02:40]** **Sprecher 3:** Like a Lastenheft, how's it called in English? Do you know the word?

**Sprecher 2:** Yeah, go on, Lastenheft. [?]

**[00:02:50]** **Sprecher 3:** Lastenheft, it's a list of requirements basically, it's very typical.

**[00:03:00]** **Sprecher 2:** Specifications.

**Sprecher 3:** Yeah, but it's called, I don't know what it's just [?] –

**Sprecher 2:** Okay, I know.

**Sprecher 3:** But yeah, yeah, yeah.

**Farbod:** Difficult one.

**Sprecher 3:** Yeah. Requirements, specifications, specifications.

**[00:03:10]** **Farbod:** Yeah, you have those requirements and with only input of those requirements you want the agents to be precise as possible to create the output, the thing that you want. But in order to create that output you have to first know what is the use case, because that pipeline might be different for different uses. For example, for my case, for a carbon production, it would be definitely different than your use case.

### Use case must fit in a cell

**[00:03:30]** **Sprecher 3:** In this case, I think it doesn't really matter what you use as long as it's contained in a cell.

**[00:03:40]** **Farbod:** Okay, so I have to find a use case for myself and contain it –

**Sprecher 3:** It's much more about understanding, okay, what kind of the steps are in terms of like – usually, like in Germany, you get the Lastenheft, you get the list of specifications and it's really just a list of text, right?

**Farbod:** Yeah.

**[00:03:50]** **Sprecher 3:** Without any exact [?] natural language, but how you can translate that into the real-world setting, understanding the real-world requirements of that cell contained in all these kind of things. **[00:04:10]** There, the agent or the agentic system can help with speeding up the process, feeding the necessary requirements and bringing them all together, so it's actually, you know, what you have in the end is actually close to the use case. May it be yours or the one I just mentioned, as close as possible.

**[00:04:30]** **Farbod:** Okay, so you're – okay, yeah.

**Sprecher 3:** So the actual use case is interchangeable. I think the only exception would be to say it has to be contained in a cell, because again, you can't talk about a long production line of like 10 KUKAs, right? In this case it just goes too broad, where I think the environmental requirements then, the requirements of the environment, become too broad at some point, you know? So I think a cell is much more contained.

**[00:04:50]** **Farbod:** Okay.

**Sprecher 3:** It's easier to –

**Farbod:** Yeah, yeah, okay, so yeah. **[00:05:00]** You have a cell and then you will have, for example, a use case, I will pick a use case for that and create that pipeline for that. Because that pipeline – I work a lot in robotics – the pipeline is different for every kind of [unverständlich] have to change that, because you want to, okay, every – what is an agent even? Agent is a set of instructions that you will put on an agent, that agent will do that instruction perfectly as possible. So based on a use case, you cannot say, okay, just a broad thing.

### From specification list to repeatable cell

**[00:05:20]** **Sprecher 3:** That's a really interesting thing about it, you know, because like right now a lot of companies, they're either already deploying robotics, like traditionally programmed robotics, or if they don't, they're looking for solutions – like, usually they don't even talk about AI, they talk about automation, that's the main focus, right? **[00:05:40]** And then I think what's really interesting about that challenge is to ask, okay, if we're thinking about one specific set of tasks, like the one use case you just described, can there be a way to structure the road from the list of specification to the cell, you know? Because like a lot of companies, they always start from scratch, right? Like even system integrators. **[00:06:10]** They work really closely with the OEMs or the suppliers, the automotive suppliers. But oftentimes they start from scratch when they get a new inquiry.

**[00:06:20]** **Farbod:** Specifications and stuff.

**Sprecher 3:** Exactly, and they always start from scratch, so it would be really helpful to – I don't know if that exists, to be honest, out there, probably. I haven't seen one really good yet where you have a list, you put it in, and then it structures based on one use case, but it structures the output differently based on the different requirements. **[00:06:40]** So you choose, like for example, you have five main use cases, right, and they all differ in structure [?], but then for each use case you always have the same approach toward it, because you always use, like for example, this process always uses two CNC machines that have like a pick-and-place cobot, then the other one is always the same where it uses like a spray paint system and then moves through the line to another one that then coats the whole surface, I don't know – like, you know what I mean? **[00:07:10]** But then you can make it repeatable and then it becomes more cost-efficient, whereas of now, a lot of these like inquiries, then you start from complete scratch. You start from like a blank paper and that is really expensive, because it takes so much time to always exactly go through everything individually again.

**[00:07:30]** **Farbod:** Yeah, that would be really nice. I really want to like really accomplish this kind of, because this is basically the main problem –

### Infrastructure and scaling over perfection

**[00:07:40]** **Sprecher 3:** [In] automation, robotics and the factories right now, it's much more about streamlining and scaling it in a way, you know? It's even like, it's more of an infrastructural challenge rather than, oh, it needs to be perfect on the production, on the deployment level, you know? I think it's much more important right now to kind of provide the infrastructure and make it, like we just talked about, to provide a baseline that you can scale on, and then others, like the actual companies themselves, solve the nitty-gritty, solve the detail.

**[00:08:10]** **Farbod:** I love that, okay. I would love to hear about it [?]. Thank you for the information.
