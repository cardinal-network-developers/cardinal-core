# Blobs

Status: draft. Normative.

A **blob** is a sequence of bytes, usually a file's content. A blob is
stored as encrypted chunks, each identified by the hash of its ciphertext.
A **reference** to a blob names it and holds the key to read it, so a
reference is both an address and a permission.

## Goals

- **Transfer only what changed.** Editing the middle of a large file moves a
  few chunks, not the whole file, the way rsync does, without rsync's two
  round trips.
- **Deduplicate within a space.** The same content stored twice in a space
  is stored once.
- **Let blind hosts verify.** A host can check any chunk against its id
  without holding any key.
- **Read from anywhere in a file.** Seeking a video or opening one page of a
  document fetches only the chunks needed.

## Chunking

Chunk boundaries depend on content, so an insertion moves only nearby
boundaries.

Gear table: for each byte value `i` from 0 to 255 inclusive, `gear[i]` is the first 8 bytes,
little-endian, of `BLAKE3("cardinal 2 gear" || byte(i))`.

Parameters: `min = 16 KiB`, `avg = 64 KiB`, `max = 256 KiB`.
`mask_hard` has the top 18 bits of a 64-bit word set; `mask_easy` has the
top 14 bits set.

To find the end of the chunk starting at position `s`:

```
h = 0
for p from s while p < len:
    h = (h << 1) + gear[byte[p]]          # mod 2^64
    n = p - s + 1
    if n < min: continue
    if n == max: return p + 1
    mask = (n < avg) ? mask_hard : mask_easy
    if h & mask == 0: return p + 1
return len
```

This is FastCDC's normalized chunking, fixed to one set of parameters so all
implementations produce the same chunks.

Content smaller than 1 KiB SHOULD be stored inline in the space entry instead
of as a blob. Empty content, where it is a blob, is one empty chunk, whose
ciphertext is the 16-byte tag alone, with `size = 0` and `levels = 0`.

## Encryption

Each space epoch has a **convergence secret**,
`derive("convergence", epoch key)`.

For a chunk with plaintext `m`:

```
k  = BLAKE3.keyed_hash(convergence secret, m)        # 32 bytes
c  = ChaCha20-Poly1305(k, nonce = 0, aad = "", m)
id = BLAKE3(c)
```

The key depends on the content, so identical chunks in the same epoch encrypt
identically and deduplicate. The zero nonce is safe because a key is reused
only for identical plaintext, which yields identical ciphertext. Only members
holding the epoch can compute these keys, so outsiders cannot test whether a
space contains a known file.

