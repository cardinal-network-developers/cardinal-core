# Proposal: short invitations

**Draft, 2026-12-05. Not normative.** Written for the author, and then for
a cryptographer. Nothing in [spec/](../spec/) changes until it is agreed.
Lengths are *computed* with encoding.md's rules; anything marked *to check*
was not checked against its source.

**Decided by the author, 2026-12-05.** Include the inviter prefix by
default, provided it prevents collisions and the new form roughly halves
the string. With the prefix it is 86 characters for IPv4 against 190 today
(45%), and 107 for IPv6 or a 16-character host name against 211 (51%). The
prefix is 80 bits of the identity id: finding another identity whose id
starts with the same 80 bits takes about 2^80 identity generations, each
including a root key generation, and two real identities sharing one is
negligible below about 2^40 identities.

## What it is for

The author: "Could it just send a shared ephemeral secret and the
destination with optional recommended name? It just needs to get past the
filter and not be guessable."

Today's invitation ([contact.md](../spec/contact.md#invitations)) is about
200 characters: 190 for an IPv4 endpoint and a three-letter name, 211 for
IPv6 (computed). It carries the inviter's identity, the responder's static
X25519 key, an endpoint, a 16-byte secret, uses, a suggested name, `for`
and `recovery of`. A string that long does not survive every channel a
person would use (a text message split in two, a chat app that cuts or
rewraps it, reading it aloud), and it is long enough to look like spam to
a filter.

Requirement served: **R6**, "meet someone once … by an invitation sent any
way at all".

## The design in brief

1. **An invitation is a secret and an endpoint.** Optional: a suggested
   name, an 80-bit prefix of the inviter's identity id, and `recovery of`
   for recovery invitations. Everything else moves to the inviter's account
   or into the session.
2. **A second handshake mode for invitations**, in which the secret is
   mixed in first. The initiator needs no key of the responder's; the
   responder sends its static key, encrypted, in its response. Both packets
   keep today's sizes.
3. **Silence is kept**: `mac1` is keyed by the secret, so a device answers
   only someone who holds an outstanding invitation's secret, as now.
4. **The secret stays 128 bits.** In this mode a recorded initiation lets
   anyone guess the secret offline, so it must not be guessable.
5. Length: **67 characters for IPv4, 88 for IPv6, 88 for a 16-character
   host name**, `cardinal:` included (computed).

## 1. Checking the analysis

The analysis the author was given, step by step against link.md and
contact.md.

**"The secret already authenticates both sides through the handshake
(link.md step 5)."** Partly. Today the secret is mixed at initiator step 5,
after `MixKey(X25519(e, R.x25519))`, and the encrypted static's tag proves
it; the responder tries invitation secrets only after its own static fails.
So the secret does authenticate the initiator as a holder of the
invitation, and the responder as one too, since the transport keys depend
on it. But today the responder is also authenticated as the holder of the
static key the invitation names, and that is what the short form gives up
(section 4).

