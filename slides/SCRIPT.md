# Optimus: talk track

Keys: arrows or space to move, `f` fullscreen, `t` elapsed time. Slides about 2 minutes, plus the live demo.

## 1 Title (15 s)
I'm Fero, and this is Optimus. It keeps one record per robot cell, from the first customer enquiry to the hundredth stop.

## 2 The three challenges (30 s)
Three everyday problems around one robot cell. First: a new part variant arrives and someone rewrites the robot program by hand, every time. Second: a customer sends an enquiry and the engineer starts from a blank page, which takes days. Third: a machine stops in the night shift and nobody who knows the cause is there.

## 3 Demo (live)
Switch to the app at http://localhost:4173. Order: the factory running, then 1 Variant to program, 2 Enquiry to concept, 3 Night shift.

## 4 Architecture (45 s)
Each challenge is one pipeline of small agents, and all three share the same cell record. The blue step reads text; a language model may help there, and every value it reads is checked against the original words. The grey steps are computed in code, so every number has a source. The black step is a named person who releases. Challenges 1 and 2 run in the demo; the night shift is a scripted example of the design.

## 5 Conclusion (30 s)
Three things we take away. One record can serve all three problems. Let models read and let code decide. And keep people in the loop: a named person releases every concept and program. Thank you. (The video loops while you take questions.)
