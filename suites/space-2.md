# Space suite 2

Status: draft. **Not normative.** A space suite, fully post-quantum,
written beside space suite 1 from the sketch in
[proposals/pq-signatures.md](../proposals/pq-signatures.md#space-suite-2-a-sketch-not-built-now)
([D117](../decisions.md#d117-identities-are-post-quantum-from-birth-and-each-space-names-its-suite),
[D130](../decisions.md#d130-every-genesis-names-its-base)). The base
now has the protocol record's field for a space suite and `add_space_key`
([D136](../decisions.md#d136-a-space-names-its-suite-and-a-device-lists-its-space-keys)).
Padding is in the base
([D189](../decisions.md#d189-envelopes-are-padded-stored-entries-are-not)), and the author has
decided its group calls' call keys
([D192](../decisions.md#d192-post-quantum-group-calls-sign-with-20-second-call-keys)). The
authors rule names space keys, with the identity suite
([spaces.md](../spec/spaces.md#authors),
[D187](../decisions.md#d187-every-device-lists-a-space-key-for-every-suite-it-implements)).
How its group calls carry call key statements is
[calls.md](../spec/calls.md#call-keys)'s
([D202](../decisions.md#d202-suite-2-group-calls-carry-call-key-statements-as-a-signal)).
It becomes normative after the outside review. Built in the reference
service (node round 1214a, node 00e317c; its group calls in round 1214d, node 813c148). Until published, its name is
`BLAKE3("cardinal draft space suite: 2")`, under the same guard as draft
formats ([calls.md](../spec/calls.md#formats)).

## What it is for

A space of this suite holds against a forger with a quantum computer: no
entry in it can be made in a member's name by breaking a signature. A
space of space suite 1 signs its entries with Ed25519, which is small and
fast, and is safe for as long as Ed25519 is. A circle of trust keeps
suite 1 for as long as that serves it, and moves a space to this suite by
[succession](../proposals/pq-signatures.md#7-moving-an-owned-space-to-another-suite)
when it chooses. Whoever writes a genesis chooses its suite, and names it
in the genesis's protocol record.

## What this document holds

Only what a space's signatures need: the algorithm and its parameters, the
lengths of keys and signatures, how a key is named, what is signed and
under which context, what a verifier accepts, what `add_space_key` holds
for this suite, how the frames of a group call are signed, and the suites
this one replaces.

Everything else is the base's, the same in every space whatever its
suite: the encoding and the shape of signed objects, entries and sealed
entries; ids, by the base's rule over the keys' bytes whatever their
length ([evolution.md](../spec/evolution.md#what-every-base-keeps));
BLAKE3 and `derive()`; the AEADs; and sealing. An epoch key is sealed to a
member with the base's [seal](../spec/crypto.md#sealing), to the member
identity's encryption key, as [spaces.md](../spec/spaces.md#distribution)
says, in this suite as in any other.

## The algorithm

ML-DSA-44 (FIPS 204), the pure form, not HashML-DSA.

| | Bytes |
|---|---|
| public key | 1312 |
| signature | 2420 |
| a key's name, its fingerprint | 32 |
| signature record, encoded | 2,460 (computed) |

- **Hedged signing.** A signer draws `rnd`, 32 fresh random bytes, for
  each signature, as FIPS 204's `ML-DSA.Sign` does by default. Ids leave
  the signature bytes out ([encoding.md](../spec/encoding.md#signed-objects)),
  so signing one entry twice changes nothing.
- **A signature is checked before it is used.** A device MUST verify every
  signature it makes against the public key before it stores it or lets it
  leave the device, and discard one that fails.
- **Test vectors** make a key pair from a 32-byte seed `ξ` with
  `ML-DSA.KeyGen_internal`, and fix the signing randomness through
  `ML-DSA.Sign_internal`.

## How a key is named

A space key of this suite is named by its **fingerprint**, `BLAKE3` of its
1312 bytes: in a signature record's field 1, in `keep` field 1
([spaces.md](../spec/spaces.md#control-operations)), and in a call key
statement's field 2 ([below](#group-calls)). The whole key is only in the
author's identity log, in `add_space_key` field 3.

So an entry's id is taken over the fingerprint, 32 bytes, as the base's
rule takes it over whatever bytes the signature record names.

## What is signed

Each signature is ML-DSA-44 in its pure form, with a context string, so
the bytes signed are `0 || len(ctx) || ctx || M` (FIPS 204, Algorithm 2).

| Use | Context `ctx` | Message `M` |
|---|---|---|
| a space entry | `cardinal space 2 entry` | the entry's id, 32 bytes |
| a call key statement | `cardinal space 2 call key` | `space id || call id || varint(sequence) || call key` |

The author confirmed the call key statement's context, 2026-12-12
([D202](../decisions.md#d202-suite-2-group-calls-carry-call-key-statements-as-a-signal)).
Each context names this suite, so a signature made under it is never read
under another ([D126](../decisions.md#d126-every-signed-text-names-its-suite-and-a-hybrid-key-holds-two-keys)).
Texts and the rest of `M` are written as [crypto.md](../spec/crypto.md#derivations)
writes an input with `||`.

## What a verifier accepts

A space entry of a space of this suite has exactly one signature record,
and it counts as signed only if all of these hold:

1. **Lengths.** Field 1 is 32 bytes and field 2 is 2420 bytes. A record of
   any other length makes the signed object malformed, and a device
   rejects it.
2. **The key.** Field 1 is the fingerprint of a key listed for this suite,
   by `add_space_key`, for a device or admin key of the entry's author that
   is in effect at the cited head of the author's log. One it cannot find
   there is a signature it cannot check yet, and the entry waits.
3. **Not weak.** The key is not weak (below).
4. **The signature.** `ML-DSA.Verify` (FIPS 204, Algorithm 3) of the
   entry's id under the context of the table returns true, with every
   check that algorithm makes, on the norm of `z` and on the encoding of
   the hint among them. Nothing else is accepted.

An entry whose signature fails 3 or 4 is not that entry
([encoding.md](../spec/encoding.md#signed-objects)), and a device rejects
it. Whether a signature that passes counts as its author's, witnessed or
kept, is the base's ([spaces.md](../spec/spaces.md#authors)).

**Weak keys.** Every 1312-byte string decodes to a key, and some let anyone
sign. An ML-DSA-44 public key whose `t1`, decoded, has every coefficient
either 0 or 1023 is weak: anyone can sign as it. A key of that kind signs
nothing, wherever it is named, as [crypto.md](../spec/crypto.md#weak-keys)
says of identity keys.

## `add_space_key`

How the op is read and kept, who may write it, and when a space key is in
effect are the base's ([identity.md](../spec/identity.md#space-keys)).
For this suite, field 2 is this suite's name, and field 3 the space key's
1312 bytes. This suite refuses a field 3 of another length, and a weak key
([above](#what-a-verifier-accepts)): the op then lists no key, and its
entry stays valid, as the base says of any key its suite refuses. Software
that reads this suite tells its person that the key was refused.

## Group calls

A 2420-byte signature does not fit beside the sound in a datagram, fifty
times a second. In a space of this suite, so, each device on a group call
signs its frames with a short-lived **call key**:

- **A call key** is an Ed25519 key pair, made fresh by the device every 20
  seconds of the call. Its frames are signed by it and verified as
  [crypto.md](../spec/crypto.md#signature-verification) verifies Ed25519,
  with ZIP-215's rules and the refusal of keys of small order.
- **A call key statement** binds it to the device:

  | Key | Field | Type |
  |---|---|---|
  | 1 | identity | bytes(32): the device's identity id |
  | 2 | space key | bytes(32): the fingerprint of the device's space key of this suite |
  | 3 | sequence | uint: counts the device's statements on the call |
  | 4 | call key | bytes(32): the Ed25519 public key |
  | 5 | signature | bytes(2420): by the space key field 2 names, as [above](#what-is-signed) |

  About 2,530 bytes (computed). A statement holds only these keys. A device
  takes a statement only if its signature is accepted as an entry's is,
  under the statement's context, by a space key listed for a member device
  of the space in effect in the log the device holds.
- **For how long.** A device takes a voice's frames under a call key for 30
  seconds, by its own clock, after that key's statement reached it, and
  none after. Frames are live only, and nothing stored is computed from
  them, so a clock decides nothing that lasts.

How statements travel on a call's links, how a voice is named, what a
frame covers and when keys change are [calls.md](../spec/calls.md#call-keys)'s:
a statement goes as a `key` signal, a frame names its call key by one byte
and is signed under `"cardinal space 2 call frame"`, and a key signs for
20 seconds, its statement 2 seconds before its first frame
([D202](../decisions.md#d202-suite-2-group-calls-carry-call-key-statements-as-a-signal)).

## What it replaces

Space suite 2 replaces **space suite 1**: its list of replaced suites
holds one name, space suite 1's, the hash of
[suites/space-1.md](space-1.md), and until the freeze its draft name,
`BLAKE3("cardinal draft space suite: 1")`. A space moves to
this suite as a suite move, and never from it to suite 1 by one
([proposals/pq-signatures.md](../proposals/pq-signatures.md#7-moving-an-owned-space-to-another-suite)).

## Sizes

- A signature record of 2,460 bytes fits the 2,560 bytes the base's
  padding would reserve for one, once padding is in the specification, so
  an envelope does not tell a mailbox host which suite its space uses
  ([proposals/pq-signatures.md](../proposals/pq-signatures.md#9-sizes-must-not-tell-a-host-the-suite)).
- An entry is about 2,360 bytes larger than the same entry in space
  suite 1, whose signature record is 103 bytes (computed). Stored entries
  are not padded, so a storage host can tell the two suites apart by
  size.
- A space key adds 1312 bytes to an `add_space_key` in a device's identity
  log.
- A group call adds a statement of about 2,530 bytes for each device every
  20 seconds on each link, about 125 bytes a second; about 137 with the
  link's framing (computed, [calls.md](../spec/calls.md#call-keys)).

## What a client shows

Which suite earns which mark in a client, such as "locked" or "quantum
locked", which suite a client offers by default when a group is made, and
how a person chooses one (under advanced options, for instance), are the
implementation's. This document sets no default: what a suite is worth
may change over time.

## Open

The questions this document could not settle from what is written are at
the end of [proposals/fresh-start-notes.md](../proposals/fresh-start-notes.md#open-questions):
the sketch's own two, whether a device's identity key
could serve as its space key, and whether a smaller signature would serve
better later.
