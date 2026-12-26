# Proposal: copies spread over small devices, and storage by friends

**Accepted by the author 2026-12-21, as
[D329](../decisions.md#d329-copies-are-a-target-and-what-you-view-is-yours-to-drop)
to [D333](../decisions.md#d333-the-words-bring-everything-back-from-a-contact-who-stores);
the spec says what is so** ([blobs.md](../spec/blobs.md#whose-copy-it-is),
[sync.md](../spec/sync.md#asking-without-moving),
[hosts.md](../spec/hosts.md#storage)). Not normative. This file stays as
its rationale.

## What it is for

- **A person whose devices are each smaller than their data** still has
  every photo on as many of them as they asked for, with nobody deciding
  which goes where (R5, R23).
- **A friend keeps a copy.** Ben's always-on device keeps Ana's things,
  which it cannot read (R15).
- **Grandma has one phone and loses it.** Her 24 words, and Ben, bring
  everything back (R19). Today they bring back nothing unless she had a
  second device of her own that was a
  [restore point](../spec/hosts.md#a-persons-own-host).

**Doing nothing** leaves all three unmet, and lets the account kinds
reserved for storage lapse at the freeze
([D121](../decisions.md#d121-account-kinds-8-9-and-12-wait-outside-base-1)).
This proposal finds that those kinds are not needed, and that the freeze
needs only [four small fields](#what-has-to-be-settled-before-the-freeze).

## What the author answered

- **The number of copies is a target, not a gate.** Everything goes on
  working below it, with warnings, while the person puts it right.
- **You keep what you write, one way or another.** That is your
  responsibility. A space still works where a member is too small to hold
  their own. They run the risk of losing it.
- **Nobody is under contract to keep what they view.** A copy of what you
  found useful serves you, and makes the space sturdier, until you need
  the room.
- **First N copies, then M away from home.**
- **What cannot be hidden is not pretended about**, and we default to
  trust.
- **People expect a host to serve a space's members** while they are
  offline themselves, above all one they name in a reach node.

## Words used here

- A **piece** is a chunk or an index: what a device fetches by id. It
  averages 64 KiB.
- A piece is **live** while the current state of a space refers to it.
- A **holder** is whatever can produce a piece when asked. The
  specification asks nothing else about it. A phone, a disk array, a tape
  library and a company's whole storage system are each one holder.
- A person's **own pieces** are the live ones that something they wrote
  refers to, as the state names its author, and every live piece of a
  space they chose to keep whole.
- A **keeper** is a holder among the person's own devices, and those of
  friends who store for them, that means to go on holding a piece. A
  device that fetched it only to open it is a **viewer**.
- **N** is how many keepers a person wants each of their own pieces to
  have. **M** is how many of those should be on other people's devices.

## The shape of it

1. Every one of a person's own devices keeps the **history** of their
   spaces whole, as now, light holders excepted. History is small, and is
   needed to judge what is valid. Only pieces are spread.
2. **What you write**, you keep: N copies, M of them away from home.
3. **What you view**, you hold until you need the room.
4. **Own devices sort it out among themselves.** One with spare room takes
   up what has too few keepers. One short of room drops what has enough
   without it. No record says which device keeps what.
5. **A friend's device is told**, since it cannot read. The person's
   devices send it sealed history and pieces, up to a limit the friend
   sets.
6. A friend's yes is a **promise**, and promises can fail. So devices
   **check**, and count only what the checks support.

## How many copies

Three values, all in the account space:

- the [setting](../spec/profiles.md#account) `copies`, a uint of at least
  1: N;
- the setting `copies away`, a uint: M. A friend's copy counts towards
  both, or someone with one phone could never reach 2;
- field 8 of a space node, `copies`, a uint of at least 1: **keep
  everything in this space**, whoever wrote it, at this many copies.

What is not written, software chooses, and says what it chose. The
reference service would use 2 and 1. Anything malformed counts as not
written. Where two devices wrote different values at once, the larger
counts.

**N is a target.** Nothing waits for it. Everything a person writes starts
with one copy, on the device they wrote it on, and a person with one
device stays there until there is somewhere else. The target does not move
by itself to fit what they have, since then the software would say all is
well while there is one copy. It says what is short:

- with one device, as a step in setting up: "1 of 2 copies. Add a device,
  or ask a friend to keep one";
- after that, as a warning: "312 photos have only one copy";
- where N is what limits the room: "Keeping 2 copies leaves room for about
  40 GB more. Keeping 1 would leave 190."

A person who wants one copy sets `copies` to 1 and hears no more of it.

## Own devices

### Asking

Two questions join the [`blob` service](../spec/sync.md#blob-transfer).
Neither moves the piece.

| Op | Request | Reply |
|---|---|---|
| 3 held | `{0: 3, 1: ids}`, at most 64 ids | `{0: 4, 1: list of {1: id, 2: 0 not held, 1 viewer, 2 keeper, 3 keeper of it and everything beneath it}}` |
| 5 prove | `{0: 5, 1: nonce (32 random bytes), 2: ids}`, at most 64 ids | `{0: 6, 1: list of {1: id, 2: BLAKE3.keyed_hash(nonce, ciphertext), 3: 1 if only a viewer} or {1: id, 4: 1}}`, the last meaning not held |

`held` is a claim, cheap enough to ask about everything. Asking about the
top index of each file answers for the whole file: for 1 TB in 250,000
files, about 8 MB of ids. (A friend's device cannot read an index, so it
never answers 3.) `prove` is evidence. Whoever asks must hold the piece,
to know the right answer, and a device about to drop a piece does.

**"Not held" is always a safe answer.** It makes others keep more, and
never less. So a device MAY give it whatever it holds.

### Dropping your own pieces

This replaces the check in
[Dropping a chunk](../spec/blobs.md#dropping-a-chunk), which today asks only
a holder that keeps the whole space, so that where no device keeps
everything nothing can ever be dropped.

A device that wants the room of one of its person's own pieces:

1. **Locks** it: answers `held`, `prove` and fetches for it as not held.
2. **Checks**: sends `prove`, with a new nonce, to other keepers.
3. **Deletes** it only if enough of them proved it; otherwise unlocks it.

Enough is N others, or one other keeper where the device was only a
viewer, since the keepers are then as many as before. Pieces with enough
keepers go first. **If that does not make room, it goes below N**, and the
person is told, but one other keeper must still prove it.

**A member too small to keep their own.** Someone with one full phone and
no friend storing for them has no other keeper. In a shared space the last
resort is the other members: the phone drops a piece once enough of them
prove it, as for [what it views](#what-you-view), and says "Only the
others in Family have these 40 photos now." They promised nothing, so that
is the risk the person runs, and the space goes on working for everyone.

A device MUST NOT delete one of its person's own live pieces unless
another holder has just proved it, short of its person saying so.

So a phone full of photos, with one computer at home, can still take
pictures when N is 2, as it can today. It drops what the computer proves,
and says how many photos are down to one copy.

What is no longer live goes as today, by the
[retention](../spec/blobs.md#retention) policy and with no check.

**Why this is safe.** Take the last device to lock and then delete. The
keeper that proved the piece to it had not locked it then, and none has
locked and deleted since, or that one would be the last. So a keeper
remains, in whatever order things happened; and where every device waits
for N, N remain. A search of every order, for up to four devices and N up
to 3, found the same. It also found that two things are essential: without
the lock every copy can go, and if viewers are counted the last keeper can
go. This is about dropping alone, and about keepers. Disks die, which is
what taking up is for, and other members owe nothing.

### Taking up

A device takes up copies while it
[helps others](../spec/hosts.md#devices-that-help), that is while it is
plugged in and its network is not metered, and has room to spare. It goes
through its person's own pieces in an order of its own, asks its person's other
devices `held`, and where fewer than N keep a piece it fetches it and
becomes a keeper. It asks again just before each batch, since another
device may have got there first. Two that take up the same piece at once
make one copy too many, which does no harm.

This one rule spreads new photos, fills a new device, and repairs after a
disk dies. The two rules must not chase each other when a piece is dropped
below N. So a device takes up copies only into room well beyond what it
keeps free for new things, and drops below N only when that is used up.

How much room a device gives to copies is its own setting. It keeps some
apart for opening things, so that a phone full of copies can still open a
photo.

A device whose placement is **full** keeps everything, as now. **On
demand** now also means taking up copies within its room. No new placement
is needed, and neither are the claims that
later.md sketched before this: they existed
so that copies could be counted against a promise, and here a device is
simply asked.

## What you view

A device holds what its person opened, for as long as it has room. That
serves them first: it opens at once next time, and with no network. It
serves the space too, because others can fetch it from there. **It is not
a duty.** Nobody has to keep what they did not write, and everything in
this section is guidance.

When the room is needed, a device lets viewed pieces go before anything of
its person's own. For each it locks, asks up to a certain number of the
space's other members in a random order, stops when enough of them prove
it, and deletes. Keepers and viewers both count. Call the two numbers
**ask** and **verify**. They are the software's to choose, and 20 and 2
are reasonable. If too few prove it, the device lets something else go
first, then settles for one. If nobody proves it and the room is still
needed, software says so: "This may be the last copy of Carl's video.
Remove it?"

**It is cheap in a large space, because a poor sample is safe.** A device
that does not find enough holders keeps the piece. That costs room, never
a copy. In a simulation, everyone had opened a photo, and then each member
in turn tried to drop it, with verify at 2:

| Members | Ask at most | Asked, on average | Copies after one round | After ten |
|---|---|---|---|---|
| 10 | 10 | 5 to 8 | 2 | 2 |
| 50 | 10 | 5 to 7 | 6 | 3 |
| 200 | 10 | 5 to 7 | 25 | 8 |
| 200 | 20 | 6 to 9 | 14 | 4 |

With three members in ten online the larger spaces came out much the same,
and it never fell below 2, since there every member held out for two. So
some fraction of a space holds what its
members found worth opening, and the fraction shrinks as they need the
room. Members who drop without asking weaken that, and are free to.

**Who looked at what.** A yes to `held` or `prove` from a viewer says that
its person opened the thing. A person who does not give
[read markers](../spec/profiles.md#relationship) has said they do not want
that known, so their devices answer other members "not held" for what they
only viewed.

**When someone leaves.** What they wrote stays as long as somebody holds
it. What nobody opened goes with them. No one is given the duty of keeping
it. Before a person removes someone, software says what would be lost: "31
of Carl's photos are only on his devices. Keep them?"

## A friend's device

### The offer and the yes

Storage uses the four relationship kinds that
[hosting a contact](../spec/hosts.md#hosting-a-contact) has (18 to 21),
under **an offer of its own**. The offer that exists now tells people that
the friend "holds none of their data", so a yes to it cannot be stretched
to cover storage. Software may ask both questions on one screen.

- **Host offer**, field 1, `for`: 1 is storage. Left out, the offer is for
  reach, as now. Any other value is malformed.
- **Each host serving node** under a storage offer holds a
  [grant](../spec/hosts.md#grants) with service 6 and no other, and with both
  field 5, the most bytes the device will keep, and field 6, the **days kept
  after an end** ([below](#nothing-goes-at-once)). A grant that lacks either,
  or a grant with service 6 under an offer for reach, is malformed there.
- **Yes and end** are the same nodes as now. Storage has no term. Nothing is
  renewed, and nobody is asked again.

Ben can raise or lower his limit by setting the grant. Below what is
already held, it stops new pieces and deletes nothing.

### What is stored, and under what name

Two kinds of [set](../spec/sync.md#sets), filled by Ana's devices with the
ordinary sync service:

- each space's **sealed entries**, under the space's id, as guardians
  already hold the account;
- **all her pieces**, from every space, in one set, whose label is
  `BLAKE3("stored pieces" || identity id)`.

So nothing is recorded about where anything is stored, account kinds 8 and
9 have no use here, and a succession moves nothing, since the pieces a
space carries over are already in the one set.

Ana's devices send history first. Then they send her own pieces that have
fewer than N keepers, those with the fewest first, and then those with
fewer than M copies on other people's devices, until his limit. A count of
N at home would never ask for the copy that survives a fire there; M does.
With two friends and M at 1 their rooms add up. With M at 2 each keeps it
all.

Any of Ana's devices can hold some of the pieces and not others, so the
friend's own list is what says what he keeps. Each of her devices
remembers the list and reconciles only what changed. The first time costs
32 to 66 bytes a piece: 100 to 200 MB where Ben keeps 200 GB.

Ben's device serves these sets, whole, to Ana's devices and to nobody
else. It checks every object against its id, as any host does.

### Serving the members of a space

Ana shares an album, names Ben's device as her host in it, and switches
off her laptop. The members expect the photos to open.

Where a person names a host in a space's
[reach node](../spec/profiles.md#reach), and it stores for them, it gives a
**piece** to whoever fetches it by id in a session opened with that
space's token. The host cannot read the space, so it cannot tell whether
the one who asks is still a member. It does not need to. An id cannot be
guessed, and someone who was removed never learns the ids of what came
after. They could fetch again only what they could already read. This goes
by the host's daily relay limit, which a paid host would set high.

This answers for pieces what
[D103](../decisions.md#d103-nothing-on-the-wire-for-strangers-or-the-public)
left open, and widens
[D150](../decisions.md#d150-a-token-is-heard-membership-is-served), under
which such a host serves a token holder the owner's identity log alone.

**New history** reaches members first as it does now, in
[envelopes](../spec/hosts.md#envelopes): the sealed entry itself, left in
each member's mailbox as it is written. Nothing helps where it was never
sent. That waits until its writer is back.

An envelope does not cover a member with no mailbox, a full mailbox, an
entry too big for one (it goes as the names of the newest entries, which
must then be fetched from somebody), or someone long away. So a member may
also **reconcile the space with the host, by the ordinary method**. The
host needs to read nothing for that, since the set is of sealed ids. What
it lacks is a way to know who may ask, and Ana's devices tell it, with a
storage op like the one D103 took away:

| Op | Request | Reply | Who |
|---|---|---|---|
| 6 allow | `{0: 6, 1: token, 2: list of labels}`: this token opens these sets too | `{0: 6}` | owner device |

- **Reading only.** The one who asks learns and fetches what they lack.
  The host takes nothing from them, since it cannot judge what they send
  and it would fill Ana's room. What they write reaches Ana as now.
- **Someone removed is shut out of what comes after.** A removal makes a
  successor, which is a new space with a set of its own. Where a successor
  leaves out someone the old space had, Ana's devices make a fresh token,
  allow it that set, and send it round in their reach node, as when a host
  changes. The old token opens only the old set, and still leaves
  envelopes. Where nobody is left out, the old token is allowed the new
  set too.
- **Someone who left by themselves** keeps a token that opens the set.
  They can read nothing new, but can see how much is written. Software
  gives out a fresh token then too.

A host that is a member itself, or a device of Ana's own that holds the
space, needs none of this. It serves members as D150 says.

### What Ben learns

It should be said before either agrees. Ben's device sees how much Ana keeps,
how many spaces, how big each one's history is, when things change, and where
her devices connect from. Where she names it as her host in a space, it sees
also the addresses members fetch from, and what they fetch. It never
sees names, contents or a list of members. If Ana and Carol both store with
Ben, it can tell which spaces they share, since the sealed objects are the
same. Random labels would not hide that.

Ana should hear also that Ben may stop, and Ben that he is keeping things
he cannot look at, on the strength of knowing Ana, and that the members of
her spaces may fetch from him.

### Nothing goes at once

What Ben's device has taken, it lets go only some days after it is told
to: the number in the grant's field 6, for which the reference software
would offer 30. These days start only when something is dropped or ended.
That is when:

- **Ana's devices dropped it.** They drop only what is no longer live.
  Until the days are up any of her devices can take it back. So a stolen
  phone or a hostile program cannot wipe her backup in a minute.
- **Either ended it.** The days count from when one of Ana's devices first
  heard of the end from Ben's. Until they are up his device takes nothing
  new and still serves everything. From the moment her devices hear, his
  copies no longer count, and they take up others.

A device of Ana's counts Ben's proof only in a session in which it has
first caught up with their relationship and found no end there.

Ben can always delete it all by hand. No one can be forced to keep
serving. Ana's checks will show it.

## Checking

The specification already says how, as guidance
([Counting copies](../spec/blobs.md#counting-copies)), and the reference
service already does it between a person's own devices. Four things change.

- **Any keeper is checked**, not only one that keeps everything: a friend
  against his own list, an own device against what it answered to `held`.
- **A check fetches the piece** where the checker does not hold it, which
  looks like any other fetch. Where it holds the piece, `prove` does.
- **A keeper checks itself.** It rereads its own disk over time, and stops
  claiming what no longer matches its id.
- **Silence ages.** It is still not a failure. But a keeper unheard from
  for long enough stops counting towards N, so that others take up its
  pieces. How long is the software's to choose. If it comes back, there is
  a copy too many.

Sixty pieces picked at random, about 4 MB, find a loss of one piece in
twenty 95 times in 100. A small loss takes longer to find, which is why a
keeper checks itself too.

**Failing is not a punishment.** The missing pieces stop counting, others
take them up, and the person is told plainly: "Ben's computer no longer
has some of your photos. Making another copy." It changes only what the
person's own devices count. Nobody is cut off, and nobody else is told.

## Coming back from nothing

Grandma's phone is gone. She has her words, and Ben stores for her.

1. Ben opens her name and chooses "Help Grandma come back". His device
   shows a code: its current address and link key. Her recovery sheet
   prints the same two for a friend who stores for her, and that serves
   too while his address has not changed.
2. She enters the words and scans or types the code. Her new phone
   connects and [proves](../spec/hosts.md#restore) the root key, as with a
   restore point. The device accepts that handshake because it stores for
   someone.
3. It gives her phone her identity log, and the phone adds itself.
4. The phone asks for the list of sets, fetches the histories, and opens
   them with the key her words recover. One of them is her account, which
   names everything else.
5. Pieces come as she opens things, or all of them if there is room.

This differs from today's restore only in that the device is Ben's: the
new phone does not take it for one of its own person's devices. Only with
this is it true, for someone with one phone, that the words bring
everything back. Until it is built, software should not say so.

## What has to be settled before the freeze

Only what is signed and stored
([D114](../decisions.md#d114-the-base-is-what-is-signed-and-stored)):

| Where | What |
|---|---|
| account, setting `copies` | uint, at least 1 |
| account, setting `copies away` | uint |
| account, space node (kind 2) | field 8, `copies`: uint, at least 1 |
| relationship, host offer (kind 18) | field 1, `for`: 1 storage |

With these goes the reading of a grant under a storage offer. Kinds 8 and
9 lapse, as D121 provides. Everything else here is wire or behaviour, and
may change later: `held`, `prove`, `allow`, the label, what a host serves to whom, the
days, ask and verify, and every rule about dropping and checking.

## What it costs

- **Dropping needs others within reach.** Freeing 10 GB with N at 2 takes
  about 30 MB of proofs. Fetching the pieces instead, as today's check
  does, would take 20 GB.
- **The first copy to a friend is slow.** 200 GB over a 20 Mbit/s upload
  is about 22 hours at full speed.
- **Every own device needs a file's indexes** to know its pieces, which it
  fetches like anything else.
- **A stored-for person's removed photos linger** at the friend's, sealed,
  for the days after they are dropped, and count towards his limit.

## What it does not do

- **Prove that copies are apart.** Two friends renting from the same
  company are two keepers and one fire. Software can let the person label
  where a keeper is, and no more.
- **Catch a keeper that fetches from another to answer.** As now, that is
  between people.
- **Plan for a corporation.** It can set N, and put anything at all behind
  one holder. Regions, legal holds and schedules are its own node's
  business.
- **Let a small device keep part of a history.** That stays with
  [light holders](../spec/state.md#light-holders).
- **Cut files into coded fragments.** Whole pieces are enough
  ([requirements.md](../requirements.md)).

## Readings of the author's answers

Confirmed 2026-12-21:

1. **M counts within N**, and means copies on other people's devices, not
   at some other place, which no software can tell.
2. **A number on one space means all of that space**, whoever wrote it.
   Without one, a person keeps N of what they wrote there.
3. **New history comes in envelopes**, and what was never sent waits for
   its writer.

And `allow`, by which a member reconciles with a host that only stores.

What changed is blobs.md (dropping and counting), sync.md
(sets, who is served, and the two ops), hosts.md (storage with `allow`,
hosting a contact, restore), profiles.md (the four fields, and "Not in base 1"), and
later.md, whose section on keeping without a full copy goes.
