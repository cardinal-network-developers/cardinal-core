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
  and changing under entries already judged. *Tried:* Cardinal Node. One
  limit: both sides are handed the same reading of each op, so the
  comparison cannot catch a wrong reading, such as which op is a reader's.
  Test those by named cases. The same goes for comparing state kept as
  entries arrive with state worked out from scratch: both use one rule for
  what is accepted, so a wrong rule passes. A third way of working out the
  state, written from the text and kept apart from the other two, caught
  what they could not.
- **Put a flaw in on purpose.** A test that has never failed has not been
  shown to test anything. Break one rule at a time and see that something
  notices ([model/README.md](model/README.md) lists the flaws tried on the
  space rules). When the original goes back, give the file its old
  modification time too, or the build system keeps the flawed build and the
  next flaw's result is the last one's. *Tried:* twelve flaws in the
  model's rules, and seventy-five in Cardinal Node, six of which nothing
  noticed until a test was added for them.
- **Do not let a test hang on log order.** Ids are hashes, so which of two
  concurrent entries comes first changes from run to run, and a test that
  depends on it fails now and then. Order the entries, or assert for both
  orders. *Tried:* one such test in Cardinal Node failed about one run in
  forty.

## Spaces

### Judging an entry once

*For:* making a message cost the same in a long space as in a new one.
*Tried:* Cardinal Node. Taking an entry that builds on everything held
(opening it, checking its signature, judging it, applying it) took about
60 µs at the 200th entry, the 2,000th and the 20,000th alike, in a space of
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
  whose signature counts. A space with no owner never closes.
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

### An index becomes an id on the way in

