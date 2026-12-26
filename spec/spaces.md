# Spaces

Status: draft. Normative.

A **space** is the one way data is shared. It is a set of encrypted entries
that form a causal graph, with a list of member identities, their roles, and
a series of encryption keys called epochs. Files, conversations, contact
lists, and settings are all spaces. They differ only in their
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
with exactly one signature, by a [space key](identity.md#space-keys) of
the space's suite that the author lists for one of its device or admin
keys.

| Key | Field | Type | Notes |
|---|---|---|---|
| 0 | kind = 4 | uint | |
| 1 | space | bytes(32) | space id; absent in genesis |
| 2 | parents | list of bytes(32) | entry ids; absent in genesis, otherwise non-empty |
| 3 | author | bytes(32) | identity id |
| 4 | author log head | bytes(32) | id of an entry in the author's identity log at the time of writing |
| 5 | ops | list of op records | applied atomically, in list order; may be empty, as a [join](#holding-a-space) with nothing else to say is, and is never left out |
| 6 | time | uint | author's clock in milliseconds; display only; may be left out |
| 7 | epoch | bytes(16) | id of the epoch this entry is encrypted under |
| 8 | wraps hash | bytes(32) | `BLAKE3` of the wraps list (sealed-entry field 4) as it is carried, byte for byte, when the sealed entry has one |
| 9 | | | reserved |
| 10 | member keys | list of bytes(8) | in every entry with a field 8: the encryption keys its writer knew ([below](#the-keys-a-writer-knew)) |

- An entry that lacks a field this table does not say may be left out or is
  absent, or that has one of another type, is malformed: refused, and never
  held.
- The **entry id** is the id of the signed object. Parents, node ids, and
  deduplication all use entry ids. The id covers the signing key
  ([encoding.md](encoding.md#signed-objects)), so an entry has one signer:
  the same body signed by another key is another entry, judged on its own.
- The **space id** is the entry id of the genesis entry, by the base's
  rule, over the keys' bytes whatever their length, for any suite
  ([evolution.md](evolution.md#what-every-base-keeps)). An entry with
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
| 5 | | | retired ([D102](../decisions.md#d102-no-public-spaces)) |

- The **sealed id**, `BLAKE3` of the sealed entry's encoding, identifies the
  stored object. Sync between holders uses sealed ids
  ([sync.md](sync.md)); members use entry ids for everything else.
- The AEAD key is `derive("entry key", epoch key)`. The associated data is
  the encoding of the record of fields 0, 1, and 2.
- The **epoch id** is the first 16 bytes of `derive("epoch id", epoch key)`.
- A sealed entry MUST NOT exceed 256 KiB, and any holder, a host
  included, MUST reject one that does. Bulk content belongs in
  [blobs](blobs.md).
- A sealed entry holds only fields 0 to 4 of this table. Nothing would
  bind another, so any holder MUST reject a sealed entry that has one.
- A member MUST reject a sealed entry whose nonce is not the one derived
  from what it opens to; whose signature does not verify; whose inner field
  7 differs from its sealed field 1; that has a field 4 and no inner field
  8, or the reverse, or whose inner field 8 differs from the hash of its
  field 4. A field 4 that lists no wraps is still a field 4. The hash is
  taken over the list as it came, so a wrap that someone has added a key to
  fails it.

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

**What fails a check is dropped, and not fetched again**
([D346](../decisions.md#d346-what-fails-a-check-is-dropped-and-only-its-id-remembered)).
A device drops a sealed entry that it, as a member, rejects by the rules
above, or whose content is malformed, and remembers its sealed id. A host
cannot make a member's checks, so it holds the thing and goes on offering
it.

- A device neither asks for nor takes a sealed entry whose id it remembers
  so. It does not count it as held, and does not offer it.
- It remembers the *sealed* id and never the entry id: a copy with a forged
  signature has the entry id of the real one, which must still be taken.
- It remembers a bounded number for each space, how many being software's
  choice, and forgets the oldest first. One forgotten is fetched, checked
  and dropped once more. Software whose own checks have changed forgets them
  all.
- What cannot be checked yet has not failed: an entry the device has no key
  to open, one whose author's log does not list the key yet, one of a base
  or a suite it does not know. Nor has one whose signature does not count,
  which is [set aside](#authors) and kept.

A host sees how many sealed entries it holds, their sizes, when epochs
change, and how many wraps an entry carries. It does not see members,
authors, structure, or content.

**The envelope outlives every base.** The sealed entry's fields 0 to 4,
its AEAD, its nonce, the entry key and the epoch id, the seal that
carries an epoch key to a member, and the inner entry's kind, fields 7 and
8 and the genesis's protocol record mean what they mean here in every base
([evolution.md](evolution.md#what-every-base-keeps)). So a device opens a
space of a base it does not know, reads its base, and holds it unjudged
([evolution.md](evolution.md#a-base-a-device-does-not-know)).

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

- the signing key must be a [space key](identity.md#space-keys) of the
  space's suite, listed for a device or admin key of the author that is in
  effect at the cited head of the author's identity log, as
  [evaluated](identity.md#evaluating-a-log) from everything the verifier
  holds: the whole of that log, and of the guardians' logs its evaluation
  reads. A key whose adding entry is invalid was never added
  ([D187](../decisions.md#d187-every-device-lists-a-space-key-for-every-suite-it-implements));
- if the key has since been removed, the entry must be **witnessed**;
- if the author is [ambiguous](identity.md#contested-identities), contested
  or frozen, in what the verifier holds, the cited head must be before the
  cut. An entry whose cited head is not is held, as one whose signature
  does not yet count is, and judged again when a recovery settles the
  contest.

In what follows a space key stands for the device or admin key it is
listed for: it is removed with that key, and two entries are signed by
the same key when their space keys are listed for the same one.

A key may have been sold, broken, or stolen; the space cannot tell which,
and a sold laptop whose key was never wiped could otherwise write as its old
owner forever, citing an old log head. An entry by key `K` is witnessed if
it is an ancestor of, or is listed by, an entry of the same author whose
signature counts and that:

- is signed by another key, and cites a head that does not contain the
  removal of `K`; or
- contains a `keep` op for `K` that lists it, or, unless that `keep` is of
  [the listed entries alone](#control-operations) (field 4), one of its
  descendants.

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

**A hand-on is kept, never witnessed.** A `succeed` that names a new owner
(field 5) is not witnessed by being built on. If the key that signed it is
removed, it counts only if a `keep` lists it. Building on an entry is
something a device does without its person; whether a space was given into
someone else's hands is something a person has to have meant. Every other
`succeed`, and every genesis, is witnessed like any entry
([below](#a-succession-by-a-device-that-is-later-removed),
[D334](../decisions.md#d334-a-group-change-survives-the-device-that-made-it)).

**Witnessing is ordinary.** Every write by one of a person's devices
witnesses everything of theirs it has seen. That includes, unavoidably,
anything a thief wrote with a stolen device before the person noticed: until
then the person's own devices trusted it. Software therefore treats removals
in two ways, which differ only in what the software does, not in the
protocol:

- **Retired** (sold, replaced, broken, or lost where the person says that
  nobody else could have used it
  ([D374](../decisions.md#d374-of-a-lost-device-the-person-is-asked-whether-somebody-else-could-have-used-it))):
  before writing the removal, software
  syncs each space it holds with whatever holders it can reach, and appends
  an empty entry, with the valid heads as parents, in each space where the
  device wrote something not yet witnessed, and a `keep` for each hand-on
  it made that nothing keeps yet. Nothing honest is lost. What arrives only
  after the removal has nothing to vouch for it, and waits for the person's
  [review](#after-a-loss-the-person-reviews-each-space).
- **Lost or stolen**, and somebody else might have used it: software
  witnesses nothing. It keeps at once, and
  alone, what [others rest on](#after-a-loss-the-person-reviews-each-space):
  each space the device started, and each member it added. The person
  reviews the device's other unwitnessed entries in each space, as
  [below](#after-a-loss-the-person-reviews-each-space), and software writes
  a `keep` for what they keep.

Entries a thief wrote that the person marks as not theirs, and what was
built on them, are not covered by what is kept, so they stay invalid. A
succession the device wrote is kept or left out as one thing, its `succeed`
and its successor's genesis together
([below](#a-succession-by-a-device-that-is-later-removed)).

An entry whose signature does not count is set aside, not dropped: the
device keeps it as it keeps any sealed entry, does not apply it, and judges
it again when a witness or a `keep` arrives. What it refers to stays
[live](blobs.md#retention) while it may still count. Where its key was removed and
its author has not yet [reviewed](#after-a-loss-the-person-reviews-each-space)
that key's work in the space, software shows it marked, never hidden: "Ana
was recovered and hasn't confirmed this yet", or for a lost device, "Ana
lost the device this came from and hasn't confirmed it yet". What a `keep`
of the author's names in field 5, and every entry of the author's removed
keys that descends from it, is shown marked as not theirs, unless a `keep`
covers it: "Ana says she didn't write this." Either is shown
in place, where it was written, in the order the conversation's other
messages are shown, never gathered at its end
([D230](../decisions.md#d230-a-set-aside-message-is-shown-in-place)):
after the last message that counts whose entry is in its past, several
at one place in log order
([D240](../decisions.md#d240-in-place-is-after-the-last-counted-message-it-saw)). A `keep` can arrive
before an entry it lists, and then takes effect when that entry does.
Software MUST show the person when entries are discarded for these reasons.
Validity converges as identity logs spread.

**An entry is checked before it is stored.** A device stores a space entry
only once it has checked the entry's signature against the key it names,
listed in the author's identity log as the device holds it. One it cannot
check yet, because the log it holds does not list that key, it does not
store, whatever brought it: it gets the author's log, and takes the entry
when it is offered again, by sync with the author or another member. Since
some paths never offer an entry again (the spaces guardians give back in a
recovery, the first entries that come with an offered group), a device MAY
keep such entries in memory, unchecked, never counted and never served, a
bounded amount for each space, and take them when the log comes
([D213](../decisions.md#d213-an-entry-waiting-for-its-authors-log-may-be-kept-in-memory)). An
entry that came by a mailbox comes again that way, since an entry in an
envelope is an entry of a space, which its writer keeps. One whose signature does
not verify is dropped, and [its sealed id
remembered](#entries-and-sealed-entries). So a copy with a forged signature,
which has the same id as the real entry (the id does not cover the signature), never
takes the real one's place, and entries nobody can check are never kept
([D207](../decisions.md#d207-a-space-entry-is-checked-before-it-is-stored)).
A key is listed when any entry of the log held lists it, valid or not: an
entry signed under a listing that is not valid, such as a lost device's
listing a removal left out, is checked, stored, and stands for no key until
a keep takes it, so the person can review it
([D214](../decisions.md#d214-a-key-is-listed-whether-its-listing-is-valid-or-not)).
An author whose identity log the device holds unjudged
([evolution.md](evolution.md#a-base-a-device-does-not-know),
[identity.md](identity.md#operations)) lists no key it can check against:
their entries are not stored until the log is judged, and are taken when
offered again
([D215](../decisions.md#d215-an-unjudged-authors-entries-wait-for-the-log-to-be-judged)).
A sealed entry the device cannot open yet is kept sealed, and checked when
opened. A genesis is checked as any entry is, once its author's log is
held; until then the space is not opened. What a device cannot judge or
open yet it MAY hold until it can, but need not: the writer keeps what it
expects others to find, and nothing counts on another's copy arriving
([D216](../decisions.md#d216-a-sealed-entry-and-a-genesis-are-checked-when-they-can-be)).
How long a device keeps a genesis it cannot check yet is software's
choice; one dropped is as if it never came, and comes again with the next
offer ([D239](../decisions.md#d239-how-long-an-uncheckable-genesis-is-kept-is-softwares-choice)).
A space whose suite the device lacks is held unjudged
([evolution.md](evolution.md#a-space-suite-a-device-does-not-know)); when
its software gains the suite, it checks what it held, drops what fails,
and takes those entries again when offered. A device takes the identity
entries of a fetch or a sync before its space entries.

An author who is contested or frozen counts here only through the cut:
what they wrote before it stands, and nothing after it counts until a
recovery settles it, or ever, for a freeze
([D146](../decisions.md#d146-an-ambiguous-identity-is-a-non-member-from-its-cut)).

### After a loss the person reviews each space

After a lost or stolen device's removal, and after a recovery by guardians,
which removes every old key, the person's old work counts in each space
only where something vouches for it. What others rest on is kept at once,
so that their groups and conversations go on whether or not the person ever
does the review; what the person said is theirs to confirm. Software asks
once for each space, on one screen, never by a time: a time would be read
from the lost device's own clock, which a thief controls
([D212](../decisions.md#d212-after-a-loss-the-person-reviews-each-space)).
Until every space is reviewed, software MUST show how many wait, on every
device of the person, which is how a device that survived a removal finds
out ([D243](../decisions.md#d243-a-window-shows-how-many-reviews-wait)).

- **Each space is shown** with the person's latest entries there from the
  removed keys, and the action **Keep all**, which covers every one of
  them. For the house fire, that is all there is to do.
- **"Not me from here."** In a space where something was not theirs, the
  person marks the first entry that was not, in as many places as they
  need. Software offers it on every entry of the removed keys awaiting
  review, where the space shows them (each such message in a
  conversation, marked as awaiting review), not only on the latest; the
  review leads there ([D281](../decisions.md#d281-not-me-from-here-is-offered-on-every-message-awaiting-review)). That entry, and every entry of the removed keys that descends from
  it, are left out; everything else of theirs there is kept, what their
  other devices wrote beside it included.
- **Nothing is written until the person says so** for that space: a `keep`
  cannot be taken back. Then software writes, for each removed key with
  work there, a `keep` listing the latest entries of that key it keeps,
  marked reviewed (field 3), even where it keeps none, and naming in field 5
  each entry of that key the person marked as not theirs. A space this device
  does not hold yet is reviewed when it arrives.
- **What arrives after the review is asked about again**
  ([D347](../decisions.md#d347-three-gaps-after-a-lost-phone)). An entry of
  a removed key can reach the person's devices after they reviewed the space:
  a friend's device was away and brings it now. Where no `keep` covers it,
  and it neither is nor descends from an entry a `keep` of theirs names in
  field 5, it awaits review like the first ones, and the space is back in the
  list, showing only what is new. The person's answer is one more `keep`,
  marked reviewed. Software does not raise an alarm for it: the space is
  listed and counted as any that waits.
- **The genesis and the members first.** A device of the person MUST keep
  at once, asking nobody, what a removed key of theirs wrote that others
  rest on, where nothing vouches for it yet
  ([D338](../decisions.md#d338-a-group-outlives-the-phone-that-started-it)):
  - the **genesis** of each space. A successor's genesis is not kept so: it
    is kept with its `succeed`, when the person's review keeps
    [the succession](#a-succession-by-a-device-that-is-later-removed)
    ([D227](../decisions.md#d227-the-genesis-first-leaves-out-a-successors));
  - each entry with an **`add_member`** that says nothing else for the
    person: its other ops, if any, are a `rotate`, a `leave`, more
    `add_member`, or ones that make or set the member nodes or reach nodes
    that go with these. An entry that writes anything more waits for the
    review.

  It writes one `keep` for the key, listing these entries and marked as
  keeping the listed entries alone (field 4), not marked reviewed. So it
  vouches for nothing the key wrote before them, which waits for the
  review. A relationship then carries on in the same space, after a
  recovery once the two
  [reach each other again](contact.md#reaching-a-contact-again), and a
  group the person started, or added people to, carries on for everyone.

  - **When.** After a lost device's removal, the device that writes the
    removal does this with it, in each space it holds, and any other
    device of the person in each space it holds when it learns of the
    removal, where no such `keep` for that key counts there yet. In a
    space first held after that, as in any after a recovery by guardians,
    a device does it when it first holds the space, and only where the
    person's [account](profiles.md#account) lists it: otherwise whoever
    has the lost device could start spaces in the person's name.
  - **Once.** It is done once for a key in a space, of what the device
    holds then. An entry of the key that arrives later is not kept so, and
    waits for the review: whoever has the lost device can still write
    entries that look old.
  - **Shown.** Software MUST show the person each member kept so, by the
    space and by what they may do there: "Your lost phone added Mal to
    Garden club, as an admin. Take them out, if this wasn't you." Those a
    genesis kept so named are among them, but in a relationship. The owner
    takes them out by [succeeding](#succession) the space; someone who is
    not the owner is told to ask the owner. The list stays until the person
    dismisses it.
  - **Until it arrives.** In a space its creator's removed key began,
    nobody is a member until this `keep` is there, and only those who were
    in it can bring it. So a member's device goes on exchanging that space's
    entries with everyone who was in it: those its genesis names, and those
    its admins and owner added since. It stops once the creator's review
    has left the genesis out
    ([D339](../decisions.md#d339-readings-from-building-d338)).
  - **Not in the review.** A `keep` cannot be taken back, so "Not me from
    here" is not offered on an entry kept so.
- **The account whole.** After a recovery by guardians, the new device
  keeps the returned account whole at once, every entry of the removed
  keys in it, not marked reviewed: without it the device has no contacts,
  cannot get the person's other spaces, and has nothing to review. After a
  lost device's removal the account is reviewed as any space is, and so is
  every space with such work, whatever its profile
  ([D226](../decisions.md#d226-after-a-recovery-the-account-is-kept-whole)).

A succession is part of the review like anything else the person did:
**Keep all** keeps it, and so does keeping anything written after it, unless
the group [has moved on](#a-succession-by-a-device-that-is-later-removed). A
hand-on is not: it is shown by itself, and kept only by a yes of its own
([below](#a-succession-by-a-device-that-is-later-removed)).

## Members and roles

A space's members are the identities its valid entries have added, each with
the roles it was given.

| Role | Value | May |
|---|---|---|
| reader | 0 | read; set its own [reach node](profiles.md#reach); write `keep` and `leave` |
| writer | 1 | also write application ops, and `rotate` |
| admin | 2 | also add readers, writers, and admins |
| owner | 3 | also [succeed](#succession) the space |

- **What a role may write is read from the entry alone**, so that whether
  an entry is valid never waits for [state](state.md). A `set` on the
  author's own reach node, whose id follows from the author's, is the one
  op numbered 32 or above that a reader may write. Every other such op is
  an application op, a writer's, whether or not the profile defines it:
  what it does, if anything, is for state to say. A control op that
  [the table below](#control-operations) does not define, or marks as not
  used or retired, is allowed to no role, and so is an op whose key 0 is
  not an integer ([evolution.md](evolution.md#anything-new-is-named-by-hash)).
- **The genesis names the first members**, with `add_member` like any other
  entry, and names its own author among them.
- **One owner, or none.** Only a genesis names an owner, only one, and only
  its own author. The space is that identity's from then on: no entry gives
  the owner's role to anyone else. A genesis may instead name no owner. Then
  it names no admin either, so nobody can add to it: its members are fixed,
  and nobody can [succeed](#succession) it, so it lasts as it began
  ([D106](../decisions.md#d106-succession-is-the-owners-and-carries-what-the-cut-holds)).
  A [relationship](profiles.md#relationship) is such a space.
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
  it, and keeps what it holds of it, or erases it as its person chooses
  ([Deleting a space](#deleting-a-space)); one erased cannot be added back to as below. The
  others' software shows that the member left, stops sending to it, and
  leaves it out when the space's keys next change
  ([When to rotate](#when-to-rotate)). A member has left while it has a
  valid `leave` that no valid `add_member` of it descends from. One who is
  added again has no longer left, and is wrapped for from that entry on;
  whether it takes part again is its own to [accept](#holding-a-space), as
  with the first offer. A leave takes no role away, so a member who left
  and may add, an owner or admin, may add itself again, and so comes back
  ([D89](../decisions.md#d89-someone-looks-after-a-group-its-owner-leaves)). For that, the others' devices still take what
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
Every field the table gives an op has the type the table gives it, down to
the items of a list, a field marked display only included, and every field the table gives it is there,
as it is in an identity op
([identity.md](identity.md#operations), [D197](../decisions.md#d197-space-ops-are-strict-too)). An empty name is written as
the empty text and an empty list as the empty list: absent is not empty.
Only these may be absent: a boolean, which is true or left out
([D168](../decisions.md#d168-twelve-wire-readings)), so that a `0` there is
malformed: `start` field 9, `keep` fields 3 and 4, and, in
[state.md](state.md#operations), `set` field 4 and `delete` field 2; a
field retired; and a
field whose row says when it is absent: `start` fields 3, 4, 6 and 8 in a
space that succeeds none, `add_member` field 3 for a member who is no
agent, `set` field 3 to clear, and a checkpoint's frontier
([state.md](state.md#checkpoints)). An op that is not so is an op nobody
defined. Numbered below 32, it
is allowed to no role, so its entry is invalid. Numbered 32 or above, it is
an application op, a writer's, that [violates the profile](state.md#operations).
Keys the table does not list are [unknown fields](encoding.md#unknown-fields)
and change nothing. The one exception is a field that holds a node id, where
anything that is not one names no node and the op is still that op
([state.md](state.md#a-node-made-in-the-same-entry)).
Where a row below calls an op malformed, it too is an op nobody defined, and
is judged as one: its entry is held, and only a genesis is refused for it,
where the op is its `start`.

An entry is malformed, and rejected, if a parent is listed twice or an item of its op list is not a
record.

| Op | Name | Fields |
|---|---|---|
| 1 | `start` | 1: profile (uint or bytes(32)); 2: retired ([D111](../decisions.md#d111-history-is-always-shared-within-a-space)); 3: id of the space this one [succeeds](#succession), if any; 4: initial state: [blob reference](blobs.md#references) to a [canonical state](state.md#canonical-state); 5: [protocol record](evolution.md#declaring-what-you-speak), in every genesis, naming the base and the space suite; 6: the [cut](#the-successor): list of entry ids of the space this one succeeds; 7: retired ([D106](../decisions.md#d106-succession-is-the-owners-and-carries-what-the-cut-holds)); 8: judged with: list of `{1: identity id, 2: list of entry ids}`, the identity logs the [state at the cut](#the-successor) was judged with; 9: fresh start (bool). Fields 3, 4, 6 and 8 are all there or none is; a `start` with some of them is malformed ([D168](../decisions.md#d168-twelve-wire-readings)). Genesis only, and exactly one. |
| 2 | `add_member` | 1: identity id; 2: role; 3: agent of: the identity this member acts for ([apps.md](apps.md#agents-normative-where-marked)), display only; absent for a member who is no agent. |
| 3 | | not used |
| 4 | `leave` | none |
| 5 | `rotate` | 1: list of `{1: epoch id, 2: key}`: the keys of every epoch this one supersedes ([Distribution](#distribution)) |
| 6 | | retired ([D111](../decisions.md#d111-history-is-always-shared-within-a-space)) |
| 7 | `keep` | 1: a signing key of the author, removed or about to be, other than the one that signs the entry (one for that key keeps nothing), named as the space's suite names a key: in space suite 1, the 32-byte space key; 2: list of entry ids by that key ([Authors](#authors)); 3: reviewed (bool): the person has looked at this key's work in this space, as far as this device held it ([After a loss](#after-a-loss-the-person-reviews-each-space)); 4: alone (bool): keeps the listed entries only, and nothing they build on ([D338](../decisions.md#d338-a-group-outlives-the-phone-that-started-it)); 5: left out: list of ids of entries by that key that the review left out, only beside field 3 true, and malformed without it. It is for display and for the review, and makes nothing valid or invalid ([D347](../decisions.md#d347-three-gaps-after-a-lost-phone)) |
| 8 | `succeed` | 1: id of the successor space ([Succession](#succession)); 2: left out: the identity ids of members the successor does not name, display only, the empty list if it leaves out nobody; 3: retired; 4: the sealed id of the successor's genesis, so that a member who cannot open it can still find it ([Following](#following)); 5: the new owner, where the space is handed on: the identity id of the owner the successor's genesis names, or the empty byte string if it names none; left out where the owner stays the same, and malformed if it is the writer's own id ([D334](../decisions.md#d334-a-group-change-survives-the-device-that-made-it)). The owner only. Never in a genesis. |
| 9 | | retired ([D112](../decisions.md#d112-a-base-changes-by-succession-in-a-space-by-root-replacement-in-an-identity)) |

**A space's base** is the one its genesis names, in `start` field 5
([evolution.md](evolution.md#declaring-what-you-speak)), for as long as the
space lasts. Every genesis names one, the
[zero base](evolution.md#the-base-is-frozen) until the freeze, and a
genesis whose `start` has no field 5 is malformed, and a device rejects it.

**A space's suite** is the space suite that record names in its field 3:
how the space's entries are signed and checked
([suites/space-1.md](../suites/space-1.md) is space suite 1). Every
genesis names one, and a genesis whose protocol record has no field 3 is
malformed, and a device rejects it. A space whose suite the device's
software does not read is held unjudged, as one of a base it does not know
is ([evolution.md](evolution.md#a-space-suite-a-device-does-not-know)).

Nothing in a space changes its base or its suite: a space moves to a new
one by [succession](#uses), and members whose software does not know the
new one stay in the old space ([Following](#following)).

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
  removed stay: the entry that added them was witnessed, or is
  [kept at once](#after-a-loss-the-person-reviews-each-space) with the
  removal. Software MUST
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
it. A space with no owner never ends.

- **Closed.** An entry that descends from the `succeed` that ended the
  space is invalid: the space is closed. Software writes nothing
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
  bytes, **stands**, unless a [suite move](#moving-to-a-stronger-suite)
  stands over them.
- **Not sent until the space is known to be open.** A device MUST reconcile
  a space with a peer before it sends anyone a `succeed` for it: any holder
  of it, a host included. Where holders exist and none can be reached, it
  waits and tells its person why; where nobody else holds the space, there
  is nothing to check and it goes on ([D175](../decisions.md#d175-six-space-readings)). If the
  space has ended meanwhile, it discards its own `succeed` and successor
  unsent, follows, and does again there what they were for. So a device that
  was away does not unseat what everyone has moved to. A
  [suite move](#moving-to-a-stronger-suite) is the exception: it goes ahead
  from the space the device holds, whatever has ended it meanwhile, since
  once the old suite can be forged a forger can always have ended it first.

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
- the cut, field 8's items (by identity id) and each item's entry ids are
  written in ascending order of their bytes, with none twice; a `start`
  with any of them in another order is malformed
  ([D307](../decisions.md#d307-readings-from-vector-round-1217v));
- field 9 marks a **fresh start**: nothing the successor does not carry is
  to follow it, so software offers to send none of it again
  ([below](#what-the-successor-does-not-carry)), and nothing deleted comes
  along: its initial state is the state at the cut without every node
  deleted or [taken down](state.md#what-the-owner-takes-down) there and
  everything beneath one, so that whoever is added afterwards sees only what was
  current. What was deleted cannot be restored in the successor; the
  members who had the old space keep it as it was
  ([D294](../decisions.md#d294-a-fresh-start-leaves-deleted-things-behind));
- its members, roles, base and suite are whatever its genesis says.

**The initial state** is one [blob](blobs.md) of the canonical state's
encoding ([state.md](state.md#canonical-state)), sealed with the
[convergence secret](blobs.md#encryption) of the successor's first epoch,
the one its genesis starts.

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
   that identity as its owner, and a valid `succeed` that names it names no
   new owner (field 5);
2. the genesis names the old space, and its cut is in the causal past of
   some valid `succeed` that names it, or the successor is a
   [suite move](#moving-to-a-stronger-suite), which needs no `succeed`
   ([D190](../decisions.md#d190-a-space-moves-to-a-stronger-suite-by-its-genesis));
3. its initial state is the old space's state at the cut, as the device
   computes it, and, of a fresh start, that state without the nodes deleted
   there ([D294](../decisions.md#d294-a-fresh-start-leaves-deleted-things-behind)); and
4. the genesis names this member.

Following is not a new acceptance ([Holding a space](#holding-a-space)): the
person accepted this owner's space, and this is that space going on. The
device holds the successor, and writes there from then on. What it had
written that the successor does not carry
[stays in the old space](#what-the-successor-does-not-carry). To everyone
who follows, nothing has happened except what the owner changed.

**The trail.** A `succeed`, each entry of its author's that witnesses it or
keeps it, and the sealed genesis of the successor it names are kept by every device that holds
either space, for as long as it holds the later one, and are given with the
old space's set to any member of the old space. So is the sealed genesis of
a [suite move](#moving-to-a-stronger-suite), whether or not a `succeed`
names it. So a member who returns
after any number of successions can walk from the space it holds to the one
that stands. It checks each succession on the way against the space before
it, and writes only in the last.

Otherwise:

- **Left out.** A member the genesis does not name has been removed. The
  `succeed` says who was left out (field 2), and a member who can open no
  wrap of the successor's genesis has been left out whatever it says: it
  finds that sealed genesis in the trail by the sealed id the `succeed`
  names (field 4), and tries its wraps
  ([D174](../decisions.md#d174-a-succeed-names-its-genesiss-sealed-id)). Their
  software MUST tell them. They keep the old space as it was
  ([What a member left out keeps](#what-a-member-left-out-keeps)).
- **Handed on.** A successor with any other owner, or with none, is the
  owner handing the space on, and its `succeed` says so, naming the new
  owner (field 5). Software does not follow it on its own. It
  shows it as an offer, "Ana handed Garden club to Ben", which the person
  accepts or declines like any offer of a space. The old space is closed
  either way. An owner hands a space on only to a member who agrees: the
  owner's software asks the member, who is shown what it means ("Ana wants
  to hand Garden club to you. You would look after it. Take it on?"); on
  their yes, the member's device makes the successor, of which they are
  the owner, naming every member of the old space who has not left, at
  their role, and the old owner as an admin; everyone, the old owner
  included, is offered it as any space handed on
  ([D311](../decisions.md#d311-rulings-of-2026-12-18)). The device the owner asked from
  then writes the `succeed` naming it, once it is on, and no other device of
  theirs does, so that a stolen phone's ask is not carried out by the laptop
  at home
  ([D349](../decisions.md#d349-the-device-that-asked-hands-the-group-on)).
  Nobody becomes an owner without agreeing ([D293](../decisions.md#d293-an-owner-hands-a-group-on-to-a-member-who-agrees)).
  The owner's software asks by field 4 of the member's
  [member node](profiles.md#group), which every member's device holds: the
  ask is seen by the group, which has to learn the new owner anyway, and
  is in most cases talked over first. A member's no is kept on all their
  own devices, as the journal setting `take on: declined`
  ([profiles.md](profiles.md#journal-settings)), and the owner is not told; on a yes the member's device puts
  the successor's sealed genesis in the group's set, where that
  device of the owner's finds it and writes the `succeed` ([D298](../decisions.md#d298-readings-from-node-round-1217f)).
  An owner may hand a space on and **step out**: its ask says so, the
  member's device names every member who has not left but the owner, and
  answers under the ask with the successor's id and its genesis's sealed
  id, since the owner, named nowhere in it, cannot open it. The device the
  owner asked from writes the `succeed` naming it, itself left out, on that answer.
  A member's device offers a successor handed on that names the old owner
  nowhere only where the old space holds the owner's ask, saying it steps
  out, to the successor's maker, and that maker is its owner; anything
  else is not what it says.
- **Not what it says.** A device follows nothing that fails 2 or 3, and
  neither follows nor offers a successor whose owner is not the one its
  `succeed` says: the new owner of field 5, or the old owner where there is
  no field 5. It
  tells its person that the space has ended, and that what was put in its
  place does not match it.
- **Cannot be checked.** The trail tells a device where a space is now. It
  cannot check 2 or 3 for a succession whose old space it cannot get in
  full. Then it does not follow on its own: it shows the space as it is now
  as an offer, and says that it could not be checked. A
  [light holder](state.md#light-holders) fetches the old space's full
  history from a full holder and computes the state at the cut, as it does
  whenever its checkpoint is not enough.
- **A base or a suite it does not know.** A device does not follow a
  successor whose genesis names a base, or a space suite, its software
  does not know, since it cannot check it
  ([evolution.md](evolution.md#a-base-a-device-does-not-know)). It tells
  its person what it knows, "This app can't follow Garden club: it uses a
  format this app doesn't read", and keeps the old space, closed, as it
  was. A device whose software reads them follows as above.
- **A frozen owner.** A device does not follow, on its own, a succession
  written by an owner it knows to be [frozen](identity.md#frozen-identities):
  nobody can say whose hands that owner's keys are in. It shows it as it
  shows a space handed on. A device that had already followed stays where it
  is, and tells its person.

A device can learn that the successor it followed no longer stands, because
another now does, or because the `succeed` that named it
[stopped counting](#a-succession-by-a-device-that-is-later-removed). It then
follows the one that stands, or returns to the old space if none does. What
it wrote in the meantime stays where it wrote it, and is shown as any work
a successor did not carry ([below](#what-the-successor-does-not-carry)).

### What comes across

- **State.** Everything in the old space's state at the cut, under the same
  node ids. A member who does not hold the old space cannot check it: what
  such a member sees there was put there by the successor's creator, and
  software shows it as carried over, with the authors the state names.
- **Content.** A [blob reference](blobs.md#references) carries its own key,
  so the references in the initial state still open the chunks they named.
  No content is encrypted or sent again. The old space's chunks serve the
  successor where they are: on a device, as the successor's own; at a host,
  in the one set it keeps of the person's pieces
  ([hosts.md](hosts.md#storage)).
- **Reach.** The reach nodes in the initial state are the old space's, for
  the members the successor names. Their tokens serve the successor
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
  shown as history. Members added to the successor later read only the
  successor: the old space's keys are not passed on. Added to a
  [fresh start](#the-successor), which carries nothing deleted, that is how
  someone is given a space's present without its past ([Uses](#uses)).

### What the successor does not carry

The successor carries what the state at the cut holds: the entries in the
cut's causal past that were valid, and accepted for state, as the genesis
pins them. Every other valid entry of the old space is not part of it. Most
were written by someone who had not yet seen the succession. A few are in
the cut's causal past and did not yet count when the cut was judged, such as
an entry by a device whose addition to its identity the writer had not yet
received.

No rule moves such an entry: only someone who holds both spaces could check
where it came from. **It stays in the old space**, valid there, kept as the
old space's history is kept
([D106](../decisions.md#d106-succession-is-the-owners-and-carries-what-the-cut-holds)).
Nothing is posted again on its own. Software shows each person what of their
own work the successor did not carry, "2 messages you wrote were not carried
into Garden club", and they may send it again: a new entry in the successor,
written now, like any other they write there. Software MUST NOT send another
member's work again: it would be the sender's own words. A successor that is
a fresh start shows none of this.

**What a device says again.** Some of what the person said in the old space
after the cut concerns only themselves, and their device says it again in
the successor when it follows, as its own new entry:

- **A no.** Where the person said no to naming their hosts, or took one
  out, after the cut, their device sets the successor's list as the old
  one stands, empty or without the hosts the record takes out, with its
  `no record` ([hosts.md](hosts.md#telling-others-where-to-reach-you)),
  unless the successor's list says so already or a yes has cleared the
  record since.
- **A leave.** A member who had left, and whose device still holds the
  space, says so again with a new `leave`.

Nothing else is said again. An addition made after the cut is shown to
whoever made it, who makes it again or not: the owner may just have left
that person out. A succession that did not stand is shown to the owner, who
does again what it was for. A `keep` and a `rotate` concerned the old
space, and stay there.

### A succession by a device that is later removed

A person removes someone from a group on their phone, and a year later loses
the phone. The change stands, and so does everything the members wrote since.
A `succeed`, and the genesis of the successor it names, are witnessed like
any entry ([Authors](#authors)), and only a hand-on, which gives the space
to someone else, has to be confirmed on purpose
([D334](../decisions.md#d334-a-group-change-survives-the-device-that-made-it)).

- **The person's other devices vouch for it.** Nothing is written in a space
  that has ended, so nothing would build on the `succeed` by itself. A
  device that holds both spaces of a succession another of its person's
  devices made, follows it, and finds the `succeed` or the genesis not yet
  witnessed, MUST write an empty entry with the `succeed` as its parent, in
  the old space, and one with the valid heads as its parents in the
  successor. The one in the old space is not valid as an entry there, the
  space being closed, and witnesses all the same. It asks nobody. It does
  this when it follows, and when it first holds both, so that a phone set
  up from the recovery words vouches for what the old phone did before the
  old phone is removed. It writes neither for a succession it does not
  follow, whatever the reason.
- **What nothing vouched for waits for the review.** Where the person has no
  other device, or none that heard of the change before the device was
  removed, the succession does not count until the person's
  [review](#after-a-loss-the-person-reviews-each-space) keeps it. After a
  recovery by guardians, which keeps none of their keys, that is every
  succession they made that no `keep` covers.
  The review shows it by what it did: "Your lost phone removed Cy from
  Garden club." Keeping it, by itself or with **Keep all**, writes a `keep`
  for the `succeed` in the old space and one for the genesis in the
  successor, both at once. Such a `keep` covers all that an entry builds
  on, so this also keeps what the device wrote in the old space before it,
  which the successor carries, and software says so. "Not me from here" on the
  succession, or on anything it builds on, leaves it out: the old space
  stands, and software says that too. Of the successor, only the members the
  lost device added after its genesis are kept at once, which does not make
  the genesis count.
- **Where the group has moved on, the old change is left out**
  ([D347](../decisions.md#d347-three-gaps-after-a-lost-phone)). While the
  change waited, the person may have made it again on another device, or made
  another. If both counted, the one with the smaller id would stand, and
  everyone could be moved back. So where another succession of the old space
  by its owner counts when the person reviews, software does not offer to
  keep the one that waits, and **Keep all** keeps what the key wrote before
  it and names its `succeed` in field 5. It writes nothing in that
  successor, which is not listed for review, and what was written there is
  shown as work not carried. Software says what was left out: "Your lost
  phone also removed Cy from Garden club. The group has changed since, so
  that was left out." The person makes it again if they still want it. A
  hand-on is not covered by this: it still waits for its own yes.
- **Until the review, the members are back in the old space**, whoever was
  left out of the successor among them, and what they wrote in the successor
  is shown as work not carried. Once the succession is kept, devices move
  again, and all of it counts as before. So software puts a space with a
  succession that waits first in the list of those to review, and says that
  the group waits for it.
- **A change the person did not make can be undone.** A thief who holds a
  device can make a change that the person's other devices then vouch for.
  When a device is removed as lost, software shows the person each
  succession of its that stands, latest first by when this device first saw
  it, and after a recovery by guardians each it kept with a `keep` written
  again (below) and each the review kept: "Your lost phone removed Cy from
  Garden club. Undo, if this wasn't you." Nothing is asked or held back
  meanwhile, and the list stays until the person dismisses it
  ([D84](../decisions.md#d84-after-a-recovery-a-kept-group-change-is-shown-to-undo)).
  Undo is the owner putting it right in the successor, which is still
  theirs: a removal by succeeding again with whoever was dropped added back,
  a role change by changing it back.
- **A hand-on is confirmed on purpose.** It cannot be undone that way, since
  the new owner holds the space, and only they can hand it back. A person
  with other devices is shown there what one of them did: "Your phone handed
  Garden club to Ben." When they confirm it, that device writes a `keep` for
  the `succeed`, and from then on it stands whatever becomes of the device
  that made it. Software MUST NOT write that `keep` without its person's
  word on that hand-on, never with **Keep all**; where several wait, it shows
  each, and an OK keeps those the person was shown and no other. Retiring the
  device keeps it, with the rest of its work. A lost device's hand-on that
  nothing keeps falls: the space is open again under its old owner, those
  who took up the new owner's space are told that the offer no longer stands,
  and the person is shown it by itself, "Your lost phone handed Garden club
  to Ben. That was undone. Was it you?", so that they confirm it then or
  leave it.
- **After a recovery that no device survived**, a `keep` that another of the
  old devices wrote before the loss, for a hand-on the person confirmed or
  for a retired device's work, is the person's work like any other: the new
  device writes it again, the same `keep` for the same key and entries, for
  each removed key it names other than the one that signed it. It does not
  keep the entry that carries it, which would keep that device's own past
  with it; and a `keep` a removed device wrote of its own work it does not
  write again. A `keep` marked reviewed is written again marked reviewed
  ([D229](../decisions.md#d229-a-reviewed-keep-is-copied-as-reviewed-and-a-reviewed-succession-is-listed-to-undo)).
  A thief holding two of the devices could have handed a space on with one
  and confirmed it on the other, so a hand-on kept so is listed with the
  changes above, and software says that only the new owner can hand it back.

A `keep` for a `succeed` is written with the `succeed` as its parent. It is
not valid as an entry there, the space being closed, and counts all the
same. It travels with the [trail](#following), as an entry that witnesses
the `succeed` does.

If a `succeed` stops counting, the old space was never closed, and the
devices that followed it return; what they wrote in the successor is
shown as work not carried. A `keep` that arrives, or that this device
writes, after that raises the succession again, and devices move as
before. That is also why a new entry never has an
invalid entry as a parent ([Entries](#entries-and-sealed-entries)), but for
such a `keep`: work built on a `succeed` that did not count would be
closed with everything else if it came to count later.

**Work a successor already carried.** The state at the cut is fixed, so an
entry that was valid then and is void now, because its key was removed
after the succession, stays in the successor's state. Software that removes
a key shows the person what that device wrote that a successor carried, and
offers to delete it there.

### Moving to a stronger suite

A space moves to another [space suite](evolution.md#declaring-what-you-speak)
by succession: the owner succeeds it with a genesis that names the new suite
and changes nothing else that need not change. Call it a **suite move**
when the new suite's document lists the old space's suite among those it
replaces; a succession into any other suite is an ordinary one. Once the
old suite can be forged, whoever forges it can write anything in the old
space, as anyone, with any parents, so nothing about a move rests on what
the old space holds ([D190](../decisions.md#d190-a-space-moves-to-a-stronger-suite-by-its-genesis)):

- **Decided by its genesis.** A successor whose genesis counts in its own
  space, was written by the old space's owner, and names a suite this
  device's software has, whose document lists the old suite, ends the old
  space, whether or not a `succeed` names it. The owner still writes
  `succeed` in the old space, so that the trail leads there. The move
  voids nothing in the old space: the `succeed`, while it counts, closes
  what descends from it, as any does. What anyone writes there afterwards
  is carried nowhere and changes no successor.
- **It stands over every successor named in the old suite.** Of several
  suite moves of one space, the one with the smallest id stands.
- **What leads to a move stands.** Of the other successors of a space, one
  from which a suite move descends stands over those from which none does,
  counting only successions a device follows on its own: written by the
  owner, and naming the owner as owner. So a rival named in an older space
  cannot unseat the chain a move rests on, and a member who returns after
  years walks to the move. A space handed on does not count: a forger could
  hand an old space to an identity of its own, which could then really
  move it.
- **A device that followed a move does not go back** to any space before
  it, whatever arrives there afterwards. A move falls only as any
  succession by a lost device can, when the key that wrote its genesis
  is removed and nothing [witnessed or kept](#a-succession-by-a-device-that-is-later-removed)
  it; both are written in the successor, in the new suite.
- **What a move carries.** Its members are every member of the old space
  who has not left, each with their role. Its cut is the latest valid
  entries of the old space that neither hold a `succeed` nor descend from
  one, so a move written after something ended the space carries what
  came before the ending, and not the ending.
- **A successor known only by its genesis**, as a trail carries it, does
  not lead to a move for a device that does not hold that space: it
  cannot see what descends from it. Once it holds it, it judges again
  ([D210](../decisions.md#d210-three-readings-of-suite-moves)).
- **A suite the device does not have counts for nothing**, so a rival
  "move" into a suite document the forger wrote itself is no move. A
  "move" into a suite that does not list the old one is an ordinary
  succession, which needs a `succeed` in the old space's own suite: there
  is no moving back to a weaker suite.

It protects only what was written before the old suite was forged in this
space. Only someone who holds the space's keys can forge there: a member,
or someone who once was or who took a member's device. So a space moves
before such a person is likely to have both a quantum computer and a
reason to turn it on this space, not when Ed25519 falls somewhere
([D193](../decisions.md#d193-what-stays-classical)). It does not protect a device whose
software lacks the new suite, a member left out of the move, who never sees
it, nor a hand-on made in the old suite before the move.

### A member who can no longer be trusted

A [frozen](identity.md#frozen-identities) identity's keys may be in someone
else's hands for good. Nothing in a space is undone because of it: what the
identity wrote before its cut stands, and nothing after counts
([Authors](#authors)). The rest of it is cut off by other means:

- devices open no session with it
  ([identity.md](identity.md#frozen-identities));
- writers leave it out when the space's keys next change, as they do a
  member who left ([When to rotate](#when-to-rotate)). From then on they use
  no epoch it starts, and wrap for no one it adds whom their device did not
  already hold as a member when it learned of the freeze: a frozen admin's
  keys can still add someone, with old parents, and nothing in the entries
  tells that from an addition made in good time. Such an addition stays
  valid; the writer only keeps the key from it, as it may
  ([D145](../decisions.md#d145-an-epoch-is-a-suggestion-a-succession-is-a-lock)).
  A device that first holds the space after it learned of the freeze
  holds as members, for this, those wrapped in the first epoch it opens
  there, whom a writer already trusted. This is for frozen identities
  only: a contest is settled by the guardians' recovery, which voids what
  the thief added
  ([D146](../decisions.md#d146-an-ambiguous-identity-is-a-non-member-from-its-cut)).
  The owner decides whom to carry when succeeding the space. So the
  frozen identity reads nothing more, unless a writer who has not learned
  of the freeze lets it;
- the owner succeeds the space without it. Software MUST tell the owner as
  soon as it learns of the freeze, and shows the members the frozen member
  added, so that they can be checked. Only a succession stops a stolen key
  nobody removed from writing with old parents, before the cut.

Where the frozen identity is the owner, or the space has no owner, there is
no one to do the last. The other members are told, and any of them can
start again ([Uses](#uses)).

### What a member left out keeps

Every key it held, and everything written under those keys that it can still
get. It cannot read the successor. You cannot unshare what was shared.

It can also go on writing in the old space, with old parents, entries that
are valid there. They reach no one: they are not in the old space's
history, and the successor does not have their author.

### Uses

- **Remove someone, or lower a role.** The owner succeeds the space with a
  genesis that leaves them out, or names them with the lower role. Everyone
  else's devices follow.
- **Start fresh, or bound history.** The owner of a files space or of a
  group succeeds the space, marking the successor a fresh start if nothing
  but its cut is to come along. New devices start from the successor's
  genesis. The old space can be archived to a host or dropped. A
  relationship is never succeeded, and its history, between two people,
  grows slowly ([later.md](../later.md#ending-a-space-with-no-owner)).
- **Add someone without the past.** Within a space every member reads its
  whole history ([Distribution](#distribution)). To give someone the
  present and not the past, the owner succeeds the space as a fresh start
  and adds them to the successor, which starts from what was current at
  the cut, nothing deleted. They read only the successor.
- **Move to a new base, or a new suite.** The owner succeeds the space
  with a genesis that names the new base, or the new space suite, in
  `start` field 5. Members whose software knows it follow; the others
  cannot, are told so, and keep the old space, closed
  ([Following](#following)). A move to a suite that replaces the old one is
  a [suite move](#moving-to-a-stronger-suite).
- **Starting again without the owner.** Any member can copy what they hold
  of a space's state into a new space, with whoever will join. That is a new
  space, offered like any other, and it succeeds nothing. Members who want
  something the owner will not do, or whose owner is gone, part this way; it
  is not decided by a rule.

## Epochs

Each epoch is a random 32-byte key.

**An epoch is a suggestion, not a lock.** An entry's parents are any
entries its writer holds and can open, from any epochs, and whether an
entry is [valid](#which-entries-are-valid) never depends on the epoch it
is under. A writer that leaves a `rotate` out of its parents writes under
the epoch before it, and the first entry that descends from both is under
the newer epoch again. Building on the newest epoch is in every member's
interest, and the rules below say when a writer starts one; leaving
someone out of an epoch is a choice made by the devices that know a reason
for it. Only a [succession](#succession) keeps a member out
([D145](../decisions.md#d145-an-epoch-is-a-suggestion-a-succession-is-a-lock)).

### Distribution

Every member reads a space's whole history, from its genesis on
([D111](../decisions.md#d111-history-is-always-shared-within-a-space)).
The state is computed from every entry, so a member who could not open the
earlier ones could neither compute the present nor check the genesis. Someone who is to have the present without
the past is added to a successor marked a fresh start instead ([Uses](#uses)). Whenever a
person adds someone to a space, their software MUST tell them, in the
step that adds, that whoever is added reads everything it ever held, what
was changed or deleted too
([D241](../decisions.md#d241-adding-someone-warns-that-they-read-the-whole-history)).
It is a note in that step, in calm words, not a separate question
([D254](../decisions.md#d254-the-history-note-is-shown-on-every-add-as-a-calm-note)).

Each entry is encrypted under the current epoch in its causal past, except
that an entry that starts a new epoch (a genesis, or one that carries
`rotate`) is encrypted under the epoch it starts.

An entry distributes an epoch key by carrying, in sealed-entry field 4, one
[sealed record](crypto.md#sealing) per recipient, made with that recipient
identity's current encryption key and the context `"space key" || epoch id`.
The list is in random order and names no recipients; each recipient tries
each record. The entry's field 8 binds the list.

- **Genesis** starts epoch 0, wrapped for every member it names.
- **`add_member`** wraps the current epoch key for the new member.
- **`rotate`** starts a new epoch, wrapped for every member who has not
  left, and whom the writer does not know to be frozen or
  [contested](identity.md#contested-identities), except anyone a frozen
  member added whom the writer's device did not hold as a member when it
  learned of the freeze ([below](#a-member-who-can-no-longer-be-trusted)). Its field 1 MUST
  carry the key of every epoch it supersedes, that is, every epoch current
  in its causal past. A member holding the latest key can therefore walk
  back to every earlier one, across concurrent branches, to the genesis.

#### The keys a writer knew

A wrap does not say which of a member's keys it was made for, and its writer
may not have heard that the member has replaced that key, as they do when they
lose a phone. So an entry that carries wraps says in its own field 10 which keys
its writer knew
([D354](../decisions.md#d354-a-key-change-says-which-keys-it-knew)). Each
item is the first 8 bytes of the [fingerprint](crypto.md#fingerprints) of an
identity's current encryption key, as the writer held that identity's log:

- **an entry that starts an epoch** lists one for every member who has not left
  and whose log gives one (a [frozen](identity.md#contested-identities) identity
  has none), its writer and whoever it adds among them, and those it wraps
  nothing for too. So the list does not show who was left out;
- **any other entry with wraps**, which is an `add_member`, lists one for each
  person it wraps the key for.

Items are in ascending order, each once, and name nobody. An entry whose
field 10 is not so, or that has one and no field 8, is malformed. A writer MUST
write it. An entry with a field 8 and no field 10 was written before D354: it is
no less valid, and says nothing of what its writer knew. Field 10 is inside
the encryption, so a host sees nothing of it, and it makes no entry valid or
invalid. What it is for is [when to rotate](#when-to-rotate).

#### How many members fit

A wrap is about 1.2 KB, and an entry is at most 256 KiB, so a space whose
epochs are wrapped this way holds at most about 175 members. Larger groups
need the key tree described in [later.md](../later.md#large-groups).

Software refuses an `add_member` after which one of these would not fit in
256 KiB:

- the next rotation, so that nobody is added only to be locked out
  ([D175](../decisions.md#d175-six-space-readings));
- the genesis of a [successor](#the-successor) naming every member who has
  not left and whoever is being added, with all it must say of them: a wrap,
  an `add_member` and what the profile has its owner set again for each, and
  the identity logs it is judged with, those of authors who are members no
  longer among them. Without a successor nobody can be removed, no role
  lowered, and the space neither handed on nor moved to a stronger suite
  ([D345](../decisions.md#d345-nobody-is-added-to-a-group-too-large-to-remove-anyone-from)).

The second is the larger, at about 1.4 KB a member. It depends on the space,
since names and past members take room, so software works it out for the space
as it is, and keeps some room to spare: two admins may add someone at the
same time. A space is not started with more people than that either. This is
the writer's rule, not one of validity. A space that is over the size already
goes on as before, and takes nobody new. Where a removal does not fit,
software says so, and that it would with more people left out at once.

### When to rotate

A writer MUST rotate, in the same entry as or before its next write, when,
since the current epoch reached it:

- a member identity's encryption key changed, as it does when one of its
  devices is removed. Where the entries say which keys their writers knew, that
  decides it ([below](#a-key-its-writer-had-not-heard-was-replaced));
- the writer learned that a member is frozen; or
- the writer learned that a member is contested. For this one it does not
  wait for its next write: it rotates at once, in an entry of its own
  ([A contest](#a-contest)), unless it has already written one since,
  which then started the epoch ([D175](../decisions.md#d175-six-space-readings)).

**Since the epoch reached it** is each device's own account. Nothing in a
space says whom an epoch was wrapped for.
An epoch reaches a device when the device first holds its key. So a device
keeps, with each epoch, what it held then: each member's encryption key, and
whom it knew to be frozen or contested. A member who was added by the entry that started
the epoch, or by one that descends from it, joins the record with the first
key the device holds for them: their `add_member` gave them the key; so does a
device of their own, whose identity's key it was wrapped for there: their
addition is no reason for it to start an epoch. Any
other member the record has no key for was a member when the epoch started
and may not have been wrapped for: one whose identity log the device did not
yet hold, or whose `leave` has since stopped counting. For them the record
says so, and the first key the device holds for them is a change. The device
keeps that record as it keeps the space, and compares. A device with no
record, such as one that has just been added, takes the epoch to have
reached it now. Two devices can therefore rotate for the same change, when
each saw it after the epoch and no entry says that the epoch's writer knew; that
costs wraps and nothing else.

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

A writer does not encrypt under an epoch started by a member it would leave
out. It rotates. Nor does a writer start an epoch while it does not hold the
identity log, or the encryption key, of a member it would wrap: one started
then leaves them out by mistake, and nothing answers their notice by itself
([D144](../decisions.md#d144-a-member-locked-out-of-an-epoch-says-so-and-a-person-answers)).
It gets the log first, from the devices it is in touch with that hold the
space, and its write waits with the rotation ([D326](../decisions.md#d326-readings-from-node-round-1220d)).

#### A key its writer had not heard was replaced

Ben loses a phone and removes it. Ana hears of it. Cy has not, and starts an
epoch for a reason of his own, wrapped for the key of Ben's that the lost phone
holds. It reaches Ana after she heard, so by her own account nothing has
changed since. The entry says otherwise. For each member who has not left, and
whom it would not leave out, a device compares the
[keys the writers knew](#the-keys-a-writer-knew), in the valid entries it holds
that carry wraps of the current epoch, with that member's identity log:

- **An encryption key of theirs that is not their current one is listed**: a
  writer MUST rotate, in the same entry as or before its next write. It
  does not matter whether the entry that set that key counts: a key set by a
  device since removed is one more that its finder holds.
- **Their current key is listed, and no other of theirs**: the epoch is right
  for them, whenever the device heard of the key.
- **Neither is listed**: the writer may know a newer key than the device does,
  or the entry says nothing. The device goes by its own account, as above, and
  by the member's log once it holds more of it.

So this too is the same on every device that holds the same entries and logs,
and it needs nobody to be online. It ends by itself: the epoch that answers it
lists the new key.

#### A contest

A contested identity's words are in two people's hands, and either can
open the recovery wrap of its current encryption key, so whatever is
wrapped for it may be read by a thief. It is treated as a non-member
([identity.md](identity.md#contested-identities)), and so is wrapped in no
epoch. A writer that learns a member is contested therefore starts a new
epoch at once, leaving them out, so that nothing written after reaches
them. The contest ends only by a
[recovery](identity.md#what-a-recovery-does), which sets a new encryption
key; that change calls for a new epoch, which wraps the member again. A
device can learn of a contest after its end has reached others, as when a
copy of the log is carried by hand, so the rotation out is bounded:

- A writer rotates a contested member out only if the current epoch may
  still wrap them: by its record, the epoch reached it before it knew of
  the contest. A device whose current epoch it started knowing of the
  contest, its own or another's, does nothing.
- Where that epoch was started by another device, the writer first asks
  that device for the member's identity log, which it holds as a device of
  a member of the space, and takes what it is given. It asks over a
  session already open, or, when there is none, tries to open one where
  [Holding a space](#holding-a-space) allows a direct session: with a
  device of its own person's, or of a trusted contact who trusts it back.
  Any other device counts as one that cannot be reached: a host's
  rendezvous joins only trusted contacts ([hosts.md](hosts.md#rendezvous)),
  and a member connected to both carries what it holds, not a question. A
  device that wrapped the member
  may have seen the contest end. If the member is still contested once the
  writer holds that, or that device cannot be reached, the writer rotates.
- Nothing in an epoch says whom it left out. A device that learns of the
  contest after another's rotation out reached it may rotate too, once, as
  for any change it saw after the epoch: that costs wraps and nothing else.

So each device rotates at most once out and once back in for one contest,
and several devices that learn of it at the same time each rotate once and
stop. A writer's other writes in the space do not wait for the rotation.

#### A member who cannot open an epoch

Wraps name no one, so only the member left out of an epoch can tell that
they were: by mistake, because a writer took them for frozen or contested,
or on purpose. A device is **locked out** of an epoch when it holds a
sealed entry under that epoch that carries wraps, none of which gives it a
key with the epoch's id, and it holds no key of the epoch nor of one that
supersedes it, judged once it has finished reconciling the space with a
peer, so that a key still on its way is not taken for one withheld
([D175](../decisions.md#d175-six-space-readings)), and, after that, its own
person's identity log, with that peer and with the person's own devices it is
in touch with, or has waited a while for them: the epoch may be wrapped for a
key that log has yet to bring. A device that said it was locked out sooner
would witness, with that entry, what a thief wrote with a device since
removed. The sealed genesis of another space, which this one's set keeps for
whoever [follows](#following), is under no epoch of this one: a device leaves
out one that a `succeed` of the owner's names by its sealed id, whether that
`succeed` counts or not. An owner who has asked a member to take the space
on, stepping out, leaves out the one that member's answer names too. From
outside, the entry that starts an epoch and an
`add_member` under it look alike, and either will do. Then:

- **The person is told**, by their own software: which space, and since
  when. This is a MUST.
- **Their device says so in the space**: it sets field 3 of its person's
  [reach node](profiles.md#reach) to the epoch's id, writing under the
  newest epoch it holds, with the parents it can open. Any member may
  write their own reach node, and an entry with old parents is
  [valid](#which-entries-are-valid). It names the last such epoch it received, and
  clears the field once no epoch it names is still unopened. Two devices of
  one person may set different values; each is a notice of its own.
- **A person answers, not software.** Software shows the notice to its
  person in every space they are a member of, the owner first, with who
  started the epoch it names and when, and offers to answer it only where
  the person may write `rotate`; a reader can tell a writer. It MUST NOT
  rotate for a
  notice without its person's yes. A yes is an ordinary `rotate`, which
  wraps every member who has not left and whom the writer does not know to
  be frozen or contested; for a member it knows to be one of those,
  software says so and offers no rotation.
- **A repeat is seen.** The owner, who can leave a member out by
  [succession](#a-member-who-can-no-longer-be-trusted), sees each notice,
  and who started each epoch it names.

Nothing answers a notice by itself, so a notice cannot make devices rotate
over and over, and whoever answers learns that something went wrong
([D144](../decisions.md#d144-a-member-locked-out-of-an-epoch-says-so-and-a-person-answers)).

A writer MAY also rotate at any other time, for a reason of their own
person's, with or without a notice: a lost device they are unsure of is
one. Software offers it wherever its person may write `rotate`.

A locked-out member who may write `rotate` MAY start an epoch themselves,
on the entries they can open, wrapped as any `rotate` is, themselves
included: by their person's choice, never by software alone. It is two
concurrent epochs, and the next entry that descends from both is under
the later in log order ([Concurrent epochs](#concurrent-epochs)).

Nobody is removed within a space, so membership never forces a rotation. A
successor starts with keys of its own.

### Concurrent epochs

Concurrent rotations create several epochs. The **current epoch** is the one
started by the valid epoch-starting entry that is last in log order among
those with no epoch-starting descendants. Writers encrypt under the current
epoch. Readers keep every key they have received.

## Ephemeral messages

Typing indicators, presence, live cursors, and call signaling
([calls.md](calls.md)) are not entries. Only calls have a record in this
specification; the others are each application's to define. They are sent on the link's `ephemeral` service, labeled with the
space id, to members' online devices, and never stored. A member's device
that takes a live message for a space directly from another member's device
passes it on once to the devices of the space's other members it is in
session with, so that members who are not each other's contacts are reached
through a member connected to both, as what they write is
([D325](../decisions.md#d325-live-messages-reach-every-member)). A message
passed on names its sender and is never passed on again; a device takes each
message once, however many ways it came. A program's live message passed on
is `{1: the space's id, 2: the payload, 3: the sender's identity id}`
([apps.md](apps.md#the-application-interface)). A message on that service is
at most 192 bytes from another member's device, a contact's or not
([D325](../decisions.md#d325-live-messages-reach-every-member)), and 64 KiB from one of
the person's own; a longer one is malformed. Live data larger than that
goes on an application's own [stream](link.md#streams), and data that
should be kept goes in an entry ([D180](../decisions.md#d180-nine-calls-and-interface-readings)). A device MUST NOT
send ephemeral messages for a space to a device whose identity is not a
member.

## Holding a space

A device **holds** a space if it stores its sealed entries. Holders are:

- devices of member identities, which can read it;
- hosts granted storage by a member, which cannot.

Holders reconcile with [sync.md](sync.md).

A member **accepts** a space by writing any valid entry in it, usually its
reach node. Joining always writes one: the reach node where the person has
something to say there, and otherwise an entry with no ops, which changes
nothing in the state and tells every member, and the person's own devices,
that they joined
([D162](../decisions.md#d162-joining-always-writes-an-entry)). A person
who joins a space whose key has not reached them yet writes that entry as
soon as it opens; until then their account records the join ([D170](../decisions.md#d170-six-readings-from-the-node-round)). Being added is an offer, not consent: software shows "Ana added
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
([calls.md](calls.md#someone-only-offered-the-group)). The adder delivers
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

That goes for a successor too. Following accepts it as its owner made it,
and not being added to it again later. So a person who left Garden club after
it had gone on in a successor, and is added to that again, is asked. They are
asked on every device, also on one that was off meanwhile, follows only now,
and hears of the leave after that. The account's node such a device writes
[for the successor](profiles.md#account) names the space it came from
(field 4), and in a space the person has ever left such a node accepts
nothing. A device that knows of the leave does not write it.

**Sharing a space does not open a connection.** Sharing it is consent given by
whoever added the member and by the member who accepted, but it says nothing
about whom a person trusts ([contact.md](contact.md#who-a-person-knows)). So,
among accepted members:

- a device MAY open a link session directly only with a trusted contact who
  trusts it back, and that session may carry any set both are entitled to;
- other members reach each other through hosts, using each member's reach node
  ([profiles.md](profiles.md#reach)), which gives the others a delivery token
  for this space (a ticket to be heard, which fetches the space only for a
  current member, or where the owner
  [allowed](hosts.md#serving-a-spaces-members) it that space:
  [hosts.md](hosts.md#storage); where the host a member
  names is a device of their own, a member's device keeps a session there for
  the space, [D326](../decisions.md#d326-readings-from-node-round-1220d)), or through a member
  connected to both, which holds the space
  and so [passes on](sync.md#notices) what they write;
- member devices reconcile the identity logs of all of the space's members,
  from whoever they are connected to, so that authors can be checked and
  encryption key changes noticed.

A device MUST NOT use a session reached with delivery tokens to name any
space but those the tokens were given in, and the spaces that succeed them,
or to deliver anything about any other space. Two devices keep one session
([link.md](link.md#identity-binding)), so two members in session for one
space they share are reached for another on the same session: one asks
`connect` with that space's token at a host the other names there, on the
session it has with that host, and the other's device, agreeing as it would
to be relayed to ([hosts.md](hosts.md#rendezvous)), takes the session as
reached with that token too; so does the asker, once the host names that
device.

### Deleting a space

A person may delete an [application's space](apps.md): one that only they
are in, one they leave, and one that ended with nothing in its place here,
because they were taken out of it, say. It goes from every window at once,
can be brought back for some days, and is then erased from their devices
([D369](../decisions.md#d369-a-deleted-space-is-erased-after-a-wait)). It
reaches nobody else: each other member keeps what they have, and so does
someone who was in it once.

**The deletion** is a node in the person's [account](profiles.md#account)
(kind 23) that names the space, and those it
[succeeded](#succession). Of a space others are in, software writes it
and then leaves ([Members and roles](#members-and-roles)). Of one only the
person is in, that node is all it writes: no `leave`, since nobody is there
to be told. It **stands** for the spaces it names, and for each that succeeds
one of them, while:

- the node is neither deleted nor flagged
  [delete conflict](state.md#deletion-yields-to-concurrent-work);
- the person is not in the space with anyone else. They are not where they
  have left it, and have not [accepted](#holding-a-space) it again since,
  where it ended with nothing in its place here, or where every other member
  has left it. A device that does not hold the space takes it that they are
  not;
- no new offer of it waits for the person's answer: each
  [offer](profiles.md#relationship) of it that a contact makes is one the
  deletion lists (field 2), or the person has said no since.

It never stands for a space of any other profile: not the account, the
journal, the person's files, a relationship or a group, whatever wrote it.

If the person's laptop shares a list while their phone deletes it, the
deletion therefore does not stand, and the list is there. A device that holds
the space and finds for a day that the person is in it with someone else
deletes the deletion's node, so that all their devices agree, and the person
can leave it in the ordinary way. It waits that day because the `leave` that
goes with the deletion may still be on its way.

**While it stands**, no window or program shows the space, but for the list
of what was deleted, and nothing more is written in it. It is not renamed or
shared, no [copy](../basics/copies.md) of it is sent, and nothing is kept in
it; and what a program had asked about it, and the person not yet answered,
is answered no. The person's devices
that hold it go on exchanging it with each other, and keep its content as
they did before. A device that does not hold it does not take it, from
anyone. None of them gives a [host](hosts.md#letting-go) more of it, and none
tells one to let go of it yet.

**Each device counts its own days.** A device erases the space once the
deletion has stood there for as many days as its person's software waits. It
counts from when it first found it standing, by its own witness, never from a
time an entry gives. So a device that was off for a year waits as long as the
others did, from the day it learns of it. That is what protects a person
whose phone is stolen and used to delete everything: nothing the phone writes
shortens the wait on any other device. How many days is software's choice,
and MUST be at least 7. A device SHOULD count time as it sees it pass, and at
most a week between two looks at its clock, so that a clock that jumps years
ahead does not end a longer wait, and one set back does not start it again.
After a jump of more than a day, or back, it SHOULD erase nothing until the
clock has gone on steadily for a while, such as half an hour; and where the
clock is set right before then, it counts as if it had been right throughout.

**The days begin again.** They count for nothing on a device while the
account [waits for the person's
review](#after-a-loss-the-person-reviews-each-space) there, or their identity
is [contested or frozen](identity.md#contested-identities), and begin again
when that is over. A deletion by a removed device that no other device had
built on does not stand at all until the person's review keeps it.

**Bringing it back** is deleting the deletion's node, from any of the
person's devices. What comes back depends on how they were in it:

- *Only they were in it*: the space, as it was.
- *They left it, and are its owner or an admin*: they add themselves again,
  as after any `leave`, before the node is deleted.
- *They left it, and are neither*: nothing brings it back but one of the
  others adding them again. Software says so, by name, before they leave.
- *It ended*: what they had of it, to read, and not a place in it.

Another device may be erasing the space at that moment, and deleting the
account's nodes for it. So the device that brings it back also sets the name
on those nodes, to what it is, and the deletes
[yield](state.md#deletion-yields-to-concurrent-work) to that. The other
device asks for the space again once it learns that the deletion is gone.

**Erasing.** The device removes, of every space the deletion stands for:

- its sealed entries, and with them the keys of its epochs, which are nowhere
  else ([Distribution](#distribution)), and all it made from them;
- each chunk and index that only these spaces refer to, in any entry. It MUST
  keep each that an entry of any other space it holds refers to, whether that
  is current, older or waiting for a review, and MUST keep them while it
  cannot tell, as where it cannot open a space, or lacks an index of one that
  refers to any of them;
- what it noted of the space beside them, and the tokens given out in it.

This needs no [proof that another holds it](blobs.md#dropping-a-chunk): it is
the person's word. It then tells each host that stores for the person to
[let go](hosts.md#letting-go) of the space, and deletes from the account and
the journal what names it: its space nodes, the approvals of it alone, that
it was taken for programs, how far it was read, and how its lists stand for the
person ([journal settings](profiles.md#journal-settings)). Erasing begun MUST be
finished, also after a crash.

**Afterwards the deletion stays**, for good. It is what keeps an old device,
a host or a restore from giving the space back. A device that has erased a
space neither takes nor asks for it while the deletion stands. A device that
erases one the deletion does not name, since it succeeded a named one unknown
to the writer, writes a deletion for it too. All it says is
ids, which nobody can find anything by. But the account's log only grows:
the name the person gave the space stays in it, sealed, for their own devices
to read.

**A device that is late** may still hold a space the others have erased, and
its person may bring it back there. The deletion then no longer stands, and
the others take the space from it like any space new to them. What it did not
hold is gone, and a file whose content nobody has is shown as missing.

**Erase now.** A person who does not want to wait gives their
[recovery words](identity.md#recovery-phrase). Software writes a signature by
the root key in the deletion's node (field 3), over the context `cardinal 2
erase` and the message `identity id || node id`. A device that finds one there
which verifies under a root in effect, in the log as it holds it, waits no
longer, unless the identity is contested or frozen, when someone else may have
the words. So a stolen phone cannot hurry the others. One that does not verify
counts for nothing, and the days are counted as before.

**Offered again.** A contact who adds the person again makes a new offer,
which the deletion does not list. The person's devices take the space to show
it. Where they accept it, the deletion's node is deleted, as above. Where they
say no, the deletion stands again, and the days begin again.

**What it does not reach.** Software MUST NOT say that a space is gone
everywhere. Other people keep what they had. A host lets go some days after
it is told ([hosts.md](hosts.md#letting-go)). A device never in touch again
erases nothing. And no software can say what is left in a backup made outside
Cardinal, or in parts of a disk that were given back to the system.
