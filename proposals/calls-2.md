# Proposal: call keys on a group call

**Accepted by the author 2026-12-12
([D202](../decisions.md#d202-suite-2-group-calls-carry-call-key-statements-as-a-signal));
the spec says what is so** ([calls.md](../spec/calls.md#call-keys)). Not
normative. Written for the author. Lengths are *computed* with
[encoding.md](../spec/encoding.md)'s rules and [link.md](../spec/link.md)'s
packet layout.

## What it is for

[D192](../decisions.md#d192-post-quantum-group-calls-sign-with-20-second-call-keys)
has each device on a group call in a space of
[space suite 2](../suites/space-2.md#group-calls) sign its frames with an
Ed25519 **call key** made every 20 seconds, bound to it by a **call key
statement** of about 2,530 bytes signed by its suite 2 space key. Suite 2
leaves to the calls document how statements travel, how a voice is named,
and what a frame covers. [calls 1](../spec/calls.md#frames) says none of
them, so suite 2 cannot become normative until it does, and until then
software does not ring in such a space
([D180](../decisions.md#d180-nine-calls-and-interface-readings) #3).
Requirements served: R8 and R10, in spaces that hold against a forger with
a quantum computer.

Between two people nothing changes: their frames carry no signature, the
session is the call ([calls.md](../spec/calls.md#live)).

## The design in brief

1. **Statements are flooded on the call's links**, as a new signal kind,
   `key`: each device passes each statement it takes to every other link
   once, and a new link gets every statement held before any frame.
2. **A voice is named as in suite 1**, `first8(BLAKE3(space key))`, for
   suite 2 the first 8 bytes of the key's fingerprint. A frame adds one
   byte, the call key's sequence modulo 256.
3. **A frame signature covers every byte of the frame but itself**, and the
   call id, under `"cardinal space 2 call frame"`. The statement keeps
   `cardinal space 2 call key`.
4. **A key's statement goes 2 seconds before its first frame**, and each key
   signs for 20 seconds. A frame under a key not held yet is dropped, not
   held, and is no forgery.
5. **A section of calls.md, not calls 2.** No device that speaks calls 1
   without it can be on such a call, so nothing is misread.

## 1. How a statement travels

A link datagram carries at most 1,167 bytes of data after the packet and
frame headers, and a statement is 2,536 bytes (both computed,
[section 6](#6-sizes-and-costs)). So it goes on a stream, whatever else is
chosen.

Every device on the call or carrying it checks every new frame, and
presence goes to every link, pruned or not
([calls.md](../spec/calls.md#passing-frames-on)), so each needs every
voice's statement, not only those on that voice's tree.

| | How | Cost per link | Fails when |
|---|---|---|---|
| A. Flood on links | Each device sends its own statements, and passes each it takes, once, to every other link. A new link gets every statement held, before frames. | Each statement once per link, in the direction it came first. About 137 B/s a voice. | Every link of a device drops statements: it hears nothing of those voices, failing closed, as when every link drops frames. |
| B. Along the tree | A statement goes where the voice's sound goes, to links that have not pruned it. A link that grafts gets the current one first. | Less: pruned links get none. | Presence floods past the tree and could not be checked. Every parent change and graft needs a statement first, and frames race it. |
| C. Fetched on demand | A frame names a key not held; the device asks the link that brought it. | Least. | Every key change stalls every voice at every hop for a round trip, since a relay passes on only what it checked. Any frame makes a device ask. |

**Recommended: A.** It needs no knowledge of the tree, it is the same for
presence and sound, and a late joiner, a new parent and a graft all need
only "a new link gets what is held". At household sizes it costs a few
hundred bytes a second a link, the order of the presence already flooded.
Lazy push can come later for large calls ([question 9](#7-open-questions)).

### The message

A statement travels as a signal of a new kind, 7, `key`, one to a stream on
the `ephemeral` service, in the real-time class, written and finished as
signals are ([calls.md](../spec/calls.md#signals)):

| Key | Field | Type |
|---|---|---|
| 0 | kind = 7 | uint |
| 1 | space: the group | bytes(32), a space id |
| 2 | call | bytes(16), the call id |
| 6 | the statement | record: [space suite 2](../suites/space-2.md#group-calls)'s keys 1 to 5, and no others |

The ids are there because a session can be a link of several calls, and
the statement's signature covers them.

- **Size.** A `key` is at most **2,700 bytes** encoded (2,594 with a
  five-byte sequence, computed); every other signal stays at most 192. One
  longer, or whose field 6 is not such a record, with exactly those five
  keys of those types and lengths, is malformed: reset with reason 3.
- **Not between two.** Between two people it is reset with reason 0.

### Sending and passing on

- **Its own.** A device whose person is on the call sends each of its
  statements on each of the call's links, timed as [section 4](#4-rotation)
  says.
- **Passing on.** A device on the call, or carrying it, sends each
  statement it [takes](#taking-a-statement) at once to every other link of
  the call, once each, and passes on no other.
- **A new link.** Before any frame there, a device sends every statement it
  holds whose window is open here: its own, then those of voices heard in
  the last half second, then the rest. A presence frame may still arrive
  first, since datagrams and streams race; it is dropped, and the next, at
  most 5 seconds on, is heard.
- **Nowhere else.** No `key` goes on a session that is not a call's link.

### Taking a statement

A device takes a `key` from a session with a member device, for a call it
is on or carries in that space, and ignores any other. It does not wait for
the link: the `join` that makes it is on a stream of its own and may come
second ([link.md](../spec/link.md#streams)). Then, in order:

1. **Whose.** Its voice is `first8` of statement field 2. Field 1 is a
   member who has not left and is not contested or frozen, and field 2 the
   fingerprint of a space key of the space's suite listed, in effect, for
   one of that member's member devices in the log held here. Field 1 not a
   member: ignored. The listing not held yet: the device **keeps** the
   message, the last one for each voice, at most 16 for the call, until
   the member's log is read again (at most once a second, as for an unknown
   voice), and drops one kept for 30 seconds.
2. **Old.** For each voice a device remembers the newest sequence it took on
   the call, and whether it took the one before. A statement is old unless
   its sequence is newer than the newest, or is the newest less one and
   that one was not taken. An old one is ignored unread: not checked, not
   passed on, and it opens no window.
3. **How often.** One newer than the newest is taken only where the newest
   was taken at least **10 seconds** before, by this device's clock;
   otherwise it is ignored unread. An honest device's come 20 seconds
   apart. This keeps one member from flooding the call with valid
   statements, each checked and passed on by every device.
4. **Checked.** The signature is checked as space suite 2 checks a call key
   statement, under its context, over `space id || call id ||
   varint(sequence) || call key`, with the message's space and call ids.
   The call key must be an Ed25519 key not of small order
   ([crypto.md](../spec/crypto.md#signature-verification)).
5. **Forged.** A statement that fails was made up by the device that sent
   it, since devices pass on only what they took: that link is let go, as
   for a [forged frame](../spec/calls.md#frames).
6. **Taken.** The key is held for the voice, and its window opens from the
   moment the statement first reached this device. A device holds only a
   voice's newest key taken and the one before it: when a newer one is
   taken, any other goes, window open or not. So an old statement handed
   to a late joiner by someone who broke its key lasts only until an
   honest link's current one comes ([question 5](#7-open-questions)).

## 2. Voices and frames

**A voice** stays `first8(BLAKE3(space key))` over the key's bytes. For
suite 2 that is the 1,312-byte key, whose `BLAKE3` is its fingerprint, so
the voice is the first 8 bytes of the fingerprint the statement names. It
does not change with the call key: Plumtree's parents, the 512 numbers
remembered, presence and routing words all stay per voice, as in calls 1.
A member device with no space key of the space's suite in effect has no
voice.

**A frame** in a space whose suite signs frames with call keys:

| Bytes | Field |
|---|---|
| 8 | voice |
| 4 | number, big-endian |
| 1 | key: the call key's sequence, modulo 256 |
| 64 | signature, Ed25519, by that call key |
| the rest | payload: one frame of voice, or nothing |

- **Why a key byte.** A device holds at most two keys a voice, with
  consecutive sequences, so one byte names one without fail. Without it, a
  frame under a key whose statement has not come would fail against both
  and look forged, and its link be let go; with it, "no such key here" and
  "forged" are told apart, and one check is made, not two.
- **Numbers** are per voice, as in calls 1, across key changes, so a frame
  cannot be played again under the next key.
- **Routing words** (`prune`, `graft`, `have`) are unchanged; they name
  voices and are signed in neither suite.

**Checking a frame**, in place of calls 1's "Checked" and "Forged":

1. **New** is decided first, by number, as in calls 1. An old frame goes
   nowhere and needs no key.
2. **The key** is the one held for the frame's voice, with its window open,
   whose sequence modulo 256 is the key byte. Where there is none (its
   statement has not come, its window closed, or the voice is no member
   device's), the frame goes nowhere and is not remembered: it makes no
   parent, draws no `prune`, and the voice is not counted as heard. Another
   link may bring it again.
3. **The signature** is checked against that key. A frame that fails was
   made up by the link that sent it, which is let go.

A relay without a voice's statement passes none of its frames on, and its
`have` names only voices it checked, so it draws no `graft` for them.

## 3. What is signed

**A frame**, by the call key, Ed25519 verified as crypto.md says, over

`"cardinal space 2 call frame" || call id || voice || number || key || payload`

the string as its 27 bytes of ASCII, the number as 4 bytes, the key as one:
every byte of the frame but the signature, and the call id. Every field
before the payload has a fixed length, so the bytes read one way only, as
in suite 1's `"cardinal call frame v1"`.

- **The space id is left out**: the statement binds the call key to the
  space and call. The call id is added, as suite 1 adds it, so that a frame
  cannot be moved to another call even under a key misused in two.
- **The string names suite 2**, as
  [D126](../decisions.md#d126-every-signed-text-names-its-suite-and-a-hybrid-key-holds-two-keys)
  asks of every signed text, and as suite 2's other strings do. A later
  suite with call keys writes its own. calls.md lists it, since suite 2
  leaves what a frame covers to the calls document.

**A statement** keeps suite 2's context, `cardinal space 2 call key`, and
message, `space id || call id || varint(sequence) || call key`. That
context is question 9 of [fresh-start-notes.md](fresh-start-notes.md#open-questions),
the writer's string awaiting the author; it is recommended as it is. The
identity id and fingerprint need not be in the message: the key that signs
names the device.

## 4. Rotation

| When, on the device's clock | What it does |
|---|---|
| It joins the call, or calls | Makes a call key, sequence *s*, sends its statement on every link, and signs with it at once. |
| A new link is made | Sends there the statements it holds, before frames. |
| 18 s after it began signing with *s* | Makes key *s*+1 and sends its statement on every link. |
| 20 s after it began signing with *s* | Signs with *s*+1, and never again with *s*. |

- **The lead.** A key's statement goes **2 seconds** before its first
  frame, but for a device's first key on a call. So, but at a join, every
  device holds a key before frames under it come, and frames do not stall
  at a key change.
- **The window.** A device takes frames under a key for 30 seconds from when
  its statement reached it. The sender uses it from about 2 seconds after
  sending it until 22 seconds after, so a frame may come about 8 seconds
  later than its path's usual delay and still be taken, far past the 12
  seconds after which a silent link is gone. 2 s and 20 s are **wire
  values**, since others size the window to them; 30 s is suite 2's.
- **Sequence.** A device's first statement on a call has as its sequence the
  time in seconds since 1970; each after it, the next. Keys come 20 seconds
  apart, so one that left and came back starts past where it was, as frame
  numbers do. One that comes back within 10 seconds keeps its schedule and
  sends its current statement again, since a new one would be refused
  ([step 3](#taking-a-statement)).
- **A frame under a key not held yet** is dropped, not held. Holding would
  buffer unchecked bytes from any link for the one case the lead does not
  cover, a new link's first round trip, which costs a joiner at most a
  presence frame and the first moments of a voice that starts as the link
  is made.
- **The clock** is the device's running time, counting sleep, never set,
  so a window a phone sleeps through is closed when it wakes. Only the
  sequence's first value uses the time of day.
- **Carrying.** A carrier has no voice and makes no keys; it takes and
  passes on others' statements.

## 5. Where it is written

[D129](../decisions.md#d129-ringing-is-a-wire-document-with-its-own-version)
makes a change that calls 1 would misread a new document, named by its
hash, with signals on a service of that name and labels that hash it in;
an addition stays calls 1.

**Recommended: a section of calls.md, "Call keys",** applying in a space
whose suite signs a group call's frames with call keys, as suite 2 does. It
is an addition, because no device that speaks calls 1 without it can be on
such a call:

- Software that does not know suite 2 holds such a space unjudged
  ([evolution.md](../spec/evolution.md#a-space-suite-a-device-does-not-know))
  and is never on its calls.
- Suite 2 becomes normative only with this section, so software that
  implements the suite implements both.
- calls 1 already says that a device that cannot check a suite's frames
  does not ring. The section adds that it neither links nor carries, so it
  is never sent a `key` or a frame of the new layout.

So `ring`, `join`, `end`, `ongoing` and `declined` stay as they are on
service 7, the call's channel keeps its label, and a device that cannot
take part still gets the `ring` and says, as D180 #3 has it, that the call
"uses a format this app doesn't read".

**Against calls 2.** A new document would move every signal of every call
to a 32-byte service and change every label; software would speak both, a
group of mixed software would ring on two services, and the text would be
calls 1 again with this section in it. If the author wants a version all
the same, it should apply only where the suite says so, keep ringing on
service 7, and hash its name only into the call's channel and the `key`.

With it, calls.md's "Not yet" and "What a call holds" stop pointing to a
new version, its [table](../spec/calls.md#timers-and-limits) gains 2,700
bytes, 2 s, 20 s, 10 s and 16 kept, and suite 2 points to the section.

## 6. Sizes and costs

All computed. Link overhead: 32 bytes a data packet (16 header, 16 tag),
25 a datagram frame. The sequence, being a time, takes five bytes.

| | Bytes |
|---|---|
| Statement | 2,536 |
| `key` signal carrying it | 2,594 |
| On the wire, with stream frames and packets | 2,737, in 3 packets |
| Frame header (suite 1: 76) | 77 |
| Largest payload (suite 1: 1,091) | 1,090 |
| Presence frame, as a packet | 134 |
| Voice frame at 32 kbit/s (voice.md's 4-byte count and 80 bytes of Opus), as a packet | 218 |

**Per voice per link**, one statement every 20 seconds: 2,737 / 20 = **137
bytes a second**, about 1.1 kbit/s. Suite 2 says about 125, from the
statement alone; the rest is the link's framing. Beside a speaking voice on
a tree link, 50 × 218 = 10,900 bytes a second, it is 1.3%.

**Per link**, statements only, *N* people on the call (each statement once,
in the direction it came first; twice only where both ends pass it at the
same moment):

| *N* | 3 | 6 | 10 | 20 | 50 |
|---|---|---|---|---|---|
| Bytes a second | 411 | 822 | 1,370 | 2,740 | 6,850 |
| kbit/s | 3.3 | 6.6 | 11 | 22 | 55 |

Presence, flooded alike, is a 134-byte packet a voice every 5 seconds,
about 27 bytes a second a voice a link, a fifth of statements. A device
with 4 links on a call of 10 moves about 5.5 kB a second of statements. **A
new link** gets up to two statements a voice: for 10 people 27 to 55 kB at
once, 0.2 to 0.4 seconds at 1 Mbit/s.

**Work.** Each device makes one Ed25519 key and one ML-DSA-44 signature
(0.25 ms on the desktop, about 1 to 4 ms on a phone, estimated) every 20
seconds, and checks each statement once: *N*/20 ML-DSA-44 checks a second,
2.5 for 50 people, under 2 ms a second on a phone's small core (estimated
from [pq-signatures.md](pq-signatures.md#15-sizes-and-costs)). Copies of a
statement taken are not checked. Frames cost one Ed25519 check each, as in
suite 1.

## 7. Open questions

1. **Section or calls 2.** *Recommended:* a section, as
   [section 5](#5-where-it-is-written) argues. D192 and suite 2 say "a
   version of calls.md", which the author would amend.
2. **The statement as a signal** with its own limit, 2,700 bytes beside
   192, or a message on a service of its own named by hash. *Recommended:*
   the signal: the same senders, session rules and reader.
3. **The statement's context**, `cardinal space 2 call key`, the writer's
   (fresh-start-notes question 9). *Recommended:* confirm it, and its
   message, as they are.
4. **Drop or hold frames under a key not held.** *Recommended:* drop. The
   lead leaves only a new link's first round trip uncovered; holding means
   a buffer of unchecked frames per link that anyone on the call can fill.
5. **A stale statement handed to a joiner.** Keeping only the newest two
   keys limits a broken old key to a joiner whose every link is the
   attacker's, for 30 seconds. Closing it needs a time in the statement,
   refused when far from the receiver's clock, which suite 2's "holds only
   these keys" forbids. *Recommended:* accept it: the attacker must hold a
   member device, break a key, and be the joiner's only way in, and could
   then keep it from hearing anyone anyway.
6. **The 2-second lead and 20-second period as wire values.**
   *Recommended:* yes; others' windows are sized to them.
7. **The 10-second limit on a voice's statements.** It stops one member's
   valid statements being checked and flooded without end, at the cost of
   up to 20 seconds unheard for a device that restarts, loses its schedule,
   and is back within 10 seconds. *Recommended:* 10 seconds.
8. **The sequence starting at the time in seconds.** Suite 2 says only that
   it counts statements. *Recommended:* say so in calls.md; four bytes a
   statement, and no count kept across a restart.
9. **Large calls.** Flooding is 55 kbit/s a link for 50 people.
   *Recommended:* accept it now, and design lazy push (announce, then pull)
   with [groups over 200](../decisions.md#d177-large-friend-spaces-come-by-succession-not-a-break),
   when calls that large are built.
10. **Pictures.** [video.md](../basics/video.md#groups) signs pictures by
    the suite 1 space key under `"cardinal call picture v1"`.
    *Recommended:* video.md, being Basics, adds the key byte and `"cardinal
    space 2 call picture"` for suite 2 spaces, under the same keys and
    windows; calls.md says only that a group's format signs as frames do.
11. **Statements kept until a log comes**, 16 a call for 30 seconds, so a
    newcomer is heard when their log arrives. *Recommended:* keep them.
12. **The clock.** *Recommended:* one that counts sleep and is never set
    (as Linux's `CLOCK_BOOTTIME`), written as a property, not a name.
