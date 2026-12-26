# Link

Status: draft. Normative. The handshake requires cryptographic review before
it is frozen.

The link carries everything between two devices: an authenticated, encrypted
**session** that survives network changes, carries reliable streams and
unreliable datagrams, schedules traffic by priority, and never answers a
stranger.

## Why not QUIC or TLS

QUIC does about 200% of what is needed and is missing the essential 10%.
It assumes certificate-authority identities, negotiates versions and
algorithms in the clear, answers anyone who connects, and its specification
runs to hundreds of pages. What is needed instead:

- identities that are keys from an identity log, with no authority;
- silence to anyone who does not already know the device's key;
- sessions that roam between networks without renegotiation;
- post-quantum key agreement;
- three priority classes, so a backup never ruins a call;
- simple enough to implement from this document.

The design is the WireGuard model (fixed handshake, indexes instead of
connection state tied to addresses, MAC-gated silence)
with a small stream layer on top and ML-KEM added to the key schedule.

## Keys

Each device has a **link key** (a hybrid public key: X25519 and ML-KEM-768),
published in its identity log ([identity.md](identity.md#keys-and-powers)).
A device opens and accepts sessions only with:

- devices of its own identity;
- devices of its person's trusted contacts
  ([contact.md](contact.md#who-a-person-knows)). Each side applies this
  rule, so a session needs each person to trust the other;
- its hosts;
- initiators holding an invitation it issued, for that invitation's
  exchange ([contact.md](contact.md#accepting)), reached at an address, or
  for a [contact's help](hosts.md#a-helper-who-is-far-away) through a host;
- devices of members of a space its person joined who are not its
  person's contacts, in a session relayed through a host with a delivery
  token of each space it carries, which name those spaces and their
  successors alone
  ([hosts.md](hosts.md#rendezvous), [D327](../decisions.md#d327-members-who-are-not-contacts-are-relayed-not-introduced)).

A contact who is not trusted, or a member of a space it holds, gets no
session but relayed as above: they reach each other through hosts, or through a member
connected to both ([spaces.md](spaces.md#holding-a-space),
[D50](../decisions.md#d50-connections-follow-trust)). A device answers any
other initiation as it answers a stranger's, with silence.

A host additionally accepts initiators holding a delivery token it serves,
and any device of the person who gave the token out accepts one, from a
device it agreed to be relayed to ([hosts.md](hosts.md#rendezvous)),
and the narrow restore case in [hosts.md](hosts.md#restore). A device that
[stores for a contact](hosts.md#storing-for-a-contact) is a host here.

## Packets

Every datagram is at most **1232 bytes**, which fits every IPv6 path, so
there is no fragmentation and no path MTU discovery is required. Every packet
other than a relayed one is at most **1224 bytes**, so that it also fits when
relayed, with its 8-byte relay header
([D135](../decisions.md#d135-every-packet-fits-a-relay-and-no-smaller-limit)).
Integers are little-endian.

| Type | Packet | Size |
|---|---|---|
| 1 | initiation | 1216 |
| 2 | response | 1164 |
| 3 | retired ([D103](../decisions.md#d103-nothing-on-the-wire-for-strangers-or-the-public)) | |
| 4 | data | 32–1224 |
| 5 | relayed | 8 + an inner packet ([hosts.md](hosts.md#relay)) |
| 6 | probe | 28 ([hosts.md](hosts.md#probe)) |
| 7 | probe answer | 12 ([hosts.md](hosts.md#probe)) |

### Initiation (type 1)

| Field | Bytes |
|---|---|
| type = 1, then a 3-byte secret hint | 4 |
| sender index | 4 |
| counter (u64), authenticated, not encrypted | 8 |
| ephemeral X25519 public key | 32 |
| ML-KEM ciphertext to the responder's link key | 1088 |
| encrypted initiator static X25519 key | 48 |
| encrypted empty payload | 16 |
| mac1 | 16 |

### Response (type 2)

| Field | Bytes |
|---|---|
| type = 2, then 3 zero bytes | 4 |
| sender index | 4 |
| receiver index | 4 |
| ephemeral X25519 public key | 32 |
| ML-KEM ciphertext to the initiator's link key | 1088 |
| encrypted empty payload | 16 |
| mac1 | 16 |

### Data (type 4)

| Field | Bytes |
|---|---|
| type = 4, key phase (0 or 1), then 2 zero bytes | 4 |
| receiver index | 4 |
| counter (u64) | 8 |
| ChaCha20-Poly1305 ciphertext of frames, nonce = 4 zero bytes ∥ counter, associated data = the 16 header bytes before it | rest |

**Indexes** are random 32-bit values chosen by each side for each session.
They are the session's only identifier on the wire, so a passive observer
cannot link sessions, and a session does not depend on addresses.

## Handshake

The handshake follows the Noise IK pattern, with a KEM step added. It is
written out in full here so that it can be implemented without the Noise
framework.

Notation: `H(x) = BLAKE3(x)`. `MixHash(x)`: `h = H(h || x)`.
`MixKey(x)`: let `o` be 64 bytes of `BLAKE3.derive_key("cardinal 2
handshake", ck || x)` output; `ck = o[0..32]`, `k = o[32..64]`.
`Encrypt(p)`: `c = ChaCha20-Poly1305(k, nonce 0, aad = h, p)`, then
`MixHash(c)`. Each `k` encrypts at most once.

Let `R` be the responder's link key and `I` the initiator's.

**Initiator**

1. `ck = h = H("cardinal 2 handshake")`; `MixHash(R.x25519)`;
   `MixHash(counter)`.
2. Generate ephemeral `(e, E)`. `MixHash(E)`.
3. If the responder's ML-KEM key is known: `(ct, ss) = Encaps(R.kem)`,
   `MixHash(ct)`, `MixKey(ss)`. It is unknown only when connecting with an
   invitation, which carries just an X25519 key; then the ciphertext field
   is 1088 zero bytes and nothing is mixed. A responder that receives a
   zero ciphertext MUST require a secret at step 5, except in the restore
   case ([hosts.md](hosts.md#restore)), which carries no secret and relies
   on the rekey that follows.
4. `MixKey(X25519(e, R.x25519))`. The **secret hint** in the header is then
   `first3(H(p)) XOR first3(BLAKE3.keyed_hash(ck, "hint"))` if a secret `p`
   is used at step 5, and 3 random bytes otherwise. The mask is fresh for
   every initiation, so the hint links nothing; a responder that has
   computed `ck` this far unmasks it and finds the matching secret by
   lookup.
5. If this handshake uses a secret `p`, `MixKey(p)`. The secret is an
   invitation secret ([contact.md](contact.md)), or, toward a host,
   `derive("token", delivery token)`.
6. `Encrypt(I.x25519)`. This is the encrypted static. Its tag proves the
   KEM step and the secret.
7. `MixKey(X25519(I.private, R.x25519))`.
8. `Encrypt(empty)`. Its tag proves that the initiator holds the private half
   of the static key it names, and that the counter is its own
   ([D336](../decisions.md#d336-an-initiation-proves-who-sent-it)).

**Responder** repeats these steps to decrypt. It first tries without a
secret; if the static decrypts to a key it accepts, it continues. Otherwise it
tries the invitation secrets and tokens whose hint matches, and drops the
packet silently if none works. It then does step 7 and checks the tag of
step 8, and drops the packet silently if that fails. It does so too unless the
counter is greater than the last one it took for that static key, which it
then replaces. Only then does it reply:

1. Generate ephemeral `(f, F)`. `MixHash(F)`.
2. `MixKey(X25519(f, E))`.
3. `MixKey(X25519(f, I.x25519))`.
4. If the initiator's ML-KEM key is known (always, except during an
   invitation): `(ct2, ss2) = Encaps(I.kem)`; `MixHash(ct2)`; `MixKey(ss2)`.
   Otherwise the ciphertext field is 1088 zero bytes and is not mixed.
5. `Encrypt(empty)`.

Nothing shows that a log's owner holds an X25519 key it lists, so two logs may
list one with different ML-KEM keys. The responder then uses the one in its
own person's log; if that has none, the one with which a session's device
claim last checked out; and until there is one, a different one for each
initiation, so that nobody is kept out by listing another's key
([D337](../decisions.md#d337-readings-from-the-fixes-after-the-review)).

**Nothing is answered before step 8's tag is checked.** Everything up to
step 6 can be made by anyone who knows both public keys, and everyone who
shares a group with two people knows theirs. A device that answered then
would tell them whether its person trusts the one they named, and that it is
on ([Silence](#silence)). A dropped initiation MUST leave nothing behind that
could be told from outside, and changes nothing the device keeps.

A replayed initiation carries a counter already taken, and gets no answer. An
initiator that hears nothing makes a new initiation, with a greater counter;
it never sends one twice. Initiators use `max(last counter + 1,
milliseconds since 1970)` and SHOULD persist it. The responder keeps any
existing session with that static key until the first data packet of the new
one authenticates.

**Transport keys.** Both sides take 64 bytes of
`BLAKE3.derive_key("cardinal 2 handshake", ck || "split")`. The first 32
bytes key initiator-to-responder traffic and the last 32 bytes key the
reverse.

### Post-quantum forward secrecy

The handshake's ML-KEM steps protect against a future quantum computer
unless a device's link private key is later stolen. To close that gap, the
initiator MUST send a `rekey` frame carrying a fresh ephemeral ML-KEM public
key immediately after its `device claim`, and the responder answers with
`rekey reply`. Both then derive new transport keys from
`BLAKE3.derive_key("cardinal 2 rekey", ck || ss)` (64 bytes, split as above),
switch the key phase bit, and set `ck` to the first 32 bytes of
`BLAKE3.derive_key("cardinal 2 rekey", ck || ss || "ck")`. The `ck` that this
first rekey leaves also gives the binding a restoring device signs
([hosts.md](hosts.md#restore)).

The session's initiator starts the same exchange every two minutes of
activity, meaning two minutes since the last rekey with at least one
packet sent or received since, or every 2^40 packets, whichever comes
first. Only the initiator
sends `rekey`, so the two sides never start one at once. Packet counters
continue across key phases; they never
reset within a session. The responder sends `rekey reply` in the old
phase, then takes the new receive key, and switches its sending key on the
first packet that authenticates under it; the initiator switches both
directions when it processes the reply, and acknowledges at once, so that
packet follows. A repeated `rekey` gets the same reply. Each side accepts
the previous key phase for five seconds after its own switch ([D168](../decisions.md#d168-twelve-wire-readings)).

Receivers MUST reject replayed data packets, with a sliding window of at
least 2048 counters, as in WireGuard. The window is updated only after a
packet authenticates.

### Silence

`mac1` is `first16(BLAKE3.keyed_hash(m1, packet bytes before mac1))`, with
`m1 = H("cardinal 2 mac1" || R.x25519)`, where `R` is the packet's
receiver, the responder for an initiation and the initiator for a
response, as in WireGuard. Only a party that knows the
responder's static key can compute it. **A device
MUST NOT send anything in response to a packet with an invalid mac1, or to a
handshake from an unknown static key with no matching invitation, or to one
whose sender has not proved that it holds the key it names,** nor to a
probe that carries no tag it recognizes ([hosts.md](hosts.md#probe)). To an
outsider, the address looks unused. Hosts also accept token holders, plus
one narrow case, restore, defined in [hosts.md](hosts.md#restore). All of
these still require mac1 and the proof of step 8.

There are no cookie replies under load, as WireGuard has
([D103](../decisions.md#d103-nothing-on-the-wire-for-strangers-or-the-public)):
only people a person deals with know a device's key, and a flood from one
of them is attributable and ends with [refuse](contact.md#who-a-person-knows).

**What a person hides, the wire does not tell.** People may let others see
their contacts, and may choose not to. Where they have not chosen to show
whom they know or trust, nothing their devices send, no answer, refusal,
error or silence, MUST let anyone else learn it, and software SHOULD see that
how long an answer takes does not either. A device asked for
something it will not give because of who asks, or because of whom it is
about, answers as it does where there is nothing to give, or, where it would
not answer a stranger, not at all
([contact.md](contact.md#who-a-person-knows)).

### Identity binding

A static key could appear in more than one identity log. Sessions are
therefore bound to a device's key, which its log ties to its link
key ([identity.md](identity.md#operations)). The handshake has already
shown that each side holds the private halves of its whole link key: the
X25519 half by the static-static step, and the ML-KEM half because the
transport keys mix a secret encapsulated to it. So the binding needs no
signature, only a claim the log can confirm ([D191](../decisions.md#d191-a-session-carries-a-device-claim-not-a-signed-proof)).

Before anything else, each side sends a `device claim` frame:
`{1: identity id, 2: the device key's fingerprint}`, 73 bytes encoded
(computed), the fingerprint 32 bytes
([identity.md](identity.md#keys-named-by-fingerprint)). The receiver MUST
check that the
key is effective in that identity's log, and that the log lists, as that
key's link key, the whole hybrid key this session used: the X25519 half as
the session's static key, and the ML-KEM half as the key this handshake
encapsulated to: for the side that opened the session, the peer's key it
was given and dialed; for the side that answered, the opener's link key
as the opener's log lists it
([D205](../decisions.md#d205-three-readings-from-the-identity-suite-round)). Checking the X25519 half alone would let anyone list
someone else's X25519 half beside their own ML-KEM half, and claim that
device once X25519 falls. Where the handshake encapsulated to no ML-KEM key
of the side that claims, as in an invitation or the restore case, the
claim rests on X25519 alone, as the handshake does. Until both claims are
checked, only `device claim`, `rekey`, `rekey reply`, `ack`, `padding` and
`close` frames may be sent, `close` so that a side that refuses a claim can
say so. A side cannot see when the other has checked its claim, so
a packet that holds any other frame and comes before that is dropped whole and
not acknowledged, and what it held is sent again; on a carrier that keeps the
order it is a protocol error, which closes the session. So a side sends no
other frame in the packet that carries its own claim, or before it. A side
checks a claim before it reads the packet after it, and takes any frame once
the claim holds and its own is sent, whether or not the first rekey is done:
on a carrier that keeps the order, what comes after a claim is never early.
A side that makes no claim sends an empty
`device claim`, `{0: 14}`, in its place, so that a claim left out is never
taken for one still on its way ([D170](../decisions.md#d170-six-readings-from-the-node-round)). Claims are omitted only in invitation sessions
whose invitee has no identity yet, in the restore case, in the first
session of [a contact's help](hosts.md#with-a-contacts-help), and by the
initiator of a session opened with a [delivery token](hosts.md#delivery-tokens),
which MAY leave its own out so that the host does not learn who deposits
([D156](../decisions.md#d156-a-token-holder-need-not-say-who-it-is)). The
host still sends its claim. An initiator that leaves it out sends the
empty `device claim`; from then on the session has no claim from it, and a
`device claim` it sends later is a protocol error, which closes the
session.

Both sides re-check the peer's log whenever it changes, and close the
session if the peer's key is no longer effective. A device that removes the
key of a device it has a session with sends it the removal first, since
nobody answers that device afterwards. And a device whose session claim
names a key removed from the claimed identity's log, as the log it holds
shows, sends the claimant the log entry that removed it before it closes
the session, whoever it is to that identity: one of its own devices or a
contact's. The entry is signed, and no secret, so a removed device that
was off when it was removed learns it the next time it reaches anyone
who knows ([D287](../decisions.md#d287-a-removed-device-is-answered-with-its-removal)). It sends it as any delivery of that log, with
only the entries it rests on (its causal past, and for a recovery the
guardians' acts it depends on), since one entry alone may not be judged;
nothing written after it, and nothing else, is served in that session. To
be answered, such a device is let finish the handshake: its static key is
taken as known where it is the link key of a removed key of a log held
([D296](../decisions.md#d296-readings-from-node-round-1217e)). Its claim then counts as checked for that delivery
alone: no other stream it opens is served, and the session closes once it
is sent. A device that learns it was removed
stops writing, and tells its person, who may
[pair it again](contact.md#pairing).

Two devices keep one session between them. When a session is established
while another with the same peer is open, both ends close the same one of
the two, by the first of these rules that tells them apart:

1. By the path each is on: one direct over IP survives one over a local
   radio, and either survives one relayed through a host, whichever came
   first.
2. Unless the two **crossed**, each end having initiated one and the two
   having been established less than 10 seconds apart, the newer
   survives.
3. Of two that crossed, one whose handshake used a secret (step 5) survives
   one that did not: its initiator opened it to take up an invitation while
   the other was open, as two contacts [reaching each other
   again](contact.md#reaching-a-contact-again) do.
4. Of two that crossed and both used a secret, the one whose initiation
   counter is greater survives: the later is the one its person is waiting
   on.
5. Otherwise the session initiated by the device with the smaller static key
   survives.

## Frames

The plaintext of a data packet is a sequence of encoded records, each a
frame whose key 0 is its type:

| Type | Frame | Fields |
|---|---|---|
| 1 | padding | 1: bytes |
| 2 | ping | (none) |
| 3 | ack | 1: largest counter; 2: delay in µs; 3: list of (gap, length) ranges |
| 4 | stream | 1: stream id; 2: offset; 3: data; 4: fin; 5: service (offset 0 only); 6: priority (offset 0 only) |
| 5 | reset | 1: stream id; 2: reason (uint); 3: final size |
| 6 | window | 1: stream id, or 0 for the session; 2: maximum offset |
| 7 | datagram | 1: channel (bytes 16); 2: data |
| 8 | path challenge | 1: bytes 8 |
| 9 | path response | 1: bytes 8 |
| 10 | observed address | 1: IP address (4 or 16 bytes); 2: port |
| 11 | rekey | 1: ML-KEM public key |
| 12 | rekey reply | 1: ML-KEM ciphertext |
| 13 | close | 1: reason (text) |
| 14 | device claim | see [Identity binding](#identity-binding) |

Ack ranges are records `{1: gap, 2: length}`, listed from the largest
counter down, written as in QUIC: `length` is one less than the number of
counters the range acknowledges, and `gap` one less than the number of
counters not acknowledged between it and the range before. The first
range starts at the largest counter (field 1) and carries gap 0; an ack
whose first gap is anything else is malformed ([D168](../decisions.md#d168-twelve-wire-readings)).

Frames other than ack, padding, and close are acknowledged. A frame of a
type a device does not know is acknowledged and ignored. Each side sends an
`observed address`, where it sees the other's packets come from, once it has
checked the other's claim and in a packet after the one that carried its own,
and again when the session moves to another
[path](#paths-and-roaming). Lost frames are
resent in new packets; packets are never retransmitted as-is.

### Streams

A stream is a reliable, ordered byte sequence. The initiator of the session
uses odd stream ids and the responder even ones. The first frame of a stream
names its **service**:

| Service | Purpose | Defined in |
|---|---|---|
| 1 | sync | [sync.md](sync.md) |
| 2 | blob | [sync.md](sync.md#blob-transfer) |
| 3 | mailbox | [hosts.md](hosts.md#mailbox) |
| 4 | rendezvous | [hosts.md](hosts.md#rendezvous) |
| 5 | relay | [hosts.md](hosts.md#relay) |
| 6 | storage | [hosts.md](hosts.md#storage) |
| 7 | ephemeral | [spaces.md](spaces.md#ephemeral-messages); calls in [calls.md](calls.md) |
| 8 | contact | [contact.md](contact.md) |
| bytes(32) | an application's own protocol | the application |

A stream gets its id when it is opened, but sends when it is written, so a
later stream often sends first. A frame with a peer stream id not seen
before opens that stream and every lower id of the same parity not yet
seen, as in QUIC. A peer that opens a stream while 4,096 it opened are still
open has broken a rule, and the session ends. A device keeps to 1,024 of its
own, since the two ends do not count one as closed at the same moment
([D337](../decisions.md#d337-readings-from-the-fixes-after-the-review)).

Messages on a stream are encoded values, each preceded by its length as a
varint. Flow control works per stream and per session, through window
frames. The initial window is 256 KiB per stream and 1 MiB per session.
A receiver opens a window as bytes arrive, never only once a message is
whole: a message of [sync](sync.md) that carries a large entry is larger than
a stream's first window, and would never come.

A `reset` ends a stream at once, in both directions. Its field 3, the
**final size**, is the offset just past the last byte its sender sent on
the stream, whether or not all of it has arrived, and every `reset` carries
it. The receiver counts the stream as having taken that much of the
session's window, and drops whatever of it arrives later, so no credit is
lost to data still on its way, as with QUIC's RESET_STREAM. A side that
receives a `reset` while it is still sending on the stream answers with a
`reset` of its own, carrying its own final size.

Its field 2, the **reason**, is one of:

| Reason | Meaning |
|---|---|
| 0 | no reason given: refused, or ended by its sender |
| 1 | service not known: the stream named a service the device does not know |
| 2 | message not known: an op or kind the device does not know, on a service whose messages have no error reply of their own |
| 3 | malformed |

A reason a device does not know is read as 0. On hearing 1 or 2, a device
tells its person what it knows ([evolution.md](evolution.md#changing-the-wire),
([D158](../decisions.md#d158-a-reset-says-why-and-sync-ignores-what-it-does-not-know))).

### Datagrams

Datagram frames are unreliable and unordered. They carry real-time media and
game state. A **channel** is a 16-byte label that an application derives,
for example `first16(H(space id || call id))`, so a call belongs to a space
and only that space's members' devices may join it ([calls.md](calls.md#channels)).

## Priority

Every stream and channel has a priority class:

| Class | Value | Used for | Behavior |
|---|---|---|---|
| real-time | 0 | calls, games | sent first; never queued behind other classes |
| interactive | 1 | a person waiting: opening a file, sending a message; [notices](sync.md#notices) | next |
| background | 2 | sync, backup, prefetch | uses only spare capacity |

Congestion control is REQUIRED. Implementations MUST pace packets and MUST
respond to both loss and rising delay. They SHOULD use a delay-based
controller for the session as a whole, and a LEDBAT-style limit (target
queuing delay of 25 ms) for background traffic, so a large sync yields
within one round trip to a call on the same network. The exact algorithm is
local; the behavior is the requirement.

## Paths and roaming

A session is bound to keys and indexes, not to an address. When an
authenticated packet arrives from a new address, the receiver sends a path
challenge there, and moves the session once the response arrives. A laptop
moving from home Wi-Fi to a phone hotspot keeps every session.

A session may have several validated paths at once: LAN, internet, and relay
through a host. Traffic goes on a direct path before a relayed one, and among
paths of one kind on the one with the lowest smoothed round-trip time
([D363](../decisions.md#d363-a-direct-path-comes-before-a-relay)). A device
whose direct path stopped working goes back to the relay, and SHOULD stay there
until a direct path has answered beside it for a while. Real-time traffic MAY
be duplicated across two paths.

A path over a local radio lasts only while the two devices are in range. A
device reached that way alone goes on looking for it over IP, and moves to
a direct IP path once one validates, as it leaves a relay.

The `observed address` frame tells a peer the address its packets came from.
It is the only function of a STUN server, and every peer performs it.

## Keepalive and idle

A session is closed after three minutes without traffic, except sessions a
device keeps open for reachability ([hosts.md](hosts.md#staying-reachable)),
which send a ping often enough to hold the NAT mapping open, and less often
once a longer timeout has been observed. An
[anchor](hosts.md#devices-that-help) sends these pings for the contacts'
devices that reached it, whose acknowledgements hold their own NATs open, so
a device asleep behind one need send nothing of its own.

A device that asks a session for an answer, by a ping or anything else that
must be acknowledged, takes as the answer an acknowledgement of something it
sent since asking, or over TCP any packet. A packet the peer sent earlier,
still on its way, is no answer: the peer may have gone since. A device that
has heard nothing for 10 seconds after asking, asking again every second,
MAY close the session.

## Carriers

Packets travel over any carrier that delivers datagrams of 1232 bytes:

- **UDP**: the default. Personal devices listen only on UDP.
- **TCP**: each packet is prefixed by its length as a 16-bit integer,
  little-endian as all are. Hosts
  MAY listen on TCP, including port 443, for devices on networks that block
  UDP. A TCP listener is visible to scanners, so only hosts use one; their
  existence is already disclosed by their role.
- **Relay**: packets wrapped and forwarded by a host
  ([hosts.md](hosts.md#relay)).
- **Local radio** (Bluetooth, Wi-Fi Direct), with fragmentation inside the
  carrier when its frames are smaller.

Above this layer, nothing can tell which carrier was used.
