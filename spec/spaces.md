# Spaces

Status: draft. Normative.

A **space** is the one way data is shared. It is a set of encrypted entries
that form a causal graph, with a list of member identities, their roles, and
a series of encryption keys called epochs. Files, conversations, contact
lists, settings, and public pages are all spaces. They differ only in their
**profile**, which defines what operations they contain
([profiles.md](profiles.md)).

**A space only grows.** Entries are added, members are added, and roles are
given. Nothing in a space takes any of these away: no member is removed and
no role is lowered. Whatever takes something away is done by
[succeeding](#succession) the space with a new one, whose first entry says
who is in it and where it starts. So what an entry means is settled by the
entries before it, and no rule has to judge what was written at the same
time as a removal.

**A space is held whole.** Whether an entry is valid depends on everything
before it, so each member who wants a space to last needs a device, or a
storage host, that holds every entry of it
([state.md](state.md#light-holders)). Only content is fetched as it is
wanted. The space is therefore the unit a person follows, ignores, or is let
into. Something too large for one device to follow, such as a large
community or a publisher's catalogue, is many spaces: one for each part a
person might want without the rest, each with its own members and its own
[profile](profiles.md). How they are listed and found is for the profile to
say.

## Entries and sealed entries

A **space entry** is the body of a [signed object](encoding.md#signed-objects)
with exactly one signature, by a device or admin key of the author.

| Key | Field | Type | Notes |
|---|---|---|---|
| 0 | kind = 4 | uint | |
| 1 | space | bytes(32) | space id; absent in genesis |
| 2 | parents | list of bytes(32) | entry ids; absent in genesis, otherwise non-empty |
| 3 | author | bytes(32) | identity id |
| 4 | author log head | bytes(32) | id of an entry in the author's identity log at the time of writing |
| 5 | ops | list of op records | applied atomically, in list order |
| 6 | time | uint | author's clock in milliseconds; display only |
| 7 | epoch | bytes(16) | id of the epoch this entry is encrypted under |
| 8 | wraps hash | bytes(32) | `BLAKE3` of the wraps list (sealed-entry field 4) as it is carried, byte for byte, when the sealed entry has one |
| 9 | | | reserved |

- The **entry id** is the id of the signed object. Parents, node ids, and
  deduplication all use entry ids. The id covers the signing key
  ([encoding.md](encoding.md#signed-objects)), so an entry has one signer:
  the same body signed by another key is another entry, judged on its own.
- The **space id** is the entry id of the genesis entry. An entry with
  neither field 1 nor field 2 is a genesis, of the space its own id names.
  An entry with one of the two and not the other is malformed, and a device
  rejects it. So a space has one genesis.
- An entry is **atomic**: all of its ops apply or none do. Applications put
  changes that must not be seen half-done, such as a folder rename with its
  contents, or a git commit's objects, in one entry. That includes a new
  node and what goes under it: an op puts a node under one made earlier in
  the same entry by its [index](state.md#a-node-made-in-the-same-entry).
- Ancestor, concurrent, and log order are defined as in
  [identity.md](identity.md#entries), over entry ids.
- The **parents** of a new entry SHOULD be the heads of what its writer
  holds to be valid: each valid entry it holds that no other valid entry it
  holds descends from. Software MUST NOT name as a parent an entry it holds
  to be invalid, except in a `keep` where nothing is valid
  ([Authors](#authors)). An entry so claims to have seen everything its
  device holds, including what the device has not yet shown its person.
  So a `set` or `delete` the person makes where their device holds a
  change they were not shown is written
  [beside](state.md#fields-are-multi-value-registers), never with older
  parents, and the two stand in conflict.

A **sealed entry** is what is stored and transferred:

| Key | Field | Type | Notes |
|---|---|---|---|
| 0 | kind = 3 | uint | |
| 1 | epoch | bytes(16) | must equal the inner entry's field 7 |
| 2 | nonce | bytes(24) | first 24 bytes of `BLAKE3.keyed_hash(entry key, plaintext)`, the plaintext being the encoded signed object |
| 3 | ciphertext | bytes | XChaCha20-Poly1305 of the encoded signed object |
| 4 | wraps | list of sealed records | present only when this entry distributes an epoch key |
| 5 | open key | bytes(32) | the epoch key in the clear: on every entry of a [public space](#public-spaces), and on no other |

- The **sealed id**, `BLAKE3` of the sealed entry's encoding, identifies the
  stored object. Sync between holders uses sealed ids
  ([sync.md](sync.md)); members use entry ids for everything else.
- The AEAD key is `derive("entry key", epoch key)`. The associated data is
  the encoding of the record of fields 0, 1, and 2.
- The **epoch id** is the first 16 bytes of `derive("epoch id", epoch key)`.
- A sealed entry MUST NOT exceed 256 KiB. Bulk content belongs in
  [blobs](blobs.md).
- A sealed entry holds only the fields of this table. Nothing would bind
  another, so any holder MUST reject a sealed entry that has one. Any
  holder MUST also reject a field 5 that is not the key of the epoch field
  1 names.
- A member MUST reject a sealed entry whose nonce is not the one derived
  from what it opens to; whose signature does not verify; whose inner field
  7 differs from its sealed field 1; that has a field 4 and no inner field
  8, or the reverse, or whose inner field 8 differs from the hash of its
  field 4; or that has a field 5 where the space is not
  [public](#public-spaces), or none where it is. A field 4
  that lists no wraps is still a field 4. The hash is taken over the list
  as it came, so a wrap that someone has added a key to fails it.

So a signed entry has exactly one sealed form that a member takes for it,
and no two plaintexts are ever sealed under one nonce. A member who
re-seals someone else's entry produces the same bytes, not a new object to
store and sync. No holder can make a second form of it by adding to it, and
no member can alter the wraps it carried or the signature it bears.

Only an entry's author can sign it again
([encoding.md](encoding.md#signed-objects)), and each signing gives the one
entry another sealed form. A device keeps each sealed form it is given, as
a host that cannot open them does, so that their sets
[reconcile](sync.md); it judges and applies the entry once.

What only a member can reject, a member keeps in the same way. A host
cannot make a member's checks, so it holds the thing and goes on offering
it, and a member that dropped it would be sent it again at every reconcile.
To the member it is no entry: it is never shown, applied or built on.

A host sees how many sealed entries it holds, their sizes, when epochs
change, and how many wraps an entry carries. It does not see members,
authors, structure, or content.

## Authors

**Validity and state are pure functions of the set of entries**, together
with the identity logs of the space's members. Every member that holds the
same entries and logs computes the same members, epochs, and state,
whatever order things arrived in and whatever its clock says. The normative
rules are the `space` program in [model/rules.md](../model/rules.md), which
is [stratified](identity.md#evaluating-a-log) like the identity rules.

The first layer decides whether an entry's signature **counts as its
author's**. It depends only on the author's identity log, never on who is a
member, so it cannot loop through members:

- the signing key must be a device or admin key of the author, in effect at
  the cited head of the author's identity log, as
  [evaluated](identity.md#evaluating-a-log) from everything the verifier
  holds: the whole of that log, and of the guardians' logs its evaluation
  reads. A key whose adding entry is invalid was never added. Where the
  verifier cannot judge part of a log
  ([evolution.md](evolution.md#what-a-device-does-with-a-critical-extension-it-does-not-know)),
  it uses the result it is left with;
- if the key has since been removed, the entry must be **witnessed**.

A key may have been sold, broken, or stolen; the space cannot tell which,
and a sold laptop whose key was never wiped could otherwise write as its old
owner forever, citing an old log head. An entry by key `K` is witnessed if
it is an ancestor of, or is listed by, an entry of the same author whose
signature counts and that:

- is signed by another key, and cites a head that does not contain the
  removal of `K`; or
- contains a `keep` op for `K` that lists it or one of its descendants.

Before a key is removed, an entry of it is **not yet witnessed** if it
would not be witnessed were the key removed now: no entry of the same
author under another key, whose signature counts, descends from it, and no
`keep` in such an entry covers it. A `keep` for the key that signs the
entry it is in keeps nothing, even where that entry is itself witnessed: no
device vouches for its own past, so a phone cannot keep its own `succeed`
by writing a `keep` that the laptop then builds on unknowingly.

A device's entries are thus kept if its own identity built on them while it
still trusted the device, or if the person chose to keep them afterwards.
The person's other devices are the only witnesses whose word counts. Other
members building on an entry does not save it. A witness or a `keep` counts
by its own signature alone, whatever else is true of the entry that carries
it, so a person can keep their old work in a space that has since
[closed](#ending-a-space), or after a recovery that kept none of their keys.
Where nothing in a space is valid, as after such a recovery, an entry of
`keep` ops takes as parents the heads it holds, all set aside, and is
encrypted under an epoch of theirs.

**What ends or begins a space is kept, never witnessed.** A `succeed`, and
the genesis of a successor, are not witnessed by being built on. If the key
that signed one is removed, it counts only if a `keep` lists it. Building on
an entry is something a device does without its person; whether a space
moved is something a person has to have meant
([below](#a-succession-by-a-device-that-is-later-removed)).

**Witnessing is ordinary.** Every write by one of a person's devices
witnesses everything of theirs it has seen. That includes, unavoidably,
anything a thief wrote with a stolen device before the person noticed: until
then the person's own devices trusted it. Software therefore treats removals
in two ways, which differ only in what the software does, not in the
protocol:

- **Retired** (sold, replaced, broken): before writing the removal, software
  syncs each space it holds with whatever holders it can reach, and appends
  an empty entry, with the valid heads as parents, in each space where the
  device wrote something not yet witnessed, and a `keep` for each succession
  it made that nothing keeps yet. Nothing honest is lost.
- **Lost or stolen**: software witnesses nothing. It shows the person the
  device's unwitnessed entries in each space, and writes a `keep` op for
  those the person recognizes, up to the point they choose.

Entries a thief wrote after that point are not ancestors of what is kept, so
they stay invalid. A succession the device wrote is kept or dropped as one
thing ([below](#a-succession-by-a-device-that-is-later-removed)).

An entry whose signature does not count is set aside, not dropped: the
device keeps it as it keeps any sealed entry, does not show it or apply it,
and judges it again when a witness or a `keep` arrives. A `keep` can arrive
before an entry it lists, and then takes effect when that entry does.
Software MUST show the person when entries are discarded for these reasons.
Validity converges as identity logs spread. Members MAY hold an entry back
until they have the author's log.

Whether an author is [frozen](identity.md#frozen-identities) plays no part
here ([A member who can no longer be trusted](#a-member-who-can-no-longer-be-trusted)).

## Members and roles

A space's members are the identities its valid entries have added, each with
the roles it was given.

| Role | Value | May |
|---|---|---|
| reader | 0 | read; set its own [reach node](profiles.md#reach); write `keep` and `leave` |
| writer | 1 | also write application ops, and `rotate` |
| admin | 2 | also add readers, writers, and admins |
| owner | 3 | also change policy and protocol, and [succeed](#succession) the space |

- **What a role may write is read from the entry alone**, so that whether
  an entry is valid never waits for [state](state.md). A `set` on the
  author's own reach node, whose id follows from the author's, is the one
  op numbered 32 or above that a reader may write. Every other such op is
  an application op, a writer's, whether or not the profile defines it:
  what it does, if anything, is for state to say. A control op that
  [the table below](#control-operations) does not define, or marks as not
  used, is allowed to no role, and an op an extension names is judged as
  [evolution.md](evolution.md#critical-and-ignorable) says.
- **The genesis names the first members**, with `add_member` like any other
  entry, and names its own author among them.
- **One owner, or none.** Only a genesis names an owner, only one, and only
  its own author. The space is that identity's from then on: no entry gives
  the owner's role to anyone else. A genesis may instead name no owner. Then
  it names no admin either, so nobody can add to it: its members are fixed,
  and together they decide what an owner would decide alone
  ([Succession](#succession)). A [relationship](profiles.md#relationship)
  is such a space.
- **Roles are only given.** An identity holds every role that valid entries
  have given it, and may do what the highest of them allows. Adding someone
  who is already a member gives them one more role and takes nothing from
  them.
- **Nobody is removed, and no role is lowered.** To drop a member, or to
  lower one, the owner [succeeds](#succession) the space with one whose
  genesis says so.
- **Leaving** is `leave`: a member's own statement that it has stopped. It
  changes nothing about what is valid. The entry that carries it also sets
  its author's [reach node](profiles.md#reach) to an empty list, so that
  the space stops naming their hosts to whoever is in it or comes to it
  later. That does not unsay them: what the node held before is in the
  history. A `leave` whose entry does not do this is a `leave` all the
  same. If the node names hosts again afterwards, as it does when another
  of the person's devices set it at the same moment, a device of theirs
  that still holds the space empties it again: that is the one thing a
  member who has left still writes. The member's software then stops
  showing the space and writing in it, revokes the tokens it gave out for
  it, and keeps or deletes what it holds of it as its person chooses; one
  that deletes it gives up adding itself back as below. The
  others' software shows that the member left, stops sending to it, and
  leaves it out when the space's keys next change
  ([When to rotate](#when-to-rotate)). A member has left while it has a
  valid `leave` that no valid `add_member` of it descends from. One who is
  added again has no longer left, and is wrapped for from that entry on;
  whether it takes part again is its own to [accept](#holding-a-space), as
  with the first offer. A leave takes no role away, so a member who left
  and may add, an owner or admin, may add itself again, and so comes back
  ([D89](../decisions.md)). For that, the others' devices still take what
  a member who left sends them of the space, judging it as anyone's, and
  give it nothing back. `leave` asks the others to stop sharing. It cannot
  make them, and it proves nothing about what the member kept; an owner who
  needs either succeeds the space.

**Why one owner.** A succession has to be followed without asking, or every
removal would stop to ask every member. With two owners, whose successor to
follow would need a rule, and any rule could be won by one of them, or by a
thief holding one of their devices, with nobody above them to settle it.
With one owner, every conflict over a space is between that person's own
devices, and their identity log already says which of those count. Above the
owner stands their identity: a stolen owner device is removed in the owner's
identity log, and a compromised identity is recovered by its guardians, or
frozen.

## Control operations

Op numbers 1–31 are control operations, defined here. Op numbers 32 and above
are defined by the space's profile ([state.md](state.md) defines the shared
ones).

**An op is what its table says only if it is written as the table says.**
Every field the table gives an op has the type the table gives it, a field
marked display only included; a field the op must have is there. An op
must have: `start` its profile; `add_member` the identity and the role;
`set_policy` the policy; `set_protocol` the protocol record; `keep` the
key; `succeed` the successor; `create` the kind and the parent; `set` the
node and the field key; `move` the node and the new parent; `delete` and
`restore` the node. Anything else may be absent: an absent name is the
empty name, an absent boolean is false, and an absent list is empty. An op that
is not so is an op nobody defined. Numbered below 32, it is allowed to no
role, so its entry is invalid. Numbered 32 or above, it is an application
op, a writer's, that [violates the profile](state.md#operations). Keys the
table does not list are [unknown fields](encoding.md#unknown-fields) and
change nothing. The one exception is a field that holds a node id, where
anything that is not one names no node and the op is still that op
([state.md](state.md#a-node-made-in-the-same-entry)). An entry is malformed,
and rejected, if a parent is listed twice or an item of its op list is not a
record.

| Op | Name | Fields |
|---|---|---|
| 1 | `start` | 1: profile (uint or bytes(32)); 2: policy; 3: id of the space this one [succeeds](#succession), if any; 4: initial state: [blob reference](blobs.md#references) to a [canonical state](state.md#canonical-state); 5: [protocol record](evolution.md#declaring-what-you-speak); 6: the [cut](#the-successor): list of entry ids of the space this one succeeds; 7: old keys: list of `{1: epoch id, 2: key}`, the current epochs of the space this one succeeds, only if history is shared; 8: judged with: list of `{1: identity id, 2: list of entry ids}`, the identity logs the [state at the cut](#the-successor) was judged with; 9: fresh start (bool). Genesis only, and exactly one. |
| 2 | `add_member` | 1: identity id; 2: role; 3: agent of: the identity this member acts for ([apps.md](apps.md#agents-normative-where-marked)), display only. |
| 3 | | not used |
| 4 | `leave` | none |
| 5 | `rotate` | 1: list of `{1: epoch id, 2: key}`: the keys of every epoch this one supersedes, only if history is shared |
| 6 | `set_policy` | 1: policy. The owner only. |
| 7 | `keep` | 1: a signing key of the author, removed or about to be, other than the one that signs the entry (one for that key keeps nothing); 2: list of entry ids by that key ([Authors](#authors)) |
| 8 | `succeed` | 1: id of the successor space ([Succession](#succession)); 2: left out: the identity ids of members the successor does not name, display only; 3: the successor's [public address](contact.md#following), when the space is public. The owner only; in a space with no owner, any member. Never in a genesis. |
| 9 | `set_protocol` | 1: [protocol record](evolution.md#declaring-what-you-speak). The owner only. |

**Policy** is a record:

| Key | Field | Default |
|---|---|---|
| 1 | history shared with new members | 1 (yes) |
| 2 | public: epoch keys are published in field 5 | 0 |
| 3 | rotate after this many entries in one epoch | 10000 |

A space with no owner keeps the policy and protocol its genesis gave it.

**Public is the genesis's to say, for good.** Field 2 is read from the
`start` of the genesis and from nothing else. A `set_policy` does not
change it, in the genesis or after, whatever it carries there. So whether
an entry must show its key never depends on which entries have arrived or
which are valid, and nobody's writing is published by an entry written
after they joined. To make a private space public, or a public one private,
the owner [succeeds](#succession) it.

## Which entries are valid

The genesis is valid if its signature counts as its author's, it is formed
as [above](#members-and-roles), and it holds, besides its `start` and its
`add_member` ops, no op that the highest role it gives its author may not
perform.
Any other entry is valid if:

- its signature counts as its author's ([Authors](#authors));
- a valid entry in its causal past gave its author a role that may perform
  every op in it; and
- the space had not [ended](#ending-a-space) in its causal past.

All three are settled by the entry's own causal past and the identity logs
of the authors in it. Nothing written beside an entry, or after it, changes
what its author could do.

- **Backdating gains nothing.** A key that is still in effect can write with
  old parents at any time. With no removal for an entry to be concurrent
  with, such an entry means what a new one would. After a space has ended,
  an entry written into it with old parents is valid there and reaches no
  one ([What a member left out keeps](#what-a-member-left-out-keeps)). The
  one exception is the owner's own: a `succeed` written with old parents
  names a rival successor ([Ending a space](#ending-a-space)).
- **Only a signature changes an entry later.** When an identity log changes
  which keys count, or an entry is witnessed or kept, the entries those keys
  signed start or stop counting, and so does whatever rested on them: the
  members they added, what those members wrote, and the end a `succeed` put
  to the space. Nothing else reaches an entry from outside its own causal
  past.
- **Adding is not undone by rule.** Members added by a device that is later
  removed stay, if the entry that added them was witnessed. Software MUST
  show them to the person when it writes the removal, and the owner drops
  the ones that should not be there by succeeding the space.

### Cost

The rules define a result, not a method. Because an entry is settled by its
own causal past, a device can judge it once, when it arrives, and judge it
again only when a signature it rests on starts or stops counting. A message
then costs the same at the twenty-thousandth entry as at the twentieth.
[implementing.md](../implementing.md#judging-an-entry-once) has one way to
do it, and [model/rules.md](../model/rules.md) is the reference an
implementation is tested against.

## Succession

A space ends by being **succeeded** by a new one. Succession is the one way
anything is taken away: a member, a role, a member who can no longer be
trusted, or a history that has grown too long.

### Ending a space

The owner ends a space by writing `succeed`, naming the space that succeeds
it. A space with no owner ends when every member has written a `succeed`
naming the same successor.

- **Closed.** An entry that descends from the `succeed` that ended the
  space, or, where there is no owner, from every member's `succeed` naming
  that successor, is invalid: the space is closed. Software writes nothing
  more in a space once an entry with its valid heads as parents would be
  closed, except what witnesses or keeps its own person's work
  ([Authors](#authors)): an empty entry, or a `keep`. Those count without
  being valid there, and no epoch is started for them, whatever is
  [due](#when-to-rotate). Entries that do not descend from it were
  written by members who had not seen the end. They stay valid in the old
  space
  ([What the successor does not carry](#what-the-successor-does-not-carry)).
- **A `succeed` in a closed space names nothing.** It descends from the end,
  so it is invalid like any entry there.
- **One successor stands.** Two of an owner's devices can each write a
  `succeed` before hearing of the other's, each naming a successor of its
  own. Each closes what descends from it. Of the successors a space's valid
  entries have named this way, the one with the smallest id, compared as
  bytes, **stands**.
- **Not sent until the space is known to be open.** A device MUST reconcile
  a space with a peer before it sends anyone a `succeed` for it. If the
  space has ended meanwhile, it discards its own `succeed` and successor
  unsent, follows, and does again there what they were for. So a device that
  was away does not unseat what everyone has moved to.

A rival can still be named later, with old parents, by any key of the owner
that is in effect, and if its id is smaller it stands. That is a stolen
owner device, for as long as it has not been removed
([below](#a-succession-by-a-device-that-is-later-removed)). No rule tells
it from two devices that had not heard of each other.

### The successor

A successor is a space like any other. Its genesis says where it comes from:

- `start` field 3 names the old space;
- field 6 is the **cut**: entries of the old space. The successor starts
  from the old space's [state](state.md) at the cut, which field 4 holds as
  the initial state;
- field 8 pins the identity logs the cut was judged with: for each author of
  an entry in the cut's causal past, the heads of everything the writer held
  under that identity's [label](identity.md#distribution);
- field 9 marks a **fresh start**: nothing the successor does not carry is
  to follow it;
- its members, roles, policy and protocol are whatever its genesis says.

**The state at the cut** is the state of the cut's entries and everything in
their causal past, and of nothing else in the old space, judged with each
author's identity log as field 8 pins it: those entries, their causal past,
and nothing later. An author with no log pinned is judged with none, and
none of its entries count. It leaves out the
[reach node](profiles.md#reach) of every identity the successor's genesis
does not name: someone who is not there could never empty it. The state at
the cut is therefore fixed for good.
Every device that holds the old space computes the same one, whenever it
follows and whatever has happened to anyone's keys since.

Node ids carry over, so whatever named a node in the old space still names
it. In the successor, the genesis counts as descending from every entry
whose values it carries, so the first `set` of a carried field settles any
conflict carried with it. The successor's history starts at its genesis; the
old space's history stays in the old space.

Whoever writes a successor chooses the cut, as whoever removes a device
chooses what to keep of its work
([identity.md](identity.md#evaluating-a-log)). Ordinarily it is the heads of
everything valid that the writer holds.

### Following

A member's device **follows** a successor that stands, without asking its
person, when:

1. the successor's genesis was written by the old space's owner, and names
   that identity as its owner;
2. the genesis names the old space, and its cut is in the causal past of
   each valid `succeed` that names it;
3. its initial state is the old space's state at the cut, as the device
   computes it;
4. the genesis names this member; and
5. it is not [public](#public-spaces) where the old space was not.

Following is not a new acceptance ([Holding a space](#holding-a-space)): the
person accepted this owner's space, and this is that space going on. The
device holds the successor, writes there from then on, and
[posts again](#what-the-successor-does-not-carry) what it had written that
the successor does not carry. To everyone who follows, nothing has happened
except what the owner changed.

**The trail.** A `succeed`, each `keep` that lists it, and the sealed
genesis of the successor it names are kept by every device that holds
either space, for as long as it holds the later one, and are given with the
old space's set to any member of the old space. So a member who returns
after any number of successions can walk from the space it holds to the one
that stands. It checks each succession on the way against the space before
it, and writes only in the last.

Otherwise:

- **Left out.** A member the genesis does not name has been removed. The
  `succeed` says who was left out (field 2), and a member who can open no
  wrap of the successor's genesis has been left out whatever it says. Their
  software MUST tell them. They keep the old space as it was
  ([What a member left out keeps](#what-a-member-left-out-keeps)).
- **Handed on.** A successor with any other owner, or with none, is the
  owner handing the space on. Software does not follow it on its own. It
  shows it as an offer, "Ana handed Garden club to Ben", which the person
  accepts or declines like any offer of a space. The old space is closed
  either way.
- **Made public.** A successor that is public where the old space was not
  would publish whatever its members went on to write. Software does not
  follow it on its own. It shows it as an offer, "Ana made Garden club
  public", and writes nothing there until its person accepts. What the
  space held at the cut is published by the owner's act alone: an owner
  could always publish what they can read.
- **Not what it says.** A device follows nothing that fails 2 or 3. It
  tells its person that the space has ended, and that what was put in its
  place does not match it.
- **Cannot be checked.** The trail tells a device where a space is now. It
  cannot check 2 or 3 for a succession whose old space it cannot get in
  full. Then it does not follow on its own: it shows the space as it is now
  as an offer, and says that it could not be checked. A
  [light holder](state.md#light-holders) asks a full holder of its own
  identity for the state at the cut, as it does for a checkpoint.
- **A frozen owner.** A device does not follow, on its own, a succession
  written by an owner it knows to be [frozen](identity.md#frozen-identities):
  nobody can say whose hands that owner's keys are in. It shows it as it
  shows a space handed on. A device that had already followed stays where it
  is, and tells its person.
- **No owner.** Where the members end a space together, each agrees by
  hand. One member's software writes `succeed`. The others' shows them the
  proposal and what it would change, and writes their `succeed` only when
  they agree. If two propose at once, each is shown the other's, and the one
  who agrees names it. A proposal cannot be taken back, and one that was not
  taken up can be taken up later, even after both have agreed on another. So
  a device follows only the successor its own person named last, once it
  stands and 2 to 4 hold. If another stands, it does not go there: it tells
  its person that the other member has.
- **Readers of a public space** are not members, and follow all the same.
  Whoever can read the old space can read its `succeed`, which carries the
  successor's [public address](contact.md#following) (field 3). A reader
  makes checks 1 to 3 as far as it holds what they need.

A device can learn that the successor it followed no longer stands, because
another now does, or because the `succeed` that named it
[stopped counting](#a-succession-by-a-device-that-is-later-removed). It then
follows the one that stands, or returns to the old space if none does, and
posts again there what it wrote in the meantime, asking first where
[that](#what-the-successor-does-not-carry) says to.

### What comes across

- **State.** Everything in the old space's state at the cut, under the same
  node ids. A member who does not hold the old space cannot check it: what
  such a member sees there was put there by the successor's creator, and
  software shows it as carried over, with the authors the state names.
- **Content.** A [blob reference](blobs.md#references) carries its own key,
  so the references in the initial state still open the chunks they named.
  No content is encrypted or sent again. The old space's chunks serve the
  successor where they are: on a device, as the successor's own; at a host,
  under the label they had.
- **Reach.** The reach nodes in the initial state are the old space's, for
  the members the successor names. Their
  tokens serve the successor until each member replaces its own
  ([hosts.md](hosts.md#delivery-tokens)), which is how the members who
  follow first reach those who have not yet.
- **What a person arranged.** Where each device shows the space, what each
  keeps of it, which hosts store it, and which applications may use it all
  hold for the successor ([profiles.md](profiles.md#account)).
- **History.** The old space's history is the causal past of the `succeed`
  that ended it, and it stays in the old space, closed. A device keeps it
  until every member the successor names has written in the successor, or
  in a space that descends from it, so that each can check what it follows.
  After that it keeps it for as long as it keeps history, and shows it
  behind the successor's as one. What the cut did not carry is kept as
  deleted files and old versions are, for as long as the device's policy
  keeps those. What arrives in the old space outside its history is not
  shown as history. If the successor's policy shares history, `start` field
  7 carries the keys of the old space's current epochs, so members added
  later can read back through every space this one descends from, as far as
  each shared its history.

### What the successor does not carry

The successor carries what the state at the cut holds: the entries in the
cut's causal past that were valid, and accepted for state, as the genesis
pins them. Every other valid entry of the old space is not part of it. Most
were written by someone who had not yet seen the succession. A few are in
the cut's causal past and did not yet count when the cut was judged, such as
an entry by a device whose addition to its identity the writer had not yet
received.

No rule moves such an entry: only someone who holds both spaces could check
where it came from. So, unless the successor is a fresh start, **the device
that wrote an entry the successor does not carry posts it again**: a new
entry in the successor, signed afresh, with the same application ops in the
same order. Software MUST NOT post another member's entries again: they
would be the poster's own words. An entry is posted again whole or not at
all. If the person's role in the successor no longer allows it, the device
tells them. A device never posts the same work twice into one space, however
often the space that stands changes.

- **Not to people it was written without.** A device posts work again
  without asking only into a space whose members were all members of the
  space the work was written in. Otherwise someone is there who was not
  meant to see it, and the device asks its person first. That happens when
  two successions left different people out and the other one stands, and
  when a removal falls and everyone returns.
- **Control ops are not posted again**, and neither is a `set` of a reach
  node: each member sets its own afresh
  ([hosts.md](hosts.md#delivery-tokens)). A no the person said in the old
  space after the cut is said again: their device sets the successor's list
  as the old one stands, empty or without the hosts the record takes out,
  with its `no record`
  ([hosts.md](hosts.md#telling-others-where-to-reach-you)), unless the
  successor's list says so already or a yes has cleared the record since.
  A member who had left, and whose device still holds the space, says so
  again with a new `leave`. An addition is shown to whoever made it, who makes it
  again or not: the owner may just have left that person out. A succession
  that did not stand is shown to the owner, who does again what it was for.
  A `keep`, a `rotate` and a change of policy or protocol concerned the old
  space, and stay there.
- **New nodes get new ids.** A `create` posted again carries, in field 5,
  every id its node has had: the one it was created with, and each one it
  was given when posted again before. A device posting again an op that
  named the node by any of them writes the new id in its place. An op that
  named its parent by [index](state.md#a-node-made-in-the-same-entry)
  names it by the index that `create` has in the new entry, which differs
  wherever an op before it was not posted again. Field 5 is
  read only by devices posting again, and changes nothing in the state: an
  op in the successor names a node by the id it has there. A device posting
  again an op that names a node someone else created waits for the `create`
  that says it was that node, from the identity that created it. If that identity is not in the successor it never
  comes, and the device posts what stands without it: a reply becomes a
  message that answers nothing carried over, and a file goes into the
  nearest folder that was.
- **A change never replaces what its writer had not seen.** Everything in a
  successor descends from its genesis, and a new entry descends from
  whatever has been written there since. So a plain `set` posted again
  would silently replace values its writer never saw. The device posts it
  as it was only if every value the field has in the successor was written
  by an entry the original had seen: a carried value whose entry is in the
  original's causal past, or the device's own posting again of such an
  entry. Otherwise software MUST post it **beside** them
  ([state.md](state.md#fields-are-multi-value-registers)), and the field
  holds them all, in conflict. A `delete` is posted beside, and flags a
  delete conflict, if anything the original had not seen
  [touches](state.md#deletion-yields-to-concurrent-work) the node: an entry
  the successor carried, or one written there since. A `move` is posted as
  it was: of two moves the later applies, and one posted again is later.

A succession therefore never hides a conflict. It can show one that the full
history would have settled: a change posted beside stands with every value
there, including one its writer had seen and replaced, if another it had not
seen stood with it; and two members' changes, one made knowing of the
other, stand side by side when both are posted again. A person settles
those as they settle any two versions.

### A succession by a device that is later removed

A `succeed`, and the genesis of the successor it names, count while the key
that signed them is in effect. If that key is removed, they count only if a
`keep` lists them: unlike other entries, they are never witnessed by being
built on ([Authors](#authors)). So a succession made by a device that is
later lost can always be undone, by not keeping it, however much was built
on it; and one that is to last has been kept on purpose.

- **Kept when the person confirms it.** A person with other devices is shown
  there what one of their devices did: "Your phone removed Cy from Garden
  club." When they confirm it, that device writes a `keep` for the `succeed`
  and for the genesis. From then on the succession stands whatever becomes
  of the device that made it. Software MUST NOT write these without its
  person. Where several moves await their word, software shows each, and
  the person's OK keeps those they were shown and no other: a move that
  arrived after they looked waits for an OK of its own.
- **Kept when a device is retired**, with the rest of its work.
- **Decided when a device is lost.** Software shows the person each
  succession that device made and nothing yet keeps: who was left out, who
  was added, and what the cut left behind. For each it keeps both entries or
  neither, and it writes its `keep` ops before the removal, so that a
  succession the person keeps never falls.
  - One that only changed who is in the space can be kept, and put right in
    the successor: whoever held the device could act only as the owner, so
    the owner still owns the successor, adds back whoever was dropped, and
    succeeds it again without whoever was planted.
  - One whose cut left things behind is better not kept. Unkept, it never
    happened: everyone returns to the old space, and nothing is missing.
  - A space handed on gives the space away if it is kept. Software MUST NOT
    keep it unless the person says the hand-off was theirs. Unkept, the old
    space is open again, and those who accepted the new owner's space are
    told that the offer was not the owner's.
- **After a recovery that no device survived.** A recovery by guardians
  keeps none of the person's keys
  ([identity.md](identity.md#how-guardians-act)), so no succession is
  kept after it: no device is left to write a `keep` before the removal,
  and that rule applies only where a device survives. A succession that a removed key
  wrote, and that nothing kept before the loss, falls, and the old space
  stands; nobody is asked. One kept before the loss stands: kept by
  another of the person's devices when they confirmed it, or with a
  retired device's work. That `keep` is the person's work like any other:
  the new device writes it again, the same `keep` for the same key and
  entries, for each removed key it names other than the one that signed
  it. It does not keep the entry that carries it, which would keep that
  device's own past with it; and a `keep` a removed device wrote of its own
  work it does not write again. So a succession survives a recovery only
  where another device confirmed it, or retired the device that made it.
  A thief holding two of the devices could have made one and confirmed
  it on the other, so the new device lists, for the person, every
  succession it kept so: "These changes were confirmed by your old
  devices before you lost them. Undo any you don't recognise." Nothing is
  asked or held back meanwhile, and the list stays until the person
  dismisses it ([D84](../decisions.md)). Undo is the owner putting it
  right in the successor, as above: a removal by succeeding again with
  whoever was dropped added back, a role change by changing it back. A
  space handed on cannot be undone this way, since its new owner holds
  it; software says so, and that only they can hand it back.
  The person's
  ordinary work does come back, kept as a lost device's is
  ([Authors](#authors)), but nothing that descends from a `succeed` nobody
  kept, since a `keep` of it would keep the `succeed` too; and so does the
  account the guardians give back, whole, with their contacts and settings.

A `keep` for a `succeed` is written with the `succeed` as its parent. It is
not valid as an entry there, the space being closed, and counts all the
same. It travels with the [trail](#following).

If a `succeed` stops counting, the old space was never closed, and the
devices that followed it return and post again what they wrote. A `keep`
that arrives, or that this device writes, after that raises the
succession again; devices move as before,
and no work is posted twice. That is also why a new entry never has an
invalid entry as a parent ([Entries](#entries-and-sealed-entries)): work
built on a `succeed` that did not count would be closed with everything
else if it came to count later.

**Work a successor already carried.** The state at the cut is fixed, so an
entry that was valid then and is void now, because its key was removed
after the succession, stays in the successor's state. Software that removes
a key shows the person what that device wrote that a successor carried, and
offers to delete it there.

### A member who can no longer be trusted

A [frozen](identity.md#frozen-identities) identity's keys may be in someone
else's hands for good. Nothing in a space is undone because of it: what the
identity wrote stands, and what its keys write is judged like anyone's. It
is cut off by other means:

- devices open no session with it
  ([identity.md](identity.md#frozen-identities));
- writers leave it out when the space's keys next change, as they do a
  member who left ([When to rotate](#when-to-rotate)). From then on they use
  no epoch it starts, and wrap for no one it adds whom they had not heard of
  before: a frozen admin's keys can still add someone, with old parents, and
  nothing in the entries tells that from an addition made in good time. So
  it reads nothing more, unless a writer who has not learned of the freeze
  lets it;
- the owner succeeds the space without it. Software offers that as soon as
  it learns of the freeze, and shows the members the frozen member added,
  so that they can be checked.

Where the frozen identity is the owner, or the space has no owner, there is
no one to do the last. The other members are told, and any of them can
start again ([Uses](#uses)).

### What a member left out keeps

Every key it held, and everything written under those keys that it can still
get. It cannot read the successor. You cannot unshare what was shared.

It can also go on writing in the old space, with old parents, entries that
are valid there. They reach no one: they are not in the old space's history,
and only their author's own device could post them again, in a successor
their author is not in.

### Uses

- **Remove someone, or lower a role.** The owner succeeds the space with a
  genesis that leaves them out, or names them with the lower role. Everyone
  else's devices follow.
- **Start fresh, or bound history.** The owner of a files space or of a
  group, or both members of a conversation, succeed the space, marking the
  successor a fresh start if nothing but its cut is to come along. New
  devices start from the successor's genesis. The old space can be archived
  to a host or dropped.
- **Ephemeral conversations.** A conversation whose members succeed it
  every few days, with an empty cut and a fresh start, and delete the old
  keys, gives disappearing messages
  ([later.md](../later.md#ephemeral-conversations)).
- **Starting again without the owner.** Any member can copy what they hold
  of a space's state into a new space, with whoever will join. That is a new
  space, offered like any other, and it succeeds nothing. Members who want
  something the owner will not do, or whose owner is gone, part this way; it
  is not decided by a rule.

## Epochs

Each epoch is a random 32-byte key.

### Distribution

Each entry is encrypted under the current epoch in its causal past, except
that an entry that starts a new epoch (genesis, `rotate`, or an
`add_member` that rotates) is encrypted under the epoch it starts.

An entry distributes an epoch key by carrying, in sealed-entry field 4, one
[sealed record](crypto.md#sealing) per recipient, made with that recipient
identity's current encryption key and the context `"space key" || epoch id`.
The list is in random order and names no recipients; each recipient tries
each record. The entry's field 8 binds the list.

- **Genesis** starts epoch 0, wrapped for every member it names.
- **`add_member`** wraps the current epoch key for the new member. If the
  policy does not share history, the adding entry MUST instead `rotate` and
  wrap the new key for all members.
- **`rotate`** starts a new epoch, wrapped for every member who has not
  left, and whom the writer does not know to be frozen. If history is
  shared, field 1 carries the key of every epoch it supersedes, that is,
  every epoch current in its causal past. A member holding the latest key
  can therefore walk back to every earlier one, across concurrent branches.

A wrap is about 1.2 KB, and an entry is at most 256 KiB, so a space whose
epochs are wrapped this way holds at most about 200 members. Larger groups
need the key tree described in [later.md](../later.md#large-groups).

### When to rotate

A writer MUST rotate, in the same entry as or before its next write, when,
since the current epoch reached it:

- a member identity's encryption key changed, as it does when one of its
  devices is removed; or
- the writer learned that a member is frozen.

**Since the epoch reached it** is each device's own account. Nothing in a
space says whom an epoch was wrapped for, or with which of a member's keys.
An epoch reaches a device when the device first holds its key. So a device
keeps, with each epoch, what it held then: each member's encryption key, and
whom it knew to be frozen. A member who was added by the entry that started
the epoch, or by one that descends from it, joins the record with the first
key the device holds for them: their `add_member` gave them the key. Any
other member the record has no key for was a member when the epoch started
and may not have been wrapped for: one whose identity log the device did not
yet hold, or whose `leave` has since stopped counting. For them the record
says so, and the first key the device holds for them is a change. The device
keeps that record as it keeps the space, and compares. A device with no
record, such as one that has just been added, takes the epoch to have
reached it now. Two devices can therefore rotate for the same change, when
each saw it after the epoch; that costs wraps and nothing else.

Two reasons need no record, and are the same on every device that holds the
same entries. A writer MUST also rotate when:

- a member has [left](#members-and-roles) by a `leave` from which the entry
  that started the epoch does not descend: the epoch came before it. That
  is every `leave` the epoch was started without, whenever it arrives, so
  leaving needs no record; or
- a member's `add_member` was written under another epoch, and the entry
  that started the current epoch does not descend from it. That is someone
  who was added at the same time as a rotation, and was never given the
  key. It holds for any such `add_member`, one that gives a member another
  role included, though that member holds the key: it costs one epoch.

A writer SHOULD rotate when the policy's entry limit is reached.

A writer does not encrypt under an epoch started by a member it would leave
out. It rotates.

Nobody is removed within a space, so membership never forces a rotation. A
successor starts with keys of its own.

### Concurrent epochs

Concurrent rotations create several epochs. The **current epoch** is the one
started by the valid epoch-starting entry that is last in log order among
those with no epoch-starting descendants. Writers encrypt under the current
epoch. Readers keep every key they have received.

## Public spaces

A space whose genesis makes its [policy](#control-operations) public
publishes each epoch key in sealed-entry field 5. It is public from its
genesis or never. Anyone who obtains the entries can read them; only members can
write. Public spaces are how people publish.

## Ephemeral messages

Typing indicators, presence, live cursors, and call signaling are not
entries. They are sent on the link's `ephemeral` service, labeled with the
space id, to members' online devices, and never stored. A device MUST NOT
send ephemeral messages for a space to a device whose identity is not a
member.

## Holding a space

A device **holds** a space if it stores its sealed entries. Holders are:

- devices of member identities, which can read it;
- hosts granted storage by a member, which cannot.

Holders reconcile with [sync.md](sync.md).

A member **accepts** a space by writing any valid entry in it, usually its
reach node. Being added is an offer, not consent: software shows "Ana added
you to Garden club" and writes nothing until the person accepts. Until an
identity accepts, it holds the space only for reading the offer, and the
rules below do not apply to it, in either direction, and that includes
[rotating](#when-to-rotate): whatever becomes due, a device writes nothing
in a space its person has not accepted, or has declined. To read the
offer, its devices take the space from the devices of whoever added it,
and with it the identity logs of everyone the space's entries name, since
no entry can be judged without its author's. One thing reaches
a person from a space they have only been offered: a call there from
whoever added them rings, and answering it is accepting the space
([profiles.md](profiles.md#calls-guidance)). The adder delivers
the offer through a relationship it already has with that identity; with no
relationship, the offer never arrives. An offer is never of an account space
or a relationship: software refuses one whose genesis has either profile
([profiles.md](profiles.md#account), [contact.md](contact.md#accepting)),
and shows the offer as coming from whoever added the person, not from
whoever made the space. A member who accepted a space has accepted the
successors its owner makes of it ([Following](#following)). A member who
left has taken its acceptance back: added again, it accepts by an entry that
descends from that addition, and so once more after each time it leaves. An
admin who adds itself again has accepted by doing so.

**Sharing a space does not open a connection.** Sharing it is consent given by
whoever added the member and by the member who accepted, but it says nothing
about whom a person trusts ([contact.md](contact.md#who-a-person-knows)). So,
among accepted members:

- a device MAY open a link session directly only with a trusted contact who
  trusts it back, and that session may carry any set both are entitled to;
- other members reach each other through hosts, using each member's reach node
  ([profiles.md](profiles.md#reach)), which gives the others a delivery token
  for this space, or through a member connected to both, which holds the space
  and so [passes on](sync.md#notices) what they write;
- member devices reconcile the identity logs of all of the space's members,
  from whoever they are connected to, so that authors can be checked and
  encryption key changes noticed.

A device MUST NOT use a session reached with a delivery token to name any
space but the one the token was given in, and the space that succeeds it
until the token is replaced, or to deliver anything about any other space.
