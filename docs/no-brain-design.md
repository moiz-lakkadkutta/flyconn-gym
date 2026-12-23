# This fly has no brain: one-page design (2026-12-23)

Status: stage 1 of the project pipeline. The owner reviews it by playing the first version (Gate A).

**Hook.** "This fly has no brain. Watch it walk." Then a race: no brain against real wiring. Bet first.
The brainless fly wins.

**What the player does.** Bets, watches two synced flies, then opens the workbench and unplugs parts:

| Part | Made by | Unplugged means |
|---|---|---|
| Brain wiring | the connectome (or a scrambled one) | no brain: constant drive only |
| Leg program | hand-written (FlyGym controller) | no stepping command reaches the legs |
| Go signal | hand-written (constant 1.0) | the brain alone sets the speed |
| Brake wire | hand-written (escape neuron -> slow down) | the escape signal is ignored |
| Steering volume | hand-chosen scale | "turned up": this brain's turn signal is scaled to its own maximum |

**Interface (owner's pick, 2026-12-23).** Live sport. The race fills the screen, and the four hand-made
parts hang off the wired fly as cables that are pulled out one at a time.

**Two depths (2026-12-23).** The simple version shows one cable and one question at a time, with no numbers
or part names. "I know this field" shows all four cables, distances, methods and a choice of rival.

**What a second go teaches.** Every go changes the start (seed), the wiring or the part. The seeds
show that the leg program alone drifts left or right; the wirings show which changes need the *real*
wiring; the parts show which changes are ours. A ledger collects what each go showed.

**What a professional keeps (stage 4, after Gate A).** One command that writes a report separating
wiring from controller for real, rewired, sign-shuffled and no-brain flies: paired differences, t
intervals, the share of null draws that match the real wiring, and provenance.

**Data.** New recordings, MaleCNS v1.0 (CC BY 4.0), the k = 3 subgraph and shared scale of spread-v3
condition B, 0.8 s, seeds 10-17, loom from the left on even seeds and from the right on odd ones.
Default recordings must reproduce the saved spread-v3 B headings, or the script stops.

**Drawing.** Leg and body positions come from the physics. The head is drawn at a fixed place in front of
the thorax, because this body model has no separate head.

**What could mislead, and what we do.**
- *Natural-looking legs look like brain work.* "The leg program does the stepping" is drawn into the
  animation itself, so a screen recording keeps it.
- *Slowing looks like fear.* The page says that we wrote the rule "escape signal -> slow down". The
  wiring only sets how strong that signal is.
- *Steering drama.* The default is the shared scale, where steering differs by about a degree. The
  turned-up version is labelled as our knob, with its factor, in the animation.
- *One clip is one run.* The page always offers all starts at once.
- *Chosen after seeing results:* the race question, the brake switch and the seeds shown. The slowing
  itself is exploratory: it was not a registered outcome.
- It is a rate model of 2,721 neurons with the rest of the brain silent. Nothing here is about real flies.
