# Applications

Status: draft. Sections marked normative touch the protocol; the rest is
guidance for the local interface between the Cardinal service on a device
and the applications it runs.

An application should be able to do something with your friends without
learning anything else about you: not your other spaces, not your other
applications, not who your guardians are, not your devices or addresses.
Scopes tried to express that inside the protocol ([D12](../decisions.md)).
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

Until applications are sandboxed and grants exist, a person's own client uses
a plain interface to the service: one JSON request per line, and one JSON reply
per line, over a channel only that person can open. On Linux this is a socket
of mode 0600. Any language can speak it, so a client needs no library.

A client draws what the service says and sends what the person asked for. If a
client has to decide what something means, that decision belongs in the
service, so that every client behaves the same.

`hello` returns `api`, a number that rises when the interface changes in a way
a client must know of, and the service's version.

A service does not start on data that another version wrote, and then
there is nobody to ask why. So the service's program says, without
starting, which data is there: none, this version's, another version's
(an earlier one, a later one, or one it cannot tell), or data whose marker
cannot be read; what it holds; and the refusal in words. Where a device has a command line, the command says
the same. Asked to, the service's program removes data this version cannot
read. It never removes data it can read that way, nor data it cannot tell
the version of: nothing there asks the person. One service holds a data
directory at a time, and neither a second service nor anything that removes
data runs on a directory one is holding.

`watch` turns a connection into a stream of events,
`{"event": "changed", "seq": n}`, sent once at the start and whenever something
changed. An event carries nothing else. The client asks for what it shows, so an
event it misses, or two that arrive as one, lose nothing.

