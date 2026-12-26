# Profiles

Status: draft. Normative where marked; the rest is guidance for
applications.

A **profile** says what a space is for: which node kinds exist, which fields
they have, and who may change what. The core profiles are listed here. An
application is a profile of its own, named by the hash of its
[application document](#applications-normative), and it gets sync, history,
encryption, membership, and backup without writing any of them. How an application reaches its spaces without
seeing anything else is in [apps.md](apps.md). Why these profiles and no
others are part of the base is in
[evolution.md](evolution.md#what-belongs-in-the-base). Applications the
authors endorse and build first, such as mail, are in
[basics/](../basics/README.md), and are not normative.

| Profile | Value | Members |
|---|---|---|
| account | 1 | one identity, its owner: yourself |
| files | 2 | its owner, usually alone; any members to share a folder |
| relationship | 3 | exactly two identities, both writers; no owner |
| group | 4 | one owner, and any number of members |
| | 5 | retired ([D102](../decisions.md#d102-no-public-spaces)) |
| journal | 6 | one identity, its owner: yourself ([D235](../decisions.md#d235-what-the-devices-notice-moves-to-a-journal)) |

The members column is what software makes. The rules of a space do not hold
it to its profile: a group whose genesis names no owner is a valid space
whose members are fixed, and software shows it as what its genesis makes it.
A relationship is the exception, because whoever is invited into one
[checks it](contact.md#accepting) before keeping it.

Kinds below are profile-local uints. Fields are numbered per kind.

## Shared rules (normative)

- **Author-owned nodes.** A node created with field 15 = 1 may be set,
  moved, deleted, or restored only by its creator's identity, except that
  the space's owner may [take it down](state.md#what-the-owner-takes-down),
  and put it back. Messages
  and read markers are author-owned. Anyone may create a node
  under one, as a reaction under a message. An entry with any other op on
  such a node by anyone else is not accepted for state, as a whole
  ([state.md](state.md#operations)). Whose a node is, is settled when it is
  made: a `set` of field 15, on any node but a [reach node](#reach), violates
  the profile, whoever writes it. So the field says of a node what its
  `create` said, in every successor too
  ([D357](../decisions.md#d357-whose-a-node-is-is-settled-when-it-is-made)).
- **Placeless kinds.** Kind 1 of a relationship and of a group, and kind 11
  of a group, are [placeless](state.md#deletion-yields-to-concurrent-work).
  No other kind of these profiles is: what a person put in a folder goes with
  it, and in an account, where only the person writes, what is under a node
  is about it and goes with it too.
- **Reach.** Every space has one reach node for each identity, which only
  that identity sets (see [Reach](#reach)).
- **Fields that name a node of their space.** Two do: field 3 of a message
  and field 1 of a read marker, in a relationship and in a group alike. The
  node must exist for the entry that writes the field, in a `create` as in
  a `set`, or the entry is not accepted for state
  ([state.md](state.md#operations)). Every other id a field of these
  profiles holds is of a person, a space, an entry, or a node of another
  space, and is not checked so.
- **Kinds every space allows.** Whatever its profile, a space holds two
  kinds of its own, numbered as reach's `no record` field is, by the bytes
  of a short text read as an unsigned big-endian integer, so that no
  profile's or application's kind meets them; an application document that
  declares either is malformed. Each is created under the root, with the
  empty name, author-owned; one anywhere else counts for nothing.
  - **Invitation node**, kind 29676327409049972 (`invitat`): field 1, an
    [invitation](contact.md#invitations) whose field 8 names one member,
    [sealed](crypto.md#sealing) to that member's identity's encryption key
    with context `"cardinal 2 space invitation" || space id`. Only they can
    read or use it
    ([D324](../decisions.md#d324-becoming-contacts-from-a-shared-space)).
  - **Take-on node**, kind 32758211184455534 (`take on`): under the root,
    the owner's ask that a member take the space on: field 1 the member's
    identity id, field 2 whether the owner steps out of it (bool, false if
    absent). Under an ask, the answer of the member it asks: field 3 the id
    of the space they made to take it on, field 4 its genesis's sealed id.
    An ask by anyone but the owner, or an answer by anyone but the member
    asked, counts for nothing.
- **Fields that hold a name that travels.** These are all of them: in an
  account, field 1 of a self node, field 2 of a device and fields 12 and 14
  of a contact; in a relationship and in a group, fields 3 and 8 of an
  introduction; in a group, field 2 of a member. A `create` or a `set` that
  gives one a text of more than
  [256 bytes](identity.md#display-names) violates the profile. No other
  name has a bound here: not a petname, a title, an offer's or a group's
  name, an attachment's, or the name of a folder or a file.

## Account

Each identity has exactly one account space, created by the first device
right after the identity's genesis entry. It is
where a person's devices keep everything about the person that is not shared
with anyone else.

**Which space it is.** A device's account space is the one it made when its
person was set up, or was given by one of the person's own devices when it
was paired, or got from a restore point, or a host that stores for the
person, when it was restored
([hosts.md](hosts.md#restore)). Its genesis has the account profile, was
written by the identity itself, and names that identity as owner and nobody
else; a device checks all three. No space that reaches a device any other
way is its account, whatever profile its genesis claims: software never
takes an [offered](spaces.md#holding-a-space) space, or one a contact sent,
for the account, and never reads a person's contacts, hosts, devices or
settings from one.

| Kind | Name | Fields |
|---|---|---|
| 1 | contact | 1: identity id; 2: petname (empty: none; written empty, not left out, since software before this drops a contact without one); 3: relationship space id; 4: notes; 5: is a guardian; 6: accept introductions from (bool, true if absent); 7: trusted (bool, false if absent); 8: refused (bool); 9: category (text: where the relationship is listed, `People` if absent); 10: met: `{1: how (1 their invitation, 2 this person's, 3 an introduction; 4 is retired), 2: introducer identity, 3: the group or space it came through: an introduction's group, or the space of an invitation written there, 4: how the invitation travelled, as software says}`; 11: picture: this person's own picture for them (a blob reference, in this space); 12: the name they suggest for themselves, as last heard; 13: recovery of: the identity being recovered, on both sides alike: field 9 of the invitation it was recorded from, or, where that is 32 zero bytes, the identity the guardian named for it, which the persona's side records from the start and the helper's side once the persona's proposal names it ([below](#guardians-and-recovery-normative), [D263](../decisions.md#d263-both-sides-record-the-identity-being-recovered)); 14: public name: what this person calls them to others, saved by the person, the name their introductions give ([contact.md](contact.md#introductions)) |
| 2 | space | 1: space id; 2: local name; 3: declined (bool): an offer of it this person said no to; 4: the id of the space it [succeeded](spaces.md#succession), if any; 5: no hosts here (bool): this person said no to naming their hosts in it ([hosts.md](hosts.md#telling-others-where-to-reach-you)); 6: no longer used: the person's read position is in the [journal](#read-positions) ([D237](../decisions.md#d237-the-journal-is-the-persons-read-position-a-read-marker-is-a-courtesy)); 7: introduce unasked (bool, true if absent): whether this person's software, as an admin or owner of this group, makes the introductions members ask for there without asking them ([group](#group)); a leave deletes the node, and those of the spaces it succeeded ([D75](../decisions.md#d75-a-persons-own-devices-read-their-no-from-the-account)), and a person who comes back keeps their answer: software writes a no again on rejoining, as it names a host again after a yes ([D280](../decisions.md#d280-a-yes-to-sharing-stands-after-a-rejoin-and-the-question-says-what-sharing-is-for), [D300](../decisions.md#d300-readings-from-node-round-1217g)); 8: copies (uint, at least 1): keep everything in this space, whoever wrote it, with this many [copies](blobs.md#how-many-copies) |
| 3 | host | 1: grant (signed object bytes), from another identity ([hosts.md](hosts.md#grants)) |
| 4 | device | 1: device key, by its [fingerprint](identity.md#keys-named-by-fingerprint); 2: name; 3: helps others: whether it [helps others](hosts.md#devices-that-help) now, as the device itself says, written when that changes ([hosts.md](hosts.md#hosting-a-contact)); it says nothing of whether the device can be reached from outside, or starts before anyone signs in; 4: is a host for this identity; 5: keeps a mailbox for it (bool); 6: endpoints: where it can be reached as a host ([hosts.md](hosts.md#a-persons-own-host)) |
| 5 | secret | 1: purpose (text: `discovery`, `presence`, or another); 2: value (bytes). Holds the discovery secret, the presence secret ([hosts.md](hosts.md#local-discovery)) and similar. |
| 6 | setting | 1: name (text); 2: value. `copies` and `copies away` say [how many copies](blobs.md#how-many-copies) the person wants |
| 7 | placement | under a space node: 1: device key, by its fingerprint; 2: retention policy; 3: where the device shows the space, such as a folder path; 4: light holder ([state.md](state.md#light-holders)); 5: under policy 3, the number of days history is kept |
| 8 | retired | what a [host stores](hosts.md#storage) needs no record here ([D331](../decisions.md#d331-a-contact-can-store-for-another)) |
| 9 | retired | likewise |
| 10 | invitation | 1: invitation record; 2: cancelled (bool); 3: meant for: the petname this person gave whoever they meant it for (text), never sent; 6: accept introductions from (bool, true if absent), as a contact's, for whoever uses it; 7: trusted (bool, false if absent), likewise; 10: met, as a contact's, for whoever uses it: one made for an introduction says so; 11: moves: `{1: the contact's identity id, 2: the new relationship space's id}`, for an invitation that [moves a relationship](contact.md#moving-a-relationship) ([D208](../decisions.md#d208-a-move-invitation-says-it-is-a-move)); 12: suite (bytes(32)): the [space suite](evolution.md#declaring-what-you-speak), by the hash of its document as a genesis names it, of the relationship space a session that uses it makes; absent, the answering software chooses ([D217](../decisions.md#d217-an-invitation-says-its-suite)); one that is not 32 bytes, or names a suite this device's software does not make, makes an invitation this device does not answer ([D233](../decisions.md#d233-a-malformed-or-unknown-invitation-suite-is-not-answered)); 13: in space: `{1: the space's id, 2: the invitation node's id there}`, for one written in a space this person shares with whoever it is for ([D324](../decisions.md#d324-becoming-contacts-from-a-shared-space)) |
| 11 | invitation use | under an invitation node: 1: identity id that used it |
| 12 | retired | people seen are in the [journal](#people-seen) ([D235](../decisions.md#d235-what-the-devices-notice-moves-to-a-journal)) |
| 13 | self | 1: the name this person suggests for themselves |
| 14 | not this host here | under a space node: 1: the host's static X25519 key, as its host entry names it. The person took this host out of the space's reach list by hand |
| 15 | network | 1: the hardware (MAC) address of the network's gateway; 2: mine (bool): this person said it is their network ([hosts.md](hosts.md#a-device-that-can-be-reached-names-itself)); 3: what the device called it when asked, such as its Wi-Fi name |
| 16 | persona | 1: purpose (text: `guardian`, `agent`, or another); 2: entropy (32 bytes) its root is made from, as a recovery phrase's ([identity.md](identity.md#personas)); 3: its identity id; 4: for: the identity it serves, where its purpose has one, such as the person it guards; 5: burned (bool) |
| 17 | guardians | 1: id of a `set_recovery` entry of this identity; 2: list of `{1: the guardian's identity id, as their contact names it, 2: the identity id of the persona they guard this person through}`, one for each commitment of that policy, in its order ([identity.md](identity.md#hidden-guardians)) |
| 18 | approval | 1: device key, by its fingerprint, of the device where it was made; 2: the program, as that device's platform names it (text); 3: the name the program gave itself; 4: the id of the one space it covers; 5: may change (bool); 6: revoked (bool); 7: [not in base 1](#not-in-base-1); 8: the application it covers, by its document's hash: the person's spaces of it, now and later; 9: only those chosen (bool, false if absent), each by an approval with field 4; 10: with field 8, the application's title, as its document says it (text). A node has field 4 or field 8: one with both, or neither, or with one that is not 32 bytes, is malformed and counts for nothing ([apps.md](apps.md#approvals), [D366](../decisions.md#d366-a-program-is-asked-for-once-and-a-new-space-asks-nothing)) |
| 19 | retired | in the [journal](#people-seen) |
| 20 | retired | in the [journal](#people-seen) |
| 21 | journal | 1: space id of the person's [journal](#journal) |
| 22 | handle key | 1: 32 random bytes, from which the person's devices make the handles programs see people by ([apps.md](apps.md#what-the-application-sees), [D319](../decisions.md#d319-a-program-sees-one-person-as-one-handle)); made by the first device that needs it; of two made at once, the one with the smaller node id is read |
| 23 | deletion | 1: the space the person deleted and each it [succeeded](spaces.md#succession), as far as the writer knew them: list of ids, the deleted one first ([spaces.md](spaces.md#deleting-a-space)); 2: the offers of it there were: list of the ids of the contacts' offer nodes for it, or for one it succeeds, that the writer held; 3: erase now: a [signature record](encoding.md#signed-objects) by a root key, over what [spaces.md](spaces.md#deleting-a-space) says, absent until the person asks for it. One whose field 1 is missing or empty, or where an item of either list is not such an id, stands for nothing ([D369](../decisions.md#d369-a-deleted-space-is-erased-after-a-wait)) |

**Who the person says they are, and what they call others.** The self
node holds the name the person suggests for themselves: invitations,
introductions and the hello carry it ([contact.md](contact.md)), and groups
are offered it. The device that creates the account creates the self node
with the name its person gave; no other device creates one, and any of them
may set it. An account made before there was one gets one from the first
device whose person sets their name; where two were made at once, every
device reads and sets the one with the lowest node id. It is not a device's name: a device node's name says which
machine it is, and changing either leaves the other as it was.

A contact's petname and picture are this person's own, and others never
see them. Each may be set from anything, such as a picture someone sent,
copied into this space so that it stays as it was, and each may be cleared.
Software shows the petname where there is one, and otherwise the name they
suggest (field 12, which software may keep up to date from what it hears),
marked as theirs ([identity.md](identity.md#display-names)); the same for
the picture, where software knows one they suggest.

Anything a person's devices may add to concurrently is a node of its own,
never an item in a list field, so concurrent additions merge instead of
conflicting.

**Two records of one contact.** Two of a person's devices can each record
the same identity as a contact at the same moment, and the records can
then say different things. Every one counts, and the cautious answer wins:
the contact is trusted (field 7) only if every record says so, takes
introductions (field 6) only if every one does, and is refused (field 8)
if any one is. The next change the person makes to that contact merges
the records, in one entry, into the one with the lowest node id, except
records that name different relationship spaces (field 3), which are
never merged, since that would drop a relationship
([D163](../decisions.md#d163-six-host-and-contact-readings)): it sets
there the cautious value of fields 6 to 8 and the petname written last,
by the times its entries give, keeps that record's other fields, filling
any it lacks from the others, and deletes the rest. Where a concurrent
change touches one of them, its delete yields and it stays; every record
still counts, so nothing is lost, and the next change merges again.

**Who the guardians are.** The log names guardians only as commitments,
so the person's devices record whom each one names: before it writes a
`set_recovery` that names guardians, a device writes a guardians node for
it, with the contact and persona of each commitment. Every device of the
person then knows who their guardians are, and which persona each acts
through.

Retention policies are 0 full, 1 on demand, 2 full with history, 3 full
with history for the number of days in field 5
([blobs.md](blobs.md#retention)). A placement with policy 3 and no number
in field 5 is malformed, and records no placement.

**What the person calls a space.** Field 2 of a space node is their own name
for it, given where they started it or by whoever offered it to them, and
theirs to change
([D370](../decisions.md#d370-the-persons-own-name-for-a-space)). It is written
in the account alone, so nobody else in the space sees it change. Whoever the
person shares the space with afterwards is offered it by the name it has for
them then; of several offers of it from one person, the newest names it. A
device that renames a space sets field 2 on every node the account has for it
and for the spaces it succeeded. Two devices may have named it at once, or one
before it followed a successor that another had followed already, so of the
names on all those nodes one counts: a name that was set before one that a node
was made with; of several set, the one written last, by the times their entries
give, then in log order; and where none was set, the one its own node was made
with, or else the nearest space it succeeded.

A space the person left or erased may have no node left that is not deleted.
Where it still has to be named, as in the list of what was
[deleted](spaces.md#deleting-a-space), its deleted nodes are read by the same
rule, but that no name set before the newest of its own nodes was made
counts: that one was made with the name it had then. Bringing it back writes
a node with this name, and with field 4 where the space succeeded another
while it was deleted.

**A successor takes its place.** When a device
[follows](spaces.md#following) a successor, it writes a space node for it,
with field 4 naming the space it succeeded, and from then on everything
recorded for the old space holds for the successor: its local name, its
placements, and the applications granted it; and the journal's
[read position](#read-positions) for it is written for the successor, where
the journal holds none for that
([D251](../decisions.md#d251-a-successor-takes-the-read-position)). Tokens for the old space serve the successor
([hosts.md](hosts.md#delivery-tokens)). A person never
sees any of this: the space they had is the space they have.

A device restored from the recovery phrase finds the account space at a
host, the one on the person's recovery sheet or one a contact who helps
names, as described in [hosts.md](hosts.md#restore). From the account space
it finds everything else.

#### An account that turns up later

A person who came back
[with a contact's help](hosts.md#with-a-contacts-help), where nobody who
answered had their account, has a new one. The old one may still turn up: a
friend who stores for them is reached again, or an old device is found and
[pairs again](contact.md#pairing), taking the new account like any device
it is added to. A space that passes the three checks above and is not the
account in use is then the person's **old account**. It is never used
as the account, also by an old device that had it first. Of two, the old
one is the one the other lists, or once listed; else the one made by a
device since removed; else the one begun first
([D342](../decisions.md#d342-readings-from-building-d341)). The old account
is listed in the new one, by a space node, so that every device of the
person's holds it. Every key that wrote it is removed, so it is
[reviewed](spaces.md#after-a-loss-the-person-reviews-each-space) as any
space is, and shown as what it is: "Your old list of people and groups has
turned up." What the person keeps, the device copies into the new account
where that lacks it: contacts, spaces, hosts, settings and
[deletions](spaces.md#deleting-a-space), these without their field 3, but not its
device nodes, nor what only served those devices: secrets, placements,
restore points, approvals of programs, and invitations. Where both have
something, the new one stands, and what was deleted in the new one stays
deleted. Then it drops the old account
([D341](../decisions.md#d341-the-words-work-with-any-contacts-help)), as an
old [journal](#journal) is dropped, by deleting its space node. A device
that finds every space node of an old account deleted lets go of it, and
never fetches it again.

The device the person reviewed on does the copying. Another does it only
where a day has passed since the review and the old account is still
listed, so that two do not each make a copy.

The old [files](#files) and the old [journal](#journal) turn up in the same
way, are listed and reviewed likewise, and each is called what it is. What
the person keeps of their old files goes into one folder of their files,
`Old files`, each file naming the same content as before, so that nothing
is copied but the names; what that folder has already is left as it is. An
old journal is taken in as
[after a recovery](#journal).

### Not in base 1

Approval field 7, the formats a program is the default handler for on a
device, is left out of base 1 until handlers are specified: no type was
given it and nothing writes it ([D307](../decisions.md#d307-readings-from-vector-round-1217v)).

## Journal

The journal is where a person's own devices keep what they notice, as the
account keeps what the person decides
([D235](../decisions.md#d235-what-the-devices-notice-moves-to-a-journal)): who they have
seen, how far the person has read, and the settings that only remember
what the devices did or the person put aside, or how the person has a list
stand ([D301](../decisions.md#d301-three-settings-move-to-the-journal)). It is the person's alone, and
nobody else ever holds it, but sealed, as a [host](hosts.md#storage) that
stores for them does.

**Which space it is.** The device that creates the account creates the
journal with it, and lists it in the account as any space it holds, with a
space node, and as the journal, with a `journal` node (kind 21).
Its genesis has the journal profile, was written by the identity itself,
and names that identity as owner and nobody else; a device checks all
three, and takes as the journal only a space a journal node names. Two
named at once, before the devices synced, are both read; the next device
to write one copies into the journal named by the node with the lowest id
what it lacks from the other, deletes the other's journal node and space
node in the account, and drops it; each device drops a journal whose space
nodes are all deleted. A device holding an account that names no journal
MAY make one, as the first device does ([D248](../decisions.md#d248-five-journal-readings)).

**Who holds it.** The person's devices, and, sealed, the hosts that
[store](hosts.md#storage) for the person, as for any space. Guardians never do: they hold only
the [sealed account](#guardians-and-recovery-normative). After a
lost-device removal it is [reviewed](spaces.md#after-a-loss-the-person-reviews-each-space)
like any space. After a recovery by guardians the new device starts a new
journal at once, as a new account's first device does, names it in the
journal node in place of the old, and keeps the old one's space node; it
waits for nothing. The old journal comes back from the person's hosts once
they are paired again, and from nowhere else. Its entries are all the
removed keys', so it is [reviewed](spaces.md#after-a-loss-the-person-reviews-each-space)
as one line, but nobody can judge a list of people seen entry by entry:
until then the device uses its people seen, seen as and seen in at once,
and software shows each such record as noted by the person's old devices,
never hidden, as it shows a message not yet confirmed; its read positions
and settings count for nothing until kept ([D306](../decisions.md#d306-readings-from-node-round-1217h)). Once the person has reviewed it, the device
that holds it copies into the new one what the new one lacks of what was
kept, deletes the old one's space node, and drops it
([D258](../decisions.md#d258-the-old-journals-people-seen-are-used-at-once-marked)).
Without a host it never comes back: people
are seen anew, and read positions start from the person's own markers
([Read positions](#read-positions),
[D246](../decisions.md#d246-after-a-recovery-a-new-journal-at-once-the-old-one-added-when-it-comes)).

**Starting it again.** Any of the person's devices may replace the
journal with a new one that holds only its current state: it lists the
new one with a space node, names it in the journal node in place of the
old, deletes the old one's space node, and drops it. Nobody
else holds the old one, so this is no [succession](spaces.md#succession)
and needs nobody's agreement. When is software's choice.

| Kind | Name | Fields |
|---|---|---|
| 1 | person seen | 1: identity id; 2: first seen; 3: last seen (uints, milliseconds by the clock of the device that wrote them) ([People seen](#people-seen)) |
| 2 | seen as | under a person seen node: 1: a name they gave themselves (text); 2: first seen; 3: how it came (1 the hello of a session, 2 an invitation, 3 what they wrote in the space the two share) |
| 3 | seen in | under a person seen node: 1: space id; 2: added by: the author of the earliest `add_member` in that space's log order that added them, where one did; 3: first seen |
| 4 | read position | 1: space id; 2: id of the last message read there; absent: everything of that space shown is read, written only for a space a relationship [moved](contact.md#moving-a-relationship) from ([Read positions](#read-positions), [D248](../decisions.md#d248-five-journal-readings)) |
| 5 | setting | 1: name (text); 2: value. The names this specification gives are below ([Journal settings](#journal-settings)); any other is a note of the writer's software, which other software leaves alone |
| 6 | taken for programs | 1: space id of an application's space the person accepted; 2: the application, by its document's hash; 3: revoked (bool). Every device of the person gives that space to each program with a yes there for that application ([apps.md](apps.md#approvals), [D320](../decisions.md#d320-accepting-an-applications-space-is-one-tap-on-every-device)) |
| 7 | invited by | 1: the inviter's identity id; 2: when the person was first told (uint, milliseconds by the clock of the device that wrote it); 3: declined (bool). The person is told of an invitation written for them in a shared space once for each inviter, on whichever device first finds one, and on none once a node names that inviter; a newer one from the same inviter tells nothing. Two for one inviter both count, declined where either says so. A copy into a journal carries each it lacks ([D324](../decisions.md#d324-becoming-contacts-from-a-shared-space)) |

### Journal settings

A journal setting is read as the account's are: the latest write of a name
counts. A copy into a journal (two made one, a journal started again, the
old one taken in) carries each setting whose name it lacks, with the value
read where it comes from; a name it holds keeps its value there, but for
`recovery steps`, where the one begun latest is carried
([D306](../decisions.md#d306-readings-from-node-round-1217h)). The names this specification gives
([D301](../decisions.md#d301-three-settings-move-to-the-journal)):

- `introductions: dismissed <id>` = true, `<id>` an *introduction
  request*'s node in lower-case hex: the person said no thanks to a request
  whose introduction the one it names refused
  ([D286](../decisions.md#d286-an-introduction-the-other-refused-closes-the-request-untold)); none of their devices lists it again, and
  nothing is written the asker sees.
- `take on: declined <id>` = true, `<id>` in lower-case hex the entry that
  set the ask to take a group on (field 4 of the person's
  [member node](#group)): the person said no to taking the group on
  ([spaces.md](spaces.md#following)); none of their devices asks again,
  until the owner asks anew, and the owner is not told
  ([D311](../decisions.md#d311-rulings-of-2026-12-18)).
- `recovery steps` = `{1: begun, milliseconds by the writer's clock (uint);
  2: by the sheet (bool); 3: the key of the device that came back (bytes);
  4: the steps of 5 to 7 set aside [uint]; 5: the keys of devices no
  longer had [bytes]; 6: the keys of devices still had [bytes]}`, where the
  person's last recovery has got to
  ([clients.md](../clients.md#recovery-step-by-step)). The device that
  recovers writes it, by guardians in the new journal it starts at once,
  by the sheet once the journal is here, deleting any before; where there
  are more, the latest `begun` counts.
- `sort: <id>` = a uint, and `own order: <id>` = `{1: [{1: a kind of the
  space's application (uint); 2: ids of things of that kind [bytes(16)];
  3: [{1: a field of that kind (uint); 2: what groups by that field say
  [text]}]}]}`, `<id>` the space in lower-case hex: how the person has the
  lists of an application's space stand for themselves
  ([looks.md](../basics/looks.md#sorted-for-oneself),
  [D385](../decisions.md#d385-a-list-sorted-for-oneself-and-an-order-of-ones-own)).
  `sort` is 1 for A to Z and 2 for the person's own order; absent, 0 or
  any other, it is the order everyone has. An order is at most 64 KiB
  encoded, and names no kind, no thing, no field of a kind and no group
  of a field twice. A successor that has neither setting has those of the
  nearest space it came in place of.

A value not of its setting's shape, such as an `<id>` that is not the
lower-case hex of what it names (32 digits for a node, 64 for an entry or a space), a step outside 5 to 7, or `recovery steps` with no
`begun`, is malformed, and the setting counts as not written
([D311](../decisions.md#d311-rulings-of-2026-12-18)).

### People seen

Everyone a person has shared a space with is remembered across all their
devices, contact or not, so that they can tell who is who: the same person
as yesterday, a name that matches another's
([contact.md](contact.md#who-a-person-knows),
([D164](../decisions.md#d164-the-people-seen-are-the-persons-in-the-account))).
A device keeps a `person seen` node for each identity it has seen, never
the person's own: whoever gave themselves a name it saw, the members of
the groups the person is in (not those only offered), and those the
introductions it holds name. Under it,
a `seen as` node for each name they gave themselves that it saw, and a
`seen in` node for each group it saw them in. Times are the person's own
devices' clocks, never a time an entry gives, so nobody can make
themselves look long known.

- **First seen** is written once, except where a copy into the journal
  brings an earlier one from another journal of the person's ([D248](../decisions.md#d248-five-journal-readings)). **Last seen** is written when the device
  sees them, which is when something they wrote or sent arrives: an entry
  of theirs in a group the person is in, the hello of a session, or an
  invitation; and then not again for that identity for 24 hours from the
  latest it reads there. Two devices that write before they have synced
  both stand.
- **Two nodes for one identity**, made at once by two devices, both count:
  the earliest first seen, the latest last seen, and the nodes under both.
  Where one value of a field was set concurrently with another, the
  earliest first seen and the latest last seen are read.
- **Never sent.** It is the person's alone. Software does not tell one
  member where it has seen another, offers no name seen elsewhere as a
  name in another space, and warns in no way others see.
- **Kept until the person forgets.** Deleting a node forgets that person,
  and what was under it; nothing else removes one. Someone forgotten who is
  still in a group the person is in is seen there again, and remembered
  anew from then. Becoming a contact does
  not: the contact record is kept as well.

### Read positions

The person's own position in each space they read is a `read position`
node in the journal, whether read markers are on or off
([D237](../decisions.md#d237-the-journal-is-the-persons-read-position-a-read-marker-is-a-courtesy)). From it the person's
devices count what is new, and withdraw a notice read on another of
them. A [read marker](#relationship) is a courtesy to the other members,
written from this position while markers are on, and never read back as
it. Two nodes for one space, made at once by two devices, both count: a
message is read if either comes after it. In a relationship that
[moved](contact.md#moving-a-relationship) there is a position for each of
its spaces; for an old one, field 2 is left out once everything shown of
it is read.

A device whose journal holds no position for a space MAY count from the
person's own latest read marker there, or, in a relationship that
[moved](contact.md#moving-a-relationship), in a later space of it, which
covers the earlier ([D224](../decisions.md#d224-a-read-marker-in-the-new-space-covers-the-old),
[D250](../decisions.md#d250-a-marker-in-a-later-part-counts-for-the-earlier)),
until it writes a position for it, writing nothing to do so, as after a recovery that found no journal
([D238](../decisions.md#d238-a-journal-with-no-position-may-start-from-the-persons-own-marker),
[D248](../decisions.md#d248-five-journal-readings)). A marker of the person's set aside after a loss
counts for nothing until the person keeps it in the
[review](spaces.md#after-a-loss-the-person-reviews-each-space); until then
everything there counts as unread
([D245](../decisions.md#d245-a-set-aside-marker-starts-no-position-until-kept)).

## Files

A files space mirrors a folder tree.

| Kind | Name | Fields |
|---|---|---|
| 1 | folder | (none) |
| 2 | file | 1: content: blob reference, or bytes for content under 1 KiB; 2: mode bits; 3: modified time (author's clock, display only) |
| 3 | link | 1: target (text) |

### Paths kept on one device

A file named `.cardinalignore` in a folder lists, in gitignore syntax,
paths in that folder and below that a device SHOULD keep to itself: it
shows them where it presents the space, but does not write them to the
space. As in git, the nearest file with a matching line decides, and a `!`
line brings a path back. These are ordinary files of the space, so every
device keeps the same paths to itself.

A line keeps new paths out; it removes nothing the space already holds.
Moving a file to a path a line names removes it from the space, and
moving one out adds it.

### Mapping to a disk (guidance)

- A device presents the space as a folder, using whatever the platform offers
  for files fetched on demand: FUSE, the macOS File Provider, the Windows
  Cloud Files API, or the Android Storage Access Framework. Where content is
  not local, the platform shows a placeholder until opened.
- The folder makes the promises of a local disk. This section says only what
  syncing adds, and nothing in it precludes the rest of what applications
  expect of a file system. In particular, a write that has been flushed
  (`fsync` and its equivalents) survives a crash or power cut of the device:
  software keeps flushed changes on disk until they are committed, and on
  starting up commits them, as changes to the versions they were written
  over, so that a version written elsewhere meanwhile is kept beside them. It
  deletes no written content for not knowing where it belongs: it sets it
  aside where the person finds it, and says so. A
  rename or delete of a flushed file is durable once its folder is flushed.
  Stopping keeps what could not be committed for the next start.
- Changes on disk are batched into one entry per burst of activity: after
  writes have been quiet for 200 ms, or after 2 seconds of continuous
  writing. Changes that belong together,
  such as a git commit, therefore arrive together.
- A commit is a snapshot of what is on disk when it is taken, as a copy would
  be. A file written continuously, such as a database or a log, is committed
  every 2 seconds in whatever state it is in. Keeping a file consistent
  across writes is the application's part, as it is for any copy: most write
  a new file and rename it over the old one, which arrives as one change.
- A file whose content field has several values is shown as several files, each
  a **version** of it: the main one under the file's own name, and each other, a
  **copy**, as `name (conflict, <device name>).ext`, after the device that wrote
  it. A second copy after one device is `name (conflict, <device name> 2).ext`,
  and so on, in log order of what they are named after. Each is a file like any
  other: it can be saved over, renamed, moved and deleted, and what is done to
  one leaves the others as they are. So a copy stays until somebody deletes it,
  renames it, moves it away or saves over it by its own name, and no save of the
  main file removes it
  ([D383](../decisions.md#d383-a-conflict-copy-stays-until-somebody-deletes-it)).
  - A **save** over one version is one entry with a `set` for each version the
    file then has: those that stay, each with the value it has, and the new
    one. The first is plain, and so replaces all there were, and each after it
    is written beside. The `set` of the main version is the last. A version this
    device holds and has not shown yet stays too. Where nothing the file has
    goes, as when what was saved over is gone already, one `set` beside is
    enough.
  - **Deleting** a version is the same without it. Deleting the last one shown
    deletes the file
    ([D337](../decisions.md#d337-readings-from-the-fixes-after-the-review)).
  - **Renaming or moving** a copy makes a file of its own with that content,
    and deletes the version. Renamed to the file's own name, it is the main
    version, in the place of the one that was. Renaming or moving the main file
    moves the file, and its copies with it.
- Which versions a file has is told from its history, so that it is the same on
  every device:
  - A value an entry sets that equals that of a version the file had in the
    entry's causal past **is** that version, carried on. It keeps its writer,
    its time and its name.
  - An entry that sets the content, other than beside alone, and does not carry
    on a version the file had in its causal past, has replaced or deleted it.
    That version is gone, also where an entry written beside that one carried it
    on. So a copy deleted on one device does not come back because another,
    which had not heard, saved the main file. Only where nothing would be left,
    as when two people each deleted another of two versions, do those stay that
    the last entries kept.
  - Versions with the same value are shown once. So a save that changed nothing
    is no new version, and makes no copy.
  - Of an entry that sets several values, the last is the main version and the
    others are copies. What one entry made a copy stays one, and so does what is
    saved over it, also by a device that had not seen it as a copy, until a
    later entry sets it last or no other is left. What is saved over a copy has
    the copy's name. Where two devices did so while apart, the one written first
    in log order has it, and the other is named after its own writer. The main
    version is, of those that are not copies, the one last in log order. So the
    main file and a copy do not change places because somebody saved.
  - The values a space [starts with](state.md#canonical-state) are versions of
    unknown writers, in the order that state gives them. A copy whose writer is
    not known is `name (conflict).ext`.
- Two nodes with the same name in one folder appear as `name` and
  `name (2)`, and a third as `name (3)`, or the next number free. The one
  that has been there longest keeps the name, and what came later gives
  way to it, so that what someone knows by a name goes on having it. A
  node arrives in a folder with the `create` or `move` that put it there,
  a rename being a move, or with the `restore` that brought it back from
  deleted; what a restore brings back beneath it keeps its order there.
  Arrivals are in log order, and within an entry in the order of its ops,
  with what a space's initial state holds first, in the order that state
  [gives them](state.md#canonical-state) (field 12), so the names are the
  same on every device and through a succession. The number belongs to the
  view: a device that creates such a node again, as when it keeps a folder
  deleted elsewhere, writes `name`.
- A name that no file can have on the platform is shown changed so that one
  can, and the node keeps its name. Without that, one name with a slash makes
  the whole folder unreadable. A device's name in the name of a conflict copy
  is changed the same way.
- A delete conflict leaves the file in place and tells the person who deleted
  it and who was still editing it.
- A node its person may not change, such as one
  [owned by its author](#shared-rules-normative) who is someone else, is
  shown read-only, and a change to it is refused where it is made. It is
  never put in an entry: one op that is not allowed would take the whole
  burst with it.
- Software checks that each entry it wrote for the folder was accepted for
  state. If one was not, it keeps what the person wrote, on disk and
  marked as not yet committed, and tells them.
- A folder is empty only if the state holds nothing in it that is not
  deleted. One that holds only what the view does not show, such as nodes
  of a kind this software does not know
  ([state.md](state.md#operations)), is not empty, and removing it is
  refused as for any folder with something in it: a `delete` takes
  everything beneath a node with it.
- Every earlier version of every file is in the history, once, however often a
  save carried it on. Restoring one is a save of the old value.
- A deleted file, folder or link is brought back with a `restore` of its
  node, which brings back what the same delete took beneath it
  ([state.md](state.md#deletion-yields-to-concurrent-work)). It keeps its
  name, and beside another node of that name it gives way to the one
  there: that one stays `name`, and the one brought back appears as
  `name (2)`, or the next number free.
- What was deleted is kept by the space, not in a file manager's trash
  ([D91](../decisions.md#d91-a-file-managers-trash-is-refused-in-the-one-folder)).
  At the top of the one folder, a file or folder named `.Trash`, or
  `.Trash-` followed by anything, cannot be made, nor anything renamed to
  such a name, nor anything made in or moved into one already there:
  each is refused with the platform's error for an operation not
  permitted, so that a file manager offers to delete at once instead. A
  trash folder already there is shown as any folder is, and what is in it
  can be moved out and it deleted.
- A list of what was deleted leaves out names starting with `.` unless
  the person asks for them; one is brought back by its name either way.

Git repositories work unchanged. Git's objects are content-addressed and
never conflict. Concurrent changes to a branch's ref file leave a conflict
copy of it in `.git/refs`, which git takes for a branch with a broken name.
Commits, pushes and the rest of the day's work go on, with a warning from
`git branch`; `git gc`, `git log --all` and cloning or fetching from that folder
fail until the copy is gone. The commit it names is reached by its id, which is
what the file holds. `git branch -D "main (conflict, <device name>)"` deletes it,
as deleting the file does.

### One folder for everything (guidance)

A person's spaces appear under one folder: on a desktop a folder in their
home, on a phone the application's own storage, and one day perhaps the home
itself. Nothing about it depends on how a platform presents files.

- Its root is the person's files space.
- Beside the files space's own entries, the root holds a folder for each
  category of relationship ([Account](#account), contact field 9), such as
  `People`, and `Groups` for the person's [groups](#group). A category
  folder exists while something is listed in it.
- In a category folder, each relationship's [shared folder](#shared-folder)
  appears under the contact's petname, and follows it when the petname
  changes. Renaming the folder renames the contact. Two contacts with one
  petname appear as `name` and `name (2)`. Refused contacts do not appear.
- In `Groups`, each group the person has joined and not left has its shared
  folder, under the group's name (the conversation node's field 1), and
  follows it when the name changes. A group with no name appears as
  `Group`. Two groups with one name appear as `name` and `name (2)`, in the
  order of the id each was first made with, as far back as the device
  knows its successions. A group only offered, or one that has ended with
  nothing here in its place, has no folder
  ([D88](../decisions.md#d88-each-group-has-its-folder-in-groups)).
- Renaming a group's folder renames the group, where the person is its
  owner or an admin. Anyone else's rename is refused with the platform's
  error for a lack of permission, never ignored. A group's folder does not
  move out of `Groups`, nor a contact's into it.
- A relationship's or a group's own folder cannot be removed: refusing the
  contact, or leaving the group, is what takes it away. What is inside it
  is changed and removed by the rules of a files space.
- A group [succeeded](spaces.md#succession) shows its successor's folder,
  under the same name, with what [came across](spaces.md#what-comes-across).
- `Groups` is the groups' own. Contacts whose category is `Groups` are
  listed in a category folder named as an entry of the files space would be
  for that name: `Groups (2)`, or the next number free. Moving a contact's
  folder there lists them under `Groups` again.
- An entry of the files space whose name is a category's appears as
  `name (2)`, as two nodes with one name do.
- A file moved from one space to another is copied and then removed, since
  each space keys and stores its own content ([blobs.md](blobs.md)).

## Relationship

A relationship space is a friendship, a business relationship, or any other
pair. It is created by [contact.md](contact.md). Its genesis names both
identities as writers and names no owner
([spaces.md](spaces.md#members-and-roles)): neither can add anyone, and
nobody can end it. A relationship is never [succeeded](spaces.md#succession)
([D106](../decisions.md#d106-succession-is-the-owners-and-carries-what-the-cut-holds)).

| Kind | Name | Fields |
|---|---|---|
| 1 | conversation | 1: title |
| 2 | message | 1: text; 2: attachments: list of `{1: name, 2: blob reference, 3: media type}`; 3: in reply to: the message it answers ([a node of this space](#shared-rules-normative)); 4: invitation: an [invitation](contact.md#invitations) record, as a move sends it ([contact.md](contact.md#moving-a-relationship)); software uses one on its own only where its inviter is the message's author and it is made for this person alone ([D218](../decisions.md#d218-a-move-invitation-travels-in-a-typed-field)); 15: author-owned = 1 |
| 3 | reaction | 1: text, such as an emoji; 15: author-owned = 1. Created under a message. |
| 4 | read marker | 1: id of the last message read ([a node of this space](#shared-rules-normative)); 15: author-owned = 1. One per member: a courtesy copy of the author's [read position](#read-positions). In a relationship that [moved](contact.md#moving-a-relationship), it also covers every message of the old space shown, and field 1 may be left out, meaning all of the old space shown is read ([D224](../decisions.md#d224-a-read-marker-in-the-new-space-covers-the-old)) |
| 5 | folder, 6 file, 7 link | as in the files profile, for the [shared folder](#shared-folder) |
| 8 | introduction | 1: introducer identity; 2: introduced identity; 3: the name the introducer gives them, the introducer's own claim (left out: none); 4: note; 5: invitation ([contact.md](contact.md#introductions)); 6: the group it comes through; 7: declined (bool); 8: the name the introduced person gives themselves, as the introducer last heard it (left out: none heard). Made by someone other than the introducer, it asks the introducer to make it, and field 3 is then the asker's own name for whom they mean; such a request without field 6 names a contact of the asker's ([contact.md](contact.md#introductions), [D244](../decisions.md#d244-a-person-may-ask-a-contact-to-reintroduce-them)) |
| 9 | | not used |
| 10 | offer | 1: id of a space the author added the other member to; 2: its name, as the author gives it; 3: its profile |
| 12 | guardian persona | 1: identity id of the persona the author guards the other member through ([identity.md](identity.md#hidden-guardians)); 2: that persona's log, from genesis, as of writing; 15: author-owned = 1. Written by a guardian on accepting the role |
| 13 | guardian request | 15: author-owned = 1. The author asks the other member to guard them |
| 14 | held copy | 1: id of a space the author gives the other member to hold, sealed; 2: it is the account of the person recovered (bool), in a recovery's relationship; 15: author-owned = 1 |
| 15 | held copy full | 1: id of a space the author holds for the other member, whose copy reached what the author's devices will hold; 15: author-owned = 1 |
| 16 | recovery proposal | 1: identity id being recovered; 2: parents for its `recover`: list of entry ids of its log; 3: id of the policy the `recover` acts under; 15: author-owned = 1 |
| 17 | carried entry | 1: identity id whose log the entry is of, under whose label it is held (in a recovery's relationship, the one being recovered; in an alert, the person's own); 2: one identity entry, as its signed object's encoding; 15: author-owned = 1. In a relationship, the person's devices take every such node of their own identity, from whichever contact carried it ([D300](../decisions.md#d300-readings-from-node-round-1217g)) |
| 18 | host offer | 1: for: 1 [storage](hosts.md#storing-for-a-contact); left out, reach; any other value is malformed; 15: author-owned = 1. The author offers to host the other member, on the devices the host serving nodes under it name ([hosts.md](hosts.md#hosting-a-contact)) |
| 19 | host accepted | 15: author-owned = 1. Under an offer: the other member says yes |
| 20 | host ended | 15: author-owned = 1. Under an offer: either member ends it, or says no to it. Nothing undoes it |
| 21 | host serving | 1: a grant (signed object bytes) to the other member, of one device that serves; 15: author-owned = 1. Under an offer, by its author |

The genesis creates one conversation node, which is either member's to set or
delete, as they are equals. Messages are created under it. A
device shows them in the order they became valid on it, and what became
valid together, such as a new device's first sync, in log order. It keeps
that order with the messages: the order is a record of what its person was
shown, and a restart does not work it out again. An entry
waits for its parents, so a reply always comes after the message it
answers; and a message written with old parents appears when it arrives,
not among what people have already read. Two devices may show messages
written at the same moment in different orders
([D53](../decisions.md#d53-conversations-show-messages-as-they-arrive)).
In a [successor](spaces.md#succession) whose old space a device does not
hold, a carried read marker covers the carried messages up to the one it
names, in the order the [state ranks them](state.md#canonical-state).

**Which node is the conversation.** The one the genesis created, and no
other. Of the nodes of kind 1 it is the one created first, the lowest in
[rank](state.md#canonical-state). A successor carries it with its rank, so
it is the same node in every space that succeeds this one, and is told
from the state alone. Any writer can make another node of kind 1; that is
not it, wherever it is, and software reads nothing from it. Its parent is
always the root, since kind 1 is
[placeless](state.md#deletion-yields-to-concurrent-work) in a relationship
and in a group: no delete of another node takes it or the messages, and no
[fresh start](spaces.md#the-successor) leaves them behind with a folder. It is so
whether or not it has been deleted: what is read from its fields, such as a
group's name, is read all the same, and messages are written under it only
while it is not deleted.

Editing a message is a `set` on its text. Deleting it is a `delete`. Both
remain in the history, which is honest about what was said: the members
already saw it.

**A group's owner may take a message down** that someone else wrote, with
its pictures and files, or a picture or file alone where it is a node of its
own ([state.md](state.md#what-the-owner-takes-down)). They cannot change a
word of it. Where it stood, software shows every member, its writer
included, that the owner took it down, by name: "Ana removed a message from
Cy." The owner's software says what this does before they do it: nobody is
shown it here any more, nor is anyone added later, and those who have
already seen it may have kept it. A relationship has no owner, so neither
side can take down what the other wrote there; each may hide it on their own
devices
([D335](../decisions.md#d335-a-groups-owner-may-take-a-message-down)).

**Read markers are the person's to give.** A person may choose not to let
others see what they have read: their devices then never create or move a
read marker, anywhere, and others see their messages as `sent` at most. It
is a setting in the account, `read markers` = false, so it holds on every
device. Software sends read markers unless the person turns them off, and
says, where it is turned off, that others will not see what they have read.
It still shows others' markers where they give them. A marker already
written stays as it is in the history. On or off, the person's own devices
agree on what has been read from the position in the person's
[journal](#read-positions), which nobody else sees; a marker is a courtesy
copy of it, never read back as the person's position
([D237](../decisions.md#d237-the-journal-is-the-persons-read-position-a-read-marker-is-a-courtesy)).

### Shared folder

The folders, files and links under the space root are the relationship's
shared folder. Either member may add, change, move or remove anything in it,
with the rules of a files space.

A file sent with a message is put in the shared folder too: the entry that
creates the message also creates a file node under the root with the
attachment's name and blob reference, so its content is stored once. What
later happens to it in the folder leaves the message as it was. A file can be
shared without a message, by creating the file node alone.

A device whose retention is full keeps every chunk the shared folder and the
attachments reference, as soon as they arrive; one on demand fetches a file
when it is opened, except images small enough to show, which it keeps as
they arrive so that a conversation can show them.

### Guardians and recovery (normative)

What [guardians](identity.md#hidden-guardians) need travels in nodes of a
relationship, which only its two members see. Each is author-owned, and is
read as its author created it.

| Node | In the relationship of | Written by |
|---|---|---|
| 13 guardian request | a person and someone they ask | the person, to ask. Shown to the other until they write a guardian persona node after it; accepting needs no request |
| 12 guardian persona | a person and their guardian | the guardian, on accepting |
| 14 held copy | a person and their guardian | the person, naming their account, while the policy in effect names that guardian. Deleting it takes the copy back |
| 15 held copy full | a person and their guardian | the guardian, once, when the copy reaches what their devices will hold; it is no longer kept current |
| 16 recovery proposal | a recovery helper and a guardian's persona | the device of the persona's that met the helper, once, and, if it goes off first, when it is back ([D278](../decisions.md#d278-readings-from-node-round-1217a)) |
| 17 carried entry | a recovery helper and a guardian's persona; and a person and their guardian, for an alert ([D298](../decisions.md#d298-readings-from-node-round-1217f)) | either, one node for each identity entry it gives the other |
| 14 held copy | a recovery helper and a guardian's persona | the persona, naming each space it holds for the person: the account, with field 2, and the relationship the guardian shares with the person |

**The sealed account.** A guardian's devices hold the space a held copy
names as a host holds one: its sealed entries, never opened, synced with
the person's devices over their sessions ([sync.md](sync.md#sets)). They
take it only from someone they guard through a persona, and only the first
space that person names. A person's devices give it only to contacts the
account marks as guardians now.

**A recovery's relationship** is for one `recover`: the first its helper
carried there ([identity.md](identity.md#how-guardians-act)).

- The persona carries the person's log, with what it holds of other logs
  under the same label: the guardians' acts, without which the policy in
  effect cannot be told. It carries its own acts on the `recover` into this
  recovery's relationships and no other, those made before the `recover`
  reached it there included.
- The helper carries its `recover`, and every guardian's acts on it, each
  with its causal past, to every guardian.
- Neither carries an entry the relationship already holds, whoever carried
  it.
- From the helper, a guardian's device takes, of the person's log, only
  that `recover`, alone in its entry, signed by the new root it names,
  under the policy the persona guards; and of other logs only the causal
  past of acts on it. It delivers what is new to the person's devices, as
  it does its own acts ([identity.md](identity.md#distribution)).
- The new device signs on a proposal that acts under the current policy of
  the log carried with it, and whose parents that log holds; it passes over
  any other. Through the personas it fetches the spaces their held copy
  nodes name, and no others; what it asks its contacts for afterwards is
  in [hosts.md](hosts.md#restore).

**Recovery contacts.** A contact recorded from an invitation with field 9
([contact.md](contact.md#invitations)) is a helper or a persona, never a
person. Both sides keep field 9's identity id in contact field 13. On a
guardian's side the contact is the persona's, in its own account, never
the guardian's. Such a contact is trusted, so that sessions open, takes no
introductions, and is listed nowhere a contact is listed; guardian software
shows it as "recovery for" the person.

### Calls

Ringing someone and carrying a call are in [calls.md](calls.md), a wire
document with a version of its own ([D129](../decisions.md#d129-ringing-is-a-wire-document-with-its-own-version)). A call
between two people is in their relationship, and leaves nothing in it. A
call with more people is in a group, as
[below](#a-group-made-for-a-call) says. What a call holds is an
application's: [basics/voice.md](../basics/voice.md) and
[basics/video.md](../basics/video.md) are the formats Cardinal's own
clients use.

## Group

A group space has one owner, whoever made it, and any number of members with
the other [roles](spaces.md#members-and-roles). Families, teams, clubs, and
congregations are groups. Members who are not [trusted contacts](contact.md#who-a-person-knows)
of each other reach each other through the group's reach nodes, or through a
member connected to both, but only about that group's space.

It has the relationship kinds, and these:

| Kind | Name | Fields |
|---|---|---|
| 11 | member | 1: identity id; 2: the name members see for them; 3: introduce (bool, true if absent); 4: asked to take on (bool): the owner asks them to take the group on ([spaces.md](spaces.md#following)); it counts only as the owner set it, and the owner clears it to withdraw the ask ([D298](../decisions.md#d298-readings-from-node-round-1217f)) |

The conversation node's field 1 is the group's name, and its field 2 says
whether members are introduced through the group (bool, true if absent).

**Whose word counts (normative).** On a node of kind 1 or 11 of a group, a
`set`, a `delete` and a `restore` count only if the entry's author is an
admin or the owner **in the entry's causal past**: a valid entry that it
descends from gave them that role
([spaces.md](spaces.md#which-entries-are-valid)). The fields a `create` of
one gives count on the same terms; where they do not, the node has none, so
it is not [author-owned](#shared-rules-normative) either. The
genesis counts whole. What does not count
[does nothing](state.md#operations), so a field's value is the last that an
admin or the owner set, as if nobody else had. An entry written before its
author was made an admin, or beside the entry that made them one, so never
counts, whenever either arrives, and they may say it again. The one exception
is field 3 of kind 1, below, on which any `set` counts. Field 3 in a `create`
is not excepted: it counts or not with the other fields the `create` gives.

This holds for every node of the two kinds, so that nothing turns on which of
them is [the conversation](#relationship), which is found as it ever was. Both
kinds are [placeless](state.md#deletion-yields-to-concurrent-work): a node is
found by its kind, under the root, and deleting a folder takes none of them.
A `move` of one, by whoever, does nothing.

Of two member nodes that are not deleted and name one person, software reads
the one with the lowest node id, and nothing more. It MAY show an admin that
there are two.

Field 3 of the conversation node says that the group
was [made for a call](#a-group-made-for-a-call) (bool, false if absent). It
has a rule of its own: it counts only as the group's genesis wrote it.

Its shared folder is the group's folder in the one folder, under `Groups`
([above](#one-folder-for-everything-guidance)).

**These values do not carry.** A [successor](spaces.md#succession) is a new
space, with new values and perhaps new admins, and a member who never held
the old space cannot check that a value it carried counted there. In
a successor, the values these fields carried count for nothing: they stay in
the state and its [canonical state](state.md#canonical-state), as they were
carried, and software passes over them. The owner
sets each of them again in the successor's genesis, where their word counts:
the group's name,
whether it introduces, whether it was made for a call, and every carried
member node's fields, those of a deleted one too, since an admin there may
restore it.

- **Adding someone** is one entry: `add_member`, with the current epoch key
  wrapped for them ([spaces.md](spaces.md#distribution)), and a member node
  with the name the adder chose for them. That name is the adder's to choose:
  what the person calls themselves, what the adder calls them, or an alias
  that keeps someone's other dealings apart. Software offers the adder's
  public name for them where one is saved (a contact's field 14), and
  otherwise the name they suggest for themselves; never the adder's petname
  unasked, since a petname is the adder's own. Software shows it, and shows a
  member's own petname for anyone who is their contact as well.
- **The offer** goes in the relationship space the adder shares with them, as
  an offer node ([spaces.md](spaces.md#holding-a-space)). Their software shows
  "Ana added you to Garden club". Joining is the first entry of theirs
  ([spaces.md](spaces.md#holding-a-space)).
  It sets their reach node only where they have a host to name and say yes
  to naming it there, asked as they join, for the group and whoever joins it
  later; with none it leaves the node unset and writes an entry with no
  ops, and where they say no, or do not answer, it writes their no
  ([hosts.md](hosts.md#telling-others-where-to-reach-you), [D75](../decisions.md#d75-a-persons-own-devices-read-their-no-from-the-account)). Declining
  writes nothing there. Their devices fetch the group from the adder's, and
  with it the identity logs of everyone its entries name, which the
  adder's devices give them for this: its owner may be nobody they know,
  and without the owner's log the group cannot be judged, nor the offer
  shown. They give nothing of it to anyone until it opens and shows them
  both as members: an offer can name any space at all. Until they join,
  one thing reaches them from the group: a call there from whoever added
  them rings, once the group has opened, and answering it is joining
  ([calls.md](calls.md#someone-only-offered-the-group)).
  An offer of a group is an offer of the group that succeeds it. Where a
  group someone has been offered is succeeded, by a successor that still
  names them, their device follows it where a member's would
  ([spaces.md](spaces.md#following)), and the offer stands for the
  successor, unanswered as before. Following is not accepting: nothing is
  written for it, in the group or in the account, until the person
  answers the offer.
- **Removing someone** is the owner [succeeding](spaces.md#succession) the
  group with one that leaves them out. Everyone else's devices follow without
  asking, and the conversation, the files and the members carry over, so the
  others see only that someone is gone. Making an admin an ordinary member
  again is done the same way.
- **Leaving** is `leave` ([spaces.md](spaces.md#members-and-roles)). The
  others see that the member left, and stop sending to them. Before it is
  written, software asks two things ([D89](../decisions.md#d89-someone-looks-after-a-group-its-owner-leaves)):
  - *Who looks after it.* An owner's software MUST NOT write their `leave`
    in a group where others remain unless at least one of those others is
    an admin. It asks "Who looks after Garden club?", and makes the members
    chosen admins, by `add_member` with the admin role, in the entry that
    leaves or one before it. That is no succession, and the group stays
    the owner's. This is what software offers: a `leave` without it is
    valid all the same.
  - *Whom they have been passing messages between.* A leaver cannot know
    whether two other members are each other's contacts: that is in their
    own relationships, which the group never sees. What a device can tell
    is what it did itself. It keeps, for each group, which pairs of other
    members it passed messages between, and when it last did, for thirty
    days, on that device alone. Where it did so for two members neither of
    whom names a host in the group's reach nodes, it says so by name
    before the leave: "Your devices have been passing messages between
    Ben and Cy, and neither has named a host in Garden club. They may
    not reach each other once you leave." It offers to introduce them
    first, or to leave anyway. Otherwise it says nothing of it. The
    warning is a guess and says "may"; what is certain is what each
    member's own device reports below.
- **When nothing connects two members**, the group's conversation says so,
  on the device of the one left without a way: "You can't reach Ben right
  now: nobody in Garden club connects you." Silence is wrong. Each device
  judges this from what it knows of itself, so the judgement is certain:
  what this person writes reaches a member who is their trusted contact,
  or names a host, or else goes only to another member who is one of
  those, to pass on; with none of these, nothing carries it. Likewise
  nothing reaches them from a member who is not their contact where they
  name no host there and no other contact of theirs is in it.
- **Coming back.** A `leave` takes no role away. An owner or an admin who
  left, and whose devices still hold the group, adds themselves back with
  `add_member`, and has [accepted](spaces.md#holding-a-space) it by doing
  so. The others' devices take it from them although they left
  ([spaces.md](spaces.md#members-and-roles)), and whoever writes next
  starts a key that is theirs too. Anyone else who left is added back by
  someone who looks after the group.
- **Handing a group on** is the owner succeeding it with a group someone
  else made from it. Each member is asked: "Ana handed Garden club to Ben."
  It is a step of its own: leaving never does it.
- **Introductions.** Two members of a group have been introduced by it, unless
  the group or either member's node says not to introduce. Either may then ask
  to connect: an admin or the owner introduces them as in
  [contact.md](contact.md#introductions), and their software does so unasked
  unless they have said otherwise for that group, by field 7 of its space
  node in their account, so a group lets people meet
  ([D167](../decisions.md#d167-introducing-unasked-is-set-per-group)). It does
  so only for a request that names a member of that group who may be
  introduced, and gives only its own claim about each, never the asker's
  name for whom they meant. Software told otherwise shows its person the
  request, with the asker's name beside their own, and they decide. A
  request naming someone the person has no relationship with cannot be
  said yes to: an introduction is carried in the introducer's
  relationship with each ([D284](../decisions.md#d284-readings-from-node-round-1217c)). A
  request that does not qualify is neither answered nor declined unasked:
  it waits, shown the same way, for the person to decide, since a decline
  would tell the asker what the person never chose to say. Where the person
  introduces them and the one the request names says no, the request is
  answered on the person's side, shown as such ("Ana said no"), and not
  offered again; the asker is not told, and sees what they see of any
  request nobody answers ([D286](../decisions.md#d286-an-introduction-the-other-refused-closes-the-request-untold)).

### A group made for a call

A call with more than two people is a call in a group
([calls.md](calls.md#in-a-group)). Nothing joins two calls together, and no device
stands between people who share no space. Where no group holds just the
people wanted, software makes one for the call: a group like any other,
whose genesis sets the conversation node's field 3 true
([D92](../decisions.md#d92-a-call-with-several-people-is-a-group-made-for-the-call)).
Those on the call share its conversation and its folder, during the call
and after it.

The field changes nothing about how the group works. It says what the
group is for, and software goes by it in these ways and no others:

- **Whether it is one.** A group is made for a call while field 3 of its
  conversation node holds exactly one value, the group's own genesis wrote
  that value, and it is the bool true. The state says which entry wrote
  each value of a field ([state.md](state.md#canonical-state)), and the
  genesis is the entry whose id is the space's, so this is read from the
  state alone, whoever wrote what and whatever role they hold. Any other
  write to the field, by anyone and of any value, a clearing `set`
  included, replaces what the genesis wrote or stands beside it. Either
  way the group is an ordinary one from then on, and nothing in the same
  space sets the mark again. Only a write that stops counting is undone,
  as any entry is when the key that signed it is removed and nothing
  witnesses it ([spaces.md](spaces.md#which-entries-are-valid)): the field
  is then as if it had not been written. A value that a successor carried
  was written in another space, so a successor is made for a call only if
  its own genesis sets the field true; the owner's software does so where
  the group it succeeds was one at the cut, and not otherwise.
- **Listed with calls.** Software lists such a group with its person's
  calls, by when it last had one, and not among their groups. Nothing in a
  space records a call, so each device keeps this for itself: for every
  group it holds or is offered, the last call there that it made, rang
  for or was on, never one it only carried, when that call ended on it,
  and how. That is kept on the device, across restarts, and sent nowhere.
  It follows a group to the group that succeeds it, so that a group
  someone was taken out of is not one that never had a call; and a call
  under way when its group was succeeded is noted, when it ends, for the
  successor.
- **Left when software chooses.** Software may leave such a group without
  being asked. Whether it does, and when, is the software's own choice:
  this specification names no time. It leaves as anyone leaves a group
  ([above](#group)): an owner's software first makes someone who stays an
  admin, and what the device holds of the group is kept or deleted as its
  person chooses, never because software left.
- **Kept by setting it false.** "Keep this group" is a `set` of field 3
  to false. From then on the group is an ordinary one, for every member:
  it is listed with groups, no software leaves it by itself, and nothing
  in that group makes it a call group again. Software writes false, so
  that the state shows what was meant; a clearing `set`, or any other
  value, reads the same. Software offers this to the owner and the
  admins, as it offers the group's other settings, though whose write it
  is plays no part in the reading.
- **Adding to the call is adding to the group**, by whoever may: the owner
  and the admins. Whoever is added is offered the group. Where a call is
  under way, whoever added them rings them into it, and rings nobody else
  ([calls.md](calls.md#ringing-some)), and they answer or do not.
  The owner or an admin makes a member an admin by adding them again with
  that role. Taking a role back, like taking someone out, is the owner's
  [succession](spaces.md#uses).
- **A call between two people is not widened.** It is in their
  relationship and stays there. To bring someone in, software makes a
  group of everyone wanted, ends the first call and rings the group. The
  person who was on the first call is offered the group like anyone, and
  answers the new call or does not: having been on the first is no
  consent to the group. Their device rings for the group once the first
  call has ended there, whichever of the two it heard of first
  ([calls.md](calls.md#a-ring-that-comes-before-a-call-has-ended)).
- **What someone added later reads.** Everything: every member reads a
  group's whole history ([spaces.md](spaces.md#distribution)), so someone
  added to a call reads what its group held before they came. Someone who
  is to have nothing from before is rung in a new group instead. To give
  them a group's present without its past, its owner starts it fresh
  (`group-start-fresh`), a successor marked a fresh start, and adds them to
  it: it starts from what was current, nothing deleted; they read only the
  successor
  ([spaces.md](spaces.md#uses)).
- **Files.** A call group's files are its shared folder, in `Groups` under
  its name, as any group's are. They stay with that group and move only as
  it does, by [succession](spaces.md#succession): a call that moves to a
  new group takes no files with it.

## Applications (normative)

An **application** is a way of exchanging data and what the data means: a
document, named by its hash, that says which kinds of node a space of it
holds and what each kind and field means. A **program** is code that
implements one or more applications. Nothing in a space names a program. A
space of an application names it in its genesis, as `start` field 1 names
a core profile, by the application's name. Why it is so is in
[proposals/applications.md](../proposals/applications.md).

### The application document

*Settled, and not yet in the base.* From
[D382](../decisions.md#d382-counts-days-and-choices-for-light-applications) on,
nothing here changes its meaning, so a document made today keeps its name and
stays valid. It may still gain something, in the two ways [below](#what-may-be-added).
It goes into base 1 once the calendar has run on it
([D123](../decisions.md#d123-the-application-document-waits-for-the-calendar)).

An application document is one record in the [base encoding](encoding.md),
of core kind 14. Its **name** is `BLAKE3` of its encoding, the bytes as
given, which are canonical as every value is. So a document never changes:
a change is a new document, with a new name. A document not yet published
is named the same way, and every change to it while it is a draft is a new
application, which only software not yet released may hold.

| Key | Field |
|---|---|
| 0 | kind = 14 |
| 1 | name, shown to people (text): `Calendar` |
| 2 | one sentence, shown in pickers and offers (text) |
| 3 | retired ([D105](../decisions.md#d105-an-application-is-one-document-and-an-approval-is-for-one-space)) |
| 4 | sharing: `{1: shared (bool: whether a space of it may have members other than its owner), 2: role given to those added unless the owner says otherwise (0 reader, 1 writer)}` |
| 5 | kinds: a list of kind records |
| 6 | words: what each kind and field means, and how software shows it (text) |
| 7 | retired |
| 8 | retired |

A **kind record**:

| Key | Field |
|---|---|
| 1 | kind: an integer of this document, from 1 |
| 2 | name (text) |
| 3 | where it goes: a list of places, each a kind of this document, with 0 for the root |
| 4 | author-owned (bool, false if absent) |
| 5 | fields: a list of field records |

A **field record** is `{1: key, 2: name (text), 3: type, 4: a list (bool, false if absent), 5: choices (a list of texts)}`.
Its key is from 1, below 2^60, and never 15, which is the
[shared rules'](#shared-rules-normative). A **type** is one of:

| Type | Name | A value of it is |
|---|---|---|
| 1 | text | text |
| 2 | integer | an integer |
| 3 | boolean | the integer 0 or 1 |
| 4 | bytes | bytes |
| 5 | time | an integer: milliseconds since 1970 UTC |
| 6 | node | 16 bytes, the id of a node of the same space |
| 7 | member | 32 bytes, the identity id of one of the space's members |
| 8 | file | a [blob reference](blobs.md#references) |
| 9 | record | a record, checked only as being one |
| 10 | day | an integer: days since 1 January 1970, that day being 0; earlier ones are below 0 |

A field that is a list holds a list of values of its type, and nothing else.

**A day is not a time.** A `day` is a square on a calendar, such as a birthday, and
is the same one for every reader wherever they are. A `time` is a moment, which
readers in two time zones see at two hours, and sometimes on two days. A day with
an hour to it is a `time`.

**Choices** are what a text field may hold, in the order they are offered: *want to
read*, *reading*, *read*. Only a field of type text has them, at least one and at
most 100, none of them empty and none twice. A field with choices may be absent
like any other.

**A file's name and kind.** In a value of type file, the reference may carry two
more fields: 5, the file's name (text, at most 255 bytes of UTF-8, with no `/` and
no control character), and 6, its media type (text, such as `application/pdf`, at
most 127 bytes). Both are as the writer said, and a reader trusts neither: the name
is shown and never used as a path, and what the file is, its bytes say. They are no
part of the reference anywhere else.

A space of the application names kind `n` of its document as the integer
`n`. One application is one document: nothing adds kinds to another's,
and a change of meaning is a new application, to which a space moves by
[succession](spaces.md#succession).

**The words** are text with no markup, written by these rules, so that one
text has one encoding: UTF-8 with no byte order mark; each line, the last
included, ending in a single line feed, never a carriage return; single
spaces only; no space at the start or the end of a line; and no control
character but the line feed.

**Malformed.** A document is malformed, and is no document, when it is not
one canonical record of kind 14; when a field in these tables has another
type; when it has field 3, 7 or 8, which are retired; when it has no name,
no sentence, no words or no kinds; when two kind records have one kind, or
two field records of one kind one key; when a kind is 0, a key 15, or a
type not in the table; when its choices are not as said above; when a place names a kind this document does not
have; or when the words break the rules above. A service never uses a
malformed document, from a program or from a space.

### What may be added

- *A new key* in the document, a kind record or a field record. Whoever does not
  know a key ignores it, and goes by the rest; so it may only say something that
  can be ignored without harm.
- *A new type.* Whoever does not know it finds the document malformed, and says that
  the application needs newer software. Documents without it are untouched.

No key and no type gets another meaning, and none is taken away.

### What state takes from it: nothing

State never depends on an application document. A node of a kind no
document declares, in a place its record does not list, or with a field of
the wrong type, is in the state like any other, as the
[shared ops](state.md#operations) have it for any kind. The kinds and
fields of an application are not a profile's restrictions in the sense of
[state.md](state.md#operations): no op in a space of an application violates
the profile because of what its document says, and a field of type node
names no node there, so that whether an entry is accepted for state never
waits on a document. A program is given such a node marked as not fitting
its documents ([apps.md](apps.md#the-application-interface)).

### What the writer's service checks

Before it signs an entry a program asked for, the writer's own service
checks every op against the space's application document, which the
program gave it, and refuses the entry, saying which op and why, unless:

- it is one of `create`, `set`, `move`, `delete` and `restore`;
- a `create` makes a kind the document declares, in a place its record
  lists, with only fields its record declares, each of its type; and of an
  author-owned kind with field 15 = 1, which the service writes itself;
- a `set` or `move` is of a node whose kind, and every field it holds, the
  document declares, and a `set` gives a declared field a value of its
  type, or clears it; a `move` takes it to a place its record lists;
- a text given to a field with choices is one of them, or what the field holds
  already;
- a `delete` or `restore` is of a node of a kind the program knows. What is
  beneath the node goes with it, restorably, as any delete takes it.

The person, in their own window, may delete or restore any node that the
[shared rules](#shared-rules-normative) let them, the owner taking one down
included. These
checks are local, made by the writer's service only; another device never
makes them of entries it receives.

### Document nodes

So that a member whose device has no program for an application still sees
what a space is, a space of an application holds a **document node** for
it: kind 0, under the root.

| Field | Value |
|---|---|
| 1 | the document's name (32 bytes) |
| 2 | the document: its encoding (bytes) |

The document node is created in the space's genesis, with the empty name
([D267](../decisions.md#d267-a-document-node-has-the-empty-name)); one
with another name violates the profile, as for any core kind but a folder,
a file or a link ([state.md](state.md#nodes)). No document declares
kind 0, so no program changes a document node.

A service uses a document node only when `BLAKE3` of field 2 is field 1,
and field 2 is a document that is not malformed. Nothing depends on
document nodes: state, validity and sync are the same without them.

## Reach

A reach node (normative) is one identity's own entry in this space: how
to reach them, and what else they tell its members about themselves
([D74](../decisions.md#d74-trusted-contacts-find-each-other-nearby-by-a-secret-in-the-reach-node)):

| Field | Value |
|---|---|
| 1 | list of host entries, one per host, those the person prefers first |
| 2 | presence secret (32 bytes), set only in a relationship, and only where the other is a trusted contact ([hosts.md](hosts.md#local-discovery)) |
| 3 | locked out: the id (bytes(16)) of the newest epoch of this space whose entries this member holds and cannot open ([spaces.md](spaces.md#a-member-who-cannot-open-an-epoch)) |
| 31084432587055983 | no record: `{1: the id of the account entry that records the person's no}`, where a no emptied field 1 or took a host out of it ([hosts.md](hosts.md#telling-others-where-to-reach-you)). Its key is the bytes of the text `no reco` read as an unsigned big-endian integer, as when it was an extension's field; it keeps that key ([D104](../decisions.md#d104-no-protocol-extensions)) |

A **host entry** is:

| Key | Field |
|---|---|
| 1 | endpoints ([hosts.md](hosts.md#grants)) |
| 2 | the host's static X25519 key |
| 3 | delivery token |

**What goes where.** Whatever a device would dial goes in field 1, as an
endpoint, under a [carrier](evolution.md#carriers-are-named-by-hash) named
by hash where it is not UDP or TCP: a carrier says only how to try, never
whom to trust. Anything else a capability needs here, a secret, a key, a
consent, is a field of its own, one the base defines.
The node is what is [deposited](hosts.md#telling-others-where-to-reach-you)
in mailboxes when hosts change, so it has to fit in one envelope: field 1
above all, and anything added beside it is kept small, or kept elsewhere.

Every identity has one in every space, from the start
([state.md](state.md#nodes)): it is not created, moved or deleted, its id
follows from the identity's, and only that identity sets it. So a member has
exactly one, a [successor](spaces.md#succession) has the same ones, and
whether an op is a member setting its own reach node can be read from the
entry alone, which is what lets a
[reader](spaces.md#members-and-roles) write it. Where two of a person's
devices set field 1 at the same moment, it holds both lists, the one later
in [log order](identity.md) first, and both count, unless either is
empty, cleared, or not a list: then it is empty, since an empty list is how a person
[says no](hosts.md#telling-others-where-to-reach-you). Nobody writes only to
make the two one: they become one when a device next writes its own entry,
or the person says yes or no, which is written even where it adds
nothing. Until then a host named in both, with one token or two, is one
host, read where it first stands, the later list first; and every token it was given for the space
serves, named now or not, until it is revoked: a host takes what is left
under any of them. The order is a preference and binds nobody: a device may use a
host it already has a session with, or one that is nearer.
A `set` of any field of it is its identity's to write, whether or not this
table lists the field. An account space has no use for a reach node.

Tokens in a reach node are valid only for this space ([hosts.md](hosts.md#delivery-tokens)).
The endpoints are the host's, as its grant, or the device node of a host of
the person's own, gives them now. When they
change, the devices of the identity it serves set them in that identity's
reach nodes, since a contact away from home tries no others.
A reach node names a host by its X25519 key alone, as an invitation does, so that
it fits in an [envelope](hosts.md#envelopes): an ML-KEM key would not. What such
a session carries is end to end anyway, and its post-quantum rekey covers the rest.
