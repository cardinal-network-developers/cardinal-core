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
records it in its account space ([profiles.md](profiles.md#account)). A host
may end a grant at any time: no one can be forced to keep serving. Software
SHOULD keep at least two hosts for anything important.

A person's own always-on device can grant itself to its own identity. That is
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
contacts too, and their no is an empty list. Nothing else records it: an
empty list says only that no host is named here, and nobody, the person's
own devices included, can tell from it whether they have none or would not
say. So that no device fills in what another emptied:

- **Naming a host where the list is empty is the person's act,** on the
  device that sets it. Software does it on its own only when the person
  joins, among contacts, as above. A host the person takes up later is
  named nowhere until they say where.
- **An act that cannot be finished is finished later, by the same
  device.** Naming a host takes a token registered with it. Where the host
  cannot be reached when the person joins or says yes, the device keeps
  their yes to itself, and names the host once it has registered the token.
  It gives that up if the list is set in the meantime, by any device: what
  was set is later than the yes it kept. No other device acts on it, and
  nothing in the space or the account records it. So a no is always
  written, as a `set` of an empty list, where the list is empty already
  too: a yes kept on another device gives way to nothing else. Where the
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

The relationship with a contact is the exception. Their devices have a host
of the person's from it already, so there is no question to ask: software
names the person's hosts there when the list is first set, and a device
that becomes a host adds itself. No other device adds to a list already
set.

Leaving a space empties the list, and a later offer of the space asks
afresh.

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
  asker as it would one its own host named.

A person's devices can tell each other what they missed when they meet, so a
device coming back from being offline needs only one of them, not a host and
not a mailbox ([sync.md](sync.md#when-to-sync)).

This cannot replace hosts altogether. A device with no session at all must
reach something that can receive a connection, and a person's devices behind
NATs cannot. That is what a host, or a device with a forwarded port, is still
for.

Trusted contacts can help each other too, as hosts: one grants the other
`rendezvous` and `relay` with a small quota class, which gives consent, a limit
and a way to end it. Such a helper introduces two identities only if both
trust it, neither has set it to [no introductions](contact.md#who-a-person-knows),
they share a space it is in, and both agree when asked. It names no
space, and what the two send afterwards is end to end, so it learns of no other
space they share. It does learn that they are talking, and a relay sees how
much and when.

## Devices that help

A device **helps others** while it is plugged in and its network is not
metered. Nothing else about a device decides it: not what kind of device it
is, nor whether it is always on, nor whether it is a host. A host's part is to
be reachable, through a forwarded port or a public address, and that is all
it has that other devices lack.

A device that helps others relays for its person's devices
([above](#help-from-a-persons-own-devices)) and carries its groups' calls
([profiles.md](profiles.md#calls-guidance)). One that does not refuses both,
answering `relay` with busy. Software that knows a device's power and network
says so, and a phone helps only once its software has said it is plugged in.
Where nothing says, a device that can read its power supply goes by it, and
one with no battery is plugged in; one that cannot is taken to be plugged in,
except a phone. A network is taken to be not metered.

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
sheet. Software updates the sheet's host whenever hosts change.

1. The new device recreates the root key and the recovery key pair from the
   phrase, and generates its own device key and link key.
2. It connects to the host without a secret and without an ML-KEM
   ciphertext, since it does not yet know the host's ML-KEM key. The host
   accepts this handshake only for the post-quantum rekey and `prove`, and
   closes the session if the first request is anything else.
3. `prove` carries the root signing key and its signature over
   `"cardinal restore" || h`, where `h` is the session's handshake hash. The
   host finds a served identity in whose log that root key is effective, and
   replies with its id. From then on the session is an owner session.
4. The device fetches the identity log by its label, appends an entry signed
   by the root that adds itself as an admin, with its proof of possession,
   and sends it with `objects`.
5. It opens the latest recovery wrap with the recovery private key
   ([identity.md](identity.md#data-recovery)), lists the labels, and opens
   each set until it finds the account space. The account space records
   everything else: other hosts, labels, spaces, and contacts.

A device restored through guardians instead holds the new root key named in
the `recover` entry. Guardians' devices deliver the `recover` entry, and
their own logs with their confirmations, to the recovering identity's hosts,
so once the recovery is in effect there, the same steps work with that root,
except that in step 5 the device opens the guardian wrap with the guardian
key it rebuilt from the shares in the guardians' confirmations.

## Staying reachable

- A device that can receive connections needs no host for itself.
- A device that cannot keeps a session with at least one host, or with one of
  its [own devices](#help-from-a-persons-own-devices), while it is awake,
  presents itself for rendezvous, and polls its mailbox when it wakes.
- A device whose person has no host keeps a session, while it is awake, with
  a host of each of a few trusted contacts, three being a good default, those
  it was last in touch with first: one of the hosts the contact's reach nodes
  name that is the contact's own device, since that is a device others can
  reach. Each of those
  contacts' devices can then find it through one of their own
  ([help](#help-from-a-persons-own-devices)), and nobody else need keep track of
  it.
- Phones MAY use the platform's push service to be woken. The push service
  learns only that a device should wake. This is an application choice, not
  a protocol dependency.

## Local discovery

On a local network, a person's devices find each other without any host.

Each device advertises with DNS-SD over multicast DNS (RFC 6762, RFC 6763),
service type `_cardinal._udp`, with a TXT record `t=` followed by hex of
`nonce (8) || first8(BLAKE3.keyed_hash(d, nonce))`. Here
`d = derive("discovery", discovery secret)`, and the discovery secret is a
random 32-byte value kept in the owner's account space. The nonce changes
every time the advertisement is refreshed.

A device of the same identity recognizes the tag and connects. Anyone else
learns only that some device of this kind is present. The advertisement
names no identity, and successive advertisements cannot be linked.

Contacts on the same network do not need discovery. Rendezvous passes local
addresses between a person's own devices, and to a contact whose observed
address shows it is behind the same router
([Rendezvous](#rendezvous)).
