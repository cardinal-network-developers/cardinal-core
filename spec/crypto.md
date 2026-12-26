# Cryptography

Status: draft. Normative. **Requires review by a cryptographer before any
part is frozen.** The handshake in [link.md](link.md) and the sealing
construction below are compositions of standard primitives, not new
primitives, but compositions are where mistakes happen.

## One suite, no negotiation

The base fixes the **identity suite**, below: every identity has it from
its genesis, and none changes it ([identity.md](identity.md#entries),
field 5). Each space names its own
[space suite](evolution.md#declaring-what-you-speak) in its genesis, and
that suite's document says how the space's entries are signed. Nothing is
negotiated: devices never negotiate algorithms on the wire, since
negotiation is attack surface, a fingerprint, and complexity.

An identity's root is fixed for its life, and a later root algorithm is a
new identity. Its device and admin keys each name their algorithm in the
`add_key` that adds them, so that a later base can add another and an
identity moves to it key by key. A space moves to a new suite by
succession ([evolution.md](evolution.md#a-change-of-suite),
[D117](../decisions.md#d117-identities-are-post-quantum-from-birth-and-each-space-names-its-suite),
[D183](../decisions.md#d183-roots-are-fixed-device-keys-are-swappable)).

## The identity suite

| Purpose | Primitive | Reference |
|---|---|---|
| Hash, KDF, MAC | BLAKE3 | BLAKE3 specification |
| Root signature | SLH-DSA-SHAKE-128s, pure, hedged, **and** Ed25519, both required ([Roots](#roots)) | FIPS 205; RFC 8032, verified by ZIP-215's rules |
| Device and admin signature | ML-DSA-44, pure, hedged ([Device and admin keys](#device-and-admin-keys)) | FIPS 204 |
| Key agreement | X25519 | RFC 7748 |
| Post-quantum KEM | ML-KEM-768 | FIPS 203 |
| AEAD, random nonces | XChaCha20-Poly1305 | draft-irtf-cfrg-xchacha |
| AEAD, counter or unique-key nonces | ChaCha20-Poly1305 | RFC 8439 |
| Password-authenticated key exchange | CPace over Ristretto255 | draft-irtf-cfrg-cpace-21, that version |
| Mnemonic | BIP-39 English wordlist, 24 words | BIP-39 |

Link keys, the identity encryption key, wraps, key chains, recovery wraps
and epoch keys combine X25519 with ML-KEM-768
([Hybrid public keys](#hybrid-public-keys), [Sealing](#sealing)). Ed25519
is also [space suite 1](../suites/space-1.md)'s, and a call key's in the
draft [space suite 2](../suites/space-2.md#group-calls); wherever it is
used it is verified as [Signature verification](#signature-verification)
says.

| Key | Public key, bytes | Signature, bytes |
|---|---|---|
| root | 64 | 7920 |
| device or admin, ML-DSA-44 | 1312 | 2420 |

### Roots

A **root key** is 64 bytes, SLH-DSA-SHAKE-128s and Ed25519, and a **root
signature** 7920 bytes, both halves required, as
[algorithms/root-1.md](../algorithms/root-1.md) says
([D184](../decisions.md#d184-a-root-signs-twice-slh-dsa-and-ed25519)). A
root's private key is 80 bytes of `derive("root key", entropy)`, from a
[recovery phrase](identity.md#recovery-phrase)'s or a
[persona](identity.md#personas)'s 32 bytes of entropy, split as that
document says.

### Device and admin keys

ML-DSA-44, as [algorithms/ml-dsa-44.md](../algorithms/ml-dsa-44.md) says:
a 1312-byte public key and a 2420-byte signature, the private key kept as
its 32-byte seed
([D183](../decisions.md#d183-roots-are-fixed-device-keys-are-swappable)).

### Context strings

Cardinal signs a 32-byte BLAKE3 id, and BLAKE3 is not an approved
pre-hash, so the identity suite signs in the pure forms of FIPS 204 and
205, over the message, under a context string
([D195](../decisions.md#d195-the-identity-suites-safeguards)):

| Use | Signed by | Context `ctx` | Message `M` |
|---|---|---|---|
| an identity entry, a grant, and every other signed object of an identity | a root, device or admin key | `cardinal 2 object` | the object's id |
| proof of possession, `add_key` field 5 ([identity.md](identity.md#operations)) | the key added | `cardinal 2 add key` | `binding \|\| fingerprint(key) \|\| varint(power) \|\| link key`, the link key left out for a root |
| restore `prove` ([hosts.md](hosts.md#restore)) | a root | `cardinal 2 restore` | the session's restore binding, `derive("restore", ck)` after its first rekey |
| erase now, field 3 of a [deletion](spaces.md#deleting-a-space) | a root | `cardinal 2 erase` | `identity id \|\| the deletion's node id` |

A context is its UTF-8 bytes. The `2` names this base's identity suite
([D194](../decisions.md#d194-a-fresh-start-and-the-base-strings-say-cardinal-2));
a space suite's strings are in its own document.

### Hedged signing

ML-DSA-44 signs with 32 fresh random bytes `rnd` for each signature, and
SLH-DSA with a fresh `opt_rand`: their hedged forms. Deterministic lattice
signatures are open to differential fault attacks, and phones are in other
people's hands. Ids leave signature bytes out
([encoding.md](encoding.md#signed-objects)), so signing one object twice
changes nothing. Test vectors fix the randomness through
`ML-DSA.Sign_internal` and `slh_sign_internal`
([D195](../decisions.md#d195-the-identity-suites-safeguards)).

### Verify before release

**A device MUST verify every signature it makes, of any algorithm,
against the public key, before it stores it or lets it leave the device,
and discard one that fails.** A fault while signing can give away an
SLH-DSA key, or an Ed25519 key from one faulty signature beside a correct
one; verifying first closes the known attacks
([D195](../decisions.md#d195-the-identity-suites-safeguards)).

### Weak keys

- **ML-DSA-44.** A public key whose `t1`, decoded, has every coefficient
  either 0 or 1023 is weak, and signs nothing
  ([algorithms/ml-dsa-44.md](../algorithms/ml-dsa-44.md#weak-keys)).
- **Ed25519**, a root's half, a space key of space suite 1, or a call key:
  a key of small order signs nothing
  ([Signature verification](#signature-verification)). An `add_key` of a
  root whose Ed25519 half is of small order is not written as its table
  says.
- **SLH-DSA**: no weak keys are known.

### Fingerprints

A root, device or admin key is named by its **fingerprint**, 32 bytes:

```
fingerprint(key) = BLAKE3(algorithm id || key)
```

over the whole public key. The algorithm is in the hash, so that keys of
two algorithms can never be taken for each other
([D185](../decisions.md#d185-keys-are-named-by-fingerprint-algorithm-included)).
A signature record of the identity suite names its key by fingerprint
([encoding.md](encoding.md#signed-objects)), and so does every record that
names a root, device or admin key, but `add_key`, pairing and the restore
`prove`, which carry the whole key
([identity.md](identity.md#keys-named-by-fingerprint)).

An **algorithm id** is 32 bytes: the hash of the document that says how
Cardinal uses the algorithm, and until the freeze its draft name
([D200](../decisions.md#d200-each-signature-algorithm-is-a-document-named-by-its-hash)):

| Algorithm | Its keys | Public key, bytes | Signature, bytes | Document | Draft id |
|---|---|---|---|---|---|
| SLH-DSA-SHAKE-128s and Ed25519 | roots | 64 | 7920 | [algorithms/root-1.md](../algorithms/root-1.md) | `BLAKE3("cardinal draft algorithm: root 1")` |
| ML-DSA-44 | device and admin keys | 1312 | 2420 | [algorithms/ml-dsa-44.md](../algorithms/ml-dsa-44.md) | `BLAKE3("cardinal draft algorithm: ML-DSA-44")` |

A later base adds an algorithm by a document of its own, named the same
way.

A [hybrid public key](#hybrid-public-keys)'s fingerprint is its own, and
a space key is named as its space suite says.

### Why post-quantum now

A personal archive is meant to last decades. Traffic recorded today can be
decrypted by whoever eventually builds a large quantum computer, so every
key agreement combines X25519 with ML-KEM-768, and an attacker must break
both.

A signature forged after the fact reads nothing, but it can change what an
identity log means. A log is judged again by every new contact and device,
years later, from entries that carry no trusted time
([identity.md](identity.md#evaluating-a-log)):

- **Roots.** A replaced root stays in the log. Whoever can compute the
  private key of any root a log has ever held can write, at any time, a
  second replacement of it concurrent with the real one, and the identity
  is [contested](identity.md#contested-identities), or frozen if it has no
  guardians. Replacing the root later does not help, since the replaced
  root stays. So a root is post-quantum from the identity's birth and
  fixed for its life. It is SLH-DSA, which rests on hash functions alone,
  and Ed25519 beside it, since SLH-DSA's implementations are young.
- **Device and admin keys.** A key still in effect when its algorithm
  falls is the forger's as much as the device's: with it the forger adds a
  device key of its own, sets an encryption key it knows, and reads what
  the identity encrypts afterwards. Ed25519 device keys would give that to
  whoever first breaks Ed25519, for every identity at once, so they are
  ML-DSA-44. Unlike a root, a device key can be replaced: the root removes
  old keys and adds new ones, and revocation discards what an old key
  writes afterwards. So each names its algorithm, and an identity moves to
  another key by key
  ([D183](../decisions.md#d183-roots-are-fixed-device-keys-are-swappable)).
- **Guardians** sign `endorse` and `confirm` with their persona's root: a
  confirmation counts forever, so a forger of device keys must not be able
  to write one ([identity.md](identity.md#operations)).
- **Spaces can wait.** Only an insider, who has held one of a space's epoch
  keys, can make an entry any member takes, and a space's confidentiality
  is already post-quantum against everyone else. A space of space suite 1
  signs with Ed25519 space keys, 64 bytes a signature, and moves to a
  post-quantum suite, such as the draft
  [space suite 2](../suites/space-2.md), by succession before its insiders
  are likely to be able to forge
  ([What stays classical](#what-stays-classical),
  [D117](../decisions.md#d117-identities-are-post-quantum-from-birth-and-each-space-names-its-suite)).

### What stays classical

Against an attacker with a quantum computer, these rest on classical
cryptography by choice ([D193](../decisions.md#d193-what-stays-classical)). Each is a window in which a live attacker can
interfere, not a forgery that lasts, except the first:

- **Spaces of space suite 1.** Their entries are signed with Ed25519
  [space keys](identity.md#space-keys).
  Whoever can forge Ed25519 and holds a space's keys (a member, someone
  who once was, someone who took a member's device) can write there as any
  member, with any parents. Such a space moves to a post-quantum suite by
  [succession](spaces.md#moving-to-a-stronger-suite) before such a person
  is likely to have both a quantum computer and a reason to use it on that
  space; Ed25519 falling somewhere is not itself the deadline. Outsiders
  hold no key and forge nothing there.
- **Pairing**, by CPace over Ristretto255. Each guess at the code costs
  the attacker a discrete logarithm, and it has three guesses at 33 bits
  in a ten-second window.
- **Invitations.** A session that answers an invitation is authenticated
  by X25519 and the invitation's secret, and then rekeyed with ML-KEM.
  Nothing lasting can be forged in it: what follows is signed in identity
  logs, under the identity suite.
- **Restore.** The host is authenticated by X25519 alone until the rekey.
  A quantum impersonator can withhold the account, but neither forge it
  nor use the `prove` the restoring device gives: a root signature over a
  value from the session's ML-KEM rekey, which differs in any session the
  impersonator opens to the real host
  ([D350](../decisions.md#d350-four-repairs-from-the-encryption-review)).
  The same holds of the session with a contact who helps.
- **Group calls in suite 1 spaces**, signed with Ed25519 as their entries
  are. Frames are live only, and nothing stored is computed from them.

How software signs its own updates is each implementation's matter, not
part of this specification; the reference service signs its releases with
Ed25519 and, once its second key is made, with SLH-DSA as well.

## Derivations

All derived keys use BLAKE3 in key-derivation mode:

```
derive(purpose, material) = BLAKE3.derive_key(context = "cardinal 2 " || purpose,
                                              key_material = material)
```

The output is 32 bytes unless stated. A longer output is BLAKE3's extended
output of the same derivation, so its first 32 bytes are the 32-byte output.
Every `purpose` string used anywhere in the specification is listed here:

| Purpose | Used for | Defined in |
|---|---|---|
| `seal` | hybrid sealing key | this document |
| `root key` | a root's 80-byte private key, from a recovery phrase's or a persona's entropy | [Roots](#roots) |
| `recovery key` | recovery seed from the recovery phrase | [identity.md](identity.md#recovery-phrase) |
| `entry key` | space entry encryption key, from an epoch key | [spaces.md](spaces.md) |
| `epoch id` | epoch identifier, from an epoch key | [spaces.md](spaces.md) |
| `convergence` | per-epoch convergence secret for chunks | [blobs.md](blobs.md) |
| `reach node` | id of an identity's reach node, from its identity id | [state.md](state.md#nodes) |
| `mailbox` | envelope key, from an epoch key | [hosts.md](hosts.md) |
| `discovery` | LAN discovery MAC key | [hosts.md](hosts.md) |
| `presence` | trusted contacts' discovery MAC key, from the presence secret | [hosts.md](hosts.md#local-discovery) |
| `one-time` | discovery key from an invitation's one-time secret | [carriers/ble.md](../carriers/ble.md) |
| `pairing channel` | discovery key from a pairing code's channel number | [carriers/ble.md](../carriers/ble.md#finding) |
| `invite` | invitation keys | [contact.md](contact.md) |
| `token` | link secret from a delivery token | [link.md](link.md#handshake) |
| `pair` | pairing channel key | [contact.md](contact.md#pairing) |
| `pair typer key`, `pair shower key` | key for the ML-KEM half of a link key sent in pairing, by role | [contact.md](contact.md#pairing) |
| `handshake` | link handshake key schedule | [link.md](link.md) |
| `rekey` | link post-quantum rekey | [link.md](link.md) |
| `restore` | what a restoring device's `prove` signs, from a session's `ck` after its first rekey | [hosts.md](hosts.md#restore) |
| `hybrid key` | hybrid key pair from a seed | this document |

**Every text a signature in [the base](evolution.md#what-the-base-holds)
covers names the suite whose rules it serves**: the identity suite's
[contexts](#context-strings) say `cardinal 2`, and a space suite's strings
are its document's, as `"cardinal sig 1"` is
[space suite 1](../suites/space-1.md)'s. So a signature made under one
suite is never read under another. A text that goes into `derive()` names
the base through the prefix `"cardinal 2 "`, and so does a seal's context,
since `seal` derives its key so
([D126](../decisions.md#d126-every-signed-text-names-its-suite-and-a-hybrid-key-holds-two-keys),
[D194](../decisions.md#d194-a-fresh-start-and-the-base-strings-say-cardinal-2)).

A keyed hash is `BLAKE3.keyed_hash(key, input)`.

In an input written with `||`, a text is its UTF-8 bytes, an id, a
fingerprint or a signing key its bytes, and a record, a hybrid public key among them, its canonical
encoding. A field that is absent adds nothing. An integer is written as the
text says, such as `varint(power)`.

## Hybrid public keys

A **hybrid public key** is a record `{1: x25519 public (32), 2: ML-KEM-768
encapsulation key (1184)}`. Its **fingerprint** is `BLAKE3` of its encoding.

A hybrid public key holds only keys 1 and 2, so that its fingerprint
means one key. It is **malformed** if it holds any other key, if either
field is missing or of another length, or if its encapsulation key fails
the check FIPS 203 requires before `ML-KEM.Encaps` uses one: each of its coefficients,
decoded, must encode back to the same bytes, so none is out of range. A
device makes that check when the key arrives, not when it first encrypts
to it. Wherever a table names a hybrid public key, a malformed one is not
written as the table says: an identity entry that carries one is invalid
([identity.md](identity.md#operations)), however its op is otherwise
written. A buggy writer is caught where it wrote, and no device is left
named by a key nobody can encrypt to.

Most hybrid key pairs are generated from fresh randomness. One generated
**from a seed** `s` takes 96 bytes of `derive("hybrid key", s)`: the first 32
are the X25519 private key, and the next 64 are the ML-KEM-768 key
generation seed `d || z` (FIPS 203, `ML-KEM.KeyGen_internal`).

The private key material that wraps, key chains and recovery wraps seal
([identity.md](identity.md#the-identity-encryption-key)) is 96 bytes in the
same order: the X25519 private key, then the ML-KEM-768 seed `d || z`.

## Sealing

`seal(recipient, plaintext, context)` encrypts to a hybrid public key:

1. Generate an ephemeral X25519 key pair `(e, E)`.
2. `(ct, ss_kem) = ML-KEM.Encaps(recipient.kem)`.
3. `ss_dh = X25519(e, recipient.x25519)`.
4. `k = derive("seal", ss_kem || ss_dh || E || ct || fingerprint(recipient)
   || BLAKE3(context))`.
5. `c = ChaCha20-Poly1305(k, nonce = 0, aad = context, plaintext)`.
6. Output the record `{1: E, 2: ct, 3: c}`.

The key `k` is unique per sealing because `e` is fresh, so the zero nonce is
safe. Overhead is 32 + 1088 + 16 bytes, plus encoding headers.

`open` reverses these steps. A recipient that does not know which of several
sealed records is for it tries each one; the AEAD tag tells it which.

`seal` and `open` need not reject an all-zero X25519 result: the ML-KEM
secret still protects the key. A device MAY end a link handshake on one
(RFC 7748, section 6.1), since an honest peer never causes it.

## Signature verification

ML-DSA-44 and SLH-DSA are verified as [the identity suite](#the-identity-suite)
says. Ed25519 is verified so wherever it is used: a root's half, a space
key of space suite 1, a call key.

Ed25519 signatures MUST be verified by the rules of ZIP-215: `S` must be less
than the group order, encodings of `A` and `R` need not be canonical, and the
cofactored equation `[8][S]B = [8]R + [8][k]A` decides. Libraries disagree on
these edge cases, and a signature that one implementation accepts and another
rejects would split every log it appears in. The test vectors MUST include
ZIP-215's edge cases.

Signers always produce canonical signatures, so this choice affects only what
is accepted.

One departure from ZIP-215: a signature MUST be rejected if its public key
`A` is a point of small order. For such a key the equation holds whatever
was signed, so anyone could sign as it. A key of that kind therefore signs
nothing, wherever it is named. `A` is of small order when the point it
decodes to, decoded as ZIP-215 decodes it, gives the identity when
multiplied by eight. There are eight such points and fourteen encodings of
them, six of them not canonical, and all fourteen are refused: an
implementation that tested only the canonical eight would accept what
another rejects.

ZIP-215's own published cases all have a key of small order, so here each
of them is a signature to reject. The test vectors MUST also include what
only ZIP-215's rules accept under a key that is not of small order: an `R`
that is not canonically encoded, and an `R` with a part of small order,
which only the cofactored equation accepts.

## Random numbers

All secrets come from the operating system's cryptographic random source.
Devices without one cannot participate.

## Secrets at rest

*Local behaviour, not part of the base: nothing stored or sent depends on
it ([D176](../decisions.md#d176-eight-base-and-blob-details)).*

A device SHOULD keep no secret as plain text at rest: its private keys,
the identity's encryption keys, epoch keys, and anything else that opens
what others cannot. It holds them under a key its platform protects,
where that does not stop the device doing its job; a device that starts
before anyone signs in may not have such a key until someone does. The
devices this is for are the ones that travel with a person, phones and
laptops, which rarely start that way. A device set to start before anyone
signs in, because it was installed that way or its person said so, keeps
its secrets as files only it can read until it has a key its platform
opens without a person, such as one sealed to a TPM. When its person says
it no longer starts before anyone signs in, it moves its secrets under a
platform key then, where one answers ([D271](../decisions.md#d271-readings-from-node-round-1216e)). Whether it helps
others now, plugged in and unmetered, has nothing to do with it: a laptop
on its charger still travels. Where it keeps secrets otherwise, software tells its person, and
encrypting the disk is their answer
([D147](../decisions.md#d147-secrets-are-kept-under-a-key-the-platform-protects)).

## What is deliberately absent

- **No cipher lists, no versions on the wire.** The identity suite is the
  base's, and a space's suite part of the space.
- **No Double Ratchet.** Forward secrecy on the wire comes from the link
  handshake; protection of stored data comes from epoch rotation. See
  [decisions.md](../decisions.md) for the reasoning.
- **No custom variants of primitives.** Ed25519 is pure Ed25519 over the
  message bytes, so any standard library can sign, a root's half included.
  ML-DSA-44 and SLH-DSA are their pure forms with a context, as FIPS 204
  and FIPS 205 define them. Ed25519's verification follows ZIP-215, which
  some libraries offer as an option and others need a small wrapper for.
