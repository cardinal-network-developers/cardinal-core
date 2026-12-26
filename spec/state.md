# State

Status: draft. Normative.

A space's entries are a history. Its **state** is what that history adds up
to: a tree of nodes. Every profile ([profiles.md](profiles.md)) uses this one
tree. A files space puts folders and files in it, a conversation puts
messages in it, and an account space puts contacts and settings in it.

**State is a pure function of the set of entries** and the members'
identity logs. Every member computes the same state from the same set, with
no coordination, whatever order entries arrived in, and no merge ever
discards data silently. Entries are discarded
only for reasons of authority ([spaces.md](spaces.md#authors)), and software
shows when that happens.

## Nodes

A node has:

- an **id**, 16 bytes;
- a **kind**, a uint or bytes(32), set at creation and never changed;
- a **position**: a parent node id and a name (text);
- **fields**: a map from uint keys to values. A field key is an
  [integer](encoding.md#values), so it is below 2^60, though a record's own
  keys may be larger: an op that gives a node a field with a larger key
  violates the profile;
- a **deleted** flag.

The **root node** has id sixteen zero bytes, always exists, and has no
kind, no position and no fields: it is only ever a parent. A node's id is
the first 16 bytes of
`BLAKE3(entry id || varint(i))`, where `entry id` is the id of the
[space entry](spaces.md#entries-and-sealed-entries) (not the sealed entry)
that created it, and `i` is the zero-based position of the `create` op in
that entry's op list.

Each identity has a **reach node** in every space
([profiles.md](profiles.md#reach)). Its id is the first 16 bytes of
`derive("reach node", identity id)`. Like the root it always exists, is
never created, and has no kind and no position. Only that identity writes to
it, and only with `set`.

Names need not be unique within a parent. Two nodes created concurrently
with the same name in the same folder both exist; views disambiguate them
([profiles.md](profiles.md#files)).

Only a folder, a file and a link have a name, in whichever profile has
them. Every other kind the profiles of this specification define has the
empty name, and so has an application space's
[document node](profiles.md#document-nodes): a `create` or `move` that
gives one of them any other name violates the profile. A kind a table
lists as retired or not used is not checked: nothing writes one. What a name means for a kind of an
[application](profiles.md#applications-normative) is its document's to say
([D264](../decisions.md#d264-only-folders-files-and-links-have-names)).

## Operations

Each op is a record whose key `0` is the op number, as in every op table
in this specification; the tables list the other keys. Profile op numbers
start at 32. These are shared by every profile:

| Op | Name | Fields |
|---|---|---|
| 32 | `create` | 1: kind; 2: parent id; 3: name; 4: fields (record); 5: retired ([D106](../decisions.md#d106-succession-is-the-owners-and-carries-what-the-cut-holds)) |
| 33 | `set` | 1: node id; 2: field key; 3: value (absent to clear); 4: beside (true, or left out) |
| 34 | `move` | 1: node id; 2: new parent id; 3: new name |
| 35 | `delete` | 1: node id; 2: beside (true, or left out) |
| 36 | `restore` | 1: node id |
| 37 | `checkpoint` | see [Checkpoints](#checkpoints) |

Where `create` or `move` holds a parent id, it may hold an
[index](#a-node-made-in-the-same-entry) instead, to put a node under one
made earlier in the same entry.

A profile may restrict which kinds may be created where, and which fields
exist. An op numbered 32 or above that neither this table nor the profile
defines violates the profile.

A kind is not like an op. Nobody can apply an op they do not know, but any
device can make a node of a kind it does not know. So a `create` is
accepted whatever its kind and wherever it puts the node, and a `move`
wherever it takes one, unless the profile says in so many words that it is
not. The core profiles say so
nowhere: their tables tell what a kind means and where it belongs. A node
of a kind a device does not know, or in a place where its kind means
nothing, is in the state and in the
[canonical state](#canonical-state) like any other, and is kept and synced.
Software does not show it, nor a conflict in it. So software that predates
a kind computes the same state as software that knows it, and passes on
what it cannot read, content included
([blobs.md](blobs.md#retention)).

A valid entry is **accepted for state** unless any of its ops violates the
profile, breaks the author-owned rule
([profiles.md](profiles.md#shared-rules-normative)), is a `delete` written
beside by the owner of somebody else's author-owned node, names a reach node
other than by its own identity's `set`, names the root other than as a
parent, or names a node that does not exist for it: one whose `create` is
not in an accepted entry in the entry's causal past, and that is not a
parent named by [index](#a-node-made-in-the-same-entry). The root, the
reach nodes, and the nodes a successor's
[initial state](spaces.md#the-successor) carried need no `create`. A
rejected entry is ignored as a whole for state, though it still syncs. A
node is **named** by:

- field 1 of `set`, `move`, `delete`, and `restore`;
- field 2 of `create` and of `move` (the parent);
- any field that the profiles
  [list](profiles.md#shared-rules-normative) as naming a node of its space,
  such as a message's "in reply to".

A profile may say that some ops **do not count**
([profiles.md](profiles.md#group)). Such an op does nothing, as if it were not
in its entry: a value is not recorded and supersedes nothing, no flag is set
or cleared, and it touches nothing. The rest of its entry stands, and the
places of the entry's ops are as they are. Which ops those are is told from
the entry, its causal past and the [initial state](spaces.md#the-successor)
alone, so it is settled when the entry is.

Such an op is still an op of its entry when whether the entry is accepted
is told. One that names a node that does not exist, gives a field a key too
large, sets field 15, or is an op on somebody else's author-owned node makes
the whole entry not accepted for state, whether it would count or not.

### A node made in the same entry

A node's id follows from the id of the entry that creates it, and that id
covers every op in the entry. So no op can hold the id of a node its own
entry creates: the id does not exist until the entry is finished.

Where `create` or `move` holds a parent (field 2), it may therefore hold an
unsigned integer in place of an id. It is an **index**: the zero-based
place, in the entry's op list, of a `create` that comes earlier in the same
entry. Every op in the list is counted, as for a node's id. The node that
`create` makes is the parent.

```
5: [{0: 32, 1: 1, 2: h'00000000000000000000000000000000', 3: "Trip", 4: {}},
    {0: 32, 1: 2, 2: 0, 3: "plan.txt", 4: {1: h'6869'}}]
```

These are the ops of one entry in a files space. The first makes a folder
under the root. The second makes a file in that folder: its field 2 is
`0`, the first op.

- **Told apart by type.** An id is sixteen bytes and an index is an
  unsigned integer. Anything else where a node id belongs names no node:
  another type, bytes of another length, an integer where only an id is
  taken. Then the entry is not accepted for state, as with an id that
  nothing was created with. It is not malformed, and whether it is valid
  does not turn on this.
- **Turned into the id on arrival.** A device works out the parent's id
  when it takes the entry: the first 16 bytes of
  `BLAKE3(entry id || varint(index))`, as for any node. What is hashed is
  the varint, not the encoded integer the op holds. Everything the device
  keeps holds the id, the [canonical state](#canonical-state) included. The
  entry keeps its bytes.
- **Earlier, and a `create`.** An index that is not smaller than the place
  of the op holding it, or at which there is no `create`, names nothing,
  and the entry is not accepted for state.
- **Bound like an id.** The entry's id and its one signature cover the op
  list and its order. Nobody can move an op to another entry, or put
  another `create` in its place, without making another entry.
- **A parent, and nothing else.** A `create` already gives its node its
  fields and its position, so nothing else in the same entry needs to name
  it. Field 1 of `set`, `move`, `delete` and `restore` holds an id.
  So does a field of a node that holds a node id: a reply cannot answer a
  message made in the same entry.

These checks depend on the entry, its causal past, and which entries are
valid, so every device that holds the same entries and identity logs makes
the same decision. A reply to a message that is later found invalid is
therefore ignored too; software shows both as discarded, and shows them
again if the message is later found valid. A move skipped to
prevent a cycle is not a rejection; it is part of the merge, below.

## Merge rules

Let the **valid entries** be those the space's rules find valid
([spaces.md](spaces.md#which-entries-are-valid)). Process their ops in log
order.

### Fields are multi-value registers

For each node and field key, the field's **values** are those written by
`set` ops (or by `create`) that no other `set` of the same field has
superseded. A `set` supersedes another if its entry is a descendant of the
other's entry, or if both are in the same entry and it comes later in the
op list.

- One value means the field is settled.
- Several values mean a **conflict**. Every value is kept. The field stays in
  conflict until some later `set` that descends from all of them settles it.
- Applications decide how to present a conflict. Files show every version, and
  a save of one keeps the others, by setting them again
  ([profiles.md](profiles.md#mapping-to-a-disk-guidance)). Nothing is chosen
  silently.
- A `set` written **beside** (field 4) supersedes nothing: its value is
  added to the field's values, and is superseded like any other. It is for
  a change whose writer had not seen every value the field has. An entry
  descends from everything its device holds, seen or not, so without it
  such a change would replace those values instead of standing in
  conflict with them. That happens when the person changes a field whose
  values include one their device holds but has not shown them, such as an
  edit that arrived while the file had changes of its own on this device.
  Software MUST write that `set` beside.

### Moves form a tree

Positions follow the move algorithm of Kleppmann et al., "A highly-available
move operation for replicated trees" (2021):

- Apply `create` and `move` ops in log order.
- A move that would make a node its own ancestor is skipped.
- Concurrent moves of the same node: the one later in log order wins. The
  losing position is not a conflict; the node was moved twice, and one move
  was applied last.

Because the procedure is defined on the full log order, an implementation
that receives an entry out of order undoes and redoes later moves, or
recomputes. The result is the same on every device.

### Deletion yields to concurrent work

A `delete` of node `N` takes effect unless an op in a concurrent entry
**touches** `N`. An op touches `N` if any node it names (as target, parent,
or new parent) is `N`, or is beneath `N` in the state computed from the
delete's causal past and the ops before it in its own entry: what one
entry does means what the same ops in two entries would. Nothing else
touches a node. A field that names one does not: a message is deleted though
somebody was answering it, or reading up to it. Nor does a `delete`,
beside or not: it is no work that another delete could lose. Ops in entries
that descend from the delete do not
count: they were written knowing about it. If the delete is touched:

- the node stays, and is flagged **delete conflict**;
- descendants that were not touched concurrently are deleted;
- the application shows the user that someone deleted what someone else was
  still changing.

**Two deletes are one wish.** Where two people delete one node, or one a
folder and the other a file in it, neither makes the other yield, and both
stand ([D358](../decisions.md#d358-two-deletes-are-one-wish)). Concurrent
deletes of one node are one delete in all that follows, and so are two that
are each concurrent with a third: one restore brings back what any of them
took, whether or not its writer knew of the third. A `delete` written beside,
or one that does nothing, makes no others one. Where concurrent deletes of
different nodes took one node, its flag is
that of the delete which names the nearest, the node itself or the nearest
above it. So a file deleted by itself stays deleted when the folder around it
is restored.

Which is the nearest is told from where the nodes are in the state the merge
has come to, not from where a delete found them: for a `restore`, at its own
place in log order, among the deletes it undoes; for a
[canonical state](#canonical-state), after every entry. So a `move` after both
deletes can change whose flag it is. A delete whose node is no longer there,
neither the node itself nor above it, counts only where every one is so, and
of these the last in log order. So a file whose folder was moved from one
deleted folder into another comes back with the folder it is in now.

A `delete` written **beside** (field 2) deletes nothing. It flags the node
delete conflict, as a delete that concurrent work had touched does. It is
for a delete whose writer had not seen everything that touches the node,
as a `set` written beside is: made by a person whose device holds a change
to the node, or to anything beneath it, that it has not shown them. Software MUST write
that `delete` beside. The flag says that a node stayed which someone
meant to delete.

**A `delete` of a node that was already deleted when it was written does
nothing**, beside or not: it flags nothing, on the node or beneath it.
Whether it was is told, as "beneath" is, from the delete's causal past and
the ops before it in its own entry: a delete there took the node, and no
restore there brought it back. So where one person restores a node and
another beside them deletes it a second time, the restore stands, whichever
comes first in log order
([D355](../decisions.md#d355-a-delete-of-what-was-deleted-does-nothing)).

**A placeless node is always under the root, and beneath no other node.** A
profile may say that a kind is placeless. A `create` of a node of it puts it
under the root, whatever parent the op names, and a `move` of one does
nothing; that parent must exist all the same, as any op's must. So its parent
is the root in the [canonical state](#canonical-state) too. A `delete` of
another node flags neither it nor what is beneath it, a delete of it flags it
and what is beneath it, and an op on either touches nothing above it. Nor does
such a `create` or `move` touch anything, neither the node nor the parent
it names ([D356](../decisions.md#d356-a-conversation-is-always-at-the-root)).

Deleted nodes keep their fields. Each deleted flag remembers the `delete`
that set it: a delete of `N` flags `N` and every node beneath it that is
not already deleted and that no concurrent op touched. A `restore` of `N`
clears `N`'s flag and the flags the same delete set beneath it, and no
others, so a node deleted on its own before stays deleted, as in a trash.
A node made under `N` after it was deleted was flagged by nothing, so it
comes back with `N`.
A restore of a node that a delete conflict kept clears its delete
conflict, and the flags the delete that yielded there set beneath it: the last
in log order, where the restore undoes several that yielded there one after
the other. Where another restore has cleared the flag of `N` already, or its
conflict, a restore still clears what is beneath `N`: the flags of the last
`delete` of `N` in log order that did something and that is in the restore's
causal past, or before it in its own entry.
Where the flags came from a [canonical state](#canonical-state), such as a
successor's initial state, the nodes carried with one delete number count
as flagged by one delete, a node kept by a delete conflict with them. That
delete counts as a delete of each of these nodes that has none of the others
above it in that state, and of no other node.

Nothing is erased: the delete and the restore both stay in the history, and
the flags are only in the state computed from it. History is the undo.

A restore undoes what the deletes in its causal past, or before it in its
own entry, did, and nothing else. It touches `N`, and for a concurrent
delete of `N`, or of a node above it, it touches everything beneath `N`
too: such a delete yields, and what the restore brings back is whole. The
delete conflict that delete leaves stays, whichever of the two comes first
in log order: whoever restored `N` did not know that someone was deleting
it. A deleted node has no delete conflict to show. Brought back, it shows
that of the deletes that yielded there and that the restore did not know of.
What is beneath `N` when a restore brings it back is told in the state the
merge has come to in log order, not in the restore's past: a node moved out
of `N` meanwhile is not `N`'s to bring back.

### What the owner takes down

In a space with an owner, the owner's `delete` of an
[author-owned](profiles.md#shared-rules-normative) node that somebody else
created is no deletion in the sense above. It **takes the node down**, and
the owner's `restore` of the node puts it back
([D335](../decisions.md#d335-a-groups-owner-may-take-a-message-down)):

- a node is taken down while the last of these ops on it, in log order, is a
  `delete`. Only the owner's own count, so nothing its creator or anyone
  else writes, before, beside or after, puts it back. The rules of the
  section before do not apply to them: such a `delete` yields to nothing,
  touches nothing, and clears and sets no deleted flag, and such a `restore`
  brings back nothing its creator deleted;
- a node taken down, and everything beneath it, whoever wrote it and
  whenever, is out of the space as deleted nodes are: software shows none of
  its content, and shows where it stood that the owner took it down. It
  keeps its fields, and changes to them are computed as ever, unseen;
- its creator may still delete it, and may not restore it from being taken
  down.

Nothing is erased: the history keeps it, as it keeps what is deleted. What
only a taken-down node refers to is no longer
[live](blobs.md#retention). A [fresh start](spaces.md#the-successor) leaves
it behind; any other successor carries it, taken down (field 13 of its
[record](#canonical-state)). The owner is whoever the space's own genesis
names, so in a successor that was handed on it is the new owner who may put
it back.

### Nothing else

Every application builds on these rules. An application that needs
ordered sequences creates nodes under a parent and orders them by log order,
with the nodes a space started with first, in the order its initial state
[ranks](#canonical-state) them.
Log order is the same on every device, and respects causality: a reply always
comes after what it replies to. It is not the order things were written in:
an entry written with old parents sorts among them. A conversation, where
that would let anyone place a message among what others have already read,
shows messages as they arrive instead
([profiles.md](profiles.md#relationship)).

## Checkpoints

A long history is a cost for a new device. A **checkpoint** records the state
at a point, so that a device can start there instead of at the beginning.

`checkpoint` op fields:

| Key | Field |
|---|---|
| 1 | frontier: the ids of the entries whose state this describes, which are the entry's own parents; a frontier that is not is malformed ([D176](../decisions.md#d176-eight-base-and-blob-details)) |
| 2 | state root: `BLAKE3` of the canonical state at that frontier |
| 3 | state blob: [blob reference](blobs.md#references) to the canonical state |

Fields 2 and 3 are always there; field 1 may be left out, since it can
only be the entry's parents. Each has the type the table gives, as for
every op ([spaces.md](spaces.md#control-operations), [D203](../decisions.md#d203-five-readings-from-the-third-node-round)).

Field 3 is one [blob](blobs.md) of the canonical state's encoding, sealed
with the [convergence secret](blobs.md#encryption) of the epoch the
checkpoint's own entry is written under. Field 2 names the state whatever
epoch sealed it: a reader checks the blob against it, and refuses a blob
that does not open to an encoding whose `BLAKE3` is that root; the stored
ciphertext's hash is the chunk id, never the root ([D176](../decisions.md#d176-eight-base-and-blob-details)).

A checkpoint changes nothing about the state. It is a claim about the state
of the valid entries in its frontier's causal past, which anyone holding the
history can check. Validity can change after a checkpoint is written, when a
removal or a recovery arrives later, so a checkpoint that was true can
become false. Holders check checkpoints against what they know now, and a
light holder treats such a change as one of its triggers below.

### Canonical state

The **canonical state** is the record `{0: 13, 1: list of node records}`,
sorted by node id. The root has no record. A reach node has one once any
field of it has been set, and it holds fields 1 and 5 alone. Each other
node record is:

| Key | Field | Type |
|---|---|---|
| 1 | id | bytes(16) |
| 2 | kind | uint or bytes(32) |
| 3 | parent | bytes(16) |
| 4 | name | text |
| 5 | fields | list of `{1: key, 2: list of {1: entry id, 2: value}}` |
| 6 | delete number: of the delete that took the node, or that yielded where a delete conflict kept it; 0 for neither | uint |
| 7 | position writer | bytes(32) |
| 8 | delete conflict | bool |
| 9 | creator identity | bytes(32) |
| 10 | rank | uint |
| 11 | created | uint |
| 12 | arrival | uint |
| 13 | taken down | bool |

- Fields are sorted by key, and values by the id of the entry that wrote
  them, and where one entry wrote several, by the place of the op that
  wrote each. A `set` with no value is a value like any other: it is recorded as
  `{1: entry id}`, with no field 2. So a field that was ever set has a
  value from then on, and only a field never set is left out.
- Field 6 says which nodes one delete flagged, so that a restore after a
  succession, or from a checkpoint, brings back what that delete took and
  nothing more. The nodes one delete flagged share a **delete number**,
  and no other node has it. A node is deleted if its number is not 0 and
  field 8 is false. A node that a delete conflict kept has field 8 true
  and the number of the delete that yielded there, the last in log order
  where several did, so that a restore of
  it brings back what that delete took beneath it; one flagged only by a
  `delete` written beside has 0. Concurrent deletes of one node, being
  one, have one number. Numbers count from 1, in the order the
  list first reaches a node of each delete: the delete of the first node
  in the list with a number is 1, the next delete met is 2, and so on.
- Field 7 is the id of the entry whose `create` or `move` set the current
  position.
- Field 10 is the node's place in the order the state's nodes were created
  in, counting from 0: log order, with the nodes of an initial state first,
  in the order that state ranks them.
- Field 11 is the time (entry field 6) of the entry that created the node,
  and is left out where that entry gave none.
- Field 12 is the node's place in the order the state's nodes arrived
  where they are, counting from 0. A node arrives with the `create` or
  `move` that set its current position, or with a `restore` of it that
  brought it back from deleted, whichever came last; nodes a `restore`
  brings back beneath the node it names keep their arrival. Arrivals are
  in log order, and within an entry the order of its ops; the arrivals of
  an initial state come before every arrival in the space's own entries,
  in the order that state's field 12 gives them. It is left out where it
  equals field 10, and a record that gives it equal to field 10 is
  malformed. A view names the nodes of one name in a folder by it
  ([profiles.md](profiles.md#mapping-to-a-disk-guidance)).
- Field 13 is true where the owner has
  [taken the node down](#what-the-owner-takes-down), and is left out
  otherwise. A node beneath one taken down has it only if it was taken down
  itself.
- A value or a position that a [successor](spaces.md#succession) carried
  keeps the entry id it had in the space it was written in, through any
  number of successions.

So a device that starts from a canonical state, whether a successor's
initial state or a checkpoint, can show its nodes in the order and with the
times they were made, and the nodes of one name in a folder in the order
they arrived. Membership and epochs are not part of it; they are
computed from control entries.

**Exact or refused.** A device refuses a canonical state that is not, byte
for byte, the canonical state of the state it describes: it reads the
state, writes that state's canonical state as above, and compares the two
([D155](../decisions.md#d155-a-canonical-state-is-exact-or-refused)).
Among what that refuses: a node record out of order, or two for one id; a
record for the root; fields out of key order, or values out of the order
above; field 6 left out, since it is always written, 0 included; field 8
left out, since it is always written; field 11, 12 or 13 written where it is
left out, or 13 written false; a reach node's record with any field but 1 and 5; delete numbers
not counted as above; a node whose parent is neither the root nor a node
the state records; a
[placeless](#deletion-yields-to-concurrent-work) node whose parent is not
the root; and a node that is its own ancestor.

The canonical state is also how a [successor space](spaces.md#succession)
starts.

### Light holders

The state is defined over the full history, and nothing in this
specification lets a holder drop entries and still claim to compute it.
A device short on storage MAY instead run as a **light holder**:

- It starts from a checkpoint written by a key of **its own identity**, or,
  for a reader, who writes no checkpoint, from one its own devices worked
  out and kept, never written in the space ([D175](../decisions.md#d175-six-space-readings)). It
  trusts its own devices; it trusts no one else's checkpoint.
- It keeps the sealed ids of the entries before the checkpoint, so that it
  reconciles the space's set like any holder, and omits their content when
  asked for them or pushing ([sync.md](sync.md#push)).
- It applies directly only entries whose causal past includes every entry of
  the checkpoint's frontier. It fetches the full history from a full holder
  and recomputes when any of these arrives
  ([D157](../decisions.md#d157-a-light-holder-fetches-the-history)):
  - an entry that does not descend from the whole frontier;
  - a `keep` op, or an entry that cites a head of its author's log older
    than the author's latest head it has seen, since either can witness
    entries before the checkpoint;
  - in any member's identity log: a removal, a guardian decision, or a
    change in whether the identity is contested;
  - a `succeed`: to [follow](spaces.md#following) it, the device needs the
    state at the cut.

Being light is a local choice that never changes a result. It depends on
someone keeping the full history: a space survives for a member only while
at least one **full holder** keeps it for them, one of their devices or a
storage host. The account space records which devices are
light ([profiles.md](profiles.md#account)), and software warns when a space
has no full holder.

To bound history itself, rather than one device's copy of it, a space is
[succeeded](spaces.md#succession).

## Cost

A device holding a space keeps its state materialized and applies new
entries incrementally. Recomputing from scratch is needed only when an entry
arrives that is earlier in log order than entries already applied, and then
only for the nodes it touches. Which entries are valid is kept up to date the
same way ([spaces.md](spaces.md#cost)).
