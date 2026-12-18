# Robotics Challenges Meeting, recording 2 (Challenge 3, use cases, hackathon scope) – Transkript

**Quelle:** `New Recording 2.m4a` · **Datum:** 2026-12-07 · **Dauer:** 0:18:48 · **Sprachen:** English (a few German words)

> Lokal transkribiert (whisper.cpp large-v3, Sprache je Abschnitt erkannt, automatische Sprechererkennung) und sprachlich bereinigt – vollständig, in Originalsprache, nicht zusammengefasst. Zeitmarken **[HH:MM:SS]** beziehen sich auf die Audiodatei. Sprecher-Nummern stammen aus der Stimmerkennung; Namen nur, wo sie aus dem Gespräch eindeutig hervorgehen. `[?]` = unsichere Lesart, `[unverständlich]` = nicht verständlich. *DE:* = deutsche Übersetzung nicht-deutscher Passagen.

## Inhalt

- `00:00:00` [Challenge 3: Outages in the Factory](#challenge-3-outages-in-the-factory)
- `00:02:00` [Building on Top of Existing Systems](#building-on-top-of-existing-systems)
- `00:04:10` [Example: Carbon Fiber Parts for Porsche](#example-carbon-fiber-parts-for-porsche)
- `00:06:30` [Comparable Case: Coating with Computer Vision](#comparable-case-coating-with-computer-vision)
- `00:08:30` [Three Ways to Make a Robot Do a Task](#three-ways-to-make-a-robot-do-a-task)
- `00:10:30` [How to Approach a Customer](#how-to-approach-a-customer)
- `00:13:20` [Night-Time Error Handling by an Agent](#night-time-error-handling-by-an-agent)
- `00:14:50` [Sandbox Cell Running in Parallel](#sandbox-cell-running-in-parallel)
- `00:17:30` [Direction for the Hackathon](#direction-for-the-hackathon)

---

## Transkript

### Challenge 3: Outages in the Factory

**[00:00:00]** **Farbod (Sprecher 1/3):** Okay, so the scenario is that we have like a factory and it might have different robots. It's not like only KUKAs or it's not like robotic arms, it might be even humanoid.

**Mentor (Sprecher 5):** Yeah, I mean, not yet. It's not yet humanoid [?], but yeah.

**[00:00:10]** **Farbod:** But mainly like also, so it could be like not autonomous robotics. Like the CNC, for example: someone would let a CNC work during the night [?], like to do like a six hour task for a CNC. **[00:00:30]** But when there is an error, the agent or agentic layer must be able to read the code of the error and then act accordingly to revive the, you know, machines, CNC, to get back up the work and continue the project.

**[00:00:40]** **Mentor:** [unverständlich] about it. As you said, like it can be autonomous, but to be honest, like in most cases right now, yeah, there is no [unverständlich] in the middle stand [?] the most ...

**[00:00:50]** **Farbod:** Or more mainly they are like CNCs and KUKAs.

**Mentor:** Exactly, CNC, KUKAs, UR robots [?] for the cheaper ones, maybe even Chinese robots, like production lines with robot [unverständlich]. **[00:01:00]** And a lot of times, as you said, I think it's right now introducing the agentic layer into the world, which is happening more frequently because there's a lot of push toward physical [AI] [?]. **[00:01:10]** But that introduces new errors, right? Or even, as you said, if they're not autonomous and you have programmed ones, okay, how can you prevent kind of outages in all these countries [?]? **[00:01:20]** So it's kind of not necessarily just for one particular hour, but like multiple ones that happen during those times. And obviously, they're really expensive.

**[00:01:30]** And I think also what a lot of my companies that we talk to see right now, right, because [unverständlich] for the costs of the risk when it occurs, right? Because in the past, you usually had like a program set where, when something happened, you just had to pull [a] lever [?] almost, and then work again. **[00:01:50]** But now you rely much more on autonomy, the error itself lends itself to higher costs of outages. So that's why these kind of challenges are quite important to solve.

### Building on Top of Existing Systems

**[00:02:00]** **Farbod:** Okay, and I'm sure you guys are already working on this problem, right? **[00:02:10]** How was your approach? You build like an agent orchestration on top of the platform or the [?] system the company is using, or you have your own system?

**[00:02:20]** **Mentor:** No, it's definitely going on top. Like, to be honest, I think in the past, like the first few times, iterations, we tried to do our own system because, like, out of ego, out of reasons because you can ask for more money, basically, a lot of times. **[00:02:40]** Most of these companies don't, they want to stick to their own system for safety reasons, for so many other reasons.

**Farbod:** True.

**Mentor:** Most of the time they use SAP as their ERP system, right? **[00:02:50]** And they just want to stick to it. And even ERP, SAP has their own agentic builder now, which is terrible, but it's still functional in a way where these companies usually say: okay, we want to stick to something that is built on top of what we already have.

**[00:03:00]** **Farbod:** Okay, so, okay, we add to that. Okay, so you basically provide like a kind of API key or like ...

**[00:03:10]** **Mentor:** Exactly, yeah, yeah. Sometimes even like a local setup, to be honest. Like sometimes we try to set it up at their factory and try to make it run in a way where it's more cost efficient and it's generally not relying on outside API keys, for example.

**[00:03:20]** **Farbod:** What do you mean by locally? How?

**[00:03:30]** **Mentor:** Set up your own, like for example [unverständlich]. I'm [not] [?] the guy who actually set it up, to be honest. **[00:03:40]** But a lot of times, you're relatively limited in what kind of outside tool sets, tech stacks, and API keys you can realistically use. **[00:03:50]** So obviously, like in this scenario with the hackathon, we cannot go that far, 'cause we can't provide like a whole SAP setup, for example. **[00:04:00]** Same with like, we also thought about like doing in-home [?] robotics hardware or maybe even Isaac Sim simulation, you know, you can have a better simulation environment, but then we need to provide like better GPU.

**[00:04:10]** **Farbod:** Yeah.

**Mentor:** We don't have that, so right now ...

### Example: Carbon Fiber Parts for Porsche

**[00:04:10]** **Farbod:** Okay, so you're a ... but you are, as a business guy, I'm sure you know about the business modeling process, like you will process the more business model [?]. **[00:04:20]** Okay, let's say, for example, you want to ... For example, main use case would be in Germany for OEM, like maybe some kind of Mittelstand who provides components for Porsche, like carbon fiber, that's it. **[00:04:40]** Are those your customers or like warehouses mainly?

**Mentor:** I mean, in their case, it's more like automotive industry because ...

**[00:04:50]** **Farbod:** Okay, okay, so let's speak ... I'm an automotive Mittelstand [?] and I will come to you, you will come to me. You will say: okay, you're using two KUKAs. For example, I'm like ... **[00:05:00]** I will produce carbon fiber for Porsche, for 911s, or different parts of the carbon fiber, for example a hood, bumpers. I will produce carbon fiber and I will cut those with KUKA. So every time ... this is a real use case. **[00:05:20]** I have been there.

**Mentor:** Oh, cool.

**Farbod:** Yes, yes. I worked in that company. So, they will cut the parts of the carbons, like for example a hood or something, of course with the CNCs, but the carbon would not be ... the CNC would not ... the CNC is too small, even the biggest CNC, for like, I don't know, the hood of the G-Class. **[00:05:40]** So they use KUKAs. They use KUKAs and they will, like, they will put the carbon fiber on cut carbon fiber [?], and they will program their KUKA to exactly be the values and then to cut it exactly. **[00:05:50]** So every time they have to change the program just a little bit to cut that. So you will come to me, and what a solution you will offer as a business?

**[00:06:10]** **Mentor:** That's a good question. I mean, obviously you would have to ask the questions first, right?

**Farbod:** Yeah.

**Mentor:** Like, for example, it's like the amount of parts you're actually cutting, how high [the] variance [is], right? I think you already mentioned that.

**[00:06:20]** **Farbod:** Yeah, there's a lot of, like ... yeah, yeah.

**Mentor:** For example, right, in this case it's a good scenario for you actually, right? I mean, generally like for ... it's really good.

### Comparable Case: Coating with Computer Vision

**[00:06:30]** **Mentor:** Like, we have another case, like there's this ... do you know about M-Kind [?], the robotics company?

**Farbod:** No.

**Mentor:** They're basically doing a different set of [unverständlich] problems. **[00:06:40]** I don't know how much funding they got, maybe eight to ten million, I don't know, but they basically, they do it for ... what's the name? Do you know ... I don't know what the [unverständlich] in English. **[00:06:50]** Let me just quickly translate.

**Farbod:** You can say it in German. / Du kannst es auch auf Deutsch sagen. [?]

**Mentor:** Weißt du, Lacke? Lackierung.

**[00:07:00]** **Farbod:** Like spray paint or like ...

**Mentor:** Yeah, yeah, yeah, okay, okay. Paint jobs.

**Farbod:** Coating, is it coating? Coating, coating.

**Mentor:** Coating, yes, yes, yes. Right, paint job, coating.

**Farbod:** Paint job.

**[00:07:10]** **Mentor:** In this case, a lot of times you have a similar situation where you have a lot of different variations. And you basically ... they kind of set up a robotics, I think it's a robot arm, based on a robotic system, based on an existing UR, or KUKA maybe, I don't know, maybe it's also interchangeable. **[00:07:20]** But then they introduced like a computer vision model that kind of scans the surface, scans the dimensions and then basically, based on that information, it says: okay, here are different, like, sizes, different surface bendings, different coating layer strengths, right? I don't know what the different ones are. **[00:07:40]** And this is a really good case where, because you have high variance, you have a lot of different parts that are always a little bit different in shape, so traditional programs don't really work in that case, right? **[00:08:00]** Sure, in their case, I mean, they're working directly with the system integrator, right? So they're much more open to using new [?] technology to introduce to their existing customers, which are mostly like automotive companies, whoever do the coating or need the coating, right? **[00:08:20]** So a lot of times it's really just as a first step to understand: okay, is there actually enough feasibility to use an AI solution?

**[00:08:30]** **Farbod:** But for these cases, it's feasible?

**Mentor:** It's absolutely feasible, yeah. But a lot of times it isn't.

### Three Ways to Make a Robot Do a Task

**[00:08:30]** **Farbod:** It isn't, yeah. Because they might not have that much better capabilities in the programming and changing of the template of the robots and ... **[00:08:40]** We have three ways to do that, right? We have like a programming a robot to do it. You can do autonomous programming, faster programming. You have tele-operations, which will do, like, basically with the ... or VR.

**Mentor:** Yeah, yeah, yeah.

**[00:09:00]** **Farbod:** Or you will provide a VLM and VLA models, that you will train that model to do object detection and do that percent [?]. These are the three only ways that we have right now in robotics to do a thing.

**[00:09:10]** **Mentor:** I wonder if the last one, to be honest, has high viability in the long run, because we already see that with GPT, Astra [?] and all the other like generalized LLMs, they're getting to the stage where I don't really ... I mean, that's just like looking into the future, right? I don't know, but I feel like we're getting to the point where the specialized robotics models are not that necessary, where it's much more generalist.

**Farbod:** Exactly.

**[00:09:30]** **Mentor:** Where it's much more about, like, for example, like force, contact, grip strength, all these kind of things are much more important. **[00:09:40]** Like, for example, with M-Kind [?], right, they also introduced like ... I don't know how it works exactly, but it's like a force mechanism that kind of pushes the surface and understands, okay, how much pressure it has to put on the surface. So it kind of sends the information back.

**[00:09:50]** **Farbod:** Motion detections.

**[00:10:00]** **Mentor:** The motion detection, exactly, so it can be much more detailed and much more flexible in changes. Like, you have a surface layer, right, that changes like this, for example, I don't know, then because of the touch, it can actually move around much more smoothly, as opposed to if you would just use like a computer vision model, just like with a camera, it's much more difficult to understand how far the distances [are] between the spray system and the entrance [?].

**[00:10:20]** **Farbod:** They need depth cameras, of course.

**Mentor:** Depth cameras would be the solution. This is just an example, so I'm wondering if, in the future, [we] will still rely that much on VLMs or VLAs [?].

### How to Approach a Customer

**[00:10:30]** **Farbod:** Yeah, I also agree. But for your case, you will go to a company and say: okay, we have this situation, they are [a] good situation for us, they have their abilities. For example, this carbon company that I mentioned to you. **[00:10:40]** You will provide, say: okay, you have the problem, and we have the solution. **[00:10:50]** You will first go and say, okay, let's create a digital twin, or let's create a simulation of this environment, or you will say, okay, let's just plug in the AI and API?

**[00:11:00]** **Mentor:** No, I think, like, we tried to do that in the past, like just try to provide the solution as quickly as possible, and it never works, because you have so many people at the production line who are usually, like, especially in Germany, opposed to an AI solution, so they want to see it first, right?

**[00:11:10]** **Farbod:** Risks and security.

**Mentor:** Exactly. Yeah. So a lot of things actually start with like quality assurance. **[00:11:20]** For example, as you said, I think building a digital twin would be good, but oftentimes it's like you spend money first before you actually get the money back, you know? **[00:11:30]** So it's the next step. But as you said, I think for us it's really just going to the factory and kind of doing like a shadowing process, recording by a video, understanding the whole process from start to finish, not just like the initial part, because a lot of these companies, they base their whole system on a full process, right? **[00:11:40]** So we want to understand it completely, like what quality is necessary. And then we go from there, right? **[00:11:50]** Then we just talk to them first and get all the main issues that usually occur in general. **[00:12:00]** And we kind of base that on, like, provide like a priority list. And then based on that, we're either starting with a digital twin to just, or like a simulation, to actually show it to them first, how high the error rate is, all these kind of things, right? **[00:12:10]** And then we maybe build, like, if we need to, we build like a real prototype or anything. Like, to be honest, a lot of times it doesn't go further than that, you know? **[00:12:20]** Like, a lot of times, it's not even necessarily about "oh, this doesn't work properly yet" from a technological standpoint, it's much more about that they often then decide: okay, let's push this a little bit behind in our budget schedule.

**[00:12:40]** **Farbod:** Okay, you know ... okay, now I understand. And then, if they really like the digital simulation, they will say, okay, this is really accurate, and then they will give it a try and they will say, okay, let's implement it on their own [?].

**[00:12:50]** **Mentor:** He's saying [?] that you have kind of like a situation where you build trust first and then you can build on top of that, right? But again, I think the simulation has to be based on the real world, in the sense that, yeah, it's always like ... at least that has been my experience: being at the site and looking at them and [talking] to the people directly working on-site is always much more beneficial than just like saying we're having a quick call or setting up like a simulation initially, you know? **[00:13:20]** I don't know how your experience has been, if you have been working in that space.

### Night-Time Error Handling by an Agent

**[00:13:20]** **Farbod:** Well, I find also this trust is really important. As you mentioned, many people have this problem of risk and stuff, so you have to convince them, of course. **[00:13:30]** So, the third challenge that we have to ... for example, we have this now: now your solution is implemented, now we want to, in this algorithm, we want to solve ... okay, in this, for example, you ... **[00:13:50]** We have a digital twin of the thing, and AI as our agent is connected and forecasting every ... like, you can schedule it: okay, check the whole system if there is any error. Do it, do it. **[00:14:00]** So then, when your system is connected, you have the digital twin in the operating system, then there is a problem at 3:00 a.m.: error code 304 [?]. **[00:14:10]** You can put a schedule, an agent, for during the night, and it will run and check if there is any problem, and it will identify it.

**Mentor:** Yeah.

**[00:14:20]** **Farbod:** And then it will run, for example, every 15 minutes or every 30 minutes or every one hour. And say: okay, this is the error code, the CNC or the KUKA in this section of the company has this problem, it's stopped because of this error code. What is the problem? **[00:14:30]** Problem: let's go restructure the problem, correct the problem and start the project again. **[00:14:40]** Basically that agent will do that, it will code it, it will program it again, it will continue the project again, and the process will start from where it got left off, without any human.

### Sandbox Cell Running in Parallel

**[00:14:50]** **Mentor:** Yeah, and additionally to that, right, I mean, I think we skip the step in between, from like the digital twin and then actually running it. **[00:15:00]** Like, I don't even want to say production, right? I'm just talking about like a safe sandbox environment. **[00:15:10]** I think a lot of times it's really important to say: what you just described, most of the companies right now, especially in Germany, because they're so risk aware, they want to start with like a sandboxed environment. **[00:15:20]** Like, for example, there are a few startups that just work on individual cells that basically do the same thing on a smaller scale what the production line is already doing, right? **[00:15:30]** So you have a digital twin, then you set up like a hardware sandbox in a way where you make sure that: can you kind of reproduce your solution in the real environment without touching the actual production line that is already in place, you know? **[00:15:40]** Like, so from what you just described in terms of like outages during the night: in this scenario there will still be, if something goes wrong, outages during the night in the real production line, like at the CNC machine, KUKA, whatever. **[00:16:00]** But at the same time, in parallel, you have the individual cell that runs your solution, because then for the customer, in the morning, they have the direct comparison. **[00:16:10]** So because, like, otherwise you, as the service provider, external service provider who needs to be trusted, if you need to be implemented into production, if something goes wrong initially, you're kind of fucked, you know, you kind of lose trust. **[00:16:30]** But if you can set it up first in an environment that is isolated from the rest of the production line, right? In the morning, the production head, or whoever it is who's in charge of it, can say: oh, okay, we had the outage, but what you promised us continues working, this is cool. Okay. This is actually working as you promised us. **[00:16:50]** And then you can continue implementing it more and more into the actual production. You know what I mean?

**Farbod:** Yeah. As you said, like a sandbox. [?]

**[00:17:00]** **Mentor:** I know, because, like, again, I think, for example, China, right, it's quite different, like the mentality is quite different. They're just probably going to use it, like in Shenzhen or wherever. But in Germany, especially with German Mittelstand or SMEs, you need to go like really every single individual step and make sure that everything, like every risk is kind of covered. **[00:17:20]** And then you go from there, I mean, which obviously makes it much more cumbersome and you need to have patience.

**Farbod:** So this would be the best solution to gain the trust?

**[00:17:30]** **Mentor:** Yeah, absolutely.

### Direction for the Hackathon

**[00:17:30]** **Farbod:** For us, in this hackathon [?], in what direction should we move on? Like, should we create that sandbox?

**[00:17:40]** **Mentor:** I mean, to be honest, in a one-day hackathon I think it's good enough if you have like a simulation first, like a simulated demo, right, that you can ...

**Farbod:** If you want to be ambitious, just give me that. [?]

**[00:17:50]** **Mentor:** Oh yeah, I mean, that's again like talking about ambitions, right? If we could have gotten like robotics hardware here, yeah, that was the problem.

**Farbod:** But right now, so we have two solutions: robotic, if you had robotic hardware; if you don't have it, you will go to digital twin and simulation. That's the only two paths. **[00:18:00]** So we're good to [go with] simulation. What are the things that would be cool, man, creative? I would like to dig [?] ...

**[00:18:10]** **Mentor:** Good question. I mean, you can't go any further than that if you're not even [having] that good GPU, right?

**[00:18:20]** **Farbod:** I was thinking about Isaac, but what to do? CNC machine in Isaac or KUKA robot arm in Isaac?

**[00:18:30]** **Mentor:** That's what I was thinking, like, the two of us are also talking, like, we were planning a more industrial-focused hackathon in Q1 of next year. **[00:18:40]** So we work together with another hackathon provider who's more experienced.
