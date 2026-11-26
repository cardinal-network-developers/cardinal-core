# Sync

Status: draft. Normative.

Sync makes two holders of a set of objects hold the same set. One procedure
serves every case: a person's own devices, two friends, a device and a
storage host that cannot read what it stores, and identity logs spreading
through contacts.

The procedure knows nothing about what the objects mean. It reconciles sets
of 32-byte ids. Meaning (which ids belong in a set, which are wanted) is
decided by the layer that owns the set.

## Sets

A set is named by a **label**, 32 bytes, agreed by both sides:

| Set | Label | Who may name it |
|---|---|---|
| a space's sealed entries | the space id | member devices to member devices; and to devices of members of a [successor](spaces.md#what-comes-across) that shares its history. The set includes the [trail](spaces.md#following): the sealed genesis of the successor the space's `succeed` names. Also a space a [held copy](profiles.md#guardians-and-recovery-normative) names, between its author's devices and the other member's |
| an identity log | `BLAKE3("identity log" \|\| identity id)` | everyone listed in [identity.md](identity.md#distribution), and the identity's storage hosts |
| a stored set at a host | a random label the owner chose when granting storage ([hosts.md](hosts.md#storage)) | the owner's devices and that host |
| chunks of a space held by a host | likewise | likewise |

A device MUST NOT name a set to a peer that is not entitled to it. A peer
that receives a label it does not hold, or may not reconcile with this
sender, MUST answer as if the set were empty. It MUST NOT reveal whether the
set exists. A device that one of its own devices names a set it does not
hold answers the same way, and then fetches the set from that device. That
is how a new device gets its account space, and from it every other
([profiles.md](profiles.md#account)).

## Range reconciliation

The algorithm is range-based set reconciliation, as in Meyer's "Range-Based
Set Reconciliation" (2023). It needs no state between sessions, does not
depend on how the sets got different, and takes a few round trips even for
very large sets.

### Fingerprints

Items are ids, ordered bytewise. The **fingerprint** of a range is

```
first16(BLAKE3(sum || varint(count)))
```

where `sum` is the sum of the ids in the range, each read as a 256-bit
little-endian integer, modulo 2^256, written as 32 bytes little-endian. Sums
can be maintained incrementally, so fingerprints of any range are cheap.

### Messages

Messages on the `sync` service are records whose key 0 is an op:

| Op | Message |
|---|---|
| 1 | reconcile: `{0: 1, 1: label, 2: ranges, 3: end of turn}` |
| 2 | want: `{0: 2, 1: label, 2: ids}` |
| 3 | objects: `{0: 3, 1: label, 2: list of object bytes}` |
| 4 | heads: `{0: 4, 1: label, 2: ids}` |
| 5 | summary: `{0: 5, 1: label, 2: count, 3: nonce, 4: bits, 5: short ids, 6: end of turn}`, on [long delays](#long-delays) |

A device ignores a message whose op it does not know, so later versions can
add ops without breaking older devices. Every device answers a summary.

In a reconcile message, `ranges` is a list of records, ascending:

| Key | Field | Type |
|---|---|---|
| 1 | upper bound | bytes(32), exclusive; absent in the final range, meaning "to the end" |
| 2 | mode | 0 = skip, 1 = fingerprint, 2 = list, 3 = you lack |
| 3 | payload | fingerprint bytes(16); or a list of ids |

**Turns.** The two sides take turns. A turn is one or more reconcile
messages from one side, whose ranges together cover all possible ids, in
order: each message goes on where the one before it stopped. Field 3 is
true on the last message of a turn, and on no other. A side starts its own
turn only once the other's has ended. A message SHOULD NOT exceed 64 KiB,
so a turn with more to say takes several.

The initiator's first turn is one fingerprint range covering everything, or
a list if it holds 32 ids or fewer.

For each range it receives, a side replies:

- **skip**: nothing to do for that range; reply skip.
- **fingerprint**: if its own fingerprint for the range matches, reply skip.
  If it holds at most 32 ids in the range, reply with a list of them.
  Otherwise split its ids in the range into 16 subranges of nearly equal
  count, and reply with a fingerprint for each.
- **list**: it now knows exactly which ids each side lacks in that range.
  Reply with **you lack**, listing its ids in the range that are absent from
  the received list (possibly none).
- **you lack**: record the ids as wanted. Reply skip.

A list teaches as much: besides replying, a side records as wanted the
listed ids it lacks. Ids listed outside their range are ignored. A list or
you-lack range always carries a payload, an empty list where there is
nothing; a skip carries none.

Reconciliation ends when a turn contains only skips. By then each side
knows every id it lacks. It does not wait for the end to fetch them: it
asks for each as soon as a list or a you-lack range shows that it lacks
it.

### Long delays

On a link whose round trip is long, such as one to another planet, each
turn of the drill-down above costs that round trip, and a large set takes
several. There a device MAY open instead with a **summary**: one turn
that gives, in a few bytes each, every id it holds, so that the other can
send everything it lacks at once. Whether a link counts as long is the
device's own choice, by the round trip it measures. On any other link it
reconciles as above, a device that holds nothing included
([Fetching objects](#fetching-objects) says why).

| Key | Field | Type |
|---|---|---|
| 1 | label | bytes(32) |
| 2 | count: how many ids the sender holds in the set | uint |
| 3 | nonce: random, new for each summary | bytes(32) |
| 4 | bits: the length `b` of a short id, a multiple of 8 from 8 to 256 | uint |
| 5 | short ids: for each id the sender holds, the first `b`/8 bytes of `BLAKE3.keyed_hash(nonce, id)`, sorted ascending as bytes and written one after another | bytes |
| 6 | end of turn | bool |

A summary too long for one message goes on in the next: each message
repeats fields 1 to 4 and carries the next of the sorted short ids, and
the last has field 6 true. A turn carries `count` short ids in all, equal
ones each listed. A summary with a count of 0 says "I hold nothing". One
that breaks any of these rules is malformed: the responder sends nothing
for it, and resets the stream it came on ([link.md](link.md#frames)).

The responder makes the short id of every id it holds, with the same
nonce, and works out

```
E = n_mine × n_theirs / 2^b
```

where `n_mine` is how many ids it holds and `n_theirs` the summary's count.
`E` is about how many of its ids would match one of the sender's short ids
by chance, and so be held back wrongly. If `E` is more than 2^-20, it sends,
with `objects`, every object it holds in the set. Otherwise it sends every
object whose short id is not in the summary. Then it opens an ordinary
reconciliation of the set, as its initiator. That exact drill-down is the
backstop: it finds whatever a chance match held back, and whatever the
responder lacks.
A sender keeps `E` at or below 2^-20 by choosing `b` of at least
log2(`n_mine` × `n_theirs`) + 20 bits, rounded up to a multiple of 8, for
the set it expects the other to hold: 56 bits serve two sides of 50,000
ids each, 72 bits two of ten million. A sender that cannot guess takes the
other to hold up to 2^32 ids.

The responder answers on the summary's own stream: `objects` first, then
its reconciliation. The sender adds what arrives to its set before it
answers that reconciliation. A field 6 left out reads as false. A device
MAY refuse a summary too large for it to take, by resetting the stream;
the sender then reconciles as on any link. Likewise the sender takes in,
unasked, only as many objects as it is prepared to take from that device
before the drill-down: beyond, it resets the stream and reconciles as on
any link, asking for what it lacks. On a long link a device waits for an
answer, and for the rest of a summary, in proportion to the round trip it
measures, not for a fixed time.

## Fetching objects

Each side requests what it lacks with `want`, at most 256 ids at a time,
as soon as it knows of them. The holder replies with `objects`, omitting
any it no longer holds, or, as a [light holder](state.md#light-holders),
holds only by id. Field 2 of `objects` is a list of byte strings, each one object's
encoding as it came ([encoding.md](encoding.md#unknown-fields)). A message
holds at most 64 KiB of them, and a larger object goes alone. The receiver checks every object against its id,
and against the rules of the layer that owns the set, before storing it.

**Wants are spread.** A device reconciling one set with several peers asks
each for part of what it lacks, not one peer for all of it. That spreads
the load: a device just paired, or a member just added, does not make one
peer send it a whole space while others sit idle, and no peer becomes the
one everyone fetches from. It is why a device that holds nothing still
reconciles in the ordinary way on an ordinary link: the drill-down tells
it what each peer holds, where a summary saying "I hold nothing" would
have the first peer to answer send everything.

An object whose prerequisites are missing (a space entry whose parents have
not arrived, an identity entry whose parents have not arrived) is held, and
the receiver reconciles that set with the sender. Parents are named by entry
id, which a host cannot see, so missing parents are found by reconciling,
not by `want`. While it holds such an object, a device reconciles again with
the sender of any [notice](#notices) for that set, even one naming nothing
it lacks, because that sender may have the parents by now.

A storage host accepts `objects` for a label only from the owner's devices.
That is how an owner puts objects into storage
([hosts.md](hosts.md#storage)).

## Blob transfer

Chunks are fetched by id, not reconciled, because the fetcher knows from its
own state which chunks it needs.

On the `blob` service: request `{0: 1, 1: ids}`, at most 64 ids. Reply
`{0: 2, 1: list}`, where each item is `{1: id, 2: ciphertext}` or
`{1: id, 3: 1}` meaning not held. The fetcher checks
`BLAKE3(ciphertext) == id`.

**Who is served.** Chunk ids are unguessable, and chunks are useless without
the key in a reference, so knowing an id is treated as the right to fetch
it, within limits:

- a device serves chunks to any peer it has a session with: its own devices,
  contacts, and co-members of a shared space. A reference handed to a
  contact outside any shared space ("send this file to Ben") therefore works;
- a host serves chunks to owner devices, to token holders for labels the
  owner allowed for that token, and to anyone for public labels.

A device MAY refuse requests that exceed its own rate limits, by
answering late or not at all: there is no reply for busy, and this
specification sets no time to wait. A fetcher learns how fast each peer
answers it, and moves on to another holder when one is well past that,
starting out patient with a peer it has not measured.

## When to sync

- **On session open**, devices reconcile every set both are entitled to,
  starting with identity logs, so revocations travel first.
- **On news**, a device that writes to a set, or stores objects new to it,
  sends [notices](#notices).
- **Periodically**, on long-lived sessions, every few minutes, at background
  priority.

Reconciling and fetching are **background** priority on the link
([link.md](link.md#priority)), except blob fetches that a person is waiting
for, such as opening a file, which are **interactive**. Notices are
interactive too, so that news does not wait behind a large sync.

## Notices

A **notice** tells a peer that a set has changed. It is an `objects` message
carrying the new objects, if it fits in 900 bytes, or otherwise a `heads`
message naming the latest objects the sender holds. A recipient fetches what
it lacks from the sender with `want`.

Notices make sync fast, not correct. Reconciling is what makes two sets
equal, so a notice may be lost, and the sets still converge.

### Passing news on

Every device passes news on the same way, whether it wrote the objects or
received them, so reaching everyone online is not the writer's job. Storage
hosts do not pass news on: they hold what owners give them.

- **When.** A device sends a notice when it writes to a set, and when it
  stores objects that were new to it, however they arrived. Objects it
  already holds are not news, and it does not pass them on. That alone ends
  a notice's travel: there is no hop count, and no message id to remember.
- **What.** Only objects it has checked and whose parents it holds, so that
  it can serve what it announces, and nothing false travels past the first
  honest device. When parents arrive and release objects held for them, the
  notice is a `heads` message, which covers them all. A
  [light holder](state.md#light-holders) does not announce what it holds
  only by id.
- **To whom.** Peers it has sessions with that are entitled to the set, not
  including one that told it all of the news the notice covers. A device
  with few such peers SHOULD tell them all. One with more SHOULD tell a
  random selection, of at least three, and about eight is a good default.
  The choice is local.
- **How soon.** At once for an identity log, so revocations travel first.
  For anything else a device MAY wait a moment, so that one notice covers a
  burst. A `heads` message covers everything before the objects it names,
  because a recipient that lacks their parents reconciles
  ([Fetching objects](#fetching-objects)). For the same reason, a later
  notice repairs one that was lost.

### Neighbours

A device does not need a session with every holder of a set. It SHOULD keep
live sessions with its own devices and with its **neighbours**: in each
**group** it is in, a space with three or more members, about six devices of
trusted contacts who are members
([contact.md](contact.md#who-a-person-knows)), or all of them where there
are fewer, chosen at random and replaced from time to time. Every group has
them, small ones included: they are what keeps a family group from becoming
a mess of sporadic delivery. One session serves every space both devices
hold, so a device in touch for one group counts for each other group it is
in. Random choice is what holds a space together: with sessions like these,
news reaches nearly every device in a few hops, even when a fifth of them
are silent ([D48](../decisions.md#d48-every-device-carries-the-news)).

Whatever its groups, a device SHOULD keep at least a few neighbours as
**lifelines**: devices that can introduce it, carry its news and keep it
findable. They are trusted contacts' devices, those of the contacts its
person last talked to mixed with random ones, replaced from time to time;
neighbours in groups count among them. A space shared with one other person
adds no neighbours beyond these. Otherwise every trusted contact would be a
live session; its two people reach each other by the known paths below, and
a write opens a session at once.

How many follows what a device can afford
([hosts.md](hosts.md#devices-that-help)). The defaults:

| | A device that helps others | Any other |
|---|---|---|
| Neighbours in each group | 6 | 3 |
| Lifelines, at least | 8 | 3 |
| Neighbours in all, at most | 32 | 8 |

More capable devices MAY keep more. A neighbour not reached within a
minute or so of being dialled is replaced by another and rests: it is not
chosen again for ten minutes, twice as long each time it is not reached
again, up to four hours, even when no other is left. A session with it ends
its rest. So a phone that is off costs those who chose it a few attempts a
day.

A device that does not help others does not dial its neighbours on a
timer: it dials them when it wakes, when its network changes, and when its
person turns to someone. Between, its anchors, which keep their sessions
with it, and the sessions others open to it are its neighbours. Only when
it is in touch with nobody, with no session with its own devices and no
anchor, does it dial them on a timer, and then a few times an hour at most
([hosts.md](hosts.md#staying-reachable)).

Keepalives on these sessions follow the same line. A device pings its
neighbours as an anchor does only while it helps others (charging, on a
network that is not metered). While it does not, it sends no keepalives of
its own: its anchors ([hosts.md](hosts.md#devices-that-help)) keep its
sessions alive, and it only answers their pings. Each ping wakes a phone's
radio, and those wakeups are much of what a phone's battery pays for being
reachable; an anchor is plugged in on a network that costs nothing, so
reliability is its part. Only when none of the devices it keeps sessions
with is an anchor, as when nobody in its circle has one, does a device that
does not help ping its neighbours, and then about every two minutes, not
every 25 seconds. It knows an anchor by what the anchor does: it pings
this device every half minute or so.

Who trusts whom is not random, and a space whose members form circles with
nobody trusted in two of them can split. A host joins them
([D50](../decisions.md)), and a device SHOULD keep a session with a host of
such a space. Software SHOULD show a person when part of a space can be reached
only through a host.

Beyond these, keeping a way to each trusted contact's devices is every
device's part, in proportion to what it can afford
([D86](../decisions.md#d86-every-device-keeps-a-known-way-to-its-trusted-contacts)).
That is not a session with each: a device keeps the last address that worked
for each of their devices and confirms it now and then with a probe of a few
bytes ([hosts.md](hosts.md#known-paths)), and a device that
[helps others](hosts.md#devices-that-help) keeps sessions with a bounded
number of them, which a phone asleep can be rung through. A phone that wakes,
or moves to another network, reaches those again
([hosts.md](hosts.md#staying-reachable)), so its new address reaches the
devices that keep a way to it, not everyone its person knows.

When its person turns to a contact, by opening their conversation, writing
to them or calling, or it has news for them that it cannot leave in their
mailbox, a device looks for them at once and keeps looking
([hosts.md](hosts.md#looking-for-someone)) while that lasts and for a while
after, ten minutes being a good default. That is how hard it tries while a
person is talking; the known paths are what it keeps the rest of the time.
Someone with a thousand contacts is found through their hosts and anchors
when wanted, as they find others.

### Members who are offline

Notices for a member with no device online go to that member's mailbox
([hosts.md](hosts.md#mailbox)). A mailbox carries notice of a change, never
bulk data. A device believes a member offline if it has no session with any
of the member's devices and has heard nothing from them lately.

A writer SHOULD deposit each write for each member it believes offline, as
long as those are few, about eight. Two people who are rarely online together
can then still talk.

Beyond that, a member needs only one waiting notice, because one `heads`
message covers everything before it, and because a returning device
reconciles with whoever it reaches. A writer SHOULD deposit for about eight
of those members, chosen at random, and need not deposit again for a member
until it has heard from that member.

## Sneakernet and delay-tolerant carriage

Everything in a set is a self-verifying object, so sync works without a live
session. A device can write a **bundle**: a file containing a label and
objects, optionally sealed to a recipient identity's encryption key. Carry it
on a USB stick, send it over a satellite store-and-forward link, or hand it
to a courier. The receiver imports it exactly as if the objects had arrived
by fetch. A bundle is a file holding one record: either
`{0: 12, 1: list of objects messages}`, or
`{0: 12, 2: recipient identity id, 3: sealed record}`, where the sealed
record is that list [sealed](crypto.md#sealing) to the recipient identity's
encryption key, with context `"bundle"`.

This is not a special mode. It is the same objects and the same checks,
carried by different means.
