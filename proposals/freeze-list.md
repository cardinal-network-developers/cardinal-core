# Proposal: the freeze list

**Draft, 2026-12-04. Not normative.** Written for the author. Nothing in
[spec/](../spec/) changes until the author decides.

**Answered by the author, 2026-12-05.** Every question in
[section 9](#9-questions-for-the-author) has an answer, written there and
in [decisions.md](../decisions.md), D114 to D128; the inventory's statuses
below are updated to them. Question 17, ringing, is being written as a
wire document on core branch `ringing`. The base's identity suite (question
1) waits for the outside review of
[pq-signatures.md](pq-signatures.md), and the rules of what a recovery
keeps for the author's recovery review. It drafts what
[requirements.md](../requirements.md) R21 asks for: "What is signed and
stored keeps its meaning forever. What passes between running devices may
change, with a version." Its status there is "the freeze list is not
written".

It is step 4 of the plan: write the freeze list, decide root keys there,
then a cryptographer's review, before anyone outside the family depends on
Cardinal.

**Read against:** core branch `simplify` at 77c3adb, which node 0.1.30 is
built to; node tag `v0.1.30`, its `DEVIATIONS.md`, its code and its
`vectors/`; core branch `pq-signatures` (proposal and review, not
accepted); and the simplicity review of 2026-12-03
(an internal review of 2026-12-03, not published),
whose own draft freeze list this one extends to every file.

**What "checked" means here.** Every row's location was read in the spec.
"Built" was checked in the node's code or `DEVIATIONS.md`, as the row
says. "Vectors" names a file in the node's `vectors/` that pins it, or
says none does. Anything not checked says so.

## Contents

