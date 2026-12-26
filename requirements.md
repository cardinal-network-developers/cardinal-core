# Requirements

**Draft, 2026-12-03. Not normative.** The yardstick for changes, written
from what the author needs Cardinal for. [principles.md](principles.md) says
what a person should be able to do; this page says which of those things
real uses need now, and how much of each.

The question everything here answers: **how can the trust that exists
offline help route and protect data between people who want to interact
digitally?** The answer the design already gives: trust makes connections.
Once two people are connected they talk directly, or through a device one of
them chose. A friend introduces you once; they do not carry every letter.

## The uses

In the author's order. Each one is something a person does today with
another tool.

1. **My own files.** One folder the same on a laptop, a desktop and a
   phone: documents, media, projects. (Today: Dropbox, or an rsync job.)
2. **Share with the household.** "Share with" someone at home, from the
   file manager.
3. **Messages and calls.** Texts and calls with family and friends far
   away, including phones with no SIM, on Wi-Fi only. (Today: Signal, and a
   WebRTC app over a VPN.)
4. **The wall calendar.** Two people's calendars shown together on a wall
   device, which can also place calls. (Today: a browser kiosk.)
5. **Family chat.** A group of relatives, most of them not technical,
   reached through an always-on device the author runs. (Today: GroupMe.)
6. **Friends, not followers.** Posts to the people one cares about, and
   meeting friends of friends a small number of steps away. (Today:
   Facebook.)
7. **The one-room schoolhouse.** Each child owns their work; a parent or an
   agent grades it in a way the child cannot alter; books per class.
   (Today: e-ink tablets.)

## What Cardinal must do

Only what Cardinal itself must provide. What an application can do on top
is the application's business.

