# Notes to implementers

**Not normative.** Nothing here is required, and the model tests none of it.
These are ways to build a node that made one simpler or faster, or that we
expect to. Two nodes interoperate whether or not either follows a word of
this file. Where a note disagrees with [spec/](spec/) or
[model/rules.md](model/rules.md), the note is wrong.

## What belongs here

- **A way to do something, never what to do.** If two implementations must
  agree on it for their devices to work together, or for their people to see
  the same thing, it belongs in the specification. If you find a note that an
  implementation needs in order to be correct, move it there.
- **Each note says what it is for, what it costs, and whether it has been
  tried.** "Tried" names the implementation. "Untried" means it follows from
  the design and nobody has built it yet; treat it as a suggestion to test.
- **Short.** A note is a paragraph. If it needs a page, it is a design, and
  the implementation's own documentation is the place for it.

## Testing against the model

- **Run the rules as written, and compare.** The rules in
  [model/rules.md](model/rules.md) are a program. An implementation that can
  evaluate them literally, however slowly, has an answer to check its fast
  path against: generate random histories, evaluate both ways, compare every
  result. [model/fuzz.py](model/fuzz.py) writes such histories and
  [model/scenarios.py](model/scenarios.py) is a ready list of cases with the
  outcomes they must give. *Tried:* Cardinal Node embeds a port of the
  evaluator, runs the model's scenarios and fuzzer histories through it and
  through the Python, and checks its own fast path against it.
- **Put a flaw in on purpose.** A test that has never failed has not been
  shown to test anything. Break one rule at a time and see that something
  notices ([model/README.md](model/README.md) lists the flaws tried on the
  space rules). *Tried:* on the model.

## Spaces

### Judging an entry once

*For:* making a message cost the same in a long space as in a new one.
*Untried.*

Everything about an entry except its signature is settled by its own causal
past ([spaces.md](spec/spaces.md#which-entries-are-valid)). So keep, with
each entry, what was found when it arrived: whether its signature counts,
whether it is valid, and which roles each identity held there.

- **Roles.** Additions are few. Give each `add_member` entry a number, and
  keep with every entry the set of additions it descends from, as a bit set:
  an entry's set is the union of its parents' sets, plus a parent's own
  number where that parent is an addition. An author's roles in an entry's
  past are then the roles given by the valid additions in its set that name
  that author.
- **The end of the space.** Do the same for `succeed` entries. An entry in a
  space with an owner is closed if its set holds a `succeed` of the owner
  whose signature counts. With no owner, count the members with a `succeed`
  naming one successor in the set.
- **Spaces nobody can add to.** An account space, a files space with one
  member, and a relationship have the members their genesis names, for good.
  There the role of an author is a lookup in the genesis, and an entry is
  valid if its signature counts, its ops are its role's, and the space had
  not ended. Most of a person's spaces are of this kind. *Tried in part:*
  Cardinal Node judges a space whose only member is its creator this way.

### When a signature changes

*For:* touching only what a change can reach. *Untried.*

A signature starts or stops counting when its author's identity log changes
which keys count, or when a witness or a `keep` arrives. Index entries by
author and signing key. When a key's standing changes, judge that key's
entries again. Only two kinds of entry have anything resting on them: an
`add_member`, on which everything written by the member it added rests, and
a `succeed`, on which the closing of everything after it rests. If neither
changed, stop. If one did, the bit sets above say which entries descend from
it.

### Valid heads

*For:* choosing parents without a search. *Untried.*

A new entry's parents are the heads of what its writer holds valid. Keep
that set as entries arrive: a valid entry enters it and its valid parents
leave. When an entry stops being valid, its valid parents come back unless
another valid entry descends from them, which is the only case that needs a
walk.

### An identity's keys at a cited head

*For:* not evaluating an identity log once per space entry. *Untried.*

A space entry cites a head of its author's log, and the question asked of it
is always the same: was this key in effect there, and has it been removed
since. Authors cite few distinct heads. Keep the answer per identity and
head, and throw it away when that identity's log changes.

## Succession

### Writing the initial state

*For:* not recomputing a space to end it. *Untried.*

A device keeps a space's state as it goes. When the cut is its valid heads,
which is the ordinary case, the state at the cut is the state it already
holds, written out in the canonical form.

### Checking the initial state without fetching it

*For:* following a succession without downloading the snapshot. *Untried.*

A blob reference is a function of the content and of the convergence secret
it was written under ([blobs.md](spec/blobs.md#encryption)). A follower
that has computed the state at the cut can chunk and encrypt it under the
successor's first epoch and compare the reference it gets with field 4 of
`start`. If they are equal the states are equal, and nothing was fetched.
If they differ, fetch the blob and compare the states themselves before
deciding: nothing says which epoch's secret the writer used.

### Remembering what was posted again

*For:* never posting the same work twice, and finding nodes by what they
were. *Untried.*

Two small tables on the device do both. One maps each entry the device
wrote to the entry that carries that work in each space it has been posted
into; a device looks there before posting anything again. The other maps the
`was` of each `create` it has seen in a successor to that node's id, filled
as entries arrive, so that an op waiting to name a node finds it when it
comes.

## Sync

### Fingerprints of any range

*For:* answering a reconcile message in time that does not grow with the
set. *Untried here; the method is from the paper [sync.md](spec/sync.md)
cites.*

Keep a set's ids in a balanced search tree in which every node also holds
the count and the sum of the ids beneath it. The fingerprint of any range
is then a walk down two paths, and adding an id updates one path.

## Blobs

### Finding a chunk you already have

*For:* reusing references across epochs and successions, as
[blobs.md](spec/blobs.md#encryption) asks. *Untried.*

A chunk's key depends on the epoch it was first written under, so the same
plaintext written later would get a new id. Keep, for each space and the
spaces it descends from, a table from a hash of each chunk's plaintext to
its reference. Before encrypting a chunk, look there. The table never leaves
the device, so the hash can be any keyed hash under a key of the device's
own.