*For:* keeping an [index](spec/state.md#a-node-made-in-the-same-entry) out
of everything but one step. *Tried:* Cardinal Node.

As soon as an entry's id is known, replace each index in its parsed ops
with the id it names, and keep the entry's bytes as they came. Nothing
after that step needs to know an index exists. Hash the varint of the index, not the
encoded integer the op holds: for 1 those are the bytes `01` and `08`. Read
the integer at its full width, so that a huge one names nothing instead of
wrapping round to an op that is there.

- An op built with an index means nothing until it is in its entry. Have
  the code that builds an entry read its ops through the same step as an
  entry that arrives.
- A writer that cuts a long run of ops into several entries cuts first and
  numbers after: what follows a cut names by id what an earlier entry
  made.
- Number last of all. Anything put in front of the ops after they were
  numbered, such as a rotation that came due and is started in the same
  entry, moves every index and every node id by one. Cardinal Node did
  this: a burst written as a key changed was not accepted anywhere.
- Write what is new first. A move into a folder made in the same run finds
  the folder's `create` earlier in the entry only if new nodes come before
  changes to old ones.

### One function for what is current

*For:* fetching, cleaning up and counting copies by one rule
([blobs.md](spec/blobs.md#retention)). *Tried:* Cardinal Node, where the
three had drifted apart.

Whatever fetches for a full holder, whatever frees old content, and
whatever counts copies each need "the content current state references".
Give them one function. If the device also limits what it serves a contact,
widen that by the same function, or the contact's full holder asks for ever
for content it is refused.

### More than one sealed form

*For:* not assuming that a sealed entry and an entry are one to one.
*Tried:* Cardinal Node.

An author can sign an entry twice, which gives it two sealed forms
([spaces.md](spec/spaces.md#entries-and-sealed-entries)). Hold every sealed
form for reconciling, and judge and apply by entry id. No table from sealed
id to entry id is needed: a form has to be opened to be checked, and
opening it gives the entry id. If that entry is already held, keep the form
beside it and do nothing more. Take the wraps hash over the list as it
came, not over a list built again from what was parsed.

### What an epoch found when it arrived

*For:* answering [when to rotate](spec/spaces.md#when-to-rotate) after a
restart. *Tried:* Cardinal Node.

The test compares now with when the epoch reached the device, so that
moment has to be kept. Store, with each epoch, a fingerprint of the current
encryption key of each member and whether each was frozen, as the device
held them when it first held the epoch's key. Take it then, and not when an
entry arrives: an entry the device cannot open yet is not known to start an
epoch. It is a few dozen bytes a member. It is not written only once: a
member who is added later has to be added to it, or their key changing is
never noticed. The two reasons that are read from the entries need no
record: both ask only whether the entry that started the epoch descends
from another.

The entries themselves say which keys their writers knew
([D354](decisions.md#d354-a-key-change-says-which-keys-it-knew)), and that is
better than the device's own account. The simplest way to use it is to
correct the record: where a listed key is one of a member's, in their log, set
the record's key for them to it, taking one they have replaced before their
current one. The comparison then needs no second case. Look at the entry
that started the epoch and at those that added the present members, not at the
whole space: this is asked before every write.

### What is not shown still counts

*For:* nodes of kinds a device does not know, and nodes in places where
their kind means nothing ([state.md](spec/state.md#operations)). *Tried:*
Cardinal Node.

- **One test for "belongs", used at every level.** A files view shows a
  node if its kind is known and every node above it is a folder. Listing,
  finding a path and reporting conflicts all go through that one test. A
  check of the folder asked about alone lists what is inside a folder that
  sits inside a file.
- **Whatever cleans up must count what is not shown as current.** Once a
  move into a meaningless place is accepted, a cleaner that compares what
  the folder shows with what history names takes a file moved into a file
  for an old version, and frees content that is live.

### The answer about hosts as one function

*For:* [asking before naming a person's hosts](spec/hosts.md#telling-others-where-to-reach-you).
*Tried:* Cardinal Node, with the answer kept in the account. Not tried with
the list as the answer.

Make the decision one pure function of what the list holds now, whether
there is a host, whether the space is joined and is a relationship, and
who is not a contact. Asking, naming unasked, emptying and
keeping current all read off it, and it tests without a service.

- Keep apart the two things a device may do to a list: change what it
  already names, which it does on its own, and name a host where none is
  named, which it does only when its person says so on that device. A
  device that fills an empty list because "there is a host and everyone
  here is a contact" undoes a no that another device wrote.
- Whom the person has been told of is this device's own note, beside the
  space and not in it. Do not work it out from the space's history: the
  list is set again whenever an endpoint or a token changes, so "added
  since the list was last set" empties itself before anyone has read it.
- Read two lists set at the same moment through one function that gives
  empty if either is, and use it wherever a host of someone's is looked
  up, not only where the list is shown.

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

## Storage

### The store says which format it is

*For:* never opening a store written under other rules. *Tried:* Cardinal
Node.

A change such as [D59](decisions.md#d59-an-id-says-who-signed) leaves old
entries that verify under no current rule. A device that opens such a store
finds nothing valid in it, shows nothing, and keeps every chunk, because
nothing it can read names them. Write a marker when a store is made. On
start, refuse a store with another marker, or with none, and say plainly
what it is and what to do with it. Never open it as far as it goes.

- **Say what "none" is.** A service makes keys and empty directories before
  anyone is set up, and that is not a store. Cardinal Node takes a
  directory with no marker to be an old store when it holds an identity, a
  space or an object.
- **Write the marker in one place.** Setting up, pairing in and restoring
  each make a store. Find the one function they share and write it there,
  first.
- **Refuse from every command.** If only the service refuses, the person
  hears that no service is running and nothing more. A client that talks
  only to the service needs the words too.
- **Have a way to remove an old store that parses none of it**, by the
  names of the files alone. Remove the marker first and the identity last,
  so that a removal cut short leaves something nothing opens, and running
  it again finishes.
- An updater that checks the new version starts, and puts the old one back
  when it does not, does the right thing here by itself.

### Secrets under one platform key

*For:* keeping no secret as plain text at rest
([crypto.md](spec/crypto.md#secrets-at-rest)), most of all out of backups,
which copy a home folder wherever they go. *Untried.*

Make one random key for the device and keep only it in the platform's
store: the Android Keystore, DPAPI or a TPM on Windows, the Secret Service
in a Linux desktop session, a TPM where there is one. Encrypt every other
secret file under it. A service started at boot on Linux finds the Secret
Service locked until someone signs in; there, keep the owner-only file,
check whether the disk is encrypted, and say so in status when it is not.
Know a service started at boot from how it was installed, or from a
setting its person changes, never from whether it is plugged in now.
The Android Keystore never gives out a key's bytes: there, keep the
device's random key in the app's own files wrapped (encrypted) under a key
the Keystore holds, and unwrap it at each start to give the service. A
copy of the app's files on another phone opens nothing
([D312](decisions.md#d312-the-sheets-key-checked-by-the-service-and-a-new-device-reached-at-once)).
It costs a dependency per platform and a start that waits on the platform.

### Chunks that nothing names

*For:* leaving no chunk behind. *Tried:* Cardinal Node.

A chunk store keyed by content does not say which space a chunk belongs to.
A pass that deletes only what it knows to be old, as Cardinal Node's does,
is the right default: a mistake in finding what is current then deletes
nothing. But it never frees the chunks of a space the device has stopped
holding, or can no longer read. Add a second pass that is run on purpose.
Report its count and size first, and delete on the person's word.

- **Mark from every blob reference in every op of every entry held**, by
  looking for records shaped like one. That needs no knowledge of profiles,
  covers a profile the build does not know, and errs toward keeping. An old
  version past its keep period is still named this way; the first pass
  frees those.
- **A missing index hides its chunks.** Where an index named by an entry is
  not on the device, its chunks look as if nothing named them. Then the
  pass can only count, and must not delete. That is the usual state of a
  device that keeps files on demand. An evictor that never dropped an index
  while it held one of its chunks would let the pass delete there too.
- **Do not delete while anything is unread**: a space that will not open,
  or entries still waiting, may name what looks unnamed.
- Leave out whatever is newer than the time a commit takes to name its
  chunks, stop commits for the length of the pass, and before deleting look
  again at what arrived meanwhile.

## Sync

### Symbols kept between exchanges

*For:* answering and opening [exchanges](spec/sync.md#reconciliation) of a
small difference in time that does not grow with the set. *Tried:* Cardinal
Node, in its reconciliation measurements.

Coding a set from scratch costs a pass over every id for each batch of
symbols: about 30 ms a side for 100,000 ids on a desktop, several times
that on a laptop, and no doubt more on a phone. Since a symbol depends only on the label and
the ids, keep each set's first few thousand symbols, and change them as ids
come and go: an id added or dropped touches the symbols it goes into among
them, about `2 ln(m)` of the first `m`. An exchange then takes its first
symbols from those kept, as an opener, or subtracts them, as a responder,
and codes the set only for symbols past them. Copy them when an exchange
opens, since every symbol of an exchange codes the set as it was then.
4,096 kept symbols are 192 KiB a set as 48-byte structures, and decode a
difference of up to about 2,800 ids.

### The load follows who answers

[sync.md](spec/sync.md#fetching-objects) asks that a peer that answers
sooner be asked for more. How is the implementation's business; what
follows is what the reference node does, measured on simulated links with
one device on a slow link (1.5 Mbit/s) holding new entries that three peers
on fast links to each other lacked. Asking each peer in ascending order, as
the node first did, made the slow device send every entry three times, once
to each peer. With the three changes below it sent each about 1.1 times
for 10,000 new entries and 1.6 times for 1,000, and finished in half the
time. Small batches still go out about twice: they reach every peer before
anything can pass between them.

- **Each device asks in an order of its own.** It sorts what it lacks by a
  keyed hash (the node keys BLAKE3 with a hash of its signing key), not
  by id. Devices fetching the same news from one peer then start on
  different parts, and get the rest from each other as notices and
  exchanges show them held. Its blob fetches already did this.
- **What arrived meanwhile is left out** of the next batch, whoever it came
  from.
- **A peer is trusted with more as it answers.** The node asks a new peer
  one batch of 8 ids. While each answer comes within 250 ms beyond two
  round trips, or at least half as fast as the best peer's lately, the
  batch doubles up to 256 ids, and then the number of batches in flight
  doubles up to 8. An answer that does neither halves the batch and leaves
  one in flight. A slow peer is then asked for little, and nobody measures
  anyone on purpose.

With one fast and one slow peer serving a new device, the slow one no
longer sets the pace (12.6 s against 10.4 s for the fast peer alone, and
16.4 s before). The cost: with three equally fast peers and a large
difference, up to 14% slower, since every peer starts small. The numbers
are the node's choices, not the protocol's.

## Blobs

### One enormous file

*For:* applications choosing between a file and nodes.

One enormous file is right for what is written once and read after: a film,
a disk image, an archive. It is wrong for a live database. Storage copes,
since a change stores only the chunks it touched. Merging does not, since
two devices that change one file at once leave two versions of all of it.
Keep records as nodes: a space already syncs and merges record by record.

### Finding a chunk you already have

*For:* reusing references across epochs and successions, as
[blobs.md](spec/blobs.md#encryption) asks. *Untried.*

A chunk's key depends on the epoch it was first written under, so the same
plaintext written later would get a new id. Keep, for each space and the
spaces it descends from, a table from a hash of each chunk's plaintext to
its reference. Before encrypting a chunk, look there. The table never leaves
the device, so the hash can be any keyed hash under a key of the device's
own.

## Hosts

### A host named by DNS

*For:* a device that looks host names up, which no device has to
([hosts.md](spec/hosts.md#grants)), reaching a host whose endpoints name
it by a host name as well as by address. *Untried.*

Dial the addresses in the list first; they are what every device can use.
Look the name up only when none of them answered, and then dial what it
gives. Each time it resolves, save the addresses it gave, beside the
endpoint and with when, and keep the [known paths](spec/hosts.md#known-paths)
that reached the host; when the name stops resolving, or is withdrawn, try
those before giving up. A session proves itself by the host's key, so an
address that has gone stale costs one attempt and nothing else. Keep the
endpoint as it came: the name is what others were given.

A host that names itself by a name resolves the name when it writes its
endpoints and writes the addresses beside it, and writes them again when
its addresses change.

## Numbers the specification leaves open

How long software keeps telling its person that a device "speaks something
this app doesn't" (link reset reasons 1 and 2) is its own: it may keep the
note until it sees that device under a new link key, or until it restarts.

*For:* a second implementation that wants a starting point where the
specification gives a rule and no number. *Tried:* each is what Cardinal
Node chooses where its person has said nothing. They are its choices, not
the protocol's.

| What | The rule | Cardinal Node |
|---|---|---|
| Notices ([sync.md](spec/sync.md#notices)) | a random selection of at least three peers | 8 |
| Neighbours ([sync.md](spec/sync.md#neighbours)), helping others / not | more for one that helps others | in each group 6 / 3; lifelines at least 8 / 3; in all at most 32 / 8 |
| Looking for a contact ([sync.md](spec/sync.md#neighbours)) | while the person turns to them, and a while after | 10 minutes after |
| Keepalive ([link.md](spec/link.md#keepalive-and-idle)) | often enough to hold the NAT mapping open | every 20 seconds |
| A chunk not held, in a spot check ([blobs.md](spec/blobs.md#counting-copies)) | counts against a holder once the checker has had it a while | an hour |
| A check passed lately ([blobs.md](spec/blobs.md#counting-copies)) | still counts in what the person is shown | 7 days |
| Old versions ([blobs.md](spec/blobs.md#retention)) | the person's policy | history for 30 days, in every space |
| A recovery policy ([identity.md](spec/identity.md#guardians)) | a threshold of more than half the guardians | just more than half, and a delay of 7 days |
| Bluetooth ([carriers/ble.md](carriers/ble.md#the-persons-choice)) | the person's choice | off |