**"Mixing it first lets the first message be encrypted under it, so the
responder stays silent to strangers and the static key is not needed."**
Yes, with two changes the analysis did not state: `mac1` must be keyed by
the secret, since today's is keyed by the responder's static key
([Silence](../spec/link.md#silence)); and the responder must then send its
static key in its response, so that the session is still bound to a link
key that a device claim can be checked against
([Identity binding](../spec/link.md#identity-binding)). That is Noise's
`IXpsk0` shape: the pre-shared secret first, the initiator's static in the
first message, the responder's in the second. The response has room for it
(section 3).

**"The inviter identity is learned and checked in session."** It is
learned in session: the device claim names it, and each side already MUST
check the other's device against the claimed log
([Accepting](../spec/contact.md#accepting), step 3). What is lost is the
check against an identity named in advance (section 4). In an
introduction, the invitee's device knows whom it expects from the
introduction node, and checks that.

**"Uses and `for` are enforced only by the inviter, so they stay in its
account."** Yes: contact.md has the inviter count uses in the account and
check `for` against the proven identity. Nothing on the invitee's side
reads either. They move to the account's invitation node.

**"The suggested name and `recovery of` can be sent in session."** The
name can: `hello` already carries one, and the inviter's device sends a
`hello` too. `recovery of` should stay in the invitation, as an optional
field: a guardian's device must know, before its person acts, that this is
a recovery for someone, and whether it names them or leaves it to the
guardian to name (interface.md's error 6, "needs for", is how `accept` asks
the guardian for it). Only recovery invitations carry it, so ordinary ones
stay short.

**"The secret must stay 128 bits because a recorded initiation allows
offline guessing."** Yes, and it is new: today an attacker who records an
initiation cannot test a guess without `X25519(e, R)`, which needs a
private key. In the short mode, `mac1` and the encrypted static's tag
depend only on the secret and the packet, so a guess is one hash. Sixteen
random bytes keep that out of reach.

**"A PAKE could make it a few words but adds a primitive whose post-quantum
versions are research."** Partly corrected: CPace is already in the suite,
for pairing, so a PAKE adds no primitive. What it would cost: the inviter's
device would have to answer PAKE messages from anyone who reaches its port
while the invitation is outstanding, breaking silence there; guesses are
online and limited, so the code is retired after a few wrong ones, and a
code sent by mail and used days later meets the same limit; and CPace is
"quantum annoying", not post-quantum (Eaton and Stebila, as remembered, *to
check*). Not proposed; recorded in section 6.

**What the analysis missed.**

- **Bluetooth** ([carriers/ble.md](../carriers/ble.md)): "Only the device
  whose static key an invitation names advertises its one-time tag." With
  no static key named, any device of the inviter that holds the invitation
  may advertise it, and whichever is found answers. That is better: an
  invitation naming a host can now be taken up over Bluetooth by a phone
  of the inviter that is in the room.
- **Packets that say "invitation".** Today an invitation initiation has
  1088 zero bytes where the ML-KEM ciphertext goes, and its response the
  same, so an observer can tell invitation sessions apart. The short mode
  fills those bytes with random ones, and both packets look like any
  other.
- **The initiator's static.** Today it is encrypted under keys that need
  `X25519(e, R)`. In the short mode it is encrypted under the secret and
  the initiator's ephemeral key only, so whoever holds the invitation and
  recorded the initiation learns which device used it (section 4).
- **The rekey.** Today the device proof is sent first and the rekey right
  after it. In an invitation session the claims and `hello`s should come
  after the rekey, so that a later quantum computer, given the invitation,
  cannot read who met whom.

## 2. The invitation record

| Key | Field | Type |
|---|---|---|
| 0 | kind = 6 | uint |
| 1 | | retired: the inviter's identity is learned in session |
| 2 | | retired: the responder's static key is sent in the handshake |
| 3 | endpoint | an [endpoint](../spec/hosts.md#grants) where a device of the inviter answers; may be left out of an invitation meant for Bluetooth only |
| 4 | secret | bytes(16), from the operating system's random source |
| 5 | | retired (D107) |
| 6 | | retired: uses are kept in the inviter's account |
| 7 | suggested name | text, optional: the name the inviter suggests for themselves |
| 8 | | retired: `for` is kept in the inviter's account |
| 9 | recovery of | bytes(32), optional, as today |
| 10 | inviter | bytes(10), optional: the first 10 bytes of the inviter's identity id |

The record holds no other key. A decoder that finds a secret of another
length, or a field 10 of another length, rejects the invitation.

**Text form.** `cardinal:` followed by the unpadded lower-case base32
encoding of the record, as today. A QR code holds the same string.

**Lengths** (computed: the record's encoding, base32, and the 9 characters
of `cardinal:`; port 41641):

| Endpoint | Secret and endpoint | With a 3-letter name | With the inviter prefix | Today |
|---|---|---|---|---|
| IPv4 | 67 | 75 | 86 | 190 |
| IPv6 | 88 | 96 | 107 | 211 |
| Host name, 16 characters (`gate.example.net`) | 88 | 96 | 107 | 211 |
| Host name, 30 characters | 110 | 118 | 129 | 233 |
| None (Bluetooth only) | 43 | 51 | 62 | |

About 22 characters of each are the encoding's own: the record's header,
the kind, field keys and lengths, the endpoint's carrier and its record. A
fixed binary layout would save them (secret, IPv4 address and port alone
are 45 characters, `cardinal:` included), but encoding.md has one encoding for
everything; not proposed.

**The inviter's account.** The invitation node (account kind 10) gains:
`4: uses` (uint, 1 if absent) and `5: for` (bytes(32), the only identity
that may use it). The inviter's software counts uses and checks `for`
there, as contact.md has it do today.

## 3. The handshake: an invitation mode

For [link.md](../spec/link.md#handshake), beside the existing handshake.
Notation as there. `p` is the invitation secret. The packets are type 1 and
type 2, with today's layout and sizes; only what fills them differs.

**Initiator** (holds `p` and an endpoint, knows no key of the responder):

1. `ck = h = H("cardinal 2 invite")`; `MixKey(p)`; `MixHash(counter)`.
2. Generate ephemeral `(e, E)`. `MixHash(E)`; `MixKey(E)`.
3. Fill the 1088-byte ciphertext field with random bytes; `MixHash` them.
4. The secret hint is 3 random bytes.
5. `Encrypt(I.x25519)`: the encrypted static.

`mac1` is `first16(BLAKE3.keyed_hash(m1, packet bytes before mac1))` with
`m1 = H("cardinal 2 invite mac1" || p)`; `mac2` is 16 zero bytes.

**Responder.** It checks `mac1` under its own static key, as for any
initiation. If that fails, it checks it under `m1` of each invitation its
person has outstanding, and drops the packet silently if none matches.
Otherwise it repeats steps 1 to 5 under that invitation's `p`, decrypts
`I.x25519`, applies the counter rule as for any initiation, and replies:

1. Generate ephemeral `(f, F)`. `MixHash(F)`.
2. `MixKey(X25519(f, E))`.
3. `MixKey(X25519(f, I.x25519))`.
4. `Encrypt(R.x25519)`: 48 bytes, the first 48 of the ciphertext field.
   Fill its other 1040 bytes with random bytes; `MixHash` them.
5. `MixKey(X25519(R.private, E))`.
6. `Encrypt(empty)`.

`mac1` of the response is keyed by the initiator's static key, as for any
response.

**Initiator**, on the response: decrypts `R.x25519`, computes
`X25519(e, R.x25519)` for step 5, and checks the empty payload's tag.
Transport keys are split from `ck` as for any session, under `cardinal 2
handshake`.

Then, in an invitation session, before anything else, the initiator sends
`rekey` and the responder `rekey reply`, as link.md's
[post-quantum forward secrecy](../spec/link.md#post-quantum-forward-secrecy)
has them. Only then do the device claims (or proofs) and `hello`s follow.

**Why each step.**

- `MixKey(p)` first, so the first message's encryption needs the secret.
- `MixKey(E)` as Noise does in its psk modes: without it, every
  initiation under one `p` would encrypt the static under the same key.
- Each `k` encrypts once: the initiation's after `E`, the response's two
  after `X25519(f, E)`.
- The initiator proves its static key when its first data packet
  authenticates, since the keys depend on `X25519(f, I)`; the responder
  proves its static key by the empty payload's tag, which depends on
  `X25519(R, E)`. The rule that a responder confirms a counter only after a
  data packet authenticates is unchanged.
- **Both packets keep their sizes**: 1216 and 1180 bytes. The response
  carries its 48-byte encrypted static inside the 1088 bytes where an
  ML-KEM ciphertext would be; a longer response (1228) would not fit beside
  a relay's 8-byte header within 1232.

**Cost to the responder.** One keyed hash of about 1.2 KB per outstanding
invitation, for each initiation whose `mac1` fails under its own key:
microseconds. Invitations are single-use by default, so a device has few.
The 3-byte hint cannot narrow the search: whatever lets the responder find
`p` from a packet before it has `p` would also let an observer link two
initiations under one invitation.

**No ML-KEM step**, as today in invitation sessions: the initiator's ML-KEM
key does not fit the initiation, and the responder's is not known. The
rekey that follows at once puts ML-KEM into every key after it.

## 4. Weaker and stronger than today

### Weaker

- **Someone who reads the invitation, and can sit on the invitee's path,
  can pose as the inviter.** Today they cannot: the invitation names the
  responder's static key, and only the inviter's device holds its private
  half. In the short mode the secret is the only thing that authenticates
  the responder, so whoever holds it and receives the invitee's packets
  (on the same Wi-Fi, at the invitee's provider, or by spoofing the DNS
  name of a host-name endpoint) answers as "Ana", with an identity of its
  own. The invitee ends up with a contact that calls itself Ana. Combined
  with today's weakness (the same reader can take the invitation up first,
  and become the contact the inviter thinks is Bob), that is a full
  man in the middle, where today it is half of one.

  **The inviter prefix** (field 10) closes it, for 19 more characters: the
  invitee's device checks that the identity it reaches has an id starting
  with those 10 bytes. To pass, an attacker must make an identity whose id
  matches 80 bits, about 2^80 hashes, between seeing the invitation and its
  use. An introduction gets the same check for nothing, since the
  introduction names the identity. Recommendation: software includes the
  prefix unless its person asks for the shortest form, as when reading an
  invitation aloud to someone in the room.

- **Whoever holds the invitation and recorded the initiation learns which
  device used it**: the initiator's static key is encrypted under the
  secret and its own ephemeral key only. Today that needs the responder's
  private key too. Link keys are in identity logs, so this names the
  invitee to whoever can read their log.
- **The secret can be guessed offline from a recorded initiation**, one
  hash per guess. With 128 random bits that is out of reach; it rules out
  ever shortening the secret without a PAKE.
- **The invitee sees nothing about the inviter before connecting**, unless
  the name or the prefix is included.

### The same

- A channel the attacker reads still gives them the invitation to use, as
  today: "Send invitations the way you would send a house key."
- Silence: a device answers only packets whose `mac1` proves an outstanding
  invitation's secret or its own static key.
- Against a quantum computer: no ML-KEM in the handshake, then the rekey,
  as today. Claims and `hello`s now come after the rekey, which is better.
- `for`, uses, cancelling, expiry by the inviter's own clock, reaching a
  contact again (D109), refusal: all unchanged, all the inviter's.

### Stronger

- **Short**: 67 to 88 characters with no options, about a third of today.
- **An invitation reveals no identity and no key**, to whoever sees it
  before or after its use, unless the prefix is included, and then only 10
  bytes of an id.
- **Invitation sessions look like any other**: random bytes where today
  there are 1088 zeros.
- **Any of the inviter's devices can answer** at the endpoint or over
  Bluetooth, not only the one whose static key was named: a host replaced
  at the same address still answers, and an invitation naming a host can
  be taken up over Bluetooth.

## 5. Every place that changes

- [contact.md](../spec/contact.md#invitations): the record (section 2);
  "the invitation is small because it carries no ML-KEM key" becomes
  "because it carries only a secret and an endpoint"; the account node's
  uses and `for`.
- [contact.md, Accepting](../spec/contact.md#accepting):
  1. The invitee's device connects to the endpoint (or finds a device of
     the inviter by its Bluetooth tag) and runs the handshake's invitation
     mode with the secret.
  2. The two rekey.
  3. The inviter's device sends its device claim and `hello`, with the
     suggested name from its self node. The invitee's device reconciles the
     inviter's log, checks the claimed device as today, and, where the
     invitation has field 10 or came from an introduction, that the
     identity is the one expected; if not, it ends the session silently.
  4. Then the invitee sends its claim, if it has an identity, and its
     `hello`; the inviter checks uses and `for` from its account; and
     everything goes on as steps 4 to 6 today.
- [contact.md, When the inviter is offline](../spec/contact.md#when-the-inviter-is-offline):
  "An invitation names one of the inviter's devices, by its endpoint and
  static key" becomes "names an endpoint; whichever of the inviter's
  devices is there answers".
- [contact.md, Introductions](../spec/contact.md#introductions): the
  invitee's device checks that the session reaches the introduced
  identity.
- [link.md](../spec/link.md#handshake): the invitation mode (section 3); in
  step 3, invitations no longer send a zero ciphertext, only restore does;
  the responder's search for a secret is by `mac1`, not by hint, for
  invitations; tokens keep the hint; [Silence](../spec/link.md#silence)
  names the invitation `mac1`; in invitation sessions the rekey comes
  before the claims.
- [carriers/ble.md](../carriers/ble.md): any device of the inviter that
  holds an outstanding invitation may advertise its one-time tag.
- [profiles.md](../spec/profiles.md#account): invitation node fields 4 and
  5; "A reach node names a host by its X25519 key alone, as an invitation
  does" loses its last four words.
- [crypto.md](../spec/crypto.md#derivations): nothing new is derived; the
  two new texts, `cardinal 2 invite` and `cardinal 2 invite mac1`, are
  listed with the handshake's strings.
- [interface.md](../interface.md): `invite` gains a choice of the inviter
  prefix; the invitation record shown by `invitations` loses `uses` (it is
  the node's).
- Unchanged: pairing (it exchanges full link keys and uses the ordinary
  handshake with a secret), delivery tokens to hosts, restore.

Written with `cardinal 2` strings, as the post-quantum proposal's fresh
start has them; with today's suite they would be `cardinal 1`.

## 6. Alternatives

- **Keep the static key, drop the rest**: secret, endpoint and the 32-byte
  key, about 120 characters. Keeps today's authentication of the
  responder; half the gain.
- **The inviter prefix always**: 86 characters for IPv4. The safe default,
  and section 4 recommends it unless the person asks otherwise.
- **A shorter secret with a PAKE** (CPace, already in the suite for
  pairing): a few words. Breaks silence on the port while outstanding,
  limits guesses online so a mistyped or delayed code dies, and is "quantum
  annoying", not post-quantum. Not proposed.
- **A fixed binary layout** instead of the record: 45 characters for IPv4
  with the secret alone. A second format; not proposed.
- **A shorter secret without a PAKE**: offline guessing from a recorded
  initiation makes anything below about 96 bits unsafe. Not proposed.

## 7. Test vectors needed (R22)

1. Invitation records: each endpoint kind, with and without each optional
   field, as bytes and as text; one with a 15-byte secret, refused.
2. The invitation mode: an initiation and a response from fixed keys,
   ephemerals, secret, counter and filler, with every `ck`, `h` and key;
   transport keys.
3. `mac1` under an invitation secret; a packet that matches no outstanding
   invitation, dropped.
4. The prefix check: an identity whose id matches field 10, accepted; one
   that differs in the last bit, refused.

## 8. Questions for a cryptographer

1. Is the invitation mode, as written, a sound instance of Noise `IXpsk0`
   with X25519, keyed `mac1` by the secret, and the static keys
   authenticated as section 3 says?
2. Is filling the unused ciphertext fields with random bytes and hashing
   them into `h` safe, and enough to make invitation packets look like
   others?
3. Is an 80-bit prefix of a 256-bit identity id the right size against an
   attacker who grinds identities between seeing an invitation and its
   use?
4. Should the initiator's static be hidden from holders of the secret, at
   the cost of a third message?
