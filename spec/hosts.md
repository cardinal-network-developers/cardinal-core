# Hosts

Status: draft. Normative.

Most devices cannot accept incoming connections, and most are asleep most of
the time. A **host** is any device that can listen, and that agreed to help
an identity: by holding small envelopes for it, introducing peers to it,
relaying its traffic, or storing its encrypted data.

A host may be your own desktop, a single-board computer at home, a rented
server, or a friend's machine. Anyone can be a host for anyone who asks.
A host holds only ciphertext, is trusted only to stay available, and can be
replaced without changing anything else. That is the difference between a
host and a provider.

## Grants

A host serves an identity under a **grant**, a signed object whose body is:

| Key | Field | Type |
|---|---|---|
| 0 | kind = 9 | uint |
| 1 | host identity | bytes(32) |
| 2 | served identity | bytes(32) |
| 3 | services | list of uint: 3 mailbox, 4 rendezvous, 5 relay, 6 storage |
| 4 | classes | list of quota classes (below) |
| 5 | storage bytes | uint |
| 6 | retention | uint: days an unfetched envelope or unrenewed storage is kept |
| 7 | endpoints | list of endpoints |
| 8 | host link key | hybrid public key of the serving device |

A **quota class** is `{1: class number, 2: envelopes outstanding per token,
3: deposits per day per token, 4: relay bytes per day per token}`. Class 0
applies to tokens registered without a class.

**A limit left out is no limit, and 0 is a limit of zero.** That holds for
storage bytes (field 5), retention (field 6) and the three limits of a
quota class. So a person's own device granting itself, which keeps what it
holds, leaves fields 5 and 6 out.