| Request | Answers |
|---|---|
| `setup-begin` | makes an identity, and gives its 24 words and which two to ask for back; nothing is saved |
| `setup-finish` `name` `answers` | saves it, if the two words match, with `name` as the name the person suggests for themselves; the device is named after its machine, or `device` where the window knows a better name, as on a phone |
| `me`, `me` `name` | the name the person suggests for themselves ([self node](profiles.md#account)), or sets it |
| `pair-show`, `pair-status`, `pair-type` | adds this device to a person's others, or another to theirs; either side may give `device`, the name of the device being added, as `setup-finish` does, and the new device is the one that knows its own name |
| `status`, `devices` | this device, the person's devices, sync, copies, its `conditions`, how many group calls it carries for others without its person (`carrying_calls`), and how many changes in the person's folder could not be saved because the entry that carried them was not accepted (`not_saved`): they stay on this device |
| `device-rename` `device` `name` | renames one of the person's devices, given by name or the start of its key: one line, not empty, and no other of their devices' name, ignoring case, since a device is also found by its name. It sets the name in every [device node](profiles.md#account) for that key. How this person is named to others does not change |
| `conversations` | each contact, most recent first: the last message, and how many are unread |
| `messages` `who` | a conversation, oldest first: each message with what it answers, whether it was edited, its reactions, and the name, type and size of each file with it |
| `say` `who` `text`, and `reply_to`, `attach` | writes a message, in reply to another if given, with the files at the paths in `attach` |
| `save-attachment` `who` `id` `index` `to` | saves a file that came with a message at the path `to`, fetching what is not here |
| `edit-message` `who` `id` `text`, `delete-message` `who` `id` | changes or takes back a message of this person's own |
| `react` `who` `id` `text` | sets this person's reaction to a message, or takes it away with empty text |
| `mark-read` `who` | moves this person's [read marker](profiles.md#relationship) to the last message from `who` |
| `groups` | the [groups](profiles.md#group) this person is in, most recent first, as `conversations` gives contacts, with how many are in each, not counting who has left; and those offered to them, by whom, and whether each is `public`. Each has `reach`: whether this person's hosts are `shared` there, whether the person must be asked first (`ask`), and then `who` would learn `what`; whether a yes of theirs is `waiting` on this device for a host it cannot reach; and `added`, the members who are not their contacts, came while their hosts were named there, and of whom this device has not yet told the person ([hosts.md](hosts.md#telling-others-where-to-reach-you)) |
| `group-create` `name` `people` | makes a group this person owns, with contacts, each offered it in the relationship space with them |
| `group-join` `group`, and `reach`; `group-decline` `group`; `group-leave` `group` | joins a group offered to this person, says no to it, or leaves one. Where the person must be asked, joining needs their answer in `reach`, and without it fails with the question and writes nothing |
| `group-reach` `group` `share` | shares this person's hosts with a group's members, or stops. Either way the person has been told of everyone in `added`, which is then empty on this device. With no host there is nothing to share, and it says so: nothing is kept for later. With a host that cannot be reached now, the yes is kept on this device until it can. Both, and `group-join`, answer with whether the hosts are `shared` now and whether that is `waiting` for the host |
| `group-add` `group` `people`, and `shown`; `group-remove` `group` `who` | an admin adds contacts, with the name the others see for one; the owner takes someone out, by [succeeding](spaces.md#succession) the group without them, which the others' devices follow |
| `group-members` `group` | who is in a group, by what this person calls them, each one's role, and whether they have left |
| `group-set` `group`, and `name`, `introductions`; `group-member` `group` `who`, and `shown`, `introduce` | an admin renames a group or says whether it introduces its members, or changes what one member is shown as and whether they are introduced |
| `contact` `who` `setting`, `who` `name`, `who` `picture`, or `who` `category` | how this person regards someone, what they call them, the picture they see for them, or where they are listed. An empty `name` clears the petname; `picture` is a file in the one folder or a path on this device's disk, copied into the account, and empty clears it. Contacts are listed with `name`, whether it is `own`, `suggested`, and `picture` where there is one. Refusing someone answers with `reach`: the groups they are in where this person's hosts are named, and what each shows them, for the window to [ask about then](hosts.md#telling-others-where-to-reach-you); the service does not bring it up again |
| `invite`, `accept`, and `via` | makes or uses an invitation; `via` says how it came, such as a QR code, to remember how the two met |
| `introductions` | the introductions waiting for this person: someone would like them to meet someone, or has introduced them to someone who said yes |
| `introduce` `who` `to`, and `note` | introduces one contact to another |
| `introduction-accept` `id`, `introduction-decline` `id` | says yes or no to an introduction |
| `group-connect` `group` `who`, and `note` | asks an admin of a group to introduce this person to a member of it |
| `invitations`, `cancel-invitation` `id` | the invitations this person made, and whether each can still be used; cancels one on every device |
| `files` `path` | a folder of the [one folder](profiles.md#one-folder-for-everything-guidance), folders first: the person's files, a category, or a shared folder, whose entries say `who`; a file whose first version someone else wrote says who, as `added_by` |
| `mkdir` `path`, `move` `from` `to`, `remove` `path` | makes a folder, moves or renames, or removes, anywhere in the one folder; a move between spaces copies |
| `copy` `from` `to` | copies a file or folder into the folder `to`, between spaces too |
| `put` `from` `to` | copies a file from this device's disk into the folder `to` |
| `save` `path` `to` | writes a file to the path `to` on this device's disk, fetching what is not here |
| `write` `from` `path` | makes the file at `path` hold what the file `from` on this device's disk holds: a new version, or a new file |
| `share` `who` `paths`, and `text` | puts files of the one folder in the folder shared with `who`, and with `text` sends them in a message too |
| `call` | the call under way: who, and `calling`, `ringing` or `live`; in a group, `people`, how many this device can tell are on it, `linked`, its links, and `frames`, how many came on them and how many of those were new |
| `conditions`, and `plugged_in` `metered` | whether this device [helps others](hosts.md#devices-that-help): what the client knows of its power and network, said whenever either changes; with neither, what the service makes of it now |
| `call-start` `who` or `group`, `call-answer`, `call-end` | rings, takes or ends a call; in a group, ending is leaving it, and starting joins the call going on in it, if there is one |
| `call-media` | turns a connection into a call's audio, in both directions |
| `network-changed`, and `why` | the device's network changed: every session is asked for an answer at once, and people are looked for again, through hosts where needed. Said by whatever sees the change, since a phone asleep runs no timers of its own |

`messages`, `say`, `mark-read`, `react`, `edit-message`, `delete-message` and
`save-attachment` take `group` instead of `who` for a group's conversation, and its messages
say `from`, who wrote each, and for this person's own how many of the
others have read it.

On a `call-media` connection each frame is a line, `{"audio": hex}`, and the
service carries it without looking at it. In a group call each frame that
comes has `from` too, the voice it is, which the client decodes and mixes
apart from the others'. The client chooses the codec and
handles loss and order.

A message of the person's has a `state`, and it says only what is known:

- `waiting`: this device has written it and nothing says it got anywhere.
- `sent`: a reconcile with one of their devices went through, or a host took it
  for them. A notice alone does not count, since nothing acknowledges it. A
  message from another of the person's devices is `sent` here, since that
  device is keeping count of it.
- `read`: the entry that wrote their read marker descends from it, so it covers
  what the device writing it had seen. What arrives beside a marker is not read,
  and deleting a message does not undo one.

### The person grants spaces

An application asks the service for a space. The **service**, not the
application, draws the picker: "Board game wants to play with: Ana, Ben."
The person's choice in that picker is the grant. This is the **powerbox**
pattern from capability systems: there is no permission to request and no
dialog to click through, because choosing is granting.

From the person's choice the service either grants an existing space or
creates a new one, with the application's profile (the hash of its schema,
[profiles.md](profiles.md)) and the chosen people as members. Those people
receive an offer through their relationships with the person, as with any
space ([spaces.md](spaces.md#holding-a-space)), and their own service shows
it: "Daniel invites you to play Board game."

A grant is local to the device: the service records it in the account
space, so the person's other devices honor it, and the person can see and
revoke every grant in one place. Revoking a grant does not change the space;
it only stops that application from reading or writing it.

### What the application sees

For each granted space, the service gives the application:

- the space's state, as nodes of the application's profile, and changes as
  they arrive;
- members as **handles** the service chooses, opaque and different for each
  application, with the person's petname for each where the person has one.
  An application cannot correlate a handle with anything outside the space,
  or across applications;
- ephemeral messages and real-time channels for that space, labeled by the
  space, as for [calls](profiles.md#calls-guidance). The service carries
  them over its own sessions; the application sees no addresses.

### What the application writes

The application asks the service to append ops to a granted space. The
service checks them against the profile and the grant, and signs the entry
with the device's key, **as the person**. Friends' devices see "Daniel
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

## Agents (normative where marked)

An application that must act while the person is away, run on someone
else's machine, or hold its own keys, such as a game server, a household
assistant, or an AI agent, is an **agent**. An agent is its own identity
([identity.md](identity.md#keys-and-powers)). It holds only the memberships
it is given, so it can read nothing else, and compromising it costs only
those spaces.

**Agent of (normative).** `add_member` field 3 names the identity the added
member acts for: its **principal**. It has no effect on validity. Software
shows the member as the principal's agent, "Daniel's game bot", only when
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