After an epoch rotates, a writer re-encoding an edited file SHOULD reuse the
existing reference of any chunk whose plaintext is unchanged, rather than
re-encrypting it under the new epoch. Old references remain readable by every
current member, so only changed chunks are new. The same holds across a
[succession](spaces.md#what-comes-across): the successor's initial state
carries the old space's references as they are, the old space's chunks are
the successor's, and nothing is encrypted or sent again.

## Index

A blob with more than one chunk has an **index**, the record:

| Key | Field | Type |
|---|---|---|
| 0 | kind = 5 | uint |
| 1 | level | uint: 0 if entries name chunks, otherwise one more than the level of the indexes they name |
| 2 | entries | list of `{1: id, 2: key, 3: plaintext length}` |

In an entry that names an index, the plaintext length is the number of blob
bytes beneath it. A reader rejects a tree whose lengths do not add up, from
the chunks to the reference's size, or whose levels do not fall by one from
an index to the indexes it names.

An index's plaintext is its canonical encoding, keyed and identified as a
chunk's is, under the writer's current epoch, even where its entries name
chunks of an older one. An index holds 1 to 3,000 entries. A level with more
than 3,000 is split into consecutive indexes of exactly 3,000 entries each,
except the last, which holds the rest, and those are named by an index one
level up, split the same way. So
the same file always produces the same indexes and the same reference.

The split is a writer's rule, not a reader's. A reader takes any tree
within the bounds whose lengths add up and whose levels fall by one: an
index of 1 to 3,000 entries, at most 8 levels, and nothing over the
[size bound](#fetching). A tree another writer split otherwise reads the
same file, and costs only deduplication
([D160](../decisions.md#d160-a-blob-reader-takes-any-tree-that-adds-up)). At
an average chunk of 64 KiB, one level covers about 190 MiB and two levels
about 550 GiB.

## References

A **blob reference** is the record:

| Key | Field | Type |
|---|---|---|
| 1 | id | bytes(32): id of the chunk, if the blob is one chunk; otherwise of the top index |
| 2 | key | bytes(32) |
| 3 | size | uint: total plaintext length |
| 4 | levels | uint: 0 for a single chunk; otherwise top index level + 1 |

A reference with more than 8 levels is malformed. The top index's level
is `levels - 1`, and a reference with `levels = 0` names one chunk of
exactly `size` bytes; a reader refuses any other ([D176](../decisions.md#d176-eight-base-and-blob-details)).

References live inside space entries, so they are encrypted with the space.
A reference can also be handed to someone outside the space, which lets them
read that blob and nothing else. "Send this file to Ben" can be exactly that.

## Fetching

Chunks and indexes are fetched by id from any holder, through the
[link](link.md) `blob` service ([sync.md](sync.md#blob-transfer)). A fetcher
MUST verify that `BLAKE3(ciphertext) == id` before using or storing a chunk.
Verification needs no key, so a chunk may come from anywhere. A chunk's or
an index's ciphertext is at most 256 KiB + 16 bytes, which the largest
chunk and the largest index of 3,000 entries both fit; a fetcher refuses a
larger one, unread and unstored
([D159](../decisions.md#d159-three-byte-level-rules)).

Which device to ask, and in what order, is each fetcher's own choice. A
device fetching in the background SHOULD order its requests differently
from other devices, for example by a hash keyed with its own device key's
fingerprint.
Devices fetching the same content then get different parts first and can
serve each other, so a device on a slow link sends each part about once
rather than once per fetcher. Reads a person is waiting for go in order and
first.

## Storing

A device stores a chunk under its id only once all of it is on its disk: it
writes the ciphertext under another name, flushes it to stable storage, and
then renames it into place. Before using a chunk it already holds in place of
storing one again, as when the same content is written twice, it checks that
the stored chunk is whole, and replaces one that is not; and whenever it reads
a chunk it holds, it checks it against its id, and fetches again one that
fails. A crash or power cut can therefore leave a chunk missing, to be fetched
again, but never one that is used while wrong. A device answers for a chunk to
others only once it is flushed, since an answer may be counted as a copy
([Dropping a chunk](#dropping-a-chunk)).

## Retention

A device decides locally which chunks to keep. Typical policies, set per
space in the account space ([profiles.md](profiles.md#account)):

- **full**: keep every chunk referenced by current state;
- **on demand**: keep what was opened recently, up to a size budget, and
  [take up copies](#taking-up-copies) with the room there is;
- **history**: also keep chunks referenced only by older versions;
- **history for N days**: as history, but drop each chunk referenced only
  by older versions and deleted nodes N days after this device first saw
  it become so. The days count from the device's own witness, never from
  a time an entry gives, and by its clock as a
  [deletion's](spaces.md#deleting-a-space) do.

A device's person may also have it drop those chunks at once. Neither
needs the check below: nothing current refers to them. What one member
drops leaves every other member's copies as they were.

**What history costs.** A device can sort every chunk it holds for a
space into **live**, referenced by current state (a chunk a deleted file
shares with a live one is live), and **history only**, referenced only by
older versions and deleted nodes, and count the space's log beside them.
The figures are exact for what this device holds, and are the space's
only on a device that keeps its history in full.

Current state references every [blob reference](#references) that a field
holds, in a node of whatever kind that is neither deleted nor
[taken down](state.md#what-the-owner-takes-down), and not beneath one
that is. A reference is known by its shape: a record whose fields 1 to 4
are a reference's, whatever else it holds. One is looked for at any depth
inside a field's value, and in every value of a field in conflict. So a
device does not need to know a kind to keep what it holds, and a full
holder fetches and keeps the content of kinds it does not know.

**What waits is live too**
([D340](../decisions.md#d340-what-waits-for-a-review-is-live)). Current
state references nothing in an entry that does not count, yet some come to
count later. Live as well, with their authors' own pieces among them, is
every reference anywhere in:

- an entry [set aside](spaces.md#authors) because its key was removed,
  until its author's
  [review](spaces.md#after-a-loss-the-person-reviews-each-space) of that
  key's work in the space is done;
- an entry past the cut of an author who is contested, until a recovery
  settles it. What a frozen author wrote past the cut never counts again,
  and does not wait;
- an entry that descends from one of these and is not applied, such as a
  file somebody put in a folder that waits.

What a review leaves out is live no longer, and goes as an older version
does. This is what a device does with its own room. Nobody can stop another
person's device from dropping what waits, and nobody can tell from outside
that it did: they are asked to keep it, and software never tells a person
that they will.

### Whose copy it is

A **piece** is a chunk or an index: what is fetched by id.

A person's **own pieces** are those a live value refers to that they wrote,
and every live piece of a space they chose to
[keep everything in](#how-many-copies). Who wrote a value is the author of
the entry that set it, or, for one a succession carried over from an entry
the device does not hold, the creator of its node
([state.md](state.md#canonical-state)). **You keep what you write,
one way or another**: nobody else owes it to you.

A **holder** of a piece is whatever produces it when asked. Nothing here
asks how it does so: a phone, a disk array and a company's storage system
are one holder each. A **keeper**, for a person, is a holder that means to
go on holding the piece: one of their own devices that wrote it, took it up
as a copy, was told by its person to keep it, or keeps the space in full; or a host that
[stores for them](hosts.md#storage). A device that fetched a piece only to
open it is a **viewer**.

### How many copies

The person says how many keepers their own pieces should have. Three
values in the [account space](profiles.md#account) say it:

| Where | Value |
|---|---|
| setting `copies` | uint, at least 1: how many keepers, called **N** here |
| setting `copies away` | uint: how many of those should be other people's devices, called **M** |
| a space node's field 8, `copies` | uint, at least 1: keep every live piece of this space, whoever wrote it, with this many keepers |

A value of any other shape is malformed and counts as not written. Of
values in conflict the largest counts. Where one is not written the
software chooses, and says what it chose: this specification sets no
number ([D329](../decisions.md#d329-copies-are-a-target-and-what-you-view-is-yours-to-drop)).

**They are targets, not gates.** Nothing waits for them. What a person
writes has one copy to begin with, and with one device it stays at one
until there is somewhere else. Software does not lower a target to fit
what there is, since it would then say that all is well while there is one
copy. It says what is short, and what a target costs in room
([experience.md](../experience.md#how-sound-my-setup-is)).

### Dropping a chunk

**What is no longer live** goes by the device's policy, with no check.

**A person's own piece** is dropped, by a device of theirs that wants the
room, in three steps, so that no two devices each drop the last copy
counting on the other:

1. **Lock.** It stops answering for the piece, replying that it is not held
   ([sync.md](sync.md#blob-transfer)), so that no one checking for copies
   counts this one.
2. **Check.** It asks other keepers to
   [prove](sync.md#asking-without-moving) that they hold the piece.
3. **Delete.** It deletes its copy only if enough of them did. Otherwise it
   unlocks the piece and keeps it.

Enough is N others. For a device that is only a viewer, enough is one
keeper, since there are then as many keepers as before. A keeper that finds
too little to drop so, and still lacks room, goes below N, and says so to
its person; one other keeper has still to prove the piece. Where no other
keeper can be had, the last resort in a shared space is its other members,
asked as for [what a person viewed](#what-a-person-viewed): they promised
nothing, and the person is told that only others hold it now. So a member
too small to keep their own still takes part, at their own risk.

Short of its person saying so, a device MUST NOT delete one of their own
pieces unless another holder has just proved it after the lock.

It works down from the pieces used least recently, a few at a time, past
those it must keep, until it is within its budget. A device over its budget
that can drop nothing more keeps what it holds, and tells the person which
files it could not make room by removing, because this device holds the only
copy, or because no other holder can be reached now. So a file written on a
phone while it is offline stays on the phone until something else has it.

**Why the lock is enough.** Take the last device to lock a piece and then
delete it. The keepers that proved it had not locked it by then, and none
has locked and deleted it since, or that one would be the last. So they
still hold it, in whatever order things happened. It is essential that a
viewer never counts as a keeper here, since a viewer drops on the word of
one.

### Taking up copies

A device whose policy is not *full* takes up copies of its person's own
pieces while it [helps others](hosts.md#devices-that-help) and has room to
spare. It goes through them in an order of its own, asks the person's other
devices which they [hold](sync.md#asking-without-moving), counts the hosts
that store for the person by [their lists](hosts.md#storage), and where
there are fewer than N keepers fetches the piece and becomes one. It asks
again just before each batch, since another device may have got there
first. A copy too many does no harm. To know a file's pieces it needs the
file's indexes, which it fetches as it does any piece.

That spreads what is new, fills a new device, and repairs after a disk
dies, with no record of which device keeps what. So a person whose devices
are each smaller than their data still has all of it, as many times over as
there is room for.

Taking up and dropping below N must not chase each other. A device takes up
only into room well beyond what it keeps free for new things, and goes
below N only when that is used up. It keeps some room apart for what its
person opens, which copies never take.

### What a person viewed

This section is guidance, not a requirement.

A device holds what its person opened for as long as it has the room. That
serves them first, since it opens at once next time and with no network,
and it serves the space, since others can fetch it from there. **It is not
a duty.** Nobody has to keep what they did not write.

When the room is needed, what was viewed goes before the person's own
pieces. For each piece a device locks it as above, asks some of the space's
other members it is in touch with, in random order, to prove it, and
deletes it once enough have. Keepers and viewers both count. How many it
asks at most, and how many must prove it, are the software's: 20 and 2 are
reasonable. If too few prove it, the device tries other pieces first, and
then settles for one. If nobody proves it and the room is still needed,
software says so before it deletes: "This may be the last copy of Carl's
video. Remove it?"

A poor sample is safe, however large the space: a device that does not find
enough holders keeps the piece, which costs room and not a copy. So a
fraction of a space's members holds what its members found worth opening,
and it shrinks as they need the room.

**When someone leaves**, what they wrote lasts for as long as somebody
holds it, and what nobody opened goes with them. Before its person removes
someone, software SHOULD say what would be lost: "31 of Carl's photos are
only on his devices. Keep them?"

### Counting copies

This section is guidance, not a requirement. It describes what a device
can learn about other holders through the ordinary protocol; how far to
look is each device's choice.

The account space records which devices are meant to hold full copies of
each space, a host that stores for the person lists what it holds, and an
own device says what it holds when asked. That is intent, not evidence. A
device counting copies, to tell a person how many exist and to
warn when the answer is one, can:

1. **Trust the word**: count every keeper that is meant to hold a piece, or
   says it does.
2. **Spot-check**: request a few chunks chosen at random from those a
   holder should keep, through the ordinary `blob` service, and verify the
   answers by hash. The checker needs only their ids, from state or from the
   holder's own list. A check is an ordinary request, so a holder cannot
   tell it from a fetch and keep only what is checked. A checker that holds
   the chunk can have it [proved](sync.md#asking-without-moving) instead,
   which moves nothing. A holder fails only by not producing a
   chunk it should keep, or producing a wrong one; it counts again once
   it passes. A chunk produced counts for its holder whatever its age; a
   chunk not held counts against it only once the checker has had it, or
   the blob it belongs to, for a while, since a holder still copying is
   not failing. A check whose only
   missing pieces are younger than that neither passes nor fails. And a holder that has never yet passed is still
   copying, which is worth saying apart from one that passed and now
   misses pieces. Silence or slowness is never a failure: a holder that
   does not answer, or answers slowly, may be busy, over its
   [limits](sync.md#blob-transfer), or on a poor link. It has not
   confirmed the chunk, so no device drops a chunk on its word, but it has
   not lost the chunk either, and is asked again later. Only a reply that
   says not held counts against it. A holder that passed a check lately
   still counts in what the person is shown when a later check goes unanswered, as it does while its device
   is offline and nothing asks it. That count is for the person only:
   [dropping a chunk](#dropping-a-chunk) always needs a holder to prove
   it afresh, after the lock. For taking up copies, silence ages: a keeper
   unheard from for long enough, which is the software's to set, stops
   counting, and others take up what it kept. If it comes back there is a
   copy too many.
3. **Look for anomalies**, such as chunks a holder agreed to keep coming
   back far slower than its round trip or its own data, which suggests it
   fetches them from elsewhere to answer. This pays off only once holders
   cannot be trusted.

Sixty chunks picked at random, about 4 MB, find a loss of one in twenty 95
times in 100. A smaller loss takes longer to find, so a keeper also reads
through its own disk over time, and stops answering for what no longer
matches its id.

**A failed check is not a punishment.** The chunks that are missing stop
counting, others take them up, and the person is told plainly: "Ben's
computer no longer has some of your photos. Making another copy." It
changes only what the person's own devices count: nobody is cut off by it,
and nobody else is told.

Requesting chunks is never a failure: every device fetches, a check looks
like a fetch, and a holder rebuilding after a failed disk simply fails
checks while chunks are missing and passes once it has them again.
Nothing is declared.

Spot checks catch the common failures: dead disks, silent corruption,
lapsed grants, wrong settings. They trust whatever answer comes back, so a
holder that relays chunks from a third party, or two holders sharing one
disk, pass. Deceit by a holder is a matter between people: software shows
what it saw, and the person decides whom to trust. Reports say what was
seen ("2 copies, both checked today"), never that data is safe.
