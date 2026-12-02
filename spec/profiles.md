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
| public | 5 | its owner, and the writers they choose; readable by anyone |

The members column is what software makes. The rules of a space do not hold
it to its profile: a group whose genesis names no owner is a valid space
whose members are fixed, and software shows it as what its genesis makes it.
A relationship is the exception, because whoever is invited into one
[checks it](contact.md#accepting) before keeping it.

Kinds below are profile-local uints. Fields are numbered per kind.

## Shared rules (normative)

- **Author-owned nodes.** A node created with field 15 = 1 may be set,
  moved, deleted, or restored only by its creator's identity. Messages
  and read markers are author-owned. Anyone may create a node
  under one, as a reaction under a message. An entry with any other op on
  such a node by anyone else is not accepted for state, as a whole
  ([state.md](state.md#operations)).
- **Placeless kinds.** Kind 1 of a relationship and of a group, and kind 11
  of a group, are [placeless](state.md#deletion-yields-to-concurrent-work).
  No other kind of these profiles is: what a person put in a folder goes with
  it, and in an account, where only the person writes, what is under a node
  is about it and goes with it too.
- **Reach.** Every space has one reach node for each identity, which only
  that identity sets (see [Reach](#reach)).

## Account

Each identity has exactly one account space, created by the first device
right after the identity's genesis entry. It is
where a person's devices keep everything about the person that is not shared
with anyone else.

**Which space it is.** A device's account space is the one it made when its
person was set up, or was given by one of the person's own devices when it
was paired, or found under the person's own labels when it was restored
([hosts.md](hosts.md#restore)). Its genesis has the account profile, was
written by the identity itself, and names that identity as owner and nobody
else; a device checks all three. No space that reaches a device any other
way is its account, whatever profile its genesis claims: software never
takes an [offered](spaces.md#holding-a-space) space, or one a contact sent,
for the account, and never reads a person's contacts, hosts, devices or
settings from one.

| Kind | Name | Fields |
|---|---|---|
| 1 | contact | 1: identity id; 2: petname (empty: none; written empty, not left out, since software before this drops a contact without one); 3: relationship space id; 4: notes; 5: is a guardian; 6: accept introductions from (bool, true if absent); 7: trusted (bool, false if absent); 8: refused (bool); 9: category (text: where the relationship is listed, `People` if absent); 10: met: `{1: how (1 their invitation, 2 this person's, 3 an introduction, 4 their front door), 2: introducer identity, 3: the group it came through, 4: how the invitation travelled, as software says}`; 11: picture: this person's own picture for them (a blob reference, in this space); 12: the name they suggest for themselves, as last heard; 13: recovery of: the identity id in field 9 of the invitation it was recorded from ([below](#guardians-and-recovery-normative)) |
| 2 | space | 1: space id; 2: local name; 3: declined (bool): an offer of it this person said no to; 4: the id of the space it [succeeded](spaces.md#succession), if any; 5: no hosts here (bool): this person said no to naming their hosts in it ([hosts.md](hosts.md#telling-others-where-to-reach-you)); 6: read up to (node id): the last message this person read there, kept here while read markers are off ([relationship](#relationship)) |
| 3 | host | 1: grant (signed object bytes) |
| 4 | device | 1: device key; 2: name; 3: is always on: it [helps others](hosts.md#devices-that-help) now, as the device itself says, written when that changes ([hosts.md](hosts.md#hosting-a-contact)); 4: is a host for this identity |
| 5 | secret | 1: purpose (text: `discovery`, `presence`, or another); 2: value (bytes). Holds the discovery secret, the presence secret ([hosts.md](hosts.md#local-discovery)) and similar. |
| 6 | setting | 1: name (text); 2: value |
| 7 | placement | under a space node: 1: device key; 2: retention policy; 3: where the device shows the space, such as a folder path; 4: light holder ([state.md](state.md#light-holders)); 5: under policy 3, the number of days history is kept |
| 8 | storage label | under a host node: 1: label; 2: space id; 3: 0 entries, 1 chunks |
| 9 | token | under a host node: 1: token; 2: space id; 3: revoked (bool) |
| 10 | invitation | 1: invitation record; 2: cancelled (bool); 6: accept introductions from (bool, true if absent), as a contact's, for whoever uses it; 7: trusted (bool, false if absent), likewise; 10: met, as a contact's, for whoever uses it: one made for an introduction says so |
| 11 | invitation use | under an invitation node: 1: identity id that used it |
| 12 | member seen | 1: identity id; 2: the name it gave itself; 3: the space it was seen in; 4: accept introductions from (bool, true if absent); 5: refused (bool) |
| 13 | self | 1: the name this person suggests for themselves |
| 14 | not this host here | under a space node: 1: the host's static X25519 key, as its host entry names it. The person took this host out of the space's reach list by hand |
| 15 | network | 1: the hardware (MAC) address of the network's gateway; 2: mine (bool): this person said it is their network ([hosts.md](hosts.md#a-device-that-can-be-reached-names-itself)); 3: what the device called it when asked, such as its Wi-Fi name |
| 16 | persona | 1: purpose (text: `guardian`, `agent`, or another); 2: entropy (32 bytes) its root is made from, as a recovery phrase's ([identity.md](identity.md#personas)); 3: its identity id; 4: for: the identity it serves, where its purpose has one, such as the person it guards; 5: burned (bool) |
| 17 | guardians | 1: id of a `set_recovery` entry of this identity; 2: list of `{1: the guardian's identity id, as their contact names it, 2: the identity id of the persona they guard this person through}`, one for each commitment of that policy, in its order ([identity.md](identity.md#hidden-guardians)) |
| 18 | approval | 1: device key, of the device where it was made; 2: the program, as that device's platform names it (text); 3: the name the program gave itself; 4: what it covers: the name of a family's root [application](#applications-normative) (32 bytes); 5: may change (bool); 6: revoked (bool); 7: the formats this program is the default handler for on that device ([apps.md](apps.md#approvals)) |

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
the records, in one entry, into the one with the lowest node id: it sets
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

**A successor takes its place.** When a device
[follows](spaces.md#following) a successor, it writes a space node for it,
with field 4 naming the space it succeeded, and from then on everything
recorded for the old space holds for the successor: its local name, its
placements, and the applications granted it. The storage label for the old
space's chunks serves the successor's, and the successor's entries get a
label of their own. Tokens for the old space serve the successor until the
device replaces them ([hosts.md](hosts.md#delivery-tokens)). A person never
sees any of this: the space they had is the space they have.

A device restored from the recovery phrase finds the account space at the
host printed on the person's recovery sheet, as described in
[hosts.md](hosts.md#restore). From the account space it finds everything
else.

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
  over, so that a version written elsewhere meanwhile is kept beside them. A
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
- A file whose content field is in conflict appears as the version last in
  log order under its own name, and each other version as
  `name (conflict, <device name>).ext`. Deleting a conflict copy, or editing
  the main file, writes a `set` that descends from all versions and settles
  the conflict.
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
- Every earlier version of every file is in the history. Restoring one is a
  `set` of the old value.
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
never conflict. Concurrent changes to a branch's ref file become ordinary
conflict copies, which git users already know how to resolve.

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
neither can end it alone. A fresh start is one both agree to, each naming
the same [successor](spaces.md#following).

| Kind | Name | Fields |
|---|---|---|
| 1 | conversation | 1: title |
| 2 | message | 1: text; 2: attachments: list of `{1: name, 2: blob reference, 3: media type}`; 3: in reply to (node id); 15: author-owned = 1 |
| 3 | reaction | 1: text, such as an emoji; 15: author-owned = 1. Created under a message. |
| 4 | read marker | 1: id of the last message read; 15: author-owned = 1. One per member. |
| 5 | folder, 6 file, 7 link | as in the files profile, for the [shared folder](#shared-folder) |
| 8 | introduction | 1: introducer identity; 2: introduced identity; 3: suggested name; 4: note; 5: invitation ([contact.md](contact.md#introductions)); 6: the group it comes through; 7: declined (bool). Made by someone other than the introducer, it asks the introducer to make it |
| 9 | | not used |
| 10 | offer | 1: id of a space the author added the other member to; 2: its name, as the author gives it; 3: its profile |
| 12 | guardian persona | 1: identity id of the persona the author guards the other member through ([identity.md](identity.md#hidden-guardians)); 2: that persona's log, from genesis, as of writing; 15: author-owned = 1. Written by a guardian on accepting the role |
| 13 | guardian request | 15: author-owned = 1. The author asks the other member to guard them |
| 14 | held copy | 1: id of a space the author gives the other member to hold, sealed; 2: it is the account of the person recovered (bool), in a recovery's relationship; 15: author-owned = 1 |
| 15 | held copy full | 1: id of a space the author holds for the other member, whose copy reached what the author's devices will hold; 15: author-owned = 1 |
| 16 | recovery proposal | 1: identity id being recovered; 2: parents for its `recover`: list of entry ids of its log; 3: id of the policy the `recover` acts under; 15: author-owned = 1 |
| 17 | carried entry | 1: identity id being recovered, under whose label the entry is held; 2: one identity entry, as its signed object's encoding; 15: author-owned = 1 |
| 18 | host offer | 15: author-owned = 1. The author offers to host the other member, on the devices the host serving nodes under it name ([hosts.md](hosts.md#hosting-a-contact)) |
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
not it, wherever it is, and software reads nothing from it. It is the
conversation node wherever it has been moved, since kind 1 is
[placeless](state.md#deletion-yields-to-concurrent-work) in a relationship
and in a group: no delete of another node takes it or the messages. It is so
whether or not it has been deleted: what is read from its fields, such as a
group's name, is read all the same, and messages are written under it only
while it is not deleted.

Editing a message is a `set` on its text. Deleting it is a `delete`. Both
remain in the history, which is honest about what was said: the members
already saw it.

**Read markers are the person's to give.** A person may choose not to let
others see what they have read: their devices then never create or move a
read marker, anywhere, and others see their messages as `sent` at most. It
is a setting in the account, `read markers` = false, so it holds on every
device. Software sends read markers unless the person turns them off, and
says, where it is turned off, that others will not see what they have read.
It still shows others' markers where they give them. A marker already
written stays as it is in the history. With markers off, the person's own
devices still agree on what has been read, so that each counts what is new
and withdraws a notice read elsewhere: they keep the position on the
space's node in the account (field 6, the id of the last message read),
which nobody else sees. Where two devices set it at once, a message is
read if either position comes after it.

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
| 16 recovery proposal | a recovery helper and a guardian's persona | the persona, once, on meeting the helper |
| 17 carried entry | a recovery helper and a guardian's persona | either, one node for each identity entry it gives the other |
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
  any other. It fetches the spaces the persona's held copy nodes name, and
  no others.

**Recovery contacts.** A contact recorded from an invitation with field 9
([contact.md](contact.md#invitations)) is a helper or a persona, never a
person. Both sides keep field 9's identity id in contact field 13. On a
guardian's side the contact is the persona's, in its own account, never
the guardian's. Such a contact is trusted, so that sessions open, takes no
introductions, and is listed nowhere a contact is listed; guardian software
shows it as "recovery for" the person.

### Calls (guidance)

Guidance for now. Ringing someone and carrying a call belong to
[the base](evolution.md#what-belongs-in-the-base), and are to be normative
before it is frozen, together with the formats below ([D73](../decisions.md)).
What a call holds never will be.

A call needs no new mechanism. One device sends a `ring` on the space's
ephemeral service to the other members' online devices. Media then flows over
link datagram channels labeled `first16(BLAKE3(space id || call id))`, in
the real-time priority class. What a frame holds is an application's
choice, and the service carries it without looking:
[basics/voice.md](../basics/voice.md) is the one Cardinal's own clients
use.

**Formats.** A `ring` may name the formats its caller offers, in field 5:
a list of documents' names, each the 32-byte `BLAKE3` of the document that
says what its frames hold. An `answer` names, in field 4, those of them the
answering device takes; it names only formats it was offered, and one that
names none takes voice only, as software from before formats does; a
later `answer` on the live call, from either side, changes what its sender
takes ([basics/video.md](../basics/video.md)). A ring that names none is a voice call in [voice.md](../basics/voice.md)'s format.
A device that takes none of the formats offered says that someone called
and that it cannot take the call, and does not ring as if it could. Voice
keeps the call's channel; each other format taken has its own,
`first16(BLAKE3(space id || call id || format name))`, so a device never
decodes frames of a format it did not take. Sound comes first: other
formats use the interactive class, voice the real-time class. A ring stays
within 192 bytes, so it offers at most two formats with a caller. Between
two people only, for now; in a group a `join` will name what that device
takes ([basics/video.md](../basics/video.md)).

**Draft names.** Until a format's document is published, software may name
it `BLAKE3("cardinal draft format: " || short name)`. A draft name is for
software not yet released to the public: a released client names published
documents only, so that a draft is never the way round writing one down.

A signal on the ephemeral service is one message on its own stream, the record
`{0: kind, 1: space id, 2: call id}`, where kind is 1 `ring`, 2 `answer`,
3 `end`, 4 `join` or 5 `ongoing`. In a group, `ring` has `4:` the identity
of whoever called, and `3:` 1 when it is for the people it is sent to and
nobody else (Ringing some, below); `join` has `3:` 1 when the device only
carries the call, and `ongoing` has `3:` 1 when two or more are on the call
it names. An `end`
that a caller sends to stop a person's other devices ringing has `3:` 1 when
one of them answered and 2 when one said no, so that none of them counts the
call as missed; without it, nobody answered.

The call id is 16 random bytes. `end` also answers a `ring` from someone who
is busy or does not want the call, and an `answer` to a call that has ended;
answering a `ring` because a call is already under way, it has `3:` 3
(busy), which the caller shows as busy and does not pass on to the other
devices as a no. An earlier device that does not know 3 reads it as a no. A
`ring` for the call already ringing on a device, from the same caller, is
the same call, not a second one: the device goes on ringing and answers on
the session that rang last. A
device takes a signal only from a member of the space it names, or from one of
its own person's devices about a group, and ignores one for a call it does not
know of, unless it is a `ring` or a `join` for a call it would carry. In a
group its person has been offered and has not accepted, it takes from other
people only the `ring` of whoever added them, and that caller's `end` of it,
and from its own person's devices only the `join` of one that answered,
which stops it ringing (Someone only offered the group, and A caller who
gives up, below).

A call in a group has no centre, so that no device carries everyone's
traffic and members who do not know each other can still talk:

- **Ringing.** A device that is rung passes the `ring` on to the member devices
  it has sessions with, other than the one that rang it, once per call,
  whether or not it rings itself, unless the ring is for some only (below).
  It rings for a call once, however many members pass it on. A `ring` from
  one of its own person's devices that names its person as the caller is a
  call they made, and does not ring; a caller named by anyone else counts
  for nothing. Rings from one member, passed on or not, count towards how
  often they may ring.
- **Ringing some.** A caller may ring some of a group's members and not the
  rest ([D94](../decisions.md#d94-a-ring-may-be-for-some-of-a-group)). Its
  device sends a `ring` with `3:` 1 to the devices of the members its
  person named, and no `ring` to anyone else. A device takes such a ring
  only from a device of the caller it names, rings for it as for any
  ring, and does not pass it on. A `ring` that has a `3:` other than 1 is
  ignored, and a ring that is ignored counts towards nothing, how often a
  member may ring included. Since nobody passes it on, each one is its
  caller asking: it rings even where the device has rung for that call
  before, within how often that member may ring, and so the caller's
  device sends it once to each device for each time its person asks: once
  to the device, on one session, however many sessions it has with that
  device. This is how someone just
  added to a group whose call is under way is rung, the `ring` naming
  that call, and how part of a group is called. For now it reaches only
  members the caller's device has a session with or can find, and those
  are its person's contacts: a member who is not one cannot be rung this
  way. Ringing some makes no call of its own. It is a call in the group
  like any other, rung to fewer: a member who was not rung and calls the
  group is taken into it, as into any call going on there, and a caller
  who rings some where a call is already going on joins that one, where
  their device or one it rings knows of it (Joining again, below).
- **Someone only offered the group.** Being added to a group is an offer
  ([Group](#group)), and until its person accepts, a device takes no part
  in the group's calls: it passes no ring on, links to nothing and carries
  nothing. One thing reaches its person there, a call from whoever added
  them ([D93](../decisions.md#d93-a-ring-reaches-someone-a-group-is-offered-to-and-answering-joins-it)).
  A `ring` rings on such a device when all of this holds:

  - *The offer.* The device holds an offer of a group, written by a
    contact in the relationship the two share, and in the group that
    offer names, an entry of that contact's added its person: a valid
    entry with an `add_member` of them, the genesis included, from which
    no valid `leave` of theirs descends. Any member who is a contact
    could write an offer of a group; only whoever added them may ring.
  - *The group.* The `ring` names the group the offer names, or a group
    that succeeds it, through any number of successions, each of which
    the device follows ([spaces.md](spaces.md#following)): an offer of a
    group is an offer of the group that succeeds it. The group the `ring`
    names has not ended: a `ring` in a group that has been succeeded does
    not ring.
  - *Its members.* The device holds the group the `ring` names, and it
    has opened and shows that contact and its person as members who have
    not left.
  - *The caller.* The `ring` comes from a device of that contact, and
    names them as its caller.
  - *No decline.* The person has not declined the group, nor one that it
    succeeds.

  That contact may ring this person as in any call between the two, so
  nobody rings who could not before. A ring there from anyone else, or
  one that a member passed on, does not ring. The offer and the ring
  travel apart, so a ring can come before the offer has, or before the
  group has opened: a device keeps such a ring, where it comes from a
  contact's own device and names them as its caller, only the last from
  each contact, and rings once the rest holds. Its time runs from when it
  came: kept for no longer than a call rings, it rings for what is left
  of that. It counts once, when it comes, towards how often that contact
  may ring.

  **It rings only while all of this holds.** A device ringing for such a
  call stops as soon as it finds that any of the above no longer holds:
  its person declined the group, on that device or on another of theirs,
  the caller left the group, or the group was succeeded or ended.
  Declined, the call was declined; otherwise it was missed. A group that
  its person joined meanwhile, on another of their devices, is no such
  thing: the call rings on, as a call in a group they are in. And all of
  the above is checked again when the call is answered, not only when the
  `ring` came: where any of it no longer holds, the answer fails and
  joins nothing, and the device stops ringing.

  **Answering is accepting the group.** Software says so where the call
  rings, and takes no answer that does not say the person was told
  ([apps.md](apps.md#requests), `call-answer`). The device joins the
  group as it would on its person's word ([Group](#group)), writing what
  joining writes, with their answer about naming their hosts where they
  must be asked ([hosts.md](hosts.md#telling-others-where-to-reach-you)),
  and then joins the call. Where the group cannot be joined for a reason
  that may pass, as when a question is still unanswered, the call is not
  answered, and goes on ringing. Where the call stops ringing while the
  group is being joined, the group stays joined and the answer fails:
  what was written stays written. Saying no to the call is not saying no
  to the group: it writes nothing, and the offer stays until the person
  joins the group or declines it.
- **A ring that comes before a call has ended.** A call between two
  people that is to take in others is ended, and its people are rung in a
  group ([Group](#a-group-made-for-a-call)). The caller's device ends the
  one call and then rings the other, and does nothing more for it. But
  the `end` and the `ring` travel apart, and the `ring` can come first,
  to a device still on the first call. So the device that is rung waits.
  A device on a call between two people keeps a group's `ring` that comes
  from a device of the person it is on that call with, and names them as
  its caller, and rings once that call has ended. It keeps only the last
  such ring. Its time runs from when it came: kept for no longer than a
  call rings, it rings for what is left of that, and where the call
  between the two has not ended by then it is dropped, and nothing rings,
  as for any group's `ring` that finds a device on a call. A ring kept
  for this may be kept for an offer too, as above: it rings once nothing
  holds it back.
- **A caller who gives up.** A device that called, and leaves the call
  having heard nobody else on it, sends an `end` for the call, with no
  `3:`, to each device it rang: whether it rang the whole group or some
  of it, and whether its person ended the call or it rang out. A device
  ringing for that call stops when such an `end` comes from a device of
  the caller, where a `ring` for the call had reached it from one of that
  caller's own devices, and counts the call as one nobody answered; a
  device keeping a ring for that call, until it can ring, drops it. A
  device that carries the call, and hears someone on it other than the
  caller, takes the `end` for the caller leaving a call that goes on, and
  rings on: on the wire the two are the same `end`. An `end` from another
  member's device stops no ringing: a member who only passed a ring on
  cannot take it back from anyone. So a device rung only by a ring passed
  on is not told, and rings until it stops by itself. Where someone else
  is on the call, the caller leaving ends nothing, and those still
  ringing may yet join.
- **Links.** A device on the call sends `join` on each of its sessions with
  members' devices, its own person's other devices among them. A device on the
  call answers a `join` it had not had on that session with its own, and from
  then on the session is one of the call's **links**; it answers one on a link
  it has already at most every five seconds, since the other may have lost
  its end of it. `end` on a link is that device leaving; the call goes on for
  the rest. A device on the call asks again, every few seconds, any member
  device it has a session with and no link to, so a link that went, or a
  session that is new, is linked within seconds. Those on a call with a device
  are in use ([sync.md](sync.md#neighbours)), so one that lost its sessions
  looks for them again. A `join` naming a group the call is not in is ignored,
  and a link whose device is no longer a device of a member is let go. A device ringing for
  a call stops when another of its person's devices sends it a `join` for that
  call.
- **Frames.** Each frame on a link is `voice (8) || number (4, big-endian) ||
  signature (64) || the application's frame`. The voice is
  `first8(BLAKE3(device signing key))`, and the signature is that key's, over
  `"cardinal call frame v1" || call id || voice || number || the application's
  frame`. A device checks every frame it has not seen against the devices of
  the group's members, as their logs say, before doing anything with it, so
  nobody can speak as someone else, even one that comes straight from the
  device whose voice it is, since it goes on to others who will check it too.
  A frame that fails goes nowhere, so someone just added is heard by a
  device once it holds the entry that added them, and their log. Since a
  device passes on only what it checked, one whose signature fails against
  a key the receiver holds was made up by the device that sent it, and that
  link is let go. A device remembers
  which of each voice's last 512 numbers it has seen, and a frame further
  behind than that is old. A device's first frame on a call has as its number
  the time in fiftieths of a second, so one that left and came back goes on
  past where it was. A device takes at most 500 frames a second from one link,
  and drops the rest unread.
- **Passing frames on.** A device passes a frame it has not seen to its other
  links, except those that asked not to have that voice. It takes each voice
  from two links, those it came on first; one that has brought it nothing for
  two seconds is one of them no more. A link that brings a voice a device
  already takes from two is told `prune`, and sends it no more. To a link that
  pruned a voice, its own voice among them, a device says now and then how far
  it has it, in a `have`, and a device more than ten frames behind a `have`
  asks for the voice on that link again with `graft`. So each voice settles
  into a tree along the quickest paths, held twice over, that heals when a link
  goes, decided by each device from what it sees itself
  ([Plumtree](https://asc.di.fct.unl.pt/~jleitao/pdf/srds07-leitao.pdf)).
  These words are datagrams on a second channel, labeled
  `first16(BLAKE3(space id || call id || "routing"))`: `1 || voice` is
  `prune`, `2 || voice` is `graft`, and `3` followed by up to 64 of `voice ||
  number (4, big-endian)` is `have`. Words about a voice that is not one of the
  group's members' devices are ignored. Every link hears something every two
  seconds, an empty `have` if nothing else, and a link that has said nothing
  for twelve seconds is taken for gone.
- **A few voices.** A device passes on the frames of at most six voices at
  once, those that began speaking first of those heard in the last half
  second, so traffic stays flat however large the group. Software therefore
  sends no frames while its person is silent.
- **Who is on it.** Every five seconds, and when it links, a device on the call
  sends a frame with nothing after its signature: it goes to every link, is
  passed on as any other, at most once a second for each device, and heard by
  no one, and says the device is still there. Anyone heard from in the last
  twelve seconds is on the call, and one that sent `end`, or a `join` saying it
  only carries the call, has left. A device that called is on a live call once
  anyone else is. A device whose person is not on the call says nothing for
  them.
- **Carrying.** A device that [helps others](hosts.md#devices-that-help)
  carries its groups' calls whether or not its person is on them. Rung, or
  asked to link, it links with every member device it has a session with, if
  that is two or more, saying it only carries the call. It passes frames on as
  any device on the call does, has no voice, and is not counted. It carries one
  call in each group, and four at most in all: a carried call nobody has been
  heard on gives way to a newer one in the same group. It stops once it has had
  fewer than two links for twenty seconds, or nobody on the call has been heard
  for fifteen, or it no longer helps others. A device whose person leaves a
  call it carries goes on carrying it while it links two or more.
- **Joining again.** A device rung for a call in a group that has another call
  with someone on it answers with `ongoing` and that call's id. A device that
  called, with nobody else on its call yet, links to the call `ongoing` names
  if two or more are on it, saying it only carries it, and joins it instead of
  its own once it hears someone on it other than the device that said so,
  within eight seconds. Calling a group whose call this device carries, with
  someone on it, joins that call at once; one nobody is heard on is ended
  first. So a person who left a call, or calls while one is going on, is taken
  into it, and nobody can pull them into a call that is not going on. Two who
  call a group at once, before anyone answers, make two calls, and whoever is
  rung joins the first that rings them.

A device that rings asks each session it has with the other person's devices
for an answer, and looks for them at once, through their hosts and its own
devices, ringing any it finds. A session that looks open may be one left on a
network the other device has since left.

Once a call is live, only the device on it can end it. While it is ringing, an
`end` from any of a person's devices ends it, and the caller tells their other
devices. A call answered on one of them, or said no to, was not missed on the
others: in a group, the `join` of their own device says it was answered. A call that is only ringing gives way to one the person makes.

## Group

A group space has one owner, whoever made it, and any number of members with
the other [roles](spaces.md#members-and-roles). Families, teams, clubs, and
congregations are groups. Members who are not [trusted contacts](contact.md#who-a-person-knows)
of each other reach each other through the group's reach nodes, or through a
member connected to both, but only about that group's space.

It has the relationship kinds, and these:

| Kind | Name | Fields |
|---|---|---|
| 11 | member | 1: identity id; 2: the name members see for them; 3: introduce (bool, true if absent) |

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
found by its kind, wherever it is, and deleting a folder takes none of them.
A `move` of one, by whoever, therefore changes nothing anybody sees.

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
a successor, the values these fields carried count for nothing. The owner
sets each of them again in the successor's genesis, where their word counts:
the group's name,
whether it introduces, whether it was made for a call, and every carried
member node's fields, those of a deleted one too, since an admin there may
restore it.

- **Adding someone** is one entry: `add_member`, with the current epoch key
  wrapped for them ([spaces.md](spaces.md#distribution)), and a member node
  with the name the adder chose for them. That name is the adder's to choose:
  what the person calls themselves, what the adder calls them, or an alias
  that keeps someone's other dealings apart. Software offers the name they
  suggest for themselves, never the adder's petname unasked, since a
  petname is the adder's own. Software shows it, and shows a
  member's own petname for anyone who is their contact as well.
- **The offer** goes in the relationship space the adder shares with them, as
  an offer node ([spaces.md](spaces.md#holding-a-space)). Their software shows
  "Ana added you to Garden club", and says so if the group is
  [public](spaces.md#public-spaces). Joining is the first entry of theirs.
  It sets their reach node only where they have a host to name; with none it
  leaves the node unset, and where they do not want every member to have
  their hosts, it writes their no
  ([hosts.md](hosts.md#telling-others-where-to-reach-you), [D75](../decisions.md)). Declining
  writes nothing there. Their devices fetch the group from the adder's, and
  with it the identity logs of everyone its entries name, which the
  adder's devices give them for this: its owner may be nobody they know,
  and without the owner's log the group cannot be judged, nor the offer
  shown. They give nothing of it to anyone until it opens and shows them
  both as members: an offer can name any space at all. Until they join,
  one thing reaches them from the group: a call there from whoever added
  them rings, once the group has opened, and answering it is joining
  ([Calls](#calls-guidance)).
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
  written, software asks two things ([D89](../decisions.md)):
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
  unless it has been told otherwise, so a group lets people meet.

### A group made for a call

A call with more than two people is a call in a group
([Calls](#calls-guidance)). Nothing joins two calls together, and no device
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
  ([Calls](#calls-guidance), Ringing some), and they answer or do not.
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
  ([Calls](#calls-guidance)).
- **What someone added later reads.** A group shares its history with
  those added later unless its policy says otherwise
  ([spaces.md](spaces.md#distribution)), so someone added to a call reads
  what its group held before they came. A group can be made with a policy
  that does not share it. Someone added to such a group is given the keys
  from that entry on, and can open nothing from before it, the genesis
  included. How they then judge the group, and what they are given of its
  state, this specification does not yet say
  ([later.md](../later.md#calls-with-several-people)). Until it does,
  software adds nobody to a group that does not share its history, nor
  adds back someone who left it: whoever is to join its call is rung in a
  new group, which gives them nothing of the old one.
- **Files.** A call group's files are its shared folder, in `Groups` under
  its name, as any group's are. They stay with that group and move only as
  it does, by [succession](spaces.md#succession): a call that moves to a
  new group takes no files with it.

## Public

A public space publishes. Its policy has `public = 1`, so its epoch keys are
in the clear ([spaces.md](spaces.md#public-spaces)), and its writers are the
members.

| Kind | Name | Fields |
|---|---|---|
| 1 | profile | 1: suggested name; 2: picture (blob reference); 3: about (text) |
| 2 | post | 1: text; 2: attachments; 3: in reply to: `{1: space id, 2: node id}` |
| 3 | front door | 1: invitation ([contact.md](contact.md#front-door)) |
| 4 | link | 1: public address of another public space ([contact.md](contact.md#following)); 2: label |
| 5 | folder, 6 file | as in the files profile, for publishing software, documents, and media |

Replies to someone else's post are posts in the replier's own public space,
pointing at the original. No one writes into anyone else's space without
being made a member.

## Applications (normative)

An **application** is a way of exchanging data and what the data means: a
document, named by its hash, that says which kinds of node a space of it
holds and what each kind and field means. A **program** is code that
implements one or more applications. Nothing in a space names a program. A
space of an application names it in its genesis, as `start` field 1 names
a core profile, by the application's name. Why it is so is in
[proposals/applications.md](../proposals/applications.md).

### The application document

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
| 3 | parent: the name of the application this one adds to, for a child (32 bytes) |
| 4 | sharing: `{1: shared (bool: whether a space of it may have members other than its owner), 2: role given to those added unless the owner says otherwise (0 reader, 1 writer)}` |
| 5 | kinds: a list of kind records |
| 6 | words: what each kind and field means, and how software shows it (text) |
| 7 | translates: for a translation, the name of the document whose words these are (32 bytes) |
| 8 | language: a BCP 47 tag (text), such as `en` |

A **kind record**:

| Key | Field |
|---|---|
| 1 | kind: an integer of this document, from 1 |
| 2 | name (text) |
| 3 | where it goes: a list of places, each an integer, a kind of this document, with 0 for the root, or `{1: name of an ancestor, 2: a kind of that document}` |
| 4 | author-owned (bool, false if absent) |
| 5 | fields: a list of field records |

A **field record** is `{1: key, 2: name (text), 3: type, 4: a list (bool, false if absent)}`.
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

A field that is a list holds a list of values of its type, and nothing else.

**The words** are text with no markup, written by these rules, so that one
text has one encoding: UTF-8 with no byte order mark; each line, the last
included, ending in a single line feed, never a carriage return; single
spaces only; no space at the start or the end of a line; and no control
character but the line feed.

**Malformed.** A document is malformed, and is no document, when it is not
one canonical record of kind 14; when a field in these tables has another
type; when it has no name, no sentence, no words or no kinds; when a
translation has no language, or has a parent or sharing; when two kind records have one
kind, or two field records of one kind one key; when a kind is 0, a key 15,
or a type not in the table; when a place names a kind this document or that
ancestor does not have, or a document that is not its ancestor; when a
child's parent is itself or one of its own descendants; or when the words
break the rules above. A service never uses a malformed document, from a
program or from a space.

### Families

A document that names a parent in field 3 is a **child** of it; an
application with its children, and theirs, is a **family**, and the one at
its top, with no parent, is its **root**.

- **A child adds its own nodes, and nothing else.** A space names kind `n`
  of the root as the integer `n`, and kind `n` of a child as the 32 bytes
  `BLAKE3(child's name || varint(n))`, so no two documents' kinds meet. A
  child declares no field on a kind of another document, and changes no
  meaning of one.
- **A space names its root.** `start` field 1 of a space of a family names
  its root. Nothing names the children a space holds but their nodes.
- **A change of meaning is a new root**, to which a space moves by
  [succession](spaces.md#succession).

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
checks every op against the documents the program implements and is
approved for, with their ancestors, and refuses the entry, saying which op
and why, unless:

- it is one of `create`, `set`, `move`, `delete` and `restore`;
- a `create` makes a kind those documents declare, in a place its record
  lists, with only fields its record declares, each of its type; and of an
  author-owned kind with field 15 = 1, which the service writes itself;
- a `set` or `move` is of a node whose kind, and every field it holds, the
  program knows from those documents, and a `set` gives a declared field a
  value of its type, or clears it; a `move` takes it to a place its record
  lists;
- a `delete` or `restore` is of a node of a kind the program knows. What is
  beneath the node goes with it, restorably, as any delete takes it.

The person, in their own window, may delete or restore any node. These
checks are local, made by the writer's service only; another device never
makes them of entries it receives.

### Document nodes

So that a member whose device has no program for an application still sees
what a space is, a space holds a **document node** for each application
used in it: kind 0, in every space of an application, under the root.

| Field | Value |
|---|---|
| 1 | the document's name (32 bytes) |
| 2 | the document: its encoding (bytes) |

The root's document node is created in the space's genesis. A child's is
created by the writer's service in the entry where a node of a kind of that
child is first created in the space, where the space has none for it yet.
A service may create one for a translation beside it. No document declares
kind 0, so no program changes a document node.

A service uses a document node only when `BLAKE3` of field 2 is field 1,
and field 2 is a document that is not malformed. Nothing depends on
document nodes: state, validity and sync are the same without them.

### Translations

The original words prevail. A **translation** is a document of its own,
with field 7 naming the original and field 8 its language: its name,
sentence and words are in that language, and its kinds are the original's,
with the same kinds, places, author-owned marks, and fields with the same
keys, types and lists; only their names differ. It has no parent and no
sharing. A translation whose kinds are not so is not a translation of that
document, and a service shows nothing of it. Software shows the words of a
translation from an approved program first, then one from a document node
of the space, then the original's.

## Reach

A reach node (normative) is one identity's own entry in this space: how
to reach them, and what else they tell its members about themselves
([D74](../decisions.md)):

| Field | Value |
|---|---|
| 1 | list of host entries, one per host, those the person prefers first |
| 2 | presence secret (32 bytes), set only in a relationship, and only where the other is a trusted contact ([hosts.md](hosts.md#local-discovery)) |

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
consent, is a field of its own: one the base defines, or one an extension
defines, keyed by its name ([evolution.md](evolution.md#fields-in-a-base-node)).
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
The endpoints are the host's, as its grant gives them now. When they
change, the devices of the identity it serves set them in that identity's
reach nodes, since a contact away from home tries no others.
A reach node names a host by its X25519 key alone, as an invitation does, so that
it fits in an [envelope](hosts.md#envelopes): an ML-KEM key would not. What such
a session carries is end to end anyway, and its post-quantum rekey covers the rest.
