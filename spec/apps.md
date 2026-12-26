# Applications

Status: draft. Sections marked normative touch the protocol; the rest is
guidance for how the Cardinal service on a device serves the applications
it runs.

An application should be able to do something with your friends without
learning anything else about you: not your other spaces, not your other
applications, not who your guardians are, not your devices or addresses.
Scopes tried to express that inside the protocol ([D12](../decisions.md#d12-no-scopes)).
It belongs instead at the boundary between the person's device and the
application, where the person can see it, and the protocol stays simple:
it only ever sees "this identity wrote to this space."

There are two cases. Most applications run on the person's device and
never hold a key. Applications that must act on their own, such as a game
server or an AI agent, get their own identity.

## Local applications

### The service holds everything

On each device, one **Cardinal service** holds the device's keys, the
identity logs, every space the person holds, and every link session. It
evaluates validity, merges state, and syncs. Applications talk only to the
service, through a local interface the platform protects (a socket, a
binder, an XPC service).

An application never holds or sees:

- keys of any kind;
- identity logs, so not device counts, guardians, or recovery state;
- network addresses, hosts, or tokens;
- any space it was not granted, including the account space;
- which other applications exist.

### The local interface

A person's own windows talk to the service through
[the local interface](../interface.md), over a channel only that person can
open. It is a published standard of its own, so that any window works with
any implementation of the service; it is not part of the base.

A window also opens applications' spaces itself, whatever program made them
([below](#the-persons-own-window)).

### The person lets a program in

The first time a program needs a space, the person's own software asks
them, once, whether the program may keep their things in Cardinal, and
names every application it does that with ([Approvals](#approvals)). They
say yes to all of it, now and later, or choose which of the spaces they
have, or say no. After a yes the program starts new spaces without asking:
a new space is empty, and the person's own.

Whom a space is shared with is asked every time. The person's software,
not the application, draws the picker: the service lists the choices and
the person's window draws them ([D180](../decisions.md#d180-nine-calls-and-interface-readings)),
"Board game wants to play with: Ana, Ben." No application ever
reads the person's list of people, as a contacts permission would let it:
the picker searches it for the person, contacts and, where the person
asks, anyone they have seen, and the application learns only whom they
chose. Someone only seen is shown so that the person can tell who is who,
marked as not a contact, and cannot be chosen: a space is offered through
a relationship, which they do not have. What the person does about them
is theirs, such as asking someone they share a group with for an
introduction ([D148](../decisions.md#d148-your-windows-list-everyone-you-know-applications-only-whom-you-pick)).

A new space has the application's profile (the name of its
[document](profiles.md#applications-normative)). Those the person shares
it with receive an offer through their relationships with the person, as
with any space ([spaces.md](spaces.md#holding-a-space)), and their own
service shows it: "Ana invites you to play Board game."

What a program may have is recorded in the account, for each device, so
the person can see it, change it and turn it off in one place. That
changes nothing in a space; it only changes what the program may read and
write.

### What the application sees

For each space it may have, the service gives the application:

- the space's state, as nodes of the application's profile, and changes as
  they arrive;
- members as **handles**, with the person's petname for each where the person has one, and, apart, the name each
  gives themselves as the person's devices last saw it, never merged into the person's own. A program sees one
  person as one handle in every space it may see, and two programs see the same person by handles that share
  nothing: a handle is the first 16 bytes of HMAC-SHA-256, keyed by the account's handle key
  ([profiles.md](profiles.md#account), kind 22), of the program's name as the platform gives it, a zero byte,
  and the person's identity id. So it is the same on each of the person's devices where the program has the same
  name, and without the key it can be neither reversed nor confirmed by guessing
  ([D319](../decisions.md#d319-a-program-sees-one-person-as-one-handle)). A program still sees the names people go
  by, and may guess from them; what it never gets is the identity id;
- what other members' programs `send` for that space, live and not kept, carried by the service over its own
  sessions, and later real-time channels; the application sees no addresses
  ([The application interface](#the-application-interface)).

### What the application writes

The application asks the service to append ops to a granted space. The
service checks them against the profile and the grant, and signs the entry
with the device's [space key](identity.md#space-keys), **as the person**. Friends' devices see "Ana
moved", verified by their own services, not by their copy of the
application. A buggy or hostile copy of an application elsewhere cannot
forge a move: it never holds a key.

### Friends need nothing new

The chosen friends are co-members of the space, so their devices may reach
each other about it ([spaces.md](spaces.md#holding-a-space)) through
ordinary reach nodes and sessions. No new relationship, permission, or
service is involved. The application on each device sees only that space.

### The limit

None of this holds against an application the platform lets read the whole
disk or the service's memory. Isolation is as good as the operating system's
sandbox: Android, iOS, macOS, and Flatpak provide one; a plain desktop
process with the person's privileges does not. The protocol's part is that
it never requires giving an application more than one space. Services
SHOULD refuse to grant anything to an application that is not sandboxed,
or say plainly that it can read everything.

## Approvals

An **approval** is a person's say of what one program, named as the
platform names it, may see, or see and change, on one device
([D366](../decisions.md#d366-a-program-is-asked-for-once-and-a-new-space-asks-nothing)). It is an approval
node of the account ([profiles.md](profiles.md#account), kind 18), of one
of two kinds:

- **For an application** the program implements, by its document's hash
  (field 8): every space of it the person has or comes to have, on that
  device. With field 9 it covers no space by itself: the program has only
  the spaces chosen, and may start new ones.
- **For one space** (field 4): one the person chose, or one the program
  started.

Neither gives more than the person's own role. The yes is for one
application, and a document that changes is another application, asked for
anew.

**What a program has** on a device is, of the spaces the person has joined:

- every space of an application it has an approval for without field 9;
- each space an approval with field 4 covers;
- each space the person accepted from an offer, of an application it has a
  yes for there ([Taking an offered space](#taking-an-offered-space)).

An approval with field 4 may stand with none for its application, as those
from before D366 do. It covers its one space, and lets the program have what
the person accepts of that application, but it is no yes to start new ones:
the person is asked once, as for any program.

**Turning it off.** Any of the person's devices may change an approval or
turn it off, by setting its fields, and the device it is for keeps to that
as soon as it sees it. Field 6 on an approval for an application turns the
application off for that program: it has no space of it, not one that an
approval with field 4 covers either. Nobody writes field 6 on those: with
the application on again, the program has what it had. Field 6 on an
approval with field 4 takes that one space away, though the person accepted
it from an offer, unless the program has every space of the application.

**More than one.** Two approvals for one application, with one program and
one device, as two devices may write at once, are read as one, and so are
two values of a field set apart: off if either says so, only those chosen
if either says so, and to change only if both do. Software changes them
together.

A device knows a program by what its platform says of it: an Android
package and its signing certificate, a Flatpak application id, a macOS
bundle and team, a Windows package family. A program on Windows that is
not packaged is named, as on a plain Linux desktop, by the image its process
runs, and is not isolated. That name is local and is never
written into a space. On a plain Linux desktop nothing names a program, and
a service names it by the executable its connection's peer runs; there
every program runs as the person and can read the service's files, so an
approval records what the person chose and protects nothing, and the
service says so where it asks.

### Taking an offered space

Accepting, in the person's window, a space of an application offered to them is
the person's choice of it for their programs, on every device of theirs: each gives it to the programs with a yes
there for that application, those with only what was chosen included, to change where that yes says so and the
person's role allows, with no second question. An approval that was revoked for that space is deleted as it is
accepted, so that the newer choice stands. The
person's devices learn it from a `taken for programs` node of the journal ([profiles.md](profiles.md#journal),
kind 6), which any of them may revoke; the window lists it beside the approvals
([D320](../decisions.md#d320-accepting-an-applications-space-is-one-tap-on-every-device)).

### Asking

A program asks; the service asks the person, through the
person's window, which draws the question; the person's answer is the
approval. The program is told only what it was given, not that there is more.

- **What it may have**, once, the first time it needs a space: one question
  that names every application the program gave in `hello` that was not
  asked for before, "Lists wants to keep your things in Cardinal: Chores,
  Lists and Recipes." The answers are all of them, now and later; only the
  spaces the person chooses, none of them among the choices; or no. A no
  writes nothing in the account. An
  application's title is said as it is written, never put into the
  sentence as if it named one thing.
  - The question says how many spaces of those applications the person has
    already: "You have 3 already." A program that says it keeps recipes may
    want only to read the ones there are, and send them somewhere. Choosing
    guards against that, and matters only then: where the person has none,
    there is nothing to protect, and yes and no are enough.
  - It asks to change what it is given, or only to see it. One that was
    let see and later asks to change is asked for once more, and a yes to
    that gives it no space it did not have.
  - An application the program gives only later is asked for on its own.
  - After a second no to a program for an application, or once the person
    turned it off, the service SHOULD NOT ask again until they allow it
    themselves. The noes are kept on that device alone, and the person can
    see there what is asked for no more.
- **A new space** asks nothing once the program has a yes for the
  application, only those chosen or all: it is approved for the program, to
  change it, as it is made. A program with no yes is asked for first.
- **Sharing** one of the program's spaces: the person's contacts, with the
  application's default role for each and a way to change it. The service
  writes `add_member` for those chosen and offers the space to each through
  their relationship, as a [group](profiles.md#group) is offered. The
  program learns their handles afterwards, and never sees the contacts.
  This is asked every time, and so is each thing else that reaches other
  people: `unshare`, `set-role`, `propose` and `hand-on`.
- **Leaving** one of the spaces the program may see, or deleting it, which
  is leaving one that nobody else is in. This is asked every time too, and
  the service leaves only on the person's yes, so no program takes away
  what is the person's by itself
  ([D367](../decisions.md#d367-a-program-asks-to-delete-or-leave-one-of-its-spaces)).
  Which of the two it is, is the service's to say, from who is in the
  space, and never the program's:
  - *Nobody else is in it.* It is [deleted](spaces.md#deleting-a-space). The
    question says for how many days the person can bring it back.
  - *It ended, with nothing in its place here.* What the person kept to read
    is deleted, and the question says that too, with the same days. They
    leave nobody. A program may ask it of any such space `spaces` gives it.
  - *Others are in it.* The question says that they keep it, and for how many
    days the person can come back by themselves, or, where they are neither
    owner nor admin, that one of the others would have to add them. There is no
    deleting it for them, since each has a copy. What a person is asked
    before they leave a group
    ([D89](../decisions.md#d89-someone-looks-after-a-group-its-owner-leaves))
    is part of the same question: who looks after it, where they own it and
    nobody left in it is an admin, and whom they have been passing messages
    between.

**Offers are the person's.** An offer of a space of an application arrives
in the person's window, and accepting it is the person's act there; no
program accepts anything. Where the person has a host to name, the window
asks there, as for a group, whether to let the space, and whoever joins it
later, reach them through it ([hosts.md](hosts.md#telling-others-where-to-reach-you)). Once accepted, a space is
its programs' ([Taking an offered space](#taking-an-offered-space)), and `watch` tells them.

**What the service enforces**, whatever a program asks: it reads and writes
only the spaces the program is approved for, and only as the approval
and the person's role allow; it writes only the shared ops on kinds of
the space's application document, checked as
[profiles.md](profiles.md#what-the-writers-service-checks) says, one entry
for each `write`; it writes no control op, nothing of the account but the
approvals it records, and no reach node; and it gives spaces and files as
**handles**, opaque and different for each program on each device, and
members as handles of the program's own (above), so that two programs
cannot match theirs, and no handle gives away an identity id. It gives no key, identity log, address, host,
token, other space, other program, or the person's contacts, devices or
guardians.

## The application interface

Status: draft, `api` 1 while it is one. It is local, between a service and
the programs on its device, and not part of the base. From `api` 1 its
requests are only added, and never change meaning.

It is a second endpoint beside [the person's](../interface.md), in the
same encoding and framing: a channel that marks where each message ends,
one record of the base encoding per message, at most 256 KiB, one request
at a time on a connection, key 0 of a request its number from the tables
below, and key 0 of a reply 0 or an error's number, with why in key 1. A
reply's fields are numbered from 2, a request's arguments from 1, and a
record's fields from 1. Absent says nothing; an argument the service does
not know is ignored. On Linux and Android it is a `SOCK_SEQPACKET` socket
of its own, on Windows a named pipe in message mode that only the person's
account can open. For a sandboxed program a connection is passed into the
sandbox, and the service learns the program from the platform: from the
connection's peer, or, where the platform hands connections over through
the service's own app (on Android a program binds to the app, which learns
its package and signing certificate), from that app. It refuses a connection whose program
it cannot tell. A program speaks only this endpoint.

**What a service takes.** `hello` answers the numbers of the
`requests` the service takes. A program offers its person nothing that
needs one not listed. A service from before the list leaves it out: a
program then counts on requests 1 to 11 alone, and may try a later one,
which such a service answers with error 3 if it does not know it and does
nothing.

**Pages.** `spaces`, `members` and `nodes` answer a page at a time, as the
person's interface pages: `limit`, the cursor `after`, and `more` and
`next` in the reply.

**Sequence numbers.** Each space has a sequence number, which rises when
something in it changes on this device. `nodes` answers with the space's
`seq`, and given `since`, a number it gave before, answers only the nodes
that changed after it, deleted ones included, marked so. A number it did
not give, such as one from before the service last started, is answered
whole.

A space can change between two pages of `nodes`, which the `seq` of the
later one shows. A program goes on from the `seq` of the first page, so
that what changed on a page it had read is answered again. If it was
reading the whole space, it reads that again: after a deletion, a node can
have moved to a page already read.

**Values.** A field of a node is given as its document's type says, but
that a member is given as its handle, and a file as a file handle, which
`write` takes in their place. The type is the one the space's application
document gives. A field that two
people set apart is given with both values, each with the handle of
whoever wrote it, for the program to show as two versions. A value whose
type no such document says, or that is not of its type, is withheld:
marked `withheld`, with nothing in its place, so that a program never
sees a member's identity or a file's keys; its node does not fit.

**A file's name.** What a file is called, and its media type, are part of a field's
value ([profiles.md](profiles.md#the-application-document)), and a handle alone says
neither. So a node also lists the files its fields hold, in `files`: each one's
handle, its name and media type where the value has them, and its size. A program
that adds a file may give both with `file-put`, and the handle it is answered stands
for the file with them. A name or a media type that breaks the rules there is
refused, with why, and never mended
([D382](../decisions.md#d382-counts-days-and-choices-for-light-applications)).

| Request | Answers |
|---|---|
| `hello` `name` `documents` | the program gives the application documents it implements, and the name it gives itself, shown to the person as one line of at most 60 characters; answers `api`, each document's name as the service hashed it, how this device names the `program`, whether this platform `isolated` it, the spaces it is `approved` for, the applications it has a yes for (`allowed`), whether or not there is a space, and the `requests` the service takes. A malformed document is refused. Every other request needs a `hello` on the connection first |
| `approve` `application` `change` | whether the program may have an application it implements, to change it or only to see it: [asks the person](#asking) where they have not said yet, with every other application it gave that they have not said of, and otherwise answers at once. Answers `allowed`, with one of the spaces it has of the application in `approved` where it has any; or nothing where the answer is no |
| `new-space` `application` `name` | a new space of an application it implements, owned by the person, with its document node in the genesis, and `name` as the person's name for it, approved for the program, to change it; and, with `look`, the [look](../basics/looks.md) it brings, in its encoding, refused where it is none for that application. Nobody is asked where the program has a yes for the application; without one, the person is asked first, as for `approve` to change |
| `spaces` | the spaces it may see: each one's handle, the person's name for it, its application, the `title` that has in the document the space holds, whose it is (a member's handle), whether this program may change it, and whether it may [`rename`](#what-the-person-calls-a-space) it; and of a space that ended with nothing in its place here (the person left out of its successor), why, in `ended`: it is kept to read as it was, and changed no more ([spaces.md](spaces.md#succession)). `was` gives the handles of the spaces it came in place of, the nearest first, so that a program that did not run then finds what it keeps by them. It names only spaces the program had before they were succeeded; one the service cannot tell this of is left out, with nothing said of it |
| `members` `space` | each member's handle, the person's name for them, the name they give themselves (as this person's devices last saw it, kept apart), role, whether it is the person, and whether they have left |
| `nodes` `space`, and `parent`, `kind`, `since` | nodes, in the order they were made, each with id, kind, parent, name, fields, who made it and when, whether it is deleted, and whether it `fits` the program's documents, without the document node and the look, which [`look`](#the-application-interface) gives; the space's `seq` |
| `write` `space` `ops` | one entry of the ops, checked first; parents by id or by index; answers the ids of the nodes it made, in order, and `state`: `waiting` |
| `file-put` `space` `from`, and `name`, `media` | stores the file at the path `from` on this device's disk in the space, and answers a file handle to put in a field; from an isolated program, [the open file](#files-where-programs-are-isolated) in place of `from` |
| `file-get` `space` `file` `to` | writes the file a handle names to the path `to`, fetching what is not here; for an isolated program, to [the open file](#files-where-programs-are-isolated) in place of `to` |
| `share` `space`, and `holds` | asks the person whom to share it with, if the program may change the space; answers the members afterwards. The person's window lets them [send a copy](#sending-a-copy) instead, and `holds` says what one would hold, in the program's words ("24 recipes") |
| `watch`, and `gone` | answered with a reply, and the connection then carries only events: `changed`, with a space's handle, its `seq` and the person's `name` for it, for each space at the start and whenever one changed or its name did, a new name alone leaving the `seq` as it was; and `received`, with a space's handle, the sender's handle and the payload, for each live message `send` sent another member's program for a space it may see; and `ended`, with a space's handle and why, once, when a space it may see ends with nothing in its place here, or at the start for one that has; and, where the program asked with `gone`, `gone`, with a space's handle, when one it was told of is no longer its to see: the person left it, here or on another device of theirs, or took it from the program, or it is succeeded, and then `now` is the handle of the space in its place, where the program may see that. Such a `gone` comes before the first `changed` of the space in its place, which `spaces` gives by then, so a program that puts the one where the other was shows the space throughout. A program shows what is `gone` no longer, and its handle names nothing. An event a program does not know it passes over |
| `unshare` `space` `member` | asks the person whether to take a member out of a space the program may change; on their yes the owner succeeds it with one that leaves them out; only its owner asks. Answers whether it was `done`, and the space's handle now, a new one where a successor stands in its place, which the program's approval covers |
| `set-role` `space` `member` `role` | asks the person whether to make a member a `reader` or a `writer` of a space the program may change; on their yes a higher role is given in place, by an owner or admin, and a lower one by the owner's succession. Answers as `unshare` |
| `propose` `text` `kind`, and `fields`, `files` | a message for the person to send to a conversation or group of theirs: its text, the kind of the node under it, named by hash, that node's fields, and the paths of files to attach (from an isolated program, their names, and [the open files](#files-where-programs-are-isolated)); the person picks where in their window, and only then is it sent, the message, its node and its files in one entry. Answers `sent`, true only where it was |
| `send` `space` `data` | a payload of the program's for a space it may change, to the online devices of the other members, contact or not, those who are not the sender's contacts through a member's device in session with both, which passes it on once ([D325](../decisions.md#d325-live-messages-reach-every-member)), and to the person's own other devices on which the same program is approved for that space, as an ephemeral message `{0: the application, by its document's hash; 1: the space's id; 2: the payload}` of at most 192 bytes, so a payload of at most 118; nothing is kept, and nothing says whether it arrived |
| `hand-on` `space` `member` | asks the person whether to hand a space the program may change, which they own, to a member, and step out of it, keeping nothing of it; on their yes the member is asked in their window, and once they take it on the space is succeeded by theirs, which names every member who has not left but the person ([spaces.md](spaces.md#following)). Answers whether the member was `asked` |
| `leave` `space` | asks the person whether to leave a space the program may see, whether or not it may change it, or to delete it, where nobody else is in it ([Asking](#asking)); on their yes it is left or deleted as the person's own window does it ([spaces.md](spaces.md#deleting-a-space)). Answers whether it was `done`; it is too where the person did it by other means while the question waited. The program is never told that a space was brought back but by finding it in `spaces`, or by a `changed` of it |
| `send-copy` `space`, and `node`, `called`, `holds` | asks the person where to [send a copy](#sending-a-copy) of a space the program may see, whether or not it may change it, or of one thing in it, `node`, which the program then says what it is `called` ("Apple pie"). Answers whether it was `sent`, never where; or `nobody`, where the person has nobody yet to send anything to, and was not asked |
| `rename` `space` `name` | gives a space the person's own [name](#what-the-person-calls-a-space), for a program they let change their things. Nobody is asked. Answers the name it has now |
| `look` `space` | what a space the program may see is, and how it appears, by what is in it: its application's `document`, from its document node, and the [look](../basics/looks.md) it has for everyone, `look`, or `why` that one is not used; and `yours`, true where that is the person's to give. Without a `document` nothing here says what the space holds |
| `set-look` `space` `look` | gives a space the program may change another look for everyone, in its encoding, which only its [owner](../basics/looks.md#where-it-lives) can: refused for anyone else, and for one that is no look for that application |

A program may also propose something for the person to send to a conversation or group of theirs: a
[link](../basics/links.md), a [letter](../basics/mail.md), or any message with its application's node under it.
The person's window asks which conversation or group, shows what will be sent, and sends it only on their choice;
the program learns only whether it was sent, never where, and never reads the conversation
([D318](../decisions.md#d318-a-program-proposes-a-post-the-person-picks-where)). Its request is `propose`,
numbered 14: the program gives the message's text, its node's kind and fields as `write` takes them, and the files to
attach; the answer is `sent`, true or false.

A program may also ask the person to change whom a space is shared with, each through the person's window,
which shows the change and makes it only on their yes: `unshare`, to take a member out; `set-role`, to make a
member a reader or a writer. Taking someone out, or lowering them, is done as the base does it, by
[succession](spaces.md#succession) where the base cannot do it in place. The person's window also lets them
leave an application's space, as it lets them leave a group, and a program may ask them to with `leave`,
numbered 17 ([D367](../decisions.md#d367-a-program-asks-to-delete-or-leave-one-of-its-spaces)). Finer permissions within a space, such as an
agent's grant to add a few events, are the application's own, kept in its document and honoured by every honest
reader ([D321](../decisions.md#d321-reader-writer-and-revoke-finer-grain-is-the-applications)). They are numbered 12
and 13.

### Sending a copy

A person may give someone a copy of a space instead of sharing it: what it
holds now, theirs to keep, and nothing either of them changes later reaches
the other ([D368](../decisions.md#d368-a-copy-of-a-space-or-of-one-thing-in-it-theirs-to-keep)).
The service does it, in the form of [copies.md](../basics/copies.md), the same
for every application, so a program that shares has it already:

- The question a `share` asks carries both. Where the person sends a copy
  instead, the program is answered as for a no: the members, unchanged. It is
  not told that a copy went.
- `send-copy`, numbered 18, asks for a copy alone: of one thing, or where the
  program may not share, since any member may copy what they can read.

The person picks one of their conversations or groups. The copy is made on
their yes, of what the space holds then. Whoever gets it keeps it in their
own window, with or without a program for it; their programs find a new space
in `spaces`, or something more in one they have.

`called` and `holds` are each one line of at most 120 characters, and are
refused otherwise. A thing whose kind may not stand under the root cannot be
sent alone, nor can a space that has nothing to copy: the program is told
why, and nobody is asked. Where the person has no conversation and no group
at all, they are not asked either, and the answer to `send-copy` is `nobody`,
so that the program can say so. It says nothing of how many there are
otherwise, or who.

### What the person calls a space

The name `spaces` gives is the person's own, kept in their account
([profiles.md](profiles.md#account)), and `rename`, numbered 19, changes it
([D370](../decisions.md#d370-the-persons-own-name-for-a-space)). Nobody
is asked: it is on all the person's devices at once, changes nothing in the
space, and is changed back as easily.

- It is for a program the person let change their things, whatever they may do
  in the space themselves: a reader has their own name for it too, and so has
  whoever keeps one that ended. A program they let only see is refused, since
  they go by these names when it asks to send a copy or to leave. `rename` in a
  space's record says which it is.
- A name is one line of 1 to 120 characters. Spaces around it are left out, and
  any other is refused.
- Two spaces may have one name. A program tells them apart by their handles.
- Every program that watches hears the new name in `changed`, on every device,
  so what is open need not be opened again.
- The others in the space go on calling it what they do. Whoever the person
  shares it with afterwards, or sends a copy of it, gets it by the name it has
  for the person then.

### The person's own window

An application is a document, and a program is one way of working with it. The
person's own window is another: it opens any application's space, with no
program for it on the device
([D372](../decisions.md#d372-cardinal-opens-an-applications-space-itself)). It
draws the space by the [look](../basics/looks.md) that came with it, or by a ready
arrangement where none did, and a program approved for the same space works on
it at the same time.

After `app-window`, numbered 246 of [the person's interface](../interface.md), a
connection to that speaks this one: the same requests, checked in the same way,
so that nothing a window writes could not have been written by a program. What
differs is only what follows from whose window it is:

- It may see every space of an application the person is in, and change those the
  person may write in. There is no approval, nothing is recorded, and what
  it does without asking a program does after a yes.
- `hello` may be left out. A space is read and written by the document it holds,
  whichever that is. The window gives documents to start new spaces of them,
  and needs no yes for it.
- A space's handle is the first 16 bytes of its id, and a member's those of their
  identity id, so that a window shows a member as the contact they are. `spaces`
  gives it each space's whole `id` as well, by which its own interface names the
  space. It gives files by path on every platform.
- `members` gives it, for each member, since when something this device wrote in
  the space has been `waiting` to reach them: the time of the first of what no
  device or host of theirs has, as far as this device knows; and for the person
  themself, what no other device of theirs has, where they have one. It is left
  out where nothing waits. The window is told by a `changed`, with the `seq` as
  it was, when something arrives. No program is given it: when a person's
  devices are on is not a program's to know.
- It has two requests that no program has, `sort` and `set-sort`: how the person
  has the lists of a space stand for themselves
  ([looks.md](../basics/looks.md#sorted-for-oneself)). `sort` answers the journal's two
  [settings](profiles.md#journal-settings) for the space, each left out where it is not
  written, and `set-sort` writes those it is given; an order that names nothing
  takes the order away. The window is told by a `changed`, with the `seq` as it
  was, when either is another. For a program there are no such requests: `hello`
  does not name them, and they are answered with error 3. What a program shows is
  its own to sort.
- What it asks the person, as with `share` or `leave`, waits in `app-questions` as
  any program's does, under the name it gave in `hello`, and it answers there.

A space whose document is not there, or is malformed, is not opened: a window
says that nothing says what it holds. Nothing is
half shown, and nothing half made. `app-check`, numbered 247 there, says of a
document, and of a look for it, whether they could be used, and makes nothing.

### What is live

A program may send what is live and not kept, such as a move in a game played live or where a cursor is, with
`send`: a payload of its own for one space it may change, carried as an [ephemeral message](spaces.md#ephemeral-messages)
labeled by the space and its application, to the online devices of the other members, contact or not, those who
are not the sender's contacts through a member's device in session with both, which passes it on once
([D325](../decisions.md#d325-live-messages-reach-every-member)), and the person's own other devices where the same
program is approved for it, at most 118 bytes: what the
base's 192 for a message from a contact's device leaves after the labels. On each device it reaches it is handed, as a `received` event on the watch
stream, with the space's handle and the sender's handle, to the programs approved there for that space; nothing
is stored, and nothing says whether it arrived ([D322](../decisions.md#d322-programs-send-what-is-live)). Live
data larger than that waits for real-time channels. `send` is request 15, and `received` event 2 of `watch`.

What follows is not yet built, and has no number: real-time
channels, `open` and `preview` for handlers, and `persona`
([proposals/applications.md](../proposals/applications.md)).

### Files where programs are isolated

Where the platform keeps programs from each other's files and the service's,
a program MUST NOT name a file to the service by its path: the service would
open it with rights the program does not have. The program opens the file
itself and passes the open file with its message, as a descriptor of the
socket (`SCM_RIGHTS`), and the service reads or writes that and nothing else
([D352](../decisions.md#d352-a-phones-app-hands-over-the-file-not-where-it-is)).

- `file-put` comes with one, open for reading, and leaves out `from`.
- `file-get` comes with one, open for writing, and leaves out `to`. The service
  empties the file and writes from its start. Where the request fails, what the
  file then holds is not to be used.
- `propose` comes with one for each of `files`, in the same order, and each of
  `files` is then only the name to send that file by.

Each is an ordinary file, not a pipe or a device, and is read from its start.
At most 16 come with one message. The service refuses with error 2 a path from
an isolated program, another number of descriptors than the request needs, and
any with another request. A program that is not isolated gives paths.

### Numbers

| # | Request | Arguments | Reply |
|---|---|---|---|
| 1 | `hello` | 1 `name` text, 2 `documents` [bytes] | 2 `api` uint, 3 `version` text, 4 `applications` [bytes], 5 `program` text, 6 `isolated` bool, 7 `approved` [*approval*], 8 `allowed` [bytes], 9 `requests` [uint] |
| 2 | `watch` | 1 `gone` bool |  |
| 3 | `approve` | 1 `family` bytes (no longer used), 2 `change` bool, 3 `application` bytes | 2 `approved` *approval*, 3 `allowed` bool |
| 4 | `new-space` | 1 `application` bytes, 2 `name` text, 3 `look` bytes | 2 `space` bytes |
| 5 | `spaces` | 1 `after` uint, 2 `limit` uint | 2 `spaces` [*space*], 3 `more` bool, 4 `next` uint |
| 6 | `members` | 1 `space` bytes, 2 `after` uint, 3 `limit` uint | 2 `members` [*member*], 3 `more` bool, 4 `next` uint |
| 7 | `nodes` | 1 `space` bytes, 2 `parent` bytes, 3 `kind` kind, 4 `since` uint, 5 `after` uint, 6 `limit` uint | 2 `nodes` [*node*], 3 `seq` uint, 4 `more` bool, 5 `next` uint |
| 8 | `write` | 1 `space` bytes, 2 `ops` [*op*] | 2 `nodes` [bytes], 3 `state` text |
| 9 | `file-put` | 1 `space` bytes, 2 `from` text, left out where [the file itself](#files-where-programs-are-isolated) comes with it, 3 `name` text, 4 `media` text | 2 `file` bytes, 3 `size` uint |
| 10 | `file-get` | 1 `space` bytes, 2 `file` bytes, 3 `to` text, left out in the same way | 2 `size` uint |
| 11 | `share` | 1 `space` bytes, 2 `holds` text | 2 `members` [*member*] |
| 12 | `unshare` | 1 `space` bytes, 2 `member` bytes | 2 `done` bool, 3 `space` bytes |
| 13 | `set-role` | 1 `space` bytes, 2 `member` bytes, 3 `role` text | 2 `done` bool, 3 `space` bytes |
| 14 | `propose` | 1 `text` text, 2 `kind` bytes, 3 `fields` record, 4 `files` [text] | 2 `sent` bool |
| 15 | `send` | 1 `space` bytes, 2 `data` bytes |  |
| 16 | `hand-on` | 1 `space` bytes, 2 `member` bytes | 2 `asked` bool |
| 17 | `leave` | 1 `space` bytes | 2 `done` bool |
| 18 | `send-copy` | 1 `space` bytes, 2 `node` bytes, 3 `called` text, 4 `holds` text | 2 `sent` bool, 3 `nobody` bool |
| 19 | `rename` | 1 `space` bytes, 2 `name` text | 2 `name` text |
| 20 | `look` | 1 `space` bytes | 2 `document` bytes, 3 `look` bytes, 4 `why` text, 5 `yours` bool |
| 21 | `set-look` | 1 `space` bytes, 2 `look` bytes |  |
| 22 | `sort`, for the person's own window alone | 1 `space` bytes | 2 `sort` uint, 3 `order` record |
| 23 | `set-sort`, for the person's own window alone | 1 `space` bytes, 2 `sort` uint, 3 `order` record |  |

| Error | Name | Means |
|---|---|---|
| 1 | failed | the service could not do it, and key 1 says why |
| 2 | malformed | not one canonical record, larger than 256 KiB, or a field of the wrong type |
| 3 | unknown request | no request of that number |
| 4 | too large | the answer would be larger than a message: ask for less |
| 5 | not approved | no approval of this program covers it, the person said no, or `hello` has not been said |
| 6 | refused | a write the documents or the rules do not allow; key 2 `at` says which op, by its place |

| Record | Fields |
|---|---|
| *approval* | 1 `family` bytes (no longer used), 2 `change` bool, 3 `space` bytes |
| *space* | 1 `space` bytes, 2 `name` text, 3 `application` bytes, 4 `owner` bytes, 5 `change` bool, 6 `ended` text, 7 `rename` bool, 8 `was` [bytes], 9 `title` text, 10 `id` bytes, for the person's own window alone |
| *member* | 1 `member` bytes, 2 `name` text, 3 `role` text, 4 `you` bool, 5 `left` bool, 6 `suggested` text, 7 `waiting` uint, milliseconds since 1970, for the person's own window alone |
| *node* | 1 `id` bytes, 2 `kind` kind, 3 `parent` bytes, 4 `name` text, 5 `fields` [*field*], 6 `fits` bool, 7 `deleted` bool, 8 `by` bytes, 9 `time` uint, 10 `files` [*file*] |
| *file* | 1 `file` bytes, 2 `name` text, 3 `media` text, 4 `size` uint |
| *field* | 1 `key` uint, 2 `value` any, 3 `versions` [*version*], 4 `withheld` bool |
| *version* | 1 `value` any, 2 `by` bytes, 3 `withheld` bool |
| *op* | as the [shared ops](state.md#operations): 0 the op's number, 32 `create`, 33 `set`, 34 `move`, 35 `delete`, 36 `restore`, and its fields but `beside`, with members and files as handles |

| Stream | 0 | Name | Fields |
|---|---|---|---|
| `watch` | 1 | changed | 1 `space` bytes, 2 `seq` uint, 3 `name` text |
| `watch` | 2 | received | 1 `space` bytes, 2 `from` bytes, 3 `data` bytes |
| `watch` | 3 | ended | 1 `space` bytes, 2 `why` text |
| `watch` | 4 | gone | 1 `space` bytes, 2 `now` bytes |

Handles are 16 bytes. A `kind` is an integer or 32 bytes, as a space names
it; `role` is `owner`, `admin`, `writer` or `reader`.

## Agents (normative where marked)

An application that must act while the person is away, run on someone
else's machine, or hold its own keys, such as a game server, a household
assistant, or an AI agent, is an **agent**. An agent is its own identity
([identity.md](identity.md#keys-and-powers)). It holds only the memberships
it is given, so it can read nothing else, and compromising it costs only
those spaces.

An agent that runs on its principal's own devices may be one of their
[personas](identity.md#personas): its keys are then kept in the
principal's account and come back with it, and the principal burns it when
it is done. One that runs on someone else's machine holds its keys there.

**Agent of (normative).** `add_member` field 3 names the identity the added
member acts for: its **principal**. It has no effect on validity. Software
shows the member as the principal's agent, "Ana's game bot", only when
the `add_member` entry's author is the principal, so the binding is the
principal's own signed statement. When anyone else wrote it, software shows
the claim as unverified.

**Guardians.** An agent's guardians are naturally its principals. An agent
cannot meet anyone in person, so the trust others place in it beyond its
keys comes from the humans who vouch for it, and its recovery is theirs to
decide ([identity.md](identity.md#guardians)).

**What an agent learns.** An agent that verifies entries itself needs the
identity logs of the members of its spaces, so it learns their identity ids
and whatever their logs reveal ([Who sees what](../architecture.md#who-sees-what)).
That is consented: the members accepted a space with the agent in it. An
agent that only needs to act can instead be a local application of its
principal's service, and learn nothing beyond the space.

## Summary

| | Local application | Agent |
|---|---|---|
| Holds keys | no | its own identity's |
| Sees | granted spaces, through handles | its memberships, and those members' identity logs |
| Writes as | the person, signed by the person's device | itself, shown as its principal's agent |
| Granted by | the person, asked once by the service | `add_member`, by a member who may add |
| Protected by | the platform sandbox | its own keys; losing them costs only its spaces |