| # | Requirement | Uses | Now |
|---|---|---|---|
| R1 | Add a device with one short code; every device then shows everything, and small ones fetch on open. | 1, 3 | built |
| R2 | One folder, the same on every device, with history; when two devices changed the same file apart, both versions are kept and shown. | 1, 2 | built |
| R3 | Everything works offline and merges when devices meet again, with nothing lost. | all | built |
| R4 | A lost, stolen or sold device is cut off from another of the person's devices; contacts learn it when they next connect. | all | built |
| R5 | The person can be told when something is held on only one device. | 1 | partly: between their own devices that keep everything; copies spread over smaller ones, and a target number, specified ([D329](decisions.md#d329-copies-are-a-target-and-what-you-view-is-yours-to-drop), [D330](decisions.md#d330-copies-spread-by-asking-not-by-record)), not built |
| R6 | Meet someone once, in person or by an invitation sent any way at all, or through a mutual contact; after that, reach them with no server, phone number or account. | 2, 3, 5, 6 | built |
| R7 | Reach people whose devices are behind NAT or asleep: messages wait on an always-on device the recipient chose; calls connect through any willing device of either side. | 3, 5 | built |
| R8 | A sleeping phone rings within two seconds, and a call's delay is not noticed. A call carries sound, and video when both ends have it. | 3, 4 | built; old phones open |
| R9 | Nothing arrives from a stranger. The most anyone can send unasked is one small unit, with a token the recipient issued. | 3, 5, 6 | built |
| R10 | A call among several people of a family, without one device carrying all the traffic. | 3, 4, 5 | built |
| R11 | Messages and files shared with a person are in one place: their conversation and their folder. | 2, 3 | built |
| R12 | Groups: an admin adds people; the owner removes them. Someone removed keeps what they had and sees nothing new. | 5, 6, 7 | built; nobody can remove anyone once the owner is gone |
| R13 | Recognise the same person over time, contact or not: your names for them, when first and last seen, and a warning when a name looks like another person's. | 5, 6 | not built |
| R14 | Meet friends of friends a few steps away, each step deciding for itself, as introductions do in person: two or three steps usually, four to six at most. Far enough to feel wide, without any global view. | 6 | one step built |
| R15 | One person's always-on device serves another household: holds their messages, connects their calls, keeps copies they ask for. | 5 | partly: own devices and contacts' messages and calls; storage for others specified ([D331](decisions.md#d331-a-contact-can-store-for-another), [D332](decisions.md#d332-a-host-that-only-stores-serves-a-spaces-members)), not built |
| R16 | An application keeps its records in spaces without holding keys; the person grants which spaces and what it may do; nobody can alter another's records. | 4, 7 | partly |
| R17 | An agent (a grader) acts with only the powers it was given, under its own name. | 7 | specified, not tried |
| R18 | Large write-once content (photos, video, books) is stored once per space and fetched by whoever opens it. | 1, 7 | built |
| R19 | Recover after losing every device. | all | by the words with a host or any contact's help, or by guardians, who are in base 1 ([D119](decisions.md#d119-guardians-are-in-base-1-what-a-recovery-keeps-is-owed)); what a recovery keeps is the person's review of each space ([D212](decisions.md#d212-after-a-loss-the-person-reviews-each-space)); built; vectors owed. By the sheet from a contact who stores for them ([D333](decisions.md#d333-the-words-bring-everything-back-from-a-contact-who-stores)): specified, not built. With the help of a contact who does not store ([D341](decisions.md#d341-the-words-work-with-any-contacts-help)): specified, not built |
| R20 | When someone else holds the person's words, it is noticed and said plainly. | all | two claims by the words make the identity [contested or frozen](spec/identity.md#contested-identities), which every device says; built; vectors owed |
| R21 | What is signed and stored keeps its meaning forever. What passes between running devices may change, with a version. | all | the freeze list is written and answered ([D114](decisions.md#d114-the-base-is-what-is-signed-and-stored) to D128); the freeze waits for the suite |
| R22 | A programmer with these documents alone can build software that works with everyone else's, for example a Mac client. | all | untried: one implementation |
| R23 | A device or a person with little room takes part while keeping less than everything, as long as someone keeps it all: their own always-on device, or a generous relative's within its quota. | 1, 5; later, large shared spaces | content on open built; content spread over devices each too small for all of it specified ([D330](decisions.md#d330-copies-spread-by-asking-not-by-record)), not built; history: light holders specified, not built; part of the current state: not designed |
| R24 | A person's own space that their friends join and read, with one writer and up to about 10,000 readers added over years, where each reader's cost when the key changes stays small. Reaching followers beyond friends is relaying, not one space. Getting there is updating the software and succeeding one's spaces, never starting over ([D177](decisions.md#d177-large-friend-spaces-come-by-succession-not-a-break)). | 6 | base 1 holds about 175 members a space; the mechanism is open ([later.md](later.md#large-groups)) |

R19 and R20 are where the uses alone do not decide how much is needed. The
household that keeps its recovery sheet could recover with the sheet and
its own devices, and freeze on a conflict. Guardians serve the person who loses the
sheet too: the grandmother test and constraint 4 of the principles. How much
of recovery that justifies was the recovery review's question. The author
answered it: guardians are in base 1 (D119, 2026-12-05), and what a
recovery keeps is the person's review of each space (D212, 2026-12-14).

Asked for, and met by applications on top rather than by Cardinal itself
([basics/](basics/README.md)): video formats, mail (a titled thread in a
conversation), and a clipboard shared among one's own devices. Each needs
only what the table already lists.

## Simplifying assumptions

The uses allow these. Each removes work; each is a condition to check
again if a use changes.

1. **You know everyone you deal with**, or a person you know introduced
   them. So there is no directory, no search for strangers, and no hiding
   who talks to whom from the people in between.
2. **Circles are small**: a household, a family, a group of a few dozen.
   Every member can keep a full copy of a group's records; one with little
   room keeps less (R23), since someone else keeps it all.
3. **Usually someone in a circle has a reachable always-on device.** When
   nobody does, devices still find each other on a local network.
4. **One person's devices trust each other.** A stolen one is cut off by the
   others; there is no voting among them.
5. **People settle what software cannot.** When two valid claims conflict
   and nothing signed says which is right, the software freezes and says so;
   the people involved settle it among themselves.
6. **What can be rebuilt does not belong in a space**: build output, caches,
   downloads. So a space holds work people make, which changes at the speed
   of people.
7. **Partitions last days or weeks in these uses.** Nothing in the design
   depends on how long, so the longer ones the principles name cost nothing
   extra. If one ever does, these uses win.

## Not required

Each was proposed or asked about at some point. None answers a use above.

| Not required | Why not |
|---|---|
| Public spaces, or any global view | Physics gives no global view, and nothing promises one. What feels wide comes from friends of friends a few steps away (R14). |
| Checking applications' data | Applications arrive, and are trusted, by means outside Cardinal. What survives is a description of the data and links an application uses; any program that writes that data correctly is an implementation of it. Cardinal handles identity and connections, and the base's own rules, such as author-owned nodes. |
| Hiding the sender from the people passing something along (onion routing) | Anonymity is a non-goal; R14 uses introductions, which name who introduced. |
| A rule that someone vouches before a person is added | The admin who adds someone already vouches. Who first added a person is information to keep, not a rule to check. |
| Global names, directories, phone numbers | Assumption 1. |
| Consensus or a shared clock | Partitions are normal; nothing needs them. |
| A kind of space for rapidly changing data | Assumption 6; an application's records go in as nodes. |
| Post-quantum signatures on every space entry | R21: decided 2026-12-12. Identities are post-quantum from birth ([D183](decisions.md#d183-roots-are-fixed-device-keys-are-swappable)); each space names its suite, and moves to a stronger one by succession ([D190](decisions.md#d190-a-space-moves-to-a-stronger-suite-by-its-genesis)). |
| Storing one copy for several spaces | Each space keeps its own; repeated storage is accepted. |
| Erasure coding across devices | Whole copies on enough devices meet R5. |
| Built-in content rules | Communities decide; the protocol enforces consent. |
| Fitting one company's platform rules | An app that cannot be built without changing the specification is not built. |
| Paid content and its protection | Kept possible (references and chunks can be handed out by id), never designed. |

## Where the principles reach further than the uses

The simplicity review should look hardest at whatever exists only for these:

- **Goal 9, pooling compute** with friends' devices: no use needs it.
- **Years-long partitions** (the nomad test): free today (assumption 7);
  worth checking that it stays free.
- **Guardians** (goal 7): see R19 and R20.

## How to use this page

- Every proposal names the requirement it serves and the simplest way to
  meet it, "nothing, it already works" included.
- A proposal that serves none becomes a line in [later.md](later.md), not
  a branch.
- A "why is it like this?" is answered by checking whether the conditions
  above still hold. A change follows only if one fails.
- A requirement is added when a use is added or a condition fails, and the
  line says which.
