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

### The person grants spaces

An application asks the service for a space. The person's own software,
not the application, draws the picker: the service lists the choices and
the person's window draws them ([D180](../decisions.md#d180-nine-calls-and-interface-readings)), "Board game wants to play with: Ana, Ben."
The person's choice in that picker is the grant. This is the **powerbox**
pattern from capability systems: there is no permission to request and no
dialog to click through, because choosing is granting. No application ever
reads the person's list of people, as a contacts permission would let it:
the picker searches it for the person, contacts and, where the person
asks, anyone they have seen, and the application learns only whom they
chose. Someone only seen is shown so that the person can tell who is who,
marked as not a contact, and cannot be chosen: a space is offered through
a relationship, which they do not have. What the person does about them
is theirs, such as asking someone they share a group with for an
introduction ([D148](../decisions.md#d148-your-windows-list-everyone-you-know-applications-only-whom-you-pick)).

From the person's choice the service either grants an existing space or
creates a new one, with the application's profile (the name of its
[document](profiles.md#applications-normative)) and the chosen people as members. Those people
receive an offer through their relationships with the person, as with any
space ([spaces.md](spaces.md#holding-a-space)), and their own service shows
it: "Ana invites you to play Board game."

What is granted is an [approval](#approvals): for that one space, on one
device, recorded in the account, so the person can see and revoke every
approval in one place. Revoking one does not
change the space; it only stops that program from reading or writing it.

### What the application sees

For each granted space, the service gives the application:

- the space's state, as nodes of the application's profile, and changes as
  they arrive;
- members as **handles** the service chooses, opaque and different for each
  application, with the person's petname for each where the person has one.
  An application cannot correlate a handle with anything outside the space,
  or across applications;
- later, ephemeral messages and real-time channels for that space, labeled
  by the space, as for [calls](calls.md). The service carries
  them over its own sessions; the application sees no addresses. They are
  not yet built ([The application interface](#the-application-interface)).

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

An **approval** is a person's say that, on one device, one program, named as
the platform names it, may see, or see and change, one space of an
[application](profiles.md#applications-normative) the program implements
([D105](../decisions.md#d105-an-application-is-one-document-and-an-approval-is-for-one-space)).
Another space of the same application, one the person has now or comes to
have later, takes an approval of its own. It never gives more than the
person's own role. It is an approval node of the account
([profiles.md](profiles.md#account), kind 18), so every device of the
person lists every approval, and any of them may revoke one by setting its
field 6. The device that holds an approval stops honouring it when it sees
that. Revoking changes nothing in a space.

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

**Asking.** A program asks; the service asks the person, through the
person's window, which draws the question; the person's answer is the
approval. The program is told only what was chosen. Three things are asked
so:

- **A space**: the service's picker lists the person's spaces of the
  application, "Calendar wants to see and change a calendar: Ana's
  calendar, Garden club rota". The one the person picks is approved, and
  no other.
- **A new space**: "Calendar wants to start a calendar: Ana's calendar."
  The yes approves the new space for the program, to change it, and the
  question says so.
- **Sharing** one of the program's spaces: the person's contacts, with the
  application's default role for each and a way to change it. The service
  writes `add_member` for those chosen and offers the space to each through
  their relationship, as a [group](profiles.md#group) is offered. The
  program learns their handles afterwards, and never sees the contacts.

**Offers are the person's.** An offer of a space of an application arrives
in the person's window, and accepting it is the person's act there; no
program accepts anything. Where the person has a host to name, the window
asks there, as for a group, whether to let the space, and whoever joins it
later, reach them through it ([hosts.md](hosts.md#telling-others-where-to-reach-you)). Once accepted, a space is a program's to see only
once the person approves it for that program, as any space; the window
may offer to do so as it accepts, and `watch` tells the program.

**What the service enforces**, whatever a program asks: it reads and writes
only the spaces the program is approved for, and only as the approval
and the person's role allow; it writes only the shared ops on kinds of
the space's application document, checked as
[profiles.md](profiles.md#what-the-writers-service-checks) says, one entry
for each `write`; it writes no control op, nothing of the account but the
approvals it records, and no reach node; and it gives members, spaces and
files as **handles**, opaque and different for each program on each
device, so that two programs cannot match theirs, and no handle names
anything outside its space. It gives no key, identity log, address, host,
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

**Pages.** `spaces`, `members` and `nodes` answer a page at a time, as the
person's interface pages: `limit`, the cursor `after`, and `more` and
`next` in the reply.

**Sequence numbers.** Each space has a sequence number, which rises when
something in it changes on this device. `nodes` answers with the space's
`seq`, and given `since`, a number it gave before, answers only the nodes
that changed after it, deleted ones included, marked so. A number it did
not give, such as one from before the service last started, is answered
whole.

**Values.** A field of a node is given as its document's type says, but
that a member is given as its handle, and a file as a file handle, which
`write` takes in their place. The type is the one the space's application
document gives. A field that two
people set apart is given with both values, each with the handle of
whoever wrote it, for the program to show as two versions. A value whose
type no such document says, or that is not of its type, is withheld:
marked `withheld`, with nothing in its place, so that a program never
sees a member's identity or a file's keys; its node does not fit.

| Request | Answers |
|---|---|
| `hello` `name` `documents` | the program gives the application documents it implements, and the name it gives itself, shown to the person as one line of at most 60 characters; answers `api`, each document's name as the service hashed it, how this device names the `program`, whether this platform `isolated` it, and what it is `approved` for. A malformed document is refused. Every other request needs a `hello` on the connection first |
| `approve` `application` `change` | asks the person which space of the application, of those it implements, to approve, in the service's picker; answers what was approved, or nothing if they said no |
| `new-space` `application` `name` | a new space of an application it implements, owned by the person, with its document node in the genesis, and `name` as the person's name for it; asks the person first, and the yes approves it, to change it |
| `spaces` | the spaces it may see: each one's handle, the person's name for it, its application, whose it is (a member's handle), and whether this program may change it |
| `members` `space` | each member's handle, the person's name for them, role, whether it is the person, and whether they have left |
| `nodes` `space`, and `parent`, `kind`, `since` | nodes, each with id, kind, parent, name, fields, who made it and when, whether it is deleted, and whether it `fits` the program's documents; the space's `seq` |
| `write` `space` `ops` | one entry of the ops, checked first; parents by id or by index; answers the ids of the nodes it made, in order, and `state`: `waiting` |
| `file-put` `space` `from` | stores the file at the path `from` on this device's disk in the space, and answers a file handle to put in a field |
| `file-get` `space` `file` `to` | writes the file a handle names to the path `to`, fetching what is not here |
| `share` `space` | asks the person whom to share it with, if the program may change the space; answers the members afterwards |
| `watch` | answered with a reply, and the connection then carries only events: `changed`, with a space's handle and its `seq`, for each space at the start and whenever one changed |

What follows is not yet built, and has no number: `send` and real-time
channels, `open` and `preview` for handlers, and `persona`
([proposals/applications.md](../proposals/applications.md)).

### Numbers

| # | Request | Arguments | Reply |
|---|---|---|---|
| 1 | `hello` | 1 `name` text, 2 `documents` [bytes] | 2 `api` uint, 3 `version` text, 4 `applications` [bytes], 5 `program` text, 6 `isolated` bool, 7 `approved` [*approval*] |
| 2 | `watch` |  |  |
| 3 | `approve` | 1 `family` bytes (no longer used), 2 `change` bool, 3 `application` bytes | 2 `approved` *approval* |
| 4 | `new-space` | 1 `application` bytes, 2 `name` text | 2 `space` bytes |
| 5 | `spaces` | 1 `after` uint, 2 `limit` uint | 2 `spaces` [*space*], 3 `more` bool, 4 `next` uint |
| 6 | `members` | 1 `space` bytes, 2 `after` uint, 3 `limit` uint | 2 `members` [*member*], 3 `more` bool, 4 `next` uint |
| 7 | `nodes` | 1 `space` bytes, 2 `parent` bytes, 3 `kind` kind, 4 `since` uint, 5 `after` uint, 6 `limit` uint | 2 `nodes` [*node*], 3 `seq` uint, 4 `more` bool, 5 `next` uint |
| 8 | `write` | 1 `space` bytes, 2 `ops` [*op*] | 2 `nodes` [bytes], 3 `state` text |
| 9 | `file-put` | 1 `space` bytes, 2 `from` text | 2 `file` bytes, 3 `size` uint |
| 10 | `file-get` | 1 `space` bytes, 2 `file` bytes, 3 `to` text | 2 `size` uint |
| 11 | `share` | 1 `space` bytes | 2 `members` [*member*] |

| Error | Name | Means |
|---|---|---|
| 1 | failed | the service could not do it, and key 1 says why |
| 2 | malformed | not one canonical record, larger than 256 KiB, or a field of the wrong type |
| 3 | unknown request | no request of that number |
| 4 | too large | the answer would be larger than a message: ask for less |
| 5 | not approved | no approval of this program covers it, or `hello` has not been said |
| 6 | refused | a write the documents or the rules do not allow; key 2 `at` says which op, by its place |

| Record | Fields |
|---|---|
| *approval* | 1 `family` bytes (no longer used), 2 `change` bool, 3 `space` bytes |
| *space* | 1 `space` bytes, 2 `name` text, 3 `application` bytes, 4 `owner` bytes, 5 `change` bool |
| *member* | 1 `member` bytes, 2 `name` text, 3 `role` text, 4 `you` bool, 5 `left` bool |
| *node* | 1 `id` bytes, 2 `kind` kind, 3 `parent` bytes, 4 `name` text, 5 `fields` [*field*], 6 `fits` bool, 7 `deleted` bool, 8 `by` bytes, 9 `time` uint |
| *field* | 1 `key` uint, 2 `value` any, 3 `versions` [*version*], 4 `withheld` bool |
| *version* | 1 `value` any, 2 `by` bytes, 3 `withheld` bool |
| *op* | as the [shared ops](state.md#operations): 0 the op's number, 32 `create`, 33 `set`, 34 `move`, 35 `delete`, 36 `restore`, and its fields but `beside`, with members and files as handles |

| Stream | 0 | Name | Fields |
|---|---|---|---|
| `watch` | 1 | changed | 1 `space` bytes, 2 `seq` uint |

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
| Granted by | the person, in the service's picker | `add_member`, by a member who may add |
| Protected by | the platform sandbox | its own keys; losing them costs only its spaces |