1. [What goes on the list](#1-what-goes-on-the-list)
2. [The inventory](#2-the-inventory)
3. [Counts](#3-counts)
4. [What is not frozen, and how a change there is signalled](#4-what-is-not-frozen-and-how-a-change-there-is-signalled)
5. [The root-key decision](#5-the-root-key-decision)
6. [Items owed from earlier](#6-items-owed-from-earlier)
7. [Candidates to cut before freezing](#7-candidates-to-cut-before-freezing)
8. [What could not be verified](#8-what-could-not-be-verified)
9. [Questions for the author](#9-questions-for-the-author)

## 1. What goes on the list

**The test.** An item is on the list when it is signed, or stored, and
another device must read it later, perhaps years later, perhaps with
software from another maker. That covers bytes, and also the **rules that
give stored bytes their meaning**: which entries are valid
([model/rules.md](../model/rules.md)) and what state they add up to
([state.md](../spec/state.md#merge-rules)). Two devices that read the same
entries by different rules disagree about what was said; D101's cost
paragraph shows this happening for one rule change.

**Base 1 holds what has run.** The author agreed this on 2026-11-21/22
([proposals/applications.md](applications.md#answers), answer 13): run means
the node's tests, a client's drive, and the author living with it. So a row
that is specified and not built is not "ready", however clear its text.

**Every row names what it serves**, a requirement R1 to R23 or a use 1 to 7,
as [requirements.md](../requirements.md#how-to-use-this-page) asks. A row
that serves none is a candidate to cut ([section 7](#7-candidates-to-cut-before-freezing)).

**Statuses.**

- **ready**: can be frozen as written, and is built.
- **owed**: decided for base 1, and owes something before the freeze: to be
  built or run, a rule under review, or text; the row says which.
- **out**: cut, or left out of base 1.
- **suite**: its bytes change with the base's identity suite
  ([section 5](#5-the-root-key-decision)), decided in principle
  ([D117](../decisions.md#d117-identities-are-post-quantum-from-birth-and-each-space-names-its-suite))
  and written after the outside review.

Until 2026-12-05 a fourth status, **decide**, marked rows owing the
author's decision. None is left.

**A finding about the base itself.** [evolution.md](../spec/evolution.md#the-base-is-frozen)
freezes "this specification, frozen as one document: every small-integer
kind, op, and field defined here", under one base hash. Read as written,
that freezes the link, sync and hosts protocols too. R21 says those may
change with a version, and [D108](../decisions.md#d108-the-local-interface-is-a-standard-of-its-own)
already took the local interface out of the base on exactly that ground.
The two cannot both hold. This proposal reads R21 as the rule: the base
document holds what this list marks, and the wire is versioned apart from
it ([section 4](#4-what-is-not-frozen-and-how-a-change-there-is-signalled)).
That is question 2, answered yes
([D114](../decisions.md#d114-the-base-is-what-is-signed-and-stored));
evolution.md now says so.

## 2. The inventory

Columns: what; where it is specified; whether node 0.1.30 builds it;
which vectors pin it; what it serves; status.

### A. Encoding

| # | What | Where | Built | Vectors | Serves | Status |
|---|---|---|---|---|---|---|
| A1 | Varint, the six value types, canonical form, limits | [encoding.md](../spec/encoding.md#varint) to #limits | yes | `encoding.json`: 29 valid, 23 invalid | R21, R22 | **ready**: the node's reading of depth is written ([D128](../decisions.md#d128-four-small-readings-written-down)); its vectors pin 32 levels taken, 33 refused |
| A2 | Key 0 is the kind; the core kind numbers | [#kinds](../spec/encoding.md#kinds), [#registry-of-core-kinds](../spec/encoding.md#registry-of-core-kinds) | 1–7, 9, 11, 13, 14 yes; 12 partly | in part, through the files below | R21 | **ready**: kinds 15–63 are never used (D128); kind 12 is retired with bundles ([D124](../decisions.md#d124-bundles-are-cut)) |
| A3 | Unknown fields kept; objects kept and passed on as their own bytes; reserved and retired keys | [#unknown-fields](../spec/encoding.md#unknown-fields) | yes | none of its own | R3, R21 | **ready** |
| A4 | Signed object: fields 0–2, id over body and signer keys, keys sorted and unique, records closed | [#signed-objects](../spec/encoding.md#signed-objects) | yes | `ed25519.json` (`signed_object`) | R4, R21 | **suite**: the signature record holds a raw 32-byte Ed25519 key and a 64-byte signature; a genesis of an unknown base is held whatever they hold ([D118](../decisions.md#d118-a-genesis-naming-an-unknown-base-is-held-unjudged-whatever-its-signatures-hold)). The line that the body is one canonical record is written (D128) |
| A5 | The signed message `"cardinal sig 1" \|\| id` | same | yes | `ed25519.json` | R21 | **suite** |

The text rendering ([#text-rendering](../spec/encoding.md#text-rendering))
is for tools and examples, and is not frozen.

### B. Signatures and keys

| # | What | Where | Built | Vectors | Serves | Status |
|---|---|---|---|---|---|---|
| B1 | Suite 1: BLAKE3, Ed25519, X25519, ML-KEM-768, the two AEADs, CPace, BIP-39 | [crypto.md](../spec/crypto.md#suite-1) | yes | across the files | R21 | **suite** |
| B2 | Ed25519 verified by ZIP-215, keys of small order refused | [#signature-verification](../spec/crypto.md#signature-verification) | yes (`ed25519-zebra`, check in `verify`) | `ed25519.json`: 227 cases | R4, R21 | **suite**. The simplicity review called it the most important line on the list: two readers that disagree on one signature split a log |
| B3 | `derive()`: BLAKE3 key derivation under `"cardinal 1 " \|\| purpose`, extended output for longer keys | [#derivations](../spec/crypto.md#derivations) | yes | `derive.json`: 15 purposes | R21 | **ready**; the "1" in the prefix follows the suite (C3) |
| B4 | Hybrid public key record `{1: x25519, 2: ML-KEM key}`, its fingerprint, "malformed" | [#hybrid-public-keys](../spec/crypto.md#hybrid-public-keys) | yes | `hybrid.json` | R4, R21 | **suite**; the record holds only keys 1 and 2 ([D126](../decisions.md#d126-every-signed-text-names-its-suite-and-a-hybrid-key-holds-two-keys)). The node keeps unknown fields in it (DEVIATIONS, Cryptography), and changes at the fresh start |
| B5 | Hybrid key pair from a seed; the 96-byte private material that wraps carry | same | yes | `hybrid.json` | R19 | **suite** |
| B6 | `seal`: X25519 plus ML-KEM-768, `derive("seal", ...)`, ChaCha20-Poly1305 with nonce 0, output `{1: E, 2: ct, 3: c}` | [#sealing](../spec/crypto.md#sealing) | yes | `seal.json` | R4, R12, R19 | **suite** |

### C. Strings that stored data depends on

Every fixed text that goes into a hash, a derivation, a seal or a
signature, sorted by whether stored data depends on it. Strings that only
running devices use are listed too, so that nothing is missed; they are not
frozen.

| String | Used in | Stored? |
|---|---|---|
| derive purposes `seal`, `root key`, `recovery key`, `entry key`, `epoch id`, `reach node`, `hybrid key` | crypto.md table | yes |
| seal contexts `"identity key"`, `"key chain"`, `"recovery wrap"`, `"recovery share"` (each `\|\| identity id`), `"space key" \|\| epoch id` | identity.md, spaces.md | yes |
| `"cardinal sig 1"` | encoding.md, every signature | yes |
| `"cardinal add key"` | identity.md, proof of possession | yes |
| `"cardinal guardian"` | identity.md, guardian commitments | yes |
| `BLAKE3(entry id \|\| varint(i))`, node ids | state.md | yes |
| `BLAKE3("identity log" \|\| identity id)`, the log's set label | identity.md, sync.md; a storage host keeps logs under it | yes |
| derive purpose `convergence`; `"cardinal 1 gear"` | blobs.md | no: only a writer uses them; a reader takes the key from the reference. A change costs dedupe with old content |
| `"bundle"` seal context | sync.md | stored in a file, unsigned (K4) |
| derive purposes `mailbox`, `discovery`, `presence`, `one-time`, `pairing channel`, `invite`, `token`, `pair`, `handshake`, `rekey`; `"cardinal 1 mac1"`, `"cardinal 1 handshake"`, `"cardinal 1 rekey"`, `"cardinal 1 pair"` and its three companions, `"cardinal device proof"`, `"cardinal restore"` | link, hosts, contact, BLE | no: running devices only (mailbox keys live as long as an envelope waits, [section 4](#4-what-is-not-frozen-and-how-a-change-there-is-signalled)) |
| `"cardinal recovery fingerprint"`, `"cardinal change fingerprint"` | identity.md, words shown to people | no: computed by two running devices at one time |
| `"cardinal call frame v1"` and video's `v1` strings; `"cardinal draft format: "` | profiles.md calls, basics | no |

| # | What | Status |
|---|---|---|
| C1 | The stored derive purposes and seal contexts above | **ready** (the outputs are suite: they ride on B3 and B6) |
| C2 | Node ids and the identity log label | **ready** (also G1 and D8) |
| C3 | **Which strings name the suite.** Some carry its number (`"cardinal 1 "`, `"cardinal sig 1"`); stored ones that sign or bind did not (`"cardinal add key"`, `"cardinal guardian"`). The suite 2 proposal renumbers the first kind and moves the second to context strings | **ready**: every text a signature in the base covers names the suite; the proof of possession's is now `"cardinal add key 1"`; `"cardinal guardian"` goes into a keyed hash and is unchanged; seal contexts need nothing (D126) |

### D. Identity log

| # | What | Where | Built | Vectors | Serves | Status |
|---|---|---|---|---|---|---|
| D1 | Identity entry: fields 0–5, 4 reserved; one signature; 64 KiB; parents; log order | [identity.md](../spec/identity.md#entries) | yes | none | R4, R21 | **ready**; vectors owed ([D127](../decisions.md#d127-test-vectors-are-part-of-the-base)) |
| D2 | Powers 1–3; ops 1 `add_key`, 2 `remove_key`, 3 `set_encryption_key`, 4 `wrap`, 10 `set_protocol`, with their fields | [#keys-and-powers](../spec/identity.md#keys-and-powers), [#operations](../spec/identity.md#operations) | yes (op numbers match the code) | none | R1, R4 | **ready** for numbers and shapes; the fields that hold keys are suite |
| D3 | Proof of possession: `"cardinal add key 1" \|\| binding \|\| key \|\| varint(power) \|\| link key`, the genesis binding being the root key | #operations | yes | none | R1, R4 | **suite**; its text names the suite now (C3, D126) |
| D4 | Wraps `{1: target, 2: fingerprint, 3: sealed}`, key chain, recovery wraps; seals in the genesis end in the root key | [#the-identity-encryption-key](../spec/identity.md#the-identity-encryption-key) | yes | none | R1, R4 | **ready** as shapes; what they seal is suite |
| D5 | The identity rules: strata, revocation, roots, contested, frozen | [model/rules.md](../model/rules.md), [#evaluating-a-log](../spec/identity.md#evaluating-a-log) | yes: the node runs a byte-identical copy of rules.md, with differential tests against the Python model | model scenarios and fuzzer, not vectors | R4, R21 | **ready**, except what a recovery keeps (E, **owed**) and who signs a guardian's acts (suite) |
| D6 | The protocol record `{1: base hash}`, genesis field 5, `set_protocol` inside a root replacement, and what a device does with a base it does not know | [evolution.md](../spec/evolution.md#declaring-what-you-speak), [#a-base-a-device-does-not-know](../spec/evolution.md#a-base-a-device-does-not-know) | yes; the node writes a record naming the draft base (32 zero bytes) in every genesis | none | R21 | **ready**: the three points below are answered |
| D7 | The phrase: 24 BIP-39 words with checksum, no PBKDF2; root seed `derive("root key", entropy)`; recovery seed | [#recovery-phrase](../spec/identity.md#recovery-phrase) | yes | `bip39.json` | R1, R19 | **ready** from words to seeds; the root's algorithm is suite |
| D8 | The identity log's set label | [#distribution](../spec/identity.md#distribution) | yes | `sync.json` (`identity_log_label`) | R4, R15 | **ready** |

**D6, the three points.**

1. **Draft data names the zero base.** *Answered: a fresh start
   ([D116](../decisions.md#d116-draft-data-is-a-fresh-start-at-the-freeze)).* The node writes a protocol record
   naming 32 zero bytes in every identity genesis (DEVIATIONS, Identity,
   "A base this software does not know"). At the freeze, base 1 software
   either reads the zero base as base 1, or as a base it does not know.
   The first keeps today's identities and misreads any that differ from
   base 1; the second is a fresh start, as at 0.1.13. Question 4.
2. **A device must reach the record before anything the suite decides.**
   *Answered: held unjudged, whatever the signature records hold (D118).*
   evolution.md says a device that meets an unknown base says "Update to
   check Ben's identity". But the signature record's types are fixed by the
   suite (A4), and the node reads a signature as exactly 64 bytes
   (`crates/encoding/src/signed.rs`, `ObjectSignature`). A genesis of a
   suite with longer signatures is refused as malformed before its field 5
   is read, so the person is never told to update. One sentence fixes it:
   a genesis whose body names a base the device does not know is held
   unjudged, whatever its signature records hold.
3. **crypto.md says "Each identity declares one suite in its genesis
   entry".** *Fixed: the base named in the genesis fixes the suite (D118).* It declares a base, and the base fixes the suite
   (identity.md, field 5). A wording fix.

### E. Recovery (R19 and R20, paused for review)

Every row here waited on the recovery review
(an internal review of 2026-12-03, not published). The
author, 2026-12-05: guardians go in
([D119](../decisions.md#d119-guardians-are-in-base-1-what-a-recovery-keeps-is-owed)).
The formats are marked for base 1. What a recovery keeps and what it
rejects is still under the author's recovery review, and owed before the freeze,
with E7, whose meaning rests on it. All are built; none is pinned by a
vector (owed, D127).

| # | What | Where | Built | Serves | Status |
|---|---|---|---|---|---|
| E1 | `set_recovery` (op 5, fields 1–8), threshold, delay; commitments `keyed_hash(salt, "cardinal guardian" \|\| persona id)` | [identity.md](../spec/identity.md#hidden-guardians) | yes | R19, R20 | **ready** for base 1; vectors owed |
| E2 | `recover` (op 6, fields 1–5) | [#operations](../spec/identity.md#operations) | yes | R19 | **ready** for base 1; vectors owed |
| E3 | `endorse`, `confirm` (share in field 4), `object` (ops 7–9) | #guardian-decisions | yes | R19, R20 | **suite**: in base 1, and suite 2 has a guardian's persona root sign them |
| E4 | Guardian record `{1: i, 2: salt, 3: share}`; Shamir over GF(2^8) with SLIP-0039's polynomial; share `{1: i, 2: values}` | #hidden-guardians, #data-recovery | yes (`guardians.rs`) | R19 | **ready** for base 1; vectors owed |
| E5 | Guardian key from 32 random bytes, and recovery wraps to it | #data-recovery | yes | R19 | **ready** for base 1; vectors owed |
| E6 | Personas: a root from 32 bytes of entropy; account kinds 16 `persona` and 17 `guardians` | [#personas](../spec/identity.md#personas), [profiles.md](../spec/profiles.md#account) | yes | R17, R19 | **ready** for base 1 |
| E7 | Relationship kinds 12–17: guardian persona, guardian request, held copy, held copy full, recovery proposal, carried entry | [profiles.md](../spec/profiles.md#guardians-and-recovery-normative) | yes, **under other numbers**: the node uses 12, 67, 66, 68, 64 and 65 (`crates/space/src/relationship.rs`), from before the spec numbered them | R19 | **owed**: what these records mean rests on what a recovery keeps, under review. Numbers: the spec's, 12–17; the node changes at the fresh start (D119) |
| E8 | Invitation field 9 and contact field 13; the setting `guardians: never confirm <id>` | [contact.md](../spec/contact.md#invitations), identity.md | yes | R19 | **ready** for base 1; vectors owed |

The restore by the sheet is built and is in K5.

### F. Spaces

| # | What | Where | Built | Vectors | Serves | Status |
|---|---|---|---|---|---|---|
| F1 | Space entry fields 0–9 (9 reserved); space id; a genesis known by fields 1 and 2 both absent | [spaces.md](../spec/spaces.md#entries-and-sealed-entries) | yes | `state.json` carries signed entries and their ids | R2, R3 | **ready** |
| F2 | Sealed entry: fields 0–4 (5 retired), nonce from `keyed_hash(entry key, plaintext)`, associated data, XChaCha20-Poly1305, 256 KiB, the checks, the sealed id | same | yes | none: `derive.json` pins `entry key` and `epoch id` only | R3, R21 | **ready**; a sealed-entry vector is owed (R22) |
| F3 | Epochs: key, id, wraps in sealed field 4 under `"space key" \|\| epoch id`, wraps hash in field 8, `rotate` carrying the keys it supersedes | [#epochs](../spec/spaces.md#epochs) | yes | `derive.json` only | R4, R12 | **ready** (the seal is suite) |
| F4 | Roles 0–3, what each may write read from the entry alone, one owner or none | [#members-and-roles](../spec/spaces.md#members-and-roles) | yes | none | R12, R16 | **ready** |
| F5 | Control ops 1–9 and their fields | [#control-operations](../spec/spaces.md#control-operations) | yes; `start` field 5 never written, op 9 refused | none | R12 | **ready**. `add_member` field 3 serves R17, "specified, not tried" |
| F6 | The space rules: authors, witnessing, `keep`, closed spaces, the successor that stands | [model/rules.md](../model/rules.md), [#authors](../spec/spaces.md#authors), [#succession](../spec/spaces.md#succession) | yes | model only | R4, R12 | **ready** |
| F7 | The state at the cut: `start` fields 6 and 8, reach nodes left out | [#the-successor](../spec/spaces.md#the-successor) | yes | `state.json` (`in_a_successor`) | R12 | **ready** |
| F8 | A space's base, and moving to a new one | [#control-operations](../spec/spaces.md#control-operations), [#following](../spec/spaces.md#following) | yes: a genesis naming an unknown base is refused | none | R21 | **suite**: answered below |

**F8.** A space moves to a new base only by succession
([D112](../decisions.md#d112-a-base-changes-by-succession-in-a-space-by-root-replacement-in-an-identity)).
Three things follow that the text does not say.

- **A relationship never moves.** It has no owner, so it is never
  succeeded ([D106](../decisions.md#d106-succession-is-the-owners-and-carries-what-the-cut-holds)).
  So every relationship stays in the base it was made in, for good, and
  software keeps that base's rules for as long as any relationship uses it,
  or the two people make a new one.
- **An account has no way to move.** Which space is the account is fixed by
  how the device came by it ([profiles.md](../spec/profiles.md#account));
  no rule makes a successor the account.
- **A successor in another suite looks like being left out.** Its genesis
  key is wrapped by the new suite's seal, which an older device cannot
  open, and "a member who can open no wrap of the successor's genesis has
  been left out whatever it says" ([#following](../spec/spaces.md#following)).
  Who seals for a member still on the old suite is not said either.

*Answered* (the author, 2026-12-05, with question 1,
[D117](../decisions.md#d117-identities-are-post-quantum-from-birth-and-each-space-names-its-suite)):
an identity's suite is fixed at its birth; an owned space moves by
succession; a space nobody can succeed moves by people copying into a new
space and inviting the others, with no mechanism in the specification; a
relationship as the suite proposal's section 8 says, not yet normative.
evolution.md says so, marked as waiting for the suite's text.

The plain answer before it, and the one the first suite 2 proposal took: a change of suite
is a fresh start, and evolution.md says so. A base change that keeps the
suite moves owned spaces by succession, and leaves relationships and
accounts where they are. Either way the cost is stated: **the first freeze
is, for every relationship, permanent.**

### G. State

| # | What | Where | Built | Vectors | Serves | Status |
|---|---|---|---|---|---|---|
| G1 | Node ids (16 bytes), the root, the reach node's id | [state.md](../spec/state.md#nodes) | yes | `state.json` | R2 | **ready** |
| G2 | Shared ops 32–36 and their fields; an index as a parent (D66) | [#operations](../spec/state.md#operations), [#a-node-made-in-the-same-entry](../spec/state.md#a-node-made-in-the-same-entry) | yes | `state.json` | R2 | **ready** |
| G3 | Op 37 `checkpoint` | [#checkpoints](../spec/state.md#checkpoints) | written by a light device, read and checked by any holder; light holders built in 0.1.31 | none | R23 | **owed**: in base 1, built first ([D120](../decisions.md#d120-checkpoints-are-in-base-1-and-are-built-first)); where the spec is silent (who writes one and when, how one is asked for, what a light holder keeps, readers, field 3): [light-holders-notes.md](light-holders-notes.md) |
| G4 | Merge rules: accepted for state, ops that do not count, registers and `beside`, moves, deletes, placeless kinds, restore | [#merge-rules](../spec/state.md#merge-rules) | yes | `state.json` (the restore cases) | R2, R3, R11 | **ready** |
| G5 | Canonical state, kind 13, node record fields 1–12 and their order | [#canonical-state](../spec/state.md#canonical-state) | yes (succession reads and writes it) | `state.json` (two canonical states) | R12, R23 | **ready** |
| G6 | A node of an unknown kind is in the state, kept and not shown | [#operations](../spec/state.md#operations) | yes | none | R3, R16 | **ready** |

### H. Profiles

| # | What | Where | Built | Vectors | Serves | Status |
|---|---|---|---|---|---|---|
| H1 | Profile numbers 1–4 (5 retired); field 15 author-owned; the placeless kinds | [profiles.md](../spec/profiles.md#shared-rules-normative) | yes | none | R11, R12 | **ready** |
| H2 | Account kinds 1–7, 10, 11, 13, 18 and their fields, except those in H3 to H5 | [#account](../spec/profiles.md#account) | yes; numbers checked against `account.rs` and `apps.rs` | none | R1, R6, R11, R13, R16 | **ready** |
| H3 | Records of a person's "no" to naming hosts: account kind 2 field 5, kind 14, the reach node's `no record` (key 31084432587055983) | #account, [#reach](../spec/profiles.md#reach), [hosts.md](../spec/hosts.md#telling-others-where-to-reach-you) | yes | none | R7 | **ready**: kept (the author, 2026-12-05, [D122](../decisions.md#d122-the-records-of-a-no-to-naming-hosts-and-of-networks-are-in-base-1)) |
| H4 | Account kind 15, `network` | #account | yes | none | R7 (D76) | **ready**: kept (D122) |
| H5 | Account kinds 8 `storage label`, 9 `token`, 12 `member seen` | #account | no writer found; DEVIATIONS: "`member seen` nodes do not exist yet", spaces kept under their ids, not labels | none | R15, R9, R13 | **out**: 8 and 9 until storage for others is specified, 12 until built; a later need is a kind named by hash ([D121](../decisions.md#d121-account-kinds-8-9-and-12-wait-outside-base-1)) |
| H6 | Text that stored records hold as names: settings `read markers`, `ask routers`; secret purposes `discovery`, `presence`; persona purposes `guardian`, `agent`; the category `People` | #account, hosts.md | yes | none | R7, R13 | **ready** |
| H7 | Files kinds 1–3 and their fields; content inline under 1 KiB | [#files](../spec/profiles.md#files) | yes | `state.json` (files entries) | R2 | **ready** |
| H8 | Relationship kinds 1–8, 10, 18–21; which node is the conversation | [#relationship](../spec/profiles.md#relationship) | yes, numbers match `relationship.rs` | none | R6, R11, R14, R15 | **ready** |
| H9 | Group kind 11; the conversation's fields 1–3; whose word counts (D101); a group made for a call | [#group](../spec/profiles.md#group) | yes | none | R10, R12 | **ready** |
| H10 | The reach node's fields 1 and 2; the host entry `{1: endpoints, 2: static key, 3: token}` | [#reach](../spec/profiles.md#reach) | yes | `mailbox.json` (`reach_node_set`) | R7 | **ready** |

After the freeze no core profile gains a small-integer kind or field: the
base never grows. What a later feature adds to a base space comes as a
kind named by hash, as mail's heading does
([basics/mail.md](../basics/mail.md)), or in a new base. So whatever the
account will need for R13 and R15 is either in base 1 or arrives that way.

### I. Applications

| # | What | Where | Built | Vectors | Serves | Status |
|---|---|---|---|---|---|---|
| I1 | Application document, kind 14: fields, kind and field records, the nine types, the words' rules, malformed | [profiles.md](../spec/profiles.md#the-application-document) | yes, as stage 3's first step (`cardinal-calendar`; the application interface is at a draft `api` 1) | none | R16 | **owed**: in base 1 once the calendar has run on it ([D123](../decisions.md#d123-the-application-document-waits-for-the-calendar)); vectors owed |
| I2 | Document node, kind 0, fields 1–2 | [#document-nodes](../spec/profiles.md#document-nodes) | yes | none | R16 | **owed**, with I1 |

Applications' own documents, Basics among them (calendar, meals, mail),
freeze themselves: each is named by its hash, and a change is a new
application. They are not on this list.

### J. Blobs

| # | What | Where | Built | Vectors | Serves | Status |
|---|---|---|---|---|---|---|
| J1 | A chunk: ChaCha20-Poly1305 under its own key, nonce 0, no associated data; id = `BLAKE3(ciphertext)` | [blobs.md](../spec/blobs.md#encryption) | yes | `blob.json` | R18 | **ready** |
| J2 | Index, kind 5: levels, entries, how a reader checks them | [#index](../spec/blobs.md#index) | yes | `blob.json` (`synthetic_tree`) | R18 | **ready**. The split at 3,000 is a writer's rule and is not frozen |
| J3 | Reference `{1: id, 2: key, 3: size, 4: levels}`, at most 8 levels, known by its shape at any depth | [#references](../spec/blobs.md#references), [#retention](../spec/blobs.md#retention) | yes | `blob.json` | R11, R18 | **ready** |
| J4 | The empty blob | [#chunking](../spec/blobs.md#chunking) | yes | `blob.json` (`empty_blob_reference`) | R2 | **ready** |

Chunk boundaries, the gear table and the convergence secret decide only
deduplication, and are not frozen (the simplicity review's B1).

### K. Records kept beside spaces

| # | What | Where | Built | Vectors | Serves | Status |
|---|---|---|---|---|---|---|
| K1 | Endpoint `{1: carrier, 2: address, 3: port}`; carriers 1 and 2, or 8 bytes of a document's hash; endpoints kept as they came | [hosts.md](../spec/hosts.md#grants), [evolution.md](../spec/evolution.md#carriers-are-named-by-hash) | yes | none | R7 | **ready** |
| K2 | Grant, kind 9: fields 1–9 (4 retired), signed by a device key of the host | [hosts.md](../spec/hosts.md#grants) | yes for hosting a contact (`hosting.rs` signs them); DEVIATIONS also says "there are no grants to another identity", which reads as stale | none | R7, R15 | **ready**: field 3 names roles (mailbox, rendezvous, relay, storage), not wire versions (D128); vectors owed |
| K3 | Invitation, kind 6 (5 retired), and its text form `cardinal:` with base32 | [contact.md](../spec/contact.md#invitations) | yes; `uses` always 1 | none | R6 | **ready**: field 6 `uses` retired, an invitation is used once ([D125](../decisions.md#d125-an-invitation-is-used-once)); vectors owed |
| K4 | Bundle, kind 12: a file of objects, sealed or not | [later.md](../later.md#bundles), formerly sync.md | partly | `sync.json` (`bundle_plain`) | none named | **out**: cut to later.md, kind 12 retired (D124) |
| K5 | The recovery sheet: the words, a host's address, its static key in Crockford base 32 with 3 bytes of its hash | [hosts.md](../spec/hosts.md#restore) | yes | `bip39.json` for the words only | R1, R19 | **ready**; a vector of the key form owed. The restore exchange itself is wire |

### What the vectors pin

The node's `vectors/` (13 files, JSON as the node writes them) and the
spec's own [sync.md vectors](../spec/sync.md#vectors) pin: the encoding,
both AEADs, the phrase to its seeds, blobs (chunking, index, reference),
CPace, every derivation, Ed25519 with ZIP-215, signed-object ids, hybrid
keys from a seed, `seal`, the link handshake and rekey, envelopes and a
reach node, a node made in the same entry with restores and two canonical
states, and rateless reconciliation.

They do not pin: an identity entry, a proof of possession, a wrap, key
chain or recovery wrap, a sealed space entry, an epoch's wraps, guardian
commitments and shares, an invitation, a grant, an application document,
or the sheet's key form.

The "interoperability test vectors for the Fable suite" in the tools
repository (commit 2442fb8, July 2026) are for an earlier design: Noise
`IK_25519_ChaChaPoly_BLAKE3`, HMAC-BLAKE3, scopes, announcements, RSVP.
None of those constructions is in this specification, so they pin nothing
on this list.

For R22, the vectors belong with the base document, not only in one
implementation's repository (question 15, answered yes:
[D127](../decisions.md#d127-test-vectors-are-part-of-the-base), which lists
those owed).

## 3. Counts

As answered on 2026-12-05.

| Status | Rows |
|---|---|
| ready | 49 |
| owed | 4 |
| out | 2 |
| suite | 10 |
| **total** | **65** |

Ready: A1–A3, B3, C1–C3, D1, D2, D4–D8, E1, E2, E4–E6, E8, F1–F7, G1, G2,
G4–G6, H1–H4, H6–H10, J1–J4, K1–K3, K5. Owed: E7 (what a recovery keeps),
G3 (built first), I1 and I2 (the calendar runs). Out: H5, K4. Suite: A4,
A5, B1, B2, B4, B5, B6, D3, E3, F8. Some rows have a second status, which
the row says (A4, B4, C3, D2, D4, D5, E3). Vectors owed are listed in
[D127](../decisions.md#d127-test-vectors-are-part-of-the-base), not counted
here.

Before the answers: ready 35, decide 22, suite 8.

## 4. What is not frozen, and how a change there is signalled

### What passes between running devices

| What | Where | Today's version signal |
|---|---|---|
| Link packets, the handshake, frames, streams, services, priorities | [link.md](../spec/link.md) | none; the handshake follows the suite |
| Sync messages | [sync.md](../spec/sync.md#messages) | none: an op a device does not know is ignored |
| Blob service | [sync.md](../spec/sync.md#blob-transfer) | none |
| Mailbox, rendezvous, relay and storage ops | [hosts.md](../spec/hosts.md#service-messages) | error 3, unknown |
| Envelopes (kind 11, payload kind 7) | [hosts.md](../spec/hosts.md#envelopes) | none; and they wait for days (below) |
| Contact service: hello, genesis, done | [contact.md](../spec/contact.md) | none |
| Pairing: CPace, its messages and strings, the `_cardinal-pair._udp` advertisement | [contact.md](../spec/contact.md#pairing) | none |
| Probes, tags, local discovery | [hosts.md](../spec/hosts.md#probe) | none |
| Ephemeral messages: ring, answer, end, join, ongoing; call frames and routing words | [calls.md](../spec/calls.md) | formats named by hash; the ring itself none |
| Recovery and change fingerprints shown to people | [identity.md](../spec/identity.md#how-guardians-act) | none |
| The local interface | [interface.md](../interface.md) | `api` number; numbers only added |
| The application interface | [apps.md](../spec/apps.md#the-application-interface) | `api`; add-only from `api` 1 |
| Basics' wire formats: voice, video, clipboard | [basics/](../basics/README.md) | named by their documents' hashes |
| An implementation's own store | [implementing.md](../implementing.md#the-store-says-which-format-it-is) | the store says which format it is |

### What D113 showed

[crypto.md](../spec/crypto.md#what-is-deliberately-absent) says "No cipher
lists, no versions on the wire. The suite is part of the identity." That
answers algorithm negotiation, and the answer is right: the suite comes
from the identity log, so nothing is negotiated.

It does not answer a change of a service's messages. D113 retired sync ops
1 and 5 and added 6 and 7. Its cost paragraph: 0.1.29 and 0.1.30 reconcile
nothing with each other; "The wire has no version that would let either
notice this"; every device of a person, and every contact's, needs the
update before they reconcile again. The node then had to guess: it notes
as "older software" a peer that sends op 1 or 5, or that resets with
reason 0 an exchange it opened (`crates/cardinald/src/exchange.rs`). It
also found that pairing across the two does not finish, nor an offer of a
group (DEVIATIONS, "The simplified specification").

### Measured against the uses

- **Use 3**, texts and calls with a cousin far away: two people update on
  different days. Under D113, notices still travelled, and what a notice
  missed waited until both had updated.
- **Use 5**, family chat for relatives who are not technical: a tablet may
  go months without an update. A D113-like change would leave it half in
  touch, and nobody would be told why.
- **Assumption 7**: partitions last days or weeks, so a device can miss an
  update for that long.

So "every device updates together" holds while only the author's household
uses Cardinal, and fails use 5. A rule is needed before anyone outside
depends on it. Before the freeze it changes nothing: drafts promise no
compatibility.

### The smallest rule

*Adopted* (the author, 2026-12-05, question 3,
[D115](../decisions.md#d115-a-changed-service-on-the-wire-gets-a-new-name)),
written into [evolution.md](../spec/evolution.md#changing-the-wire) with the
two parts it does not cover, the handshake and envelopes. The `reset`
reason and sync answer for "not known", and the line on frame types, are
owed in the wire's documents.

Three lines, for link.md and sync.md, written for after the freeze:

- **W1. A changed service gets a new name.** A change that an older device
  would misread gives the service a new name, and the old name is never
  given to anything else, as [interface.md](../interface.md) already does
  for its numbers. Adding an op, or an optional field, needs nothing: a
  device already ignores an op or a field it does not know. The name may be
  a small number from the link's table or the 32-byte hash of the service's
  document, which the link already takes for an application's own
  protocol ([link.md](../spec/link.md#streams)).
- **W2. "Not known" is said, not guessed.** A device opened a stream for a
  service it does not know resets it with a reason that says so; one sent a
  request whose op it does not know answers so (hosts' error 3, which sync
  would gain). Today `reset` has a reason field and no values for it. A
  device that hears "not known" from a peer tells its person, "Ben's laptop
  needs an update", and uses the older service with that peer.
- **W3. Overlap is the software's choice.** Software that makes such a
  change keeps answering the old name for as long as it has peers that
  speak only it. How long is not a rule.

**Why this is not negotiation.** Nothing chooses an algorithm. The session
is already authenticated when a stream opens, so only the peer itself can
answer "not known"; nobody in the middle can force the older service.

**What W1 to W3 do not cover.**

- **The handshake and packets.** A changed handshake is a change of suite,
  which the peer's identity log says. A new packet type is already met
  with silence. A frame type a device does not know is not covered by
  link.md today; one line is owed there: it is ignored.
- **Envelopes wait.** An envelope deposited in the old form sits in a
  mailbox for up to the grant's retention (the node keeps 30 days). A
  device that changes the envelope reads the old form for one retention
  period.
- **Pairing** happens before any session. A changed pairing advertises
  under a new service type or channel tag, which is W1 again.
- **Grants** name services by number (K2): their field 3 must name roles,
  or W1 changes what a stored grant means.

The alternative, **no rule**, keeps link.md as it is and asks every device
to update together after the freeze. It costs nothing to write, and use 5
pays for it.

## 5. The root-key decision

Presented plainly. The choice is the author's.

### What is true today

- Suite 1 signs everything with Ed25519; the root comes from the phrase
  ([identity.md](../spec/identity.md#recovery-phrase)).
- [later.md](../later.md#post-quantum-signatures) plans to move an identity
  to a new suite by a root replacement carrying `set_protocol`.
- The suite 2 proposal (branch `pq-signatures`, under outside review, not
  accepted) shows that this plan does not protect an identity once Ed25519
  can be forged. The replaced root stays in the log. A forged second
  replacement of it, concurrent with the real one, leaves two roots in
  effect: the identity is contested, or frozen if it has no guardians.
  Checked here against the text: identity.md#contested-identities, and
  model/rules.md line 148, where `revoked3` exempts a self-replacement. So
  an identity made under suite 1 cannot be made safe by moving it; it has to
  be a new identity.
- F8 above: a relationship can never move to another base, and an account
  has no way to.

### Freeze with suite 1 now

**What it costs.**

- Every identity, relationship and account made under base 1 is a fresh
  start when suite 2 comes: new identities, contacts met again in person
  ([later.md](../later.md#starting-over)), spaces made again, files copied
  in. By then people outside the family depend on it.
- Until then, anyone who can forge Ed25519 can contest or freeze any
  identity, whenever they like (the proposal's section 1).
- Base 1's software keeps Ed25519 and ZIP-215 for as long as base 1
  relationships last, which F8 says is for good.

**What it buys.**

- The freeze comes sooner, and everything frozen has run.
- Entries stay small: a sealed entry with 200 bytes of ops is 578 bytes,
  against 2,936 in suite 2 (the proposal's section 12, not recomputed
  here). Envelopes stay at 1 KiB.
- The cryptographer reviews a smaller, more usual composition.

### Wait for suite 2, and freeze with it

**What it costs.**

- Suite 2 is not built. By answer 13 it must be built and run before it is
  frozen, so the freeze waits for that.
- About five times the storage per entry; envelopes and inline notices of
  4 KiB; a root signature of seconds on a phone (estimated, not measured).
- `seal` on X-Wing, pinned to an Independent Submission draft (-11) whose
  binding proofs are marked TODO.
- More for the cryptographer: ML-DSA-44, SLH-DSA, X-Wing, the call keys,
  the weak-key rule.

**What it buys.**

- Identities made at the freeze outlive a quantum computer: their roots
  are SLH-DSA, which rests on the hash alone.
- The fresh start happens now, while only the family uses Cardinal, as at
  0.1.13.

### What the base must fix now, either way

So that a change of suite stays possible at all:

1. **Read the protocol record before anything the suite decides** (D6,
   point 2). Without it, an older device calls a new-suite identity
   malformed instead of saying "Update".
2. **Say what a change of suite does to spaces** (F8): a fresh start, or
   the rules for a successor in another suite. Today the text promises a
   path that does not work.
3. **One rule for which strings name the suite** (C3).
4. **The hybrid key record is closed** (B4), so a fingerprint means one
   key.
5. **Draft data at the freeze** (D6, point 1).

*Answered, 2026-12-05:* 1 by D118; 2 by D117, written in evolution.md and
marked as waiting for the suite's text; 3 and 4 by D126; 5 by D116.

**What need not change now.**

- **A suite field.** The base fixes the suite, and the protocol record
  names the base. A field of its own would say the same twice.
- **Fingerprints in place of raw keys.** Suite 2 names keys by a 32-byte
  fingerprint, the same size as an Ed25519 key. With a fresh start between
  suites, base 1 gains nothing by naming keys so now: base 2 is a new
  document and may change any shape. If the author takes suite 2 before
  the freeze, fingerprints come with it.
- **The review's Q4** (keep ML-KEM in the handshake, and so in every link
  key in a log). Under suite 2 the handshake's ML-KEM steps carry the
  authentication that replaces the device proof (the proposal's section 7),
  so the answer follows the suite decision.

## 6. Items owed from earlier

| Item | Where it was owed | Still open? |
|---|---|---|
| Ringing made normative, with the formats a caller offers given by name | [D65](../decisions.md#d65-two-lines-a-small-base-and-basics-that-are-endorsed-and-not-normative) cost; [calls.md](../spec/calls.md): "to be normative before it is frozen" | **Open, being written.** Question 17: made normative as a versioned wire document, on core branch `ringing`. Under R21 a ring is wire, so it is owed as normative text (R8, R22), versioned by W1, not frozen |
| A way for an op to name a node made earlier in the same entry | D65 cost (mail's heading) | **Closed** by [D66](../decisions.md#d66-a-node-goes-under-one-made-earlier-in-its-entry-named-by-index): an index in `create` and `move` parent fields; built; pinned by `state.json`. Parent fields only: a reply cannot answer a message made in the same entry |
| A cryptographer's review "before any part is frozen" | [crypto.md](../spec/crypto.md); [link.md](../spec/link.md) for the handshake | **Open** |
| Core kinds 15–63 "reserved until the base is frozen" | [encoding.md](../spec/encoding.md#registry-of-core-kinds) | **Closed** by D128: never used |
| Whether the protocol record stays | D104 cost | **Closed** by D112: it stays |
| Whether policy field 1 stays | D102 | **Closed** by D111: the policy record is gone |
| Document nodes, "decided before the freeze" | [proposals/applications.md](applications.md) | **Closed** by D105; the document format itself is I1 |
| Run the table of what has run "again before freezing" | [applications.md](applications.md#freeze-what-has-run), answer 13 | **Open**: this list is a first pass at it. That table also says base 1 moves to base 2 "with one `set_protocol`" and mentions extensions; both are out of date after D104 and D112 |
| Review questions Q1 (host-naming consent), Q2 (a device that names itself), Q3 (contacts through hosts only), Q4 (handshake KEM), Q6 (Bluetooth), Q7 (`uses`) | an internal review, not published | Q1 and Q2 **closed** by D122: kept. Q7 **closed** by D125: an invitation is used once. Q3, Q4 and Q6 **open in the repository**; Q4 follows the suite (section 5); Q3 and Q6 touch only the wire |
| The recovery review | requirements.md R19, R20 | **Partly closed** by D119: guardians are in base 1, their formats marked for it. What a recovery keeps and rejects, and E7 with it, is **open** |
| Text gaps for a second implementer: who gets a session (link.md line 37 against D50), "proofs are omitted", the busy code for `relay`, a pairing message larger than a datagram, reset reasons | wire-hosts.md (b) | **Open**, checked by search only. All wire: owed for R22, not for the freeze |

## 7. Candidates to cut before freezing

An item that serves no requirement or use is cut, or put in later.md,
before it is frozen, not after.

*Answered, 2026-12-05:* K4 cut
([D124](../decisions.md#d124-bundles-are-cut)); K3 field 6 cut
([D125](../decisions.md#d125-an-invitation-is-used-once)); H3 and H4 kept
([D122](../decisions.md#d122-the-records-of-a-no-to-naming-hosts-and-of-networks-are-in-base-1)).
G3 is in base 1 and built first (D120); H5's three kinds are left out until
specified or built (D121). F5's `add_member` field 3 was not asked about,
and stays as it is.

- **K4, bundles (kind 12).** No use names them; assumption 3 has two
  devices meet on a local network instead. D103 left them "waiting on a
  measurement". If cut, kind 12 is retired with the others. The simplicity
  review's S15 says the same.
- **K3 field 6, an invitation used more than once.** Its user was the front
  door, gone with D103. The node always writes 1. It would serve use 5 only
  if relatives are to join by one link sent to all of them; the
  requirements do not say so.
- **H3 and H4, if the review's Q1 and Q2 are answered no.** They serve R7
  as D64, D69, D75 and D76 have it; the review asked whether any use needs
  them.

Not cut, though unbuilt, because something names them: G3 checkpoints
(R23), H5's three account kinds (R15, R9, R13), F5's `add_member` field 3
(R17). Their question is whether base 1 holds them unrun (questions 7 and
8).

## 8. What could not be verified

- Whether the calendar and the application documents have run in answer
  13's sense, the author living with them (I1, I2).
- The suite 2 proposal's cryptographic claims: the weak ML-DSA keys,
  X-Wing's text, the call keys. And its sizes, costs and phone estimates,
  which are quoted, not recomputed.
- That nothing in the node writes account kinds 8 and 9: a search found no
  writer, which is not proof.
- Whether grants to another identity are built in full: the code signs
  them for hosting a contact, while one DEVIATIONS line says there are
  none.
- Whether the review's Q1 to Q7 were answered outside the repository.
- The R22 text gaps in section 6, checked by search, not read through.
- Only node 0.1.30 was read; no client, and no running device.

## 9. Questions for the author

Ranked by how much else waits on them. Each has a recommendation; each is
the author's call.

1. **Root keys: freeze on suite 1 now, or make suite 2 the base's suite
   first?** Recommendation: suite 2 first, as a fresh start while only the
   family uses Cardinal, frozen once it has run and the cryptographer has
   read it. A suite 1 freeze makes every identity and relationship a later
   fresh start, when others depend on it.

   **Answered:** option C, with a suite for each space (pq-signatures.md,
   second version). Its normative text waits for the outside review;
   evolution.md says the identity suite is not settled and the freeze waits
   for it ([D117](../decisions.md#d117-identities-are-post-quantum-from-birth-and-each-space-names-its-suite)).
2. **What is the base document whose hash is frozen?** Recommendation: what
   this list marks, the rules that give it meaning, and its vectors; the
   wire in documents of their own. evolution.md says so.

   **Answered:** yes ([D114](../decisions.md#d114-the-base-is-what-is-signed-and-stored)).
3. **Adopt W1 to W3 for wire changes after the freeze?** Recommendation:
   yes, written with base 1.

   **Answered:** yes, in evolution.md, with the handshake and envelopes as
   its two exceptions ([D115](../decisions.md#d115-a-changed-service-on-the-wire-gets-a-new-name)).
4. **At the freeze, is draft data (every genesis names the zero base) read
   as base 1, or is it a fresh start?** Recommendation: a fresh start, which
   suite 2 needs anyway.

   **Answered:** a fresh start ([D116](../decisions.md#d116-draft-data-is-a-fresh-start-at-the-freeze)).
5. **Freeze the recovery rows (E1–E8) only after the recovery review?**
   Recommendation: yes. Adding guardians in a later base would mean a new
   base for every identity.

   **Answered:** guardians go in. The formats (E1–E6, E8) are marked for
   base 1; what a recovery keeps and rejects, and E7 with it, is still
   under the author's recovery review and owed before the freeze
   ([D119](../decisions.md#d119-guardians-are-in-base-1-what-a-recovery-keeps-is-owed)).
6. **Relationship kinds 13–17 as the spec numbers them, or 64–68 as the
   node writes them?** Recommendation: the spec's; the node changes at the
   fresh start.

   **Answered:** the spec's numbers; the node changes at the fresh start (D119).
7. **Checkpoints (op 37): in base 1, built and run first, or left out?**
   Recommendation: in, and built first. Light holders are on the roadmap
   (R23), and a later base cannot reach relationships.

   **Answered:** in base 1, built first, on node branch `light-holders`
   ([D120](../decisions.md#d120-checkpoints-are-in-base-1-and-are-built-first)).
8. **Account kinds 8, 9 and 12, unbuilt: in base 1?** Recommendation: build
   12 (R13) before the freeze or leave it out; leave out 8 and 9 until
   storage for others (R15) is specified. A later need can be a kind named
   by hash.

   **Answered:** 8 and 9 left out until storage for others is specified,
   12 until built; a later need is a kind named by hash
   ([D121](../decisions.md#d121-account-kinds-8-9-and-12-wait-outside-base-1)).
9. **The application document (I1, I2): in base 1 only once the calendar
   has run?** Recommendation: yes, as answer 13 says.

   **Answered:** yes ([D123](../decisions.md#d123-the-application-document-waits-for-the-calendar)).
10. **A change of suite is a fresh start, said in evolution.md (F8)?**
    Recommendation: yes, and say that relationships and accounts never
    move base.

    **Answered** with question 1: identities are fixed at birth; owned
    spaces move by succession; spaces nobody can succeed move by people
    copying into a new space and inviting the others, with no spec
    mechanism; relationships as the suite proposal says, not yet
    normative (D117).
11. **A genesis naming an unknown base is held unjudged, whatever its
    signature records hold (D6)?** Recommendation: yes, one sentence.

    **Answered:** yes ([D118](../decisions.md#d118-a-genesis-naming-an-unknown-base-is-held-unjudged-whatever-its-signatures-hold)).
12. **Bundles (kind 12): cut?** Recommendation: cut to later.md.

    **Answered:** cut ([D124](../decisions.md#d124-bundles-are-cut)).
13. **Invitation `uses` above 1: keep?** Recommendation: cut, unless
    relatives are to join by one shared link.

    **Answered:** cut: an invitation is used once ([D125](../decisions.md#d125-an-invitation-is-used-once)).
14. **Every signed string names its suite (C3); the hybrid key record is
    closed (B4)?** Recommendation: yes to both.

    **Answered:** yes to both ([D126](../decisions.md#d126-every-signed-text-names-its-suite-and-a-hybrid-key-holds-two-keys)).
15. **Vectors part of the base, with the missing ones written (identity
    entry, sealed entry, wraps, invitation, grant, application document,
    the sheet)?** Recommendation: yes; R22 asks for them.

    **Answered:** yes; the missing ones are listed as owed
    ([D127](../decisions.md#d127-test-vectors-are-part-of-the-base)).
16. **Small lines: depth counting (A1), the body is one canonical record
    (A4), grant field 3 names roles (K2), kinds 15–63 never used (A2)?**
    Recommendation: write the node's readings, and "never used".

    **Answered:** yes ([D128](../decisions.md#d128-four-small-readings-written-down)).
17. **Ringing made normative now, as a versioned wire document, not on
    the freeze list?** Recommendation: yes, before anyone outside the
    family rings.

    **Answered:** yes: [spec/calls.md](../spec/calls.md), calls 1
    ([D129](../decisions.md#d129-ringing-is-a-wire-document-with-its-own-version)).
18. **The review's Q1 and Q2 (H3, H4)?** Recommendation: answer them
    before the freeze, since the records they ask about are stored.

    **Answered:** keep both; they serve R7 and go into base 1
    ([D122](../decisions.md#d122-the-records-of-a-no-to-naming-hosts-and-of-networks-are-in-base-1)).
