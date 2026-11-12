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
- **Compare in three orders of arrival.** A fast path keeps what it found
  when each entry arrived, so most of its mistakes are about order. Feed
  each history in the order it was written; shuffled, comparing after every
  entry and not only at the end; and with the identity logs arriving late
  and changing under entries already judged. *Tried:* Cardinal Node.
- **Put a flaw in on purpose.** A test that has never failed has not been
  shown to test anything. Break one rule at a time and see that something
  notices ([model/README.md](model/README.md) lists the flaws tried on the
  space rules). *Tried:* twelve flaws in the model's rules, and sixteen in
  Cardinal Node's fast path, two of which nothing noticed until a test was
  added for them.

## Spaces

### Judging an entry once

*For:* making a message cost the same in a long space as in a new one.
*Tried:* Cardinal Node. Taking an entry that builds on everything held
(opening it, checking its signature, judging it, applying it) took about
50 µs at the 200th entry, the 2,000th and the 20,000th alike, in a space of
two people on one laptop. Running the rules as written over the same
history took 13 ms at 100 entries and 2 s at 800.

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
- **Share the sets.** An entry with one parent, where that parent is neither
  an addition nor a `succeed`, has its parent's set: point at it and copy
  nothing. A merge whose sides hold the same set, or where one holds the
  other's, points at the larger. Almost every entry then costs one pointer.
- **Look in the genesis first.** The roles a genesis gives are in every
  entry's past and need no bit. In a space nobody adds to, which is most of
  a person's spaces, that is the whole of it: a role is a lookup in the
  genesis.

### When a signature changes

*For:* touching only what a change can reach. *Tried:* Cardinal Node, tested
against the rules and not timed.

A signature starts or stops counting when its author's identity log changes
which keys count, when a witness or a `keep` arrives, or when an entry
arrives that a `keep` already held lists.

- **Work out one author's signatures together.** An entry of one key can
  witness an entry of another of the author's removed keys, which then
  witnesses a third. Judging only the key that changed is not enough: go
  round all of that author's keys until nothing changes.
- **Keep the entries that are waiting, by author and key.** Only an entry
  whose key was removed, and which nothing witnesses yet, can be witnessed.
  Keep those apart. The table is usually empty, and a new entry that cites a
  head already holding a key's removal can skip that key's entries whole.
- **Then follow what rested on it.** Only two kinds of entry have anything
  resting on them: an `add_member`, on which everything written by the
  member it added rests, and a `succeed`, on which the closing of everything
  after it rests. If neither changed, stop. If one did, the bit sets above
  say which entries descend from it. Cardinal Node scans the log order from
  the first changed entry instead, which is simple, correct, and as slow as
  the space is long.

### Valid heads

*For:* choosing parents without a search, and for keeping the common case
fast. *Tried:* Cardinal Node.

A new entry's parents are the heads of what its writer holds valid. Keep
that set as entries arrive: a valid entry enters it, and every valid head
the new entry descends from leaves. Those are usually its parents, but not
always: another device may have built on an entry this one holds invalid,
and the valid heads are then further back. When an entry stops being valid,
its valid parents come back unless another valid entry descends from them,
which is the only case that needs a walk.

Use the same set to decide whether an entry can simply be applied on top of
the state: it can if it descends from every *valid* head. An entry held
invalid is a head for good, because nobody builds on it, so a test against
all heads fails for every entry after the first invalid one.

### Log order, one entry at a time

*For:* keeping [log order](spec/identity.md#entries) without working it out
again. *Tried:* Cardinal Node. Beside one invalid head, taking the 2,000th
entry fell from 732 µs to 51 µs.

A new entry has no descendants, so placing it moves nothing else. It goes
after the last of its parents, immediately before the first entry from
there on whose id is larger than its own, or at the end.

### An identity's keys at a cited head

*For:* not evaluating an identity log once per space entry. *Tried:*
Cardinal Node, more simply than first suggested here.

A space asks one thing of an identity log: was this key in effect at this
head, and has it been removed since. The evaluation of the log already
answers that for every key and head. Keep its result. When the log changes,
evaluate it again and compare: if the answers are the same, nothing in any
space has to be looked at.

### More than one sealed form

*For:* not assuming that a sealed entry and an entry are one to one.
*Untried.*

An author can sign an entry twice, which gives it two sealed forms
([spaces.md](spec/spaces.md#entries-and-sealed-entries)). Keep a table from
sealed id to entry id, hold every sealed form for reconciling, and judge
and apply by entry id.

### What an epoch found when it arrived

*For:* answering [when to rotate](spec/spaces.md#when-to-rotate) after a
restart. *Untried.*

The test compares now with when the epoch reached the device, so that
moment has to be kept. Store, with each epoch, the current encryption key
of each member and whether each was frozen, as the device held them when
the epoch's first entry arrived. It is a few dozen bytes a member, written
once an epoch. The two reasons that are read from the entries need no
record: both ask only whether the entry that started the epoch descends
from another.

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

## Storage

### The store says which format it is

*For:* never opening a store written under other rules. *Untried:* Cardinal
Node writes no marker.

A change such as [D59](decisions.md#d59-an-id-says-who-signed) leaves old
entries that verify under no current rule. A device that opens such a store
finds nothing valid in it, shows nothing, and keeps every chunk, because
nothing it can read names them. Write a marker when a store is made. On
start, refuse a store with another marker, or with none, and say plainly
what it is and what to do with it. Never open it as far as it goes.

### Chunks that nothing names

*For:* leaving no chunk behind. *Untried.*

A chunk store keyed by content does not say which space a chunk belongs to.
A pass that deletes only what it knows to be old, as Cardinal Node's does,
is the right default: a mistake in finding what is current then deletes
nothing. But it never frees the chunks of a space the device has stopped
holding, or can no longer read. Add a second pass that is run on purpose.
Mark every object reachable from a blob reference in any space held, old
versions still kept included, and from files being written. Whatever else
is older than the time a commit takes to name its chunks is named by
nothing. Report its count and size first, and delete on the person's word.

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
