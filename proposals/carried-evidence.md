# Proposal: carried evidence, and witnesses for a succession

**Draft, 2026-12-08. Not normative.** Written for the author from the
conversation of 2026-12-08 about checking a succession's initial state.
Nothing in [spec/](../spec/) changes, and no decision is recorded, until the
author has read it.

## What was decided on the way

- **The initial state is sealed under the successor's epoch 0.** `start`
  field 4 is a [blob reference](../spec/blobs.md#references) to the
  canonical state at the cut. Its bytes and its chunking were already
  pinned; the epoch whose convergence secret seals it was not. The author
  pinned it to the successor's first epoch, which every member of the
  successor holds (2026-12-08). This proposal builds on that and does not
  reopen it.
- **A checkpoint needs no such pin.** Its field 2, the state root, is a
  plain hash of the canonical state, so a holder checks the fetched bytes
  against it whatever epoch sealed field 3.

## The problem: the Dread Pirate Roberts

An owner can start a successor that names only accomplices and newcomers,
put a made-up state in it, and leave. Nobody the successor names held the
old space, so nobody can run condition 3
([spaces.md](../spec/spaces.md#following)). The text already limits this:

- only the owner can write a succession, and the genesis stays signed by the
  owner's key;
- the `succeed` lists who was left out (field 2), so their software tells
  them;
- a member who does not hold the old space sees the carried state as
  carried over, "put there by the successor's creator"
  ([What comes across](../spec/spaces.md#what-comes-across)).

What it does not limit: software shows carried content "with the authors
the state names". A forged state can say Ben wrote something he never
wrote, and a newcomer who knows Ben may believe it. Words put in the mouths
of real people who are not there to object are the harm; made-up history
in general is a lesser one.

Two kinds of lie are possible, and they need different answers:

- **Forging:** a value no one wrote, or wrote elsewhere, shown as written
  by someone.
- **Selecting:** real values, but not the right ones: an old value instead
  of the latest, a delete left out, a removed member's writes counted again,
  a later edit hidden.

Forging can be stopped by evidence anyone can check. Selecting can be
stopped only by someone who holds the old history.

## Part 1: carried evidence (stops forging)

A space entry is a [signed object](../spec/encoding.md#signed-objects)
first and sealed afterwards ([spaces.md](../spec/spaces.md#entries-and-sealed-entries)).
Its signature covers the plaintext body, field 8 included as a hash, and
nothing of the seal. So the signed entry, taken out of its seal, can be
checked by anyone who holds the author's identity log, without any of the
old space's keys.

**The change.** `start` gains a field: **evidence**, a blob reference to the
record `{0: kind, 1: list of signed objects}`, the signed entries of the old
space that the carried state cites, sorted by entry id. It is sealed under
the successor's epoch 0, as field 4 is. It may be left out.

**What is carried.** An entry the state cites (a value's entry id in node
field 5, a position writer in field 7) is carried only if **all its ops
still hold** in the state at the cut: each value it set is still a current
value, each node it made is there, each move still sets the position, each
delete still flags what it took. An entry that also holds something the
state no longer shows is not carried, so no old value travels with a
current one.

**What a newcomer checks.** For each carried entry:

1. its id, recomputed by the base's rule, is the id the state cites;
2. field 1 is the old space, the one `start` field 3 names;
3. its signature is valid for a key in effect at its author log head
   (field 4), in the author's identity log as `start` field 8 pins it;
4. the op that wrote the cited value says what the state says.

A value whose entry passes is shown as written by its author. Every other
carried value, including those of entries not carried, is shown as the
owner's word: "Ben, as Ann carried it".

**Who sees what.** Only the successor's members who were not in the old
space learn anything; those who came across already hold it all. Hosts see
ciphertext and sizes. What a newcomer learns beyond the state, for the
entries carried:

| Field | What it tells |
|---|---|
| 3, author | who wrote each current value: the point of the evidence |
| 6, time | when each was written (the state gives only when a node was made) |
| signature | which of the author's devices wrote it |
| 7, epoch | how many epochs the carried entries span, so roughly how often people left |
| 2, parents | the shape of history around them: ids that cannot be opened |
| 4, 8 | opaque hashes |

That is what every member sees of every entry in a live space, for the
entries that still matter. The author raised committing to the rest with
salted hashes, so that only author and content would be signed in the
clear. This proposal leaves it out: it would change every entry's signed
form, for every space, to serve a rare path, and it would hide from
newcomers only what members already see.

## Part 2: witnesses (catch selecting)

Evidence proves each carried value real. It cannot prove the set complete
and current. The people who can are the members left out: they hold the old
history.

**The change.** `start` gains a second field: **state root**,
`BLAKE3` of the canonical state at the cut, as a checkpoint's field 2 is.

**Asking.** A newcomer who knows someone who was in the old space, often a
member left out, asks them: "does the old space at this cut, judged with
these logs, have this state root?" The question carries the old space's
id, `start` fields 6 and 8, and the root. Their device computes the state
at that cut from the history it holds and answers yes or no. It needs none
of the successor's keys, and it learns nothing it did not hold, except that
the asker is in the successor.

How the question travels is open: an application message between two
contacts, or a short fingerprint of the root that two people compare by
voice or in person, as identities are compared. The second needs nothing
on the wire.

A member who came across already checks by condition 3 and needs no root.
With the root, condition 3 could become this same hash check, and field 4
would only say where to fetch the state; the reference would still be
sealed under epoch 0.

## What each part costs

- **Evidence:** about the size of the carried content for a conversation,
  where each message is usually its own entry, signatures included: 64
  bytes each in space suite 1, about 2.4 KB in suite 2, already paid once
  when they were written. Fetched once, by newcomers only. Building it
  needs the old history, which the owner has.
- **State root:** 32 bytes in each successor's genesis, and one more field
  to freeze. The question and its answer, if on the wire, are a new
  message.
- Both are optional per succession. Without them a newcomer sees carried
  content as the owner's word, as today.

## What it changes in the specification

- spaces.md, `start`: two optional fields, evidence and state root; "What
  comes across": carried values are shown as written by their author only
  when evidence proves it, and as the owner's word otherwise; "Following":
  condition 3 may use the root.
- encoding.md or state.md: the evidence record's kind.
- A vector for each.

## Open questions

1. **Field numbers and the evidence kind.** `start` uses 1 to 9.
2. **Should an owner who can build evidence be required to?** A MUST would
   make "as Ann carried it" rare and so stand out; a MAY keeps successions
   cheap.
3. **Chained successions.** A carried value whose entry was itself carried
   in an earlier succession: is the earlier evidence carried forward, so a
   value written three successions ago still shows its author?
4. **The question's form.** An application message, a fingerprint people
   compare, or both. The fingerprint fits how identities are already
   checked and adds nothing to the wire.
5. **Values with no entry to cite.** A deleted node's fields, kept in the
   canonical state for restores: carried with evidence like any value, or
   shown as the owner's word.
6. **Applications.** An application may still sign its own values (an
   author's signature over content, bound to the node id and the space it
   was born in). That is the application's choice and costs a second
   signature; nothing here needs it.
