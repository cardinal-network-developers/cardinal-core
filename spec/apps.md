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
a plain interface to the service, over a channel only that person can open.

A client draws what the service says and sends what the person asked for. If a
client has to decide what something means, that decision belongs in the
service, so that every client behaves the same.

**The channel** carries messages and marks where each one ends, so nothing in
a message gives its length. On Linux and Android it is a Unix socket of type
`SOCK_SEQPACKET`, of mode 0600; on Windows, a named pipe in message mode that
only the person's account can open. A message is at most 256 KiB (262,144
bytes). Linux refuses to send a message larger than the sender's socket
buffer, which holds about 208 KiB unless raised, so a program that sends
larger ones raises it (`SO_SNDBUF`). A file goes by its path on the device's
disk, never inside a message.

**Messages.** Each message is exactly one record in the
[base encoding](encoding.md), with nothing after it. A connection carries one
request at a time: the client sends a request, and the service answers it with
one reply before it reads the next. A connection may carry any number of
requests in turn.

**Requests.** A request's key 0 is its number, from the
[tables below](#requests), as a link service names its messages
([encoding.md](encoding.md#kinds)). Its arguments are its other fields,
numbered for each request from 1. An argument that is not given is left out,
and one the service does not know is ignored
([encoding.md](encoding.md#unknown-fields)).

**Replies.** A reply's key 0 is 0 when the request was done, and otherwise an
error's number; key 1 then says why, in words a client may show as they are,
and nothing else follows but the error's own [fields](#what-an-error-says),
where it has any. A reply that was done carries the request's own fields,
numbered from 2. A field that would say nothing (no name, no error, no time
yet) is left out.

| Error | Name | Means |
|---|---|---|
| 1 | failed | the service could not do it, and key 1 says why |
| 2 | malformed | the message was not one canonical record, was larger than 256 KiB, or had a field of the wrong type |
| 3 | unknown request | this service has no request of that number |
| 4 | too large | the answer would be larger than a message may be: ask for less. Of a page whose next item is too large on its own, it says which, in `at` and `id` |
| 5 | needs words | this device has not the power for it, and the request may be made again with the person's 24 words in its `words` |
| 6 | needs for | a guardian accepting an invitation made for someone the guardian names must name them, in `for` |

**Types.** The tables give each field's type: `text`, `bytes`, `uint`, `int`,
`bool` (the uint 0 or 1), `[x]` (a list of x), and in italics a record of the
[records](#records) table. Keys, ids and hashes are always bytes, never hex
in text. A `ref` names a person, a group, a device, a message or a space in an
argument: text, a name or the start of an id in hex as a person types them, or
the bytes of an id as a client holds them. Bytes name that id and nothing
else: the id whole, or as much of it as a reply gives, never a name or the
start of an id, whatever anyone is called. A `kind` is a small uint or the 32
bytes that name a kind or a profile ([encoding.md](encoding.md#kinds)). A
time is milliseconds since 1970 UTC. A duration says its unit in its name
(`seconds_left`, `interval_ms`), but for a guardian policy's `delay` and
`confirm_delay`, which are seconds as [identity.md](identity.md) counts a
policy's delay, each with its `_text` in words.

**Numbers are only added.** A number given to a request, an argument, a
field, a record's field, an event, a frame or an error is never given to
anything else, and its type never changes. What is no longer used is no
longer sent, and its number stays taken. `hello` returns `api`, a number that
rises when the interface changes in a way a client must know of (3 is this
interface), and the service's version. A service that says 2 has nothing of
[groups made for a call](profiles.md#a-group-made-for-a-call), nor of
ringing some of a group: it ignores their arguments, as it ignores any it
does not know, and so rings a whole group where a client meant some of it.
A client sends them only to a service that says 3 or more.

**Pages.** A request whose answer grows with what the person holds answers one
page of it, so that no reply is larger than a message: `status`, `devices`,
`conversations`, `messages`, `groups`, `group-members`, `contact-status`,
`invitations`, `introductions`, `files`, `app-questions`, `approvals` and
`app-offers`, and those of an implementation's
own that list what it holds. The [tables](#numbers) give each its fields for
this. It takes `limit`, the most items a page holds, and a cursor; its reply
says `more`, whether anything comes after the page, and when something does,
`next`, the cursor that asks for the next page. Without a cursor a page starts
at the start; without `limit`, or with 0, it holds as many items as fit. A
page holds one item at least when there is one, and an item too large for a
message on its own is error 4: nothing is cut short to fit. The error says
which item, by its place, `at`, counted as `after` counts, and by its `id`
where its records have one, so that a client can go on past it: with `after`
one more than `at`, or `before` that `id`. A request that
does something besides answering does it with the first page only, and one
whose answer is a single thing, or that changes something, answers whole.

The cursor is `after` for every paged request but `messages`: how many items
came before the page, counted through the reply's lists in turn, in the order
of their numbers. The reply's other fields come whole with every page. A list
that changes between two pages may give an item twice, or not at all, so a
client that must have every one asks again from the start after a `changed`
event. `messages` pages back from the newest: its cursor is `before`, the id
of a message, and a page holds the messages just before that one, oldest
first, with the id of its oldest as `next`. A message taken back since keeps
its place, so the page before it is still the one before it.

**Watching.** `watch` is answered with a reply, and the connection then
carries only events until the client closes it: `{0: 1, 1: seq}`, event 1
(something changed) with `seq`, the count of changes, sent at once and again
whenever something changed. An event carries nothing else. The client asks for
what it shows, so an event it misses, or two that arrive as one, lose nothing.
A window watches with `window` (1): while one does, Cardinal is open.

**A call's media.** `call-media` is answered with a reply, an error when no
call is under way, and the connection then carries the call's frames both
ways, one to a message, until the client or the call goes. Audio is
`{0: 1, 1: bytes}`. A frame of another format the call took, such as video,
is `{0: 2, 1: bytes, 2: format}`, with the format's 32-byte name. In a group
call each frame that comes has key 3 too, `from`, the voice it is, which the
client decodes and mixes apart from the others'; whose voice it is, `call`
says. The service carries frames
without looking at them; the client chooses the codec and handles loss and
order. One thing besides: a window showing video says the shape of its
viewport, `{0: 3, 1: width, 2: height}`, when it opens and whenever it
changes, and is given each receiver's the same way, `from` in a group
([basics/video.md](../basics/video.md#viewports)). The service tells those on
the call, says it again every five seconds, and forgets it when the window's
connection goes. In a group a window's pictures and those it is given
have `size` too, key 4, 1 small or 2 large; it says the level it wants of each
sender, `{0: 4, 1: level, 3: from}`, 0 none, 1 small, 2 large; it is told
which sizes are asked of it, `{0: 5, 1: small, 2: large}`; and `{0: 6}` asks
for a key picture, with `from` and `size` from the window, with `size` to it
([basics/video.md](../basics/video.md#groups)). A window also says whether
its person's camera is on, `{0: 7, 1: camera}`, a boolean, when it opens and
whenever that changes; the service tells those on the call, and takes the
camera to be off when the window's connection goes. Whose cameras are on,
`call` says ([basics/video.md](../basics/video.md#cameras)).

**Seeing the traffic.** Every message being one record, a tool shows the
traffic in the [text rendering](encoding.md#text-rendering) with the names
these tables give: `{request: say, who: "Ana", text: "hi"}`, answered
`{status: ok, reachable: 1}`. That display form is never sent.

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

The program is asked with an option, `--store` to say what is there and
`--clear` to remove it, and starts nothing. It writes one record in the base
encoding to its standard output, with nothing after it, numbered as a reply
is ([table](#what-the-program-says)): key 0 is 0, or an error's number with
why in key 1 when it removed nothing; then its fields, from 2, only ever
added. `store` is `empty`, `current`, `other` or `unreadable`; of another
version's data, `written_by` is `earlier`, `later` or `another`, and
`refusal` says in words why the service does not start on it; `holds`
counts what is there without reading any of it: whether keys or an identity
log are, how many spaces, how many objects and their bytes, how many files
being written and never saved, how many kept on this device only, and
whether anything else the service wrote is.

#### Requests

What each request does. Its number, its arguments' and its reply's are in the
tables that follow.

| Request | Answers |
|---|---|
| `setup-begin` | makes an identity, and gives its 24 words and which two to ask for back; nothing is saved |
| `setup-finish` `name` `answers` | saves it, if the two words match, with `name` as the name the person suggests for themselves; the device is named after its machine, or `device` where the window knows a better name, as on a phone |
| `me`, `me` `name` | the name the person suggests for themselves ([self node](profiles.md#account)), or sets it |
| `pair-show`, `pair-status`, `pair-type` | adds this device to a person's others, or another to theirs; either side may give `device`, the name of the device being added, as `setup-finish` does, and the new device is the one that knows its own name; `pair-show`'s `addrs` are where its pairing socket listens, one of which `pair-type` is given in `at` where the other device does no local discovery and Bluetooth does not find it; the typing side's `admin` is the power the new device joins at, which the new device's `pair-status` says in `power` (`device` or `admin`) for its person to see |
| `status`, `devices` | this device, the person's devices, sync, copies, its `conditions`, how many group calls it carries for others without its person (`carrying_calls`), how many changes in the person's folder could not be saved because the entry that carried them was not accepted (`not_saved`): they stay on this device, what its router gave (`router`: the `external` address and `protocol`, or the `error` why none, in plain words: a router that lets no application open a port, or a port forwarded to another of the person's devices, by its name), `hosts`, how many restore points are on the recovery sheet, and `always_on`, the names of the person's devices that keep their mail and are reached from outside, an explicit host or one that [names itself](hosts.md#a-device-that-can-be-reached-names-itself) |
| `device-rename` `device` `name` | renames one of the person's devices, given by name or the start of its key: one line, not empty, and no other of their devices' name, ignoring case, since a device is also found by its name. It sets the name in every [device node](profiles.md#account) for that key. How this person is named to others does not change |
| `conversations` | each contact, most recent first: the last message, and how many are unread |
| `messages` `who` | a conversation, a [page](#the-local-interface) at a time back from the newest, oldest first in each: each message with what it answers, whether it was edited, its reactions, and the name, type and size of each file with it |
| `say` `who` `text`, and `reply_to`, `attach` | writes a message, in reply to another if given, with the files at the paths in `attach` |
| `save-attachment` `who` `id` `index` `to` | saves a file that came with a message at the path `to`, fetching what is not here |
| `edit-message` `who` `id` `text`, `delete-message` `who` `id` | changes or takes back a message of this person's own |
| `react` `who` `id` `text` | sets this person's reaction to a message, or takes it away with empty text |
| `mark-read` `who` | moves this person's [read marker](profiles.md#relationship) to the last message from `who` |
| `groups` | the [groups](profiles.md#group) this person is in, most recent first, as `conversations` gives contacts, with how many are in each, not counting who has left; and those offered to them, by whom, and whether each is `public`. Each has `reach`: whether this person's hosts are `shared` there, whether the person must be asked first (`ask`), and then `who` would learn `what`; whether a yes of theirs is `waiting` on this device for a host it cannot reach; and `added`, the members who are not their contacts, came while their hosts were named there, and of whom this device has not yet told the person ([hosts.md](hosts.md#telling-others-where-to-reach-you)). Each group, and each one offered, says whether it was made for a call (`for_call`, [profiles.md](profiles.md#a-group-made-for-a-call)), and gives `last_call`: the last call in it that ended on this device, as `call` gives `ended`, with when it ended (`at`, by this device's clock). It is a call this person made, was rung for or was on, never one the device only carried. The device keeps that for itself, for each group it holds or is offered, across restarts; nothing in the group records a call, so another of the person's devices may say otherwise. The note follows a group to the group that succeeds it, and a call under way when its group was succeeded is noted for the successor when it ends; `group` in `last_call` is the id of the group or the offer it is given with, though the call was in a group that one succeeds. An offer of a group that has since been succeeded is of the group that succeeds it, where this device follows it ([profiles.md](profiles.md#group)): its `group` is then the successor's, and joining or declining it is joining or declining that |
| `group-create` `name` `people`, and `for_call`, `history` | makes a group this person owns, with contacts, each offered it in the relationship space with them. With `for_call` true it is one [made for a call](profiles.md#a-group-made-for-a-call): its genesis creates the conversation node with field 3 true. `history` is the genesis's policy on history ([spaces.md](spaces.md#control-operations), field 1): false makes a group that does not share its history with those added later, and true one that does; left out, the group is made as before, with a policy that shares it. Nobody is added later to a group that does not share it ([profiles.md](profiles.md#a-group-made-for-a-call)) |
| `group-join` `group`, and `reach`; `group-decline` `group`; `group-leave` `group`, and `admins` and `anyway` | joins a group offered to this person, says no to it, or leaves one. Where the person must be asked, joining needs their answer in `reach`, and without it fails with the question and writes nothing. Leaving asks first ([profiles.md](profiles.md#group)): an owner leaving others with no admin among them is refused with "Who looks after" and the group's name, writing nothing, until `admins` names members to make admins, which the entry that leaves does, and the reply gives their names in `admins`; and where this device has been passing messages between two members who name no host there, it is refused with that warning until `anyway`. `group-decline` of a group whose call is ringing ends the ringing: on this device as `declined`, and on the person's other devices as `declined_elsewhere`, as the decline reaches each. A call ringing in a group only offered also stops when anything else that let it ring no longer holds ([profiles.md](profiles.md#calls-guidance)), and then ends as `missed` |
| `group-leaving` `group` | what leaving would leave behind, for a window to ask about first: `admins`, the others who look after it; `choose_admin`, whether the person must choose someone to; and `relayed_for`, each pair of members this device passed messages between within thirty days, neither of whom names a host there, by name (`a`, `b`) and id (`a_id`, `b_id`). A leaver cannot know whether those two are contacts: this is only what the device did |
| `group-rejoin` `group` | adds this person back to a group they own or were an admin of and left, which this device still holds ([profiles.md](profiles.md#group), "Coming back"); `groups` lists such groups in `rejoin` |
| `group-reach` `group` `share` | shares this person's hosts with a group's members, or stops. Either way the person has been told of everyone in `added`, which is then empty on this device. With no host there is nothing to share, and it says so: nothing is kept for later. With a host that cannot be reached now, the yes is kept on this device until it can. Both, and `group-join`, answer with whether the hosts are `shared` now and whether that is `waiting` for the host |
| `group-add` `group` `people`, and `shown`; `group-remove` `group` `who`; `group-role` `group` `who` `role` | an admin adds contacts, with the name the others see for one; the owner takes someone out, by [succeeding](spaces.md#succession) the group without them, which the others' devices follow; and a member is given a role, `admin`, `member` or `reader`, as `group-members` says them. A higher role than they have is given by the owner or an admin, with `add_member`, as an addition is; a lower one by the owner alone, by succeeding the group with one that names them with it, which the others' devices follow. `owner` is not a role to give, and nobody changes their own. `group-role` is refused, with nothing written, for a member who has left: a role is given with `add_member`, which would add them back. Someone who left comes back by `group-add`, or by their own `group-rejoin`, where the group shares its history. `group-role` answers `group`, the group as it is now, and where it was succeeded, `was`, the one it left. `group-add` is refused, with nothing written, in a group whose policy does not share its history, and so is `group-rejoin` ([profiles.md](profiles.md#a-group-made-for-a-call)) |
| `group-confirm-move` `group` `moves`, and `to` | the person's OK to how another of their devices moved a group. While a [succession](spaces.md#a-succession-by-a-device-that-is-later-removed) on the way to a group was made by another device of the person's, and nothing of theirs keeps it yet, `groups` gives that group's `moved`, who moved it and, in `device`, which of their devices, and lists in `confirm` the earlier groups each such succession left, nearest first, and in `to_confirm` each such move as a *group change*: `group` the earlier group it left, `to` the group it moved to, `by`, `device`, `at`, `seen`, and what it changed, `taken_out` and `roles`. `moves` names the moves the person was shown, by the earlier groups they left, and is needed; `to`, beside it, names the group each moved to, as `to_confirm` gives it, and a move is kept only where both are the move on the way to `group`. Without `to` a move is named by the group it left alone, which is refused, with nothing written, where the person's devices moved that group to more than one place. This writes the `keep` for each `succeed` among them that still awaits the person's word and for the genesis it names, so that the move stands whatever becomes of that device, and no other: a move that arrived after the person looked is not kept by an OK they gave before it. Once nothing is left to confirm it clears `moved` as `group-moved-seen` does. It answers how many entries it wrote (`kept`). A window MUST NOT send it without its person's word |
| `group-members` `group` | who is in a group, by what this person calls them, each one's `role` (`owner`, `admin`, `member`, who is a writer, or `reader`), and whether they have left. For each other member who has joined and not left, `reach`, how what this person writes gets to them: `contact`, `host`, `through` another member, named in `through`, or `none`; and `reaches_you`, whether anything could carry what they write here. With `none`, or `reaches_you` false, the conversation says nothing connects them ([profiles.md](profiles.md#group)) |
| `group-set` `group`, and `name`, `introductions`, `for_call`; `group-member` `group` `who`, and `shown`, `introduce` | an admin renames a group, says whether it introduces its members, or keeps a group [made for a call](profiles.md#a-group-made-for-a-call) as an ordinary one ("Keep this group"): `for_call` false sets the conversation node's field 3 false, which nothing in that group undoes, and where the group is not one made for a call it writes nothing. `for_call` true is refused, with nothing written: only a genesis makes a group one made for a call, so that is `group-create`'s to say. Or it changes what one member is shown as and whether they are introduced |
| `contact` `who` `setting`, `who` `name`, `who` `picture`, or `who` `category` | how this person regards someone, what they call them, the picture they see for them, or where they are listed. An empty `name` clears the petname; `picture` is a file in the one folder or a path on this device's disk, copied into the account, and empty clears it. Contacts are listed with `name`, whether it is `own`, `suggested`, and `picture` where there is one. `setting` `name-hosts` is the person's yes to the contact having where their hosts are, in the space the two share (a host that cannot be reached now is named once it can), and `no-hosts` their no, which empties it. Refusing someone answers with `reach`: the groups they are in where this person's hosts are named, and what each shows them, for the window to [ask about then](hosts.md#telling-others-where-to-reach-you); the service does not bring it up again |
| `contact-status` `who`, optionally `look` or `at` | how this device reaches one contact, for finding out why it does not: each of their devices, with its session's route (direct and where, or relayed and through what), who opened it, round trip, bytes and loss, and where they see this device; their reach node in the space the two share, with each endpoint and whether it is used or why not; whether and how often they are looked for, and the steps of the last look; their sessions opening and closing since the service started, and why each closed; and what this person's own reach node tells them. With `look` it looks for them first, unless it did a moment ago, and only for the first page; with `at`, an address, it tries each of a trusted contact's devices there first, for when neither side names anything the other can use. Asking does not put the contact in use, so it changes nothing about how they are looked for |
| `invite`, `accept`, and `via` | makes or uses an invitation; `via` says how it came, such as a QR code, to remember how the two met |
| `introductions` | the introductions waiting for this person: someone would like them to meet someone, or has introduced them to someone who said yes |
| `introduce` `who` `to`, and `note` | introduces one contact to another |
| `introduction-accept` `id`, `introduction-decline` `id` | says yes or no to an introduction |
| `group-connect` `group` `who`, and `note` | asks an admin of a group to introduce this person to a member of it |
| `invitations`, `cancel-invitation` `id` | the invitations this person made, and whether each can still be used; cancels one on every device |
| `files` `path` | a folder of the [one folder](profiles.md#one-folder-for-everything-guidance), folders first: the person's files, a category, or a shared folder, whose entries say `who`, or in `Groups` the `group`'s id; `place` says which, by `kind` (`mine`, `category` or `shared`), and for a shared folder its `name` and `who` or `group`; a file whose first version someone else wrote says who, as `added_by` |
| `mkdir` `path`, `move` `from` `to`, `remove` `path` | makes a folder, moves or renames, or removes, anywhere in the one folder; a move between spaces copies |
| `copy` `from` `to` | copies a file or folder into the folder `to`, between spaces too |
| `put` `from` `to` | copies a file from this device's disk into the folder `to` |
| `save` `path` `to`, and `version` | writes a file to the path `to` on this device's disk, fetching what is not here: the version shown, or an earlier `version` as `history` numbers them, which changes nothing in the folder |
| `write` `from` `path` | makes the file at `path` hold what the file `from` on this device's disk holds: a new version, or a new file |
| `history` `path`, `restore` `path` `version` | every version of a file anywhere in the one folder, oldest first, numbered from 1: when, the `device` that wrote it, and `by`, who, where it was someone else, its `size`, whether it is `current` and whether its content is `here`; and bringing one back, as a `set` of the old value ([profiles.md](profiles.md#mapping-to-a-disk-guidance)), fetching first what this device freed of it |
| `deleted` `path`, and `hidden`; `undelete` `path`, and `id` | what was deleted from a folder anywhere in the one folder, the most recent first: each file, folder or link whose own node is deleted, leaving out a `name` that starts with `.` unless `hidden` is true, by its `name`, with its `id`, `time`, when it was deleted, `by`, the device where it was this person (`mine`) and else who, and a file's `size`; and bringing one back by the folder's path and the name it had, listed or not, as a `restore` of its node, with what that delete took beneath it. Where more than one of that name was deleted there, `id`, or the start of it, says which; without it the request is refused. Back beside another of its name, it gives way to the one there and is shown as `name (2)`, or the next number free, and the reply's `path` says where |
| `share` `who` or `group`, `paths`, and `text` | puts files of the one folder in the folder shared with `who`, a contact or a group, or with `group`, and with `text` sends them in a message too, in that conversation. A `who` that names both a contact and a group is refused, with nothing written: which is meant is the person's to say, by `group` or an id |
| `call` | the call under way: who, and `calling`, `ringing` or `live`; in a group, `people`, how many this device can tell are on it, `linked`, its links, and `frames`, how many came on them and how many of those were new, and `voices`, whose each voice heard on it is: the `voice` a frame's `from` says, the person's `identity` as `contacts` gives it, `name`, as `group-members` names them (this person's name for a contact, or else the group's), `contact`, a contact's `picture`, `you`, another device of this person's own, and `camera`, whether its camera is on ([basics/video.md](../basics/video.md#cameras)). A voice is named only when its device's key, the one its frames were checked against, is in a member's log as held here; one no member's log has a key for is left out. A voice newly heard, or a camera coming on or going off, counts as a change to `watch`. In a group, `name` is the group's, and `for_call` says whether it was [made for a call](profiles.md#a-group-made-for-a-call). `admins` is who looks after the group: its owner and its admins, the owner first, leaving out any who have left, each a *member* as `group-members` gives them, but without how they are reached. `caller` is who rang this device, a *member* likewise: the member whose own device first rang it for this call. It is given only on a device that a `ring` for this call reached from one of the caller's own devices; a ring that a member passed on names its caller on that member's word, and gives none. It is never given on the device that made the call, nor on a device that joined a call going on without being rung. On a device already on the call, a later `ring` for it changes nothing, as when another member rings some and this device is among them: `caller` stays as it was, or stays left out. Where the call rings in a group this person has only been offered, `joins` is true: answering joins the group ([profiles.md](profiles.md#calls-guidance)), and `call-answer` must say so with `join`; and `reach` is the offer's, as `groups` gives it, which says whether the person must be asked about their hosts first (`ask`), and then `who` would learn `what`. Each of these becoming known is a change to `watch`. And `ended`, the last call here that ended and `how`: `missed`, `answered_elsewhere` or `declined_elsewhere` (on another of the person's devices), `declined`, `over`, `not_answered`, `they_declined`, `busy` (they were on another call) or `cancelled`, so that a window can tell a call missed from one taken elsewhere, and `at`, when it ended here. Between two people, `offered`, `taken` and `they_take`: the formats the ring offered, those this device takes, and those the other side takes, which are all it sends them, by name, where the ring named any ([basics/video.md](../basics/video.md)); and on a live call, `camera`, whether the other side's camera is on |
| `hosting`; `host-offer` `who`, and `devices`, `envelopes`, `relay_mb`; `host-accept` `who`; `host-end` `who` | [hosting a contact](hosts.md#hosting-a-contact): whom this person hosts, who hosts them, and offers between, ended and declined ones too, those with each person in the order they were offered, each with whether it is `accepted` and whether it `ended`; when it was offered, `offered_at`, accepted, `accepted_at`, and ended, `ended_at`; who ended it, `ended_by`, and whether that was the person offered saying no before any yes, `declined`; `after`, the message of the conversation the offer comes just after, in the order `messages` gives them (left out where it comes before every one), so that a window places the offer there among the messages, as every device does. Each time is that of the entry that made the offer node, the host accepted node or the host ended node, its author's clock, as a message's `time` is, and so the same on every device; where there is more than one yes or end, the first in log order counts; the serving `devices` where it is theirs, the quota (`envelopes`, `relay_bytes`), how many envelopes are `waiting` on this device, what the serving devices together `sees`, and each `serving` device as a *hostable*; and `devices`, their devices that can serve now, each a *hostable*: its `name`, whether it can be reached from `outside` its network, the `services` it gives (`mailbox` only where reachable from outside, `rendezvous`, `relay`) and what it `sees` (`can` holds their names), or `why_not`, a sentence a window shows beside a greyed offer, only where none can give anything. `host-offer` offers to host a trusted contact on the devices named, or every one that can serve, each with what it can give, or, where an offer stands, adds those and sets the quota, and says what each device it is `on` gives. `relay_mb` is a day's relay in millions of bytes; one whose bytes are 2^60 or more, which a [quota class](hosts.md#grants) cannot hold, is refused; `host-accept` is the contact's yes; `host-end` ends a hosting, or an offer, from either side |
| `conditions`, and `plugged_in` `metered` | whether this device [helps others](hosts.md#devices-that-help): what the client knows of its power and network, said whenever either changes; with neither, what the service makes of it now |
| `call-start` `who` or `group`, and `ring`; `call-answer`, and `join`, `reach`; `call-end` | rings, takes or ends a call; in a group, ending is leaving it, and starting joins the call going on in it, if there is one. Between two people, `call-start` and `call-answer` take `formats` (their 32-byte names) or `format_names` (draft short names, such as `video vp8 1`): what the ring offers, and what the answer takes of it; an answer that names none takes voice only. On a call already live between two people, `call-answer` changes what this device takes, and the other side then sends only that ([basics/video.md](../basics/video.md)). Where the call rings in a group only offered to this person (`joins`), `call-answer` joins the group first, as `group-join` does, and then the call, and it must say that the person was told so: it takes `join`, true. Without `join`, or with it false, it fails with the sentence that answering joins the group, by its name, writes nothing, and the call goes on ringing; so a window made before this joins nobody to a group unannounced. A window sends `join` only where its person was shown that sentence. It takes `reach` as `group-join` does, the person's answer about their hosts: where they must be asked and it is not given, it fails with the question, writes nothing, and the call goes on ringing. The window asks where the call rings and sends the answer, and sends neither answer unasked. As it answers, the service checks again everything that let the call ring ([profiles.md](profiles.md#calls-guidance)), not only what held when the ring came: where the group has since been declined, or any of it no longer holds, the answer fails, joins nothing, and the ringing stops. The three are looked at in this order: `join` first, then everything that let the call ring, then `reach`. Where the group cannot be joined for a reason that may pass, the call is not answered and goes on ringing. Where the call stops ringing while the group is being joined, the group stays joined and the answer fails, saying that the call has stopped. `join` or `reach` given for a call between two people is refused, with nothing done. Given for a call in a group the person has already joined, as when another of their devices joined it meanwhile, each changes nothing, and the call is answered. `call-end` on such a ring says no to the call and not to the group: the offer stays in `groups`. `call-end` on a group call this person made, with nobody else heard on it, also stops it ringing on the devices this one rang, where it ends as `missed` ([profiles.md](profiles.md#calls-guidance), A caller who gives up). With `group`, `call-start` takes `ring`, members of the group: it rings only them, with a `ring` nobody passes on ([profiles.md](profiles.md#calls-guidance), Ringing some), and without it the whole group is rung, as before. On a group whose call this person is on already, live or still calling with nobody else on it, `call-start` with `ring` rings those named into that call, which is how someone just added is rung; otherwise it starts the group's call, or joins the one going on there, and rings those named. Each one named is a member of the group who has not left, is not this person, and is a contact of this person's whom they have not refused; one named twice is rung once. Where any is not, or `ring` is empty or comes with `who`, the request is refused, saying who and why, and nobody is rung. Otherwise it answers at once: each one named is rung on a session there is, one to a device, and one with no session is looked for once and rung if found while the call is still this person's. That none of them can be reached now is no refusal: a call that reaches nobody rings out as any call does. Someone who has not joined the group, and whom someone else offered it, is not rung by it; this device cannot always tell that, and the request is not refused for it |
| `clip-copy` `text`, `clip` | the clipboard shared by the person's own devices ([basics/clipboard.md](../basics/clipboard.md), a draft): copies text to their other devices online, or gives the last text copied on any of them in the last ten minutes, `from` which device, whether `here`, and how many `seconds` ago |
| `call-media` | turns a connection into a call's audio, in both directions, and its other formats' frames |
| `app-questions`, `app-answer` `id` `yes`, and `people`, `role` | what programs ask of the person through the [application interface](#the-application-interface), waiting: what each `asks` (`family`, `new-space` or `share`), in words a window shows as they are (`what`), and for a share the application's default `role`; and the person's answer, with whom to share and as what (`reader` or `writer`) |
| `approvals`, `approval-revoke` `id` | every [approval](#approvals) in the account, on every device: the program, the name it gave itself, what it `covers`, whether it may `change` it, on which `device`, and whether it is `revoked`; and revoking one |
| `app-offers`, `app-join` `space` | the spaces of applications offered to the person and not yet taken, with the application's name and sentence from the space's document node; and taking one, which is kept in the account |
| `network-changed`, and `why` | the device's network changed: every session is asked for an answer at once, and people are looked for again, through hosts where needed. Said by whatever sees the change, since a phone asleep runs no timers of its own |
| `wake` | the device woke: as `network-changed`, and its [known paths](hosts.md#known-paths) are checked and its anchors reached again. Said by whatever sees it wake |

`messages`, `say`, `mark-read`, `react`, `edit-message`, `delete-message` and
`save-attachment` take `group` instead of `who` for a group's conversation, and its messages
say `from`, who wrote each, and for this person's own how many of the
others have read it.

A message of the person's has a `state`, and it says only what is known:

- `waiting`: this device has written it and nothing says it got anywhere.
- `sent`: a reconcile with one of their devices went through, or a host took it
  for them. A notice alone does not count, since nothing acknowledges it. A
  message from another of the person's devices is `sent` here, since that
  device is keeping count of it.
- `read`: the entry that wrote their read marker descends from it, so it covers
  what the device writing it had seen. What arrives beside a marker is not read,
  and deleting a message does not undo one.

#### Numbers

Each request's number, and the numbers and types of its arguments and of its
reply's fields. A request marked † is this implementation's own, which the
table above does not describe: it is numbered here so that no other request
takes its number. A request no longer answered, and a field no longer used,
stay listed, so that their numbers stay taken; a service answers a request no
longer answered with error 3.

##### 1–29: The service, this device, and the person's devices

| # | Request | Arguments | Reply |
|---|---|---|---|
| 1 | `hello` |  | 2 `api` uint, 3 `version` text |
| 2 | `status` | 1 `after` uint, 2 `limit` uint | 2 `bluetooth` *bluetooth*, 3 `carrying_calls` uint, 4 `conditions` *conditions*, 5 `conflicts` uint, 6 `copies` *copies*, 7 `devices` [*device*], 8 `files_ready` bool, 9 `home` text, 10 `hosts` uint, 11 `identity` bytes, 12 `identity_id` bytes, 13 `inspection` *inspection*, 14 `left_behind` [text], 15 `listen` text, 16 `mount` text, 17 `mount_unavailable` text, 18 `mounted` text, 19 `moved_from` uint, 20 `name` text, 21 `network` *network*, 22 `not_saved` uint, 23 `not_saved_undone` uint, 24 `old` *old versions*, 25 `pairing` *pairing*, 26 `peers` [text], 27 `pending_changes` bool, 28 `progress` *progress*, 29 `read_markers` bool, 30 `removed` bool, 31 `retention` text, 32 `router` *router*, 33 `spaces` [*space*], 34 `uptime_s` uint, 35 `more` bool, 36 `next` uint, 37 `redial` *redial*, 38 `always_on` [text] |
| 3 | `watch` | 1 `window` bool |  |
| 4 | `stop` † |  |  |
| 5 | `reload` † |  |  |
| 6 | `conditions` | 1 `plugged_in` bool, 2 `metered` bool | 2 `helps` bool, 3 `metered` bool, 4 `plugged_in` bool |
| 7 | `network-changed` | 1 `why` text | 2 `checking` uint |
| 8 | `setup-begin` |  | 2 `ask` [uint], 3 `words` [text] |
| 9 | `setup-finish` | 1 `name` text, 2 `answers` [text], 3 `device` text | 2 `device` text, 3 `name` text |
| 10 | `me` | 1 `name` text | 2 `name` text, 3 `set` bool |
| 11 | `devices` | 1 `after` uint, 2 `limit` uint | 2 `devices` [*device*], 3 `more` bool, 4 `next` uint |
| 12 | `device-rename` | 1 `device` ref, 2 `name` text | 2 `key` bytes, 3 `name` text |
| 13 | `remove-device` † | 1 `who` ref, 2 `lost` bool, 3 `words` text | 2 `dropped` uint, 3 `name` text |
| 14 | `pair-show` | 1 `admin` bool (no longer used), 2 `device` text | 2 `addrs` [text], 3 `code` text |
| 15 | `pair-status` |  | 2 `admin` text, 3 `code` text, 4 `error` text, 5 `files` bool, 6 `state` text, 7 `power` text |
| 16 | `pair-type` | 1 `code` text, 2 `at` text, 3 `admin` bool, 4 `words` text, 5 `device` text | 2 `name` text |

##### 30–69: People, conversations and invitations

| # | Request | Arguments | Reply |
|---|---|---|---|
| 30 | `contacts` † | 1 `all` bool, 2 `after` uint, 3 `limit` uint | 2 `contacts` [*contact*], 3 `more` bool, 4 `next` uint |
| 31 | `contact` | 1 `who` ref, 2 `setting` text, 3 `name` text, 4 `picture` text, 5 `category` text, 6 `host` text | 2 `category` text, 3 `name` text, 4 `own` bool, 5 `picture` text, 6 `reach` [*group shown*], 7 `suggested` text, 8 `named` text |
| 32 | `contact-status` | 1 `who` ref, 2 `look` bool, 3 `at` text, 4 `after` uint, 5 `limit` uint | 2 `devices` [*contact's device*], 3 `direct_sessions` bool, 4 `identity` bytes, 5 `in_use_for_s` uint, 6 `introductions` bool, 7 `last_look` [*step*], 8 `look_every_s` uint, 9 `looked_for` text, 10 `looked_s_ago` uint, 11 `looking` bool, 12 `looking_since` uint, 13 `looks_without_session` uint, 14 `name` text, 15 `nearby` *nearby*, 16 `nearby_tries` [*step*], 17 `own` bool, 18 `refused` bool, 19 `router` *router*, 20 `sessions` [*step*], 21 `suggested` text, 22 `their_reach` [*reach seen*], 23 `trusted` bool, 24 `your_reach` [*reach seen*], 25 `more` bool, 26 `next` uint |
| 33 | `conversations` | 1 `after` uint, 2 `limit` uint | 2 `conversations` [*conversation*], 3 `more` bool, 4 `next` uint |
| 34 | `messages` | 1 `who` ref, 2 `group` ref, 3 `before` ref, 4 `limit` uint | 2 `group` bytes, 3 `messages` [*message*], 4 `name` text, 5 `more` bool, 6 `next` bytes |
| 35 | `say` | 1 `who` ref, 2 `text` text, 3 `reply_to` ref, 4 `attach` [text], 5 `group` ref | 2 `reachable` bool |
| 36 | `save-attachment` | 1 `who` ref, 2 `id` ref, 3 `index` uint, 4 `to` text, 5 `group` ref | 2 `path` text, 3 `size` uint |
| 37 | `edit-message` | 1 `who` ref, 2 `id` ref, 3 `text` text, 4 `group` ref |  |
| 38 | `delete-message` | 1 `who` ref, 2 `id` ref, 3 `group` ref |  |
| 39 | `react` | 1 `who` ref, 2 `id` ref, 3 `text` text, 4 `group` ref |  |
| 40 | `mark-read` | 1 `who` ref, 2 `group` ref | 2 `kept` bool, 3 `marked` bool, 4 `why` text |
| 41 | `read-markers` † | 1 `on` bool | 2 `on` bool |
| 42 | `invite` | 1 `address` text, 2 `name` text, 3 `hosts_only` bool, 4 `no_introductions` bool | 2 `code` text |
| 43 | `accept` | 1 `code` text, 2 `name` text, 3 `via` text, 4 `hosts_only` bool, 5 `no_introductions` bool, 6 `for` ref | 2 `name` text, 3 `recovery_of` bytes |
| 44 | `invitations` | 1 `after` uint, 2 `limit` uint | 2 `invitations` [*invitation*], 3 `more` bool, 4 `next` uint |
| 45 | `cancel-invitation` | 1 `id` ref |  |
| 46 | `introductions` | 1 `after` uint, 2 `limit` uint | 2 `introductions` [*introduction*], 3 `more` bool, 4 `next` uint |
| 47 | `introduce` | 1 `who` ref, 2 `to` ref, 3 `note` text |  |
| 48 | `introduction-accept` | 1 `id` ref | 2 `name` text, 3 `recovery_of` bytes |
| 49 | `introduction-decline` | 1 `id` ref |  |

##### 70–99: Groups

| # | Request | Arguments | Reply |
|---|---|---|---|
| 70 | `groups` | 1 `after` uint, 2 `limit` uint | 2 `groups` [*group*], 3 `offers` [*offer*], 4 `more` bool, 5 `next` uint, 6 `rejoin` [*rejoin*] |
| 71 | `group-create` | 1 `name` text, 2 `people` [ref], 3 `for_call` bool, 4 `history` bool | 2 `group` bytes, 3 `name` text |
| 72 | `group-join` | 1 `group` ref, 2 `reach` bool | 2 `group` bytes, 3 `name` text, 4 `shared` bool, 5 `waiting` bool |
| 73 | `group-decline` | 1 `group` ref |  |
| 74 | `group-leave` | 1 `group` ref, 2 `admins` [ref], 3 `anyway` bool | 2 `admins` [text] |
| 75 | `group-reach` | 1 `group` ref, 2 `share` bool, 3 `host` text | 2 `shared` bool, 3 `waiting` bool, 4 `taken_out` bool |
| 76 | `group-add` | 1 `group` ref, 2 `people` [ref], 3 `shown` text |  |
| 77 | `group-remove` | 1 `group` ref, 2 `who` ref | 2 `group` bytes, 3 `left_out` [bytes], 4 `was` bytes |
| 78 | `group-members` | 1 `group` ref, 2 `after` uint, 3 `limit` uint | 2 `group` bytes, 3 `members` [*member*], 4 `name` text, 5 `more` bool, 6 `next` uint |
| 79 | `group-set` | 1 `group` ref, 2 `name` text, 3 `introductions` bool, 4 `for_call` bool |  |
| 80 | `group-member` | 1 `group` ref, 2 `who` ref, 3 `shown` text, 4 `introduce` bool |  |
| 81 | `group-connect` | 1 `group` ref, 2 `who` ref, 3 `note` text | 2 `asked` bool |
| 82 | `group-role` | 1 `group` ref, 2 `who` ref, 3 `role` text | 2 `group` bytes, 3 `was` bytes |
| 83 | `group-post-again` † | 1 `group` ref | 2 `posted` uint |
| 84 | `group-moved-seen` † | 1 `group` ref |  |
| 85 | `group-confirm-move` | 1 `group` ref, 2 `moves` [bytes], 3 `to` [bytes] | 2 `kept` uint |
| 86 | `group-leaving` | 1 `group` ref | 2 `admins` [text], 3 `choose_admin` bool, 4 `group` bytes, 5 `name` text, 6 `relayed_for` [*relayed for*] |
| 87 | `group-rejoin` | 1 `group` ref | 2 `group` bytes, 3 `name` text |

##### 100–119: Calls and the clipboard

| # | Request | Arguments | Reply |
|---|---|---|---|
| 100 | `call` |  | 2 `call` *call*, 3 `ended` *call ended* |
| 101 | `call-start` | 1 `who` ref, 2 `group` ref, 3 `formats` [bytes], 4 `format_names` [text], 5 `ring` [ref] |  |
| 102 | `call-answer` | 1 `formats` [bytes], 2 `format_names` [text], 3 `reach` bool, 4 `join` bool |  |
| 103 | `call-end` |  |  |
| 104 | `call-media` |  |  |
| 105 | `clip-copy` | 1 `text` text | 2 `devices` uint |
| 106 | `clip` |  | 2 `from` text, 3 `here` bool, 4 `seconds` uint, 5 `text` text |

##### 120–149: The one folder

| # | Request | Arguments | Reply |
|---|---|---|---|
| 120 | `files` | 1 `path` text, 2 `after` uint, 3 `limit` uint | 2 `files` [*file*], 3 `path` text, 4 `place` *place*, 5 `more` bool, 6 `next` uint |
| 121 | `mkdir` | 1 `path` text | 2 `path` text |
| 122 | `move` | 1 `from` text, 2 `to` text | 2 `path` text |
| 123 | `remove` | 1 `path` text | 2 `path` text |
| 124 | `copy` | 1 `from` text, 2 `to` text | 2 `path` text |
| 125 | `put` | 1 `from` text, 2 `to` text | 2 `path` text |
| 126 | `save` | 1 `path` text, 2 `to` text, 3 `version` uint | 2 `path` text, 3 `size` uint |
| 127 | `write` | 1 `from` text, 2 `path` text | 2 `path` text |
| 128 | `share` | 1 `who` ref, 2 `paths` [text], 3 `text` text, 4 `group` ref | 2 `message` bool, 3 `path` text |
| 129 | `mount` † | 1 `path` text | 2 `path` text |
| 130 | `unmount` † |  |  |
| 131 | `flush` † |  | 2 `entries` uint |
| 132 | `conflicts` † | 1 `after` uint, 2 `limit` uint | 2 `conflicts` [*conflict*], 3 `more` bool, 4 `next` uint |
| 133 | `history` | 1 `path` text, 2 `after` uint, 3 `limit` uint | 2 `path` text, 3 `versions` [*version*], 4 `more` bool, 5 `next` uint |
| 134 | `restore` | 1 `path` text, 2 `version` uint | 2 `path` text, 3 `version` uint |
| 135 | `pin` † | 1 `path` text | 2 `on_demand` bool, 3 `path` text |
| 136 | `unpin` † | 1 `path` text | 2 `on_demand` bool, 3 `path` text |
| 137 | `retention` † | 1 `mode` text | 2 `retention` text |
| 138 | `keep-old` † | 1 `keep` text, 2 `space` ref | 2 `keep` text |
| 139 | `free-space` † | 1 `dry_run` bool, 2 `unnamed` bool, 3 `delete` bool | 2 `bytes` uint, 3 `deleted` bool, 4 `left` uint, 5 `objects` uint, 6 `only_here` *only here*, 7 `unchecked` bool, 8 `unsure` [text] |
| 140 | `space-usage` † | 1 `after` uint, 2 `limit` uint | 2 `spaces` [*space usage*], 3 `more` bool, 4 `next` uint |
| 141 | `history-empty` † | 1 `space` ref | 2 `bytes` uint, 3 `left` uint, 4 `objects` uint |

##### 150–179: Guardians and recovery

| # | Request | Arguments | Reply |
|---|---|---|---|
| 150 | `guardians` † |  | 2 `asked` [text], 3 `changes` [*guardian change*], 4 `copy_full` [text], 5 `data` bool, 6 `delay` uint, 7 `delay_text` text, 8 `frozen` bool, 9 `guardians` uint, 10 `names` [text], 11 `ready` [text], 12 `recoveries` [*recovery*], 13 `threshold` uint |
| 151 | `guardians-set` † | 1 `who` [ref], 2 `threshold` uint, 3 `delay` uint, 4 `words` text | 2 `delay` uint, 3 `delay_text` text, 4 `names` [text], 5 `pending` bool, 6 `threshold` uint |
| 152 | `guardians-object` † | 1 `fingerprint` text |  |
| 153 | `guardians-ask` † | 1 `who` ref | 2 `name` text |
| 154 | `guarding` † |  | 2 `accepted` [text], 3 `asked` [text], 4 `guarding` [*guarded*], 5 `named_in_change` [text], 6 `now_ms` uint, 7 `no_longer_needed` [*no longer needed*] |
| 155 | `guarding-invite` † | 1 `who` ref, 2 `at` text | 2 `code` text, 3 `name` text |
| 156 | `guarding-accept` † | 1 `who` ref | 2 `already` bool, 3 `name` text, 4 `persona` bytes |
| 157 | `guarding-confirm-change` † | 1 `who` ref, 2 `fingerprint` text, 3 `understood` bool | 2 `accepted` [text], 3 `asked` [text], 4 `guarding` [*guarded*], 5 `named_in_change` [text], 6 `now_ms` uint, 7 `no_longer_needed` [*no longer needed*] |
| 158 | `guarding-never` † | 1 `who` ref, 2 `fingerprint` text | 2 `accepted` [text], 3 `asked` [text], 4 `guarding` [*guarded*], 5 `named_in_change` [text], 6 `now_ms` uint, 7 `no_longer_needed` [*no longer needed*] |
| 159 | `guarding-caution` † | 1 `who` ref | 2 `caution` text, 3 `name` text |
| 160 | `guarding-endorse` † | 1 `who` ref, 2 `fingerprint` text, 3 `understood` bool | 2 `accepted` [text], 3 `asked` [text], 4 `guarding` [*guarded*], 5 `named_in_change` [text], 6 `now_ms` uint, 7 `no_longer_needed` [*no longer needed*] |
| 161 | `guarding-confirm` † | 1 `who` ref, 2 `fingerprint` text, 3 `understood` bool | 2 `accepted` [text], 3 `asked` [text], 4 `guarding` [*guarded*], 5 `named_in_change` [text], 6 `now_ms` uint, 7 `no_longer_needed` [*no longer needed*] |
| 162 | `recover` † |  | 2 `asked` bool, 3 `confirmed` uint, 4 `endorsed` uint, 5 `fingerprint` text, 6 `guardians` uint, 7 `held` uint, 8 `helper` bool, 9 `identity` bytes, 10 `in_effect` bool, 11 `lost_at` uint, 12 `lost_devices` [*lost device*], 13 `pair_again` [*pair again*], 14 `proposed` uint, 15 `successions` [*succession*] (no longer used), 16 `threshold` uint, 17 `under_way` bool, 18 `finished` bool, 19 `words` text, 20 `kept_changes` [*kept change*] |
| 163 | `recover-start` † | 1 `code` text, 2 `identity` ref | 2 `fingerprint` text, 3 `identity` bytes |
| 164 | `recover-invite` † | 1 `at` text | 2 `code` text, 3 `fingerprint` text |
| 165 | `recover-keep-succession` † (no longer answered) | 1 `id` text, 2 `keep` bool | 2 `answered` uint, 3 `kept` bool |
| 166 | `recover-lost-at` † | 1 `lost_at` uint | 2 `lost_devices` [*lost device*] |
| 167 | `recover-cancel` † |  | 2 `fingerprint` text |
| 168 | `recover-finish` † | 1 `without_account` bool, 2 `lost_at` uint | 2 `account` bool, 3 `lost_devices` [*lost device*], 4 `pair_again` [*pair again*], 5 `words` text |
| 169 | `keep-work` † | 1 `name` text, 2 `up_to` text | 2 `kept` uint, 3 `set_aside` [*set aside*] |
| 170 | `recovery-check` † | 1 `words` text |  |
| 171 | `recovery-sheet` † |  | 2 `hosts` [*host*] |
| 172 | `restore-from-host` † | 1 `words` text, 2 `at` text, 3 `key` text (no longer used), 4 `key` bytes | 2 `at` text |
| 173 | `recover-undo` † | 1 `to` bytes | 2 `group` bytes, 3 `kept_changes` [*kept change*] |
| 174 | `recover-kept-seen` † | 1 `to` [bytes] | 2 `kept_changes` [*kept change*] |

##### 180–199: Networks, hosts and peers

| # | Request | Arguments | Reply |
|---|---|---|---|
| 180 | `router` † | 1 `on` bool, 2 `this_device` bool | 2 `error` text, 3 `everywhere` bool, 4 `external` text, 5 `named` [text], 6 `network` *network*, 7 `on` bool, 8 `protocol` text, 9 `seconds_left` uint, 10 `this_device` bool |
| 181 | `bluetooth` † | 1 `mode` text | 2 `available` bool, 3 `channels_in` uint, 4 `error` text, 5 `mode` text, 6 `on` bool, 7 `psm` uint, 8 `radio` text, 9 `recognized` uint, 10 `seen` uint, 11 `why_not` text, 12 `windows` uint, 13 `too_old` bool |
| 182 | `network` † | 1 `mine` bool, 2 `name` text | 2 `answered` bool, 3 `ask` bool, 4 `known` bool, 5 `mine` bool, 6 `name` text, 7 `router` text, 8 `routers` bool |
| 183 | `host` † | 1 `addresses` [text] | 2 `hosts` [*host*], 3 `warnings` [text] |
| 184 | `host-off` † |  | 2 `hosts` [*host*] |
| 185 | `peer-add` † | 1 `addr` text | 2 `addr` text |
| 186 | `peer-remove` † | 1 `addr` text |  |
| 187 | `peer-list` † | 1 `after` uint, 2 `limit` uint | 2 `peers` [*peer*], 3 `more` bool, 4 `next` uint |
| 188 | `host-offer` | 1 `who` ref, 2 `devices` [text], 3 `envelopes` uint, 4 `relay_mb` uint | 2 `devices` [text], 3 `sees` text, 4 `on` [*hostable*] |
| 189 | `host-accept` | 1 `who` ref | 2 `sees` text |
| 190 | `host-end` | 1 `who` ref | 2 `ended` bool |
| 191 | `hosting` |  | 2 `can` [text], 3 `hosting` [*hosting*], 4 `why_not` text, 5 `devices` [*hostable*] |

##### 200–219: Inspection and measuring

| # | Request | Arguments | Reply |
|---|---|---|---|
| 200 | `inspect-on` † | 1 `minutes` uint | 2 `token` bytes, 3 `until` uint |
| 201 | `inspect-off` † |  | 2 `was_on` bool |
| 202 | `inspect` † | 1 `token` ref, 2 `after` uint, 3 `limit` uint | 2 `device` *this device*, 3 `identity` *identity*, 4 `others` [*other log*], 5 `spaces` [*space held*], 6 `store` *store*, 7 `version` text, 8 `more` bool, 9 `next` uint |
| 203 | `inspect-identity` † | 1 `token` ref, 2 `who` ref, 3 `entry` ref, 4 `path` [int or text], 5 `value_bytes` uint, 6 `items` uint, 7 `after` uint, 8 `limit` uint | 2 `attached` [*attached log*], 3 `entries` [*identity entry*], 4 `id` bytes, 5 `stalled` [bytes], 6 `value` *value*, 7 `more` bool, 8 `next` uint |
| 204 | `inspect-space` † | 1 `token` ref, 2 `space` ref, 3 `value_bytes` uint, 4 `items` uint, 5 `after` uint, 6 `limit` uint | 2 `account` bool, 3 `bytes` uint, 4 `conflicts` uint, 5 `created` uint, 6 `creator` bytes, 7 `current_epoch` bytes, 8 `entries` uint, 9 `epochs` [*epoch*], 10 `files` bool, 11 `heads` [bytes], 12 `id` bytes, 13 `kinds` [*kind count*], 14 `label` text, 15 `members` [*space member*], 16 `my_role` uint, 17 `nodes` uint, 18 `opened` bool, 19 `owner` bytes, 20 `pending` uint, 21 `policy` *policy*, 22 `profile` kind, 23 `reach` [*reach node*], 24 `rejected` uint, 25 `root` *root*, 26 `sealed` uint, 27 `stats` *stats*, 28 `successor` bytes, 29 `unwitnessed` uint, 30 `valid` uint, 31 `more` bool, 32 `next` uint |
| 205 | `inspect-entries` † | 1 `token` ref, 2 `space` ref, 3 `view` text, 4 `offset` uint (no longer used), 5 `count` uint (no longer used), 6 `after` uint, 7 `limit` uint | 2 `entries` [*entry*], 3 `offset` uint (no longer used), 4 `pending` uint, 5 `total` uint, 6 `more` bool, 7 `next` uint |
| 206 | `inspect-entry` † | 1 `token` ref, 2 `space` ref, 3 `entry` ref, 4 `sealed_id` ref, 5 `path` [int or text], 6 `value_bytes` uint, 7 `items` uint, 8 `after` uint, 9 `limit` uint | 2 `accepted` bool, 3 `children` [bytes], 4 `entry` bytes, 5 `header` *value*, 6 `ops` [*op*], 7 `position` uint, 8 `sealed` *value*, 9 `sealed_id` bytes, 10 `signatures` [*signature*], 11 `valid` bool, 12 `weigh` *weight*, 13 `value` *value*, 14 `more` bool, 15 `next` uint |
| 207 | `inspect-nodes` † | 1 `token` ref, 2 `space` ref, 3 `kind` kind, 4 `parent` ref, 5 `offset` uint (no longer used), 6 `count` uint (no longer used), 7 `after` uint, 8 `limit` uint | 2 `nodes` [*node*], 3 `offset` uint (no longer used), 4 `total` uint, 5 `more` bool, 6 `next` uint |
| 208 | `inspect-node` † | 1 `token` ref, 2 `space` ref, 3 `node` ref, 4 `path` [int or text], 5 `value_bytes` uint, 6 `items` uint, 7 `after` uint, 8 `limit` uint | 2 `bytes` uint, 3 `children` uint, 4 `created` uint, 5 `created_in` bytes, 6 `creator` bytes, 7 `delete_conflict` bool, 8 `deleted` bool, 9 `fields` [[uint]], 10 `history` [*node history*], 11 `id` bytes, 12 `kind` kind, 13 `name` text, 14 `parent` bytes, 15 `position` uint, 16 `special` text, 17 `values` [*node field*], 18 `value` *value*, 19 `more` bool, 20 `next` uint |
| 209 | `debug-tree` † | 1 `after` uint, 2 `limit` uint | 2 `deleted` uint, 3 `epoch` bytes, 4 `heads` bytes, 5 `items` [*tree item*], 6 `mounted` bool, 7 `pending` bool, 8 `settle` uint, 9 `state` bytes, 10 `stuck` [*stuck item*], 11 `unshown` [*unshown node*], 12 `more` bool, 13 `next` uint |
| 210 | `speedtest` † | 1 `device` ref | 2 `device` text, 3 `ms` uint, 4 `receive` uint, 5 `received_bytes` uint, 6 `rtt_median_us` uint, 7 `rtt_min_us` uint, 8 `send` uint, 9 `sent_bytes` uint |

##### 220–239: Applications

| # | Request | Arguments | Reply |
|---|---|---|---|
| 220 | `app-questions` | 1 `after` uint, 2 `limit` uint | 2 `questions` [*app question*], 3 `more` bool, 4 `next` uint |
| 221 | `app-answer` | 1 `id` uint, 2 `yes` bool, 3 `people` [ref], 4 `role` text |  |
| 222 | `approvals` | 1 `after` uint, 2 `limit` uint | 2 `approvals` [*approval*], 3 `more` bool, 4 `next` uint |
| 223 | `approval-revoke` | 1 `id` ref |  |
| 224 | `app-offers` | 1 `after` uint, 2 `limit` uint | 2 `offers` [*app offer*], 3 `more` bool, 4 `next` uint |
| 225 | `app-join` | 1 `space` ref | 2 `space` bytes, 3 `name` text |
| 226 | `wake` |  | 2 `checking` uint |
| 227 | `deleted` | 1 `path` text, 2 `after` uint, 3 `limit` uint, 4 `hidden` bool | 2 `files` [*deleted file*], 3 `path` text, 4 `more` bool, 5 `next` uint |
| 228 | `undelete` | 1 `path` text, 2 `id` ref | 2 `id` bytes, 3 `path` text |

##### What the program says

What the service's program writes when asked with an option, numbered as a
reply is.

| Asked | Reply |
|---|---|
| `--store` | 2 `holds` *data held*, 3 `refusal` text, 4 `store` text, 5 `written_by` text |
| `--clear` |  |

##### What an error says

The fields an error's reply may carry after key 1, numbered as a reply's
fields are: 2 `at` uint, 3 `id` bytes. Error 4 to a paged request has `at`,
and `id` where its records have one; no other error has any.

##### Records

The records that replies hold. A record's fields are numbered from 1.

| Record | Fields |
|---|---|
| *app offer* | 1 `application` text, 2 `from` text, 3 `name` text, 4 `sentence` text, 5 `space` bytes |
| *app question* | 1 `asks` text, 2 `id` uint, 3 `name` text, 4 `program` text, 5 `role` text, 6 `what` text |
| *approval* | 1 `change` bool, 2 `covers` text, 3 `device` text, 4 `family` bytes, 5 `id` bytes, 6 `name` text, 7 `program` text, 8 `revoked` bool, 9 `this_device` bool |
| *attached log* | 1 `bytes` uint, 2 `entries` uint, 3 `id` bytes |
| *attachment* | 1 `name` text, 2 `size` uint, 3 `type` text |
| *bluetooth* | 1 `available` bool, 2 `channels_in` uint, 3 `error` text, 4 `mode` text, 5 `on` bool, 6 `psm` uint, 7 `radio` text, 8 `recognized` uint, 9 `seen` uint, 10 `why_not` text, 11 `windows` uint, 12 `too_old` bool |
| *call* | 1 `frames` *frames*, 2 `group` bytes, 3 `id` bytes, 4 `linked` uint, 5 `name` text, 6 `offered` [bytes], 7 `people` uint, 8 `picture` text, 9 `seconds` uint, 10 `state` text, 11 `taken` [bytes], 12 `who` bytes, 13 `voices` [*voice*], 14 `they_take` [bytes], 15 `camera` bool, 16 `caller` *member*, 17 `admins` [*member*], 18 `joins` bool, 19 `reach` *group reach*, 20 `for_call` bool |
| *call ended* | 1 `group` bytes, 2 `how` text, 3 `id` bytes, 4 `name` text, 5 `who` bytes, 6 `at` uint |
| *conditions* | 1 `helps` bool, 2 `metered` bool, 3 `plugged_in` bool |
| *conflict* | 1 `copies` [text], 2 `delete_conflict` bool, 3 `path` text, 4 `versions` [*version*] |
| *contact* | 1 `category` text, 2 `connected` bool, 3 `identity` bytes, 4 `introductions` bool, 5 `met` *met*, 6 `name` text, 7 `nearby` bool, 8 `own` bool, 9 `picture` text, 10 `recovered` text, 11 `refused` bool, 12 `relayed` bool, 13 `suggested` text, 14 `trusted` bool, 15 `recovered_seen` uint, 16 `recovered_new_guardians` bool, 17 `recovered_delay` uint, 18 `unreadable` text |
| *contact reach* | 1 `named` [text], 2 `said_no` bool, 3 `shared` bool, 4 `waiting` bool |
| *contact's device* | 1 `addr` text, 2 `bytes_received` uint, 3 `bytes_sent` uint, 4 `carrier` text, 5 `heard_ms_ago` uint, 6 `kept_in_touch` bool, 7 `key` bytes, 8 `online` bool, 9 `open_for_s` uint, 10 `opened_by` text, 11 `packets_dropped` uint, 12 `packets_lost` uint, 13 `route` text, 14 `rtt_ms` uint, 15 `they_see_you_at` text, 16 `through` text, 17 `unreadable` *unreadable*, 18 `kept_alive_s` uint, 19 `path` *known path*, 20 `neighbour` bool |
| *conversation* | 1 `connected` bool, 2 `id` bytes, 3 `introductions` bool, 4 `last` *last message*, 5 `name` text, 6 `nearby` bool, 7 `own` bool, 8 `picture` text, 9 `reach` *contact reach*, 10 `relayed` bool, 11 `suggested` text, 12 `trusted` bool, 13 `unread` uint |
| *copies* | 1 `blobs` uint, 2 `count` uint, 3 `eligible` uint, 4 `holders` [*holder*], 5 `interval_ms` uint, 6 `now` uint, 7 `older_than_ms` uint |
| *data held* | 1 `bytes` uint, 2 `identity` bool, 3 `local` uint, 4 `local_bytes` uint, 5 `objects` uint, 6 `other` bool, 7 `spaces` uint, 8 `unsaved` uint, 9 `unsaved_bytes` uint |
| *deleted file* | 1 `by` text, 2 `folder` bool, 3 `id` bytes, 4 `mine` bool, 5 `name` text, 6 `size` uint, 7 `time` uint |
| *device* | 1 `addr` text, 2 `carrier` text, 3 `fetch` *fetch*, 4 `key` bytes, 5 `name` text, 6 `online` bool, 7 `power` text, 8 `this` bool, 9 `through` text, 10 `unreadable` *unreadable*, 11 `dials` uint, 12 `redial_s` uint |
| *encryption key* | 1 `entry` bytes, 2 `len` uint, 3 `x25519` bytes |
| *endpoint* | 1 `endpoint` text, 2 `local` bool, 3 `tried` bool, 4 `why_not` text |
| *entry* | 1 `accepted` bool, 2 `author` bytes, 3 `author_ok` bool, 4 `bytes` uint, 5 `entry` bytes, 6 `epoch` bytes, 7 `genesis` bool, 8 `open_key` bool, 9 `parents` [bytes], 10 `position` uint, 11 `sealed_id` bytes, 12 `signer` bytes, 13 `starts_epoch` bool, 14 `time` uint, 15 `unwitnessed` bool, 16 `valid` bool, 17 `weigh` *weight*, 18 `wraps` uint |
| *epoch* | 1 `entries` uint, 2 `held` bool, 3 `id` bytes, 4 `started_by` *started by* |
| *fetch* | 1 `latency_ms` uint, 2 `rate` uint, 3 `received` uint, 4 `replies` uint |
| *file* | 1 `added_by` text, 2 `category` bool, 3 `folder` bool, 4 `mine` bool, 5 `name` text, 6 `size` uint, 7 `time` uint, 8 `versions` uint, 9 `who` bytes, 10 `group` bytes |
| *frames* | 1 `in` uint, 2 `new` uint |
| *group* | 1 `admin` bool, 2 `did_not_stand` [bytes], 3 `did_not_stand_changes` [*group change*], 4 `ended` text, 5 `group` bytes, 6 `held_back` uint, 7 `introductions` bool, 8 `last` *last message*, 9 `members` uint, 10 `moved` *group change*, 11 `name` text, 12 `not_posted` uint, 13 `public` bool, 14 `reach` *group reach*, 15 `role` text, 16 `unread` uint, 17 `was` bytes, 18 `confirm` [bytes], 19 `to_confirm` [*group change*], 20 `for_call` bool, 21 `last_call` *call ended* |
| *group change* | 1 `at` uint, 2 `by` text, 3 `group` bytes, 4 `roles` [*role change*], 5 `seen` uint, 6 `taken_out` [text], 7 `device` text, 8 `to` bytes |
| *group reach* | 1 `added` [text], 2 `ask` bool, 3 `public` bool, 4 `said_no` bool, 5 `set` bool, 6 `shared` bool, 7 `waiting` bool, 8 `what` [text], 9 `who` [text], 10 `named` [text] (no longer used) |
| *group shown* | 1 `group` bytes, 2 `name` text, 3 `what` [text] |
| *guarded* | 1 `account_copy` bool, 2 `changes` [*guardian change*], 3 `delay` uint, 4 `delay_text` text, 5 `guardians` uint, 6 `helpers` uint, 7 `id` bytes, 8 `name` text, 9 `never` [text], 10 `persona` bytes, 11 `persona_at` text, 12 `recoveries` [*recovery*], 13 `threshold` uint, 14 `waiting` uint, 15 `warning` text |
| *guardian change* | 1 `caution` text, 2 `confirm_delay` uint, 3 `confirm_delay_text` text, 4 `confirm_from_ms` uint, 5 `confirmed` uint, 6 `confirmed_by_me` bool, 7 `delay` uint, 8 `delay_text` text, 9 `fingerprint` text, 10 `guardians` uint, 11 `id` bytes, 12 `in_effect` bool, 13 `names` [text], 14 `needed` uint, 15 `never` bool, 16 `objected` bool, 17 `threshold` uint, 18 `waits_until_ms` uint |
| *holder* | 1 `checking` bool, 2 `counted` bool, 3 `key` bytes, 4 `last_check` uint, 5 `last_fail` uint, 6 `last_pass` uint, 7 `missed` uint, 8 `name` text, 9 `online` bool, 10 `reason` text, 11 `state` text, 12 `this` bool |
| *host* | 1 `addresses` [text], 2 `key` text (no longer used), 3 `name` text, 4 `key` bytes |
| *hostable* | 1 `name` text, 2 `outside` bool, 3 `sees` text, 4 `services` [text] |
| *hosting* | 1 `accepted` bool, 2 `devices` [text], 3 `ended` bool, 4 `envelopes` uint, 5 `mine` bool, 6 `name` text, 7 `relay_bytes` uint, 8 `sees` text, 9 `waiting` uint, 10 `who` bytes, 11 `serving` [*hostable*], 12 `offered_at` uint, 13 `after` bytes, 14 `accepted_at` uint, 15 `ended_at` uint, 16 `ended_by` bytes, 17 `declined` bool |
| *identity* | 1 `bytes` uint, 2 `contested` bool, 3 `encryption_key` *encryption key*, 4 `encryption_keys_held` uint, 5 `entries` uint, 6 `frozen` bool, 7 `heads` [bytes], 8 `id` bytes, 9 `keys` [*key*], 10 `recovery_policies` uint, 11 `removed` [bytes] |
| *identity entry* | 1 `body` uint, 2 `bytes` uint, 3 `header` *value*, 4 `id` bytes, 5 `in_effect` bool, 6 `ops` [*op*], 7 `parents` [bytes], 8 `signatures` uint, 9 `signer` bytes, 10 `signer_power` text, 11 `valid` bool |
| *inspection* | 1 `on` bool, 2 `until` uint |
| *introduction* | 1 `from` text, 2 `group` text, 3 `id` bytes, 4 `kind` text, 5 `name` text, 6 `note` text |
| *invitation* | 1 `cancelled` bool, 2 `expired` bool, 3 `hosts_only` bool, 4 `id` bytes, 5 `made` uint, 6 `name` text, 7 `outstanding` bool, 8 `used` uint, 9 `uses` uint |
| *kept change* | 1 `at` uint, 2 `by` text, 3 `can_undo` bool, 4 `device` text, 5 `group` bytes, 6 `handed_to` text, 7 `name` text, 8 `roles` [*role change*], 9 `taken_out` [text], 10 `to` bytes, 11 `undo` text, 12 `undone` bytes |
| *key* | 1 `added_in` bytes, 2 `key` bytes, 3 `link_key` *link key*, 4 `name` text, 5 `power` text, 6 `recovery_key` uint, 7 `this_device` bool |
| *kind count* | 1 `bytes` uint, 2 `conflicts` uint, 3 `deleted` uint, 4 `kind` kind, 5 `nodes` uint |
| *known path* | 1 `addr` text, 2 `checking` bool, 3 `confirmed_s_ago` uint, 4 `misses` uint, 5 `next_check_s` uint, 6 `probes` uint, 7 `wait_s` uint |
| *last message* | 1 `from` text, 2 `mine` bool, 3 `text` text, 4 `time` uint |
| *link key* | 1 `len` uint, 2 `x25519` bytes |
| *lost device* | 1 `key` bytes, 2 `name` text, 3 `set_aside` uint |
| *member* | 1 `contact` bool, 2 `id` bytes, 3 `introduce` bool, 4 `left` bool, 5 `name` text, 6 `own` bool, 7 `picture` text, 8 `role` text, 9 `shown` text, 10 `suggested` text, 11 `taken_out` bool, 12 `you` bool, 13 `reach` text, 14 `reaches_you` bool, 15 `through` text |
| *message* | 1 `attachments` [*attachment*], 2 `edited` bool, 3 `from` text, 4 `id` bytes, 5 `mine` bool, 6 `picture` text, 7 `reactions` [*reaction*], 8 `read_by` uint, 9 `reply_to` bytes, 10 `state` text, 11 `text` text, 12 `time` uint |
| *met* | 1 `by` text, 2 `group` text, 3 `how` text, 4 `via` text |
| *nearby* | 1 `they_give_secret` bool, 2 `you_give_secret` bool |
| *network* | 1 `answered` bool, 2 `ask` bool, 3 `known` bool, 4 `mine` bool, 5 `name` text, 6 `router` text, 7 `routers` bool |
| *no longer needed* | 1 `at_ms` uint, 2 `id` bytes, 3 `name` text, 4 `text` text |
| *node* | 1 `bytes` uint, 2 `children` uint, 3 `created` uint, 4 `created_in` bytes, 5 `creator` bytes, 6 `delete_conflict` bool, 7 `deleted` bool, 8 `fields` [[uint]], 9 `id` bytes, 10 `kind` kind, 11 `name` text, 12 `parent` bytes, 13 `position` uint |
| *node field* | 1 `conflict` bool, 2 `k` uint, 3 `values` [*node value*] |
| *node history* | 1 `accepted` bool, 2 `author` bytes, 3 `bytes` uint, 4 `entry` bytes, 5 `index` uint, 6 `op` uint, 7 `time` uint, 8 `valid` bool |
| *node value* | 1 `entry` bytes, 2 `op` uint, 3 `v` *value* |
| *offer* | 1 `from` text, 2 `group` bytes, 3 `members` uint, 4 `name` text, 5 `public` bool, 6 `reach` *group reach*, 7 `for_call` bool, 8 `last_call` *call ended* |
| *old versions* | 1 `at` uint, 2 `bytes` uint, 3 `keep` text, 4 `only_here` *only here*, 5 `unchecked` bool |
| *only here* | 1 `bytes` uint, 2 `files` uint |
| *op* | 1 `bytes` uint, 2 `creates` bytes, 3 `index` uint, 4 `kind` kind, 5 `op` *value*, 6 `reach` bool |
| *other log* | 1 `bytes` uint, 2 `entries` uint, 3 `id` bytes, 4 `name` text |
| *pair again* | 1 `key` bytes, 2 `name` text |
| *pairing* | 1 `admin` text, 2 `code` text, 3 `error` text, 4 `state` text, 5 `power` text |
| *peer* | 1 `addr` text, 2 `device` text |
| *place* | 1 `kind` text, 2 `name` text, 3 `who` bytes, 4 `group` bytes |
| *policy* | 1 `history_shared` bool, 2 `public` bool, 3 `rotate_after` uint |
| *progress* | 1 `bytes_fetched` uint, 2 `bytes_pending` uint, 3 `bytes_wanted` uint, 4 `files_pending` uint, 5 `last_error` text, 6 `rate` uint |
| *reach node* | 1 `bytes` uint, 2 `fields` [*node field*], 3 `id` bytes, 4 `identity` bytes |
| *reach seen* | 1 `device` bytes, 2 `endpoints` [*endpoint*], 3 `host` bytes, 4 `session` bool, 5 `this_device` bool |
| *reaction* | 1 `count` uint, 2 `mine` bool, 3 `text` text |
| *recovery* | 1 `caution` text, 2 `confirm_from_ms` uint, 3 `confirmed` uint, 4 `confirmed_by_me` bool, 5 `endorsed` uint, 6 `endorsed_by_me` bool, 7 `fingerprint` text, 8 `id` bytes, 9 `in_effect` bool, 10 `keeps_keys` bool, 11 `objected` bool, 12 `pending` bool |
| *redial* | 1 `alone` bool, 2 `helps` bool, 3 `sparing` *sparing* |
| *rejoin* | 1 `group` bytes, 2 `members` uint, 3 `name` text |
| *relayed for* | 1 `a` text, 2 `a_id` bytes, 3 `b` text, 4 `b_id` bytes |
| *role change* | 1 `from` text, 2 `name` text, 3 `to` text |
| *root* | 1 `children` uint, 2 `id` bytes |
| *router* | 1 `error` text, 2 `everywhere` bool, 3 `external` text, 4 `named` [text], 5 `network` *network*, 6 `on` bool, 7 `protocol` text, 8 `seconds_left` uint, 9 `this_device` bool |
| *set aside* | 1 `entry` bytes, 2 `space` bytes, 3 `time_ms` uint |
| *shape* | 1 `here` bool, 2 `id` bytes, 3 `is` text, 4 `levels` uint, 5 `size` uint |
| *signature* | 1 `key` bytes, 2 `signature` uint (no longer used), 3 `signature` bytes |
| *space* | 1 `entries` uint, 2 `id` bytes, 3 `kind` text, 4 `set_aside` uint, 5 `valid` uint |
| *space held* | 1 `account` bool, 2 `bytes` uint, 3 `entries` uint, 4 `epochs` uint, 5 `files` bool, 6 `id` bytes, 7 `label` text, 8 `members` uint, 9 `my_role` uint, 10 `nodes` uint, 11 `opened` bool, 12 `pending` uint, 13 `profile` kind, 14 `sealed` uint, 15 `successor` bytes, 16 `valid` uint |
| *space member* | 1 `added_by` bytes, 2 `identity` bytes, 3 `left` bool, 4 `log_held` bool, 5 `name` text, 6 `reach_node` bytes, 7 `role` uint |
| *space usage* | 1 `full` bool, 2 `history_bytes` uint, 3 `history_days` uint, 4 `live_bytes` uint, 5 `log_bytes` uint, 6 `name` text, 7 `retention` text, 8 `space` bytes |
| *sparing* | 1 `next_s` uint, 2 `wait_s` uint |
| *started by* | 1 `author` bytes, 2 `entry` bytes, 3 `time` uint |
| *stats* | 1 `appended` uint, 2 `recomputed` uint |
| *step* | 1 `at` uint, 2 `ok` bool, 3 `text` text |
| *store* | 1 `bytes` uint, 2 `objects` uint |
| *stuck item* | 1 `dirty` text, 2 `kind` text, 3 `opens` uint, 4 `path` text, 5 `staged` bool |
| *succession* | 1 `id` text, 2 `space` text |
| *this device* | 1 `key` bytes, 2 `link_x25519` bytes, 3 `name` text |
| *tree item* | 1 `dirty` bool, 2 `ino` uint, 3 `kind` text, 4 `local` bool, 5 `node` bytes, 6 `path` text, 7 `size` uint |
| *unreadable* | 1 `reason` text, 2 `retry_in_s` uint, 3 `says` text, 4 `since` uint, 5 `theirs` bool, 6 `version` text |
| *unshown node* | 1 `name` text, 2 `node` bytes |
| *value* | 1 `cut` bool, 2 `fields` [*value field*], 3 `data` bytes, 4 `inner` *value*, 5 `items` [*value*], 6 `len` uint, 7 `n` uint, 8 `shape` *shape*, 9 `t` text, 10 `v` int or text, 11 `what` text, 12 `withheld` text |
| *value field* | 1 `k` uint, 2 `v` *value* |
| *version* | 1 `current` bool, 2 `device` text, 3 `here` bool, 4 `size` uint, 5 `time` uint, 6 `version` uint, 7 `by` text |
| *voice* | 1 `contact` bool, 2 `identity` bytes, 3 `name` text, 4 `picture` text, 5 `voice` bytes, 6 `you` bool, 7 `camera` bool |
| *weighed op* | 1 `bytes` uint, 2 `kind` kind, 3 `op` kind, 4 `reach` bool |
| *weight* | 1 `aead` uint, 2 `ciphertext` uint, 3 `fields` uint, 4 `header` uint, 5 `ops` [*weighed op*], 6 `sealed` uint, 7 `signature` uint, 8 `wraps` uint |

##### Events and frames

| Stream | 0 | Name | Fields |
|---|---|---|---|
| `watch` | 1 | changed | 1 `seq` uint |
| `call-media` | 1 | audio | 1 `audio` bytes, 3 `from` bytes |
| `call-media` | 2 | frame | 1 `frame` bytes, 2 `format` bytes, 3 `from` bytes, 4 `size` uint |
| `call-media` | 3 | viewport | 1 `width` uint, 2 `height` uint, 3 `from` bytes |
| `call-media` | 4 | level | 1 `level` uint, 3 `from` bytes |
| `call-media` | 5 | asked | 1 `small` bool, 2 `large` bool |
| `call-media` | 6 | key | 3 `from` bytes, 4 `size` uint |
| `call-media` | 7 | camera | 1 `camera` bool |

### The person grants spaces

An application asks the service for a space. The **service**, not the
application, draws the picker: "Board game wants to play with: Ana, Ben."
The person's choice in that picker is the grant. This is the **powerbox**
pattern from capability systems: there is no permission to request and no
dialog to click through, because choosing is granting.

From the person's choice the service either grants an existing space or
creates a new one, with the application's profile (the name of its
[document](profiles.md#applications-normative)) and the chosen people as members. Those people
receive an offer through their relationships with the person, as with any
space ([spaces.md](spaces.md#holding-a-space)), and their own service shows
it: "Ana invites you to play Board game."

What is granted is an [approval](#approvals): for every space of an
application family, on one device, recorded in the account, so the person
can see and revoke every approval in one place. Revoking one does not
change the space; it only stops that program from reading or writing it.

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
with the device's key, **as the person**. Friends' devices see "Ana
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
the platform names it, may see, or see and change, every space of one
application family ([profiles.md](profiles.md#applications-normative)):
those the person has now and those they come to have later. It never gives
more than the person's own role. It is an approval node of the account
([profiles.md](profiles.md#account), kind 18), so every device of the
person lists every approval, and any of them may revoke one by setting its
field 6. The device that holds an approval stops honouring it when it sees
that. Revoking changes nothing in a space.

A device knows a program by what its platform says of it: an Android
package and its signing certificate, a Flatpak application id, a macOS
bundle and team, a Windows package family. That name is local and is never
written into a space. On a plain Linux desktop nothing names a program, and
a service names it by the executable its connection's peer runs; there
every program runs as the person and can read the service's files, so an
approval records what the person chose and protects nothing, and the
service says so where it asks.

**Asking.** A program asks; the service asks the person, through the
person's window, which draws the question; the person's answer is the
approval. The program is told only what was chosen. Three things are asked
so:

- **A family**: "Calendar may see and change every calendar you have, and
  those shared with you later."
- **A new space**: "Calendar wants to start a calendar: Ana's calendar."
  Without an approval to change the family, the yes approves that too, and
  the question says so.
- **Sharing** one of the program's spaces: the person's contacts, with the
  application's default role for each and a way to change it. The service
  writes `add_member` for those chosen and offers the space to each through
  their relationship, as a [group](profiles.md#group) is offered. The
  program learns their handles afterwards, and never sees the contacts.

**Offers are the person's.** An offer of a space of an application arrives
in the person's window, and accepting it is the person's act there; no
program accepts anything. Once accepted, a space of a family a program is
approved for is that program's to see, and `watch` tells it.

**What the service enforces**, whatever a program asks: it reads and writes
only spaces of families the program is approved for, and only as the
approval and the person's role allow; it writes only the shared ops on
kinds of the program's documents, checked as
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

It is a second endpoint beside [the person's](#the-local-interface), in the
same encoding and framing: a channel that marks where each message ends,
one record of the base encoding per message, at most 256 KiB, one request
at a time on a connection, key 0 of a request its number from the tables
below, and key 0 of a reply 0 or an error's number, with why in key 1. A
reply's fields are numbered from 2, a request's arguments from 1, and a
record's fields from 1. Absent says nothing; an argument the service does
not know is ignored. On Linux it is a `SOCK_SEQPACKET` socket of its own;
for a sandboxed program it is passed into the sandbox, and the service
learns the program from its peer, and refuses a connection whose program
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
`write` takes in their place. The type is the program's documents', or,
for a kind they do not declare, that of the documents the space holds:
its application's root and the children added to it. A field that two
people set apart is given with both values, each with the handle of
whoever wrote it, for the program to show as two versions. A value whose
type no such document says, or that is not of its type, is withheld:
marked `withheld`, with nothing in its place, so that a program never
sees a member's identity or a file's keys; its node does not fit.

| Request | Answers |
|---|---|
| `hello` `name` `documents` | the program gives the application documents it implements, ancestors and translations included, and the name it gives itself, shown to the person as one line of at most 60 characters; answers `api`, each document's name as the service hashed it, how this device names the `program`, whether this platform `isolated` it, and what it is `approved` for. A malformed document, or a child without its parent, is refused. Every other request needs a `hello` on the connection first |
| `approve` `family` `change` | asks the person; answers what was approved, or nothing if they said no |
| `new-space` `application` `name` | a new space of a root application, owned by the person, with its document node in the genesis, and `name` as the person's name for it; asks the person first, unless the program may change the family |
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
| 3 | `approve` | 1 `family` bytes, 2 `change` bool | 2 `approved` *approval* |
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
| *approval* | 1 `family` bytes, 2 `change` bool |
| *space* | 1 `space` bytes, 2 `name` text, 3 `application` bytes, 4 `owner` bytes, 5 `change` bool |
| *member* | 1 `member` bytes, 2 `name` text, 3 `role` text, 4 `you` bool, 5 `left` bool |
| *node* | 1 `id` bytes, 2 `kind` kind, 3 `parent` bytes, 4 `name` text, 5 `fields` [*field*], 6 `fits` bool, 7 `deleted` bool, 8 `by` bytes, 9 `time` uint |
| *field* | 1 `key` uint, 2 `value` any, 3 `versions` [*version*], 4 `withheld` bool |
| *version* | 1 `value` any, 2 `by` bytes, 3 `withheld` bool |
| *op* | as the [shared ops](state.md#operations): 0 the op's number, 32 `create`, 33 `set`, 34 `move`, 35 `delete`, 36 `restore`, and its fields but `was` and `beside`, with members and files as handles |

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
