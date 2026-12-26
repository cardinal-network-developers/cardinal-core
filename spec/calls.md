# Calls

Status: draft. Normative. This is **calls 1**, a wire document with a
version of its own. It is not part of the frozen base: nothing here is
signed and stored, so it may change, with a new name, as the
[Version](#version) section says ([D129](../decisions.md#d129-ringing-is-a-wire-document-with-its-own-version)).

This document says how a device rings someone, how a call is answered,
joined and ended, and how its frames travel: between two people, and among
the members of a group with no device at the centre. A programmer with this
document, [link.md](link.md) and the documents it points to can build
software that rings, and is rung by, any other that follows it.

What a call holds is an application's. A frame is carried without being
looked at, except where a format's own document asks the carrier to read
part of it. [basics/voice.md](../basics/voice.md) and
[basics/video.md](../basics/video.md) are the formats Cardinal's own clients
use; they are Basics, and not normative.

Nothing in a call is stored. A call between two people is in their
relationship, and a call among more is in a group
([profiles.md](profiles.md#a-group-made-for-a-call)). What a device
remembers of its calls, such as a group's last call, is its own.

Numbers in this document are of two sorts. **Wire values** are ones every
device must use, because another device counts on them. **Reference
values** are what the reference service does where the choice is each
device's own; they are given so that software behaves alike, and are not
required. The [table](#timers-and-limits) lists both.

## Version

This document is calls 1. Its signals go on the link's `ephemeral`
service, 7, and its channels are labeled as [below](#channels).

- **A change gets a new name.** A change that a device speaking calls 1
  would misread is a new document, named by the 32-byte `BLAKE3` of that
  document. Its signals go on the stream service of that name
  ([link.md](link.md#streams)), and its channel labels hash that name in,
  so that no device reads the bytes of one version as another's. Service 7
  never carries call signals that mean anything else.
- **Adding needs nothing.** A new kind of signal, or a new field, is no new
  version: a device ignores a kind it does not know, and a field it does
  not know ([encoding.md](encoding.md#unknown-fields)). Where this document
  says how a value it does not define is read, as it does for field 3, a
  new value is read so, and needs no new version where that reading will
  do.
- **Overlap is the software's choice.** Software that speaks a later
  version keeps speaking this one with peers that speak only it, for as
  long as it chooses.
- **Not known.** A device resets a stream of service 7 whose message is
  malformed with [reason](link.md#streams) 3; one with a signal between two
  people of a kind it does not know with reason 2, message not known, and
  tells its person that the other speaks something it does not; and one it
  does not take from that sender with reason 0. A contested or frozen
  sender's it drops in silence ([Who may send one](#signals)). In a group
  it ignores a kind it does not know.

## Where it travels

### Signals

A **signal** is one message on a stream of the `ephemeral` service, 7
([spaces.md](spaces.md#ephemeral-messages)), opened in the real-time class
([link.md](link.md#priority)). The sender opens a stream, writes the signal
as one message, and finishes the stream. A receiver reads the first message
only.

A signal is a record:

| Key | Field | Type |
|---|---|---|
| 0 | kind | uint |
| 1 | space: the relationship or group the call is in | bytes(32), a space id |
| 2 | call | bytes(16), the call id |
| 3 | a number, whose meaning the kind gives | uint |
| 4 | on `ring` in a group: who called | bytes(32), an identity id |
| 4 | on `answer`: the formats taken | list of bytes(32) |
| 5 | on `ring` between two: the formats offered | list of bytes(32) |
| 6 | on `key`: a call key statement | record ([Call keys](#call-keys)) |

| Kind | Signal | Between two people | In a group |
|---|---|---|---|
| 1 | `ring` | yes | yes |
| 2 | `answer` | yes | no |
| 3 | `end` | yes | yes |
| 4 | `join` | no | yes |
| 5 | `ongoing` | no | yes |
| 6 | `declined` | no | yes, between a person's own devices |
| 7 | `key` | no | yes, on a call's links, in a space whose suite signs frames with call keys ([Call keys](#call-keys)) |

Field 3, kind by kind:

| Kind | Field 3 | Meaning |
|---|---|---|
| `ring`, in a group | absent | for the whole group |
| | 1 | for some only ([Ringing some](#ringing-some)) |
| | any other | the ring is ignored |
| `ring`, between two | any | not looked at |
| `end`, between two | absent | as the [table](#ending) says: a no, or nobody answered |
| | 1 | another of the person's devices answered |
| | 2 | another of the person's devices said no |
| | 3 | busy |
| | 4 | this device cannot take the call: it takes none of the formats offered |
| | any other | as absent |
| `end`, in a group | any | not looked at |
| `join` | 1 | the device only carries the call |
| | any other, or absent | its person is on the call; senders write 0 |
| `ongoing` | 1 | two or more are on the call it names |
| | any other, or absent | fewer; senders write 0 |
| `declined` | any | not looked at; senders leave it out |
| `key` | any | not looked at; senders leave it out |

A receiver reads these rules:

- A signal is at most **192 bytes**, encoded, and a `key` at most **2,700
  bytes**. A stream whose signal is longer, or is not a record with fields
  0, 1 and 2 of the types above, is reset with reason 3, malformed.
- A field 3 that is not a uint is read as a number no kind defines.
- In a list of formats, an item that is not 32 bytes long is skipped, of
  the rest only the first eight are read, and a format named twice counts
  once.
- The `ephemeral` service carries other messages too. A message there
  whose field 0 is bytes, not a uint, is not a call's signal; what it is,
  its own document says.

**Who may send one.** Signals pass only on sessions between a person's own
devices, and on sessions between the devices of two contacts: a session with
a contact's device ([link.md](link.md#keys)), or one opened with an
invitation once the relationship it made exists. A signal on any other
session is reset with reason 0, unread. A device sends a signal about a
space only to devices of that space's members
([spaces.md](spaces.md#ephemeral-messages)), and its own person's.

A device takes no signal, between two or in a group, from a device of an
identity it knows to be [contested or
frozen](identity.md#contested-identities), other than its own person's:
such an identity is treated as a non-member, and nothing it sends about a
space is taken. The refusal is silent: the device drops the message and
sends nothing back, no `reset` and no `end`
([D139](../decisions.md#d139-contested-and-frozen-senders-are-refused-silently),
[D146](../decisions.md#d146-an-ambiguous-identity-is-a-non-member-from-its-cut)).

A signal names a space. Between two people it is the relationship space the
two share; in a group, the group's space id.

### Channels

A call's frames travel in link datagrams ([link.md](link.md#datagrams)), on
channels labeled from the space id and the call id. `||` is concatenation;
a format's name is its 32 bytes, and `"routing"` is those 7 bytes of ASCII.

| Channel | Label | Class | Carries |
|---|---|---|---|
| the call's channel | `first16(BLAKE3(space id \|\| call id))` | real-time | voice; in a group, every voice's frames and presence, signed |
| a format's channel | `first16(BLAKE3(space id \|\| call id \|\| format name))` | interactive, unless the format's document says otherwise | that format's frames |
| routing | `first16(BLAKE3(space id \|\| call id \|\| "routing"))` | real-time | in a group, routing words |

Sound comes first: voice goes in the real-time class and other formats in
the interactive class, so a link short of room drops pictures before words.
A device takes datagrams on a call's channels only on the sessions the call
is on: between two people, the call's session; in a group, its
[links](#links). Every datagram fits one link datagram frame.

## Formats

A **format** says what the frames of a call hold. Its name is the 32-byte
`BLAKE3` of its document. Voice is
[basics/voice.md](../basics/voice.md).

- **Offered.** A `ring` between two people names, in field 5, the formats
  its caller offers: one or two, each once. Two at most, so that a ring
  stays within 192 bytes. A ring that names none offers voice, in
  voice.md's format.
- **Taken.** An `answer` names, in field 4, those of them its sender takes.
  A format that was not offered counts for nothing. An `answer` without
  field 4 takes voice only, where voice was offered, as software from
  before formats does.
- **Taken again.** On a live call between two people, either side may send
  a new `answer` on the call's session, the caller too. It names what its
  sender takes from then on, of what the ring offered, and replaces what
  that side took before. The other side sends it only that. A device takes
  a new `answer` from the call's session as soon as the call is live there,
  even before it has begun carrying frames.
- **Channels.** Voice keeps the call's channel. Each other format has its
  own channel, so a device never decodes frames of a format it did not
  take. A device sends a format other than voice only where the other side
  takes it, and gives its person no frames of a format it does not take.
  Every format offered has its channel from the moment the call is live,
  since a later `answer` may take it.
- **None taken.** A device that takes none of the formats a ring offers
  says that someone called and that this software cannot take the call. It
  does not ring as if it could, and answers `end` with field 3 = 4 on the
  session the ring came on. The caller shows that this device cannot take
  the call, and the person's other devices go on ringing ([D180](../decisions.md#d180-nine-calls-and-interface-readings)).
- **In a group,** signals name no formats. A group's call carries voice, on
  the call's channel, signed and passed on as [Frames](#frames) says.
  Another format in a group is its own document's to define, framed and
  signed as frames are, on its own channel
  ([basics/video.md](../basics/video.md#groups) does so for video). A
  device that does not know such a format passes none of it on.

**Draft names.** Until a format's document is published, software may name
it `BLAKE3("cardinal draft format: " || short name)`, the short name in
UTF-8. A draft name is for software not yet released to the public: a
released client names published documents only, so that a draft is never
the way round writing one down ([D73](../decisions.md#d73-a-ring-names-its-formats-video-is-vp8-in-rtp-sound-first)). The draft names in
use today are those of `voice 1` and `video vp8 1`.

## Between two people

A device takes a signal between two people only where its field 1 is the
relationship space it shares with the sender, and the sender is a contact
its person has not refused, whose contact node does not say it is for a
recovery (field 13,
[profiles.md](profiles.md#guardians-and-recovery-normative)). Otherwise, and
for `join`, `ongoing`, `declined` and `key`, it resets the stream with reason 0,
and for a kind it does not know with reason 2, unless it takes no signal from that sender, when it is 0 ([D170](../decisions.md#d170-six-readings-from-the-node-round)), but for a contested or frozen sender's signal,
which it drops in silence ([Signals](#signals)). Fields 3 and 4 of a `ring` between two people are
not looked at.

### Ringing

The caller's device:

1. Makes a **call id**: 16 random bytes.
2. Sends a `ring`, with field 5 if it names formats, on each session it
   has with the other person's devices. A session that looks open may be
   one left on a network the other device has since left. So it may first
   ask each session for an answer ([link.md](link.md#keepalive-and-idle)),
   and look for the other person through their hosts and its own devices
   ([hosts.md](hosts.md#looking-for-someone)) where it has no session with
   them. It rings every session it has, answered or not. The reference
   service waits at most 1.5 seconds for those answers.
3. Goes on looking for the other person's devices while the call rings,
   and rings once each device it finds that it has not rung. The reference
   service looks at once, and again after 6 and 12 seconds.
4. Ends the call after **45 seconds** with no answer
   ([Ending](#ending)).

A device that receives a `ring`:

- Where it is ringing already for that call id from that person, takes it
  as the same call, not a second one. It goes on ringing, and answers on
  the session this ring came on.
- Where it holds any other call, live, calling or ringing, answers `end`
  with field 3 = 3, busy, on that session. Two people who ring each other
  at the same moment each find the other busy.
- MAY limit how often one person rings it. A ring past its limit is
  answered as busy, and nothing rings. The reference service takes five
  rings from one person in two minutes.
- Otherwise rings, for **45 seconds**, and keeps the formats offered.

Signals go on streams of their own and can change places. A device that has
had an `end` for a call from a person before that person's `ring` for it does
not ring, and counts the call as that `end` says. It remembers such an `end`
for 45 seconds, as long as a call rings.

So every device of the person that has a session with the caller's device
rings, and each stops as [Ending](#ending) says.

### Answering

The device whose person answers sends `answer` on the session the ring came
on last, with field 4 where the ring named formats. The call is live there.

The caller's device, still calling, takes the first `answer` for the call
from any device of the person it rang. The call is live on that answer's
session. It then sends `end` with field 3 = 1 on each other session it has
with that person's devices, so that they stop ringing.

An `answer` for a call that is not calling on the device that receives it,
because it ended or never was, is answered with `end`, no field 3, on that
session, so that its sender does not think it is on a call.

### Ending

| What happens | The device sends `end` | On | Which the other side reads as |
|---|---|---|---|
| The caller hangs up before an answer, or its 45 seconds pass | no field 3 | every session with the other person's devices | nobody answered: missed |
| The rung device's person says no | no field 3 | the session the ring came on last | a no. The caller sends `end` with 2 to the person's other devices: said no on another device |
| The rung device is busy, or past its limit | 3 | the session the ring came on | busy. The caller sends `end` with no field 3 to the person's other devices: nobody answered |
| Another of the person's devices answered | 1 | each other session, from the caller | answered on another device |
| The rung device's 45 seconds pass | nothing is sent | | the caller's own 45 seconds, which began first, end the call (below) |
| The rung device's person calls someone else, or calls a group | no field 3 | the session the ring came on last | a no |
| Either side of a live call hangs up | no field 3 | the call's session | the call is over |

What a device does with an `end` for the call it holds:

- **Ringing:** an `end` from any device of the caller stops it. Field 3 = 1
  says another of its person's devices answered; 2, that another said no;
  anything else, that nobody answered.
- **Calling:** an `end` from any device of the person rung ends the call.
  Field 3 = 3 says they were busy; anything else, that they said no. The
  caller then tells that person's other devices, as the table says.
- **Live:** only an `end` on the call's session ends it. Any other is
  ignored: a device that is not on a live call has no say in it.

A live call also ends when its session closes.

A rung device whose 45 seconds pass sends nothing. Its caller's own 45
seconds began first, and when they pass, its `end` tells every device it
rang that nobody answered. An `end` from the rung device would say no, and
the caller would tell the person's other devices that they said no on
another. Software from before this rule, the reference service up to 0.1.30,
sends `end` with no field 3 here; a caller that has not ended yet reads it
as a no, as it reads any such `end`.

### Live

Each datagram on the call's channel is one voice frame, as voice.md makes
it, with nothing added. Each datagram on a format's channel is one frame of
that format, as its document makes it. Voice goes whenever the call is
live; another format goes only where the other side takes it.

## In a group

A call among more than two people is a call in a group: a group the people
share, or one made for the call
([profiles.md](profiles.md#a-group-made-for-a-call)). It has no centre, so
that no device carries everyone's traffic, and members who do not know each
other can still talk.

### Who takes part

- A device takes part in a group's calls once its person has joined the
  group ([spaces.md](spaces.md#holding-a-space)). One that has only been
  offered the group does not ([Someone only offered the
  group](#someone-only-offered-the-group)).
- It takes a group's signal from a device of a member who has not left the
  group, its own person's other devices among them, and not from one it
  knows to be contested or frozen ([Signals](#signals)).
- It ignores a signal that names a call id it knows in another space.
- It ignores, in a group, a kind it does not know, and `answer`.
- The **member devices** of a group are the devices of its members who have
  not left, as their identity logs held here say: each key of a member's
  log that has a link key ([identity.md](identity.md#keys-and-powers)). A
  log that is contested or frozen, other than its own person's, gives
  none.
- A member device's **voice** is `first8(BLAKE3(its space key))`, over the
  bytes of its [space key](identity.md#space-keys) of the space's suite in
  effect in its log ([Frames](#frames)): in space suite 2, the first 8
  bytes of the key's fingerprint. A device with none has no voice.

Signals and frames go only on sessions. So a group's call reaches only the
member devices that a device has sessions with: its own person's, and
those of members who are its person's contacts, never through hosts. A
member who is nobody's contact on the call, and whom no device that
[carries](#carrying) the call links, is not reached.

### Ringing a group

The caller's device makes a call id, 16 random bytes, and sends a `ring`
with field 4, its person's identity id, and no field 3, on every session it
has with member devices, its own person's other devices among them. Where a
call with someone on it is going on in the group already, it joins that one
instead ([Joining again](#joining-again)). It is on its own call at once,
and **calling**: the call is live once anyone else is on it, as a `join`
from a device whose person is on it, or a new frame, shows. It also asks
each of those sessions to [link](#links). After **45 seconds** with nobody
else on it, it ends the call ([A caller who gives
up](#a-caller-who-gives-up)).

A device that receives a group's `ring` does this, in order:

1. **Which ring.** Field 3 absent: for the whole group. Field 3 = 1: for
   some only. Any other field 3: the ring is ignored, and counts towards
   nothing.
2. **For some.** A ring for some is taken only from a device of the caller
   its field 4 names; otherwise it is ignored.
3. **How often.** It MAY limit how often one member rings it, counting
   every ring from that member's devices, passed on or not; never its own
   person's devices. A ring past the limit is ignored, and nothing is sent
   back. The reference service uses the same limit as between two people,
   counted per person across both.
4. **A call going on.** Where this device is on, or carries, another call in
   the same group with someone on it, and is not only
   [probing](#joining-again) it, it answers `ongoing`, naming that call in
   field 2, with field 3 = 1 if two or more are on it and 0 if not. It does
   nothing more with the ring. Someone is on a call where its person is on
   it and it is live, or anyone has been heard on it in the last 12
   seconds.
5. **Passing it on.** A ring for the whole group, the first time this
   device sees its call id, it passes on to every session it has with
   member devices, except those with the device it came from: a `ring` with
   the same fields 1, 2 and 4, and no field 3. It does so whether or not it
   rings itself. A ring for some is never passed on. The device remembers
   the call ids it made, rang for and passed on; the reference service
   keeps the last 64 of each.
6. **Its own person's call.** A ring from one of its own person's devices
   that names its person in field 4 is a call they made. It does not ring,
   and counts as rung for that call.
7. **Ringing.** Otherwise it rings for 45 seconds, unless it has rung for
   that call before and the ring is for the whole group, or it holds any
   call. Holding a call, it sends nothing back, and nothing rings; the one
   exception is [a ring that comes before a call has
   ended](#a-ring-that-comes-before-a-call-has-ended).
   **Who called** is known only from a ring that came from one of the
   caller's own devices and names them in field 4. A caller named by
   anyone else counts for nothing. A device ringing for a call whose
   caller it does not know yet learns it from such a ring when it comes.
8. **Carrying.** It may then [carry](#carrying) the call.

### How a person's devices stop ringing

Every device of a member that a ring reaches rings: each that has a session
with the caller's device, or with a member device that passes the ring on.

- **Answered on one of them.** The device that answered sends `join` to
  every member device it has a session with, its own person's included
  ([Links](#links)). A device ringing for that call stops when one of its
  own person's devices sends it a `join` for the call with any field 3
  other than 1: the call was answered on another device. A device that gets
  one counts the call as rung for, as it does with `declined` below, whether
  or not it is ringing yet: the `join` can come before the ring, which is on
  its way over another session.
- **Said no on one of them.** The device that said no sends `declined` to
  each of its own person's other devices it has a session with, and nothing
  to anyone else: in a group there may be nothing the person has accepted
  to say it in. A device ringing for that call stops when one of its own
  person's devices sends it `declined` for the call: it was said no to on
  another device. A device that gets one counts the call as rung for: one
  keeping a ring for it until it can ring drops it, and none rings for it
  again, unless its caller rings its person [by name](#ringing-some). A
  `declined` from anyone else's device is ignored. A device whose 45 seconds pass sends nothing: the
  person's other devices have their own.

  It is a kind of its own, not an `end`: in a group an `end` on a session
  is that device leaving the call's link ([Links](#links)), and a device
  that says no may [carry](#carrying) the call, linked to its person's
  other devices. Software that does not know `declined` ignores it, as a
  kind it does not know, and rings on until its time runs out or the
  caller gives up.
- **The caller gives up.** Those the caller's device rang stop, as nobody
  answered ([below](#a-caller-who-gives-up)).
- **Rung by a ring passed on.** Nobody can take a passed-on ring back, and
  such a device may not know who called. It rings until its time runs
  out, unless one of its own person's devices answers or says no.

A call that is only ringing gives way to one the person makes, and is said
no to: in a group, `declined` goes to the person's other devices, as above;
between two people, `end` goes to the caller ([Ending](#ending)).

### Ringing some

A caller may ring some of a group's members and not the rest
([D94](../decisions.md#d94-a-ring-may-be-for-some-of-a-group)). Its device
sends a `ring` with field 3 = 1, and field 4 its person, to the devices of
the members its person named, and no `ring` to anyone else. It sends it
once to each device for each time its person asks, on one session however
many it has with that device, and only while the call is still its
person's. Where it has no session with a named member who is a trusted
contact, it looks for them once
([hosts.md](hosts.md#looking-for-someone)) and rings any device it finds.
The members named are its person's contacts: a member who is not one
cannot be rung this way.

A device takes such a ring only from a device of the caller it names, and
rings for it as for any ring, but never passes it on. Since nobody passes
it on, each one is its caller asking: it rings even where the device has
rung for that call before, within how often that member may ring.

Ringing some makes no call of its own. It is a call in the group like any
other, rung to fewer. A caller already on the group's call, live or still
calling, rings those named into that call: this is how someone just added
to a group whose call is under way is rung. Otherwise it starts the group's
call, or joins the one going on, and rings those named. A member who was
not rung and calls the group is taken into the call as into any call going
on there ([Joining again](#joining-again)).

### Someone only offered the group

Being added to a group is an offer ([profiles.md](profiles.md#group)).
Until its person accepts, a device takes no part in the group's calls: it
passes no ring on, links to nothing and carries nothing. One thing reaches
its person there, a call from whoever added them
([D93](../decisions.md#d93-a-ring-reaches-someone-a-group-is-offered-to-and-answering-joins-it)).

From another person, such a device takes only a `ring` and an `end`, and
only from a contact of its person's who has not been refused and is not for
a recovery. A `ring` rings when all of this holds:

- **The offer.** The device holds an offer of a group, written by that
  contact in the relationship the two share, and in the group that offer
  names, an entry of that contact's added its person: a valid entry with an
  `add_member` of them, the genesis included, from which no valid `leave`
  of theirs descends. Any member who is a contact could write an offer;
  only whoever added them may ring.
- **The group.** The `ring` names the group the offer names, or one that
  succeeds it through any number of successions, each of which the device
  follows ([spaces.md](spaces.md#following)). The group the `ring` names
  has not ended: a ring in a group that has been succeeded does not ring.
- **Its members.** The device holds that group, and it has opened and shows
  that contact and its person as members who have not left.
- **The caller.** The `ring` comes from a device of that contact and names
  them in field 4. Its field 3 is absent or 1.
- **Room.** The device holds no call, as for any group's ring, except as
  [a ring that comes before a call has
  ended](#a-ring-that-comes-before-a-call-has-ended) says.
- **No decline.** The person has not declined the group, nor one it
  succeeds, and has not joined it.

Field 3 = 1 changes only whether the device may ring again for a call it
rang for. The ring counts towards how often that contact may ring.

**A ring that comes first.** The offer and the ring travel apart, so a ring
can come before the offer, or before the group has opened. A device keeps
such a ring where it comes from a contact's device, names that contact in
field 4, has field 3 absent or 1, and names a space that is not one its
person declined or joined, nor one held here as anything but a group, nor
an ended or succeeded group. It keeps only the last such ring from each
contact. It counts once, when it comes, towards how often that contact may
ring, and one past the limit is not kept. Its time runs from when it came:
it rings once the rest holds, for what is left of 45 seconds, and is let
go after that.

**It rings only while all of this holds.** A device ringing for such a call
looks again whenever anything changes, and stops as soon as any of it no
longer holds: its person declined the group, on that device or another of
theirs, or the caller left the group, or the group was succeeded or ended.
Declined, the call was declined; otherwise it was missed. A group its
person joined meanwhile, on another of their devices, is no such thing: the
call rings on, as a call in a group they are in. Everything is checked
again when the call is answered; where any of it no longer holds, the
answer fails, joins nothing, and the ringing stops.

**Answering is accepting the group.** Software says so where the call
rings, and takes no answer that does not say the person was told
([interface.md](../interface.md#requests), `call-answer`). The device joins
the group as it would on its person's word ([profiles.md](profiles.md#group)),
writing what joining writes, with their answer about naming their hosts
where they must be asked, a no where none is given
([hosts.md](hosts.md#telling-others-where-to-reach-you)), and then joins the
call. Where the group cannot be joined for a reason that may pass, the call
is not answered, and goes on ringing. Where the call stops ringing while the group is being joined, the
group stays joined and the answer fails: what was written stays written.
Saying no to the call is not saying no to the group: it writes nothing, and
the offer stays until the person joins the group or declines it.

**Its person's other devices.** From its own person's devices, a device
that only holds the offer takes two things: a `join` for the call ringing
there, with any field 3 other than 1, which stops the ringing as answered
on another device; and a `declined` for that call, which stops it as said
no to on another device ([above](#how-a-persons-devices-stop-ringing)). It
ignores every other signal from them about that group.

### A ring that comes before a call has ended

A call between two people that is to take in others is ended, and its
people are rung in a group ([profiles.md](profiles.md#a-group-made-for-a-call)).
The caller's device ends the one call and then rings the other. But the
`end` and the `ring` travel apart, and the `ring` can come first.

So a device whose call, calling, ringing or live, is between its person and
someone, and that gets a group's `ring` from a device of that same person
naming them in field 4, keeps the ring, only the last such one. Its time
runs from when it came. It rings once that call has ended, for what is left
of 45 seconds, where what let it ring still holds then: the group is one
both are in, or one its person was offered as above. Where the call between
the two has not ended within 45 seconds, the ring is dropped, and nothing
rings. A ring kept for this may be kept for an offer too: it rings once
nothing holds it back. The caller's `end` for that group call drops it.

### Links

A **link** is a session with a member device that both ends use for the
call.

- **Asking.** A device whose person is on the call, or that carries it,
  sends `join` on each session it has with member devices, its own
  person's other devices among them: field 3 = 1 where it only carries the
  call, 0 where its person is on it. It does so when its person calls,
  answers or joins, and when it begins to carry. Then it looks again now
  and then, and asks each such session it has no link on. The reference
  service looks every 5 seconds, asks one session at most every 30, and
  asks a session whose link went silent at its next look. On a call with
  a device, its device is in use ([sync.md](sync.md#neighbours)), so one
  that lost its session looks for it again.
- **Answering.** A device on the call, or carrying it, that gets a `join`
  for it makes that session one of the call's links, or keeps it as one.
  It answers with its own `join` where the link is new, and otherwise at
  most every 5 seconds, since the other may have lost its end of it. On a
  new link, where its person is on the call, it also sends a presence
  frame there at once, so that the other counts it.
- **Unknown call.** A device that gets a `join` for a call it is neither on
  nor carrying may [carry](#carrying) it, and otherwise ignores it.
- **Leaving.** `end` on a link is that device leaving the call; the call
  goes on for the rest. A `join` with field 3 = 1 says its person has left,
  or was never on it.
- **Let go.** A link goes when its session closes, when nothing has come
  on it for 12 seconds, when it sends a [forged frame](#frames) or a forged
  [statement](#call-keys), when it sends `end`, or when its device is no longer a member device. The
  reference service looks at the group's members every 5 seconds.

### A caller who gives up

A device that called and leaves the call having heard nobody else on it
sends `end`, no field 3, to each device it rang, on the session it rang it
on: whether it rang the whole group or some of it, and whether its person
ended the call or it rang out.

A device ringing for that call stops when such an `end` comes from a device
of its caller, as [Ringing a group](#ringing-a-group) learned who that is,
and counts the call as one nobody answered. A device keeping a ring for
that call, until it can ring, drops it. A device that carries the call and
hears someone on it other than the device that sent the `end` takes the
`end` as the caller leaving a call that goes on, and rings on: on the wire
the two are the same `end`. An `end` from another member's device stops no
ringing: a member who only passed a ring on cannot take it back.

Signals go on streams of their own and can change places. A device that has
had an `end` for a call from a person before that person's `ring` for it does
not ring, and counts the call as that `end` says, as it does between two
people ([Ringing](#ringing)).

### Joining again

A call can be going on when someone calls the group: a person who left it
and calls again, or one who calls while others talk. They are taken into
it, and nobody can pull them into a call that is not going on.

- **Ongoing.** A device rung for a call in a group that has another call
  with someone on it answers `ongoing` ([Ringing a group](#ringing-a-group),
  step 4).
- **Probing.** A device calling the group, with nobody else on its call
  yet, that gets `ongoing` naming another call in that group, with field
  3 = 1 or from its own person's device whatever field 3 says, does this:
  where it already hears someone on the named call other than the device
  that said so, it joins that call at once. Otherwise it links to it on
  that session only, with `join` field 3 = 1, for at most **8 seconds**.
  Once a new frame comes on that call from a voice other than that
  device's, it joins it. Joining, it takes part in the named call first and
  then leaves its own, with `end` on its own call's links, so that at no
  moment does it only carry. After 8 seconds without, it leaves the named
  call. An `ongoing` with field 3 other than 1, from another person's
  device, is ignored.
- **Calling where a call goes on.** Calling a group whose call this device
  is on or carries, with someone on it, joins that call at once and rings
  nobody. A call there that nobody is heard on is ended first, with `end`
  on its links.
- **At once.** Two who call a group at once, before anyone answers, make
  two calls, and whoever is rung joins the first that rings them.

### Carrying

A device that [helps others](hosts.md#devices-that-help) carries its
groups' calls whether or not its person is on them. A device that does not
help others carries none.

- **When.** On a `ring` it took ([Ringing a group](#ringing-a-group), step
  8), or a `join` for a call it does not know, it carries the call where
  all of this holds: it has sessions with two or more member devices; it
  is on no call in that group, and carries none there with anyone on it;
  and it carries fewer calls than its own limit. A carried call in the same group that nobody is
  on gives way to the new one, with `end` on its links. The reference
  service carries one call in each group, and four in all.
- **How.** It asks every member session to link, with `join` field 3 = 1.
  It passes frames on as any device on the call does, has no voice, and is
  not counted.
- **Until.** It stops, with `end` on its links, once it has had fewer than
  two links for 20 seconds, or nobody has been heard on the call for 15
  seconds, or it no longer helps others.
- **Its person leaving.** A device whose person leaves a call it can carry
  goes on carrying it while it has two or more links, and sends `join`
  field 3 = 1 on each of them; with fewer, it leaves.

### Frames

In a space whose suite signs frames with call keys, a frame is laid out,
signed and checked as [Call keys](#call-keys) says, and the rest of this
section holds of it. In a space of space suite 1, every datagram on a group call's
channel is a **frame**:

| Bytes | Field |
|---|---|
| 8 | voice: `first8(BLAKE3(space key))` |
| 4 | number, big-endian |
| 64 | signature |
| the rest | payload: one frame of voice, or nothing |

- **Signature.** By the device's space key of
  [space suite 1](../suites/space-1.md#group-calls), over
  `"cardinal call frame v2" || space id || call id || voice || number ||
  payload`, the string as its 22 bytes of ASCII, the space's id as its 32
  and the number as its 4: an
  Ed25519 signature over those bytes, verified as
  [crypto.md](crypto.md#signature-verification) says
  ([D187](../decisions.md#d187-every-device-lists-a-space-key-for-every-suite-it-implements)).
  The string is space suite 1's. A device has one space key for every
  space of the suite, and whoever starts a call picks its id, so without
  the space's id a member of two groups could play what someone said in one
  into a call of the other
  ([D350](../decisions.md#d350-four-repairs-from-the-encryption-review)).
- **Presence.** A frame with no payload says only that its device is on
  the call.
- **Numbers.** A device's first frame on a call has as its number the time
  in fiftieths of a second since 1970, modulo 2^32; each frame after it,
  presence or sound, has the next. So one that left and came back goes on
  past where it was. Numbers count round: `n` is after `m` when
  `(n − m) mod 2^32`, read as a signed 32-bit integer, is positive.
- **New.** A device remembers, for each voice, the newest number it has
  seen and which of the 512 before it. A frame is new if its number is
  after the newest, or is fewer than 512 behind it and not seen. Any other
  is old, and goes nowhere.
- **Checked.** A device checks every new frame, before it does anything
  with it, against the space key of the member device whose voice it
  names. Every one, even one that comes straight from that device, since
  it goes on to others who check it too. A frame whose voice is not that of
  a member device known here goes nowhere and is not remembered. So
  someone just added is heard by a device once it holds the entry that
  added them, and their log. The reference service reads its members' logs
  again for an unknown voice at most once a second.
- **Forged.** A device passes on only what it checked. So a frame whose
  signature fails against a key the receiver holds was made up by the
  device that sent it, and that link is let go.
- **How many.** A device takes at most **500 frames a second** from one
  link on the call's channel, counting every frame, new or old, and drops
  the rest unread.
- **Heard.** A device whose person is on the call gives its person each new
  frame of sound, its payload and its voice. Presence is heard by no one.

### Passing frames on

Each voice settles into a tree along the quickest paths, held twice over,
that heals when a link goes, decided by each device from what it sees
itself ([Plumtree](https://asc.di.fct.unl.pt/~jleitao/pdf/srds07-leitao.pdf)).

- **Its own.** A device sends its own frames of sound to every link but
  those that pruned its voice, and its presence to every link.
- **Presence.** A new presence frame goes on to every other link, pruned or
  not, at most once a second for each voice. It settles no routing.
- **Sound.** A device passes a new frame of sound to every other link that
  has not pruned its voice, where the voice is one of the
  [few](#a-few-voices) passed on now.
- **Two links for each voice.** A device takes each voice from two links,
  its **parents** for that voice, those it came on first. A link that has
  brought the voice nothing for 2 seconds is a parent no more. A link that
  brings a frame of the voice, new or not, becomes a parent where there are
  fewer than two. Where there are two already, one that brings a new frame
  takes the place of the parent that last brought a frame first longest
  ago, or never; one that brings a frame that is not new is told `prune`.
  Where a `graft` has made three, the parent of the three that last brought
  a frame first longest ago, or never, is a parent no more as soon as it
  brings a frame that is not new, and is told `prune`.
- **Its own voice back.** A frame of sound of a device's own voice that
  comes back to it is answered with `prune` on that link.
- **At most once a second.** A device sends `prune` or `graft` about one
  voice on one link at most once a second.

These words go as datagrams on the routing channel:

| Word | Bytes | Meaning |
|---|---|---|
| `prune` | `1 \|\| voice (8)` | send me no more of this voice's sound |
| `graft` | `2 \|\| voice (8)` | send it to me again |
| `have` | `3` followed by up to 64 of `voice (8) \|\| number (4, big-endian)` | how far I have each of these voices; empty, only that the link is there |

- A word of any other length is ignored. A `prune` or `graft` about a voice
  that is not a member device's is ignored, and so is each such voice in a
  `have`.
- **Saying `have`.** To each link, a device says `have` for the voices,
  its own among them, that the link pruned and whose newest frame came, or
  was sent, in the last half second, each with that newest number. The
  reference service says so every quarter second. Every link hears
  something at least every **2 seconds**: an empty `have` if nothing else.
- **Hearing `have`.** A device that has never seen a voice a `have` names,
  or is more than 10 frames behind it, asks for the voice on that link
  with `graft`, and takes that link as one of the voice's parents.
- **Silence.** A link that has sent nothing, frame or word, for **12
  seconds** is taken for gone.

### A few voices

A device passes on the frames of sound of at most **six** voices at once:
those that began speaking first, of those heard in the last half second.
So traffic stays flat however large the group, and software sends no
frames of sound while its person is silent.

### Who is on it

Every **5 seconds**, and on a new link, a device whose person is on the
call sends a presence frame. Anyone from whom a new frame, sound or
presence, has come in the last **12 seconds** is on the call. One that sent
`end`, or a `join` with field 3 = 1, has left. A device that called is on a
live call once anyone else is. A device whose person is not on the call
says nothing for them.

### Call keys

This section applies to group calls in a space whose suite signs a group
call's frames with call keys, as
[space suite 2](../suites/space-2.md#group-calls) does
([D192](../decisions.md#d192-post-quantum-group-calls-sign-with-20-second-call-keys),
[D202](../decisions.md#d202-suite-2-group-calls-carry-call-key-statements-as-a-signal)).
The suite's document says what a **call key** and a **call key statement**
are, how a statement is signed and checked, and for how long a key's frames
are taken. This section says how statements travel, how frames name and
use the keys, and when keys change. A device that cannot sign or check a
call's frames as the space's suite does neither rings, links nor carries
in that space ([What a call holds](#what-a-call-holds)).

**The `key` signal.** A statement travels as a signal of kind 7, `key`, on
its own stream, as any signal does:

| Key | Field | Type |
|---|---|---|
| 0 | kind = 7 | uint |
| 1 | space: the group | bytes(32), a space id |
| 2 | call | bytes(16), the call id |
| 6 | the statement | record: the suite's statement, with exactly its keys |

A `key` is at most 2,700 bytes. One whose field 6 is missing, or is not
such a record, with exactly the suite's keys of their types and lengths, is
malformed, and its stream is reset with reason 3. A `key` between two
people is reset with reason 0.

**Sending.** A `key` goes only on a call's [links](#links).

- **Its own.** A device whose person is on the call sends each of its
  statements on each of the call's links.
- **Passing on.** A device on the call, or carrying it, sends each
  statement it takes, at once, to every other link of the call, once to
  each, and passes on no other.
- **A new link.** Before any frame on a new link, a device sends there
  every statement it holds whose window is open: its own first, then those
  of voices heard in the last half second, then the rest.

**Taking.** A device takes a `key` from a session with a member device, for
a call it is on or carries in that space, link or not yet, since a `join`
and a `key` race; it ignores any other. Then, in order:

1. **Whose.** The statement's voice is `first8` of its field 2. Its field 1
   is a member who has not left, not contested or frozen, and its field 2
   the fingerprint of a space key of the space's suite in effect for one of
   that member's member devices in the log held here. Where field 1 is no
   such member, the `key` is ignored. Where the device does not yet hold
   the listing, it keeps the `key`, the last one for each voice and at most
   16 for the call, and goes on from step 2 when that member's log is read
   again, as for an unknown voice ([Frames](#frames)). One kept for 30
   seconds is dropped.
2. **Old.** For each voice a device remembers the newest sequence it took
   on the call, and whether it took the one before it. A statement is old
   unless its sequence is greater than the newest, or is one less than the
   newest and that one was not taken. An old statement is ignored unread:
   it is not checked, not passed on, and opens no window.
3. **How often.** A statement newer than the newest is taken only where the
   newest was taken at least 10 seconds before; otherwise it is ignored
   unread.
4. **Checked.** The statement's signature is checked as the suite says,
   with this signal's space id and call id. Its call key must be an Ed25519
   key not of small order ([crypto.md](crypto.md#signature-verification)).
5. **Forged.** A device passes on only what it took. So a statement that
   fails its check was made up by the device that sent it, and that link is
   let go; a kept one that fails when its listing comes is dropped, and
   its link, if it is one still, let go.
6. **Taken.** The key is held for the voice, and its **window** opens from
   the moment the statement first reached this device, for as long as the
   suite says (30 seconds in space suite 2). A device holds only a voice's
   newest key taken and the one before it: when a newer one is taken, any
   other goes, window open or not.

**Frames.** Every datagram on the call's channel is a frame:

| Bytes | Field |
|---|---|
| 8 | voice: `first8(BLAKE3(space key))` |
| 4 | number, big-endian |
| 1 | key: the call key's sequence, modulo 256 |
| 64 | signature |
| the rest | payload: one frame of voice, or nothing |

- **Signature.** By the call key, an Ed25519 signature verified as
  [crypto.md](crypto.md#signature-verification) says, over the bytes of
  `"cardinal space 2 call frame" || call id || voice || number || key ||
  payload` in space suite 2, the string as its 27 bytes of ASCII, the
  number as its 4 bytes and the key as its one. A later suite with call
  keys names its own string.
- **Checked.** Whether a frame is new is decided by its number, as in
  [Frames](#frames), before any key. A new frame is checked against the
  key held for its voice, window open, whose sequence modulo 256 is its key
  byte. Where there is none, because its statement has not come, its
  window has closed, or the voice is no member device's, the frame goes
  nowhere and is not remembered: it makes no parent, draws no `prune`, and
  does not count its voice as heard. It is not held for a statement to
  come.
- **Forged.** A new frame whose signature fails against the key it names,
  held here, was made up by the device that sent it, and that link is let
  go.

So a relay that holds no statement for a voice passes none of its frames
on, and names it in no `have`.

**When keys change.** Times are on the device's clock (below).

- **The first.** A device whose person calls, answers or joins makes a call
  key and sends its statement on every link, and signs with it at once. Its
  sequence is the time in seconds since 1970; each statement after it on
  the call has the next. So one that left and came back starts past where
  it was. One that comes back within 10 seconds of its last statement keeps
  the key it had and sends that statement again.
- **The lead.** **18 seconds** after it began signing with a key, it makes
  the next and sends its statement on every link; **2 seconds** later it
  signs with the new key, and never again with the old. A key so signs for
  **20 seconds**, and its statement goes 2 seconds before its first frame,
  so frames do not stall at a change.
- **Carrying.** A device that only carries the call has no voice, makes no
  call keys, and sends no statements of its own.

**The clock** counts the time that passes, through sleep, and is never set:
it is not the time of day. A window a device sleeps through has closed
when it wakes. The time of day is used only for a first sequence.

**Cost.** A statement is about 2,737 bytes on a link with its framing, so
each voice costs about 137 bytes a second on every link of the call, in
the direction it reached first: 1,370 bytes a second a link for ten people,
6,850 for fifty, computed
([proposals/calls-2.md](../proposals/calls-2.md#6-sizes-and-costs)). A new
link gets up to two statements a voice at once. Statements flood every
link for now; for calls much larger, announcing them and fetching them is
for later, with [large friend spaces](../decisions.md#d177-large-friend-spaces-come-by-succession-not-a-break).

## Timers and limits

| Value | What | Sort |
|---|---|---|
| 192 bytes | the largest signal | wire |
| 2 | formats a ring between two offers, at most | wire |
| 8 | names of formats a receiver reads from one list | wire |
| 45 s | how long a call rings; how long a kept ring waits; how long an `end` that came before its `ring` counts | wire |
| 5 s | a group call's presence, at least this often | wire |
| 12 s | on the call since last heard; a link silent this long is gone | wire |
| 2 s | every link hears something at least this often | wire |
| 500 a second | frames a device takes from one link | wire |
| 512 | numbers of a voice remembered as seen | wire |
| 64 | entries in a `have`, at most | wire |
| 2,700 bytes | the largest `key` | wire |
| 20 s | how long a call key signs | wire |
| 2 s | a key's statement before its first frame | wire |
| 30 s | a call key's window, in space suite 2 | wire, the suite's |
| 10 s | a voice's newer statement after the last taken, at least | wire |
| 16, 30 s | statements kept for a log not yet held, per call, and for how long | wire |
| 1.5 s | wait for sessions to answer before ringing | reference |
| 0, 6, 12 s | looking for the person rung, while it rings | reference |
| 5 in 2 minutes | rings taken from one person | reference |
| 64 | call ids remembered as made, rung for, passed on | reference |
| 5 s | looking for member sessions with no link | reference |
| 30 s | asking one session to link again | reference |
| 5 s | answering a `join` on a link already made | reference |
| 8 s | probing a call `ongoing` named | reference |
| 2 s | a parent that brought nothing is one no more | reference |
| 10 frames | behind a `have` before `graft` | reference |
| 1 s | `prune` or `graft` about one voice on one link; presence passed on per voice | reference |
| 0.25 s | saying `have` | reference |
| 6 voices, 0.5 s | voices passed on at once, and how long one counts as speaking | reference |
| 20 s, 15 s | a carrier with fewer than two links; with nobody heard | reference |
| 1 a group, 4 in all | calls a device carries | reference |

## What a call holds

What a frame holds is an application's: its format's document says, and
this document never does. Between two people a device carries a frame of
any format the call took without looking inside it. It looks inside one
only where that format's document asks it to, as video's viewports and
camera words do, and in a group its pictures, which a device passes on
only if it knows video ([basics/video.md](../basics/video.md)). How a
program hands frames to the service and takes them back is in
[interface.md](../interface.md), `call-media`.

A group call's frames carry space suite 1's signatures, or, in a space whose
suite signs frames with call keys, a call key's ([Call keys](#call-keys)).
In a space of a suite whose frames a device cannot sign or check, it does
not ring, link or carry, and says that the call "uses a format this app doesn't
read" ([D180](../decisions.md#d180-nine-calls-and-interface-readings)).

## Not yet

- **A sleeping phone.** A ring goes only to devices with a session.
  Nothing here wakes one that has none.
- **Formats in a group.** A group's signals name no formats, and `join`
  says nothing of what a device takes. A format other than voice in a
  group is its document's to frame, and a carrier passes on only formats
  it knows.
- **Signatures.** Frames carry a 64-byte Ed25519 signature, by a space key
  of space suite 1 or by a [call key](#call-keys). A suite that signs
  frames in any other way needs this document to say how.
