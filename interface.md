# The local interface

Status: draft. Normative for programs that talk to a node through it, and
for the nodes they talk to: any program that speaks it works with any node
that does ([D108](decisions.md#d108-the-local-interface-is-a-standard-of-its-own)).
It is local, between the Cardinal service on a device and the programs on
that device, and it is versioned by its `api` number. It is not part of the
frozen base ([requirements.md](requirements.md#what-cardinal-must-do), R21):
nothing in it is signed or stored, so it may change, with a version.
A person's window is such a program ([clients.md](clients.md)). Programs
that implement an application, and see only the spaces granted them, speak
[the application interface](spec/apps.md#the-application-interface)
instead.

A person's own client uses this interface to the service, over a channel
only that person can open.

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
[base encoding](spec/encoding.md), with nothing after it. A connection carries one
request at a time: the client sends a request, and the service answers it with
one reply before it reads the next. A connection may carry any number of
requests in turn.

**Requests.** A request's key 0 is its number, from the
[tables below](#requests), as a link service names its messages
([encoding.md](spec/encoding.md#kinds)). Its arguments are its other fields,
numbered for each request from 1. An argument that is not given is left out,
and one the service does not know is ignored
([encoding.md](spec/encoding.md#unknown-fields)).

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
in text. A device, admin or root key is given by its
[fingerprint](spec/crypto.md#fingerprints), as everywhere but `add_key`. A `ref` names a person, a group, a device, a message or a space in an
argument: text, a name or the start of an id in hex as a person types them, or
the bytes of an id as a client holds them. Bytes name that id and nothing
else: the id whole, or as much of it as a reply gives, never a name or the
start of an id, whatever anyone is called. A `kind` is a small uint or the 32
bytes that name a kind or a profile ([encoding.md](spec/encoding.md#kinds)). A
time is milliseconds since 1970 UTC. A duration says its unit in its name
(`seconds_left`, `interval_ms`), but for a guardian policy's `delay` and
`confirm_delay`, which are seconds as [identity.md](spec/identity.md) counts a
policy's delay, each with its `_text` in words.

**Numbers are only added.** A number given to a request, an argument, a
field, a record's field, an event, a frame or an error is never given to
anything else, and its type never changes. What is no longer used is no
longer sent, and its number stays taken. `hello` returns `api`, a number that
rises when the interface changes in a way a client must know of (5 is this
interface), and the service's version. A service that says 2 has nothing of
[groups made for a call](spec/profiles.md#a-group-made-for-a-call), nor of
ringing some of a group: it ignores their arguments, as it ignores any it
does not know, and so rings a whole group where a client meant some of it.
A client sends them only to a service that says 3 or more. A service that
says 3 has nothing of approvals for one space
([D105](decisions.md#d105-an-application-is-one-document-and-an-approval-is-for-one-space)):
it asks `family` where a program asks for spaces, lists no `spaces` and
ignores `app-answer`'s `space`. Nor has it anything of reaching a contact
again ([D109](decisions.md#d109-reaching-a-contact-again-is-an-invitation)),
of whom an invitation was meant for
([D110](decisions.md#d110-an-invitation-remembers-whom-it-was-meant-for)),
or of telling a device that runs older software
([D113](decisions.md#d113-rateless-reconciliation-with-push-is-the-one-way-to-reconcile)):
no `again`, no `meant_for`, no `old_software`, and no events but event 1.
A client sends `meant_for` only to a service that says 4 or more: one that
says 3 ignores it, and the name is lost without a word. A service that says
4 has nothing of the names a person gives others
([D143](decisions.md#d143-an-introduction-carries-claims-with-who-makes-them))
nor of listing everyone seen
([D148](decisions.md#d148-your-windows-list-everyone-you-know-applications-only-whom-you-pick)):
it ignores `contact`'s `public_name`, `introduce`'s `name` and `contacts`'
`seen`, so it answers ok having saved no public name, introduces with no
name of the person's, and lists contacts only. Nor has it `names`,
`locked-out` or `refresh` as this interface describes them, or events 4
and 5. A client sends those arguments only to a service that says 5 or
more. A service on this base
([D194](decisions.md#d194-a-fresh-start-and-the-base-strings-say-cardinal-2))
says 5 and nothing less, so a client of this base reads 5 alone and keeps
no reading of 2 to 4 ([D273](decisions.md#d273-the-interface-lists-what-windows-need-of-the-nodes-own)).

**Pages.** A request whose answer grows with what the person holds answers one
page of it, so that no reply is larger than a message: `status`, `devices`,
`contacts`, `conversations`, `messages`, `groups`, `group-members`, `contact-status`,
`invitations`, `introductions`, `names`, `files`, `app-questions`, `approvals`,
`app-offers`, `review`, `conflicts`, `history`, `deleted` and `space-usage`, and those of an implementation's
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
carries only events until the client closes it. Event 1, `{0: 1, 1: seq}`,
says something changed, with `seq`, the count of changes, sent at once and
again whenever something changed, and it carries nothing else. The client asks
for what it shows, so an event 1 it misses, or two that arrive as one, lose
nothing. Four events tell what a window shows as it happens. One that no
window was watching for is kept on this device, as many as the software chooses, the oldest dropped first ([D180](decisions.md#d180-nine-calls-and-interface-readings)), until a window watches with `window`, and
is sent it after the reply; then it is forgotten, as it is when the service
stops. Event 2, `reached`, says
an invitation put the person back in touch with a contact they already had
([contact.md](spec/contact.md#reaching-a-contact-again)), with the contact's
`identity`, the `name` the person sees them by, whether that name is the
person's `own`, and the name they give themselves, `suggested`: "Reached Ana
again." Event 3, `new contact`, says an invitation made someone a contact on
this device, with their `identity`, the `name` they are shown by, whether it
is the person's `own`, the name they `suggested` for themselves, and on the
inviter's device whom it was `meant_for`. The name it was meant for is one
the person gave, so it is recorded as their petname; with none, and no
`name` given to `accept`, neither side records a petname, and the contact is
shown by the name they give themselves, `own` false
([contact.md](spec/contact.md#accepting), step 6). Where the name meant for
and the one they give themselves differ a window shows both, and offers to
drop the petname, which `contact` with an empty `name` does: "You meant this
for Bob. They call themselves Thunder." `conversations` lists the contact
either way. Event 4, `renamed`, says a contact was renamed where no reply
could carry a [same-name warning](#same-names), as when their folder in the
one folder is renamed: their `identity` and the new `name`. Each of those
three carries `same_name` where the name matches another. Event 5,
`invitation refused`, says that someone this device knows to be
[contested or frozen](spec/identity.md#contested-identities) used one of the
person's invitations, and nothing was made or sent back to them
([D146](decisions.md#d146-an-ambiguous-identity-is-a-non-member-from-its-cut)):
the start of their `identity`, and `text`, what the person is told, in words
a window shows as they are, naming them by the name they give themselves.
Event 6, `space key refused`, says that a space key listed in someone's
identity log was refused by the suite it was listed for
([identity.md](spec/identity.md#space-keys)): the start of their
`identity`, the `name` this person knows them by, the fingerprint of the
`device` key it was listed for, and the `suite`. A window MUST tell its
person ([Space suites](#space-suites)). A service tells it once for each
listing while it runs, and may tell it again after a restart. Event 7, `moved at once`, says
that this person and a contact both moved their relationship at once, in
ways that do not fit together, so neither move was taken
([contact.md](spec/contact.md#moving-a-relationship)): the start of their
`identity` and the `name` this person knows them by. A window MUST tell its
person that nothing changed and either may move it again
([D219](decisions.md#d219-crossing-moves-are-told-by-watch-event-7)). A window watches with
`window` (1): while one does, Cardinal is open.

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
([basics/video.md](basics/video.md#viewports)). The service tells those on
the call, says it again every five seconds, and forgets it when the window's
connection goes. In a group a window's pictures and those it is given
have `size` too, key 4, 1 small or 2 large; it says the level it wants of each
sender, `{0: 4, 1: level, 3: from}`, 0 none, 1 small, 2 large; it is told
which sizes are asked of it, `{0: 5, 1: small, 2: large}`; and `{0: 6}` asks
for a key picture, with `from` and `size` from the window, with `size` to it
([basics/video.md](basics/video.md#groups)). A window also says whether
its person's camera is on, `{0: 7, 1: camera}`, a boolean, when it opens and
whenever that changes; the service tells those on the call, and takes the
camera to be off when the window's connection goes. Whose cameras are on,
`call` says ([basics/video.md](basics/video.md#cameras)).

**Seeing the traffic.** Every message being one record, a tool shows the
traffic in the [text rendering](spec/encoding.md#text-rendering) with the names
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

## Requests

What each request does. Its number, its arguments' and its reply's are in the
tables that follow.

| Request | Answers |
|---|---|
| `setup-begin` | makes an identity, and gives its 24 words and which two to ask for back; nothing is saved |
| `setup-finish` `name` `answers` | saves it, if the two words match, with `name` as the name the person suggests for themselves; the device is named after its machine, or `device` where the window knows a better name, as on a phone |
| `me`, `me` `name` | the name the person suggests for themselves ([self node](spec/profiles.md#account)), or sets it |
| `pair-show`, `pair-status`, `pair-type` | adds this device to a person's others, or another to theirs; either side may give `device`, the name of the device being added, as `setup-finish` does, and the new device is the one that knows its own name; `pair-show`'s `addrs` are where its pairing socket listens, one of which `pair-type` is given in `at` where the other device does no local discovery and Bluetooth does not find it; the typing side's `admin` is the power the new device joins at, which the new device's `pair-status` says in `power` (`device` or `admin`) for its person to see. `pair-stop` ends the code on show, as a person who leaves the page means: the service stops listening and advertising for it and `pair-status` says `idle`; after a pairing `failed` it clears the failure, and `pair-status` says `idle` ([D317](decisions.md#d317-stop-clears-a-failed-pairing)); where neither a code nor a failure is on show it does nothing, and where pairing has gone on to `joining` it is refused, saying the device is being added. `pair-show` while a code is on show ends that one first, so a device shows one code at a time. While a code is on show, `pair-status` and `status`'s `pairing` give its `addrs` too, so a window opened again lists them. A service that does not know `pair-stop` answers unknown request, and a window leaves the page all the same: that code ends by itself ([D315](decisions.md#d315-a-code-on-show-can-be-stopped)). `pair-status` says where pairing stands, its `state`: `idle`, `showing`, `joining`, `joined` or `failed`; `status` gives pairing under way as `pairing`, `showing`, `joining` or `failed`. `pair-again`, on a device whose key the person's log removed (`status` says `removed`), or on the person's word where it has not heard so, pairs it again as a new device, keeping what it holds ([contact.md](spec/contact.md#pairing), "Pairing a device again"): the service drops its keys and its identity and starts again with none, and the window then shows a code as `pair-show` does ([D273](decisions.md#d273-the-interface-lists-what-windows-need-of-the-nodes-own)) |
| `status`, `devices` | this device, the person's devices, sync, copies, its `conditions`, how many group calls it carries for others without its person (`carrying_calls`), how many changes in the person's folder could not be saved because the entry that carried them was not accepted (`not_saved`): they stay on this device, what its router gave (`router`: the `external` address and `protocol`, or the `error` why none, in plain words: a router that lets no application open a port, or a port forwarded to another of the person's devices, by its name), `hosts`, how many restore points are on the recovery sheet, and `always_on`, the names of the person's devices that keep their mail and are reached from outside, an explicit host or one that [names itself](spec/hosts.md#a-device-that-can-be-reached-names-itself): always on here means reachable, not that the device [helps others](spec/hosts.md#devices-that-help) now, which `conditions` says of this device, nor that it starts before anyone signs in, which `secrets` says. A device seen running software from before [D113](decisions.md#d113-rateless-reconciliation-with-push-is-the-one-way-to-reconcile)'s reconciliation says `old_software`, from when it is seen until it is seen running newer software, across restarts of this one: it reconciles nothing with this device until it is updated. A device being added that resets this device's exchanges before sending anything is seen so. While the person's own identity is [contested or frozen](spec/identity.md#contested-identities), `writes_wait` says in words that what they write and offer waits, on every device, theirs too ([D146](decisions.md#d146-an-ambiguous-identity-is-a-non-member-from-its-cut)); a window shows it as it is. Each of the `spaces` held says its `kind` (`account`, `journal`, `files`, `other`, or `arriving`, one not opened yet); where this device is [locked out](spec/spaces.md#a-member-who-cannot-open-an-epoch) of it, the epoch, `locked_out`, and since when, `locked_out_since`, by this device's clock from when it first found itself so, which a window MUST tell its person; `held`, how many entries it holds and does not apply, their author being contested or frozen and past their cut ([spaces.md](spec/spaces.md#authors)); and in a space this person owns, `succeed_without`, the frozen members by what the person calls them, whom the window tells the person to succeed the space without ([spaces.md](spec/spaces.md#a-member-who-can-no-longer-be-trusted)). A space that says either has `name`, what this person calls it. `reviews_waiting` is how many spaces held here hold work of a removed key that the person has not [reviewed](spec/spaces.md#after-a-loss-the-person-reviews-each-space), after a recovery or a lost device's removal alike: a space not here yet is counted when it arrives, if it holds such work ([D255](decisions.md#d255-reviews-waiting-counts-only-spaces-held-here)); its change is a change to `watch`, and a window MUST show it until it is none, leading to `review` ([D243](decisions.md#d243-a-window-shows-how-many-reviews-wait)). `locked_out_notices` is how many notices `locked-out` would list (a member may have more than one), so that a window asks it only when there are some; its change is a change to `watch` ([D276](decisions.md#d276-which-untrusted-and-a-count-of-locked-out-notices)). `secrets` says how this device keeps its [secrets at rest](spec/crypto.md#secrets-at-rest) ([D147](decisions.md#d147-secrets-are-kept-under-a-key-the-platform-protects)): `key_in`, what keeps the key they are kept under; or, kept as files only it can read, `why`, one of `chosen`, `starts at boot` (a device set to start before anyone signs in, until it has a key its platform opens without a person) or `missing`, with `why_words` saying what was missing in words ([D180](decisions.md#d180-nine-calls-and-interface-readings)) and `disk`, whether the disk they are on appears to be `encrypted`, `not encrypted` or `unknown`, which a window tells its person |
| `device-rename` `device` `name` | renames one of the person's devices, given by name or the start of its key: one line, not empty, and no other of their devices' name, ignoring case, since a device is also found by its name. It sets the name in every [device node](spec/profiles.md#account) for that key. How this person is named to others does not change |
| `contacts`, and `all`, `seen` | the person's contacts ([contact.md](spec/contact.md#who-a-person-knows)), each with `identity`, the start of theirs; `name`, what this person calls them, with `own`, whether that is their petname, `suggested`, the name they give themselves, and `public_name`, what this person calls them to others ([D143](decisions.md#d143-an-introduction-carries-claims-with-who-makes-them)); `picture`, a file on this device, where there is one and it is here; `category`, where they are listed; whether they are `trusted`, take `introductions` and are `refused`; `met`, how they met (`how`: `their invitation`, `your invitation` or `introduced`, with `via`, and for an introduction `by` whom and the `group` it came through); whether a session with one of their devices is open now (`connected`), through a relay (`relayed`), or on the local network (`nearby`); `unreadable`, what is said where this software cannot check their identity or read what one of their devices sent; `recovered`, what is said where their log has a [recovery](spec/identity.md#what-a-recovery-does) in effect, with `recovered_seen`, when this device first saw the policy it was decided under, `recovered_new_guardians`, whether it first saw that policy with the recovery, and `recovered_delay`, the guardians' delay in seconds; `same_name` ([below](#same-names)); and of one this device knows to be contested or frozen, `untrusted`, as `conversations` says it, and which (`contested`, `frozen`). Someone refused is left out unless `all` is true. With `seen` true, everyone else the person has seen ([profiles.md](spec/profiles.md#people-seen)) follows the contacts ([D148](decisions.md#d148-your-windows-list-everyone-you-know-applications-only-whom-you-pick)): whoever gave themselves a name it saw, the members of the groups it holds, and those the introductions it holds name; never this person, and never someone a contact record names, refused or not. Each is marked `not_contact`, with where this device saw them: `seen_in`, the groups held here they are in, each a *seen in* with the group's name for them, as `names` gives them; `introduced`, each introduction of them held here, each a *met* as a contact's says one (`how` `introduced`, `by` whom, the `group` it came through), never a request, which names whom it asks for and introduces no one; and `heard`, each name they gave themselves that this device saw, each a *past name* as `names` gives them in `past_names`, with how it came (`hello`, in the hello of an invitation's session, or `invitation`). Members of other kinds of spaces held here, an application's or a shared folder's, are not counted as seen. Each of the three is left out where it has nothing. They are shown by a name others give them or they give themselves, never as `own`: the first group's name for them, else the last name they gave themselves, else one passed on or claimed, else "Someone"; and come in one order on every page, by that name, then by identity ([D180](decisions.md#d180-nine-calls-and-interface-readings)). A window marks the person's own contacts wherever people are listed, by more than colour alone ([contact.md](spec/contact.md#who-a-person-knows)). `met_device_removed` is true where the device this person met the contact through was removed from the contact's identity, as a log from anyone else showed; the window says, for one, "Ana's devices say the one you met was removed. Meet Ana again to talk." It is cleared when the two reach each other again by a new invitation, and its change is a change to `watch` ([D199](decisions.md#d199-two-interface-outlets-a-removed-device-met-and-recovery-words-written)). After a recovery by guardians, `unreached` is true of each contact until a session with one of their devices opens on this device, and, only while it is, `added_by` names the person's device that recorded them ([D261](decisions.md#d261-added_by-only-while-unreached)); a window lists those unreached with an invitation, a request to a contact already reached to introduce them, and a refusal beside each ([hosts.md](spec/hosts.md#restore), [D242](decisions.md#d242-after-a-recovery-software-lists-every-contact-to-reach-again)). `old_devices` is true of someone seen only in the journal the person's old devices kept, not yet reviewed; a window shows them marked as noted by those devices, never hidden ([profiles.md](spec/profiles.md#journal), [D273](decisions.md#d273-the-interface-lists-what-windows-need-of-the-nodes-own)) |
| `conversations` | each contact, most recent first: the last message, and how many are unread; and of a contact this device knows to be [contested or frozen](spec/identity.md#contested-identities), `untrusted`, what is said of it, in words a window shows as they are, and which (`contested`, `frozen`), as `contacts` says them ([D276](decisions.md#d276-which-untrusted-and-a-count-of-locked-out-notices)). |
| `messages` `who` | a conversation, a [page](#the-local-interface) at a time back from the newest, oldest first in each: each message with what it answers, whether it was edited, its reactions, and the name, type and size of each file with it. A message whose key was removed and that its author has not reviewed says `unconfirmed`; one their review left out says `not_theirs`; a window shows each marked, as [spaces.md](spec/spaces.md#authors) says, never hides it ([D212](decisions.md#d212-after-a-loss-the-person-reviews-each-space)). Its `parts` list the spaces the conversation spans, oldest first: one for a relationship that never [moved](spec/contact.md#moving-a-relationship); for each, its `space`, its `suite`, the id of its `first` message, and, for an old part, its `cut`, when this device took the move or first saw it, after which nothing arriving there is shown. A window shows where one part ends and the next begins, and what changed ([D225](decisions.md#d225-a-conversation-says-its-parts)). A message that carries a move's `invitation` and no text is not listed: the parts show the move ([D231](decisions.md#d231-a-move-message-is-not-listed)) |
| `say` `who` `text`, and `reply_to`, `attach` | writes a message, in reply to another if given, with the files at the paths in `attach` |
| `save-attachment` `who` `id` `index` `to` | saves a file that came with a message at the path `to`, fetching what is not here |
| `edit-message` `who` `id` `text`, `delete-message` `who` `id` | changes or takes back a message of this person's own |
| `react` `who` `id` `text` | sets this person's reaction to a message, or takes it away with empty text |
| `mark-read` `who` | moves this person's [read marker](spec/profiles.md#relationship) to the last message from `who` |
| `groups` | the [groups](spec/profiles.md#group) this person is in, most recent first, as `conversations` gives contacts, with how many are in each, not counting who has left; and those offered to them, and by whom. Each has `reach`: whether this person's hosts are `shared` there, whether the person must be asked first (`ask`), and then `who` would learn `what`; whether a yes of theirs is `waiting` on this device for a host it cannot reach; and `added`, the members who are not their contacts, came while their hosts were named there, and of whom this device has not yet told the person ([hosts.md](spec/hosts.md#telling-others-where-to-reach-you)). Each group, and each one offered, says whether it was made for a call (`for_call`, [profiles.md](spec/profiles.md#a-group-made-for-a-call)), and gives `last_call`: the last call in it that ended on this device, as `call` gives `ended`, with when it ended (`at`, by this device's clock). It is a call this person made, was rung for or was on, never one the device only carried. The device keeps that for itself, for each group it holds or is offered, across restarts; nothing in the group records a call, so another of the person's devices may say otherwise. The note follows a group to the group that succeeds it, and a call under way when its group was succeeded is noted for the successor when it ends; `group` in `last_call` is the id of the group or the offer it is given with, though the call was in a group that one succeeds. An offer of a group that has since been succeeded is of the group that succeeds it, where this device follows it ([profiles.md](spec/profiles.md#group)): its `group` is then the successor's, and joining or declining it is joining or declining that. Each group says how many entries of the person's own work, written on this device, a successor did not carry ([spaces.md](spec/spaces.md#what-the-successor-does-not-carry)): `held_back`, which `group-post-again` sends again, or `not_posted`, where the person's role there no longer lets them write. A successor that is a fresh start counts none. Nothing is sent again on its own. Each group gives `not_added` and `not_added_ids`, whom this person added after the cut of the succession that moved it, whom the successor does not hold, for them to add again or not, until they are added again or the person puts the note aside with `group-not-added-seen` `group`, on this device as `group-refused-seen` is, which puts aside those the note names then; one left out later is given again ([D309](decisions.md#d309-readings-from-node-round-1217i)) ([D305](decisions.md#d305-four-things-a-window-needs-to-show-well); [spaces.md](spec/spaces.md#what-the-successor-does-not-carry), [D295](decisions.md#d295-fields-for-two-things-the-spec-already-shows)). Each group gives its members this device knows to be [frozen](spec/spaces.md#a-member-who-can-no-longer-be-trusted), who have not left (`frozen`), each a *frozen member* with whom they added, to be checked, and whether they `owner` it: where this person owns the group, a window offers to take each out (`group-remove`), and where the frozen member owns it, says that nobody can, and that any member can start again ([spaces.md](spec/spaces.md#uses)). `refused` counts the people this person refuses who are in it, naming none ([contact.md](spec/contact.md#who-a-person-knows)), and `refused_added` is when one was last added there, by this device's clock, until `group-refused-seen` clears it, which a window MUST tell its person ([D179](decisions.md#d179-four-recovery-and-group-readings)). `moved_by_frozen` says it was moved here by an owner this device has since learned is frozen: the device had followed, and stays ([spaces.md](spec/spaces.md#following)). `carried_by` says who wrote it, where this device opened it on a state it could not check against the group it succeeds; what that state carried, its messages and files say `carried`, and they are its writer's word ([spaces.md](spec/spaces.md#what-comes-across)). An offer that succeeds a group the person is in, handed on with another owner or none, or moved by an owner known to be frozen, says so in `handed_on`, in words a window shows as they are, and names the group it takes the place of in `was`: joining it is following, and declining it leaves the old group closed. `did_not_stand` lists the successions this person made of the group that did not stand, a lost device's that fell among them ([D252](decisions.md#d252-a-lost-devices-unkept-successions-fall)), each in `did_not_stand_changes` with what it did (`taken_out`, `roles`), `by`, the `device` that made it, and `lost`, whether that device was removed as lost or by a recovery, read from what was kept: the change's entry is work of a removed key the person's devices did not keep; so that a window says "your lost phone" without looking for it ([D282](decisions.md#d282-declining-an-offered-space-naming-it-in-a-share-a-lost-mark-and-the-review-requests-described)); a window says "Your lost phone removed Cy from Garden club. That was undone." ([D260](decisions.md#d260-a-group-says-which-of-its-successions-did-not-stand)) |
| `group-create` `name` `people`, and `for_call`, `reach` | makes a group this person owns, asking, where they have a host, whether to name it there, in `reach`, left out a no ([D182](decisions.md#d182-asking-about-hosts-in-the-interface-and-seven-readings)); with contacts, each offered it in the relationship space with them, by the public name saved for them, or else the name they give themselves, never the petname; the reply's `same_name` warns where a name the group gives one matches another. With `for_call` true it is one [made for a call](spec/profiles.md#a-group-made-for-a-call): its genesis creates the conversation node with field 3 true. Every group shares its history with those added later ([spaces.md](spec/spaces.md#distribution)); `history`, which once chose, is no longer used, and a service ignores it |
| `basic-nodes` `space` `kind`, `basic-set` `space` `kind`, and `node`, `parent`, `fields`, `basic-delete` `space` `node` | a [Basic](basics/README.md)'s nodes in a relationship or a group, for the person's own windows, never a program ([apps.md](spec/apps.md#the-limit)): the nodes of the kind named by hash `kind` in `space`, each with who wrote it (`author`, the start of their identity; `mine` for this person) and its `fields`, each value in its encoding; a node set, made where `node` is left out, under `parent` where given, or, with `text` (and `reply_to`), under a message this person writes now with that text, in the same entry, which the reply names in `message`, author-owned (field 15 = 1) and checked as any node of a kind named by hash in that space ([profiles.md](spec/profiles.md#applications-normative)); and one deleted. `basic-nodes` gives the nodes in pages, by `after` and `limit` as `contacts` does, in order of node id; a field two devices set at once gives each value, each a *basic field* of its own with the same `key` ([D311](decisions.md#d311-rulings-of-2026-12-18)). Refused for a `kind` that is not 32 bytes (the base's own kinds are numbers), a field 15 or a key a node may not have, a value that is not one canonical record, `parent` with `node`, for `text` with `node` or `parent`, an empty `text`, `reply_to` without `text` or naming no message in that space, a space of another profile, a node not this person's, or a reader. The service understands none of it ([D297](decisions.md#d297-windows-read-and-write-a-basics-nodes-in-conversations)) |
| `group-start-fresh` `group` | the owner starts the group fresh: a successor with every member who has not left, at their role, holding what is current and nothing deleted, marked a fresh start ([spaces.md](spec/spaces.md#the-successor), [D294](decisions.md#d294-a-fresh-start-leaves-deleted-things-behind)); members' devices follow it, and the *group change* that tells them of it says `fresh` ([D305](decisions.md#d305-four-things-a-window-needs-to-show-well)); whoever is added afterwards sees only what was current. Members known frozen stay, for the owner to remove if they want; whoever had left is not in it, and is added back by someone who looks after the group ([D311](decisions.md#d311-rulings-of-2026-12-18)). It answers the successor as `group`. Refused, with nothing written, where this person does not own the group, or it has ended |
| `group-hand-on` `group` `who`, and `ask`; `group-take-on` `group` `yes` | the owner asks a member to take the group on; the member's answer. On a yes the member's device makes the successor, which they own, and the owner's device writes the succession naming it; the others are offered it, as `groups` gives a space handed on (`handed_on`). `ask`, true where left out; false withdraws it. Refused, with nothing written: `group-hand-on` but by the owner, for themself, for someone not in the group or who has left, or for a member this device knows to be frozen; `group-take-on` where no ask to this person stands. `groups` gives the member asked `take_on`, the owner's name, until they answer, and gives the owner `asked_take_on` and `asked_take_on_ids`, whom they asked and have not heard back from ([spaces.md](spec/spaces.md#following), [D293](decisions.md#d293-an-owner-hands-a-group-on-to-a-member-who-agrees)) |
| `group-join` `group`, and `reach`; `group-decline` `group`; `group-leave` `group`, and `admins` and `anyway` | joins a group offered to this person, says no to it, or leaves one. Where the person has a host to name, `reach` is their answer for the group and whoever joins it later ([hosts.md](spec/hosts.md#telling-others-where-to-reach-you)); left out, it is a no, written as theirs ([D182](decisions.md#d182-asking-about-hosts-in-the-interface-and-seven-readings)). Leaving asks first ([profiles.md](spec/profiles.md#group)): an owner leaving others with no admin among them is refused with "Who looks after" and the group's name, writing nothing, until `admins` names members to make admins, which the entry that leaves does, and the reply gives their names in `admins`; and where this device has been passing messages between two members who name no host there, it is refused with that warning until `anyway`. `group-decline` of a group whose call is ringing ends the ringing: on this device as `declined`, and on the person's other devices as `declined_elsewhere`, as the decline reaches each. A call ringing in a group only offered also stops when anything else that let it ring no longer holds ([calls.md](spec/calls.md#someone-only-offered-the-group)), and then ends as `missed` |
| `group-leaving` `group` | what leaving would leave behind, for a window to ask about first: `admins`, the others who look after it; `choose_admin`, whether the person must choose someone to; and `relayed_for`, each pair of members this device passed messages between within thirty days, neither of whom names a host there, by name (`a`, `b`) and id (`a_id`, `b_id`). A leaver cannot know whether those two are contacts: this is only what the device did |
| `group-move` `group` `suite` | the owner moves a group to a stronger [suite](#space-suites) ([spaces.md](spec/spaces.md#moving-to-a-stronger-suite)); refused, with nothing written, where this person does not own it, where the suite does not replace the group's, or where this software lacks it. It answers the `group` it moved to, and `was`, the group it left. A window MUST NOT send it without its person's word |
| `group-rejoin` `group` | adds this person back to a group they own or were an admin of and left, which this device still holds ([profiles.md](spec/profiles.md#group), "Coming back"); `groups` lists such groups in `rejoin`. It answers as `group-create` does; where the person has a host, `shared` and `waiting` say how the group stands for their hosts, since nothing is asked: a yes given before leaving stands ([D280](decisions.md#d280-a-yes-to-sharing-stands-after-a-rejoin-and-the-question-says-what-sharing-is-for), [D278](decisions.md#d278-readings-from-node-round-1217a)) |
| `group-post-again` `group` | sends again what `groups` counts as the group's `held_back`: each entry as a new one, written now in the group that stands, like any other the person writes there ([spaces.md](spec/spaces.md#what-the-successor-does-not-carry)). It never sends another member's work. It answers how many entries it wrote (`posted`). A window MUST NOT send it without its person's word |
| `group-reach` `group` `share` | shares this person's hosts with the members of a group, or of any space of an application the person has joined, or stops: the answer changed in that space's settings ([D182](decisions.md#d182-asking-about-hosts-in-the-interface-and-seven-readings)). Either way the person has been told of everyone in `added`, which is then empty on this device. With no host there is nothing to share, and it says so: nothing is kept for later. With a host that cannot be reached now, the yes is kept on this device until it can. Both, and `group-join`, answer with whether the hosts are `shared` now and whether that is `waiting` for the host |
| `group-add` `group` `people`, and `shown`; `group-remove` `group` `who`; `group-role` `group` `who` `role` | an admin adds contacts, with the name the others see for one, or else the public name saved for each, or the name they give themselves, never the petname, and the reply's `same_name` warns as `group-create`'s does; the owner takes someone out, by [succeeding](spec/spaces.md#succession) the group without them, which the others' devices follow; and a member is given a role, `admin`, `member` or `reader`, as `group-members` says them. A higher role than they have is given by the owner or an admin, with `add_member`, as an addition is; a lower one by the owner alone, by succeeding the group with one that names them with it, which the others' devices follow. `owner` is not a role to give, and nobody changes their own. `group-role` is refused, with nothing written, for a member who has left: a role is given with `add_member`, which would add them back. Someone who left comes back by `group-add`, or by their own `group-rejoin`. `group-role` answers `group`, the group as it is now, and where it was succeeded, `was`, the one it left |
| `group-confirm-move` `group` `moves`, and `to` | the person's OK to how another of their devices moved a group. While a [succession](spec/spaces.md#a-succession-by-a-device-that-is-later-removed) on the way to a group was made by another device of the person's, and nothing of theirs keeps it yet, `groups` gives that group's `moved`, who moved it and, in `device`, which of their devices, and lists in `confirm` the earlier groups each such succession left, nearest first, and in `to_confirm` each such move as a *group change*: `group` the earlier group it left, `to` the group it moved to, `by`, `device`, `at`, `seen`, and what it changed, `taken_out` and `roles`. `moves` names the moves the person was shown, by the earlier groups they left, and is needed; `to`, beside it, names the group each moved to, as `to_confirm` gives it, and a move is kept only where both are the move on the way to `group`. Without `to` a move is named by the group it left alone, which is refused, with nothing written, where the person's devices moved that group to more than one place. This writes the `keep` for each `succeed` among them that still awaits the person's word and for the genesis it names, so that the move stands whatever becomes of that device, and no other: a move that arrived after the person looked is not kept by an OK they gave before it. Once nothing is left to confirm it clears `moved` as `group-moved-seen` does. It answers how many entries it wrote (`kept`). A window MUST NOT send it without its person's word |
| `group-members` `group` | who is in a group, by what this person calls them, each one's `role` (`owner`, `admin`, `member`, who is a writer, or `reader`), and whether they have left; those taken out when it moved are listed after, with `role` `taken out`. Each member but the person has `suggested`, the last name they gave themselves that this device saw, contact or not ([D283](decisions.md#d283-people-are-named-by-id-wherever-a-window-acts-on-them)). The person comes first, then the others by the name shown, then by identity ([D271](decisions.md#d271-readings-from-node-round-1216e)). Each has `same_name` where what this person calls them, or the group's name for them, matches another; `untrusted`, as `conversations` says it, and which (`contested`, `frozen`, [D276](decisions.md#d276-which-untrusted-and-a-count-of-locked-out-notices)); and of a contact, the `public_name` this person introduces them as, which a window leads with in a group ([clients.md](clients.md)). For each other member who has joined and not left, `reach`, how what this person writes gets to them: `contact`, `host`, `through` another member, named in `through`, or `none`; and `reaches_you`, whether anything could carry what they write here. With `none`, or `reaches_you` false, the conversation says nothing connects them ([profiles.md](spec/profiles.md#group)) |
| `group-set` `group`, and `name`, `introductions`, `for_call`, `introduce_unasked`; `group-member` `group` `who`, and `shown`, `introduce` | an admin renames a group, says whether it introduces its members, or keeps a group [made for a call](spec/profiles.md#a-group-made-for-a-call) as an ordinary one ("Keep this group"): `for_call` false sets the conversation node's field 3 false, which nothing in that group undoes, and where the group is not one made for a call it writes nothing. `for_call` true is refused, with nothing written: only a genesis makes a group one made for a call, so that is `group-create`'s to say. Or it changes what one member is shown as and whether they are introduced |
| `locked-out`, and `space` | where this device, or another member, cannot open an epoch of a space ([D144](decisions.md#d144-a-member-locked-out-of-an-epoch-says-so-and-a-person-answers), [spaces.md](spec/spaces.md#a-member-who-cannot-open-an-epoch)), in every space held or the one named: `you`, each space this device is locked out of, with the newest `epoch` it holds entries of and cannot open, what this person calls the space (`name`), and `since` when, by this device's clock, which a window MUST tell its person; and `notices`, each member whose reach node says they cannot open an epoch, the owner's spaces first: who (`identity`, `name`), the `space` and what this person calls it (`space_name`), the `epoch`, whether it is still the `current` one here, when they `said_at` it, who started it and when (`started_by`, `started_by_name`, `started_at`), whether this person `owner`s the space, whether this device knows them to be `contested` or `frozen`, whom a new epoch would leave out as well, and whether this person may answer it (`may_rotate`), or `why_not`. A window shows every notice, to readers too, and offers the yes only where `may_rotate` is true |
| `refresh` `space` | the person's yes to the notices of a space, or a new key for a reason of their own at any other time: an ordinary `rotate`, wrapped for every member who has not left and whom this device does not know to be frozen or contested, nor added by a frozen member after this device learned of the freeze ([spaces.md](spec/spaces.md#a-member-who-can-no-longer-be-trusted)), refused only where the person may not write one. Where this device is itself locked out of the space, it is the person's choice to start an epoch on the entries it can open ([D145](decisions.md#d145-an-epoch-is-a-suggestion-a-succession-is-a-lock)). It answers the new `epoch`, the `space`, and `left_out`, the members it leaves out, frozen, contested, or added by a frozen member, by what this person calls them. Nothing sends it without the person's yes |
| `contact` `who` `setting`, `who` `name`, `who` `public_name`, `who` `picture`, or `who` `category` | how this person regards someone, what they call them, what they call them to others, the picture they see for them, or where they are listed. An empty `name` clears the petname, and the reply then gives the name they are shown by, with `own` false. A `name` that matches another of this person's own petnames, as [same names](#same-names) match, is refused, with nothing written; any other match is allowed, and the reply's `same_name` warns of it. `public_name` is the name this person gives them to others, which their introductions carry and a group they are added to is offered ([D143](decisions.md#d143-an-introduction-carries-claims-with-who-makes-them)): one line, trimmed, never the petname, and empty clears it; the reply gives it, left out where it was cleared; `picture` is a file in the one folder or a path on this device's disk, copied into the account, and empty clears it. Contacts are listed with `name`, whether it is `own`, `suggested`, and `picture` where there is one. `setting` `name-hosts` is the person's yes to the contact having where their hosts are, in the space the two share (a host that cannot be reached now is named once it can), and `no-hosts` their no, which empties it. Refusing someone answers with `reach`: the groups they are in where this person's hosts are named, and what each shows them, for the window to [ask about then](spec/hosts.md#telling-others-where-to-reach-you); the service does not bring it up again |
| `contact-status` `who`, optionally `look` or `at` | how this device reaches one contact, for finding out why it does not: each of their devices, with its session's `route` (`direct` and where, or `relay` and through what), who opened it (`opened_by`, `you` or `them`), round trip, bytes and loss, and where they see this device; their reach node in the space the two share, with each endpoint and whether it is used or why not; whether and how often they are looked for, and the steps of the last look; their sessions opening and closing since the service started, and why each closed; and what this person's own reach node tells them. With `look` it looks for them first, unless it did a moment ago, and only for the first page; with `at`, an address, it tries each of a trusted contact's devices there first, for when neither side names anything the other can use. Asking does not put the contact in use, so it changes nothing about how they are looked for |
| `invite`, and `meant_for`; `accept`, and `via` | makes or uses an invitation; `via` says how it came, such as a QR code, to remember how the two met. `meant_for` is the name the person gives whoever they mean the invitation for ([D110](decisions.md#d110-an-invitation-remembers-whom-it-was-meant-for)): kept with the invitation, never sent, and recorded as the petname when the invitation makes a contact, which `watch` tells as `new contact`. Otherwise neither side records a petname but the `name` its person gives `accept` ([contact.md](spec/contact.md#accepting), step 6): `accept` answers with the `name` the contact is shown by, whether it is the person's `own`, the name they give themselves, `suggested`, and `same_name`. A `name` that matches another of this person's own petnames is refused before anything is dialled. An invitation used where either person already has the other as a contact reaches them again ([contact.md](spec/contact.md#reaching-a-contact-again)): where this person had them, nothing is made and nothing asked, `accept` answers `again`, true, with `name` the name this person already had for them, and `watch` tells `reached`. `accept`'s `for` names whom a recovery invitation that names no one is for, a contact of this person's, which a guardian names to take it up ([D263](decisions.md#d263-both-sides-record-the-identity-being-recovered)) |
| `contact-move` `who` `suite` | moves the relationship with a contact to a stronger [suite](#space-suites) ([contact.md](spec/contact.md#moving-a-relationship)): makes the new relationship space and sends its invitation in a message in the old relationship (its `invitation` field). It answers the new `space`, and whether the invitation was `sent`, or waits to be. Refused, with nothing written, where the suite does not replace the relationship's, or where this software lacks it. The contact's device takes the move on its own where its software has the suite. A window MUST NOT send it without its person's word |
| `names` `who`, and `group` | every name this device knows someone by, each with whose it is, never one merged into another ([D141](decisions.md#d141-three-sources-of-a-name-and-what-the-same-name-warning-compares)), for a window to show when the person taps their picture ([clients.md](clients.md)): `petname`, this person's own, and `public_name`, what they call them to others; `self_given`, the name they give themselves, and `past_names`, each name they gave themselves that this device has seen, with when it first saw it (`first_seen`) and how it came (`heard`: `hello`, `invitation`, or `journal`, recorded by another of the person's devices), and `old_devices`, whether it came only from the journal the person's old devices kept, not yet reviewed, which a window marks as `contacts` says, oldest first, the one they give now among them; `introduced_as`, each introducer's claim, `passed_on`, the name they give themselves as an introducer passed it on, and `asked_as`, what someone asking to be introduced to them called them, each a *claim* with whose it is (`by`, `by_id`); `groups`, the groups held here they are in, each with the group's name for them; how they `met`; whether they are a `contact`; and `name`, the name they are shown by. `who` is a contact, refused or not, or anyone else `contacts` lists with `seen` ([D148](decisions.md#d148-your-windows-list-everyone-you-know-applications-only-whom-you-pick)), or, with `group`, a member of that group. Someone only seen is found by the start of their identity as `contacts` gives it, typed in hex or given as bytes, at least 8 hex characters, or by their identity whole as bytes, never by a name, since any name of theirs is someone's claim; a start that matches more than one person finds no one. `recover-start` `identity` takes an identity whole, as 32 bytes or 64 hex digits; every other request that takes a person also takes the start that `contacts` gives ([D288](decisions.md#d288-readings-from-node-round-1217d)). Of a refused contact, `names` gives `contact` false and `name` "Someone", and nothing else ([D180](decisions.md#d180-nine-calls-and-interface-readings)). Of someone only seen, `name` is the one `contacts` shows them by and `self_given` the last name they gave themselves that this device saw, and so of a member found with `group` who is no contact, as `group-members` gives `suggested` |
| `introductions` | the introductions waiting for this person: someone would like them to meet someone (`kind` `meet`), or has introduced them to someone who said yes (`introduced`). Each carries two names, each with whose it is ([D143](decisions.md#d143-an-introduction-carries-claims-with-who-makes-them)): `name`, the name the introducer gives them, the introducer's own claim, empty where they gave none, shown as theirs, by `from`; and `self_given`, the name they give themselves as the introducer last heard it. `contact` is true where the one introduced is this person's contact already, introduced again after a recovery ([D244](decisions.md#d244-a-person-may-ask-a-contact-to-reintroduce-them)): a window says so, "Carol says Ana wants to reach you again. This is your contact Ana." ([D257](decisions.md#d257-an-introduction-says-when-it-is-of-a-contact)); there `contact_name` is what this person calls them, as `contacts` gives `name`, and `contact_own` whether it is their own, so that the sentence names them by this person's name. An introduction carrying the other's yes, of someone already a contact, is not listed: only one asking this person's yes is a reintroduction ([D284](decisions.md#d284-readings-from-node-round-1217c)). And `requests`, each *introduction request* still waiting, where a member asked this person, in a group, to introduce them ([contact.md](spec/contact.md#introductions)): who asks (`from`), in which `group`, whom the asker thinks they mean (`asked_for`, their own claim), and beside it what this person calls the identity the request names (`name`, with `own`, and `contact` where they are a contact; else the name it gives itself, or the group's, or the start of its `identity`), so that a request cannot pass one person off as another; and `introduced`, true where this person has introduced them, by hand, by a yes or unasked, and the one it names has not said no, so that a window does not offer it again; and `refused`, where the one it names said no: it stays listed until the person declines it, and declining it writes nothing the asker sees: the journal setting `introductions: dismissed <id>` keeps it from every device of the person's ([D300](decisions.md#d300-readings-from-node-round-1217g), [D301](decisions.md#d301-three-settings-move-to-the-journal)); a window says "*name* said no" and offers nothing more ([D286](decisions.md#d286-an-introduction-the-other-refused-closes-the-request-untold), [D284](decisions.md#d284-readings-from-node-round-1217c)). This person's devices answer a request as a group's introductions are made, and the asker's name is never passed on |
| `introduce` `who` `to`, and `note`, `name` | introduces one contact to another. `name` is the name this person gives them as they introduce them, their own claim; without it, the public name saved for them, if any. A petname is never sent |
| `introduction-accept` `id`, `introduction-decline` `id` | says yes or no to an introduction. A yes gives no petname: where both said yes, it answers as `accept` does, with `name`, `own`, `suggested` and `same_name`. Of a request's `id`, `introduction-accept` is this person's yes to it: it introduces the asker to whom it names, as their devices make a group's introduction, whatever the group says of either; only a contact can be introduced, and a request naming anyone else is answered only with a no ([D284](decisions.md#d284-readings-from-node-round-1217c)) |
| `group-connect` `group` or `via`, `who`, and `note` | asks an admin of a group to introduce this person to a member of it; or, with `via` in place of `group`, asks that contact to introduce this person again to `who`, a contact of theirs already, naming no group ([D244](decisions.md#d244-a-person-may-ask-a-contact-to-reintroduce-them), [D256](decisions.md#d256-group-connect-takes-via-for-a-reintroduction)): one of the two is given, never both |
| `invitations`, `cancel-invitation` `id` | the invitations this person made, whether each can still be used, and whom each was `meant_for`; cancels one on every device |
| `files` `path` | a folder of the [one folder](spec/profiles.md#one-folder-for-everything-guidance), folders first: the person's files, a category, or a shared folder, whose entries say `who`, or in `Groups` the `group`'s id; `place` says which, by `kind` (`mine`, `category` or `shared`), and for a shared folder its `name` and `who` or `group`; a file whose first version someone else wrote says who, as `added_by` |
| `mkdir` `path`, `move` `from` `to`, `remove` `path` | makes a folder, moves or renames, or removes, anywhere in the one folder; a move between spaces copies |
| `copy` `from` `to` | copies a file or folder into the folder `to`, between spaces too |
| `put` `from` `to` | copies a file from this device's disk into the folder `to` |
| `save` `path` `to`, and `version` | writes a file to the path `to` on this device's disk, fetching what is not here: the version shown, or an earlier `version` as `history` numbers them, which changes nothing in the folder |
| `write` `from` `path` | makes the file at `path` hold what the file `from` on this device's disk holds: a new version, or a new file |
| `history` `path`, `restore` `path` `version` | every version of a file anywhere in the one folder, oldest first, numbered from 1: when, the `device` that wrote it, and `by`, who, where it was someone else, its `size`, whether it is `current` and whether its content is `here`; and bringing one back, as a `set` of the old value ([profiles.md](spec/profiles.md#mapping-to-a-disk-guidance)), fetching first what this device freed of it |
| `deleted` `path`, and `hidden`; `undelete` `path`, and `id` | what was deleted from a folder anywhere in the one folder, the most recent first: each file, folder or link whose own node is deleted, leaving out a `name` that starts with `.` unless `hidden` is true, by its `name`, with its `id`, `time`, when it was deleted, `by`, the device where it was this person (`mine`) and else who, and a file's `size`; and bringing one back by the folder's path and the name it had, listed or not, as a `restore` of its node, with what that delete took beneath it. Where more than one of that name was deleted there, `id`, or the start of it, says which; without it the request is refused. Back beside another of its name, it gives way to the one there and is shown as `name (2)`, or the next number free, and the reply's `path` says where |
| `share` `who` or `group`, `paths`, and `text` | puts files of the one folder in the folder shared with `who`, a contact or a group, or with `group`, and with `text` sends them in a message too, in that conversation. A `who` that names both a contact and a group is refused, with nothing written: which is meant is the person's to say, by `group` or an id |
| `call` | the call under way: who, and `calling`, `ringing` or `live`; in a group, `people`, how many this device can tell are on it, `linked`, its links, and `frames`, how many came on them and how many of those were new, and `voices`, whose each voice heard on it is: the `voice` a frame's `from` says, the person's `identity` as `contacts` gives it, `name`, as `group-members` names them (this person's name for a contact, or else the group's), `contact`, a contact's `picture`, `you`, another device of this person's own, and `camera`, whether its camera is on ([basics/video.md](basics/video.md#cameras)). A voice is named only when its device's key, the one its frames were checked against, is in a member's log as held here; one no member's log has a key for is left out. A voice newly heard, or a camera coming on or going off, counts as a change to `watch`. In a group, `name` is the group's, and `for_call` says whether it was [made for a call](spec/profiles.md#a-group-made-for-a-call). `admins` is who looks after the group: its owner and its admins, the owner first, leaving out any who have left, each a *member* as `group-members` gives them, but without how they are reached. `caller` is who rang this device, a *member* likewise: the member whose own device first rang it for this call. It is given only on a device that a `ring` for this call reached from one of the caller's own devices; a ring that a member passed on names its caller on that member's word, and gives none. It is never given on the device that made the call, nor on a device that joined a call going on without being rung. On a device already on the call, a later `ring` for it changes nothing, as when another member rings some and this device is among them: `caller` stays as it was, or stays left out. Where the call rings in a group this person has only been offered, `joins` is true: answering joins the group ([calls.md](spec/calls.md#someone-only-offered-the-group)), and `call-answer` must say so with `join`; and `reach` is the offer's, as `groups` gives it, which says whether the person must be asked about their hosts first (`ask`), and then `who` would learn `what`. Each of these becoming known is a change to `watch`. And `ended`, the last call here that ended and `how`: `missed`, `answered_elsewhere` or `declined_elsewhere` (on another of the person's devices), `declined`, `over`, `not_answered`, `they_declined`, `busy` (they were on another call), `cancelled`, `cannot_take` (someone called, and this device takes none of the formats the ring offered) or `they_cannot_take` (a device rung could not take the call, and nobody answered) ([D180](decisions.md#d180-nine-calls-and-interface-readings)), so that a window can tell a call missed from one taken elsewhere, and `at`, when it ended here. Between two people, `offered`, `taken` and `they_take`: the formats the ring offered, those this device takes, and those the other side takes, which are all it sends them, by name, where the ring named any ([basics/video.md](basics/video.md)); and on a live call, `camera`, whether the other side's camera is on |
| `hosting`; `host-offer` `who`, and `devices`, `envelopes`, `relay_mb`; `host-accept` `who`; `host-end` `who` | [hosting a contact](spec/hosts.md#hosting-a-contact): whom this person hosts, who hosts them, and offers between, ended and declined ones too, those with each person in the order they were offered, each with whether it is `accepted` and whether it `ended`; when it was offered, `offered_at`, accepted, `accepted_at`, and ended, `ended_at`; who ended it, `ended_by`, and whether that was the person offered saying no before any yes, `declined`; `after`, the message of the conversation the offer comes just after, in the order `messages` gives them (left out where it comes before every one), so that a window places the offer there among the messages, as every device does. Each time is that of the entry that made the offer node, the host accepted node or the host ended node, its author's clock, as a message's `time` is, and so the same on every device; where there is more than one yes or end, the first in log order counts; the serving `devices` where it is theirs, the quota (`envelopes`, `relay_bytes`), how many envelopes are `waiting` on this device, what the serving devices together `sees`, and each `serving` device as a *hostable*; and `devices`, their devices that can serve now, each a *hostable*: its `name`, whether it can be reached from `outside` its network, the `services` it gives (`mailbox` only where reachable from outside, `rendezvous`, `relay`) and what it `sees` (`can` holds their names), or `why_not`, a sentence a window shows beside a greyed offer, only where none can give anything. `host-offer` offers to host a trusted contact on the devices named, or every one that can serve, each with what it can give, or, where an offer stands, adds those and sets the quota, and says what each device it is `on` gives. `relay_mb` is a day's relay in millions of bytes; one whose bytes are 2^60 or more, which a [quota](spec/hosts.md#grants) cannot hold, is refused; `host-accept` is the contact's yes; `host-end` ends a hosting, or an offer, from either side |
| `conditions`, and `plugged_in` `metered` | whether this device [helps others](spec/hosts.md#devices-that-help): what the client knows of its power and network, said whenever either changes, either alone: each field said stands until the connection it was said on closes, whatever is said of the other, and one never said keeps the service's own reading ([D300](decisions.md#d300-readings-from-node-round-1217g)); with neither, what the service makes of it now. What a window said lapses when its connection to the service closes ([D291](decisions.md#d291-conditions-in-either-field-lapsing-with-the-window-and-a-spaces-kind-in-storage)) |
| `call-start` `who` or `group`, and `ring`; `call-answer`, and `join`, `reach`; `call-end` | rings, takes or ends a call; in a group, ending is leaving it, and starting joins the call going on in it, if there is one. Between two people, `call-start` and `call-answer` take `formats` (their 32-byte names) or `format_names` (draft short names, such as `video vp8 1`): what the ring offers, and what the answer takes of it; an answer that names none takes voice only. On a call already live between two people, `call-answer` changes what this device takes, and the other side then sends only that ([basics/video.md](basics/video.md)). Where the call rings in a group only offered to this person (`joins`), `call-answer` joins the group first, as `group-join` does, and then the call, and it must say that the person was told so: it takes `join`, true. Without `join`, or with it false, it fails with the sentence that answering joins the group, by its name, writes nothing, and the call goes on ringing; so a window made before this joins nobody to a group unannounced. A window sends `join` only where its person was shown that sentence. It takes `reach` as `group-join` does, the person's answer about their hosts: left out, it is a no, written as theirs ([D182](decisions.md#d182-asking-about-hosts-in-the-interface-and-seven-readings)). The window asks where the call rings and sends the answer, and sends neither answer unasked. As it answers, the service checks again everything that let the call ring ([calls.md](spec/calls.md#someone-only-offered-the-group)), not only what held when the ring came: where the group has since been declined, or any of it no longer holds, the answer fails, joins nothing, and the ringing stops. The three are looked at in this order: `join` first, then everything that let the call ring, then `reach`. Where the group cannot be joined for a reason that may pass, the call is not answered and goes on ringing. Where the call stops ringing while the group is being joined, the group stays joined and the answer fails, saying that the call has stopped. `join` or `reach` given for a call between two people is refused, with nothing done. Given for a call in a group the person has already joined, as when another of their devices joined it meanwhile, each changes nothing, and the call is answered. `call-end` on such a ring says no to the call and not to the group: the offer stays in `groups`. `call-end` on a group call this person made, with nobody else heard on it, also stops it ringing on the devices this one rang, where it ends as `missed` ([calls.md](spec/calls.md#a-caller-who-gives-up)). With `group`, `call-start` takes `ring`, members of the group: it rings only them, with a `ring` nobody passes on ([calls.md](spec/calls.md#ringing-some)), and without it the whole group is rung, as before. On a group whose call this person is on already, live or still calling with nobody else on it, `call-start` with `ring` rings those named into that call, which is how someone just added is rung; otherwise it starts the group's call, or joins the one going on there, and rings those named. Each one named is a member of the group who has not left, is not this person, and is a contact of this person's whom they have not refused; one named twice is rung once. Where any is not, or `ring` is empty or comes with `who`, the request is refused, saying who and why, and nobody is rung. Otherwise it answers at once: each one named is rung on a session there is, one to a device, and one with no session is looked for once and rung if found while the call is still this person's. That none of them can be reached now is no refusal: a call that reaches nobody rings out as any call does. Someone who has not joined the group, and whom someone else offered it, is not rung by it; this device cannot always tell that, and the request is not refused for it |
| `clip-copy` `text`, `clip` | the clipboard shared by the person's own devices ([basics/clipboard.md](basics/clipboard.md), a draft): copies text to their other devices online, or gives the last text copied on any of them in the last ten minutes, `from` which device, whether `here`, and how many `seconds` ago |
| `call-media` | turns a connection into a call's audio, in both directions, and its other formats' frames |
| `app-questions`, `app-answer` `id` `yes`, and `space`, `people`, `role` | what programs ask of the person through the [application interface](spec/apps.md#the-application-interface), waiting: what each `asks` (`space`, `new-space` or `share`; `family` is no longer asked), in words a window shows as they are (`what`); for a `space` question, the person's spaces of the application to pick one from, each with the person's name for it (`spaces`); and for a share the application's default `role`, and `name` is the program's; `space_name`, for a share, is the person's name for the space, so that the note on every add can name it ("Bo will see Kitchen's whole history", [D282](decisions.md#d282-declining-an-offered-space-naming-it-in-a-share-a-lost-mark-and-the-review-requests-described)). And the person's answer: to a `space` question, the one they picked, in `space`, which is approved and no other ([apps.md](spec/apps.md#approvals)); to a share, with whom to share and as what (`reader` or `writer`). The service lists the choices and the window draws them: it is the picker, and the program learns only whom the person chose ([D148](decisions.md#d148-your-windows-list-everyone-you-know-applications-only-whom-you-pick)). The `people` of a share are contacts, since each is offered the space in the relationship the two share: someone `contacts` lists only as seen is refused. A yes to a `space` question without `space` approves the one space listed where only one is, as a window made for `api` 3 answers, and is otherwise refused, saying to choose |
| `approvals`, `approval-revoke` `id` | every [approval](spec/apps.md#approvals) in the account, on every device: the program, the name it gave itself, what it `covers`, by the person's name for the one `space` it covers, whether it may `change` it, on which `device`, and whether it is `revoked`; and revoking one |
| `app-offers`, `app-join` `space`, and `reach`; `app-decline` `space` | the spaces of applications offered to the person and not yet taken, with the application's name and sentence from the space's document node; and taking one, which is kept in the account, or saying no to one with `app-decline`, after which it is listed no longer, offered again or not: the no is the account's, as a group's is ([D282](decisions.md#d282-declining-an-offered-space-naming-it-in-a-share-a-lost-mark-and-the-review-requests-described)). `reach` is the person's answer about naming their hosts there, asked in the accepting window where they have one, as `group-join`'s is; left out, it is a no, written once the space opens ([D182](decisions.md#d182-asking-about-hosts-in-the-interface-and-seven-readings)) |
| `network-changed`, and `why` | the device's network changed: every session is asked for an answer at once, and people are looked for again, through hosts where needed. Said by whatever sees the change, since a phone asleep runs no timers of its own |
| `wake` | the device woke: as `network-changed`, and its [known paths](spec/hosts.md#known-paths) are checked and its anchors reached again. Said by whatever sees it wake |
| `remove-device` `who`, and `lost`, `words` | removes one of the person's other devices from their identity ([identity.md](spec/identity.md#operations)): `lost` true for one lost or stolen, whose work then waits for the person's [review](spec/spaces.md#after-a-loss-the-person-reviews-each-space), and false for one no longer used, whose work is kept first. An admin device removes a device; only the recovery words remove an admin, so where they are needed the service answers error 5 and the window asks for them and sends them in `words`. It answers the device's `name`; `dropped`, how many entries no longer count until the person keeps them; and what the removed device did that is to be shown: `keys_added`, the devices it added, and `members_added`, per space, the members it added ([D282](decisions.md#d282-declining-an-offered-space-naming-it-in-a-share-a-lost-mark-and-the-review-requests-described)); and `carried`, per successor, what it wrote that a successor carried, which stays valid there: the ids of its `messages`, which a window offers to delete with `delete-message`, and how many `other` nodes. With `preview`, it answers all of this of the device named and removes nothing, so that a window shows it before the person confirms; it needs no `words`, since it signs nothing, and words given with it are checked as for the removal; it is refused as the removal would be for any other reason, and gives `dropped` as 0; a removal of a device not lost keeps its work first, so what it carried may then be more than the preview showed, since what no longer counts is known only once the device is removed ([D309](decisions.md#d309-readings-from-node-round-1217i)) ([D305](decisions.md#d305-four-things-a-window-needs-to-show-well); [spaces.md](spec/spaces.md#a-succession-by-a-device-that-is-later-removed), [D295](decisions.md#d295-fields-for-two-things-the-spec-already-shows)) |
| `review`, `review-keep` `space`, and `not_me` | the spaces held here with work of a removed key that awaits the person's [review](spec/spaces.md#after-a-loss-the-person-reviews-each-space), each with its `name`, whether it is a `group`, the `latest` such messages, whether it is `held` here, and, of a relationship, `who`, the start of the contact's identity as `contacts` gives `identity`, so that a window opens the conversation the review leads to ([D300](decisions.md#d300-readings-from-node-round-1217g)); and the person's answer for one space: every such entry kept but those in `not_me` and whatever of the removed keys descends from them. `not_me` may name any entry awaiting review, not only one `latest` lists: a window offers "Not me from here" on each where it shows them ([D281](decisions.md#d281-not-me-from-here-is-offered-on-every-message-awaiting-review)). It answers how many were `kept`. Nothing is written before it, and it cannot be taken back |
| `guarding` | whom this person guards, as their personas ([D79](decisions.md#d79-guardians-act-through-personas)), each a *guarded*: their `name` and `id`, the `persona` this person guards them through, the policy's `guardians`, `threshold`, `delay` and `delay_text`, and `persona_devices`, how many of this person's devices act as that persona ([D273](decisions.md#d273-the-interface-lists-what-windows-need-of-the-nodes-own)). One recovery of them is shown at a time, in `recoveries` ([identity.md](spec/identity.md#how-guardians-act)): the one in effect, else the first this device saw that this person did not say never to, as a *recovery* with its `fingerprint`, how many `endorsed` and `confirmed`, whether this person did (`endorsed_by_me`, `confirmed_by_me`), whether it is `pending` (a threshold endorsed), `confirm_from_ms`, when this device may confirm it, `objected`, `in_effect`, `keeps_keys`, which guardians never confirm, and `caution`, the words to show before endorsing or confirming; `waiting`, how many others wait behind it, with `warning`, the words that say so; and `never`, the fingerprints this person said never to confirm. `changes`, each change of their guardians, as a *guardian change* with `caution`, `confirm_from_ms`, `confirmed_by_me`, `in_effect` and `never`. `helpers`, how many recovery helpers this person's persona has met for them; `persona_at`, where the persona's service listens on this device, for `guarding-invite` `at`; `account_copy`, whether a copy of their account is held here. Beside the list: `asked`, those who asked this person to guard them and have no answer, by name, with `asked_ids` in the same order, so that `guarding-accept` names one by id ([D283](decisions.md#d283-people-are-named-by-id-wherever-a-window-acts-on-them)); `accepted`, those this person accepted to guard who have not named them yet; `named_in_change`, those whose change of guardians under way names them; `no_longer_needed`, each one whose guardians no longer include this person, with the words "Ana no longer needs you as a guardian", until this person guards them again; and `now_ms`, this device's clock. After a loss, on the device that recovered or removed, `lost_held`, the people the lost device's persona guarded, and `lost_held_words`, the sentence that tells the person to ask each to renew them ([D247](decisions.md#d247-after-a-loss-software-tells-the-person-whom-they-guard), [D259](decisions.md#d259-only-the-device-that-recovers-or-removes-tells)). `guarding-confirm-change`, `guarding-never`, `guarding-endorse` and `guarding-confirm` answer as it does |
| `guardians` | this person's [guardians](spec/identity.md#guardians), as their own devices know them from the account: `names`, who guards them, by what this person calls them, in alphabetical order ignoring case; `ready`, the contacts who accepted being asked and whose persona has reached this person, so that they can be named; and `asked`, those asked who have not accepted yet; beside each list, `ids`, `ready_ids` and `asked_ids`, the start of each one's identity, in the same order ([D283](decisions.md#d283-people-are-named-by-id-wherever-a-window-acts-on-them)). Of the policy in effect: `guardians`, how many it names, `threshold`, `delay` in seconds with `delay_text` in words ("7 days"), and `data`, whether it carries a guardian key, so that the guardians can give the account back ([D80](decisions.md#d80-guardians-give-back-the-account-and-a-recovery-keeps-no-old-key)). `frozen`, whether this person's identity is [frozen](spec/identity.md#frozen-identities). `recoveries`, each recovery in this person's log, as a *recovery*: its `fingerprint`, how many guardians `endorsed` and `confirmed` it, whether it is `in_effect`, whether a device of theirs `objected`, and its `id`, so that a window shows a recovery of them under way and offers `guardians-object`. `changes`, each change of their guardians not yet in effect, as a *guardian change*: whom it names (`names`), `guardians`, `threshold`, its own `delay`, the wait before its guardians may confirm it (`confirm_delay`, doubled after an objection, [D18](decisions.md#d18-changing-guardians-waits-as-long-as-a-recovery)), `confirmed` and `needed`, `waits_until_ms`, when the wait ends counted from when this person made it, `objected`, `fingerprint` and `id`, the change's entry id, whole, as `guarding` gives it too ([D300](decisions.md#d300-readings-from-node-round-1217g)), and `device`, the name of the person's device that wrote it, as *group change* `device` gives one, left out on that device itself and in `guarding`, since a guardian holds none of the person's device names, so that their other devices alert them of it ("Your phone asked to change your guardians. If this isn't you, object") and the one that wrote it does not ([D305](decisions.md#d305-four-things-a-window-needs-to-show-well)). `copy_full`, the guardians whose copy of the account reached its cap and no longer updates. Refused on a device that belongs to no one |
| `guardians-set` `who` `threshold` `delay`, and `words` | names this person's guardians, or changes them ([identity.md](spec/identity.md#how-guardians-act)). `who` are trusted contacts, by id or name; a contact refused or not trusted is refused ("Ana is not someone you trust: a guardian must be"), and so is one named twice. `threshold` must be more than half of them and no more than all, and is that half and one where left out; `delay` is in seconds, 7 days where left out; at most 32 are named ([D179](decisions.md#d179-four-recovery-and-group-readings)). Each is named by the persona they made to guard this person ([D79](decisions.md#d79-guardians-act-through-personas)): one who has none yet is asked, as `guardians-ask` does, and the request is refused, writing no policy, until they have accepted and the two people's devices have been in touch. The first guardians, under a policy naming none, are named with the recovery words: without `words` it answers error 5, and the window asks for them; they take office at once, are given the account, and a fresh encryption key follows, but while the identity is contested or frozen. A change, under a policy that names guardians, is signed by this device and waits for the guardians in office to confirm it ([D25](decisions.md#d25-guardians-approve-changes-to-guardians)); while one is under way another is refused, with its fingerprint, until it takes effect or the person objects to it. With `who` empty it writes the change back to naming no guardians, naming the current root to control the policy afterwards; refused where there are none to drop, and while the identity is contested or frozen ([D271](decisions.md#d271-readings-from-node-round-1216e)). It answers whom it named (`names`), `threshold`, `delay` and `delay_text`, and `pending`, true for a change that waits for the guardians |
| `guardians-ask` `who` | asks a trusted contact to guard this person: a guardian request in the relationship the two share, which their device lists in `guarding` `asked` until they answer with `guarding-accept`. It answers the contact's `name`. Refused for a contact who is not trusted |
| `guardians-object`, and `fingerprint` | this person's device disagrees with a recovery of them, or a change of their guardians, that is not in effect yet: an `object` in their log ([identity.md](spec/identity.md#how-guardians-act)). It cancels nothing; it doubles the guardians' wait, once ([D16](decisions.md#d16-guardians-decide-recoveries-owners-can-only-delay-them)). `fingerprint` says which, where more than one is under way; with one, it may be left out. Refused on a device that is not an admin ("only an admin device may object"), where nothing is under way, and where more than one is and no fingerprint says which |
| `guarding-accept` `who` | this person's yes to guarding a trusted contact: it makes a persona for guarding them alone, keeps it in the account, writes its id and log in the relationship the two share, and runs it on this device ([D79](decisions.md#d79-guardians-act-through-personas)). Where a persona for them that no policy has named yet exists, it is used again, and `already` is true. It answers the contact's `name`, the `persona`, and `already`. Refused for a contact not trusted ("Ana is not someone you trust: trust them first") |
| `guarding-invite` `who`, and `at` | a recovery invitation for the new device of someone this person guards, made by the persona for them and naming them in field 9, so that the new device's helper meets the persona in a relationship of its own; neither side learns the other's identity ([identity.md](spec/identity.md#how-guardians-act), [D77](decisions.md#d77-guardians-recover-a-person-through-a-helper-identity-with-no-sheet)). `at` is the address the invitation names, as `invite`'s `address` is. It answers the `code` and their `name`. Refused for someone this person does not guard, and where the persona's service does not run on this device yet |
| `guarding-caution` `who` | the words to show before this person endorses or confirms a recovery of `who`, in `caution`, with their `name` ([identity.md](spec/identity.md#how-guardians-act), step 2). Refused for someone this person does not guard |
| `guarding-endorse` `who` `fingerprint` `understood`; `guarding-confirm` `who` `fingerprint` `understood` | this person's endorsement of the recovery of `who` that `guarding` shows, after the fingerprint `who` read them matched it; and, after the wait, their confirmation, which carries their share sealed to the new device ([identity.md](spec/identity.md#how-guardians-act), steps 2 and 4). Each is an entry in the persona's log, signed by its root ([D186](decisions.md#d186-guardians-sign-with-their-personas-root)), sent to the person's devices and to every helper of that recovery. Without `understood` true each is refused with the caution and "(Ask again saying you understood.)". Refused also: a fingerprint that matches no recovery shown, or more than one; a recovery that waits behind the one shown, or that this person said never to confirm; one that keeps any old key ([D80](decisions.md#d80-guardians-give-back-the-account-and-a-recovery-keeps-no-old-key)). `guarding-confirm` syncs this person's own devices first, and is refused until a threshold has endorsed, until the wait from when this device saw that has passed (twice the delay after an objection), saying how long is left, and where it would break the [chain rule](spec/identity.md#guardian-decisions) ([D36](decisions.md#d36-guardians-confirm-in-a-chain)). One already done is not done again. Each answers as `guarding` does |
| `guarding-confirm-change` `who` `understood`, and `fingerprint` | this person's confirmation of a change of the guardians of `who` under way, after the wait and after checking with them ([identity.md](spec/identity.md#how-guardians-act), [D25](decisions.md#d25-guardians-approve-changes-to-guardians)). `fingerprint`, the change's, says which where more than one is under way. Refused without `understood` true, with the words to show first; where this person does not guard `who` under their policy now; where no change is under way; before the wait, doubled after an objection, has passed; where it would break the chain rule; and, while `who` is contested or frozen, for a change that names no guardians ([D271](decisions.md#d271-readings-from-node-round-1216e)). It answers as `guarding` does |
| `guarding-never` `who` `fingerprint` | this person will never endorse or confirm that recovery of `who`, or that change of their guardians, on any device of theirs: the account setting `guardians: never confirm <id>` ([identity.md](spec/identity.md#how-guardians-act), step 1). Once it is set, the next recovery of `who` waiting is shown. Refused for a decision already in effect ("nothing undoes it"), and for a fingerprint that matches none, or more than one. It answers as `guarding` does |
| `recover` | where a recovery by guardians on this device has got to, or what the last recovery left ([clients.md](clients.md#recovery-step-by-step)). `under_way` is true while one is under way here. Then: `identity`, whom it recovers, once a guardian's invitation or `recover-start` named them; `fingerprint`, the five words the person reads to each guardian; `helper`, whether the recovery helper runs; `guardians`, how many guardians' personas the helper has met for that identity; `proposed`, how many proposals of theirs it holds; `asked`, whether this device has signed the `recover`; `endorsed`, `confirmed` and `threshold`, of that `recover`; `in_effect`; `held`, 1 where a guardian has given the account back to the helper, else 0; `lost_devices`, the devices the recovery removes, by key alone; and, once a threshold endorsed, `confirm_from_ms`, when the guardians may confirm, the delay after this device first saw that, doubled after an objection, with `now_ms`, this device's clock ([D296](decisions.md#d296-readings-from-node-round-1217e)). Where a `recover-finish` stopped after this device became the person's, `recover` completes it: `finished` is true, with `words`, `pair_again` and `not_heard`. Otherwise, after a recovery, on the device that made it: `pair_again`, the devices to pair again, each a *pair again*, with `back` where one is paired again already ([D268](decisions.md#d268-a-removed-device-pairs-again-and-keeps-its-spaces)); `lost_devices`, each removed device by `key` and `name`, with `set_aside`, how much of what it wrote waits for the person's [review](spec/spaces.md#after-a-loss-the-person-reviews-each-space); `kept_changes`, the group changes the old devices confirmed before the loss, not dismissed, each a *kept change* ([D84](decisions.md#d84-after-a-recovery-a-kept-group-change-is-shown-to-undo)): the group it left (`group`) and moved to (`to`), its `name`, `by` and `device`, `at`, `taken_out` and `roles`, whether it `can_undo`, or else whom it was `handed_to`, `undo`, the sentence saying what undo does, and `undone`, the group an undo made; `not_heard`, the guardians who confirmed and have not heard of this device yet; and `words`, the new recovery words, until `recover-words-written` ([D199](decisions.md#d199-two-interface-outlets-a-removed-device-met-and-recovery-words-written)). On every device of the person's, from the journal's `recovery steps` setting ([D301](decisions.md#d301-three-settings-move-to-the-journal)): `set_aside`, the steps of 5 to 7 the person set aside; `no_longer_had` and `still_had`, the devices they said they no longer have or still have, by the start of their key; and `restored`, true where their last way back was the recovery sheet ([D296](decisions.md#d296-readings-from-node-round-1217e)). Fields 11 `lost_at` and 15 `successions` are no longer used |
| `recover-start`, and `code`, `identity` | starts a recovery by guardians on a device that belongs to no one ([identity.md](spec/identity.md#how-guardians-act), step 1): new recovery words, and so a new root, and a recovery helper ([D77](decisions.md#d77-guardians-recover-a-person-through-a-helper-identity-with-no-sheet)); or goes on with the one under way. With `code`, a guardian's recovery invitation, the helper takes it up and meets that guardian's persona. `identity` names whom to recover, whole, where no invitation says ([D288](decisions.md#d288-readings-from-node-round-1217d)). It answers the `fingerprint` and, once known, the `identity`. Refused on a device that belongs to someone, or that was recovered and has words to show; for a code that is not an invitation, or not a recovery invitation; for an identity that is not one; for an invitation or identity naming someone other than the one being recovered here; and where the guardian could not be reached |
| `recover-invite`, and `at` | an invitation made by this device's helper, for a guardian to take up with `accept` where the two are together ([identity.md](spec/identity.md#how-guardians-act)). It names whom this device recovers in field 9, or 32 zero bytes where no one is named yet, and then the guardian says whom with `accept`'s `for` ([D263](decisions.md#d263-both-sides-record-the-identity-being-recovered)). `at` is the address it names. It answers the `code` and the `fingerprint`. Refused where no recovery is under way here ("start one first"), and on a device that belongs to someone |
| `recover-cancel` | gives up the recovery under way on this device: its words, its `recover`, and the helper with all it held go. It answers that recovery's `fingerprint`, for the person to tell each guardian never to confirm it (`guarding-never`, [identity.md](spec/identity.md#how-guardians-act), step 1). With none under way it answers no fingerprint and changes nothing |
| `recover-finish`, and `without_account`; `recover-words-written` | makes this device the person's once their recovery is in effect, from the log the guardians carried ([identity.md](spec/identity.md#what-a-recovery-does)): it adds itself with the new root, opens the encryption key from the guardians' shares, sets a fresh one, takes back the account the guardians held ([D80](decisions.md#d80-guardians-give-back-the-account-and-a-recovery-keeps-no-old-key)), and sets aside what the removed devices wrote, for the person's review ([D212](decisions.md#d212-after-a-loss-the-person-reviews-each-space)). Where no guardian has given the account back yet it is refused, saying the person may go on without it; `without_account` true is their word to start with an empty account. Refused also where no recovery is under way, no guardian has been reached or has proposed, the helper does not run, or the guardians have not confirmed, saying how many endorsed and confirmed of how many needed. It answers the new `words`, whether the `account` came back, `pair_again`, `lost_devices` and `not_heard`, as `recover` gives them. Asked again after it finished, it answers the same words again, until `recover-words-written` says the person wrote them down; after that, and once the recovery is in effect here, the device forgets them ([D199](decisions.md#d199-two-interface-outlets-a-removed-device-met-and-recovery-words-written)). `recover-words-written` takes nothing and answers nothing |
| `recovery-check` `words` | checks that `words` are this person's recovery words now, writing nothing. Refused, in words, where they are not recovery words, are another identity's, were this identity's and have been replaced (naming the entry that replaced them), or while the identity is contested or frozen |
| `recovery-sheet` | what the person's [recovery sheet](spec/hosts.md#restore) prints: `hosts`, each restore point of theirs ([D161](decisions.md#d161-a-restore-point-is-an-account-setting-and-restore-goes-on-as-a-device)) whose device is in their log, as a *host*: its `name`, `addresses` and `key`, its 32 bytes, which the sheet writes with a check. Refused on a device that belongs to no one |
| `restore-from-host` `words` `at` `key` | the sheet's way back ([hosts.md](spec/hosts.md#restore)): on a device that belongs to no one, opens a session with the host at `at` whose key is `key`, as the sheet prints it ([hosts.md](spec/hosts.md#restore)), proves the recovery `words`, takes the person's log, and adds this device to it, signed by the root, as a device that then goes on as any does ([D161](decisions.md#d161-a-restore-point-is-an-account-setting-and-restore-goes-on-as-a-device)); the journal's `recovery steps` then says the person came back by the sheet ([D296](decisions.md#d296-readings-from-node-round-1217e), [D301](decisions.md#d301-three-settings-move-to-the-journal)). It answers `at`. Refused on a device that belongs to someone; for words that are not recovery words; a key not in the sheet's form, or whose check does not match ("that key has a slip in it") ([D312](decisions.md#d312-the-sheets-key-checked-by-the-service-and-a-new-device-reached-at-once)); an address that is not one ("it looks like 192.168.1.20:7171"); a host that cannot be reached; and a host that does not know these words ("nothing was changed"). Field 4, the key in bytes, is no longer used |
| `recover-undo` `to`; `recover-kept-seen` `to` | the person undoes a group change their old devices confirmed before a recovery ([D84](decisions.md#d84-after-a-recovery-a-kept-group-change-is-shown-to-undo)), named by the group it moved to: as the owner, it moves the group on again with whoever it took out added back, each with the role they had, and gives back each role it changed; those it adds back are offered the group, now where their relationship is here, else once it is. It answers the `group` it made, and `kept_changes`, as `recover` gives them; the change stays listed, undone. Asked again, it answers the group it made before. Refused where the group was handed on ("only they can hand it back"). `recover-kept-seen` dismisses the changes `to` names, which are then listed no longer; one that came after the person looked stays. It answers `kept_changes`. Both are refused where no recovery took place here, and for a group that is not one such change |
| `recover-stop-waiting` `who` or `all` | after a recovery by guardians, the helper is kept until every guardian who confirmed has heard of this device; this, on the person's word, stops waiting for one of them, or `all`, as `not_heard` names them. Their devices then do not answer this one until they learn of it some other way; nothing else is given up, and once nobody is waited for the helper goes. It answers who is still `not_heard`, and whom it `stopped` waiting for. Refused unless exactly one of `who` and `all` is given, where nobody is waited for, and for someone who is not waited for |
| `recover-steps`, and `step`, `set_aside`, `device`, `had` | where the person's last recovery has got to, as the journal holds it for every device of theirs ([clients.md](clients.md#recovery-step-by-step), [D296](decisions.md#d296-readings-from-node-round-1217e)): `step`, one of 5 to 7, set aside, or taken up again with `set_aside` false; and `device`, one of the person's devices by its key or the start of it, at least 8 bytes, which they no longer have, or still have with `had` true. It answers `set_aside`, `no_longer_had` and `still_had`, as `recover` gives them. Where a recovery here has not yet written the steps, the first call writes them, then the word ([D300](decisions.md#d300-readings-from-node-round-1217g)). Refused, with nothing changed, where there is no recovery to carry on, where neither `step` nor `device` is given, for a step outside 5 to 7, for a device none of theirs, a `device` shorter than 8 bytes or longer than 32, and a start that matches more than one |
| `starts-at-boot`, and `on` | whether this device starts before anyone signs in; with `on`, the person's answer. On, its secrets are kept as files only it can read, `why` `starts at boot`; off, they move under a key the platform protects, where one answers ([crypto.md](spec/crypto.md#secrets-at-rest), [D147](decisions.md#d147-secrets-are-kept-under-a-key-the-platform-protects), [D271](decisions.md#d271-readings-from-node-round-1216e)). It answers `on` and `secrets`, as `status` gives them |
| `read-markers`, and `on` | whether others see what this person has read ([profiles.md](spec/profiles.md#relationship)); with `on`, the person's answer, for every device of theirs: the account's setting `read markers`, on unless a node of it says false ([D234](decisions.md#d234-with-read-markers-off-an-old-spaces-position-stays-in-the-account), [D237](decisions.md#d237-the-journal-is-the-persons-read-position-a-read-marker-is-a-courtesy)). It answers `on`. Refused while the account is not here or not open |
| `group-moved-seen` `group` | the person saw how another of their devices moved a group: `groups` gives its `moved` no longer ([spaces.md](spec/spaces.md#a-succession-by-a-device-that-is-later-removed)). It is noted on this device alone, and writes nothing in the group; `group-confirm-move` clears it the same way once nothing is left to confirm. Refused for a group not held here |
| `conflicts` | the files in the person's own files whose content or deletion is in conflict ([profiles.md](spec/profiles.md#mapping-to-a-disk-guidance)), each a *conflict*: its `path`, its `versions`, each with the `device` that wrote it, when, and its `size`, the paths of its conflict `copies`, and whether it is a `delete_conflict`. Refused on a device that belongs to no one, and before the files have arrived |
| `space-usage` | what each space held here takes, the largest first ([blobs.md](spec/blobs.md#retention), [D85](decisions.md#d85-what-history-costs-and-history-for-a-number-of-days)), each a *space usage*: the `space`, its `name` and `kind`, as `status` gives them, `live_bytes`, what its current state references, `history_bytes`, what only older versions and deleted nodes do, `log_bytes`, its log; its `retention`, `full`, `history`, `history-days`, with `history_days`, or `on-demand`; and `full`, whether this device keeps every chunk, so that the figures are the space's |
| `keep-old` `keep`, and `space`; `history-empty`, and `space` | how long this device keeps what only history references ([blobs.md](spec/blobs.md#retention), [D85](decisions.md#d85-what-history-costs-and-history-for-a-number-of-days)): `keep` is a number of days, such as 30, or `forever`; for the one `space`, else for every space not set otherwise. 0 keeps none; `forever` is recorded for the person's other devices. A shorter period applies at once. It answers `keep` in words ("30 days"). `history-empty` frees at once every chunk only history references, in one `space` or in all: the person's "empty now". It answers how many `objects`, their `bytes`, and what is `left`. Both are refused for a number of days that is not one, and a space not held here |
| `router`, and `on`, `this_device` | whether this device asks its router for a port and, given one, names itself as a host ([D72](decisions.md#d72-a-device-that-can-be-reached-names-itself-as-a-host), [D76](decisions.md#d76-a-device-asks-a-router-and-names-itself-only-on-its-persons-networks)); with `on`, the person's answer, on every device of theirs through the account's setting `ask routers`, or on this device alone with `this_device`. It answers `on`, whether this device asks now (its own switch and the account's both on), `everywhere`, the account's switch, `this_device`, its own; the mapping, `external`, `protocol` and `seconds_left`, or the `error` why there is none, in plain words; `named`, the addresses it names itself at; and `network`, as `network` answers. Turning it on for everyone turns it on here too. Refused while the account is not here or not open |
| `network`, and `mine`, `name` | the network this device is on, by its router ([D122](decisions.md#d122-the-records-of-a-no-to-naming-hosts-and-of-networks-are-in-base-1)): whether it is `known`, its `router`, what the person calls it (`name`), whether they `answered` "Is this your network?" and said it is `mine`, `routers`, whether this device asks routers, and `ask`, whether a window asks the question now: a network known and not answered for, on a device that asks routers. With `mine`, the person's answer for this network, in the account, with `name` if given. Refused where this device sees no router ("it cannot tell which network it is on"), and while the account is not here or not open |
| `bluetooth`, and `mode` | this device's Bluetooth ([D74](decisions.md#d74-trusted-contacts-find-each-other-nearby-by-a-secret-in-the-reach-node), [hosts.md](spec/hosts.md#local-discovery)): `mode`, the person's choice, `off`, `open`, while a window watches the service, or `always`; with `mode`, it sets it. It answers the `mode`; whether the radio is `on`; how many `windows` watch; the `radio` used; whether it is `available`, asked without turning it on, or `why_not`; `too_old`, a radio that cannot send extended advertisements, with which Bluetooth stays off whatever the mode; the last `error`; the `psm` it listens on; how many advertisements it has `seen` and `recognized`; and `channels_in`, how many channels are open to it. Refused for a mode other than the three |
| `journal-replace` | starts the person's [journal](spec/profiles.md#journal) again: a new journal holding only what is current, named in the account in place of the old one, which this device drops ([D249](decisions.md#d249-replacing-the-journal-has-a-request-number)). It answers the new `journal`'s id. Refused while the account is not here |

`messages`, `say`, `mark-read`, `react`, `edit-message`, `delete-message` and
`save-attachment` take `group` instead of `who` for a group's conversation, and its messages
say `from`, who wrote each, with `author` (in a group), the start of the writer's identity as `group-members` gives `id` (left out of the person's own), so that two members shown by one name are told apart ([D283](decisions.md#d283-people-are-named-by-id-wherever-a-window-acts-on-them)), and for this person's own how many of the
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

### Same names

Where a reply or an event names someone, `same_name` lists the others this
device remembers by a name that matches, as
[contact.md](spec/contact.md#who-a-person-knows) matches names: equal once
each is put in Unicode Normalization Form C and default case folded. Each is
a *same name*: the start of their `identity`, the `name` as given, and its
`source`, whose name it is: `petname`, this person's own for them;
`self-given`, the one they give themselves; `past-self-given`, one they gave
themselves before; `group`, a group's name for them, with the `group`;
`introducer`, an introducer's claim, with the `introducer`; `passed-on`, the
one they give themselves as an introducer passed it on, with the
`introducer`; `public-name`, what this person calls them to others; or
`asker`, what someone asking for an introduction to them called them, with
the `asker`. They come in one order on every device: by identity, then by
source. It is left out where nothing matches. A window shows it beside the
name, as a warning: "Same name as *name*" ([clients.md](clients.md)). It is
never a refusal, but for a petname that matches another of the person's own,
which `contact` and `accept` refuse. The lists give it where they name
people (`contacts`, `group-members`, `introductions`); `accept`,
`introduction-accept`, `contact`, `group-create` and `group-add` give it
of the names they gave, and `group-rejoin` of the name the group gives the
person coming back ([D288](decisions.md#d288-readings-from-node-round-1217d)); and so do events 2 to 4.

### Space suites

Each group and each contact says which [space suite](spec/evolution.md#declaring-what-you-speak)
its space uses, in `suite`: the number of the suite's document in
`suites/` (1, 2). `group-create` and `invite` take a `suite` for the space
they make; left out, the service chooses, and the reply's `suite` says
which. This specification sets no default
([suites/space-2.md](suites/space-2.md#what-a-client-shows)): what a suite
is worth may change. `group-move` and `contact-move` require a `suite`,
and are refused without one
([D220](decisions.md#d220-a-move-names-its-suite-event-6-may-come-again)). They move a group or a
relationship to a stronger suite, and `watch` tells of a space key refused
(event 6) ([D206](decisions.md#d206-the-interface-shows-chooses-and-moves-a-space-suite)).
A contact's and a group's `move_to` says the suite a move would go to: one
this software implements whose list of replaced suites names the space's
suite, and for which every member's devices list a space key
([D187](decisions.md#d187-every-device-lists-a-space-key-for-every-suite-it-implements)),
so that every member's software supports it; of a group, only for its
owner. Where there is none it is left out, and a window offers a move
only where it is given ([D290](decisions.md#d290-the-service-says-whether-a-move-is-possible)).

## Numbers

Each request's number, and the numbers and types of its arguments and of its
reply's fields. A request marked † is this implementation's own, which the
table above does not describe: it is numbered here so that no other request
takes its number. A request no longer answered, and a field no longer used,
stay listed, so that their numbers stay taken; a service answers a request no
longer answered with error 3.

### 1–29: The service, this device, and the person's devices

| # | Request | Arguments | Reply |
|---|---|---|---|
| 1 | `hello` |  | 2 `api` uint, 3 `version` text |
| 2 | `status` | 1 `after` uint, 2 `limit` uint | 2 `bluetooth` *bluetooth*, 3 `carrying_calls` uint, 4 `conditions` *conditions*, 5 `conflicts` uint, 6 `copies` *copies*, 7 `devices` [*device*], 8 `files_ready` bool, 9 `home` text, 10 `hosts` uint, 11 `identity` bytes, 12 `identity_id` bytes, 13 `inspection` *inspection*, 14 `left_behind` [text], 15 `listen` text, 16 `mount` text, 17 `mount_unavailable` text, 18 `mounted` text, 19 `moved_from` uint, 20 `name` text, 21 `network` *network*, 22 `not_saved` uint, 23 `not_saved_undone` uint, 24 `old` *old versions*, 25 `pairing` *pairing*, 26 `peers` [text], 27 `pending_changes` bool, 28 `progress` *progress*, 29 `read_markers` bool, 30 `removed` bool, 31 `retention` text, 32 `router` *router*, 33 `spaces` [*space*], 34 `uptime_s` uint, 35 `more` bool, 36 `next` uint, 37 `redial` *redial*, 38 `always_on` [text], 39 `writes_wait` text, 40 `secrets` *secrets*, 41 `reviews_waiting` uint, 42 `locked_out_notices` uint |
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
| 13 | `remove-device` | 1 `who` ref, 2 `lost` bool, 3 `words` text, 4 `preview` bool | 2 `dropped` uint, 3 `name` text, 4 `keys_added` [text], 5 `members_added` [*members added*], 6 `carried` [*carried work*] |
| 14 | `pair-show` | 1 `admin` bool (no longer used), 2 `device` text | 2 `addrs` [text], 3 `code` text |
| 15 | `pair-status` |  | 2 `admin` text, 3 `code` text, 4 `error` text, 5 `files` bool, 6 `state` text, 7 `power` text, 8 `addrs` [text] |
| 16 | `pair-type` | 1 `code` text, 2 `at` text, 3 `admin` bool, 4 `words` text, 5 `device` text | 2 `name` text |
| 17 | `starts-at-boot` | 1 `on` bool | 2 `on` bool, 3 `secrets` *secrets* |
| 18 | `pair-again` |  |  |
| 19 | `pair-stop` |  |  |

### 30–69: People, conversations and invitations

| # | Request | Arguments | Reply |
|---|---|---|---|
| 30 | `contacts` | 1 `all` bool, 2 `after` uint, 3 `limit` uint, 4 `seen` bool | 2 `contacts` [*contact*], 3 `more` bool, 4 `next` uint |
| 31 | `contact` | 1 `who` ref, 2 `setting` text, 3 `name` text, 4 `picture` text, 5 `category` text, 6 `host` text, 7 `public_name` text | 2 `category` text, 3 `name` text, 4 `own` bool, 5 `picture` text, 6 `reach` [*group shown*], 7 `suggested` text, 8 `named` text, 9 `public_name` text, 10 `same_name` [*same name*] |
| 32 | `contact-status` | 1 `who` ref, 2 `look` bool, 3 `at` text, 4 `after` uint, 5 `limit` uint | 2 `devices` [*contact's device*], 3 `direct_sessions` bool, 4 `identity` bytes, 5 `in_use_for_s` uint, 6 `introductions` bool, 7 `last_look` [*step*], 8 `look_every_s` uint, 9 `looked_for` text, 10 `looked_s_ago` uint, 11 `looking` bool, 12 `looking_since` uint, 13 `looks_without_session` uint, 14 `name` text, 15 `nearby` *nearby*, 16 `nearby_tries` [*step*], 17 `own` bool, 18 `refused` bool, 19 `router` *router*, 20 `sessions` [*step*], 21 `suggested` text, 22 `their_reach` [*reach seen*], 23 `trusted` bool, 24 `your_reach` [*reach seen*], 25 `more` bool, 26 `next` uint |
| 33 | `conversations` | 1 `after` uint, 2 `limit` uint | 2 `conversations` [*conversation*], 3 `more` bool, 4 `next` uint |
| 34 | `messages` | 1 `who` ref, 2 `group` ref, 3 `before` ref, 4 `limit` uint | 2 `group` bytes, 3 `messages` [*message*], 4 `name` text, 5 `more` bool, 6 `next` bytes, 7 `parts` [*conversation part*] |
| 35 | `say` | 1 `who` ref, 2 `text` text, 3 `reply_to` ref, 4 `attach` [text], 5 `group` ref | 2 `reachable` bool |
| 36 | `save-attachment` | 1 `who` ref, 2 `id` ref, 3 `index` uint, 4 `to` text, 5 `group` ref | 2 `path` text, 3 `size` uint |
| 37 | `edit-message` | 1 `who` ref, 2 `id` ref, 3 `text` text, 4 `group` ref |  |
| 38 | `delete-message` | 1 `who` ref, 2 `id` ref, 3 `group` ref |  |
| 39 | `react` | 1 `who` ref, 2 `id` ref, 3 `text` text, 4 `group` ref |  |
| 40 | `mark-read` | 1 `who` ref, 2 `group` ref | 2 `kept` bool, 3 `marked` bool, 4 `why` text |
| 41 | `read-markers` | 1 `on` bool | 2 `on` bool |
| 42 | `invite` | 1 `address` text, 2 `name` text, 3 `hosts_only` bool, 4 `no_introductions` bool, 5 `meant_for` text, 6 `suite` uint | 2 `code` text, 3 `suite` uint |
| 43 | `accept` | 1 `code` text, 2 `name` text, 3 `via` text, 4 `hosts_only` bool, 5 `no_introductions` bool, 6 `for` ref | 2 `name` text, 3 `recovery_of` bytes, 4 `again` bool, 5 `own` bool, 6 `suggested` text, 7 `same_name` [*same name*] |
| 44 | `invitations` | 1 `after` uint, 2 `limit` uint | 2 `invitations` [*invitation*], 3 `more` bool, 4 `next` uint |
| 45 | `cancel-invitation` | 1 `id` ref |  |
| 46 | `introductions` | 1 `after` uint, 2 `limit` uint | 2 `introductions` [*introduction*], 3 `more` bool, 4 `next` uint, 5 `requests` [*introduction request*] |
| 47 | `introduce` | 1 `who` ref, 2 `to` ref, 3 `note` text, 4 `name` text |  |
| 48 | `introduction-accept` | 1 `id` ref | 2 `name` text, 3 `recovery_of` bytes, 4 `own` bool, 5 `suggested` text, 6 `same_name` [*same name*] |
| 49 | `introduction-decline` | 1 `id` ref |  |
| 50 | `names` | 1 `who` ref, 2 `group` ref, 3 `after` uint, 4 `limit` uint | 2 `asked_as` [*claim*], 3 `contact` bool, 4 `groups` [*seen in*], 5 `identity` bytes, 6 `introduced_as` [*claim*], 7 `met` *met*, 8 `name` text, 9 `passed_on` [*claim*], 10 `past_names` [*past name*], 11 `petname` text, 12 `public_name` text, 13 `self_given` text, 14 `more` bool, 15 `next` uint |
| 51 | `contact-move` | 1 `who` ref, 2 `suite` uint | 2 `space` bytes, 3 `sent` bool |
| 52 | `basic-nodes` | 1 `space` ref, 2 `kind` bytes, 3 `after` uint, 4 `limit` uint | 2 `nodes` [*basic node*], 3 `more` bool, 4 `next` uint |
| 53 | `basic-set` | 1 `space` ref, 2 `kind` bytes, 3 `node` bytes, 4 `parent` bytes, 5 `fields` [*basic field*], 6 `text` text, 7 `reply_to` bytes | 2 `node` bytes, 3 `message` bytes |
| 54 | `basic-delete` | 1 `space` ref, 2 `node` bytes |  |

### 70–99: Groups

| # | Request | Arguments | Reply |
|---|---|---|---|
| 70 | `groups` | 1 `after` uint, 2 `limit` uint | 2 `groups` [*group*], 3 `offers` [*offer*], 4 `more` bool, 5 `next` uint, 6 `rejoin` [*rejoin*] |
| 71 | `group-create` | 1 `name` text, 2 `people` [ref], 3 `for_call` bool, 4 `history` bool (no longer used), 5 `reach` bool, 6 `suite` uint | 2 `group` bytes, 3 `name` text, 4 `same_name` [*same name*], 5 `shared` bool, 6 `waiting` bool, 7 `suite` uint |
| 72 | `group-join` | 1 `group` ref, 2 `reach` bool | 2 `group` bytes, 3 `name` text, 4 `shared` bool, 5 `waiting` bool |
| 73 | `group-decline` | 1 `group` ref |  |
| 74 | `group-leave` | 1 `group` ref, 2 `admins` [ref], 3 `anyway` bool | 2 `admins` [text] |
| 75 | `group-reach` | 1 `group` ref, 2 `share` bool, 3 `host` text | 2 `shared` bool, 3 `waiting` bool, 4 `taken_out` bool |
| 76 | `group-add` | 1 `group` ref, 2 `people` [ref], 3 `shown` text | 2 `same_name` [*same name*] |
| 77 | `group-remove` | 1 `group` ref, 2 `who` ref | 2 `group` bytes, 3 `left_out` [bytes], 4 `was` bytes |
| 78 | `group-members` | 1 `group` ref, 2 `after` uint, 3 `limit` uint | 2 `group` bytes, 3 `members` [*member*], 4 `name` text, 5 `more` bool, 6 `next` uint |
| 79 | `group-set` | 1 `group` ref, 2 `name` text, 3 `introductions` bool, 4 `for_call` bool, 5 `introduce_unasked` bool |  |
| 80 | `group-member` | 1 `group` ref, 2 `who` ref, 3 `shown` text, 4 `introduce` bool |  |
| 81 | `group-connect` | 1 `group` ref, 2 `who` ref, 3 `note` text, 4 `via` ref | 2 `asked` bool |
| 82 | `group-role` | 1 `group` ref, 2 `who` ref, 3 `role` text | 2 `group` bytes, 3 `was` bytes |
| 83 | `group-post-again` | 1 `group` ref | 2 `posted` uint |
| 84 | `group-moved-seen` | 1 `group` ref |  |
| 85 | `group-confirm-move` | 1 `group` ref, 2 `moves` [bytes], 3 `to` [bytes] | 2 `kept` uint |
| 86 | `group-leaving` | 1 `group` ref | 2 `admins` [text], 3 `choose_admin` bool, 4 `group` bytes, 5 `name` text, 6 `relayed_for` [*relayed for*] |
| 87 | `group-rejoin` | 1 `group` ref | 2 `group` bytes, 3 `name` text, 4 `same_name` [*same name*], 5 `shared` bool, 6 `waiting` bool, 7 `suite` uint |
| 88 | `locked-out` | 1 `space` ref | 2 `notices` [*locked out notice*], 3 `you` [*locked out*] |
| 89 | `refresh` | 1 `space` ref | 2 `epoch` bytes, 3 `left_out` [text], 4 `space` bytes |
| 90 | `group-refused-seen` | 1 `group` ref |  |
| 91 | `group-move` | 1 `group` ref, 2 `suite` uint | 2 `group` bytes, 3 `was` bytes |
| 92 | `group-hand-on` | 1 `group` ref, 2 `who` ref, 3 `ask` bool |  |
| 93 | `group-take-on` | 1 `group` ref, 2 `yes` bool |  |
| 94 | `group-start-fresh` | 1 `group` ref | 2 `group` bytes |

### 100–119: Calls and the clipboard

| # | Request | Arguments | Reply |
|---|---|---|---|
| 100 | `call` |  | 2 `call` *call*, 3 `ended` *call ended* |
| 101 | `call-start` | 1 `who` ref, 2 `group` ref, 3 `formats` [bytes], 4 `format_names` [text], 5 `ring` [ref] |  |
| 102 | `call-answer` | 1 `formats` [bytes], 2 `format_names` [text], 3 `reach` bool, 4 `join` bool |  |
| 103 | `call-end` |  |  |
| 104 | `call-media` |  |  |
| 105 | `clip-copy` | 1 `text` text | 2 `devices` uint |
| 106 | `clip` |  | 2 `from` text, 3 `here` bool, 4 `seconds` uint, 5 `text` text |

### 120–149: The one folder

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
| 132 | `conflicts` | 1 `after` uint, 2 `limit` uint | 2 `conflicts` [*conflict*], 3 `more` bool, 4 `next` uint |
| 133 | `history` | 1 `path` text, 2 `after` uint, 3 `limit` uint | 2 `path` text, 3 `versions` [*version*], 4 `more` bool, 5 `next` uint |
| 134 | `restore` | 1 `path` text, 2 `version` uint | 2 `path` text, 3 `version` uint |
| 135 | `pin` † | 1 `path` text | 2 `on_demand` bool, 3 `path` text |
| 136 | `unpin` † | 1 `path` text | 2 `on_demand` bool, 3 `path` text |
| 137 | `retention` † | 1 `mode` text | 2 `retention` text |
| 138 | `keep-old` | 1 `keep` text, 2 `space` ref | 2 `keep` text |
| 139 | `free-space` † | 1 `dry_run` bool, 2 `unnamed` bool, 3 `delete` bool | 2 `bytes` uint, 3 `deleted` bool, 4 `left` uint, 5 `objects` uint, 6 `only_here` *only here*, 7 `unchecked` bool, 8 `unsure` [text] |
| 140 | `space-usage` | 1 `after` uint, 2 `limit` uint | 2 `spaces` [*space usage*], 3 `more` bool, 4 `next` uint |
| 141 | `history-empty` | 1 `space` ref | 2 `bytes` uint, 3 `left` uint, 4 `objects` uint |
| 142 | `light` † | 1 `space` ref, 2 `on` bool | 2 `space` bytes, 3 `light` bool, 4 `started` bool, 5 `checkpoint` bytes, 6 `entries` uint, 7 `skeletons` uint, 8 `by_id` uint, 9 `bytes` uint, 10 `stale` text, 11 `fetching` bool, 12 `full_holders` [text], 13 `no_full_holder` bool |

### 150–179: Guardians and recovery

| # | Request | Arguments | Reply |
|---|---|---|---|
| 150 | `guardians` |  | 2 `asked` [text], 3 `changes` [*guardian change*], 4 `copy_full` [text], 5 `data` bool, 6 `delay` uint, 7 `delay_text` text, 8 `frozen` bool, 9 `guardians` uint, 10 `names` [text], 11 `ready` [text], 12 `recoveries` [*recovery*], 13 `threshold` uint, 14 `asked_ids` [bytes], 15 `ready_ids` [bytes], 16 `ids` [bytes] |
| 151 | `guardians-set` | 1 `who` [ref] (none: a change back to naming no guardians, whose field 8 names the current root; refused while the identity is contested or frozen; D271), 2 `threshold` uint, 3 `delay` uint, 4 `words` text | 2 `delay` uint, 3 `delay_text` text, 4 `names` [text], 5 `pending` bool, 6 `threshold` uint |
| 152 | `guardians-object` | 1 `fingerprint` text |  |
| 153 | `guardians-ask` | 1 `who` ref | 2 `name` text |
| 154 | `guarding` |  | 2 `accepted` [text], 3 `asked` [text], 4 `guarding` [*guarded*], 5 `named_in_change` [text], 6 `now_ms` uint, 7 `no_longer_needed` [*no longer needed*], 8 `lost_held` [text], 9 `lost_held_words` text, 10 `asked_ids` [bytes] |
| 155 | `guarding-invite` | 1 `who` ref, 2 `at` text | 2 `code` text, 3 `name` text |
| 156 | `guarding-accept` | 1 `who` ref | 2 `already` bool, 3 `name` text, 4 `persona` bytes |
| 157 | `guarding-confirm-change` | 1 `who` ref, 2 `fingerprint` text, 3 `understood` bool | 2 `accepted` [text], 3 `asked` [text], 4 `guarding` [*guarded*], 5 `named_in_change` [text], 6 `now_ms` uint, 7 `no_longer_needed` [*no longer needed*], 8 `lost_held` [text], 9 `lost_held_words` text, 10 `asked_ids` [bytes] |
| 158 | `guarding-never` | 1 `who` ref, 2 `fingerprint` text | 2 `accepted` [text], 3 `asked` [text], 4 `guarding` [*guarded*], 5 `named_in_change` [text], 6 `now_ms` uint, 7 `no_longer_needed` [*no longer needed*], 8 `lost_held` [text], 9 `lost_held_words` text, 10 `asked_ids` [bytes] |
| 159 | `guarding-caution` | 1 `who` ref | 2 `caution` text, 3 `name` text |
| 160 | `guarding-endorse` | 1 `who` ref, 2 `fingerprint` text, 3 `understood` bool | 2 `accepted` [text], 3 `asked` [text], 4 `guarding` [*guarded*], 5 `named_in_change` [text], 6 `now_ms` uint, 7 `no_longer_needed` [*no longer needed*], 8 `lost_held` [text], 9 `lost_held_words` text, 10 `asked_ids` [bytes] |
| 161 | `guarding-confirm` | 1 `who` ref, 2 `fingerprint` text, 3 `understood` bool | 2 `accepted` [text], 3 `asked` [text], 4 `guarding` [*guarded*], 5 `named_in_change` [text], 6 `now_ms` uint, 7 `no_longer_needed` [*no longer needed*], 8 `lost_held` [text], 9 `lost_held_words` text, 10 `asked_ids` [bytes] |
| 162 | `recover` |  | 2 `asked` bool, 3 `confirmed` uint, 4 `endorsed` uint, 5 `fingerprint` text, 6 `guardians` uint, 7 `held` uint, 8 `helper` bool, 9 `identity` bytes, 10 `in_effect` bool, 11 `lost_at` uint (no longer used), 12 `lost_devices` [*lost device*], 13 `pair_again` [*pair again*], 14 `proposed` uint, 15 `successions` [*succession*] (no longer used), 16 `threshold` uint, 17 `under_way` bool, 18 `finished` bool, 19 `words` text, 20 `kept_changes` [*kept change*], 21 `not_heard` [text], 22 `confirm_from_ms` uint, 23 `now_ms` uint, 24 `set_aside` [uint], 25 `no_longer_had` [bytes], 26 `still_had` [bytes], 27 `restored` bool |
| 163 | `recover-start` | 1 `code` text, 2 `identity` ref | 2 `fingerprint` text, 3 `identity` bytes |
| 164 | `recover-invite` | 1 `at` text | 2 `code` text, 3 `fingerprint` text |
| 165 | `recover-keep-succession` † (no longer answered) | 1 `id` text, 2 `keep` bool | 2 `answered` uint, 3 `kept` bool |
| 166 | `recover-lost-at` † (no longer answered) | 1 `lost_at` uint | 2 `lost_devices` [*lost device*] |
| 167 | `recover-cancel` |  | 2 `fingerprint` text |
| 168 | `recover-finish` | 1 `without_account` bool, 2 `lost_at` uint (no longer used) | 2 `account` bool, 3 `lost_devices` [*lost device*], 4 `pair_again` [*pair again*], 5 `words` text, 6 `not_heard` [text] |
| 169 | `keep-work` † (no longer answered) | 1 `name` text, 2 `up_to` text | 2 `kept` uint, 3 `set_aside` [*set aside*] |
| 170 | `recovery-check` | 1 `words` text |  |
| 171 | `recovery-sheet` |  | 2 `hosts` [*host*] |
| 172 | `restore-from-host` | 1 `words` text, 2 `at` text, 3 `key` text, 4 `key` bytes (no longer used) | 2 `at` text |
| 173 | `recover-undo` | 1 `to` bytes | 2 `group` bytes, 3 `kept_changes` [*kept change*] |
| 174 | `recover-kept-seen` | 1 `to` [bytes] | 2 `kept_changes` [*kept change*] |
| 175 | `recover-stop-waiting` | 1 `all` bool, 2 `who` ref | 2 `not_heard` [text], 3 `stopped` [text] |
| 176 | `recover-words-written` |  |  |
| 177 | `review` | 1 `after` uint, 2 `limit` uint | 2 `spaces` [*review*], 3 `more` bool, 4 `next` uint |
| 178 | `review-keep` | 1 `space` ref, 2 `not_me` [bytes] | 2 `kept` uint |
| 179 | `recover-steps` | 1 `step` uint, 2 `set_aside` bool, 3 `device` bytes, 4 `had` bool | 2 `set_aside` [uint], 3 `no_longer_had` [bytes], 4 `still_had` [bytes] |

### 180–199: Networks, hosts and peers

| # | Request | Arguments | Reply |
|---|---|---|---|
| 180 | `router` | 1 `on` bool, 2 `this_device` bool | 2 `error` text, 3 `everywhere` bool, 4 `external` text, 5 `named` [text], 6 `network` *network*, 7 `on` bool, 8 `protocol` text, 9 `seconds_left` uint, 10 `this_device` bool |
| 181 | `bluetooth` | 1 `mode` text | 2 `available` bool, 3 `channels_in` uint, 4 `error` text, 5 `mode` text, 6 `on` bool, 7 `psm` uint, 8 `radio` text, 9 `recognized` uint, 10 `seen` uint, 11 `why_not` text, 12 `windows` uint, 13 `too_old` bool |
| 182 | `network` | 1 `mine` bool, 2 `name` text | 2 `answered` bool, 3 `ask` bool, 4 `known` bool, 5 `mine` bool, 6 `name` text, 7 `router` text, 8 `routers` bool |
| 183 | `host` † | 1 `addresses` [text] | 2 `hosts` [*host*], 3 `warnings` [text] |
| 184 | `host-off` † |  | 2 `hosts` [*host*] |
| 185 | `peer-add` † | 1 `addr` text | 2 `addr` text |
| 186 | `peer-remove` † | 1 `addr` text |  |
| 187 | `peer-list` † | 1 `after` uint, 2 `limit` uint | 2 `peers` [*peer*], 3 `more` bool, 4 `next` uint |
| 188 | `host-offer` | 1 `who` ref, 2 `devices` [text], 3 `envelopes` uint, 4 `relay_mb` uint | 2 `devices` [text], 3 `sees` text, 4 `on` [*hostable*] |
| 189 | `host-accept` | 1 `who` ref | 2 `sees` text |
| 190 | `host-end` | 1 `who` ref | 2 `ended` bool |
| 191 | `hosting` |  | 2 `can` [text], 3 `hosting` [*hosting*], 4 `why_not` text, 5 `devices` [*hostable*] |

### 200–219: Inspection and measuring

| # | Request | Arguments | Reply |
|---|---|---|---|
| 200 | `inspect-on` † | 1 `minutes` uint | 2 `token` bytes, 3 `until` uint |
| 201 | `inspect-off` † |  | 2 `was_on` bool |
| 202 | `inspect` † | 1 `token` ref, 2 `after` uint, 3 `limit` uint | 2 `device` *this device*, 3 `identity` *identity*, 4 `others` [*other log*], 5 `spaces` [*space held*], 6 `store` *store*, 7 `version` text, 8 `more` bool, 9 `next` uint |
| 203 | `inspect-identity` † | 1 `token` ref, 2 `who` ref, 3 `entry` ref, 4 `path` [int or text], 5 `value_bytes` uint, 6 `items` uint, 7 `after` uint, 8 `limit` uint | 2 `attached` [*attached log*], 3 `entries` [*identity entry*], 4 `id` bytes, 5 `stalled` [bytes], 6 `value` *value*, 7 `more` bool, 8 `next` uint |
| 204 | `inspect-space` † | 1 `token` ref, 2 `space` ref, 3 `value_bytes` uint, 4 `items` uint, 5 `after` uint, 6 `limit` uint | 2 `account` bool, 3 `bytes` uint, 4 `conflicts` uint, 5 `created` uint, 6 `creator` bytes, 7 `current_epoch` bytes, 8 `entries` uint, 9 `epochs` [*epoch*], 10 `files` bool, 11 `heads` [bytes], 12 `id` bytes, 13 `kinds` [*kind count*], 14 `label` text, 15 `members` [*space member*], 16 `my_role` uint, 17 `nodes` uint, 18 `opened` bool, 19 `owner` bytes, 20 `pending` uint, 21 `policy` *policy* (no longer used), 22 `profile` kind, 23 `reach` [*reach node*], 24 `rejected` uint, 25 `root` *root*, 26 `sealed` uint, 27 `stats` *stats*, 28 `successor` bytes, 29 `unwitnessed` uint, 30 `valid` uint, 31 `more` bool, 32 `next` uint |
| 205 | `inspect-entries` † | 1 `token` ref, 2 `space` ref, 3 `view` text, 4 `offset` uint (no longer used), 5 `count` uint (no longer used), 6 `after` uint, 7 `limit` uint | 2 `entries` [*entry*], 3 `offset` uint (no longer used), 4 `pending` uint, 5 `total` uint, 6 `more` bool, 7 `next` uint |
| 206 | `inspect-entry` † | 1 `token` ref, 2 `space` ref, 3 `entry` ref, 4 `sealed_id` ref, 5 `path` [int or text], 6 `value_bytes` uint, 7 `items` uint, 8 `after` uint, 9 `limit` uint | 2 `accepted` bool, 3 `children` [bytes], 4 `entry` bytes, 5 `header` *value*, 6 `ops` [*op*], 7 `position` uint, 8 `sealed` *value*, 9 `sealed_id` bytes, 10 `signatures` [*signature*], 11 `valid` bool, 12 `weigh` *weight*, 13 `value` *value*, 14 `more` bool, 15 `next` uint |
| 207 | `inspect-nodes` † | 1 `token` ref, 2 `space` ref, 3 `kind` kind, 4 `parent` ref, 5 `offset` uint (no longer used), 6 `count` uint (no longer used), 7 `after` uint, 8 `limit` uint | 2 `nodes` [*node*], 3 `offset` uint (no longer used), 4 `total` uint, 5 `more` bool, 6 `next` uint |
| 208 | `inspect-node` † | 1 `token` ref, 2 `space` ref, 3 `node` ref, 4 `path` [int or text], 5 `value_bytes` uint, 6 `items` uint, 7 `after` uint, 8 `limit` uint | 2 `bytes` uint, 3 `children` uint, 4 `created` uint, 5 `created_in` bytes, 6 `creator` bytes, 7 `delete_conflict` bool, 8 `deleted` bool, 9 `fields` [[uint]], 10 `history` [*node history*], 11 `id` bytes, 12 `kind` kind, 13 `name` text, 14 `parent` bytes, 15 `position` uint, 16 `special` text, 17 `values` [*node field*], 18 `value` *value*, 19 `more` bool, 20 `next` uint |
| 209 | `debug-tree` † | 1 `after` uint, 2 `limit` uint | 2 `deleted` uint, 3 `epoch` bytes, 4 `heads` bytes, 5 `items` [*tree item*], 6 `mounted` bool, 7 `pending` bool, 8 `settle` uint, 9 `state` bytes, 10 `stuck` [*stuck item*], 11 `unshown` [*unshown node*], 12 `more` bool, 13 `next` uint |
| 210 | `speedtest` † | 1 `device` ref | 2 `device` text, 3 `ms` uint, 4 `receive` uint, 5 `received_bytes` uint, 6 `rtt_median_us` uint, 7 `rtt_min_us` uint, 8 `send` uint, 9 `sent_bytes` uint |

### 220–239: Applications

| # | Request | Arguments | Reply |
|---|---|---|---|
| 220 | `app-questions` | 1 `after` uint, 2 `limit` uint | 2 `questions` [*app question*], 3 `more` bool, 4 `next` uint |
| 221 | `app-answer` | 1 `id` uint, 2 `yes` bool, 3 `people` [ref], 4 `role` text, 5 `space` ref |  |
| 222 | `approvals` | 1 `after` uint, 2 `limit` uint | 2 `approvals` [*approval*], 3 `more` bool, 4 `next` uint |
| 223 | `approval-revoke` | 1 `id` ref |  |
| 224 | `app-offers` | 1 `after` uint, 2 `limit` uint | 2 `offers` [*app offer*], 3 `more` bool, 4 `next` uint |
| 225 | `app-join` | 1 `space` ref, 2 `reach` bool | 2 `space` bytes, 3 `name` text, 4 `shared` bool, 5 `waiting` bool |
| 226 | `wake` |  | 2 `checking` uint |
| 227 | `deleted` | 1 `path` text, 2 `after` uint, 3 `limit` uint, 4 `hidden` bool | 2 `files` [*deleted file*], 3 `path` text, 4 `more` bool, 5 `next` uint |
| 228 | `undelete` | 1 `path` text, 2 `id` ref | 2 `id` bytes, 3 `path` text |
| 229 | `journal-replace` |  | 2 `journal` bytes |
| 230 | `app-decline` | 1 `space` ref |  |
| 231 | `group-not-added-seen` | 1 `group` ref |  |

### What the program says

What the service's program writes when asked with an option, numbered as a
reply is.

| Asked | Reply |
|---|---|
| `--store` | 2 `holds` *data held*, 3 `refusal` text, 4 `store` text, 5 `written_by` text |
| `--clear` |  |

### What an error says

The fields an error's reply may carry after key 1, numbered as a reply's
fields are: 2 `at` uint, 3 `id` bytes. Error 4 to a paged request has `at`,
and `id` where its records have one; no other error has any.

### Records

The records that replies hold. A record's fields are numbered from 1.

| Record | Fields |
|---|---|
| *app offer* | 1 `application` text, 2 `from` text, 3 `name` text, 4 `sentence` text, 5 `space` bytes |
| *app question* | 1 `asks` text, 2 `id` uint, 3 `name` text, 4 `program` text, 5 `role` text, 6 `what` text, 7 `spaces` [*app space*], 8 `space_name` text |
| *app space* | 1 `name` text, 2 `space` bytes |
| *approval* | 1 `change` bool, 2 `covers` text, 3 `device` text, 4 `family` bytes (no longer used), 5 `id` bytes, 6 `name` text, 7 `program` text, 8 `revoked` bool, 9 `this_device` bool, 10 `space` bytes |
| *attached log* | 1 `bytes` uint, 2 `entries` uint, 3 `id` bytes |
| *attachment* | 1 `name` text, 2 `size` uint, 3 `type` text |
| *bluetooth* | 1 `available` bool, 2 `channels_in` uint, 3 `error` text, 4 `mode` text, 5 `on` bool, 6 `psm` uint, 7 `radio` text, 8 `recognized` uint, 9 `seen` uint, 10 `why_not` text, 11 `windows` uint, 12 `too_old` bool |
| *call* | 1 `frames` *frames*, 2 `group` bytes, 3 `id` bytes, 4 `linked` uint, 5 `name` text, 6 `offered` [bytes], 7 `people` uint, 8 `picture` text, 9 `seconds` uint, 10 `state` text, 11 `taken` [bytes], 12 `who` bytes, 13 `voices` [*voice*], 14 `they_take` [bytes], 15 `camera` bool, 16 `caller` *member*, 17 `admins` [*member*], 18 `joins` bool, 19 `reach` *group reach*, 20 `for_call` bool |
| *call ended* | 1 `group` bytes, 2 `how` text, 3 `id` bytes, 4 `name` text, 5 `who` bytes, 6 `at` uint |
| *claim* | 1 `by` text, 2 `by_id` bytes, 3 `name` text |
| *conditions* | 1 `helps` bool, 2 `metered` bool, 3 `plugged_in` bool |
| *conflict* | 1 `copies` [text], 2 `delete_conflict` bool, 3 `path` text, 4 `versions` [*version*] |
| *contact* | 1 `category` text, 2 `connected` bool, 3 `identity` bytes, 4 `introductions` bool, 5 `met` *met*, 6 `name` text, 7 `nearby` bool, 8 `own` bool, 9 `picture` text, 10 `recovered` text, 11 `refused` bool, 12 `relayed` bool, 13 `suggested` text, 14 `trusted` bool, 15 `recovered_seen` uint, 16 `recovered_new_guardians` bool, 17 `recovered_delay` uint, 18 `unreadable` text, 19 `public_name` text, 20 `same_name` [*same name*], 21 `untrusted` text, 22 `contested` bool, 23 `frozen` bool, 24 `not_contact` bool, 25 `seen_in` [*seen in*], 26 `introduced` [*met*], 27 `heard` [*past name*], 28 `met_device_removed` bool, 29 `suite` uint, 30 `unreached` bool, 31 `added_by` text, 32 `old_devices` bool, 33 `move_to` uint |
| *contact reach* | 1 `named` [text], 2 `said_no` bool, 3 `shared` bool, 4 `waiting` bool |
| *contact's device* | 1 `addr` text, 2 `bytes_received` uint, 3 `bytes_sent` uint, 4 `carrier` text, 5 `heard_ms_ago` uint, 6 `kept_in_touch` bool, 7 `key` bytes, 8 `online` bool, 9 `open_for_s` uint, 10 `opened_by` text, 11 `packets_dropped` uint, 12 `packets_lost` uint, 13 `route` text, 14 `rtt_ms` uint, 15 `they_see_you_at` text, 16 `through` text, 17 `unreadable` *unreadable*, 18 `kept_alive_s` uint, 19 `path` *known path*, 20 `neighbour` bool |
| *conversation* | 1 `connected` bool, 2 `id` bytes, 3 `introductions` bool, 4 `last` *last message*, 5 `name` text, 6 `nearby` bool, 7 `own` bool, 8 `picture` text, 9 `reach` *contact reach*, 10 `relayed` bool, 11 `suggested` text, 12 `trusted` bool, 13 `unread` uint, 14 `untrusted` text, 15 `contested` bool, 16 `frozen` bool |
| *conversation part* | 1 `space` bytes, 2 `suite` uint, 3 `first` bytes, 4 `cut` uint |
| *copies* | 1 `blobs` uint, 2 `count` uint, 3 `eligible` uint, 4 `holders` [*holder*], 5 `interval_ms` uint, 6 `now` uint, 7 `older_than_ms` uint |
| *basic field* | 1 `key` uint, 2 `value` bytes |
| *basic node* | 1 `id` bytes, 2 `parent` bytes, 3 `author` bytes, 4 `mine` bool, 5 `fields` [*basic field*] |
| *carried work* | 1 `group` bytes, 2 `name` text, 3 `messages` [bytes], 4 `other` uint |
| *data held* | 1 `bytes` uint, 2 `identity` bool, 3 `local` uint, 4 `local_bytes` uint, 5 `objects` uint, 6 `other` bool, 7 `spaces` uint, 8 `unsaved` uint, 9 `unsaved_bytes` uint |
| *deleted file* | 1 `by` text, 2 `folder` bool, 3 `id` bytes, 4 `mine` bool, 5 `name` text, 6 `size` uint, 7 `time` uint |
| *device* | 1 `addr` text, 2 `carrier` text, 3 `fetch` *fetch*, 4 `key` bytes, 5 `name` text, 6 `online` bool, 7 `power` text, 8 `this` bool, 9 `through` text, 10 `unreadable` *unreadable*, 11 `dials` uint, 12 `redial_s` uint, 13 `old_software` bool |
| *encryption key* | 1 `entry` bytes, 2 `len` uint, 3 `x25519` bytes |
| *endpoint* | 1 `endpoint` text, 2 `local` bool, 3 `tried` bool, 4 `why_not` text |
| *entry* | 1 `accepted` bool, 2 `author` bytes, 3 `author_ok` bool, 4 `bytes` uint, 5 `entry` bytes, 6 `epoch` bytes, 7 `genesis` bool, 8 `open_key` bool, 9 `parents` [bytes], 10 `position` uint, 11 `sealed_id` bytes, 12 `signer` bytes, 13 `starts_epoch` bool, 14 `time` uint, 15 `unwitnessed` bool, 16 `valid` bool, 17 `weigh` *weight*, 18 `wraps` uint |
| *epoch* | 1 `entries` uint, 2 `held` bool, 3 `id` bytes, 4 `started_by` *started by* |
| *fetch* | 1 `latency_ms` uint, 2 `rate` uint, 3 `received` uint, 4 `replies` uint |
| *file* | 1 `added_by` text, 2 `category` bool, 3 `folder` bool, 4 `mine` bool, 5 `name` text, 6 `size` uint, 7 `time` uint, 8 `versions` uint, 9 `who` bytes, 10 `group` bytes, 11 `carried` bool |
| *frames* | 1 `in` uint, 2 `new` uint |
| *frozen member* | 1 `added` [text], 2 `id` bytes, 3 `name` text, 4 `owner` bool |
| *group* | 1 `admin` bool, 2 `did_not_stand` [bytes], 3 `did_not_stand_changes` [*group change*], 4 `ended` text, 5 `group` bytes, 6 `held_back` uint, 7 `introductions` bool, 8 `last` *last message*, 9 `members` uint, 10 `moved` *group change*, 11 `name` text, 12 `not_posted` uint, 13 `public` bool (no longer used), 14 `reach` *group reach*, 15 `role` text, 16 `unread` uint, 17 `was` bytes, 18 `confirm` [bytes], 19 `to_confirm` [*group change*], 20 `for_call` bool, 21 `last_call` *call ended*, 22 `frozen` [*frozen member*], 23 `refused` uint, 24 `moved_by_frozen` bool, 25 `carried_by` text, 26 `refused_added` uint, 27 `introduce_unasked` bool, 28 `suite` uint, 29 `move_to` uint, 30 `not_added` [text], 31 `not_added_ids` [bytes], 32 `take_on` text, 33 `asked_take_on` [text], 34 `asked_take_on_ids` [bytes] |
| *group change* | 1 `at` uint, 2 `by` text, 3 `group` bytes, 4 `roles` [*role change*], 5 `seen` uint, 6 `taken_out` [text], 7 `device` text, 8 `to` bytes, 9 `lost` bool, 10 `fresh` bool |
| *group reach* | 1 `added` [text], 2 `ask` bool, 3 `public` bool (no longer used), 4 `said_no` bool, 5 `set` bool, 6 `shared` bool, 7 `waiting` bool, 8 `what` [text], 9 `who` [text], 10 `named` [text] (no longer used) |
| *group shown* | 1 `group` bytes, 2 `name` text, 3 `what` [text] |
| *guarded* | 1 `account_copy` bool, 2 `changes` [*guardian change*], 3 `delay` uint, 4 `delay_text` text, 5 `guardians` uint, 6 `helpers` uint, 7 `id` bytes, 8 `name` text, 9 `never` [text], 10 `persona` bytes, 11 `persona_at` text, 12 `recoveries` [*recovery*], 13 `threshold` uint, 14 `waiting` uint, 15 `warning` text, 16 `persona_devices` uint |
| *guardian change* | 1 `caution` text, 2 `confirm_delay` uint, 3 `confirm_delay_text` text, 4 `confirm_from_ms` uint, 5 `confirmed` uint, 6 `confirmed_by_me` bool, 7 `delay` uint, 8 `delay_text` text, 9 `fingerprint` text, 10 `guardians` uint, 11 `id` bytes, 12 `in_effect` bool, 13 `names` [text], 14 `needed` uint, 15 `never` bool, 16 `objected` bool, 17 `threshold` uint, 18 `waits_until_ms` uint, 19 `device` text |
| *holder* | 1 `checking` bool, 2 `counted` bool, 3 `key` bytes, 4 `last_check` uint, 5 `last_fail` uint, 6 `last_pass` uint, 7 `missed` uint, 8 `name` text, 9 `online` bool, 10 `reason` text, 11 `state` text, 12 `this` bool |
| *host* | 1 `addresses` [text], 2 `key` text (no longer used), 3 `name` text, 4 `key` bytes |
| *hostable* | 1 `name` text, 2 `outside` bool, 3 `sees` text, 4 `services` [text] |
| *hosting* | 1 `accepted` bool, 2 `devices` [text], 3 `ended` bool, 4 `envelopes` uint, 5 `mine` bool, 6 `name` text, 7 `relay_bytes` uint, 8 `sees` text, 9 `waiting` uint, 10 `who` bytes, 11 `serving` [*hostable*], 12 `offered_at` uint, 13 `after` bytes, 14 `accepted_at` uint, 15 `ended_at` uint, 16 `ended_by` bytes, 17 `declined` bool |
| *identity* | 1 `bytes` uint, 2 `contested` bool, 3 `encryption_key` *encryption key*, 4 `encryption_keys_held` uint, 5 `entries` uint, 6 `frozen` bool, 7 `heads` [bytes], 8 `id` bytes, 9 `keys` [*key*], 10 `recovery_policies` uint, 11 `removed` [bytes] |
| *identity entry* | 1 `body` uint, 2 `bytes` uint, 3 `header` *value*, 4 `id` bytes, 5 `in_effect` bool, 6 `ops` [*op*], 7 `parents` [bytes], 8 `signatures` uint, 9 `signer` bytes, 10 `signer_power` text, 11 `valid` bool |
| *inspection* | 1 `on` bool, 2 `until` uint |
| *introduction* | 1 `from` text, 2 `group` text, 3 `id` bytes, 4 `kind` text, 5 `name` text, 6 `note` text, 7 `self_given` text, 8 `same_name` [*same name*], 9 `contact` bool, 10 `contact_name` text, 11 `contact_own` bool |
| *introduction request* | 1 `from` text, 2 `group` text, 3 `id` bytes, 4 `asked_for` text, 5 `identity` bytes, 6 `name` text, 7 `own` bool, 8 `contact` bool, 9 `note` text, 10 `same_name` [*same name*], 11 `introduced` bool, 12 `refused` bool |
| *invitation* | 1 `cancelled` bool, 2 `expired` bool, 3 `hosts_only` bool, 4 `id` bytes, 5 `made` uint, 6 `name` text, 7 `outstanding` bool, 8 `used` uint, 9 `uses` uint, always 1: an invitation is used once ([D125](decisions.md#d125-an-invitation-is-used-once)), 10 `meant_for` text |
| *kept change* | 1 `at` uint, 2 `by` text, 3 `can_undo` bool, 4 `device` text, 5 `group` bytes, 6 `handed_to` text, 7 `name` text, 8 `roles` [*role change*], 9 `taken_out` [text], 10 `to` bytes, 11 `undo` text, 12 `undone` bytes |
| *key* | 1 `added_in` bytes, 2 `key` bytes, 3 `link_key` *link key*, 4 `name` text, 5 `power` text, 6 `recovery_key` uint, 7 `this_device` bool |
| *kind count* | 1 `bytes` uint, 2 `conflicts` uint, 3 `deleted` uint, 4 `kind` kind, 5 `nodes` uint |
| *known path* | 1 `addr` text, 2 `checking` bool, 3 `confirmed_s_ago` uint, 4 `misses` uint, 5 `next_check_s` uint, 6 `probes` uint, 7 `wait_s` uint |
| *last message* | 1 `from` text, 2 `mine` bool, 3 `text` text, 4 `time` uint, 5 `author` bytes |
| *link key* | 1 `len` uint, 2 `x25519` bytes |
| *locked out* | 1 `epoch` bytes, 2 `name` text, 3 `since` uint, 4 `space` bytes |
| *locked out notice* | 1 `contested` bool, 2 `current` bool, 3 `epoch` bytes, 4 `frozen` bool, 5 `identity` bytes, 6 `may_rotate` bool, 7 `name` text, 8 `owner` bool, 9 `said_at` uint, 10 `space` bytes, 11 `space_name` text, 12 `started_at` uint, 13 `started_by` bytes, 14 `started_by_name` text, 15 `why_not` text |
| *lost device* | 1 `key` bytes, 2 `name` text, 3 `set_aside` uint |
| *member* | 1 `contact` bool, 2 `id` bytes, 3 `introduce` bool, 4 `left` bool, 5 `name` text, 6 `own` bool, 7 `picture` text, 8 `role` text, 9 `shown` text, 10 `suggested` text, 11 `taken_out` bool, 12 `you` bool, 13 `reach` text, 14 `reaches_you` bool, 15 `through` text, 16 `same_name` [*same name*], 17 `untrusted` text, 18 `public_name` text, 19 `contested` bool, 20 `frozen` bool |
| *members added* | 1 `members` [text], 2 `name` text, 3 `space` bytes |
| *message* | 1 `attachments` [*attachment*], 2 `edited` bool, 3 `from` text, 4 `id` bytes, 5 `mine` bool, 6 `picture` text, 7 `reactions` [*reaction*], 8 `read_by` uint, 9 `reply_to` bytes, 10 `state` text, 11 `text` text, 12 `time` uint, 13 `carried` bool, 14 `unconfirmed` bool, 15 `not_theirs` bool, 16 `author` bytes |
| *met* | 1 `by` text, 2 `group` text, 3 `how` text, 4 `via` text |
| *nearby* | 1 `they_give_secret` bool, 2 `you_give_secret` bool |
| *network* | 1 `answered` bool, 2 `ask` bool, 3 `known` bool, 4 `mine` bool, 5 `name` text, 6 `router` text, 7 `routers` bool |
| *no longer needed* | 1 `at_ms` uint, 2 `id` bytes, 3 `name` text, 4 `text` text |
| *node* | 1 `bytes` uint, 2 `children` uint, 3 `created` uint, 4 `created_in` bytes, 5 `creator` bytes, 6 `delete_conflict` bool, 7 `deleted` bool, 8 `fields` [[uint]], 9 `id` bytes, 10 `kind` kind, 11 `name` text, 12 `parent` bytes, 13 `position` uint |
| *node field* | 1 `conflict` bool, 2 `k` uint, 3 `values` [*node value*] |
| *node history* | 1 `accepted` bool, 2 `author` bytes, 3 `bytes` uint, 4 `entry` bytes, 5 `index` uint, 6 `op` uint, 7 `time` uint, 8 `valid` bool |
| *node value* | 1 `entry` bytes, 2 `op` uint, 3 `v` *value* |
| *offer* | 1 `from` text, 2 `group` bytes, 3 `members` uint, 4 `name` text, 5 `public` bool (no longer used), 6 `reach` *group reach*, 7 `for_call` bool, 8 `last_call` *call ended*, 9 `handed_on` text, 10 `was` bytes |
| *old versions* | 1 `at` uint, 2 `bytes` uint, 3 `keep` text, 4 `only_here` *only here*, 5 `unchecked` bool |
| *only here* | 1 `bytes` uint, 2 `files` uint |
| *op* | 1 `bytes` uint, 2 `creates` bytes, 3 `index` uint, 4 `kind` kind, 5 `op` *value*, 6 `reach` bool |
| *other log* | 1 `bytes` uint, 2 `entries` uint, 3 `id` bytes, 4 `name` text |
| *pair again* | 1 `key` bytes, 2 `name` text, 3 `back` bool |
| *pairing* | 1 `admin` text, 2 `code` text, 3 `error` text, 4 `state` text, 5 `power` text, 6 `addrs` [text] |
| *past name* | 1 `first_seen` uint, 2 `heard` text, 3 `name` text; 4 retired ([D164](decisions.md#d164-the-people-seen-are-the-persons-in-the-account)); 5 `old_devices` bool |
| *peer* | 1 `addr` text, 2 `device` text |
| *place* | 1 `kind` text, 2 `name` text, 3 `who` bytes, 4 `group` bytes |
| *policy* | 1 `history_shared` bool (no longer used), 2 `public` bool (no longer used), 3 `rotate_after` uint (no longer used) |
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
| *same name* | 1 `group` bytes, 2 `identity` bytes, 3 `introducer` bytes, 4 `name` text, 5 `source` text, 6 `asker` bytes |
| *secrets* | 1 `key_in` text, 2 `why` text, 3 `disk` text, 4 `why_words` text |
| *seen in* | 1 `group` bytes, 2 `group_name` text, 3 `name` text |
| *review* | 1 `space` bytes, 2 `name` text, 3 `group` bool, 4 `latest` [*message*], 5 `held` bool, 6 `who` bytes |
| *set aside* | 1 `entry` bytes, 2 `space` bytes, 3 `time_ms` uint |
| *shape* | 1 `here` bool, 2 `id` bytes, 3 `is` text, 4 `levels` uint, 5 `size` uint |
| *signature* | 1 `key` bytes, 2 `signature` uint (no longer used), 3 `signature` bytes |
| *space* | 1 `entries` uint, 2 `id` bytes, 3 `kind` text, 4 `set_aside` uint, 5 `valid` uint, 6 `locked_out` bytes, 7 `locked_out_since` uint, 8 `name` text, 9 `held` uint, 10 `succeed_without` [text] |
| *space held* | 1 `account` bool, 2 `bytes` uint, 3 `entries` uint, 4 `epochs` uint, 5 `files` bool, 6 `id` bytes, 7 `label` text, 8 `members` uint, 9 `my_role` uint, 10 `nodes` uint, 11 `opened` bool, 12 `pending` uint, 13 `profile` kind, 14 `sealed` uint, 15 `successor` bytes, 16 `valid` uint |
| *space member* | 1 `added_by` bytes, 2 `identity` bytes, 3 `left` bool, 4 `log_held` bool, 5 `name` text, 6 `reach_node` bytes, 7 `role` uint |
| *space usage* | 1 `full` bool, 2 `history_bytes` uint, 3 `history_days` uint, 4 `live_bytes` uint, 5 `log_bytes` uint, 6 `name` text, 7 `retention` text, 8 `space` bytes, 9 `kind` text |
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

### Events and frames

| Stream | 0 | Name | Fields |
|---|---|---|---|
| `watch` | 1 | changed | 1 `seq` uint |
| `watch` | 2 | reached | 1 `identity` bytes, 2 `name` text, 3 `own` bool, 4 `suggested` text, 5 `same_name` [*same name*] |
| `watch` | 3 | new contact | 1 `identity` bytes, 2 `name` text, 3 `suggested` text, 4 `meant_for` text, 5 `own` bool, 6 `same_name` [*same name*] |
| `watch` | 4 | renamed | 1 `identity` bytes, 2 `name` text, 3 `same_name` [*same name*] |
| `watch` | 5 | invitation refused | 1 `identity` bytes, 2 `text` text |
| `watch` | 6 | space key refused | 1 `identity` bytes, 2 `name` text, 3 `device` bytes, 4 `suite` uint |
| `watch` | 7 | moved at once | 1 `identity` bytes, 2 `name` text |
| `call-media` | 1 | audio | 1 `audio` bytes, 3 `from` bytes |
| `call-media` | 2 | frame | 1 `frame` bytes, 2 `format` bytes, 3 `from` bytes, 4 `size` uint |
| `call-media` | 3 | viewport | 1 `width` uint, 2 `height` uint, 3 `from` bytes |
| `call-media` | 4 | level | 1 `level` uint, 3 `from` bytes |
| `call-media` | 5 | asked | 1 `small` bool, 2 `large` bool |
| `call-media` | 6 | key | 3 `from` bytes, 4 `size` uint |
| `call-media` | 7 | camera | 1 `camera` bool |
