# Profiles

Status: draft. Normative where marked; the rest is guidance for
applications.

A **profile** says what a space is for: which node kinds exist, which fields
they have, and who may change what. The core profiles are listed here. An
application can define its own profile, named by the hash of its schema
document, and it gets sync, history, encryption, membership, and backup
without writing any of them. How an application reaches its spaces without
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
| 1 | contact | 1: identity id; 2: petname (empty: none; written empty, not left out, since software before this drops a contact without one); 3: relationship space id; 4: notes; 5: is a guardian; 6: accept introductions from (bool, true if absent); 7: trusted (bool, false if absent); 8: refused (bool); 9: category (text: where the relationship is listed, `People` if absent); 10: met: `{1: how (1 their invitation, 2 this person's, 3 an introduction, 4 their front door), 2: introducer identity, 3: the group it came through, 4: how the invitation travelled, as software says}`; 11: picture: this person's own picture for them (a blob reference, in this space); 12: the name they suggest for themselves, as last heard |
| 2 | space | 1: space id; 2: local name; 3: declined (bool): an offer of it this person said no to; 4: the id of the space it [succeeded](spaces.md#succession), if any |
| 3 | host | 1: grant (signed object bytes) |
| 4 | device | 1: device key; 2: name; 3: is always on; 4: is a host for this identity |
| 5 | secret | 1: purpose (text); 2: value (bytes). Holds the discovery secret and similar. |
| 6 | setting | 1: name (text); 2: value |
| 7 | placement | under a space node: 1: device key; 2: retention policy; 3: where the device shows the space, such as a folder path; 4: light holder ([state.md](state.md#light-holders)) |
| 8 | storage label | under a host node: 1: label; 2: space id; 3: 0 entries, 1 chunks |
| 9 | token | under a host node: 1: token; 2: space id; 3: revoked (bool) |
| 10 | invitation | 1: invitation record; 2: cancelled (bool); 10: met, as a contact's, for whoever uses it: one made for an introduction says so |
| 11 | invitation use | under an invitation node: 1: identity id that used it |
| 12 | member seen | 1: identity id; 2: the name it gave itself; 3: the space it was seen in; 4: accept introductions from (bool, true if absent); 5: refused (bool) |
| 13 | self | 1: the name this person suggests for themselves |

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

Retention policies are 0 full, 1 on demand, 2 full with history
([blobs.md](blobs.md#retention)).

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
  `name (2)`. The number belongs to the view: a device that creates such a
  node again, as when it keeps a folder deleted elsewhere, writes `name`.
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

Git repositories work unchanged. Git's objects are content-addressed and
never conflict. Concurrent changes to a branch's ref file become ordinary
conflict copies, which git users already know how to resolve.

### One folder for everything (guidance)

A person's spaces appear under one folder: on a desktop a folder in their
home, on a phone the application's own storage, and one day perhaps the home
itself. Nothing about it depends on how a platform presents files.

- Its root is the person's files space.
- Beside the files space's own entries, the root holds a folder for each
  category of relationship ([Account](#account), contact field 9): `People`,
  and later others such as `Groups`. A category folder exists while some
  contact is listed in it.
- In a category folder, each relationship's [shared folder](#shared-folder)
  appears under the contact's petname, and follows it when the petname
  changes. Renaming the folder renames the contact. Two contacts with one
  petname appear as `name` and `name (2)`. Refused contacts do not appear.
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

The genesis creates one conversation node. Messages are created under it. A
device shows them in the order they became valid on it, and what became
valid together, such as a new device's first sync, in log order. It keeps
that order with the messages: the order is a record of what its person was
shown, and a restart does not work it out again. An entry
waits for its parents, so a reply always comes after the message it
answers; and a message written with old parents appears when it arrives,
not among what people have already read. Two devices may show messages
written at the same moment in different orders
([D53](../decisions.md#d53-conversations-show-messages-as-they-arrive)).

Editing a message is a `set` on its text. Deleting it is a `delete`. Both
remain in the history, which is honest about what was said: the members
already saw it.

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

### Calls (guidance)

Guidance for now. Ringing someone and carrying a call belong to
[the base](evolution.md#what-belongs-in-the-base), and are to be normative
before it is frozen, together with a way for a `ring` to say which formats
its caller offers. What a call holds never will be.

A call needs no new mechanism. One device sends a `ring` on the space's
ephemeral service to the other members' online devices. Media then flows over
link datagram channels labeled `first16(BLAKE3(space id || call id))`, in
the real-time priority class. What a frame holds is an application's
choice, and the service carries it without looking:
[basics/voice.md](../basics/voice.md) is the one Cardinal's own clients
use.

A signal on the ephemeral service is one message on its own stream, the record
`{0: kind, 1: space id, 2: call id}`, where kind is 1 `ring`, 2 `answer`,
3 `end`, 4 `join` or 5 `ongoing`. In a group, `ring` has `4:` the identity
of whoever called, `join` has `3:` 1 when the device only carries the call,
and `ongoing` has `3:` 1 when two or more are on the call it names.

The call id is 16 random bytes. `end` also answers a `ring` from someone who
is busy or does not want the call, and an `answer` to a call that has ended. A
device takes a signal only from a member of the space it names, or from one of
its own person's devices about a group, and ignores one for a call it does not
know of, unless it is a `ring` or a `join` for a call it would carry.

A call in a group has no centre, so that no device carries everyone's
traffic and members who do not know each other can still talk:

- **Ringing.** A device that is rung passes the `ring` on to the member devices
  it has sessions with, other than the one that rang it, once per call,
  whether or not it rings itself. It rings for a call once, however many
  members pass it on. A `ring` from one of its own person's devices that names
  its person as the caller is a call they made, and does not ring; a caller
  named by anyone else counts for nothing. Rings from one member, passed on or
  not, count towards how often they may ring.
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
  A frame that fails goes nowhere. Since a device passes on only what it
  checked, one whose signature fails against a key the receiver holds was made
  up by the device that sent it, and that link is let go. A device remembers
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
devices. A call that is only ringing gives way to one the person makes.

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
whether members are introduced through the group (bool, true if absent). Only
an admin's or the owner's `set` on that field counts, and only theirs on a
member node: software ignores the others.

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
  [public](spaces.md#public-spaces); joining sets their reach node, which is
  the first entry of theirs. The list is empty if they have no host, or do
  not want every member to have it
  ([hosts.md](hosts.md#telling-others-where-to-reach-you)). Declining
  writes nothing there. Their devices fetch the group from the adder's, and give
  nothing of it to anyone until it opens and shows them both as members: an
  offer can name any space at all.
- **Removing someone** is the owner [succeeding](spaces.md#succession) the
  group with one that leaves them out. Everyone else's devices follow without
  asking, and the conversation, the files and the members carry over, so the
  others see only that someone is gone. Making an admin an ordinary member
  again is done the same way.
- **Leaving** is `leave` ([spaces.md](spaces.md#members-and-roles)). The
  others see that the member left, and stop sending to them.
- **Handing a group on** is the owner succeeding it with a group someone
  else made from it. Each member is asked: "Ana handed Garden club to Ben."
- **Introductions.** Two members of a group have been introduced by it, unless
  the group or either member's node says not to introduce. Either may then ask
  to connect: an admin or the owner introduces them as in
  [contact.md](contact.md#introductions), and their software does so unasked
  unless it has been told otherwise, so a group lets people meet.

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

## Reach

A reach node (normative) lists how to reach one identity about this space:

| Field | Value |
|---|---|
| 1 | list of `{1: endpoints, 2: host static X25519 key, 3: delivery token}`, one per host, those the person prefers first |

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
