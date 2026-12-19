# Proposal: post-quantum identities, and a suite for each space

**Draft, second version, 2026-12-05. Not normative.** Written for the
author, and then for outside reviewers: another model first, a
cryptographer eventually. Nothing in [spec/](../spec/) changes until it is
agreed. Where this file states a size, a cost or a detail of a standard, it
says how sure it is: *computed* is arithmetic done for this file (the
script is described in section 15), *measured* is from the benchmark report
of night build 2026-12-03.3, and *to check* has not been checked against
its source.

**Decided by the author, 2026-12-05.** Option C with a suite for each
space. Spaces nobody can succeed get no spec mechanism: people copy into a
new space and invite the others. Padding: **P-envelope** (section 9),
"if padding the envelopes has only a temporary cost for the lifetime of the
envelope then pay it": an envelope lives in a mailbox until it is fetched or
its retention ends, and stored entries are not padded.

**Decided by the author, 2026-12-12**
([D183](../decisions.md#d183-roots-are-fixed-device-keys-are-swappable)): roots
SLH-DSA-SHAKE-128s, fixed for an identity's life; device and admin keys
ML-DSA-44 in base 1, each `add_key` naming its algorithm, so that a later
base can add another and an identity moves key by key. The rest of this
proposal is being ruled point by point, review or not, for one breaking
release beside 0.1.19. Roots sign with both SLH-DSA and Ed25519, a plain AND
([D184](../decisions.md#d184-a-root-signs-twice-slh-dsa-and-ed25519)). Keys are named by
`BLAKE3(algorithm id || key)` ([D185](../decisions.md#d185-keys-are-named-by-fingerprint-algorithm-included)). Guardians sign
`endorse` and `confirm` with their persona's root ([D186](../decisions.md#d186-guardians-sign-with-their-personas-root)). Space suite 1
signs with a listed Ed25519 space key, and every device lists a space key
for every suite its software implements ([D187](../decisions.md#d187-every-device-lists-a-space-key-for-every-suite-it-implements)). Suite moves
M1–M4 (section 7), as the model refined them, are in the spec
([D190](../decisions.md#d190-a-space-moves-to-a-stronger-suite-by-its-genesis)). A
relationship moves to a stronger suite by a new genesis
([D188](../decisions.md#d188-a-relationship-moves-to-a-stronger-suite-by-a-new-genesis)). Envelopes are padded to 3 or 4 KiB; stored entries
are not ([D189](../decisions.md#d189-envelopes-are-padded-stored-entries-are-not)). A session carries a device claim, not a signed
proof ([D191](../decisions.md#d191-a-session-carries-a-device-claim-not-a-signed-proof)). Post-quantum group calls sign with 20-second call
keys ([D192](../decisions.md#d192-post-quantum-group-calls-sign-with-20-second-call-keys)). What stays classical, section 12, is accepted
([D193](../decisions.md#d193-what-stays-classical)). The fresh start, section 13, with every base string
`cardinal 2` ([D194](../decisions.md#d194-a-fresh-start-and-the-base-strings-say-cardinal-2)). Section 2's hedged signing, verifying before
release, weak keys, the root from the phrase and the context strings
([D195](../decisions.md#d195-the-identity-suites-safeguards)). The identity suite is ruled in full,
and is now in the specification ([crypto.md](../spec/crypto.md#the-identity-suite)).

## What changed from the first version, and why

The first version (2026-12-03, and its revision after
an internal review, not published) proposed one
post-quantum suite for everything: ML-DSA-44 on every space entry,
SLH-DSA-SHAKE-128s roots, X-Wing in `seal`, envelopes of 4 KiB. That was
option B of the freeze list's
[root-key decision](freeze-list.md#5-the-root-key-decision).

The author asked three questions about it: could everyday signatures stay
on Ed25519; could a space declare its own suite; and how far is SLH-DSA to
be trusted. Then, on 2026-12-05, he chose **option C with per-space
suites**, which this version writes out:

- **Identities are post-quantum from birth.** Roots sign with SLH-DSA *and*
  Ed25519, and both must verify. Devices sign identity entries with
  ML-DSA-44. An identity can never change its root's suite safely
  ([section 1](#1-why-identities-cannot-wait-and-spaces-can)), so this is
  fixed at the fresh start.
- **Each space names its suite** in its genesis, beside its base. Space
  suite 1 is today's: Ed25519 entries, today's hybrid seal. A post-quantum
  space suite is sketched (section 5), not built.
- **An owned space moves to another suite by succession**, and section 7
  says what the succession rules must add so that a forger of the old suite
  cannot undo the move.
- **Spaces nobody can succeed move by people, not by a rule** (the author,
  2026-12-05): a group whose owner is gone is copied into a new group; a
  relationship is made again, the ordinary way (section 8).
- **Signature and key lengths come from the suite**, so the base must read
  the protocol record before anything a suite decides (section 6).
- **Sizes should not tell a host which suite a space uses** (section 9):
  padding to size classes shared by all suites.

Dropped, because they no longer apply: X-Wing (today's seal stays; section
14), envelopes and inline notices of 4 KiB as a consequence of the suite
(they come back only with padding, section 9), call keys in suite 1 spaces
(they stay for a post-quantum space suite), and "nothing stored is signed
with Ed25519". Kept: guardians act with their persona's root (section 4),
the device claim in place of the device proof (section 10), the weak-key
rule, context strings, hedged signing, keys named by fingerprint in the
identity log, and verifying every signature before release, now extended
to Ed25519.

## What it is for

Requirements served ([requirements.md](../requirements.md)):

- **R21**, what is signed and stored keeps its meaning forever. Today a
  future quantum computer could change what any identity log means
  (section 1).
- **R4**, a lost device is cut off, and **R19/R20**, recovery. Both rest on
  root and device signatures, and on guardians' signatures in their own
  logs.
- **R22**, a second implementation from the documents alone: section 17
  lists the vectors.

requirements.md lists "Post-quantum signatures now" as not required,
"decided once, on the freeze list, before anyone outside the family depends
on Cardinal". This is that decision. If agreed, the row changes to say what
is decided: identities now, spaces by suite.

## The design in brief

1. **One identity suite, fixed by the base.** Roots: SLH-DSA-SHAKE-128s and
   Ed25519 together, a 64-byte key and a 7,920-byte signature, valid only
   if both halves verify. Device and admin keys: ML-DSA-44. Link keys,
   identity encryption keys and `seal` stay as today: X25519 with
   ML-KEM-768.
2. **Identity-level keys are named by a 32-byte fingerprint** in signatures
   and wherever a record names them; the key itself is in the log.
3. **Guardians act with their persona's root**, so that an ML-DSA break
   cannot forge a recovery.
4. **Space suites are documents named by hash.** A space's genesis names
   one, in its protocol record. Space suite 1 is today's Ed25519. Each
   device lists in its identity log a **space key** for each space suite
   its software implements, with a new identity op.
5. **The signature record's lengths come from the suite.** A device reads
   the protocol record first, and holds what names a suite it does not
   know as "cannot check", never as malformed.
6. **Moving an owned space to another suite** is a succession. A move to
   a suite that names the old one as replaced stands over every successor
   named in the old suite, and a device that followed one never goes back.
7. **Spaces with no owner who can act** move by people: a new group, or a
   new relationship. One rule in contact.md lets two contacts replace their
   relationship.
8. **Padding**: envelopes, and if the author wants it stored entries too,
   are padded as if every signature were 2,560 bytes, to one of a few size
   classes.
9. **Every signature is verified before it is stored or leaves the
   device**, Ed25519 included; weak ML-DSA and small-order Ed25519 keys sign
   nothing.
10. **A fresh start**, as at 0.1.13: the identity suite is new, so nothing
    is carried over.

## 1. Why identities cannot wait, and spaces can

### Roots

Validity is a pure function of the set of entries, judged again by every
new contact and device, years later, from entries that carry no trusted
time ([identity.md](../spec/identity.md#evaluating-a-log)). A root replaces
itself, and two concurrent replacements of the same root leave two roots in
effect: the identity is **contested**. In the model a self-replacement is
exempt from `revoked3` ([model/rules.md](../model/rules.md)), so a
replacement written with parents from before the real one is valid beside
it. Whoever can compute the private key of any root the log has ever held
can therefore write such a replacement at any time. An identity with no
guardians is then **frozen** for good (F2); one with guardians is contested
until they recover it, and if their confirmations can be forged too, frozen
(F1). Checked again against identity.md and rules.md for this version; the
freeze list checked it independently.

**Replacing the root later does not help.** The replaced root stays in the
log, and a forged second replacement of it still contests the identity. So
an identity cannot move its root to a new suite safely: the root's suite is
chosen once, at genesis. That is why the root must be post-quantum now, and
why it is hedged (below): it is the one key that cannot be swapped out.

### Device keys in the identity log

A removed device key that writes with old parents gains nothing: revocation
discards whatever is not in the causal past of its removal. But a device or
admin key that is **still in effect** when its algorithm falls can be used
by the forger like the real device: add a device key of its own, set an
encryption key it knows, and read what the identity encrypts afterwards
(the first version's section 2, "What an ML-DSA break costs", applies to
any algorithm). An Ed25519 device key in the identity log would hand all of
that to whoever first breaks Ed25519, for every identity at once. So devices
sign identity entries with ML-DSA-44. Pairing is rare, so the cost (about
6 KB more per device added, section 15) is paid rarely.

Unlike the root, a device key's algorithm could be changed later: the root
removes the old keys and adds new ones, and revocation takes care of what
the old keys write afterwards. That is why the root is hedged and device
keys are not; question 2 asks whether that is the right line.

### Spaces

A suite 1 space entry is signed by an Ed25519 space key, and stays so in
this design. What a quantum forger can do there is narrower than it looks:

- **Only an insider can write.** A sealed entry is encrypted under an
  epoch key ([spaces.md](../spec/spaces.md#entries-and-sealed-entries)),
  sealed to members with ML-KEM-768 in the mix. A forger who holds no epoch
  key of the space cannot make a sealed entry any member takes. So the
  forgers are those who ever held one of its epoch keys: members, members
  who left or were left out of a successor, and their devices, removed or
  stolen ones included.
- **What an insider gains.** It writes as any member, with old parents
  (backdating gains nothing only against removed keys), including
  `add_member` as an admin, which brings it the keys of epochs written
  after; and a rival `succeed` as the owner (section 7).
- **Confidentiality is already post-quantum** against everyone else.

So a space can stay on suite 1 while Ed25519 holds, and move by succession
before it falls. A succession commits to the old space's history by hash
(the cut and the pinned logs), and the successor's own entries are signed
in the new suite, so nothing written in the old space afterwards reaches
it. That is the case for per-space suites: everyday signatures stay at 64
bytes, and only the spaces that need it, or all of them later, pay for a
post-quantum signature.

### How far SLH-DSA is to be trusted

The author asked. Plainly:

- **The mathematics is the most conservative on offer.** SLH-DSA's security
  rests on properties of its hash function (here SHAKE256) and nothing
  else: no lattice, no curve. It is SPHINCS+, in the NIST process since
  2017, standardized as FIPS 205 in August 2024 (sure).
- **The implementations are young.** Of the two pure-Rust crates measured,
  RustCrypto's `slh-dsa` says it has "never been independently audited",
  and its seed-based key generation is a hidden function "not intended for
  general use"; `fips205` claims constant-time signing, checked by its
  authors, and no audit (benchmark report, 2026-12-03; measured).
- **Signing is fragile under faults.** A single fault while signing can
  give a second one-time signature under one key, from which signatures
  can be forged ("grafting trees", Castelnovi, Martinelli and Prest, 2018;
  Genêt and others, 2018; as the review cites them, *to check*). Verifying
  before release closes the known attacks (section 2).

So the root is SLH-DSA **and** Ed25519, both required. A bug in an SLH-DSA
verifier that accepts a bad signature, or a fault that leaks SLH-DSA's
key, still leaves the forger needing the Ed25519 key; a quantum computer
still leaves it needing SLH-DSA. A root is as strong as the stronger of the
two. The cost is 96 bytes per root signature and 32 per root key.

## 2. The identity suite

The base fixes it. Every identity has it; none can change it.

| Purpose | Primitive | Reference |
|---|---|---|
| Hash, KDF, MAC | BLAKE3 | BLAKE3 specification |
| Root signatures | SLH-DSA-SHAKE-128s, pure, hedged, **and** Ed25519 | FIPS 205; RFC 8032 with ZIP-215 rules |
| Device and admin signatures | ML-DSA-44, pure, hedged | FIPS 204 |
| Key agreement and sealing | X25519 and ML-KEM-768, as [crypto.md](../spec/crypto.md#sealing) has them today | RFC 7748, FIPS 203 |
| AEADs, CPace, mnemonic | as today | |

### The root: two signatures, both required

- A **root key** is `bytes(64)`: the SLH-DSA-SHAKE-128s public key (32)
  followed by the Ed25519 public key (32). Its fingerprint is `BLAKE3` of
  the 64 bytes.
- A **root signature** is `bytes(7920)`: the SLH-DSA signature (7856)
  followed by the Ed25519 signature (64).
- Both halves sign the same bytes: `M' = 0 || len(ctx) || ctx || M`, the
  string FIPS 205's pure signing feeds to its internal function, with
  `ctx` the context string of the table below and `M` the message. SLH-DSA
  signs `M` under `ctx`; Ed25519 signs `M'` itself. So the Ed25519 half is
  domain-separated exactly as the SLH-DSA half is.
- A root signature is valid only if both halves verify, the Ed25519 half by
  ZIP-215's rules with the refusal of small-order keys
  ([crypto.md](../spec/crypto.md#signature-verification)). An `add_key` of
  a root whose Ed25519 half is of small order is not written as its table
  says.

This is a plain AND of two signatures over one string, the simplest
combiner. The IETF's composite signature draft for LAMPS combines ML-DSA
with Ed25519 and adds a prefix and a hash of the message; it has, as
remembered, no SLH-DSA composite (*to check*). Whether the plain AND needs
anything more here is question 1.

**The root from the phrase.** Today the root seed is `derive("root key",
entropy)`, used as an Ed25519 key. Now it is 80 bytes of `derive("root
key", entropy)`, BLAKE3's extended output: the first 48 are the three
16-byte seeds of `slh_keygen_internal(SK.seed, SK.prf, PK.seed)`, in that
order, and the last 32 are the Ed25519 private key. A persona's root, made
from its 32 bytes of entropy, follows the same derivation. FIPS 205 wants
key generation seeds from an approved random bit generator; this is a
departure in procedure, which the review found sound for the SLH-DSA half
(256 bits of entropy through BLAKE3).

### ML-DSA-44 for device and admin keys

A 1312-byte public key and a 2420-byte signature (FIPS 204; sure, three
crates agree). The private key is kept as the 32-byte seed `ξ` of
`ML-DSA.KeyGen_internal`, which FIPS 204 allows. Why 44 and not 65, and why
not hybrid, are unchanged from the first version (section 14); with this
design ML-DSA signs only identity entries, grants and proofs, so 65 would
cost about 2.4 KB per device added (a larger key, proof and signature), not
per message, and question 2 asks again.

### Pure signing, with a context string

Cardinal signs a 32-byte `BLAKE3` id. BLAKE3 is not an approved pre-hash, so
the pure forms of FIPS 204 and 205 are used, over the id, with a context
string of up to 255 bytes, prefixed as `0 || len(ctx) || ctx || M` in both
(sure; checked by the review). The context strings of the identity suite:

| Use | Signed by | Context | Message |
|---|---|---|---|
| identity entry, grant, any other identity-level signed object | root, device or admin | `cardinal 2 object` | the object's id |
| proof of possession, `add_key` field 5 | the key added | `cardinal 2 add key` | `binding \|\| fingerprint(key) \|\| varint(power) \|\| link key`, the link key left out for a root |
| restore `prove` | root | `cardinal 2 restore` | the handshake hash `h` |

The "2" says these are the second draft's identity suite (section 13). Space
suites have their own strings, in their own documents (section 5).

### Hedged signing, and verifying every signature before release

FIPS 204 signs with 32 fresh random bytes `rnd` ("hedged"), FIPS 205 with
fresh `opt_rand`. Both are used hedged: deterministic lattice signatures
are open to differential fault attacks, and phones are in other people's
hands. Ids leave signature bytes out, so signing twice changes nothing.
Test vectors fix the randomness through the internal functions.

Hedging does not protect SLH-DSA from faults, and Ed25519's deterministic
signing is open to a known fault attack that recovers the key from one
faulty signature and one correct signature of the same message (Romailler
and Pelissier, 2017, as remembered; *to check*). So crypto.md gains:

> A device MUST verify every signature it makes, of any algorithm, against
> the public key, before it stores it or lets it leave the device, and
> discard one that fails.

Costs (measured, desktop / laptop in power-saver): about 0.5 ms / 3 ms on a
root signature of 0.46 s / 5.5–6.3 s; 35 µs / 245 µs on an ML-DSA signature
of 0.21 ms / 1.6 ms; 20 µs / 134 µs on an Ed25519 signature of 8.5 µs / 72
µs, which more than triples it but leaves it far below a millisecond.

### Weak keys

- **ML-DSA-44.** Every 1312-byte string decodes to a key, and some keys let
  anyone sign: if `t1` is zero, the signature with `z = 0`, no hints and
  `c̃ = H(μ || w1Encode(0))` verifies for every message; the same holds when
  every coefficient of `t1` is 1023, since `1023·2^13 = q − 1` (the review's
  finding and the first version's derivation from FIPS 204's `Decompose`,
  *to check* by a cryptographer). Kept from the first version:

  > An ML-DSA-44 public key whose `t1`, decoded, has every coefficient 0 or
  > 1023 is weak: anyone can sign as it. A key of that kind signs nothing,
  > wherever it is named. An `add_key` that adds one is not written as its
  > table says, and a device refuses one offered in pairing.

- **Ed25519**, in a root's half or as a space key: today's rule, refusal of
  the fourteen encodings of small-order points, applies unchanged.
- **SLH-DSA**: no weak keys are known; verification is hash chains to
  `PK.root`.

### Link keys, encryption keys and sealing stay

Every key agreement in Cardinal already combines X25519 with ML-KEM-768, so
confidentiality is post-quantum today, and identity encryption keys, wraps,
key chains, recovery wraps and epoch keys need nothing new. The first
version replaced the hand-made combiner in `seal` with X-Wing; this version
does not (section 14).

## 3. Keys named by fingerprint

A 1312-byte key in every identity signature would add 54% to it, so a
signature in the identity suite names its key by fingerprint:

| Key | Field | Type |
|---|---|---|
| 1 | key | bytes: the fingerprint of the signing key, 32 bytes in the identity suite |
| 2 | signature | bytes: 2420 for ML-DSA-44, 7920 for a root |

The id is `BLAKE3` of `{1: body, 2: keys}` with fingerprints where the
keys were; everything else of
[encoding.md](../spec/encoding.md#signed-objects) stands. A verifier finds
the key in an `add_key` in the entry's causal past, or in the entry itself
for a genesis root and a `recover`'s new root; one it cannot find is a
signature it cannot check yet, and the entry waits.

Identity-level keys are named by fingerprint everywhere else too, at the
same 32 bytes as today: `remove_key` field 1, `recover` field 2, a wrap's
target; the account's device, placement and approval nodes
([profiles.md](../spec/profiles.md#account)); rendezvous `connect`, relay
and `addresses` ([hosts.md](../spec/hosts.md#rendezvous)); the device claim
(section 10); blobs.md's fetch order (a 1312-byte key is not a `BLAKE3`
key); interface.md's `key` and `signer` fields. Only `add_key` field 1,
pairing's field 2 and the restore `prove` carry whole keys.

Space keys are named as their suite says. Space suite 1 names them by the
32-byte Ed25519 key itself, as today: in the signature record, in `keep`
field 1, and in a call's voice.

## 4. Guardians act with their persona's root

Kept from the first version, which the review asked for (its finding 1.2).
A `confirm` is written by "any key of the guardian, in the guardian's own
log", and counts if it was valid over its own causal past; no later removal
undoes it, and a recovery is never undone. So whoever breaks ML-DSA could
forge, for a threshold of guardians, a `confirm` by one of each persona's
device keys, with parents from when that key was in effect, and put its own
`recover` in effect. The root does not help: the recovery replaces it.

**Change.** `endorse` and `confirm` are signed by the root of the guardian's
persona, in the persona's own log. In the model, `badops` allows them only
at power 3, and `confirm_ok` counts only a confirmation signed by a root. A
persona's root is held by all of the guardian's devices through the
persona node in their account, so any of them can still act. Cost: one root
signature per endorsement and per confirmation, which are rare: about 0.5 s
on a desktop, 1–1.7 s on a phone's big core and 3.4–5 s on a little one
(measured; phone figures estimated). Under this design that signature is
also hedged by Ed25519.

The first version checked the other rules that judge a signature as of its
own past (witnessing and `keep`, `set_recovery`, `object`, the state at a
cut, `recover`, a successor's genesis and `succeed`) and found `confirm`
and `endorse` the only ones; the review agreed. Nothing in this version
changes those rules except section 7, which checks succession again.

## 5. Space suites

### What a suite is

A **space suite** is a document, named by its hash as anything new is
([evolution.md](../spec/evolution.md#anything-new-is-named-by-hash)). It
says, for the entries of spaces that name it:

- the signature algorithm, its key and signature lengths, how keys are
  named in signature records and in `keep`, the message and context a
  signature covers, and exactly what a verifier accepts;
- how an epoch key is sealed to a member;
- how frames of a group call are signed;
- **which suites it replaces**: a list of suite hashes, empty for suite 1.
  A move goes only from a suite to one that names it here (section 7), so
  nobody can move a space back to a weaker suite.

The base keeps everything else: the encoding, the shape of signed objects,
entries and sealed entries, the AEADs, BLAKE3, ids, the rules of validity.
Sealing to a member uses that member's identity encryption key, which the
base fixes; so in this base every space suite seals with the base's `seal`,
and only signing really varies. A suite that sealed otherwise would need a
new kind of identity encryption key, which is a new base.

### How a space names it

The protocol record gains a field:

| Key | Field | Type |
|---|---|---|
| 1 | base hash | bytes(32) |
| 2 | | retired (D104) |
| 3 | space suite | bytes(32): the suite document's hash; left out for space suite 1 |

Only a space's genesis (`start` field 5) may carry field 3; in an identity's
protocol record it is an unknown field and changes nothing. "Left out"
means exactly suite 1, never a guess, as "no record" means exactly this
base.

- **No negotiation.** The genesis says what the space is. A device whose
  software lacks the suite cannot check the space, says so ("Update to
  check Garden club"), and does not accept it or follow into it, as
  [D112](../decisions.md#d112-a-base-changes-by-succession-in-a-space-by-root-replacement-in-an-identity)
  says for a base.
- **Who chooses.** Whoever writes the genesis: the owner, or for a
  relationship the inviter's device that makes it
  ([contact.md](../spec/contact.md#accepting)). They choose what the space
  costs and how far it trusts Ed25519. Software may decline to accept a
  space whose suite its person does not trust: that is a refusal of an
  offer, not a negotiation.

### Space keys in the identity log

A space entry is signed by a **space key** of the author's device, one per
suite, listed in the identity log by a new identity op:

| Op | Name | Fields | Signer |
|---|---|---|---|
| 11 | `add_space_key` | 1: fingerprint of a device or admin key of this identity; 2: space suite (bytes(32)); 3: public key, as that suite says | admin or root, or the key field 1 names |

- A space key is in effect while the key field 1 names is, and is removed
  with it. It signs entries of spaces of its suite and nothing else; it has
  no power in the identity log.
- A device or admin key has at most one space key per suite. Two
  `add_space_key` ops that give one key two space keys for one suite give it
  none for that suite.
- In pairing, the admin's entry that adds a device carries its
  `add_space_key` ops too, with the keys the device sent in step 5; later, a
  device adds its own when its software takes up a suite.
- The device's proof of possession does not cover its space keys, and no
  space key proves possession of itself. Listing someone else's space key
  gains nothing: an entry names its author, and a signature is checked
  against the author's log. Question 6 asks a cryptographer to confirm.

**A leak, and a rule against it.** Identity logs are not secret: contacts,
co-members and storage hosts hold them. A log whose devices list space keys
only for the suites they use tells all of those which suites the person
uses, and if the person uses suite 1 only, it says that every one of their
spaces is suite 1, whatever padding does. So: **software adds a space key
for every space suite it implements**, when the device is added or the
software is updated, whether it uses the suite or not. The log then tells
which software a device runs, which a contact learns anyway.

The authors rule in [spaces.md](../spec/spaces.md#authors) reads: the
signing key must be a space key, of the space's suite, listed for a device
or admin key of the author that is in effect at the cited head.

### Space suite 1

Today's space signatures, unchanged:

- **Entries**: Ed25519 by the device's suite 1 space key over
  `"cardinal sig 1" || id`, verified by ZIP-215 with the refusal of
  small-order keys. Signature record `{1: Ed25519 key (32), 2: signature
  (64)}`. `keep` field 1 names the 32-byte key.
- **Sealing epoch keys**: the base's `seal`, context `"space key" || epoch
  id`.
- **Group call frames**: signed by the same space key, as
  [calls.md](../spec/calls.md) has it, the voice being
  `first8(BLAKE3(space key))`. No call keys: in a space whose entries are
  Ed25519, frames gain nothing from more.
- **Sizes**: a space entry costs what it costs today (section 15).

### Space suite 2, a sketch (not built now)

What a post-quantum space suite would be, from the first version, so that
the base is written to hold it:

- **Entries**: ML-DSA-44 by the device's suite 2 space key (1312 bytes in
  `add_space_key` field 3), pure, hedged, context `cardinal space 2 entry`,
  over the id. Signature record `{1: fingerprint (32), 2: signature
  (2420)}`; `keep` names the fingerprint. The weak-key rule of section 2
  applies.
- **Sealing**: the base's `seal`.
- **Replaces**: space suite 1.
- **Group calls**: 20-second Ed25519 call keys, each bound to the device
  by an ML-DSA statement (section 11).
- **Sizes**: about 2,358 bytes more per entry than suite 1 (section 15),
  envelopes that hold 4 KiB (section 9).
- **Open in the sketch**: whether the space key could be the device's own
  identity key, under its own context string, which would save 1388 bytes
  per device and listing it at all; and whether a later, smaller signature
  (FN-DSA, once FIPS 206 is final) would serve better.

## 6. Signature lengths come from the suite

Today a signature record is `{1: bytes(32), 2: bytes(64)}`, and the node
reads exactly that (`crates/encoding/src/signed.rs`, `ObjectSignature`:
`key: [u8; 32]`, `signature: [u8; 64]`, read with `bytes_n`; checked in
node v0.1.30). A record with a 2420-byte signature is malformed before
anything else is read, so a device would call a new suite's genesis
malformed instead of saying "Update" (the freeze list's D6, point 2).

What encoding.md should say instead:

> A signature record is `{1: key: bytes, 2: signature: bytes}`. Their
> lengths, and what they mean, are the suite's: the identity suite for an
> identity entry, a grant, and every other identity-level object; for a
> space entry, the space suite its space's genesis names. A decoder reads
> both as bytes of any length and checks them only once it knows the suite.

And the order of reading, in evolution.md's "A base a device does not
know":

> A device reads an object's body, and from a genesis its protocol record,
> before anything the base or suite of that record decides. A genesis that
> names a base or a space suite the device does not know is held unjudged,
> whatever its signature records hold: the device cannot check it, and says
> so. Every other entry of that space waits with it.

A space entry other than the genesis names its space (field 1), and a
member holds the genesis before it can open any other entry, so the suite
is always known before a signature is read. Identity entries need no
lookup: the base fixes their suite.

## 7. Moving an owned space to another suite

### How

The owner succeeds the space ([spaces.md](../spec/spaces.md#succession))
with a genesis whose protocol record names the new suite and changes
nothing else that need not change. That genesis is signed by the owner's
space key of the new suite. It already carries everything the move needs:

- the **cut** (`start` field 6) and the **pinned logs** (field 8) name, by
  hash, exactly what the old space held and how it was judged; the initial
  state (field 4) is that state;
- an old-suite entry not in the cut's causal past is **not carried**, by
  the existing rules. A forger who breaks the old suite later can write in
  the old space, but nothing it writes is in a cut that already exists, so
  it never reaches the successor. No clock is involved, and devices
  converge.

Call a succession whose genesis names a suite that replaces the old
space's suite (section 5: the new suite's document lists it) a **suite
move**. A succession into any other suite is an ordinary succession, judged
by today's rules.

The "replaces" list matters because section 5 has every device list a space
key for every suite its software implements. Without it, whoever breaks
Ed25519 could write, as the owner of a suite 2 space, a "move" into suite 1
signed with the owner's suite 1 space key, and M2 below would let it stand:
a downgrade. With it, such a succession is ordinary, and needs a `succeed`
in the suite 2 space, which the forger cannot sign.

### What breaks without more, and the rules that fix it

Checked against spaces.md's succession rules, three things go wrong once
the old suite can be forged:

1. **A rival `succeed`.** "Of the successors a space's valid entries have
   named, the one with the smallest id stands", and a rival can be named
   later, with old parents, by any key of the owner in effect. Whoever
   breaks Ed25519 and holds an epoch key of the old space can write the
   owner's `succeed` naming a space of its own with a smaller id (cheap to
   grind), and devices that followed the real move would follow the rival
   ("A device can learn that the successor it followed no longer stands …
   It then follows the one that stands").
2. **A `succeed` that stops counting.** If the owner later removes the
   device whose old-suite key wrote the `succeed`, it counts only if a
   `keep` lists it, and a `keep` in the old space is signed in the old
   suite. Once the old suite is broken, or every old-suite key is removed,
   the old space "was never closed, and the devices that followed it
   return".
3. **The chain behind it.** The same rival can be written in any old-suite
   space before the one that moved, unseating an earlier succession that
   the move rests on.

Proposed rules, for spaces.md's succession section:

- **M1. A suite move is decided by its genesis.** It closes the old space
  at its cut once the genesis counts, whether or not a `succeed` names it.
  The owner still writes `succeed` in the old space, so that the trail
  leads there, but nothing depends on whether it counts.
- **M2. A suite move stands over every successor named in the old suite.**
  Among several suite moves of one space, the one with the smallest id
  stands, as now.
- **M3. A device that has followed a suite move does not go back** to any
  space before it, whatever arrives there afterwards. Of the successors of
  a space, one from which a suite move the device can check descends, by
  successions it can check, stands over one from which none does; so a
  member returning after years walks to the move.
- **M4. A suite move is kept in the new suite.** If the device that wrote
  its genesis is removed, the `keep` that keeps it is written in the
  successor, signed by another of the owner's space keys of the new suite.

The forger cannot write a rival suite move: its genesis must be signed by
the owner's space key of a suite that replaces the old one, which the
forger cannot break unless it breaks that suite too. A suite the device's
software does not have counts for nothing (M3's "can check"), so a rival
naming a suite document the forger wrote itself, listing the old suite as
replaced, is not followed. Question 3
asks whether M1–M4 close every path; they should go into
[model/rules.md](../model/rules.md) and the fuzzer before they are agreed.

### What it costs, and what it protects

- **It protects only what was written before the break.** A move made
  after the attacker could forge carries whatever the forger had already
  put in. Spaces should move while the old suite holds.
- **It is a succession**, with a succession's costs (D106, D112): members
  whose software lacks the suite stay behind until they update; work
  written beside the move stays in the old space; the state at the cut is
  stored once more as a blob.
- **The account.** Which space is a device's account is fixed by how the
  device came by it ([profiles.md](../spec/profiles.md#account)), and no
  rule makes a successor the account (freeze list F8). One sentence is
  owed: a device that follows a succession of its own account takes the
  successor as its account.
- **Old spaces as history.** Once a device follows a suite move, it shows
  the old space's history as the cut's causal past, judged as at the cut;
  what arrives there later is not history
  ([What comes across](../spec/spaces.md#what-comes-across) already says
  so).

## 8. Spaces nobody can succeed

The author, 2026-12-05: "For spaces without an owner, migration would
probably look like: 'Guys I copied all the data to New_Group and declared
myself the owner, would you like to join?' … It is a vote-with-your-feet
succession. Otherwise we'd need a formal voting apparatus, and people could
still do the former if they didn't like the result anyway." So there is no
spec mechanism for closing a space nobody can succeed.

### A group whose owner is gone

A member copies what they hold of the state into a new group, of the suite
they choose, which they own, and offers it to the others, as spaces.md's
"Starting again without the owner" already allows. Nothing new is needed.

**Cost.** The new group succeeds nothing, so its first state is the
copier's: every node in it is written by the copier, and the original
authors' signatures are not carried. Software can show where it came from
("copied from Garden club by Ana"), but nobody can check that Ben wrote
what the copy says Ben wrote, and author-owned nodes become the copier's.
Members who want to check go back to the old space, which they still hold,
for as long as its suite holds.

### A relationship

The same principle: the two make a new relationship in the new suite, the
ordinary way, in an invitation session. Checked against contact.md and
profiles.md, three things stand in the way today:

- **D109**: "A device never makes or takes a second relationship with
  someone its person has as a contact." The inviter that has a contact
  sends the genesis its record names, and the invitee that has one takes
  nothing new.
- **The contact record** names one relationship (account contact node,
  field 3), and the specification says "the relationship the two share"
  in several places: grants to a contact
  ([hosts.md](../spec/hosts.md#hosting-a-contact)), guardians, recovery,
  reaching again.
- **Offers** are never of a relationship
  ([spaces.md](../spec/spaces.md#holding-a-space)), so it cannot be handed
  over any other way.

The smallest change is one rule in contact.md's
[Reaching a contact again](../spec/contact.md#reaching-a-contact-again),
and one sentence for the rest:

> **Moving a relationship.** A side whose software moves a relationship to
> another space suite makes a new relationship space in it and sends its
> genesis, though it has the other as a contact. A side that has the other
> as a contact takes a genesis of another space when the new space's suite
> replaces the suite of the space its record names and its software has
> that suite: its contact record then names the new space, and the old one
> is kept as the history before it. Of two such made at once, each device
> takes the one with the smaller id and forgets the other.
>
> Wherever this specification says the relationship two people share, it
> is the one their contact records name.

How the invitation travels is software's choice: it can be sent as a
message in the old relationship, so neither person types anything, and a
contact through hosts only receives it by mailbox like any message. The
session is an ordinary invitation session, with every check it already
has.

**Cost.**

- Nothing is carried. The old conversation stays in the old space, which
  both keep and software shows before the new one. Each side writes again
  its own standing nodes there (its reach node, a host offer or grant, a
  guardian persona node, a read marker): software's work, one entry each.
- The old history is not committed post-quantum: once the old suite falls,
  either person, or anyone holding one of their old devices' keys, can add
  entries with old parents that software cannot tell from real ones.
  Software SHOULD show of the old relationship only what it held when it
  moved, and nothing that arrives there afterwards. A firmer answer would
  be to let the new genesis name the old space's heads, as a cut without a
  successor; that is a spec mechanism, and is not proposed.
- An invitation is spent on the move, as any use by a contact is (D109).

## 9. Sizes must not tell a host the suite

The author: "We do need a way to make sure envelope sizes match. I am not
sure we want to fix the size. But it might leak the cipher suite of the
space. For the most part that won't matter because they still won't know
what space. But they could eliminate some known spaces."

### What an outsider or a host can see

| Unit | Who sees its size | Differs by suite? | What the spec says today |
|---|---|---|---|
| Sealed entry, held or synced | storage hosts, under one label per space; relays and on-path observers as packets | yes: about 2,358 bytes more in suite 2 | [spaces.md](../spec/spaces.md#entries-and-sealed-entries): "A host sees how many sealed entries it holds, their sizes"; no padding |
| Envelope | mailbox hosts, contacts' serving devices among them, per token, and so per space | yes: suite 2 needs about 4 KiB, suite 1 fits 1 KiB | [hosts.md](../spec/hosts.md#what-a-mailbox-learns): a mailbox learns "their sizes"; at most 1024 bytes; no padding |
| Inline notice (`objects`) | the peer, a member; relays and observers as packets, without knowing the space | yes: suite 2 entries never fit 900 bytes, so every notice is `heads` and a `want` follows | [sync.md](../spec/sync.md#notices): 900 bytes |
| Link data packets | relays, on-path observers | only through what they carry | [link.md](../spec/link.md#frames): a padding frame exists; no rule to use it |
| Wraps in a sealed entry (field 4) | hosts | no: every suite seals with the base's `seal` | visible, as today |
| Group call frames | relays, observers | no: 64-byte signatures in both | |
| Call key statements | relays, observers | yes: 2.5 KB per device every 20 s, suite 2 only | none |
| Identity logs | contacts, co-members, storage hosts | yes, through the space keys listed | section 5's rule fixes it |
| Blob chunks | hosts | no | |

### The rule: pad as if every signature were 2,560 bytes

A unit is padded to a **size class** computed from a length that does not
depend on the suite: its own length, less the length of its signature
record, plus **2,560 bytes**, a reserve every suite in this base fits (an
ML-DSA-44 record is 2,460; computed). The classes, for the padded
plaintext: **3 KiB, 4 KiB, 6 KiB, 8 KiB**, and so on alternately by 4/3 and
3/2 up to the 256 KiB limit. The padding is zero bytes after the unit's
encoding, inside the AEAD, so no holder can strip it; a unit followed by
anything but the right number of zero bytes is malformed. The padded length
follows from the unit, so a signed entry still has exactly one sealed form,
and the nonce is taken over the padded plaintext.

Two places it can apply, which the author may take separately:

- **P-envelope (recommended).** The envelope's own plaintext is padded,
  classes 3 KiB and 4 KiB only; an entry whose padded length would exceed 4
  KiB goes as `heads`. Envelopes are not content-addressed, so nothing about
  ids changes. An envelope is then 3,141 or 4,165 bytes encoded, whatever
  the suite (computed), and holds an entry with up to about 1,270 bytes of
  ops, against about 590 today. R9 still holds, with a unit of about 4 KiB
  instead of 1: hosts.md's worst case becomes tokens × quota × 4.1 KiB, and
  a token's 256 outstanding envelopes about 1.1 MB.
- **P-stored (optional).** The sealed entry's plaintext is padded, for
  every space entry. Storage hosts then cannot tell suites apart either.
  Envelopes need no padding of their own, since their entry is padded, and
  their limit rises to 4,352 bytes, room for a 4 KiB-class entry; the
  inline notice limit rises to 4,608 bytes, or every notice is `heads`.

### What it costs suite 1 (computed)

| Op data | Sealed entry today | P-stored | Envelope today | P-envelope | Envelope under P-stored |
|---|---|---|---|---|---|
| 0 | 356 | 3,141 | 430 | 3,141 | 3,217 |
| 200 | 559 | 3,141 | 633 | 3,141 | 3,217 |
| 500 | 859 | 4,165 | 933 | 4,165 | 4,241 |
| 1,000 | 1,359 | 4,165 | 1,433 | 4,165 | 4,241 |
| 1,400 | 1,759 | 6,213 | does not fit | `heads` | `heads` |

- **P-envelope** costs only envelopes: about 2.5 KB more per envelope, and
  a mailbox host stores up to four times as much per token. Envelopes are
  transient and few.
- **P-stored** costs every suite 1 entry about 2.6–3.3 KB: 100,000 entries
  with 200 bytes of ops take 314 MB instead of 56 MB, more than suite 2
  unpadded (292 MB). Every notice to every neighbour is about 3 KB instead
  of about 0.6, three packets instead of one. Hiding the suite of a small
  entry costs what the largest suite's signature costs, because the gap
  between suites (2.4 KB) is larger than the entry.
- A suite 2 entry pays only the rounding: 0.4 to 1 KB at the sizes in the
  table, up to a class step above them.

### What still leaks

- **With P-envelope alone**, storage hosts see the suite from entry sizes,
  and so does anyone who sees a sync's packets. A storage host is chosen by
  a member, usually the person's own device.
- **A suite whose signature record exceeds 2,560 bytes** (ML-DSA-65's is
  3,349; SLH-DSA's far more) falls into other classes at some sizes and
  shows over many entries. Raising the reserve later is a change of the
  sealed form.
- **Call key statements** in suite 2 group calls: 2.5 KB per device every
  20 s on each link, a shape a relay or an observer can see. Sending
  dummy statements in suite 1 calls would cost about 125 bytes a second per
  device per link; not proposed.
- **Identity logs** show which space suites a device's software implements
  (section 5); with the rule there, that says nothing about use.
- **Everything that leaks today, for every suite alike**: how many entries,
  when, the number of wraps, epoch changes, successions. Within a class,
  content length is hidden better than today; across classes it is not.

**Decide before the freeze.** Padding stored entries changes the sealed
form, which is frozen. A suite added later can pad its own entries, but
then unpadded entries say "suite 1" by themselves. Envelopes are wire, and
can be padded later (W1), but a mailbox host already sees today's.

Recommendation: P-envelope now, as the author asked. P-stored only if
storage hosts outside the person's own devices are expected to matter; its
price is five to six times the storage of every suite 1 space. Question 8.

## 10. Sessions: a device claim, no signed device proof

Kept from the first version (the review's 2.3 and 4.1). Each side is
authenticated to its whole link key post-quantum by the handshake's ML-KEM
steps, outside invitations and restore, and the link key is bound to the
device and the identity by `add_key` in a post-quantum log. So frame 14
becomes a **device claim**, `{1: identity id, 2: fingerprint of the device
key}`, 73 bytes (computed), in place of today's 140-byte proof. The
receiver checks that the key is in effect in that log and that the log
lists, as that key's link key, the whole hybrid key the handshake used,
both halves: checking the X25519 half alone would let anyone list someone
else's X25519 half with their own ML-KEM half and claim their device once
X25519 falls.

Invitation sessions have no ML-KEM step and rest on X25519 and the
invitation secret, as today's proof does (section 12, and
[short-invitations.md](short-invitations.md)).

## 11. Calls

**Space suite 1**: frames signed by the device's suite 1 space key, as
today. Nothing changes.

**A post-quantum space suite**: a 2420-byte signature does not fit a
1232-byte datagram beside the sound, 50 times a second. Kept from the first
version, for such suites only: each device on a group call makes a fresh
Ed25519 **call key** every 20 seconds and binds it with a **call key
statement**, `{1: identity id, 2: space key fingerprint, 3: sequence, 4:
call key, 5: signature}`, 2,534 bytes (computed), signed by its suite 2
space key over `space id || call id || varint(sequence) || call key`. A
device takes a voice's frames under a call key for 30 seconds, by its own
clock, after that key's statement reached it. The threat is a member's
device with a quantum computer speaking as another member while the call
lasts; a 2026 estimate puts a 256-bit curve key at minutes (Babbush and
others, arXiv 2603.28846, as the review cites it), so a key that lasts a
call could be broken while in use, and one that lasts 30 seconds should
not. A clock is fine here: frames are live only and nothing is stored or
computed from them. Cost: about 125 bytes a second per device per link, and
well under 0.1% of a core (measured on the desktop, estimated on phones).

## 12. What stays classical against a live quantum attacker

- **Suite 1 spaces**, against an insider, once Ed25519 falls: section 1.
  They move by section 7 before then.
- **Pairing**: CPace over Ristretto255, argued "quantum annoying" (each
  guess costs a discrete logarithm; Eaton and Stebila, 2021, as remembered,
  *to check*). Three guesses against 33 bits in a 10-second window.
- **Invitations**: authenticated by X25519 and the invitation secret, then
  rekeyed with ML-KEM; nothing lasting can be forged, since what follows is
  signed in post-quantum logs.
- **Restore**: the host is authenticated by X25519 alone until the rekey; a
  quantum impersonator can withhold the account but not forge it, nor use
  the `prove`, a root signature over its own session's `h` (7,994 bytes,
  computed; seconds to sign on a phone, estimated).
- **Group calls**, in suite 1 spaces as today, and in post-quantum ones by
  section 11.

## 13. A fresh start

Nobody outside the author's family uses Cardinal, drafts promise no
compatibility, and an identity cannot move its root (section 1). So, as at
0.1.13:

- **The identity suite replaces today's in the draft**; nothing is carried
  over. Each person starts a new identity, pairs their devices, meets their
  contacts again, and copies their files in.
- **Strings.** Every `cardinal 1` text the base uses becomes `cardinal 2`:
  the derivation prefix, the handshake, rekey, `mac1` and pairing strings,
  and the context strings of section 2. A phrase that made a root before
  makes an unrelated one now, and old and new devices fail at the
  handshake, plainly. Space suite 1 keeps its own strings
  (`"cardinal sig 1"`, `"cardinal call frame v1"`), which its document
  owns. That is the freeze list's C3 answered with one rule: a string names
  the suite whose rules it serves.
- **Seals** are derived under the new prefix (`derive("seal", …)` is
  `cardinal 2 seal`), so space suite 1 under this base seals as today in
  construction, not in bytes. Nothing of today's is read, so nothing is
  lost.

What the base text should say:

- [crypto.md](../spec/crypto.md#one-suite-no-negotiation): "The base fixes
  the identity suite; a space names its space suite in its genesis.
  Nothing is negotiated." Then the identity suite table, and "Why
  post-quantum now" rewritten from section 1.
- [identity.md](../spec/identity.md#entries), field 5: "its base fixes the
  identity suite; an identity never changes it."
- [evolution.md](../spec/evolution.md#declaring-what-you-speak): the
  sentence that a change of base that changes the signature suite is made
  inside a root replacement goes. In its place: an identity's suite is
  fixed at genesis, since a replaced root stays in the log and a forged
  replacement of it contests the identity; a later identity suite is a new
  identity. A later base may still change the algorithm of device keys,
  which the root replaces as it removes them.

## 14. Alternatives considered

### Option B, the first version: one post-quantum suite for everything

Every entry 2.4 KB larger whether or not the space needs it; 294 MB per
100,000 entries against 56 MB. It closes the insider forgery of section 1
for every space at once, with no move to make later. The author chose C,
where each space pays for what it needs, and the move is a succession.

### Ed25519 device keys in the identity log

Smallest, but an Ed25519 break then forges device additions in every
identity at once, until each person notices; section 1.

### X-Wing in `seal`

The first version replaced the hand-made X25519 + ML-KEM-768 combiner with
X-Wing, written out and pinned to draft -11. Measured, it costs what today's
seal costs (77 against 78 µs). But today's seal already mixes both secrets,
both public values, the ciphertexts and the recipient's fingerprint into
one BLAKE3 derivation, and is built and vectored; X-Wing is an Independent
Submission whose binding proofs were marked TODO, and the crate implements
draft -06. With confidentiality unchanged in this design, swapping it buys
a cryptographer one fewer custom composition at the price of a moving
draft. Not proposed; question 10 asks whether the cryptographer prefers it.

### Hybrid device keys (ML-DSA-44 and Ed25519)

Covers a classical break of ML-DSA, or a bug, before quantum computers
exist, for 96 bytes per identity entry. Against it: two keys per device,
Ed25519's rules for everything in the log, and a guard against a failure
the root and root-signed guardian acts already make survivable. Not
proposed; question 2.

### ML-DSA-65 device keys

889 bytes more per signature, and only identity entries pay it now. The
case against it is weaker than in the first version; question 2.

### Short-lived Ed25519 posting keys, for entries

The author's earlier idea. Rejected for entries for the first version's
reasons, which stand: a receiver's clock cannot date what arrives late, and
validity that depends on clocks breaks convergence. Used for calls in
post-quantum suites, where neither applies.

### Falcon-512 / FN-DSA

About 666-byte signatures and an 897-byte key, as submitted, but FIPS 206
was not final when last checked, and its floating-point sampling is hard to
implement in constant time. A good candidate for a later space suite: the
gap between suites, which padding has to cover, would be about 600 bytes
instead of 2,400.

### Others

SLH-DSA roots alone (the first version): one implementation bug or fault
from a root forgery, with nothing behind it. SLH-DSA "f": 17,088 bytes per
root signature for faster signing that roots do not need. SHAKE against
SHA2 for SLH-DSA: the SHA2 sets sign 1.5–4.8 times faster (measured and
estimated), but would add SHA-256, which nothing else uses; kept SHAKE.

## 15. Sizes and costs

Sizes are computed by a short script that implements encoding.md's varint
and value headers. Its model of today's identity entries gives exactly the
first version's suite 1 figures (6,508, 2,838, 1,556, 7,885), which the
review rechecked. Its space entry has one parent, a time, an epoch and one
op `{0: 32, 1: x bytes}`; the first version's model gave 21 bytes more per
row for another op shape, and the same difference between suites (2,358).

### Keys and signatures (bytes)

| | Public key | Signature | Sure? |
|---|---|---|---|
| Ed25519 | 32 | 64 | sure |
| ML-DSA-44 | 1312 | 2420 | sure (FIPS 204; three crates agree, measured report) |
| ML-DSA-65 | 1952 | 3309 | sure (same) |
| SLH-DSA-SHAKE-128s | 32 | 7856 | sure (FIPS 205; two crates agree) |
| Root, SLH-DSA-SHAKE-128s + Ed25519 | 64 | 7920 | computed |
| Falcon-512 | 897 | about 666 | as submitted; FIPS 206 not final |

### Per entry (bytes, computed)

| Op data | Space suite 1 sealed | Space suite 2 sealed | Padded (P-stored), either |
|---|---|---|---|
| 0 | 356 | 2,714 | 3,141 |
| 100 | 459 | 2,817 | 3,141 |
| 200 | 559 | 2,917 | 3,141 |
| 500 | 859 | 3,217 | 4,165 |
| 1,000 | 1,359 | 3,717 | 4,165 |

Signature records: 103 bytes in suite 1, 2,460 in suite 2, 7,960 for a root.

### Per identity entry, and per root entry (bytes, computed)

| Entry | Today | This design | First version |
|---|---|---|---|
| Genesis: root, first admin and its space key, empty policy, encryption key wrapped once | 6,508 | 18,142 | 17,803 |
| Adding a device: key, link key, proof, space key, wrap (one pairing) | 2,838 | 8,940 | 8,764 |
| Root replacement | 1,556 | 17,303 | 17,142 |
| Removing a device, three left: new encryption key, three wraps, recovery wrap, key chain of one | 7,885 | 10,242 | 9,906 |
| A guardian's `endorse` or `confirm`, root-signed | 246 (device-signed today) | 8,103 | about 8,040 |
| A device adding its own space key for a new suite (Ed25519 key) | none | 2,652 | none |

Every root entry carries 7,960 bytes of signature record, and a root
replacement two root signatures (the entry's and the new root's proof). A
person with five devices over some years (a genesis, four more added, two
removed) has a log of about 74 KB, against about 34 KB today; every contact
holds it. Identity entries are at most 64 KiB, which these fit.

### Per pairing

- Pairing step 5's message: 1,437 bytes today, 5,148 in this design
  (computed), with the 1312-byte key and the 2420-byte proof. It goes on the
  pairing port's UDP socket, and today's is already over 1232 bytes, so the
  spec should carry the key and proof in the session of step 6 instead, as
  the first version and the review recommended, or say how a pairing
  message larger than a datagram travels.
- The entry that adds the device: 8,940 bytes (above).
- Work: the new device's proof and the admin's entry, two ML-DSA signatures
  with verification, a seal, and two checks: about 0.6 ms on the desktop
  and 4.4 ms on the laptop in power-saver (computed from measured parts).

### Per 100,000 entries (200 bytes of op data, sealed entries only)

| | Per entry | Per 100,000 | Signature checks, desktop / laptop power-saver |
|---|---|---|---|
| Space suite 1 (this design's default) | 559 B | 56 MB | 2.0 s / about 12 s (measured) |
| Space suite 1, P-stored | 3,141 B | 314 MB | same |
| Space suite 2 sketch | 2,917 B | 292 MB | 3.5 s / about 26 s (measured, keys decoded once) |
| First version (all suite 2) | 2,936 B | 294 MB | same as suite 2 |

The node's whole store measured about 9.5 KB an entry (950 MB per 100,000,
2026-12-01), of which the sealed entry is about 0.6 KB; this design leaves
the space part of that unchanged unless P-stored is taken.

### Signing and verifying (measured unless marked)

Desktop: one i9-13900K performance core. Laptop: an i7-8650U in its
power-saver profile, about 1 GHz. Pure Rust crates (`ed25519-zebra` 5.0.1,
RustCrypto `ml-dsa` 0.1.2, `slh-dsa` 0.2.0); "sign" includes verifying the
result. Source: `benchmarks/pq-costs.md` in night build 2026-12-03.3,
outside this repository.

| Operation | Where it happens | Desktop | Laptop, power-saver | Phone (estimated) |
|---|---|---|---|---|
| Ed25519 sign and verify | every suite 1 space entry | 28 µs | about 0.2 ms (computed: 72 + 134 µs) | |
| Ed25519 verify | every suite 1 entry taken | 20 µs | 134 µs | about 0.1 / 0.35 ms (big / little) |
| ML-DSA-44 sign and verify, median | identity entries, grants, proofs | 0.25 ms | 1.7 ms | about 1 / 4 ms |
| ML-DSA-44 verify, key decoded once | each identity entry checked | 35 µs | 245 µs | about 0.17 / 0.6 ms |
| Root sign and verify (SLH-DSA-SHAKE-128s; the Ed25519 half adds 28 µs) | genesis, root replacement, restore, persona device keys, guardian acts | 0.46 s | 5.5–6.3 s | about 1–1.7 s / 3.4–5 s |
| Root verify (both halves) | each root entry checked | 0.50 ms (computed: 0.48 + 0.02) | 3.2 ms (computed) | about 1.2 / 4 ms |
| Seal / open, today's | wraps, epoch keys | 78 / 86 µs | 468 / 495 µs | |

Taking a suite 1 entry costs what it does now. Checking a contact's log of
seven entries (one root-signed) costs about 0.7 ms on the desktop and 5 ms
on the laptop (computed). Phones remain *to measure*: the benchmark builds
for aarch64 Android and has not run on one.

### Envelopes and notices (bytes, computed)

| | Suite 1 | Suite 2 sketch | Padded (P-envelope) |
|---|---|---|---|
| Envelope, entry with 200 bytes of ops | 633 | 2,993 | 3,141 |
| Largest ops in one envelope | about 590 (1,024 limit) | needs a larger limit | about 1,270 (4 KiB class) |
| Device claim | 73 | 73 | |
| Call key statement | none | 2,534 every 20 s | |
| Grant | 1,444 | 3,801 (identity-level, ML-DSA) | |

## 16. What changes, file by file

**spec/**

- [crypto.md](../spec/crypto.md): "One suite, no negotiation" rewritten for
  an identity suite and space suites; the identity suite table; root
  signatures as two halves over one string; ML-DSA-44 for device and admin
  keys; context strings; hedged signing; verify every signature before
  release; weak ML-DSA keys; the root from the phrase (80 bytes); prefix
  `cardinal 2 `; ZIP-215 kept for every Ed25519 use.
- [encoding.md](../spec/encoding.md#signed-objects): the signature record's
  lengths are the suite's; read before checked (section 6); identity-level
  keys by fingerprint; `"cardinal sig 1"` moves to space suite 1's
  document.
- [evolution.md](../spec/evolution.md): protocol record field 3, the space
  suite; read the record first; an identity's suite is fixed at genesis;
  space suites are documents named by hash.
- [identity.md](../spec/identity.md): roots of 64 bytes, signatures of
  7,920; device and admin keys ML-DSA-44; fingerprints in `remove_key`,
  `recover`, wraps; proof of possession under its context; op 11
  `add_space_key`; **`endorse` and `confirm` signed by the guardian
  persona's root**; field 5's note.
- [spaces.md](../spec/spaces.md): the authors rule names space keys; suite
  moves, M1–M4 (section 7); a device's account follows its succession; with
  P-stored, the padded plaintext and the nonce over it.
- [hosts.md](../spec/hosts.md): with P-envelope, envelopes padded to 3 or 4
  KiB, the worst case × 4.1 KiB, "what a mailbox learns" without the suite;
  rendezvous, relay and `addresses` by fingerprint; `prove` carries the
  64-byte root and a 7,920-byte signature under its context.
- [sync.md](../spec/sync.md): with P-stored, inline notices to 4,608 bytes.
- [link.md](../spec/link.md): frame 14 a device claim, checked against the
  whole link key; `cardinal 2` strings.
- [contact.md](../spec/contact.md): moving a relationship (section 8);
  pairing step 5 carries the ML-DSA key, proof and space keys, better in
  the step-6 session; refuse weak keys; `cardinal 2` pairing strings.
- [profiles.md](../spec/profiles.md): device, placement and approval nodes
  by fingerprint; frames signed as the space's suite says; the relationship
  two share is the one their records name.
- [blobs.md](../spec/blobs.md): fetch order keyed by the fingerprint.
- New: `spec/suites/space-1.md`, space suite 1, named by its hash (32 zero
  bytes while it is a draft, as the base is).

**Elsewhere**

- [model/rules.md](../model/rules.md): `confirm_ok` and `badops` for
  root-signed guardian acts; the space program gains suite moves (M1–M4),
  with fuzzing of rival `succeed`s written after a move.
- [requirements.md](../requirements.md): the row "Post-quantum signatures
  now" becomes what is decided.
- [decisions.md](../decisions.md): a new decision, superseding D8's
  sentence on signatures, naming the identity suite in D5, and amending
  D109 (moving a relationship) and D112 (a space's suite).
- [later.md](../later.md#post-quantum-signatures): rewritten: space suite 2,
  FN-DSA as a later space suite, dropping signatures (section 18).
- [interface.md](../interface.md): key and signer fields carry
  fingerprints; a space's suite shown in `inspect` output.
- [freeze-list.md](freeze-list.md): B1–B6, C3, D3, D6, F8 follow this
  decision.

## 17. Test vectors needed (R22)

1. **ML-DSA-44**: key generation from `ξ`; signing through `Sign_internal`
   with fixed `rnd`, under each context string; verification; failures
   that catch round-3 Dilithium code (context prefix, `tr` and `c̃`
   lengths). *To check*: whether Wycheproof or ACVP cover them.
2. **Weak ML-DSA keys**: `t1` all 0, all 1023, a mix, each with the trivial
   signature that verifies, and an `add_key` of each, invalid.
3. **Roots**: the 80-byte derivation from 24 words and from a persona's 32
   bytes; the 64-byte key and its fingerprint; a root signature with fixed
   `opt_rand`; a signature whose SLH-DSA half is valid and Ed25519 half is
   not, and the reverse, both refused; a root whose Ed25519 half is of
   small order, refused.
4. **Signed objects**: ids over bodies and fingerprints; a signature record
   of each length read and checked only after the suite is known; a genesis
   naming an unknown suite held, not malformed.
5. **Space suite 1**: today's `ed25519.json`, scoped to space keys and root
   halves; an entry signed by a space key listed for another suite,
   refused.
6. **`add_space_key`**: valid by the named key and by an admin; two for one
   suite, neither counting.
7. **Guardian acts**: a `confirm` by the persona's root counts, one by a
   persona device key does not.
8. **Suite moves** (model and vectors): a rival `succeed` after a suite
   move does not stand; a device does not return when the `succeed`
   stops counting; a returning member walks to the move.
9. **Padding**: an envelope or sealed entry at each class boundary; one
   with a nonzero padding byte, and one a byte short, refused.
10. **Proofs and claims**: proof of possession for each power; `prove` over
    a fixed `h`; a claim against a link key whose ML-KEM half differs,
    refused.
11. **Calls in suite 2**: a statement and a frame under its call key.
12. **Strings**: every `cardinal 2` string and context, as bytes.

## 18. Later: dropping signatures

Unchanged from the first version, and now about a post-quantum space suite:
about 2.4 KB of each 2.9 KB suite 2 entry is signature, most of it saying
again what a later entry by the same key says. Dropping signatures needs
its own suite. What the review found, so that it is not reinvented: cover
only along the key's own chain (a "previous entry by this key" field), never
through other authors' entries (review 1.1: covering through the causal
past lets any member forge any member's entries); signatures outside the
sealed id do not come back by themselves (3.1); a spoiled signature field
never rejects an entry (3.2); bare entries must not pile up (3.3); hosts
get every signature (3.4); and model it. The first version's rule B, an
alarm when a device sees an entry by its own key it did not write, may earn
a place under R20 as its own proposal.

## 19. The review of 2026-12-03, as this version stands

- **1.1 Covering** lets any member forge any member's entries: covering is
  not in this design; its sound form is in section 18.
- **1.2 Guardian confirmations** make an ML-DSA break unrecoverable: fixed,
  section 4.
- **2.1 Call keys** against a minutes-scale estimate: 20-second keys, in
  post-quantum space suites only (section 11).
- **2.2 "Recoverable" overstates**: section 1 states what a device-key
  break costs.
- **2.3 / 4.1 Sessions** are authenticated post-quantum; the device proof
  becomes a claim checked against both halves of the link key (section 10).
- **2.4 Weak ML-DSA keys**: refused (section 2).
- **2.5 Rule B**: out (section 18).
- **3.1–3.4, 3.6**: fall away with covering.
- **3.5 Inventory of keys**: section 3, now split into identity-level keys
  (fingerprints) and space keys (as their suite says).
- **3.7 Verify after signing**: for every signature, Ed25519 included.
- **3.8 Pairing, invitations and restore stay classical**: section 12.
- **3.9 X-Wing from a moving draft**: X-Wing is dropped (section 14).
- **4.3 HPKE is not simpler**: agreed; moot with today's seal.

## 20. Questions for reviewers

Ranked by what most needs a cryptographer.

1. **The root combiner.** SLH-DSA-SHAKE-128s and Ed25519 over one string
   `M' = 0 || len(ctx) || ctx || id`, both required, key and signature
   concatenated. Is a plain AND sound here, with the id already binding the
   combined key's fingerprint, or does it need the composite draft's
   prefix and message hash? Does using FIPS 205's formatted message as
   Ed25519's message create any cross-algorithm interaction?
2. **Where the hedge stops.** Roots are hedged; device keys are plain
   ML-DSA-44, which sign every identity entry. An undetected ML-DSA break
   lets a forger add devices and read what the identity encrypts until the
   person notices (section 1). Is ML-DSA-44 alone the right choice for
   device keys, against ML-DSA-65 or a hybrid, now that they sign only
   identity entries?
3. **Suite moves.** Do M1–M4 (section 7) close every path by which a forger
   of the old suite, holding an epoch key, can unseat a move to a new suite:
   rival `succeed`s, `succeed`s that stop counting, the chain before the
   move, members returning after years, a downgrade into a weaker suite the
   owner also has a key for? Is anything else in succession judged by an
   old-suite signature after the move?
4. **Faults.** Hedged signing plus verifying every signature before release,
   for ML-DSA, SLH-DSA and Ed25519 on phones: enough?
5. **The root from the phrase.** 80 bytes of BLAKE3's extended output split
   into SLH-DSA's three seeds and an Ed25519 key.
6. **Space keys without proof of possession** (section 5): is listing a key
   one cannot sign with really harmless, given that an entry's id covers its
   author and its key?
7. **Weak keys.** Is "`t1` all 0 or all 1023" the right line for ML-DSA, or
   should it be a bound? Are there degenerate SLH-DSA keys?
8. **Padding.** Deterministic zero padding inside the AEAD, the nonce over
   the padded plaintext, a reserve of 2,560 bytes and classes of 3, 4, 6,
   8 KiB…: does it hide the suite as section 9 says, and is anything left
   that a host can use to tell suites apart?
9. **Guardians by root** (section 4): any other rule judged as of its own
   past that an ML-DSA break could use?
10. **Today's seal or X-Wing.** The hand-made X25519 + ML-KEM-768 combiner
    stays (section 14). Would the cryptographer rather review X-Wing?
11. **Calls in post-quantum suites**: 20-second call keys taken for 30
    seconds by each device's clock.
12. **Pairing against a live quantum attacker**: CPace's "quantum
    annoying" property with 33-bit codes, three guesses and 10 seconds.
13. **Everything marked *to check* or estimated above**, above all the
    phone costs, the composite draft's scope, and the fault-attack papers.
