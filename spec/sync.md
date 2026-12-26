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
| a space's sealed entries | the space id | member devices to member devices. The set includes the [trail](spaces.md#following): the sealed genesis of the successor the space's `succeed` names. Also a space a [held copy](profiles.md#guardians-and-recovery-normative) names, between its author's devices and the other member's; and one a [host stores](hosts.md#storage) for a person, between their devices and that host, and from that host to whoever shows a token it was [allowed](hosts.md#serving-a-spaces-members) to |
| an identity log | `BLAKE3("identity log" \|\| identity id)` | everyone listed in [identity.md](identity.md#distribution), and the identity's storage hosts |
| the pieces a host stores for a person, of all their spaces | `BLAKE3("stored pieces" \|\| identity id)` | that person's devices and that [host](hosts.md#storage) |

A device MUST NOT name a set to a peer that is not entitled to it. A peer
that receives a label it does not hold, or may not reconcile with this
sender, MUST answer as if the set were empty. It MUST NOT reveal whether the
set exists. A device that one of its own devices names a set it does not
hold answers the same way, and then fetches the set from that device. That
is how a new device gets its account space, and from it every other
([profiles.md](profiles.md#account)). It reads such a set as the identity
log of the identity whose log label it is when every object of it is an
entry of that identity, and checks the objects against those entries' ids;
otherwise as a space. The person's own devices name their contacts' logs as
well, which may come before the account space that names the contacts
([D314](../decisions.md#d314-a-set-not-yet-held-from-an-own-device)).

## Reconciliation

The algorithm is rateless set reconciliation, as in Yang, Gilad and
Alizadeh's "Practical Rateless Set Reconciliation" (2024). One side, the
**opener**, codes its set into **coded symbols**, as many as the other asks
for. The other, the **responder**, takes its own set's symbols away from
them and peels the difference out of what is left. A difference of `d` ids
takes about `1.35 d` symbols, however large the sets are, and usually one
round trip. The side that learns the difference then **pushes** what the
other lacks on the same stream, so the first missing object arrives about
one round trip after the exchange opens. It needs no state between
sessions, does not depend on how the sets got different, and is the same on
every link: a LAN, the internet, and a link to another planet, where each
round trip costs minutes.

### Coded symbols

Every id has a **check**: the first 8 bytes of
`BLAKE3.keyed_hash(label, id)`, read as an unsigned 64-bit integer,
little-endian. It is keyed with the set's label and nothing else.

An id goes into symbol 0 and into a rising sequence of later symbols, ever
more sparsely: index `i` with a probability of about `1 / (1 + i/2)`. The
sequence follows the paper's reference implementation. It starts with `p`
the id's check and `last` 0, and each next index is `last` after these
steps:

```
p    = p × 0xda942042e4dd58b5 mod 2^64
a    = double(last) + 1.5
d    = 2^32 / sqrt(double(p) + 1) − 1
j    = ceil(a × d), or 1 where that is 0
last = last + j
```

`a`, `d` and `a × d` are IEEE 754 binary64 values. Each operation is
rounded on its own, to nearest with ties to even, in the order written:
`double(x)` is the binary64 value nearest the integer `x`, `sqrt` is the
correctly rounded square root, and `ceil` is exact. The constants are exact
in binary64. Field 3 of a message can carry no index of 2^60 or more
([encoding.md](encoding.md#values)), so the sequence stops at the first
step that reaches 2^60.

A **coded symbol** of a set at index `i` has three parts: the **sum**, the
XOR of the ids that go into `i` (32 zero bytes if none); the **check**, the
XOR of their checks; and the **count**, how many they are. Symbol 0 holds
every id, so its count is the size of the set. On the wire a symbol is its
sum, its check as 8 bytes little-endian, and its count as a varint, 41 to
49 bytes, and symbols are written one after another.

### Decoding

The responder takes its own set's symbol away from each symbol that
arrives, index by index: sums and checks are XORed, and its count is
subtracted from the one that arrived. What is left is a **difference
symbol**, whose count may be negative. A difference symbol is **pure** when
its count is 1 or −1 and its check is the check of its sum. It then holds
one id of the difference, its sum: held by the opener and not the
responder where the count is 1, and the reverse where it is −1.

**Peeling** a pure symbol takes its id out of every difference symbol the
id goes into, those that have arrived and those still to come: the id and
its check are XORed into the sum and check, and the pure symbol's count is
subtracted from the count. The responder peels while any difference symbol
is pure. The exchange is **decoded** when difference symbol 0 is empty: sum,
check and count all zero. Every id goes into symbol 0, so by then every id
of the difference has been found, unless the checks of several ids cancel
by a 64-bit coincidence.

An id peeled as the opener's that the responder holds, or as the
responder's that it does not hold, shows the symbols false: they are
malformed ([below](#malformed-exchanges)).

Two ids with the same check go into the same symbols. Where both are in the
difference they never peel apart, and the exchange ends in a list
([An exchange](#an-exchange)). By chance that is rare: a set of a million
ids holds such a pair about once in 37 million. Made on purpose, at the
cost of about 2^32 hashes, it costs the two devices a list.

Nothing in a symbol depends on the exchange, since the check is keyed with
the label alone. So a device MAY keep a set's first symbols from one
exchange to the next, changing them as ids come and go, instead of coding
the set each time ([implementing.md](../implementing.md#symbols-kept-between-exchanges)).

### Messages

Messages on the `sync` service are records whose key 0 is an op:

| Op | Message |
|---|---|
| 1 | retired ([D113](../decisions.md#d113-rateless-reconciliation-with-push-is-the-one-way-to-reconcile)) |
| 2 | want: `{0: 2, 1: label, 2: ids}` |
| 3 | objects: `{0: 3, 1: label, 2: list of object bytes}` |
| 4 | heads: `{0: 4, 1: label, 2: ids}`, at most 256 ids, more being malformed |
| 5 | retired ([D113](../decisions.md#d113-rateless-reconciliation-with-push-is-the-one-way-to-reconcile)) |
| 6 | symbols: `{0: 6, 1: label, 2: count, 3: first, 4: symbols, 5: ids, 6: end of turn, 7: stripe, 8: stripes, 9: push at most}` |
| 7 | answer: `{0: 7, 1: label, 2: status, 3: more, 4: ids, 5: last}` |

A device ignores a message whose op it does not know, a retired one
included, and answers nothing: sync has no requests to answer "not known"
to ([evolution.md](evolution.md#changing-the-wire)).

Symbols, op 6, which only the opener sends:

| Key | Field | Type |
|---|---|---|
| 1 | label | bytes(32) |
| 2 | count: how many ids the opener's set holds | uint |
| 3 | first: the index of the first symbol in field 4 | uint; with field 4 only |
| 4 | symbols: one or more coded symbols, from index `first` on | bytes |
| 5 | ids: ids the opener holds, ascending | list of bytes(32) |
| 6 | end of turn | 1, or left out; 0 is malformed |
| 7 | stripe `i`: which part to push ([Push](#push)) | uint, below `k`; with field 8, in the first message only |
| 8 | stripes `k`: of how many parts | uint, 1 to 256; with field 7, in the first message only |
| 9 | push at most: bytes of objects to push ([Push](#push)); left out, the whole stripe | uint, at least 1; with field 7 only |

Answer, op 7:

| Key | Field | Type |
|---|---|---|
| 1 | label | bytes(32) |
| 2 | status | uint, from the table below |
| 3 | more: how many more symbols | uint, at least 1; with status 1 only |
| 4 | ids, ascending | list of bytes(32), never empty; with statuses 0, 2 and 4 only, left out where there are none |
| 5 | last: the last message of the answer | 1, or left out; 0 is malformed |

| Status | Meaning | Who sends it |
|---|---|---|
| 0 | decoded: the difference is known; field 4 holds the ids the receiver lacks that the sender did not push | the side that found the difference |
| 1 | more: send field 3 more symbols | the responder |
| 2 | my ids: field 4 holds every id the responder holds | the responder |
| 3 | your ids: list every id you hold, instead of symbols | the responder |
| 4 | push me: field 4 holds ids the sender lacks; push their objects | the side that found the difference |

**Turns and answers.** A **turn** is one or more op 6 messages, and an
**answer** one or more op 7 messages of one status. Each message goes on
where the one before it stopped: symbols from the next index, ids above
the last one listed. Field 6 is true on the last message of a turn and on
no other, and field 5 likewise on the last message of an answer. An answer
of status 1 or 3 is one message. A turn carries symbols or ids, never both;
every message of it carries field 2, with the same value in every turn of
the exchange. A turn of ids lists `count` ids in all, each message at least
one, except the single message that lists a set that is empty. A message of
op 6 or 7 is at most 64 KiB.

Every symbol of an exchange codes the opener's set as it was when it
opened the exchange, whatever arrives meanwhile, and the responder decodes
against its own set as it was when the first message arrived. So `count` is
the count of symbol 0, and a turn of ids lists the same set.

### An exchange

An exchange reconciles one set, on a `sync` stream of its own. The opener
opens it with its first turn:

- symbols from index 0, as many as it chooses; or
- every id it holds, where that is cheaper. A device that holds nothing
  sends an empty list.

Its first message names a stripe if it asks the responder to push
([Push](#push)); with none, nothing is pushed to it.

Every device answers an exchange, as if the set were empty where
[Sets](#sets) says so. The responder answers:

- as soon as the exchange is decoded, or a turn of ids has ended, with
  the difference ([below](#the-difference));
- at the end of a turn of symbols that has not decoded, with `more` (1),
  for as many more symbols as it chooses, or with a list;
- at any point of a turn of symbols, with a list where it judges one
  cheaper than more symbols: `my ids` (2), or `your ids` (3). The counts
  alone can show it: the difference holds at least `|count − n|` ids,
  where `n` is how many the responder holds.

Asked for more, the opener sends exactly that many symbols, from where it
stopped, as one turn. Asked for its ids, it lists its set in the next
turn. An opener that receives an answer during a turn sends no more of
that turn, and the responder ignores whatever of it still arrives.

A list ends the search. After `your ids` the responder reads the opener's
whole set, and after `my ids` the opener reads the responder's; either way
that side has found the difference. Lists are exact, so an exchange always
ends, however the symbols fare.

### The difference

The side that found the difference, the responder or, after `my ids`, the
opener, sends in this order:

1. `push me` (4), naming any of the ids it lacks that it asks the other to
   push. The rest it fetches with `want` ([Fetching objects](#fetching-objects)).
2. Only from the responder, and only if the opener named a stripe:
   `objects`, holding those it chooses to push, none included, of the
   objects in that stripe that the opener lacks and the responder holds in
   full, by ascending id, stopping before the first
   that would take their encodings past field 9's bytes where the opener
   gave it.
3. `decoded` (0), listing every id the other side lacks that step 2 did not
   push, possibly none.

The other side pushes, with `objects`, what it chooses of what `push me`
named and it holds in full, none included. Whatever was asked for and did not come, the asker fetches with
`want` once the other's half of the stream has ended. What `decoded` lists,
its receiver fetches with `want`, as anything it lacks.
Every id in `decoded` is one its receiver did not hold when the exchange
began, and every id in `push me` is one it did.

Each side ends its half of the stream once it has sent all it will: the
side that found the difference after `decoded`; the other after the objects
`push me` asked for, or on `decoded` if nothing was asked of it. The
exchange is over when both halves have ended.

### Push

A **stripe** `i` of `k` is the ids whose first byte, modulo `k`, is `i`.
Stripe 0 of 1 is every id. Naming one invites the responder to push the
objects in it that the opener lacks, unasked, as soon as it knows the
difference, up to the bytes the opener names in field 9. With several
peers, an opener names each a different stripe
([Fetching objects](#fetching-objects)). A responder that holds some ids
only by id, as a [light holder](state.md#light-holders) does, pushes only
what it holds in full, and lists the rest in `decoded`.

**A push is an offer.** Whoever pushes chooses how much, none included,
and lists the rest, which the other fetches with `want`. A device on a slow
or costly link pushes nothing. Its peers then fetch from whichever holder
answers them, and those holders are mostly each other over their faster
links, so a device on a slow link sends each object about once, not once
per peer.

**The receiver sets the limits.** The opener chooses how many symbols to
send first and whether, and what, to have pushed to it. The responder
chooses how many more to ask for, and when to ask for a list instead. Each
side takes unasked objects only up to what it is prepared to take from
that device: beyond that, it resets the stream, and opens another exchange
naming no stripe, fetching what it lacks with `want`. What it asked for
with `push me`, it has bounded by asking. Either side MAY reset the stream
when the other sends more than it will take of anything. A device waits for
an answer, and for the rest of a turn, in proportion to the round trip it
measures, not for a fixed time; how long before it has measured one is its
own ([implementing.md](../implementing.md#numbers-the-specification-leaves-open)).

Pushed objects are checked as any that arrive
([Fetching objects](#fetching-objects)).

### Malformed exchanges

A message that breaks any rule of this section is malformed, among them:
symbols that are not whole, or whose count is not a
[varint](encoding.md#varint); a
`first` that does not go on from the symbols before it; a `count` that
changes within an exchange, or differs from symbol 0's count or from the
number of ids a turn lists; ids that are not 32 bytes, or not ascending; a
stripe out of range, or named anywhere but the first message; a status its
sender may not send, or not at that point; `more` sent before a turn ended,
or more symbols sent than it asked for; an `objects` message on the
exchange's stream that nothing asked for, or that holds an object outside the stripe or not named by
`push me`; pushed objects past field 9's bytes, or out of ascending order; a `push me` that names nothing; an id in `decoded` or `push me`
on the wrong side of what its receiver held; an id peeled on the wrong side; and an id peeled
from a symbol it does not go into. A device checks the last two each time a
symbol becomes pure: without the second, two ids put where only the other goes
put each other back for ever
([D337](../decisions.md#d337-readings-from-the-fixes-after-the-review)).

The receiver of a malformed message sends nothing more for it, and resets
the stream with reason 3, malformed ([link.md](link.md#streams)), a
message out of its place included ([D170](../decisions.md#d170-six-readings-from-the-node-round)). Objects it had already taken in,
checked as any are, stay. Decoding that does not finish within the symbols
a responder will take is not malformed: the responder asks for a list.

## Fetching objects

What a side lacks and is not pushed, it requests with `want`, at most 256
ids at a time, as soon as it knows of them; a `want` naming more is
malformed. Each `want` goes on a stream of its own, which the holder ends
once it has replied, and so does each notice ([D168](../decisions.md#d168-twelve-wire-readings)). The holder replies with `objects`, omitting
any it no longer holds, or, as a [light holder](state.md#light-holders),
holds only by id. Field 2 of `objects` is a list of byte strings, each one object's
encoding as it came ([encoding.md](encoding.md#unknown-fields)). A message
holds at most 64 KiB of them, and a larger object goes alone. The receiver checks every object against its id,
and against the rules of the layer that owns the set, before storing it. In
a space, one that fails is dropped and [not asked for
again](spaces.md#entries-and-sealed-entries).
For an identity log those rules refuse only the two kinds of entry that
can never count ([identity.md](identity.md#refused-on-arrival)); any other
invalid entry is stored, since later entries build on it.

**Wants are spread.** A device reconciling one set with several peers asks
each for part of what it lacks, not one peer for all of it. That spreads
the load: a device just paired, or a member just added, does not make one
peer send it a whole space while others sit idle, and no peer becomes the
one everyone fetches from. **The load follows who answers.** A device
SHOULD keep only a few batches outstanding with each peer and ask a peer
for its next when it answers one, so that a peer that answers sooner is
asked for more, and a slow or busy one for less, without anyone measuring
them. A push is a head start, not a share. A device that opens exchanges
of one set with `k` peers at once names each a different stripe of `k`
([Push](#push)), with a cap in field 9 that each can push in about a round
trip, so that each pushes a little at once and lists the rest; the rest, the
bulk of a large difference, goes by `want` and follows who answers. It fetches an id one peer listed, whose stripe another peer is
pushing, only once that peer's push has ended, with its `decoded` or with
its stream, and only if it still lacks it; then with `want`, spread over
the peers that listed it. So a device that holds nothing, opening with an
empty list, gets a part of the set from each peer, and nothing twice.

**Finished means it is here.** Two exchanges of one set may run at once, with
two peers or with one, since either side can open one. A device need not ask
twice for an id, but no exchange has finished until every id its peer listed
that the device lacks has come and been checked, or that peer turned out not to
give it. An id already asked for in another exchange counts as still lacking,
and is asked for in this one if that request fails. Wherever this
specification has a device act once it has reconciled, as before it leaves out
a member in [a contest](spaces.md#a-contest), this is what it waits for.

An object whose prerequisites are missing (a space entry whose parents have
not arrived, an identity entry whose parents have not arrived) is held, and
the receiver reconciles that set with the sender. Parents are named by entry
id, which a host cannot see, so missing parents are found by reconciling,
not by `want`. While it holds such an object, a device reconciles again with
the sender of any [notice](#notices) for that set, even one naming nothing
it lacks, because that sender may have the parents by now.

A storage host accepts `objects` for what it stores only from the owner's
devices. That is how an owner puts objects into storage
([hosts.md](hosts.md#storage)). It takes none that would pass its grant's
storage bytes, and says nothing: its list shows what it took.

## Blob transfer

Chunks are fetched by id, not reconciled, because the fetcher knows from its
own state which chunks it needs.

On the `blob` service: request `{0: 1, 1: ids}`, at most 64 ids; a
request naming more is malformed. Reply
`{0: 2, 1: list}`, where each item is `{1: id, 2: ciphertext}` or
`{1: id, 3: 1}` meaning not held. The fetcher checks
`BLAKE3(ciphertext) == id`.

**Who is served.** Chunk ids are unguessable, and chunks are useless without
the key in a reference, so knowing an id is treated as the right to fetch
it, within limits:

- a device serves chunks to any peer it has a session with
  ([link.md](link.md#keys)): its own devices and trusted contacts. A
  reference handed to a trusted contact outside any shared space ("send
  this file to Ben") therefore works;
- a host serves the chunks it [stores](hosts.md#storage) for a person to
  that person's devices, and by id to a session opened with one of that
  person's delivery tokens
  ([hosts.md](hosts.md#serving-a-spaces-members)).

A device MAY refuse requests that exceed its own rate limits, by
answering late or not at all: there is no reply for busy, and this
specification sets no time to wait. A fetcher learns how fast each peer
answers it, and moves on to another holder when one is well past that,
starting out patient with a peer it has not measured.

### Asking without moving

Two more requests on the `blob` service, with the same limits and served to
the same peers, ask about chunks and indexes without moving them:

| Op | Message |
|---|---|
| 3 | held: `{0: 3, 1: ids}`, at most 64 ids |
| 4 | its reply: `{0: 4, 1: list of {1: id, 2: 0 not held, 1 a viewer, 2 a keeper, 3 a keeper of it and everything beneath it}}` |
| 5 | prove: `{0: 5, 1: nonce (32 random bytes), 2: ids}`, at most 64 ids |
| 6 | its reply: `{0: 6, 1: list of {1: id, 2: BLAKE3.keyed_hash(nonce, ciphertext), 3: 1 if only a viewer}, or {1: id, 4: 1} meaning not held}` |

Keepers and viewers are those of [blobs.md](blobs.md#whose-copy-it-is), as
the one who answers is for its own person, or for whom it stores. `held` is
a claim, cheap enough to ask about everything a person has: asking about a
file's top index answers for the whole file. A host that only stores
cannot read an index, and never answers 3. `prove` is evidence, and only
someone who holds the chunk can check it, as a device that means to
[drop](blobs.md#dropping-a-chunk) it does. It uses a new nonce each time.
A request naming more ids is malformed.

**"Not held" is always a safe answer**: it makes others keep more, never
less. So a device MAY give it whatever it holds. A yes from a viewer tells
that its person opened the thing. A device whose person gives no
[read markers](profiles.md#relationship) therefore answers other people
"not held" for what it is only a viewer of.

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
  random selection of at least three. How many more is its own choice.
- **How soon.** At once for an identity log, so revocations travel first.
  For anything else a device MAY wait a moment, so that one notice covers a
  burst. A `heads` message covers everything before the objects it names,
  because a recipient that lacks their parents reconciles
  ([Fetching objects](#fetching-objects)). For the same reason, a later
  notice repairs one that was lost.
- **What cannot be opened yet.** The entry that starts an epoch is long, so
  what is written under it can arrive first, by a shorter way. A device sent
  an entry it holds no epoch key for SHOULD reconcile the space with whoever
  sent it, once for each such entry
  ([D339](../decisions.md#d339-readings-from-building-d338)).

### Neighbours

A device does not need a session with every holder of a set. It SHOULD keep
live sessions with its own devices and with its **neighbours**: in each
**group** it is in, a space with three or more members, a few devices of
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
([hosts.md](hosts.md#devices-that-help)): one that helps others keeps more
neighbours in each group, more lifelines, and more neighbours in all, than
one that does not. The numbers are each implementation's own
([implementing.md](../implementing.md#numbers-the-specification-leaves-open)). A neighbour not reached within a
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
as often as an anchor does. It knows an anchor by what the anchor does: it pings
this device every half minute or so.

Who trusts whom is not random, and a space whose members form circles with
nobody trusted in two of them can split. A host joins them
([D50](../decisions.md#d50-connections-follow-trust)), and a device SHOULD keep a session with a host of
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
after. That is how hard it tries while a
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

## Vectors

Computed with the reference service's code. The label is
`BLAKE3("cardinal test vector riblt label")`, and id `n` is
`BLAKE3("cardinal test vector riblt id n")`, with `n` in decimal. Each id's
check is in decimal.

```
label  df40356e3102b801e6ecbfa98e8c7a3d9d76d5c441cba4d9b38d2c2ed7fca3a1
id0    63533892b7a3523f0e155771e75d602bb4ec8130ee644774006a5a2bb13f2097  16955488146920075517
id1    d845d932a32fc2b3ec7c1f8ee0b495b975521e28481827bfbaf43e4db9d5185a  16317021827604261285
id2    462fbcd5c339464925f17ae2af68642ac14b12214cda9f6a4a091629b707d737  6705038660145969881
id3    9b7c46959e4fcbe38ddb4f3deda3fe3b0352b916424bbe8e89effd867d895735  647688722153515161
id4    e6c2e6b513e488d0a8f7fbeec54f6b3b2e60c76c073efb59a89ff49158d72954  11622722418332666474
id5    9c396224dc476fb8132f868014f678fca11549bdf15bada4262f262c21d4e4a5  6556036869070279949
id6    01e9666a256c91061d4e19f469020a4e58629d5951bd974767a2b59f81a8a15d  2634833303312562229
```

Indices, from a check, while below 2^60. The third check is the one whose
first step makes `p` equal 2^64 − 1, so that `a × d` is 0 and `j` is 1.

```
check 0                       0, 6442450943
check 1                       0, 1, 2, 3, 6, 11, 19, 44
check 8393710235039378019     0, 1, 6, 49, 98, 131, 166, 210
id0's check                   0, 2, 3, 6, 8, 168, 317, 478
id1's check                   0, 1, 3, 40, 65, 120, 121, 125
```

The first eight coded symbols of the set of id0 to id4. On the wire each is
these three parts in this order, each written here as its bytes: sum,
check (little-endian), count (a varint).

```
0  8087fd555a1e95f6e2b486ce806d04b82dc7f343afd3ba76d1e77b589ab3919b  72812f58656680fd  05
1  e3d4c5c7edbdc7c9eca1d1bf67306493992b727341b7fd02d18d21732b8cb10c  8ff1abeec798cd16  04
2  257c8447749a14762be42d934835040175a79311a2bed81e4a634c020638f7a0  248ac64180eb40b6  02
3  8087fd555a1e95f6e2b486ce806d04b82dc7f343afd3ba76d1e77b589ab3919b  72812f58656680fd  05
4  0000000000000000000000000000000000000000000000000000000000000000  0000000000000000  00
5  a0ed5a60d0ddce998d06810c6a270f11ef2bd54d4be46433e296e2b8efd0fe63  b3f0f25c572141fc  02
6  c3be62f2677e9ca68313d67d8d7a6f3a5bc7547da5802347e2fcb8935eefdef4  4e8076eaf5df0c17  03
7  0000000000000000000000000000000000000000000000000000000000000000  0000000000000000  00
```

An exchange. The opener holds id0 to id4 and the responder id2 to id6. The
opener's first turn is one message: symbols 0 to 5, stripe 0 of 1. It
encodes to:

```
450030018202df40356e3102b801e6ecbfa98e8c7a3d9d76d5c441cba4d9b38d
2c2ed7fca3a10228030004b20f8087fd555a1e95f6e2b486ce806d04b82dc7f3
43afd3ba76d1e77b589ab3919b72812f58656680fd05e3d4c5c7edbdc7c9eca1
d1bf67306493992b727341b7fd02d18d21732b8cb10c8ff1abeec798cd160425
7c8447749a14762be42d934835040175a79311a2bed81e4a634c020638f7a024
8ac64180eb40b6028087fd555a1e95f6e2b486ce806d04b82dc7f343afd3ba76
d1e77b589ab3919b72812f58656680fd05000000000000000000000000000000
0000000000000000000000000000000000000000000000000000a0ed5a60d0dd
ce998d06810c6a270f11ef2bd54d4be46433e296e2b8efd0fe63b3f0f25c5721
41fc02060807000808
```

Six symbols do not decode, so the responder answers `more` for two:

```
{0: 7, 1: h'df40356e3102b801e6ecbfa98e8c7a3d9d76d5c441cba4d9b38d2c2ed7fca3a1', 2: 1, 3: 2, 5: 1}
```

and the opener sends symbols 6 and 7, field 3 being 6:

```
{0: 6, 1: h'df40356e3102b801e6ecbfa98e8c7a3d9d76d5c441cba4d9b38d2c2ed7fca3a1', 2: 5, 3: 6, 4: h'c3be62f2677e9ca68313d67d8d7a6f3a5bc7547da5802347e2fcb8935eefdef44e8076eaf5df0c17030000000000000000000000000000000000000000000000000000000000000000000000000000000000', 6: 1}
```

With symbol 7 the exchange decodes, and not before, if the symbols are
taken one at a time: id0 and id1 are the opener's alone, id5 and id6 the
responder's. The responder asks for id0 and id1, pushes the objects of id5
and id6, and says that nothing is left:

```
{0: 7, 1: h'df40356e3102b801e6ecbfa98e8c7a3d9d76d5c441cba4d9b38d2c2ed7fca3a1', 2: 4, 4: [h'63533892b7a3523f0e155771e75d602bb4ec8130ee644774006a5a2bb13f2097', h'd845d932a32fc2b3ec7c1f8ee0b495b975521e28481827bfbaf43e4db9d5185a'], 5: 1}
{0: 7, 1: h'df40356e3102b801e6ecbfa98e8c7a3d9d76d5c441cba4d9b38d2c2ed7fca3a1', 2: 0, 5: 1}
```

Had the opener named stripe 1 of 2, the responder would push only id6,
whose first byte is odd, and its `decoded` would list id5:

```
{0: 7, 1: h'df40356e3102b801e6ecbfa98e8c7a3d9d76d5c441cba4d9b38d2c2ed7fca3a1', 2: 0, 4: [h'9c396224dc476fb8132f868014f678fca11549bdf15bada4262f262c21d4e4a5'], 5: 1}
```

A device that holds nothing opens with:

```
{0: 6, 1: h'df40356e3102b801e6ecbfa98e8c7a3d9d76d5c441cba4d9b38d2c2ed7fca3a1', 2: 0, 5: [], 6: 1, 7: 0, 8: 1}
```
