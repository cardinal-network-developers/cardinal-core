# Proposal: closing Cardinal, the application boundary

**Agreed 2026-11-21/22, being built. Not normative.** The application
document, document nodes, families, translations and the change rule are
now normative in [profiles.md](../spec/profiles.md#applications-normative),
approvals and the application interface in [apps.md](../spec/apps.md#approvals);
the calendar and meals documents are drafts in [basics/](../basics/calendar.md).
This file stays as their rationale. The author's answers
are in [Answers](#answers), and the sections before them say what was
agreed. Once built, it is folded into [apps.md](../spec/apps.md),
[profiles.md](../spec/profiles.md), [identity.md](../spec/identity.md#personas),
[evolution.md](../spec/evolution.md), the Basics and decisions, and this
file goes.

## What it is for

Stage 3 of the road agreed on 2026-11-13: close Cardinal by building the
calendar on a designed application interface, then freeze only what has
been built. When it is done, Cardinal is the service, the person's own
window, and the base. Everything else is an application on a frozen base:
the calendar first, then family chat, the circle feed and the schoolhouse.

[apps.md](../spec/apps.md) already says the shape: the service holds
everything, the person approves what a program may see in a picker the
service draws, programs see members as handles, and their writes are
signed as the person. Three things are missing, and they are what this
proposal designs:

- **What an application is.** The spec names an application's profile "by
  the hash of its schema document" and never says what that document
  holds, nor how a program relates to it.
- **Approvals.** The node has none. The only local interface is the
  person's own, a socket any of their programs can open, which sees
  everything.
- **Programs that act on their own.** apps.md calls them agents;
  [D78](../decisions.md#d78-a-person-may-hold-personas-identities-kept-in-their-account-for-one-purpose) made personas the general tool for identities
  held for one purpose. How a program gets one is unsaid.

The test case throughout is Hearth, a household's kitchen wall. Today it
is one program that does everything: it reads two people's Google
calendars, keeps meals and notes in a file of its own, carries household
calls, and takes a bot's writes over HTTP with a bearer token. On Cardinal,
the Cardinal window on the wall does calls, a calendar program does
calendars, and the wall builds its views from calendars two people chose
to share with it. In what follows the two are Ben and Ana, the spec's
usual names.

## 1. What an application is

An **application** is a way of exchanging data, and what the data means:
a document, named by its hash, that says which kinds of node a space of
it holds and what each kind and field means. A **program** is code that
implements one or more applications. Ana's calendar program and Ben's
may come from two makers; both implement the calendar application, so
both open the same spaces, and that is goal 4, share without choosing how.

The core only stores and sends. It never depends on what an application
means. The person chooses the applications they are interested in, and
which programs implement them on each device ([Approvals](#3-approvals)).

**Nothing in a space names a program.** A space's genesis names its
application in `start` field 1, as it names a profile now. A program
changes with every update, and its spaces and approvals must not. On a
device the service knows a program by what the platform says of it: an
Android package and its signing certificate, a Flatpak application id, a
macOS bundle and team, a Windows package family. That name is local and is
never written into a space.

**Cost.** There is no name for "this program" that holds across
platforms, so an approval does not follow the person to another device by
itself (section 3). On a platform that names nothing, a plain Linux
desktop, the service cannot tell one program from another
([The limit](../spec/apps.md#the-limit)).

### Families

An application document is final once published, as every Basic is. A
later document may add to one by naming it as its **parent**: it is a
**child**, and an application with its children, and theirs, is a
**family**.

- **A child adds its own nodes, and nothing else.** Its kinds are named by
  its hash, kind `n` of a child being `BLAKE3(child's name || varint(n))`,
  so they never meet another document's. It never adds a field to a node of
  its parent's kinds, and never gives an old kind or field a new meaning.
  Unknown kinds are already kept intact ([D63](../decisions.md#d63-a-node-of-an-unknown-kind-is-kept-and-not-shown)), so a
  calendar space can hold what a child writes and a program that knows only
  the parent shows the rest.
- **A space names its root application**, the one at the top of the
  family, and nothing names the children it holds but their nodes.
- **Approving a program for a family covers the family's spaces**, children
  and all, and the picker says so plainly.
- **Additions are children; a change of meaning is a new root.** Spaces
  move to a new root by [succession](../spec/spaces.md#succession), which
  can move a whole space for good, once the person understands the risk.
  Where a family grows unwieldy, the answer is a new application. A
  program may be approved for both calendar 1 and calendar 2 and keep both
  kinds of space, or move its person's spaces from one to the other.

Until published, a draft application is named
`BLAKE3("cardinal draft application: " || short name)`, as formats are by
D73, and only in software not yet released.

### Formats, handlers and previews

Within an application, and among plain files, some things are
**formats**: an event to import, a letter, a photo. A format is a media
type, such as `text/calendar`, or one an application names by hash.
Handlers and previews are Basics, not base.

- **Handlers.** For each format, on each device, the person approves which
  programs may open it. Several may, a viewer and an editor say, and one is
  the **default handler**: the first approved, until the person chooses
  another. A program approved later never takes over by itself. "Open
  with" offers the others, just once or always. A link to something in a
  space opens in the default handler of its format.
- **Previews.** The default handler also gives previews, and there is no
  separate preview program. A preview is a declarative record, drawn by the
  window and never run: a title, a few lines, the format's name, and an
  optional image that must have a description, all capped in size. The
  sender's preview travels with what was sent, marked as the sender's. The
  receiver's handler may draw its own in the same shape, and then its own
  wins. With neither, the window shows the name, the size and "Open with".
- **Copies.** An event sent in a conversation, a base space, is an
  attachment: a copy. The receiver's handler imports it into a calendar of
  their choosing, and its RFC 5545 `UID` lets a later copy update it.
  Replies come later.
- **Files in no application** live in the files space, or as attachments.
  There are two levels. At the first, one file is handed to a handler to
  open, and an edit saves that file back through the service; that needs
  no approval. At the second, a program is approved for a format over the
  files space, or beneath one folder of it, such as `People/Ana`
  ([one folder](../spec/profiles.md#one-folder-for-everything-guidance)),
  and never over conversations.

## 2. What an application document holds

An application document is a record in the base encoding
([encoding.md](../spec/encoding.md)), so that every service can read it and
its hash is over its exact bytes. Its words, for people who implement it,
are a field inside it.

| Key | Field |
|---|---|
| 1 | name, shown to people: `Calendar` |
| 2 | one sentence, shown in pickers and offers: "Events, shared with the people you choose" |
| 3 | parent: the name of the application this one adds to, for a child |
| 4 | sharing: `{1: shared (bool: whether the space may have members other than its owner), 2: role given to those added unless the owner says otherwise (0 reader, 1 writer)}` |
| 5 | kinds: a list of kind records, below |
| 6 | words: what each kind and field means, and how software shows it, in plain text |
| 7 | translates: for a translation, the name of the document whose words these are |
| 8 | language: a BCP 47 tag, such as `en` |

The words are plain text with no markup, written by the text rules of the
drafts' Hashable String Format: UTF-8 with no byte order mark, each line
ending in a single line feed, single spaces only, no space at the start or
end of a line, and no control character but the line feed.

A **kind record**:

| Key | Field |
|---|---|
| 1 | kind: a document-local integer, as the core profiles' are |
| 2 | name |
| 3 | where it goes: a list of kinds it may be created under; 0 is the root |
| 4 | author-owned (bool): always created with field 15 = 1 ([profiles.md](../spec/profiles.md#shared-rules-normative)) |
| 5 | fields: a list of `{1: key, 2: name, 3: type, 4: a list (bool)}` |

A field's **type** is one of: text, integer, boolean, bytes, time
(milliseconds since 1970, an integer), node (the id of a node in the same
space), member (the identity id of one of the space's members), file (a
[blob reference](../spec/blobs.md#references)), or record (checked only as
being one).

What it does not hold: ops, code, permissions, addresses, or anything
about how a program looks. An application uses only the shared ops
`create`, `set`, `move`, `delete` and `restore`
([state.md](../spec/state.md#operations)); `checkpoint` is the
service's. One that truly needs a new op defines it as an extension, which
none of the uses ahead do.

### What the service does with it

- **Checks its own programs' writes.** Before signing, the service checks
  every op a program asks for against the documents the program is
  approved for, and their ancestors: the kind exists, it goes where its
  record says, each field has its type, an author-owned kind is created as
  one. It refuses anything else and says which op and why. A buggy program
  on this device cannot put a malformed node in the space.
- **Lets a program change only what it knows.** A program sets or moves
  only a node whose kind, and every field it holds, the program knows from
  those documents. It deletes only a node of a kind it knows, and what is
  beneath the node goes with it, restorable as any delete is. The person,
  in the window, may delete or restore anything.
- **Translates.** A member field holds an identity id in the space and a
  handle at the interface. A file field holds a blob reference in the
  space, with its key, and a file handle at the interface. Without the
  types the service could not do either, and the program would see
  identity ids and keys.
- **Draws pickers and offers** with the name and the sentence:
  "Calendar: Events, shared with the people you choose".

These checks are made by the writer's own service, on its own device, and
only there.

### What it does not do: decide state

State never depends on an application document. Another member's software
may write a node the document does not allow, or a field of the wrong type,
as an older or newer or buggy program might; the node is in the state like
any other, as D63 has it for unknown kinds. The service gives it to the
program marked `fits: false`, and the program shows what it can.

**Why.** Then every holder computes the same state with or without the
document, or with a child that adds to it, a host that holds the space
without reading it included; nothing about validity waits for a document
to arrive; and no application's document is ever something the base
evaluates. The check that matters for honest software is at the writer's
own service, and against dishonest software no document would help: a
member who may write may write nonsense in any application.

**Cost.** A space can hold nodes its own program does not expect, so
every program has to step over them. That is already the rule for the
files space.

### The documents travel with the space

A member whose device has no calendar program should still see "Ana
shares a calendar with you" and not "an unknown space". So a space holds a
**document node** for every application used in it: the root
application's in the space's first entry, and each child's written by the
writer's service in the entry where the child is first used there. A
document node holds the document as a file. A service uses one only when
the document's hash is the name it stands for, and nothing depends on
document nodes: state, validity and sync are the same without them.

**Translations.** The original words prevail. A translation is a document
of its own, words only, with field 7 naming the original; it has the
original's kinds and fields, which the service checks, and nothing more.
The window shows the words of a translation from an approved program
first, otherwise from a document node of the space marked as a
translation, otherwise the original. Choosing a program is choosing its
translation, and that is a place to put trust. Before that, the only one
to trust is the friend who brought the data.

**Cost.** A few kilobytes in every space of an application, since dedupe
stays per space, and one node kind every profile shares, which is why it
has to be decided before the freeze.

**Open.** How applications and programs reach people, and how a device
learns which programs implement which applications, is not solved here.

## 3. Approvals

### What an approval is

An **approval** is a person's say that, on one device, one program, named
as the platform names it, may see, or see and change, every space of one
application family: those the person has now and those they come to have
later. It never gives more than the person's own role: a calendar Ana
shares with Ben to see stays seen-only whatever Ben approved. There
is no narrowing to some spaces of a family, for now; what should see only
some of them is a persona, as the wall is (section 5).

The person's handler choices (section 1) are kept in the same record.

### Giving

A program asks; the service draws; the person's choice is the approval,
the powerbox of apps.md. On a device with a Cardinal window, the window
draws the picker on the service's behalf, as it draws everything else the
service says. The program is never told what was offered, only what was
chosen.

- **A family**: "Calendar may see and change every calendar you have, and
  those shared with you later." This is what the wall needs, since Ana may
  share a second calendar next month, and the wall should not need anyone
  to pick again.
- **A new space**: "Calendar wants to start a calendar: *name*." The
  service makes it, with the application, the person as owner, and its
  document node in the first entry.
- **A format** of plain files, over the files space or one folder of it
  (section 1).

**Sharing** goes the same way. The program asks `share` for one of its
spaces; the service draws the person's contacts, with the application's
default role for each and a way to change it; the person chooses; the
service writes `add_member` and delivers the offers through the
relationships, as for any space ([spaces.md](../spec/spaces.md#holding-a-space)).
The program learns the members' handles afterwards, and never sees the
contact list.

**Offers are the person's.** An offer of a space arrives in the Cardinal
window like a group's: "Ana shares a calendar with you: Ana's calendar."
Accepting is the person's act, in the window, including the question of
naming their hosts there (D64). No program accepts anything. The window
may hold one rule, off by default: "accept without asking from" the
contacts the person names, for the families they have approved. Once
accepted, a space of a family a program is approved for is that program's
to see, and `watch` tells it.

### Seeing and revoking

An approval is kept in the account, so the person sees every approval on
every device in one place and may revoke any of them from any device. The
account gains one kind:

| Kind | Name | Fields |
|---|---|---|
| 18 | approval | 1: device key, of the device where it was made; 2: the program, as that device's platform names it; 3: the name the program gave itself; 4: what it covers: the name of a family's root application, or `{1: format, 2: folder}` for plain files of a format, beneath one folder of the files space where field 2 names one; 5: may change (bool); 6: revoked (bool); 7: the formats this program is the default handler for on that device |

Software lists approvals by program and device: what each sees, whether
it may change it, when it last wrote, and how much it has written. Revoking
sets field 6, and the device holding the approval stops at once when it
sees it. Revoking changes nothing in the space. What the program already
read, it has; a person cannot unshare what was shared.

**Per device.** An approval is made on the device where the program runs.
When the same program asks on another of the person's devices, the picker
shows the choice made elsewhere, already ticked: "as on the laptop". One
tap, and the person sees it happen.

**Why.** Nothing can tell the service on the phone that the program asking
there is the program approved on the laptop. A rule that carried approvals
by the name a program gives itself would give the laptop's calendars to
any program on the phone that said "Calendar".

**Cost.** One tap on each device for each program. An approval revoked on
one device takes effect on another when that device next syncs the
account.

### What the service enforces

Whatever the program asks, the service:

- reads and writes only spaces of families the program is approved for,
  and only as the approval and the person's role allow;
- writes only the shared ops, on kinds of those documents, after checking
  them as section 2 says, one entry per `write`;
- writes no control op: no `add_member` except through the share picker,
  no `leave`, `succeed`, `set_policy`, `set_protocol`, `keep` or `rotate`,
  which stay the service's and the person's;
- never writes the person's reach node, hosts, or anything of the account
  but the approvals it records;
- gives members, spaces and files as handles, opaque and different for each
  program on each device, so that two programs cannot match their handles,
  and no handle names anything outside its space;
- carries ephemeral messages and real-time channels for an approved space
  only to its members' devices, over its own sessions;
- gives no key, identity log, address, host, token, other space, other
  program, or the person's contacts, devices or guardians.

Isolation is as good as the platform's sandbox, as apps.md says. On a
plain Linux desktop every program runs as the person and can open the
service's files, so there an approval records what the person chose to
install, and protects nothing. The picker says so in a sentence, "Any
program on this computer could read all of your Cardinal data", and
approves all the same. Full enforcement waits for a system built for it,
CardinalOS. On the wall that matters little, for the reason in section 6:
the wall holds only the wall's own identity.

### Writing when there is something to say

Spaces only grow. A program writes one entry when the person did one
thing: added an event, moved it, said dinner is tacos. It never writes a
clock, a view, a "last seen", or a heartbeat; what is live goes as an
ephemeral message. There is no limit on what a program writes. The
approvals list shows how much each has written, so that a noisy one is seen
and revoked; a tripwire can come later if one is needed. Entries are not
deduplicated, only chunks are.

## 4. The application interface

A second endpoint beside the person's own, in the same encoding and with
the same framing ([interface.md](../interface.md),
[D82](../decisions.md#d82-no-json-in-the-specification-the-local-interface-is-the-base-encoding)): one record of the base encoding per message, key
0 a request's number from its own table, `hello` with `api`, and `watch`
for events that carry only a sequence number. It is read, when debugging,
through the text rendering, as the person's interface is. On Linux it is
its own socket; for a Flatpak program it is passed into the sandbox, as
the desktop portals are, and the service learns the program's id from its
peer. On Android it is a bound service, and the calling package is the
program. A program speaks only this endpoint.

| Request | Answers |
|---|---|
| `hello` `name` `applications` | gives the documents themselves; answers `api`, each application's name as the service hashed it, whether this platform isolates the program (`isolated`), and what it is approved for |
| `approve` `family` `change` | the service draws the picker for a family; answers what was approved, or nothing if the person said no |
| `new-space` `application` `name` | a new space, owned by the person, with its document node |
| `spaces` | the spaces it may see: handle, the person's name for it, application, whose it is (a member handle), whether this program may change it |
| `members` `space` | handles, with the person's petname and picture handle for each where they have one, role, whether it is the person, whether they have left |
| `nodes` `space`, and `parent`, `kind`, `after` | nodes, each with id, kind, parent, name, fields, and `fits`; a field that two people set apart has both values, each with its author's handle, which the program shows as two versions; `after` a sequence number gives only what changed since |
| `write` `space` `ops` | one entry of `create`, `set`, `move`, `delete`, `restore`, parents by id or by [index](../spec/state.md#a-node-made-in-the-same-entry); answers the new nodes' ids and `state`, `waiting` or `sent`, as for a message |
| `file-put` `space` `from` | makes a file in the space from bytes the program hands over, and answers a file handle to put in a field |
| `file-get` `space` `node` `field` | gives a file's bytes, fetching what is not here |
| `share` `space` | the share picker; answers the members afterwards |
| `send` `space` `data` | an ephemeral message to the space's members' online devices; those that come arrive on `watch` |
| `watch` | events: `changed`, with a space's handle and a sequence number, once at the start and whenever something changed; `open`, with a file handle and its format, when the person opens something this program handles |
| `preview` `file` | the program, as a format's default handler, gives the preview record for a file |
| `persona` `name` `why` | section 5 |

Each request, field and event gets its number in the interface's own
tables, as the person's interface has them; none is given here. Real-time
channels for a space, as `call-media` carries a call's, come later, with
the first application that needs them.

The interface is a document of its own, not part of the base: it is local,
between a service and its programs, and differs by platform in how it is
reached. It is versioned by `api`, with one promise from version 1:
requests are added and never change meaning. `approve`, `open` and
`preview` are added before version 1. That is what lets a program built
today still run on the frozen base.

### How it differs from the person's interface

| | The person's interface | The application interface |
|---|---|---|
| Who speaks it | the Cardinal window, the person's own | any program |
| Sees | everything the person has | the spaces of the families it is approved for |
| Names things by | the person's names, and identity ids where it must | handles |
| Speaks | the base profiles, request by purpose: `conversations`, `say`, `files`, `call-start` | any approved application, by node: `nodes`, `write` |
| Decides meaning | the service, so that every window behaves the same | the program; the service checks shape only |
| Writes | anything the person may, control ops included | the shared ops on its applications' kinds |
| Setup, pairing, devices, contacts, hosts, invitations, calls | yes | none |

The difference in the fifth row is the reason for two interfaces and not
one. The window draws what the service says, because for the base the
service decides what a message or a folder means. For an application only
the program knows what an event is, so the service gives it nodes and
keeps out of the meaning.

**Cost.** Two interfaces to keep. The person's interface is not
generalized into the application one, because then any program with an
approval would also be a window.

## 5. Programs that act on their own

A program acts as the person on the person's device, and that is enough
for most. It needs an identity of its own when:

- its acts should not read as the person's: a bot that plans meals, an
  importer that copies a Google calendar in each night, an AI that marks
  homework;
- it runs where none of the person's devices is: a server, a machine in a
  classroom, the kitchen wall;
- it should be cut off without touching the person.

Such an identity is a **persona** ([D78](../decisions.md#d78-a-person-may-hold-personas-identities-kept-in-their-account-for-one-purpose)). The program
asks `persona` with a name and a sentence. The service draws: "Calendar
would like to act on its own, as Meal bot: to add meals from your
messages. It will be shown as your agent." A yes makes the persona,
purpose `agent`, in the account, and lets the program act as it. The
person then adds the persona to spaces, through the same share picker,
where it is listed among the person's own: "Yours: Meal bot". Its
`add_member` names the person as principal (field 3), written by the
person, so everyone sees "Ben's Meal bot", verified. It writes as
itself, signed by a device key of its own on the device where it runs.

**On a device of its own.** A persona that runs where none of the person's
devices is gets that machine as a device of its own. From the laptop,
"Add a device to Meal bot" pairs the machine as any device is paired, with
a code; the persona's root, held in the person's account, signs the
`add_key`. Only the persona's root adds its devices. The machine then holds
the persona's device key, the persona's own account space and the
persona's spaces, and not the person's account or anything else of
theirs. A persona's spaces are held only on devices that act as it.
identity.md says today that each of the person's devices that acts as a
persona adds a key of its own; this widens it to any device the person
pairs to the persona, which needs a sentence and no new op.

**Acting as it.** On a device that acts as a persona, the window has a
switch, "Act as Kitchen wall", and what the person does there is the
persona's. A person sharing with a persona is told whose it is: "Ben
can see what you share with Kitchen wall."

**Burning.** Revoking the approval to act as a persona offers to burn it:
the persona leaves its spaces, and the account marks it burned. A stolen
machine that held only a persona costs that persona's spaces, and the
person removes its key from the laptop, since the person holds the root.

An agent that is not anyone's persona, such as a tutoring service run by
someone else, is its own identity, as apps.md says. Nothing changes for it.

**Cost.** A persona is about 6 KB at genesis and a node in the account. A
persona on its own device needs reach of its own: reach nodes in its
spaces and a presence secret for those who trust it, which D78's "shares
nothing its purpose does not need" allows, since here its purpose needs
them.

## 6. The calendar, end to end

### The calendar application

A draft, to show the size of the thing. Values are RFC 5545's, the format
every calendar already speaks, so an importer copies and nothing is
invented: a date is `20261121`, a time `20261121T180000`, a zone an IANA
name, a repeat an `RRULE` value. Each value is in RFC 5545's one canonical
form, zones are IANA names only, and there is no `VTIMEZONE`. Hearth's own
`RecurrenceRule` is a subset of it. The document says that these are
Earth's civil times.

| Kind | Name | Goes under | Fields |
|---|---|---|---|
| 1 | calendar | root | 1: name; 2: colour, as a hint; 3: zone; 4: frame: absent for Earth, otherwise the name of a frame document |
| 2 | event | root | 1: title; 2: start (date or local time); 3: end, inclusive for dates; 4: zone (absent: the calendar's, or floating); 5: all day; 6: location; 7: notes; 8: repeat (`RRULE` text); 9: for (list of members); 10: tags (list of text); 11: uid: the RFC 5545 `UID`, by which a copy or an import finds the event again |
| 3 | change | event | 1: the occurrence (date or local time); 2: cancelled; 3–8: as the event's, for this occurrence only |

**Frames.** A calendar's frame says whose clock its times are on. A
calendar with no frame is on Earth's civil time. One with a frame its
program does not know is never shown as Earth times. A frame document, by
hash, would hold a frame's host and how to convert its times: for a flight
plan, say, the light-time between two places, for the waits before things
settle. That is for later.

Sharing: shared, readers by default. One calendar is one space, since
members are per space: Ben's, Ana's, and any the two keep together.

Hearth's meals and notes are a second application, Hearth's own: a day (a
date and its notes) and a meal under a day (slot and dish), shared,
writers by default.

### Who is who

- **Ben** has a calendar program on his laptop and phone. **Ana**
  has one on her phone, perhaps another maker's.
- **The wall** is an identity of its own, "Kitchen wall": a persona of
  Ben's, purpose `agent`, paired as a device of its own to the wall's
  computer. It needs no words and no guardians, comes back with Ben's
  account, and if that computer is carried off, Ben removes its key from
  the laptop. Only Ben's account adds devices to it. That computer holds
  the wall's identity, its account, and nothing of Ben's or Ana's
  beyond what they shared with the wall.
- The wall has a relationship with Ben and one with Ana, made by an
  ordinary invitation: the wall shows a code, each accepts it on their
  phone. Anyone at the wall can make a contact for it this way. Both trust
  it, so their devices and the wall connect directly on the house network.
  Its contacts' category is the person's choice; "Household" would be the
  first one besides People.
- **The children** write the wall's own calendars: at the wall, as the
  wall, or later as writer members of them.

### Step by step

1. **Ben starts his calendar.** The program says `hello` with the
   calendar document, then `new-space` with "Ben's calendar". The
   service makes the space, owned by Ben, with the document node in its
   first entry. One entry.
2. **He shares it.** `share`: the picker lists his contacts. He chooses Ana
   to see, and Kitchen wall to see; the picker says that what he shares
   with the wall, he shares with his own persona. The service writes one
   entry with two `add_member`, and offers it in his relationship with
   each.
3. **Ana does the same** from her phone, with her own calendar, and shares
   it with Ben and the wall: "Ben can see what you share with
   Kitchen wall."
4. **The wall accepts.** The Cardinal window on the wall shows "Ben
   shares a calendar with you: Ben's calendar", and someone taps Open,
   then the same for Ana's. Or Ben has set the wall's rule, "accept
   without asking from Dad and Mom" for calendars, and nobody needs to
   tap. Each acceptance is the wall's reach node in that space: one entry
   each.
5. **Hearth opens them.** Hearth runs on the wall as a program. At its
   first `hello` it asks `approve` for the calendar family, to see, and
   `new-space` for a Hearth space, with `approve` for the Hearth family, to
   change. The person at the wall says yes to both. From then on every
   calendar shared with the wall reaches Hearth with no further question.
6. **Hearth draws the week.** For each space, `members` gives two handles,
   with the wall's petnames for them, "Dad" and "Mom"; Hearth colours each
   space by its owner, as it colours each member's feed today. `nodes`
   gives the events; Hearth expands repeats and changes itself, with the
   code it already has. What it did with an iCal feed it now does with
   nodes, and the feed URL in Settings goes.
7. **Ana moves Thursday's dentist.** Her phone writes one `set` on field
   2. Her phone and the wall hold a session, so the entry arrives at once;
   the wall's service tells Hearth `changed`; Hearth asks `nodes` `after`
   its last number and redraws. On the house network, well under a second.
   Ben cannot move it from his phone at the same moment: it is Ana's
   calendar, and he may only see it. In a calendar the two keep together,
   two moves at once leave the field holding two values, and Hearth shows
   both, by who.
8. **Dinner.** Tapping Thursday on the wall and typing "tacos" writes one
   `create` in the Hearth space, as Kitchen wall. Ben's and Ana's phones
   are writers there, through whatever Hearth program they have.
9. **The bot.** The bot that writes meals today over HTTP becomes a
   persona, "Ben's Meal bot", a writer in the Hearth space, wherever it
   runs. Its writes show as its own, and it never sees a calendar.
10. **Google, meanwhile.** Until Ben and Ana stop using Google, a
    calendar program on Ben's laptop may copy his Google calendar into
    his space, with each event's `UID` in field 11, so the next copy finds
    them again. It writes only what changed. It runs as Ben, since it
    runs on his laptop and copies his own calendar.
11. **Ana stops sharing with the wall.** Spaces only grow, so she succeeds
    her calendar without it: the step group removal already takes. The
    wall keeps what it had and sees nothing after.

**Keeping the wall's data.** The calendars the wall is shown are kept by
their members too. For the wall's own spaces, Hearth's and the
children's calendars, another device can act as the wall and hold them,
an always-on one, or an always-on computer at home can host the wall's storage once storage
hosting for others is built (today only `prove` is).

### What the wall never learns

Ben's and Ana's other spaces, messages, files, contacts and devices;
Ana's calendars she did not share with it; whose guardians anyone is.
Hearth on the wall runs unsandboxed under Linux, so it could read
everything the wall's service holds. That is the wall's own identity, two
calendars it was shown, and its Hearth space. The persona on a device of
its own is the isolation the desktop cannot give.

### What it proves

The picker, approvals of a family, handles, document checks and
translation, offers to an identity that is not a person, a persona on its
own device, and two people's programs from possibly two makers working on
one space. Every later use needs these and no more: family chat is the
base's groups, the circle feed a shared space of a feed application, and
the schoolhouse a student's space of work, owned by the student, where a
teacher's persona or an AI agent writes marks as author-owned nodes that
nobody else can change or delete, and that history keeps.

## 7. What to freeze, and the order of work

### Freeze what has run

The base is one document, frozen with its hash ([evolution.md](../spec/evolution.md#the-base-is-frozen)).
The author's rule is to freeze only what has been built and run, and **run**
means three things: the node's tests, a drive of a client, and the author
living with it on their own devices. So base 1 is written from what has run,
and anything in the draft that has not is left out of it. It comes later in
a second base, a new document with a new hash, which evolution.md already
allows, or as an extension. Whoever starts on base 1 moves to base 2 with
one `set_protocol`.

By my reading of the node and clients, to be checked again before
anything is frozen:

| Part | Run? | Base 1 | Evidence (node, then clients) |
|---|---|---|---|
| encoding, crypto, link sessions, roaming | yes | in | encoding, crypto, link crates' tests and vectors; `tests/roaming.rs`, `network_change.rs`; every client |
| identity: genesis, keys and powers, devices, pairing, the phrase | yes | in | `identity/tests/differential.rs`, `contact/tests/pairing.rs`, `two_devices.rs`, `removal.rs`, `recovery.rs` (the words); clients pair and show the sheet |
| spaces: entries, epochs, roles, `add_member`, `leave` | yes | in | `space/tests/validity.rs`, `removal.rs`, `groups.rs` |
| state: shared ops and merge | yes | in | `space/tests/convergence.rs`, `index.rs`, the state vectors; every client through messages and files |
| blobs, sync, counting copies, dropping chunks | yes | in | blob and sync crates' tests; `tests/copies.rs`; GTK shows copies. Only the person's own devices confirm a chunk before one is dropped |
| account, files, relationship, group; reach nodes | yes | in | `shared_folder.rs`, `contacts.rs`, `groups.rs`, `space/tests/reach.rs`; clients use files, groups, contacts |
| ringing and the real-time channel; formats by name (D73) | yes | in, made normative first (D65's debt) | `calls.rs`, `call_attacks.rs`, `group_calls.rs`, `video_calls.rs`; VP8 video in all three clients |
| hosts: mailbox, relay, rendezvous; a device naming itself (D72) | yes | in | `mailbox.rs`, `link/tests/relay.rs`, `nat.rs`, `restore.rs`, `reachable.rs`, `router.rs`; clients use `host`, `router` |
| succession | tests and drives | in, once lived with | `core/succession.rs`, `following.rs`, and `group-remove` writes one; GTK and Android drive it |
| guardians, personas, recovery through helpers (D77–D81) | tests and drives | in, once lived with | `tests/guardians.rs`, `recovery.rs`; GTK and Android drive guardians, guarding and recovering |
| finding contacts nearby, on a network and over Bluetooth (D74) | tests and drives | in, once lived with | `nearby.rs`, `bluetooth.rs`; two Android phones over Bluetooth |
| "my network": routers, and naming oneself only there (D76) | tests and drives | in, once lived with | `router.rs`, `ports.rs` |
| read markers, and turning them off | tests and drives | in, once lived with | the node and the clients |
| applications: document nodes, approvals and handlers, personas on a device of their own | no, this stage | in, once the calendar has run | the local interface has `hello` and none of `approve`, `spaces`, `members`, `nodes`; no document node is written |
| public spaces, front doors, join requests | no | base 2 | `public` is read from a genesis and shown on groups, but nothing makes a public space; front doors and join requests not built (DEVIATIONS) |
| light holders, checkpoints | parsed or partial | base 2 | `checkpoint` is typed, never written or read; a placement's light flag is read and always written false (`setup.rs`) |
| storage hosting for others | partial | base 2 | only `prove` is built |
| critical extensions in use | parsed | base 2 | a critical extension stalls the identity log (`identity/src/model.rs`, `differential.rs`) |
| several shared folders | no | base 2 | not built |

The parts in once lived with are those of stage 2, with D81 applied. The
application interface is not part of the base (section 4).

### Order of work

1. **Write the application document format and document nodes** into
   profiles.md, and the calendar and Hearth documents as drafts.
2. **The node:** the application endpoint (`hello`, `approve`,
   `new-space`, `spaces`, `members`, `nodes`, `write`, `watch`, then files
   and `share`); approvals in the account; the checks and translations
   against the documents; the picker as a question the window draws.
3. **A calendar on the command line first**, as the clipboard was, to
   drive the endpoint in tests, and then in the GTK window's place a small
   calendar program.
4. **Personas on a device of their own,** and the wall as Kitchen wall.
5. **Hearth reads two calendars** on the wall's computer, and the household lives
   with it for some weeks, as the folder was lived with.
6. **Handlers and previews,** `open` and `preview`, in the Basics and the
   window.
7. **A sandbox:** Flatpak on Linux and the package on Android, so that an
   approval protects something.
8. **Freeze:** write base 1 from what ran, compute its hash, publish the
   interface at `api` 1.

Then family chat, the circle feed and the schoolhouse, as applications.

## Answers

Agreed with the author, 2026-11-21 and 22. Each was a question here before.

1. **An application is data interchange and its meaning,** a document
   named by its hash; a program implements many, and nothing in a space
   names a program. The core only stores and sends. The person chooses the
   applications they want and the programs that implement them
   ([section 1](#1-what-an-application-is)).
2. **Handlers and previews are Basics.** One default handler per format
   on each device, the first approved until the person picks another;
   later ones never take over by themselves; "Open with", just once or
   always. The default handler gives previews too: a declarative record,
   drawn by the window, never run, capped, with a described image; the
   sender's travels and is marked as theirs, and the receiver's handler may
   draw its own, which wins ([Formats](#formats-handlers-and-previews)).
3. **Extension by a declared parent.** A child adds its own nodes, kinds
   named by its hash, and never a field on its parent's nodes; a space
   names its root application; approving a family covers its spaces, and
   says so; additions are children, a change of meaning is a new root, and
   spaces move by succession ([Families](#families)).
4. **What a program may change.** Only nodes whose kind and every field it
   knows, from the documents it is approved for and their ancestors; it
   deletes only nodes of kinds it knows, with what is beneath them,
   restorably. The person in the window may delete or restore anything.
   The writer's own service checks, locally only; state never depends on a
   document ([section 2](#what-the-service-does-with-it)).
5. **Document nodes,** not a field of `start`: one for every application
   used in a space, the root's in its first entry and each child's on
   first use, used only when the hash matches, and nothing depends on
   them. The original words prevail; a translation is a document of its
   own, shown from an approved program first, then from the space, then
   the original ([The documents travel](#the-documents-travel-with-the-space)).
6. **Approvals are per family and per device:** a program, as the
   platform names it, may see or see and change every space of a family,
   now and later, never more than the person's role; kept in the account
   with the handler choices, revocable anywhere, offered already ticked on
   another device. No narrowing to some spaces of a family for now: a
   persona does that ([section 3](#3-approvals)).
7. **Files in no application** come in two levels: one file handed to a
   handler, which needs no approval; and a program approved for a format
   over the files space or one folder of it, never over conversations. An
   event sent in a conversation is a copy, an attachment, imported by the
   receiver's handler ([Formats](#formats-handlers-and-previews)).
8. **The wall is Ben's persona,** on a device of its own, to see how it
   goes. The first plan had been an identity of the wall's own, and this
   is that, with an owner. Only Ben's account adds its devices; it has an
   account space of its own; the window can act as it; and whoever shares
   with it is told that Ben can see it ([section 5](#5-programs-that-act-on-their-own)).
9. **Offers are the person's,** accepted in the window. One rule, off by
   default, accepts without asking from contacts the person names, for
   families they approved ([Giving](#giving)).
10. **Approvals on a plain Linux desktop** record what the person chose to
    install, and say plainly that they protect nothing; full enforcement
    waits for CardinalOS ([What the service enforces](#what-the-service-enforces)).
11. **No limit on what a program writes.** The approvals list shows how
    much each wrote; a tripwire can come later. Entries are not
    deduplicated; chunks are ([Writing](#writing-when-there-is-something-to-say)).
12. **RFC 5545 values,** each in its canonical form, IANA zones only and
    no `VTIMEZONE`, on Earth's civil time; a calendar's `frame` field is
    absent for Earth, and a calendar of a frame its program does not know
    is never shown as Earth times ([section 6](#the-calendar-application)).
13. **Base 1 holds what has run,** and running means the node's tests, a
    client's drive, and the author living with it. The table in
    [section 7](#freeze-what-has-run) says which parts are in now, which
    once lived with, which once the calendar has run, and which wait for
    base 2. It is checked again before freezing.
14. **The application interface is a document of its own,** not in the
    base, add-only from `api` 1, and in the base encoding, as every
    document of the specification is, core or Basics
    ([D82](../decisions.md#d82-no-json-in-the-specification-the-local-interface-is-the-base-encoding)), read through the text rendering. `approve`, `open` and `preview` are added
    before `api` 1 ([section 4](#4-the-application-interface)).

**Still open.** How applications and programs reach people. Storage
hosting for others, and light holders and checkpoints, are not built.
