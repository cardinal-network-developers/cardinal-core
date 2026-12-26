# Space suite 1

Status: draft. Normative. The space suite of today's spaces: an entry is
signed with Ed25519 by a space key that the device or admin key that wrote
it lists for this suite
([D136](../decisions.md#d136-a-space-names-its-suite-and-a-device-lists-its-space-keys),
[D187](../decisions.md#d187-every-device-lists-a-space-key-for-every-suite-it-implements)).
Every space of this specification may name it. Until the freeze, its name
is `BLAKE3("cardinal draft space suite: 1")`, and every genesis that uses
it names it so, as every genesis names the
[zero base](../spec/evolution.md#the-base-is-frozen) until then. At the
freeze it is published with the base, and named by the hash of its
document.

## What it is for

A space of this suite signs its entries with Ed25519: 64 bytes a
signature, fast to make and to check. It is safe for as long as Ed25519
is. A circle of trust keeps it for as long as that serves them, and moves
a space to another suite by [succession](../spec/spaces.md#uses) when it
chooses.

## What this document holds

Only what a space's signatures need: the algorithm, the lengths of keys
and signatures, how a key is named, what is signed, what a verifier
accepts, what an [`add_space_key`](../spec/identity.md#space-keys) naming
this suite means, how the frames of a group call are signed, and the
suites this one replaces. Everything else is the base's, the same in
every space whatever its suite.

## The algorithm

Ed25519 (RFC 8032), pure, verified as
[crypto.md](../spec/crypto.md#signature-verification) says. A device or
admin key of the [identity suite](../spec/crypto.md#the-identity-suite) is
ML-DSA-44 and cannot sign here, so each lists an Ed25519 **space key** for
this suite ([identity.md](../spec/identity.md#space-keys)), and signs its
entries in every space of this suite with it.

| | Bytes |
|---|---|
| public key | 32 |
| signature | 64 |
| signature record, encoded | 103 (computed) |

## How a key is named

A space key is named by its 32 bytes, the Ed25519 public key itself, not
by a fingerprint: in a signature record's field 1, in `keep` field 1
([spaces.md](../spec/spaces.md#control-operations)), and through its hash
in a group call's voice ([below](#group-calls)).

## What is signed

A space entry is signed with Ed25519 over the 46-byte message
`"cardinal sig 1" || id`, the id being the entry's
([encoding.md](../spec/encoding.md#signed-objects)). The string is this
suite's, and stays as it is whatever the base's strings say
([D194](../decisions.md#d194-a-fresh-start-and-the-base-strings-say-cardinal-2)).

## What a verifier accepts

A space entry of a space of this suite has exactly one signature record.
It counts as signed only if all of these hold:

1. **Lengths.** Field 1 is 32 bytes and field 2 is 64 bytes. A record of
   any other length makes the signed object malformed, and a device
   rejects it.
2. **The key.** Field 1 is a space key listed for this suite, by
   `add_space_key`, for a device or admin key of the entry's author that
   is in effect at the cited head of the author's log, as
   [spaces.md](../spec/spaces.md#authors) says. One it cannot find there
   is a signature it cannot check yet, and the entry waits.
3. **The signature.** It verifies as
   [crypto.md](../spec/crypto.md#signature-verification) says: by ZIP-215's
   rules, with the refusal of keys of small order. Nothing else is
   accepted.

Whether a signature that passes counts as its author's, witnessed or kept,
is the base's ([spaces.md](../spec/spaces.md#authors)).

## `add_space_key`

How the op is read and kept, who may write it, and when a space key is in
effect are the base's ([identity.md](../spec/identity.md#space-keys)).
For this suite, field 2 is this suite's name, and field 3 the space key's
32 bytes. This suite refuses a field 3 of another length, and a key of
small order ([crypto.md](../spec/crypto.md#signature-verification)): the
op then lists no key, and its entry stays valid, as the base says of any
key its suite refuses. Software that reads this suite tells its person
that the key was refused. Another 32 bytes that are no encoding of a point
are listed like any key: no signature verifies by them, and beside another
space key of the same device they leave it with none.

Software lists a space key of this suite for each device or admin key it
acts as, whether or not its person uses this suite
([identity.md](../spec/identity.md#space-keys)). Until it has one in
effect, a device writes in no space of this suite. The entry that lists
one, alone, with one parent, is 2,652 bytes (computed).

## Group calls

The frames of a group call in a space of this suite are signed by the
device's space key of this suite, with no call keys: in a space whose
entries are Ed25519, frames gain nothing from more. A member device's
voice is `first8(BLAKE3(space key))`
([calls.md](../spec/calls.md#frames)).

## What it replaces

Nothing. Its list of replaced suites is empty.

## Open

- **Its name.** This document now signs with a listed space key, not the
  device's own key, as D187 has it. It keeps its draft name,
  `BLAKE3("cardinal draft space suite: 1")`, until the freeze, when it is
  named by the hash of its document as it then stands.