An **endpoint** is `{1: carrier, 2: address, 3: port}`. The carrier is 1
for UDP, 2 for TCP, or the 8-byte name of a carrier defined elsewhere
([evolution.md](evolution.md#carriers-are-named-by-hash)), and then that
carrier's document says what the other fields hold. For UDP and TCP the
address is bytes, or a host name as text: 4 bytes are an IPv4 address, 16 an
IPv6 address, and any other length is an address of a network this
specification does not know. Host names are a convenience for hosts on
changing addresses; a host name that stops resolving costs reachability,
never identity.

A device skips an endpoint it cannot use, whether for its carrier or for its
address, and uses the others beside it. It MUST NOT take a record for
malformed because of one, and it keeps the endpoint as it came wherever it
stores the record or passes it on. That holds for whatever is a record
where an endpoint belongs: a carrier that is neither 1, 2 nor 8 bytes, or
a port out of range, is an endpoint it cannot use.

The grant is signed by a device key of the host identity. The served identity
records it in its account space ([profiles.md](profiles.md#account)), except
a grant to a contact, which the relationship the two share holds
([Hosting a contact](#hosting-a-contact)). A host
may end a grant at any time: no one can be forced to keep serving. Software
SHOULD keep at least two hosts for anything important.

A person's own device can grant itself to its own identity. That is
the common case, and needs no other party.

## Telling others where to reach you

Each member of a space SHOULD set its **reach node** in that space
([profiles.md](profiles.md#reach)). It lists the member's hosts (endpoints
and static key) and a **delivery token** for each host, issued for that
space. The hosts are in the order their person prefers, and anyone may use
whichever serves them best.

**The list is a recommendation.** It says where a member may be found when
no other way to them is known, and promises nothing: a host named there may
be off, gone, or slower than a device that is not named at all. A host is a
device like any other, which happens to be on more and easier to reach, and
that is found out by trying, not taken on the list's word. So software tries
what is named, uses what answers, and treats a host that does not as it
treats any device that is away. The reach node is part of the space, so it is encrypted to the other
members, merges like any other state, and is emptied by a `set` like any
other.

**Every member of the space reads it.** A reach node tells each of them
where its member's hosts are, and for a host at home that is a home address:
what [contact.md](contact.md#who-a-person-knows) keeps from people a person
has only been told about. A person's contacts have a host of theirs already,
from the relationship they share. So software sets a reach node unasked only
in a space whose other members are all its person's contacts. In any other
it MUST ask first, and say who will learn what, now and as the space
grows. In a
[public](spaces.md#public-spaces) space that is anyone at all, so software
never sets a reach node there unasked, whoever its members are, and says so
when it asks. A contact here is anyone the person has connected with and has
not [refused](contact.md#who-a-person-knows), trusted or not. Setting an
empty list tells nobody anything, and needs no asking. Neither does keeping
current what the person has agreed to share: when a host's endpoints change,
software sets them wherever that host is already named.

**The list is the answer.** Asked or not, a person may always say no, among
contacts too, and their no is an empty list. To everyone else that is all
it is: an empty list says only that no host is named here, and nobody can
tell from it whether the person has none or would not say. Their own
devices can, because the no is also recorded in the person's account, on
the [space node](profiles.md#account) for this space: "no hosts here", or
"not this host here" for one host taken out by hand
([D75](../decisions.md)). So that no device fills in what the person
refused:

- **A host names itself wherever its person has not said no**: in a space
  where it may do so unasked, as above, that has no "no hosts here" and no
  "not this host here" for it. Where it may not, it is named only when the
  person says where. A host the person takes up later names itself the
  same way, and so does one that finds an empty list the person never
  said no to: a list emptied by mistake fills itself again.
- **A yes clears the record.** Naming a host by hand, the person's yes,
  writes the list and takes out the space's "no hosts here", and the
  host's "not this host here" if there is one. A yes to the space names
  every host the person has, and so takes out every "not this host here"
  there, those of hosts it cannot reach yet included. Saying no writes both
  the empty list and the record. Where the record is in conflict, "no
  hosts here" holds while any value of it is true, on any node the account
  has for the space, and a yes sets it false on each. Where the record and
  the list disagree, as when two devices act at the same moment, the
  record only stops hosts naming themselves: it never empties a list, and
  a yes by hand always writes.
- **The list waits for its record.** The record and the list are in two
  spaces, and a host may hold the list first: a device elsewhere passed it
  on, and the account entry has not reached the host yet. So a list a
  device empties, or takes a host out of, names the account entry that
  records it, in the reach node's `no record` field (an extension field,
  [evolution.md](evolution.md#fields-in-a-base-node)), and a host names
  itself in that list only once it holds that entry and finds no no there.
  A list with no `no record` was not emptied by a no, and is filled as
  above.
- **A device writes the list when it has something to say.** Joining a
  space with no host to name leaves the list unset, in a relationship or a
  group alike: an empty list written then would look like a no, and say
  nothing.
- **An act that cannot be finished is finished later, by the same
  device.** Naming a host takes a token registered with it. Where the host
  cannot be reached when the person joins or says yes, the device keeps
  their yes to itself, and names the host once it has registered the token.
  It gives that up if the list is set in the meantime, by any device: what
  was set is later than the yes it kept. No other device acts on it, and
  nothing in the space records it. So a no is always written, as a `set`
  of an empty list, where the list is empty already too: a yes kept on
  another device gives way to nothing else. Where the
  person has several hosts and only some can be reached, the device names
  those and has finished; the others are the person's to add.
- **On its own, a device changes only its own entry.** A device that is
  a host of its person keeps the entry that names it: endpoints that
  changed, a new token when the one there is no longer active, and taking
  itself out when it stops serving. It takes itself out only when
  both its own setting and the person's account say it serves no longer:
  what another device wrote about it is not enough alone. Taking itself out ends
  none of the tokens it gave, unless the list is then empty, which is a
  no. No device changes or removes another's
  entry unless its person says so there, and none works out for another
  whether it still serves: each knows that only of itself. An entry whose
  device is off or gone stays until that device, or the person, takes it
  out, and costs whoever tries it one attempt. The list is one field, so a
  device writing its own entry writes the others as it read them, each
  host once, unchanged.
- **Where two devices set the list at the same moment and one set it
  empty, it is empty** ([profiles.md](profiles.md#reach)).

The relationship with a contact is the easy case. Their devices have a
host of the person's from it already, so there is no question to ask:
every host of the person names itself there, unless the person said no
there. No device adds another to a list already set.

Leaving a space empties the list, and a later offer of the space asks
afresh.

Where a person joins a group by answering a call in it
([profiles.md](profiles.md#calls-guidance)), the question is asked where
the call rings, and its answer goes with the answer to the call. Where
the person must be asked, answering names no host without their yes.

**A yes is to the space, and to whoever it comes to hold.** Whoever is
added later reads what is already there, and nothing takes that back: what a
person agrees to is this space naming their hosts, not a list of its members
on one day. So software says as much when it asks, and an addition is no new
question. When someone who is not the person's contact is added to a space
where the person's reach node names their hosts, software SHOULD tell the
person, and offer to empty it; someone who had left and is added again has
been added. Nothing waits for the person: their devices keep the list
current as before. Someone came to a space that names the hosts if no
entry that began the naming, by setting a list with a host where there was
none, has their addition in its causal past: so whoever was there when the
person agreed is not told of, and whoever was added at the same moment is.
Each device tells its person in its own time and keeps
its own account of whom it has told them of; nothing in the space records
it. When the person [refuses](contact.md#who-a-person-knows) someone who is
already a member of such a space, software offers the same as part of
refusing, except in the relationship with that person, where there is
nothing left to keep from them. Emptying stops the space naming the hosts
from then on; what it named before is in the history.

A member who leaves it empty is still reached directly by trusted contacts
who are members, and by the rest through any member connected to both
([sync.md](sync.md#passing-news-on)). Nothing waits for them while they are
offline.

When a person changes hosts, their devices SHOULD also deposit the new reach
node in each contact's mailbox, so contacts offline at the time of the change
can still find them.

### A device that can be reached names itself

A device that can receive connections from outside its own network, through
a port its router gave it, a forwarded port or a public address, grants
itself to its own identity and names itself in its person's reach nodes as
a host ([D72](../decisions.md)). It is named as any host is, with endpoints,
its static key and a token, and like any entry it promises nothing: others
try it, use it when it answers and nothing serves them better, and
otherwise use another host or none. At times it is the best there is.

- **It serves what it chooses**, as any host does: rendezvous for its
  person's devices at least, relay only while it
  [helps others](#devices-that-help), and a mailbox with a small allowance
  if it has room. Mail is left there only while it is on, and the person's
  other devices collect it when they sync with it.
- **Its endpoints are its outside addresses,** never an address on its own
  network. It names up to three, the newest first. It writes when it has
  an address not already named, putting it first and leaving out the
  oldest, and not when an address is renewed or comes back: so a laptop
  that moves between a few places stops writing once it has been to each.
  Nothing is written only to reorder them.
- **Only on its person's own networks.** It names an outside address only
  while it is on a network its person has said is theirs
  ([D76](../decisions.md)). Software asks quietly, in a notice and in its
  network settings, "Is this your network?"; no is the default, and a
  question not answered is a no. So is a yes written at the same moment as
  a no, until the person says yes again. The answer is kept in the person's
  account ([profiles.md](profiles.md#account)), so a yes on one device
  holds on all of them, and a network is known by the hardware (MAC)
  address of its gateway, not its outside address, which changes. A device
  that cannot read the gateway's hardware address marks no network, and so
  never asks a router. Anyone who has been on the person's network can copy
  that address; another network passing for the person's gains only an
  outside address of theirs named to the person's trusted contacts, whose
  attempts there show them only where those contacts are. Nothing is worked out
  for the person: they may bring several of their devices to a cousin's
  house. A device visiting a network that is not theirs names nothing, so
  their contacts keep the addresses that work, and nobody else's home is
  published.
- **Two switches.** Asking routers can be turned off on one device, in its
  own settings, or on all of the person's devices at once, by the setting
  `ask routers` = false in their account, which is off where any value of
  it says false. A device asks a router only where both allow it.
- **It takes itself out** when its person turns this off, or when none of
  the addresses it names has been its own for a month. A device that is
  off, or somewhere it has no outside address, stays named, and costs
  whoever tries it one attempt for each address. An address counts as its
  own while its router gives it, and also, where the router gives no port
  (as when it refuses one already forwarded to the device by hand), while
  someone is in a session with the device that came straight in from
  outside to the port the address names. One the router does not give it
  now is taken out sooner, as soon as it is shown to have stopped working:
  on the network where it was last its own, the devices outside that
  network in direct session with it, its own person's and its trusted
  contacts', of two different people, see its packets come from another
  IP address (the `observed address`,
  [link.md](link.md#paths-and-roaming)), and none sees them come from that
  one, as when the network's outside address changed under a port
  forwarded by hand. One person's word is not enough, and nothing is
  concluded while the device is on another network.
- **Its grant says it.** The grant in the account is the one record that
  this device is its person's host with a mailbox: software counts it as
  the person's always-on device (not a restore point, and not on the
  recovery sheet) and offers it, with mail, to those the person hosts, for
  as long as the grant is there, whatever else says otherwise. The device
  also says in its device node that it is a host, and puts that right
  itself whenever the two differ, as when its device node arrived after
  the grant. Taking itself out takes the grant away, and it drops back to
  a device reached only through its own sessions.
- **Where.** Unasked, it SHOULD name itself only in spaces where every
  other member is a trusted contact: the address is a home address, and
  only a trusted contact gets a session with it. Anywhere else it is the
  person's choice, as for any host, and software says who will learn the
  address. A person may offer a rough service that way, at their own risk,
  for the good of friends and family. As for any host, a device never
  names itself where its person said no.
- **When it writes a new address** it also deposits the reach node in its
  contacts' mailboxes, as for a change of hosts (above).

## Delivery tokens

A delivery token is 16 random bytes, created by the owner, registered with a
host, and given to the members of exactly one space through that space's
reach node. A token is the only thing that lets anyone but the owner use a
host's services for that owner.

Token registration merges, so devices with stale views cannot undo each
other's revocations. A host keeps, for each served identity, a set of active
tokens with their classes, and a set of revoked tokens. A revoked token can
never become active again.

Tokens rotate whenever the space's epoch rotates: the old token was known to
whoever the new epoch leaves out, a device since removed from its identity,
or a member who left or can no longer be trusted. Each member rotates its
own:

1. On seeing a new epoch, the member's device registers a fresh token and
   writes its reach node with it, in the new epoch.
2. That reach node is a write like any other. It reaches the other members
   through [notices](sync.md#notices), in their mailboxes if they are
   offline, using their current tokens.
3. It keeps the old token active until every other member who has not left has
   written an entry that descends from the new reach node, or until the
   grant's retention period has passed, and then revokes it. A token is
   revoked at once only if it is being abused.

A member who missed every notice can still reach the others through any
older token that has not yet been revoked.

**A successor.** When a space is [succeeded](spaces.md#what-comes-across),
its tokens serve the successor too, so that the members who follow first can
reach those who have not yet. A succession is a change of epoch for everyone
at once: each member who follows replaces its token by the same three steps,
in the successor, and the members it left out are among those the old token
was known to.

## Service messages

Every service message is a record whose key 0 is its **op** within that
service. Each request is answered on the same stream by exactly one reply,
in order. An error reply is `{0: 0, 1: code}`, with codes 1 not permitted,
2 full, 3 unknown, and 4 malformed.

## Mailbox

A mailbox holds **envelopes**: sealed messages of at most 1024 bytes, waiting
for the owner to collect them. Envelopes carry notice of change: a small
space entry, a heads message, an updated reach node, or a join request. Bulk
data never enters a mailbox.

### Envelopes

An envelope is `{0: 11, 1: epoch id (16), 2: nonce (24), 3: ciphertext}`,
at most 1024 bytes encoded. The ciphertext is XChaCha20-Poly1305 under
`derive("mailbox", epoch key)`, where the epoch is the one named in field 1,
of the space the token belongs to. The owner knows the space from the token,
and the epoch from field 1. Join requests omit field 1
([contact.md](contact.md#when-the-inviter-is-offline)).

The plaintext is an **envelope payload**:

| Key | Field |
|---|---|
| 0 | kind = 7 |
| 1 | a sealed entry, or a heads message ([sync.md](sync.md#notices)) |

### Operations

| Op | Request | Reply | Who |
|---|---|---|---|
| 1 | deposit: `{0: 1, 1: token, 2: envelope}` | `{0: 1}` | token holder |
| 2 | fetch: `{0: 2, 1: after sequence}` | `{0: 2, 1: list of {1: sequence, 2: token, 3: envelope}, 2: more (bool)}` | owner device |
| 3 | ack: `{0: 3, 1: sequence}` | `{0: 3}` | owner device |
| 4 | register: `{0: 4, 1: list of {1: token, 2: class}}` | `{0: 4}` | owner device |
| 5 | revoke: `{0: 5, 1: list of tokens}` | `{0: 5}` | owner device |
| 6 | usage: `{0: 6}` | `{0: 6, 1: list of {1: token, 2: envelopes held, 3: deposits today}}` | owner device |
| 7 | waiting: `{0: 7}` | (none) | sent by a contact's [serving device](#hosting-a-contact) to the owner devices present there |

A deposit that exceeds the token's class is refused with error 2. A full
mailbox refuses; it never absorbs. The depositor tries another host, or tries
later.

Sequences are per served identity and increase by one per envelope. The host
deletes an envelope once every owner device that has fetched within the
retention period has acknowledged it, or when the retention period ends.

### What a mailbox learns

How many envelopes arrive under each token, their sizes, when, and when the
epoch changes. Not who sent them, which space they concern, or what they
contain. Tokens rotate with epochs, so this record does not accumulate.

### The worst case

A person's worst-case unsolicited inbound traffic is: tokens issued × class
quota × 1 KiB. It is bounded, attributable to a specific token, and revocable
token by token. There is no stranger in that formula.

## Rendezvous

Two devices behind NAT can usually connect directly, if each is told the
other's address at the same moment. A host does that.

| Op | Request | Reply | Who |
|---|---|---|---|
| 1 | present: `{0: 1, 1: local addresses}` | `{0: 1}` | owner device, while awake |
| 2 | connect: `{0: 2, 1: token}`, `{0: 2, 2: device signing key}`, or `{0: 2, 2: device signing key, 3: identity id}` | `{0: 2, 1: list of {1: static X25519 key, 2: observed address, 4: local addresses}}` | token holder, or owner device |
| 3 | incoming: `{0: 3, 1: static X25519 key, 2: observed address, 3: token or absent, 4: local addresses}` | (none) | sent by the host to owner devices, or by a contact's device that helps |
| 4 | addresses: `{0: 4, 1: list of {1: device signing key, 2: list of endpoints}}` | (none) | between a person's own devices |
| 5 | answer: `{0: 5, 1: static X25519 key, 2: agrees (bool)}` | (none) | owner device, to `incoming` |

- On `connect`, the host sends `incoming` to each present owner device, with
  the requester's static key, and the address **the host observed** only if
  the requester is the owner's own device. An owner device agrees in `answer`
  if the token is active and the requester is a device of a trusted contact who
  [may reach it directly](contact.md#who-a-person-knows). It may also apply its
  own rate limits. Anything but a yes within a second is a no.
- The host replies with the static key and observed address of each owner
  device that agreed, or that is present if the requester is one of them, and
  then sends the requester's address to those it named, in a second `incoming`
  that now has field 2. A device says nothing
  of whether another is online until that device has agreed. Local addresses
  reported in `present` are passed between devices of the same identity, and to
  a requester whose observed address equals that owner device's, since they are
  then behind the same router and already share a network.
- Both sides then send initiations to the addresses they were given. The
  first session to complete wins. If none completes within three seconds,
  the requester relays. When two devices are looking for each other, each is
  a requester, and the one with the smaller static key relays. A requester
  told of no device relays, which shows neither device's address to the other.
- An observed address is present only if it is one a packet could be sent
  back to: a session over TCP has none, since its port says nothing about the
  device's UDP socket.

Because the host forwards only addresses it observed, a requester cannot aim
an owner's device at a third party.

## Relay

| Op | Request | Reply | Who |
|---|---|---|---|
| 1 | relay: `{0: 1, 1: token, 2: signing key of the device to reach}` or `{0: 1, 2: signing key of the device to reach}` | `{0: 1, 1: channel (u32)}` | token holder, or owner device |
| 2 | relayed: `{0: 2, 1: channel, 2: static X25519 key of the peer}` | (none) | sent by the host to the owner device |

A token holder may name only a device that agreed to it in `answer` within the
last minute. Any other is refused as one that is not there, so a relay tells a
holder no more than rendezvous does.

Once a channel is assigned, each side sends **relayed packets** (link type 5)
to the host's address: `5, 0, 0, 0, channel (u32), inner packet`. The host
checks that the channel belongs to that source address, and forwards the
inner packet, unchanged and under the same header, to the other side. The
two devices run an ordinary end-to-end session through it, which the host
cannot read. A relay is just another path for the session
([link.md](link.md#paths-and-roaming)), abandoned as soon as a direct path
validates. Relay bytes count against the token's class.

## Help from a person's own devices

Introducing two devices and passing packets between them take nothing a host
alone has. Any device with a session to two others sees where each one is. So
a person's devices offer each other [rendezvous](#rendezvous) and
[relay](#relay) with no grant, whether or not any of them is a host, and
whether or not any of them can receive a connection. A host is what makes
these work with nobody else around; the rest of the time devices can do
without one.

- Each device presents itself to all of its own devices it has a session with,
  and serves `rendezvous` for them.
- A device that cannot reach one of its own asks whichever of them it can.
- Each device serves `relay` for them too, but relaying costs a helper its own
  bandwidth, so a device that does not [help others](#devices-that-help) now
  SHOULD refuse.
  Rendezvous is a few short messages, and costs almost nothing.
- Help goes one hop. A device passes on only addresses it observed itself or
  that its own device reported, and does not relay over a relayed session, so
  nobody can aim a device at a third party through a chain of helpers.
- Devices tell each other, in `addresses`, where they have reached their own
  devices, so that a device coming back has more places to try. What a device
  found out for itself comes first.
- A device also helps its own devices reach the trusted contacts' devices it
  has a direct session with. Asked `connect` with field 3, a contact's
  identity id, it replies with those of the contact's devices, and tells each
  of them, in `incoming` with the asker's static key and the address it
  observed, that a device of the same person is looking for it. `relay` may
  name one of them too. A device takes such an `incoming` only from a trusted
  contact's device, and only for another device of that same person, so a
  helper can aim nobody at a third party, and learns nothing it would not see
  in a direct session with that person. The contact's device then tries the
  asker as it would one its own host named. A device looking for a trusted
  contact asks its own devices this first, before anything else
  ([Looking for someone](#looking-for-someone)).

A person's devices can tell each other what they missed when they meet, so a
device coming back from being offline needs only one of them, not a host and
not a mailbox ([sync.md](sync.md#when-to-sync)).

This cannot replace hosts altogether. A device with no session at all must
reach something that can receive a connection, and a person's devices behind
NATs cannot. That is what a host, or a device with a forwarded port, is still
for.

Trusted contacts can help each other too, as hosts: one hosts the other on
their devices that can be reached, which gives consent, a limit and a way to
end it ([Hosting a contact](#hosting-a-contact)). What the two send through
it is end to end, so it learns of no space they share. It does learn that
someone is talking to the person it hosts, and a relay sees how much and
when.

## Devices that help

A device **helps others** while it is plugged in and its network is not
metered. Nothing else about a device decides it: not what kind of device it
is, nor whether it is a host. A host's part is to be reachable, through a
forwarded port or a public address, and that is all it has that other devices
lack. A device says in its own device node whether it is **always on**, which
is whether it helps others now, so that its person's other devices can tell
([Hosting a contact](#hosting-a-contact)).

A device that helps others relays for its person's devices
([above](#help-from-a-persons-own-devices)) and carries its groups' calls
([profiles.md](profiles.md#calls-guidance)). One that does not refuses both,
answering `relay` with busy. Software that knows a device's power and network
says so, and a phone helps only once its software has said it is plugged in.
Where nothing says, a device that can read its power supply goes by it, and
one with no battery is plugged in; one that cannot is taken to be plugged in,
except a phone. A network is taken to be not metered.

A device that helps others is also an **anchor** for its person's trusted
contacts. It keeps the sessions their devices open to it, with a ping often
enough to hold their NATs open ([link.md](link.md#keepalive-and-idle)), so
that a device behind a NAT, with no other way in, can be reached through it:
the anchor rings it, or tells it in `incoming` who is looking for it, down
that session. It keeps at most 64 such sessions, those of its
[neighbours](sync.md#neighbours) first, then those of the contacts its
person was last in touch with, and lets the rest go quiet; it serves
`connect` with field 3 for its own devices from them
([above](#help-from-a-persons-own-devices)). A device that does not help
others sends no keepalive on a session with a contact's device unless its
person is turning to that contact: on a session an anchor holds it only
answers. Only where none of the devices it keeps sessions with is an anchor
does it ping its [neighbours](sync.md#neighbours), about every two minutes.
Any other such session lasts while the other side keeps it, and two phones
hold nothing open between them that neither uses.

## Hosting a contact

Any trusted contact can be hosted by another, on the devices of the host's
person that help others, each giving what it can ([D87](../decisions.md)).
The host's person offers in the relationship the two share; the other says
yes there; either ends it there, at any time. A device that can be reached
from outside its network gives the person hosted what a host of their own
gives for reach: a [mailbox](#mailbox), [rendezvous](#rendezvous) and
[relay](#relay). A device reached only through its own sessions, behind a
router with no port forwarded, gives rendezvous and relay among those in
session with it, and no mailbox: strangers cannot reach it to leave one. It
holds none of their data.

- **The offer** is a host offer node in the relationship
  ([profiles.md](profiles.md#relationship)), with a host serving node under
  it for each device that serves. Any of the person's devices may make it.
  A device can serve while it is always on or a host of the person's. It is
  **always on** while it [helps others](#devices-that-help), and says so
  itself, in field 3 of its own device node
  ([profiles.md](profiles.md#account)), written when that changes, so that
  its person's other devices can tell; a host is one that
  [names itself](#a-device-that-can-be-reached-names-itself), or a host by
  the person's act. One with a grant of its own at endpoints others can
  reach is **reachable from outside**, and serves with services 3, 4 and 5;
  any other serves with 4 and 5. Software lists each device that can serve
  with what it can give, offers all of them unless the person names some
  ("Host Grandma on Den computer"), and offers each with what it can give.
  Only where none can serve at all does it say so, and why, rather than
  leave the offer out: no device of theirs helps others now or is a host; a
  device left plugged in at home can, or a host.
- **Each serving node holds a grant**, signed by any device key of the
  host's person: host identity the person, served identity the contact,
  services 3, 4 and 5 for a device reachable from outside and 4 and 5 for
  any other, storage bytes 0, retention left out, the endpoints of a device
  reachable from outside and none for any other, and the link key of the
  serving device (from its own grant, or from the person's identity log). Its one quota class, class
  0, is by default 256 envelopes outstanding, 256 deposits a day, and
  50,000,000 relay bytes a day, for the person hosted: all their tokens
  together, however many they register. The host's person may change
  the quota, add a device that can serve now, or drop one, by setting a
  grant, making a serving node under the offer, or deleting one: none needs
  a new yes, since the yes is to being hosted by that person. A serving
  device keeps its own grant to what it gives now, as a host keeps its
  entry: its endpoints current, and once it can no longer be reached from
  outside, services 4 and 5 with no endpoints, and 3, 4 and 5 again with
  its endpoints once it can. It does not delete its serving node for that:
  dropping a device is the person's act.
- **What the offer says.** Before the contact says yes, software tells them
  plainly what each serving device sees: who leaves them envelopes, when,
  and how big, where it keeps a mailbox for them, and whom they reach
  through it; when their devices are online, the public addresses they come
  from, and the local addresses they present; never what anything says. Of
  one with no mailbox it says that it keeps no mail for them. It
  tells the host's person, when offering, that the contact's trusted
  contacts will be given where the serving devices are.
- **A yes** is a host accepted node under the offer, made by the contact;
  **an end** is a host ended node under it, made by either. Nothing undoes
  an end: hosting again is a new offer. Only the offer's author's serving
  nodes count, and only the other member's yes.
- **The person hosted issues the tokens.** Their devices are owner devices
  to a serving device for their identity, over their own sessions with it,
  which are a trusted contact's: they register and revoke tokens, fetch,
  acknowledge and ask for usage, and present themselves for rendezvous. A
  serving device takes these from a device in that person's log, and only
  while the hosting lasts and it trusts them, except fetch and ack, which it
  takes for a week after. It refuses to register a token active anywhere
  on it already, the device's own person's or another person's it hosts,
  and a revoke ends only the tokens of the person who asks: a token is
  never taken over, or ended, by someone it was not registered for. A
  token of the device's own person's is always theirs, whatever else is
  registered there.
- **If the person hosted stops trusting the host's person**, their devices
  end the hosting, or the offer, with a host ended node, so that the
  serving devices keep nothing more for them.
- **Naming.** Once they said yes, each device of the person hosted names
  each serving device that keeps a mailbox for them, at endpoints it can
  use, in their reach nodes as one of their hosts, with a
  token it registered there, wherever the list does not name it yet: only
  where every other member is a trusted contact, since it is someone else's
  home address, and never where the person said "no hosts here", or "not
  this host here" for it ([D75](../decisions.md)). Two devices naming it at
  the same moment leave a list that holds both, as for any host. When the
  hosting ends, a serving device is dropped, or it keeps no mailbox for
  them any longer, the person's devices take it out of every list that
  names it; a list left empty that way is no no. A serving device with no
  mailbox is named nowhere: nobody but those in session with it could use
  it.
- **Serving.** A serving device with service 3 takes deposits under the
  person's tokens within the class, and refuses the rest with error 2; one
  without refuses `register` with error 1, and so holds no token of theirs.
  `connect` with one of their tokens reaches only their devices present
  there, asked first as their own host asks them; and `relay` only while it
  [helps others](#devices-that-help), within the class's relay bytes for the
  day. Every serving device also helps the person's devices to each other
  as their own devices do ([above](#help-from-a-persons-own-devices)): a
  device of theirs present there may ask `connect` with no token and no
  field 3, and is told of their other devices present there, and they of
  it, in `incoming`; and `relay` with no token, naming one of them, within
  the same relay bytes. A device takes such an `incoming` from a trusted
  contact's device that hosts its person, only for a device of its own
  person's, and asks its hosts so as it asks its own devices. Its own
  person's devices reach the person hosted through it as they reach any
  trusted contact's device it has a session with. A session opened with such a token gets nothing else: no sync, and
  not the host's identity log. Envelopes wait until collected while the
  hosting lasts, for each owner device in the person's log that has
  fetched within the last 30 days: one taken out of the log, or that has
  not fetched for 30 days, holds nothing up. After it ends, deposits are
  refused and the tokens let in no longer, and what waits stays a week.
- **The person hosted's devices** keep a session with each serving device
  while awake, present themselves there, and collect their mailbox over that
  session where it keeps one: a serving device cannot open an envelope, as
  their own host can. They dial one reachable from outside at its
  endpoints; one with no endpoints is their anchor and keeps the session
  they or it opened ([D86](../decisions.md)), and they dial it only as they
  dial any trusted contact's device.
  A phone on battery spends no radio wakeups on this. The serving device is
  its [anchor](#devices-that-help) and keeps the session alive, and when an
  envelope arrives it tells the person's devices present there with
  `waiting` (mailbox op 7), as it tells them of a `connect` with
  `incoming`. A device presents itself only on a new session or when its
  network changes, and collects when told, on a new session, when it
  wakes and when its network changes; nothing on a timer. One that cannot
  reach a serving device, or is refused, tries again after 30 seconds,
  then twice as long each time, up to 30 minutes, and at once when it
  wakes or its network changes.

## Storage

A host granted storage keeps sets of objects for the owner: sealed entries of
the owner's spaces, chunks, and identity logs. Identity logs are kept under
their identity log label ([sync.md](sync.md#sets)); every other set is kept
under a random label the owner chose. The host verifies each object against
its id and nothing else, because it can read nothing else, except identity
logs, which are not secret and which it evaluates.

Sets are reconciled, fetched, and filled with the ordinary
[sync service](sync.md): owner devices for any label, token holders for
labels allowed to their token and for the owner's identity log, and anyone for
public labels. Without that log, a holder could not judge what the owner's
devices write, and two people with only tokens between them have no other way
to get it. Only owner devices may send `objects`. The storage service manages the sets:

| Op | Request | Reply | Who |
|---|---|---|---|
| 1 | drop: `{0: 1, 1: label, 2: list of ids}` | `{0: 1}` | owner device |
| 2 | list: `{0: 2}` | `{0: 2, 1: list of {1: label, 2: count, 3: bytes}}` | owner device |
| 3 | allow: `{0: 3, 1: token, 2: label}` | `{0: 3}` | owner device |
| 4 | public: `{0: 4, 1: label, 2: bool}` | `{0: 4}` | owner device |
| 5 | prove: `{0: 5, 1: root signing key, 2: signature}` | `{0: 5, 1: identity id}` | restore (below) |

`allow` lets members of the token's space fetch from the host while the
owner's devices are asleep. This is how a photo shared with a friend can be
fetched when the sharer's laptop is closed.

### Public service

A label marked public may be reconciled and fetched by anyone who can reach
the host. A host with any public label accepts handshakes from unknown static
keys, without a secret and without an ML-KEM ciphertext, but only for the
sync and blob services on public labels. A public address carries only the
host's X25519 key, so these sessions rely on the post-quantum rekey.
Such a host still requires mac1, so only those given its static key (for
example in a [public address](contact.md#following)) can reach it.

### Restore

A person who lost every device enters the recovery phrase on a new device,
and the address and static key of one host, both printed on their recovery
sheet. Software updates the sheet's host whenever hosts change. The sheet
writes the host's static key in lower-case Crockford base 32: its 32 bytes
followed by the first 3 bytes of their BLAKE3 hash, in groups of 4, so that
a mistyped key is caught at once, not taken for a host that is down. Reading
it ignores case and separators, and takes `o` as 0, and `i` and `l` as 1.

1. The new device recreates the root key and the recovery key pair from the
   phrase, and generates its own device key and link key.
2. It connects to the host without a secret and without an ML-KEM
   ciphertext, since it does not yet know the host's ML-KEM key. The host
   accepts this handshake only for the post-quantum rekey and `prove`, and
   closes the session if the first request is anything else.
3. `prove` carries the root signing key and its signature over
   `"cardinal restore" || h`, where `h` is the session's handshake hash. The
   host finds a served identity in whose log that root key is effective, and
   replies with its id. From then on the session is an owner session. A
   `prove` that fails is answered with error 1; the host may let the device
   try again for a short while, and then closes the session.
4. The device fetches the identity log by its label, appends an entry signed
   by the root that adds itself as an admin, with its proof of possession,
   and sends it with `objects`.
5. It opens the latest recovery wrap with the recovery private key
   ([identity.md](identity.md#data-recovery)), lists the labels, and opens
   each set until it finds the account space. The account space records
   everything else: other hosts, labels, spaces, and contacts.

A device restored through guardians needs no sheet and no host
([D80](../decisions.md)). It holds the new root key named in the
`recover` entry, and gets everything through its helper's relationships
with the guardians' personas ([identity.md](identity.md#how-guardians-act)):
the person's log with the `recover` and the guardians' confirmations, the
shares, the sealed account and the relationship spaces the guardians share
with the person. It rebuilds the guardian key from the shares, opens the
newest recovery wrap made to it, adds itself as an admin, and opens the
account; then, as in step 5, the account records everything else. A
recovery keeps no old key, so the person's hosts are removed with the rest:
software ends with "Pair your other devices again", listing the devices
and hosts the account remembers, and each comes back by
[pairing](contact.md#pairing), as a new device does. Until a host is
paired again, it serves nobody for the person, and what was left in its
mailbox waits for it.

## Staying reachable

- A device that can receive connections needs no host for itself, and
  [names itself](#a-device-that-can-be-reached-names-itself) in its reach
  nodes.
- A device that cannot keeps a session with at least one host, or with one of
  its [own devices](#help-from-a-persons-own-devices), while it is awake,
  presents itself for rendezvous, and polls its mailbox when it wakes.
- A device that cannot receive connections, when it wakes and when its
  network changes, reaches its own anchors and the devices of trusted contacts
  it holds [known paths](#known-paths) for, at most eight of theirs, those of
  the contacts it was last in touch with first, and a device the contact's
  reach nodes name as their host before others. Those that are
  [anchors](#devices-that-help) keep the session; the others let it go quiet.
  A phone asleep so leaves a route by which it can be rung, and each of those
  contacts' devices can find it through one of their own
  ([help](#help-from-a-persons-own-devices)): nobody else need keep track of
  it.
- **How often a device dials.** Each dial wakes a phone's radio, so a
  device dials as often as it can afford. A device that
  [helps others](#devices-that-help) dials its own devices, the trusted
  contacts it is turning to and its [neighbours](sync.md#neighbours)
  whenever it has no session with them; one it does not reach it tries
  again after a second, then twice as long each time, up to 20 minutes. A
  session with it, its person turning to it or a network change starts the
  wait over. A device that does not help dials nothing on a timer: it
  dials when it wakes, when its network changes and when its person turns
  to someone (opens their conversation, writes to them or calls), dials as
  one that helps while it is on a call, and otherwise answers; its anchors
  carry the reliability. A trusted contact new to the device counts as one
  turned to. The exception is a
  device in touch with nobody, with no session with any of its own devices
  and no anchor keeping one of its sessions alive: it dials its own devices
  and its neighbours two minutes after it was left alone, then twice as
  long after each round, up to an hour. That is four rounds in the first
  hour and one an hour after. Turning to the same contact again and again,
  as a conversation left open does, dials them at most every 30 seconds.
- Phones MAY use the platform's push service to be woken. The push service
  learns only that a device should wake. This is an application choice, not
  a protocol dependency.

## Known paths

Every device keeps, for each device of each trusted contact who may reach it
directly ([contact.md](contact.md#who-a-person-knows)), a **known path**: the
last address at which a direct session with that device worked, and when it
was last confirmed. A session confirms it while it is open. Without one, the
device confirms it about every 30 minutes, and at once when its own network
changes or it wakes, with a **probe** (below) sent to that address. An
answer from that person at that address confirms it.

- **Backing off.** A probe that has no answer within five seconds doubles
  the wait before the next, up to four hours. A phone that is off costs
  those who know it a few bytes a few times a day, and nothing more is tried
  for it until it is seen.
- **Seen anywhere.** A session with the device, its person's tag seen
  [nearby](#local-discovery) or answering a probe, or another device saying
  where it is (`connect`, `incoming`, `addresses`) puts the wait back to 30
  minutes, and an address a session or answer came from replaces the old one.
- **Kept.** Known paths are kept across restarts. A path for a person who is
  no longer a trusted contact, or a device no longer in their log, is
  dropped.

A known path is a hint, as a tag is: an answer says that a device of that
person is at that address, not which one, and only a session says that.

### Probe

A probe is a link packet of type 6, sent over UDP from the socket the device
uses for sessions, and outside any session:

| Field | Bytes |
|---|---|
| type = 6, then 3 zero bytes | 4 |
| nonce: random | 8 |
| own tag: `first8(BLAKE3.keyed_hash(derive("discovery", discovery secret), the first 12 bytes))` | 8 |
| contact tag: `first8(BLAKE3.keyed_hash(derive("presence", presence secret), the first 12 bytes))`, or 8 zero bytes if the person has given their presence secret to nobody | 8 |

A probe carries no time: nothing about it depends on clocks agreeing.

The answer is a link packet of type 7:

| Field | Bytes |
|---|---|
| type = 7, then 3 zero bytes | 4 |
| `first8(BLAKE3.keyed_hash(k, the 28 bytes of the probe))` | 8 |

where `k` is `derive("discovery", discovery secret)` if the probe's own tag
matched the answerer's, and otherwise `derive("presence", presence secret)`
with the answerer's person's own presence secret.

A device that receives a probe checks the own tag against its discovery
secret, then the contact tag against the presence secret each trusted contact
gave it: one keyed hash per trusted contact. It answers, once, to the address
the probe came from, only if one matched, the probe is exactly 28 bytes with
its three zero bytes, and it has not answered that nonce in the last ten
minutes; that is, it keeps the nonces it answered for ten minutes. To anything else it says nothing
([link.md](link.md#silence-and-cookies)). It MAY limit how many probes from
one address it answers in a minute. A device whose person has given their
presence secret to nobody answers only its own devices.

The prober takes an answer only from an address it probed, within five
seconds, and only one that is exactly 12 bytes. It checks it against its own
discovery key and the presence secrets of the persons it is probing for. An
answer is smaller than the probe, so a probe sent with a forged source
address makes nobody send more than they received. A recorded probe sent
again, elsewhere or here once ten minutes have passed, tells whoever sent
it that a device there recognizes the tag, as a replayed advertisement does
([Local discovery](#local-discovery)). That leak is accepted, as it is for
a tag: what it tells is that a device of someone who trusts the prober is
present, not whose, and only a session tells more.

## Looking for someone

When its person turns to a trusted contact ([sync.md](sync.md#neighbours)),
a device looks for each of their devices it has no session with, in this
order, stopping when it has one with each:

1. It asks its own devices, with `connect` field 3
   ([above](#help-from-a-persons-own-devices)): an anchor of its person's is
   likely in touch with them already.
2. It tries each of their known paths.
3. It asks the hosts the contact's reach nodes name ([Rendezvous](#rendezvous)).
4. Last, when nothing else found any of their devices, it probes its own
   network: one probe, made for this sweep, to every address of the IPv4
   subnet it is on if that is a /23 or smaller, and otherwise of the /24 that
   holds its own address; at the port it listens on itself and the ports of
   that contact's known paths, at most four ports. It sweeps at most once
   every five minutes, whoever it is looking for, and paces the probes over a
   few seconds. An answer from that contact is tried as an address where
   their tag was seen nearby ([Local discovery](#local-discovery)). This
   finds a device on the same network where multicast does not carry, as on
   many Wi-Fi networks and phones.

## Local discovery

On a local network, a person's devices find each other without any host,
and so do trusted contacts ([D74](../decisions.md)).

A person may turn local discovery off on a device. It then neither
advertises nor looks on any network, for a
[pairing](contact.md#pairing) neither. A device advertises and looks only
on the networks its service listens on: one that listens on a single
address, on that address's network alone.

Each device advertises with DNS-SD over multicast DNS (RFC 6762, RFC 6763),
service type `_cardinal._udp`, with two TXT records, each the letter, `=`,
and hex of a **tag**, `nonce (8) || first8(BLAKE3.keyed_hash(k, nonce))`:

- `t=`, for the person's own devices, with `k = derive("discovery",
  discovery secret)`. The discovery secret is a random 32-byte value kept
  in the owner's account space.
- `c=`, for their trusted contacts, with `k = derive("presence", presence
  secret)`. The **presence secret** is a random 32-byte value kept in the
  account space too, one for the person, and given to each trusted contact
  in field 2 of the person's [reach node](profiles.md#reach) in the
  relationship they share. A device whose person has given it to nobody
  leaves `c=` out.

Each nonce changes every time the advertisement is refreshed, and the two
tags have nonces of their own.

A device that sees an advertisement checks `t=` against its own discovery
secret, and `c=` against each presence secret its trusted contacts gave
it: one keyed hash per trusted contact per advertisement seen. A match is a
device of that person, and it connects to the address as it would to one
their host named, and only then knows whom it reached: the session proves
the device's key. Anyone else learns only that some device of this kind is
present. The advertisement names no identity, and successive advertisements
cannot be linked, except by the trusted contacts of its person, who can
recognize them anywhere: that is what the secret is for.

**A tag is a hint to try, and nothing more.** Nothing stops one being
recorded and shown again elsewhere, and nothing needs to: a device that
answers a replayed tag gets a session with nobody, since only the device
the tag came from can finish the handshake. So no time goes into a tag,
and software never shows a contact as nearby from a tag alone, only from a
session. It MAY limit how often it tries any one advertisement. One limit
is known: a device that tries a replayed tag tells whoever replayed it that
a device nearby recognizes it, one of that person's own or a trusted
contact's.

**The presence secret follows trust.** It is given only to trusted
contacts, since only they get a session
([contact.md](contact.md#who-a-person-knows)). When the person refuses
someone, or stops trusting them, their device makes a new secret, keeps it
in the account, and sets it in every relationship where it is still given;
the one who lost it learns nothing from the old one after that. Where two
of the person's devices make one at the same moment, both stand until the
next is made: a device advertises with the one whose account node has the
lowest id, and contacts check against each value that field 2 of the
person's reach node holds now, never one it held before.

Rendezvous also passes local addresses between a person's own devices, and
to a contact whose observed address shows it is behind the same router
([Rendezvous](#rendezvous)), so devices that meet through a host on one
network connect locally too.

Other carriers find each other the same way, with the same two tags: over
Bluetooth Low Energy, in the advertisement
([carriers/ble.md](../carriers/ble.md)).
