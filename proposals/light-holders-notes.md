# Notes: light holders, as built

**Draft, 2026-12-05. Not normative.** Written for the author. Nothing in
[spec/](../spec/) changes until the author decides. It records what
building checkpoints and light holders in the node (branch
`light-holders`, from 0.1.30) found where the specification is silent or
unclear, and proposes the smallest text for each. The freeze list's row G3
points here.

**Read against:** core branch `suites` at ec7d942: [state.md](../spec/state.md#checkpoints)
(Checkpoints, Canonical state, Light holders), [spaces.md](../spec/spaces.md#following)
(the state at the cut, Following), [sync.md](../spec/sync.md#push) (Push,
Fetching objects, Passing news on), [profiles.md](../spec/profiles.md#account)
(placement field 4), [blobs.md](../spec/blobs.md#references), and
[interface.md](../interface.md).

Requirement served: **R23**, "a device or a person with little room takes
part while keeping less than everything, as long as someone keeps it all".

## What was built

- **Op 37 is read and written.** Frontier, state root and state blob are
  read with their types. A device writes `{1: its valid heads, 2: the root
  of the state there}` on those heads, so the frontier is the entry's own
  parents, as the table says. Field 3 is left out (below, 8).
- **Checkpoints are checked.** Any holder works out the state at a
  checkpoint's frontier, the valid entries in its causal past as it judges
  them now, and compares roots: holds, differs, or cannot tell.
- **A light holder** starts from the state at a frontier, as a successor
  starts from its initial state: the canonical state read back, every node
  carried. It applies only entries that descend from the whole frontier.
  It keeps of each earlier entry a *skeleton* (below, 1), and their sealed
  ids, which stay in its set: it reconciles like any holder, and neither
  pushes nor gives what it holds by id.
- **The account says which devices are light**: field 4 of the device's
  placement under the space's node, created where there is none. `cardinal
  light <space> on|off` writes it (request 142 †, below). A space none of
  the person's devices holds whole is warned of.
- **Tested** (node `crates/space/tests/light.rs`, `crates/cardinald`,
  `crates/cardinal/tests/light.rs`): a light and a full copy fed the same
  entries agree on validity, state and heads at every step of random
  two-person histories with removals, keeps, late entries with old parents,
  restarts and new checkpoints (32 histories of 160 steps); each trigger on
  its own; a succession; two devices end to end.

**What it saves.** A skeleton is about 56 bytes and a sealed id 32, against
470 to 790 bytes for the entries measured (Ed25519 signatures; more under
suite 2). But the light holder must keep the state at its checkpoint, which
a full holder works out from its entries and does not store. So:

| 1000 entries | full | light | of which: whole, skeletons, ids, state |
|---|---|---|---|
| new files of 80 bytes (a conversation) | 468 kB | 396 kB | 14, 55, 31, 296 kB |
| new files of 400 bytes | 788 kB | 725 kB | 22, 55, 31, 616 kB |
| edits of 400 bytes to ten files (a document worked on) | 785 kB | 119 kB | 22, 56, 32, 10 kB |

A light holder keeps less where history is mostly what the state no longer
holds: versions, edits, deletes. Where every entry adds to the state, as in
a conversation, it saves the entries' overhead and little more. That is
R23 met for documents and folders, and barely for conversations, whose
remedy is the one the specification already names, succession, or keeping
part of the current state, which R23 marks as not designed.

## Where the specification is silent or unclear

Each with the smallest text that would settle it. Where the node chose a
reading, it is in its `DEVIATIONS.md`, State, Checkpoints and light holders.

### 1. What a light holder keeps is not enough to judge what comes next

state.md says a light holder "keeps the sealed ids of the entries before
the checkpoint". But whether an entry after the checkpoint is valid turns on
its author's role and on whether the space has ended, which are read from
control entries (`add_member`, `succeed`); on whether its signature counts,
which a `keep`, or a witness, decides from keys, cited heads and parents;
and on the epoch keys, which are in wraps and `rotate` ops. A sealed id
holds none of these, and cannot be opened without the entry. The canonical
state says, rightly, that "membership and epochs are not part of it". So a
device that keeps only sealed ids cannot tell whether a new entry is valid,
nor open one under a new epoch, nor even tell whether a new entry descends
from the frontier (that needs the entry ids, and parents, of what came
before).

Proposed, replacing the second bullet of Light holders:

> - It keeps the sealed ids of the entries before the checkpoint, so that
>   it reconciles the space's set like any holder, and omits their content
>   when asked for them or pushing ([sync.md](sync.md#push)). Of each it
>   keeps what validity is read from: its id, parents, author, signing key,
>   cited head and epoch, and its control ops. It keeps whole the genesis,
>   every entry that carries wraps, and the
>   [trail](spaces.md#following).

The node keeps also each other op's number (so that the role an entry needs
is the same) and its author's own reach `set`s (which a host reads for the
tokens it gave). Both are implementation choices and need no text.

### 2. Who writes a checkpoint, and when

Silent. The node's answer: the light device itself, while it holds the
whole history (or, later, the state at its last checkpoint and everything
since, which is the same state), as it starts, and again once 1024 entries
have come since its checkpoint. Full devices need do nothing: each is a full
holder already. That needs no request and no other device to be on.

Proposed, after the field table of Checkpoints:

> A device writes a checkpoint of the state at its valid heads, on them,
> while it holds what that state is worked out from. A light holder writes
> the one it starts from; any device of its identity may write one. When is
> the writer's choice.

### 3. How a light device asks for a checkpoint

state.md: it "asks a full holder of its own identity for a new checkpoint";
spaces.md, Following: "A light holder asks a full holder of its own identity
for the state at the cut, as it does for a checkpoint." No message asks.
None is needed: a light holder takes what it holds by id out of its set,
reconciles, and so fetches the history like anything it lacks, from any
holder; with it here it writes its own checkpoint (2). A request would add a
message, a responder that must be on, and a trust question, for nothing the
fetch does not do.

Proposed, in Light holders:

> … It fetches the full history, as it fetches anything it lacks, and
> starts again from a checkpoint of its own, when any of these arrives:

and in spaces.md, Following, "Cannot be checked":

> A [light holder](state.md#light-holders) fetches the old space's full
> history first.

### 4. What a light device answers for content it omitted

sync.md covers it: `objects` omits what a light holder holds only by id,
a push lists it in `decoded`, and a notice does not announce it. One thing
is left to inference: that the asker then asks another peer. Proposed, in
Fetching objects, after "omitting any it no longer holds, or, as a light
holder, holds only by id":

> An id a peer omits is asked of another that listed it.

### 5. The triggers, and what is held meanwhile

With what (1) keeps, a light holder judges validity exactly as a full
holder does, so it can see precisely when its state could differ: when an
entry before the frontier starts or stops being valid. A `keep`, a witness
citing an old head, a removal, a guardian decision and a change in whether
an identity is contested act on the state only that way. The node fetches
for that, not for every `keep` or old head. Separately, "an entry that
cites a head of its author's log older than the author's latest head it has
seen" does not say whose latest head: the latest in the author's log as the
device holds it, or the latest any entry of the author's has cited. Either
fires on ordinary lag. What matters is a head before a removal of another
of the author's keys.

And it is silent on what the light holder does with an entry that does not
descend from the whole frontier until the history is back. The node holds
it as if it had not arrived: not applied, and never a parent of what the
device writes (which would claim to have seen it). Proposed, replacing the
trigger list:

> It applies directly only entries whose causal past includes every entry
> of the checkpoint's frontier. Until it has the full history, any other
> entry, and any entry that descends from one, is held as if it had not
> arrived. It fetches the full history when:
>
> - such an entry is valid;
> - an entry before the frontier starts or stops being valid, as a `keep`,
>   a witness citing a head from before a removal, or a change in a
>   member's identity log can make it;
> - a `succeed`: to [follow](spaces.md#following) it, the device needs the
>   state at the cut.

### 6. Readers cannot write a checkpoint

`checkpoint` is an op numbered 32 or above, so an application op, a
writer's. Roles are an identity's, so no device of a reader can write one,
and Light holders says a light holder "starts from a checkpoint written by a
key of its own identity". A reader can therefore never be light. The node
lets a reader's device keep a checkpoint of its own, written nowhere: the
same frontier, root and state, worked out while it held the history.
Proposed, in Light holders, first bullet:

> - It starts from a checkpoint written by a key of its own identity, or
>   one it worked out itself while it held the history. It trusts its own
>   devices; it trusts no one else's checkpoint.

(The other way, letting a reader write op 37 as it writes its own reach
node, changes the roles table, which is on the freeze list.)

### 7. What only the light device holds

Silent. A device that drops what came before its checkpoint can drop the
only copy of its own recent work, written but not yet synced. The node keeps
whole every entry that no entry signed by another key descends from:
whoever signed that one held it. Proposed, in Light holders, after the
second bullet:

> - It keeps whole what nothing shows another device to hold, such as an
>   entry no entry signed by another key descends from.

### 8. Field 3, the state blob

No device in the node starts from a checkpoint it cannot check: a joining
device must open every entry once anyway (1), so it works the state out and
needs no blob. Writing one would store the whole state again as chunks at
every checkpoint. The node leaves it out. Nothing in the specification uses
it but a device that trusts a checkpoint it cannot check, which (1) rules
out. Proposed: retire field 3 before the freeze, or say:

> Field 3 is for a device that keeps the state elsewhere; a device that
> works the state out need not write it.

### 9. A new device and a long history

Checkpoints opens: "A long history is a cost for a new device. A checkpoint
records the state at a point, so that a device can start there instead of
at the beginning." By (1) a new device still fetches and opens every entry
once (measured: the same bytes as a full device). What it saves is keeping
them, and applying them. Proposed:

> A long history is a cost for every device that keeps it. A checkpoint
> records the state at a point, so that a device can keep less of what came
> before it. A new device still opens every entry once.

### 10. Who counts as a full holder, for the warning

"Software warns when a space has no full holder." The node counts a
person's device as a full holder unless its placement there says light:
most spaces have no placement at all, and every device holds every space of
its person's whole by default. A storage host that keeps the space cannot be
told from the account while kind 8 (`storage label`) has no writer (H5).
Proposed, in profiles.md, after the kinds table:

> A device of the person with no placement for a space holds it whole.

## The local interface

The node numbers its own request in 120–149 (†, not described in words):

| # | Request | Arguments | Reply |
|---|---|---|---|
| 142 | `light` † | 1 `space` ref, 2 `on` bool | 2 `space` bytes, 3 `light` bool, 4 `started` bool, 5 `checkpoint` bytes, 6 `entries` uint, 7 `skeletons` uint, 8 `by_id` uint, 9 `bytes` uint, 10 `stale` text, 11 `fetching` bool, 12 `full_holders` [text], 13 `no_full_holder` bool |

Numbers only added; no other request or record changed.

## For the freeze list

Row G3: built on node `light-holders` (written by the light device, read
and checked by any holder); no vectors yet. Question 7's recommendation,
"in, and built first", now has a build to judge. What the freeze turns on is
(1), what a light holder keeps, which is local and not frozen, and (6) and
(8), which touch the op and its fields: whether a reader may write op 37,
and whether field 3 stays.
