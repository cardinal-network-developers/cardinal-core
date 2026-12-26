# Proposal: the freeze list

**Draft, 2026-12-04. Not normative.** Written for the author. Nothing in
[spec/](../spec/) changes until the author decides.

**Answered by the author, 2026-12-05.** Every question in
[section 9](#9-questions-for-the-author) up to 18 has an answer, written
there and in [decisions.md](../decisions.md), D114 to D128. Question 17,
ringing, became [calls.md](../spec/calls.md) (D129). It drafts what
[requirements.md](../requirements.md) R21 asks for: "What is signed and
stored keeps its meaning forever. What passes between running devices may
change, with a version."

**The identity suite, 2026-12-12.** The author ruled the identity suite
point by point without waiting for the outside review (D183 to D201), and
it is in [spec/crypto.md](../spec/crypto.md#the-identity-suite). The
cryptographer's review still comes before the freeze.

**Recounted, 2026-12-17.** Every row of section 2 was read again against
core branch `fresh-start` at eee2fba and node branch `fresh-start` at
eea0225 (its code, `DEVIATIONS.md` and `vectors/`), after decisions D129
to D300. The rows of the old suite (A4, A5, B1 to B6, C3, D3, D7, E3) are
brought up to the identity suite, rows are added for what is signed or
stored and came or changed since 2026-12-05, section 3 counts again,
section 6 is rewritten as what holds the base open, and section 9 has
new questions after the answered ones. What was written on 2026-12-05 and
still holds is kept as it was.

It is step 4 of the plan: write the freeze list, decide root keys there,
then a cryptographer's review, before anyone outside the family depends on
Cardinal.

**Read against (2026-12-17):** core `fresh-start` eee2fba; node
`fresh-start` eea0225 (workspace version 0.2.0, released in no tag: the
newest tag, v0.1.31, is not in its history), its `DEVIATIONS.md`, its code
and its `vectors/`, which are byte for byte the core's
[vectors/](../vectors/README.md); and the node's copy of
[model/rules.md](../model/rules.md), which is byte for byte the core's.

**Read against (2026-12-05):** core branch `simplify` at 77c3adb, which
node 0.1.30 is built to; node tag `v0.1.30`, its `DEVIATIONS.md`, its code
and its `vectors/`; core branch `pq-signatures` (proposal and review, not
accepted then); and the simplicity review of 2026-12-03
(an internal review of 2026-12-03, not published),
whose own draft freeze list this one extends to every file.

**What "checked" means here.** Every row's location was read in the spec.
"Built" was checked in the node's code (its constants and readers) or
`DEVIATIONS.md`, as the row says. "Vectors" names a file in
[vectors/](../vectors/README.md) that pins it, or says none does. Anything
not checked says so ([section 8](#8-what-could-not-be-verified)).

## Contents

1. [What goes on the list](#1-what-goes-on-the-list)
2. [The inventory](#2-the-inventory)
3. [Counts](#3-counts)
4. [What is not frozen, and how a change there is signalled](#4-what-is-not-frozen-and-how-a-change-there-is-signalled)
5. [The root-key decision](#5-the-root-key-decision)
6. [What is owed before the base closes](#6-what-is-owed-before-the-base-closes)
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
Since 2026-12-05 everything built has been built on the node's unreleased
`fresh-start` line: it has run in the node's tests and the GTK port's
drives, and nobody has lived with it yet
([section 6](#6-what-is-owed-before-the-base-closes), (a);
[question 20](#9-questions-for-the-author)).

**Every row names what it serves**, a requirement R1 to R24 or a use 1 to 7,
as [requirements.md](../requirements.md#how-to-use-this-page) asks. A row
that serves none is a candidate to cut ([section 7](#7-candidates-to-cut-before-freezing)).

**Statuses.**

- **ready**: can be frozen as written, and is built.
- **owed**: decided for base 1, and owes something before the freeze: to be
  built or run, a rule under review, or text; the row says which.
- **out**: cut, or left out of base 1.
- **suite**: on 2026-12-05, "its bytes change with the base's identity
  suite, decided in principle and written after the outside review". Since
  2026-12-12 the suite is decided (D183 to D201), written in
  [crypto.md](../spec/crypto.md#the-identity-suite) and built, so from
  2026-12-17 **suite** means: written and built in the identity suite, and
  waiting for the cryptographer's review, which crypto.md asks for "before
  any part is frozen" ([section 6](#6-what-is-owed-before-the-base-closes), (c)).

Until 2026-12-05 a fifth status, **decide**, marked rows owing the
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

Columns: what; where it is specified; whether node `fresh-start` eea0225
builds it; which vectors pin it; what it serves; status. Rows added on
2026-12-17 say "new" after their number.

### A. Encoding

| # | What | Where | Built | Vectors | Serves | Status |
|---|---|---|---|---|---|---|
| A1 | Varint, the six value types, canonical form, limits | [encoding.md](../spec/encoding.md#varint) to #limits | yes | `encoding.json`: 29 valid, 23 invalid | R21, R22 | **ready**: the node's reading of depth is written ([D128](../decisions.md#d128-four-small-readings-written-down)); its vectors pin 32 levels taken, 33 refused |
| A2 | Key 0 is the kind; the core kind numbers; an application's kinds named by hash | [#kinds](../spec/encoding.md#kinds), [#registry-of-core-kinds](../spec/encoding.md#registry-of-core-kinds) | 1–7, 9, 11, 13, 14 yes; 8, 10, 12 retired | in part, through the files below | R21 | **ready**: kinds 15–63 are never used (D128); kind 12 is retired with bundles ([D124](../decisions.md#d124-bundles-are-cut)) |
| A3 | Unknown fields kept; objects kept and passed on as their own bytes; reserved and retired keys | [#unknown-fields](../spec/encoding.md#unknown-fields) | yes | none of its own | R3, R21 | **ready** |
| A4 | Signed object: fields 0–2; the body one canonical record; at least one signature ([D176](../decisions.md#d176-eight-base-and-blob-details)); keys sorted by their bytes, a prefix first, and unique ([D159](../decisions.md#d159-three-byte-level-rules)); id over body and the keys as their records hold them; records closed; field lengths the suite's, read as bytes of any length until the suite is known | [#signed-objects](../spec/encoding.md#signed-objects) | yes | `identity.json`, `space.json` (signed objects, and a genesis of other key lengths held unjudged), `ed25519.json` (`signed_object`) | R4, R21 | **ready** (was suite): the frame is a lock ([A6](#a-encoding)) and reads any suite's records; what the records hold is B7, B8 and B12. A genesis of an unknown base is held whatever they hold ([D118](../decisions.md#d118-a-genesis-naming-an-unknown-base-is-held-unjudged-whatever-its-signatures-hold)) |
| A5 | What a signature covers: an identity's objects signed in the pure forms under `cardinal 2 object` over the id; a space suite 1 entry by Ed25519 over `"cardinal sig 1" \|\| id`, the suite's own string | [#signed-objects](../spec/encoding.md#signed-objects), [crypto.md](../spec/crypto.md#context-strings), [suites/space-1.md](../suites/space-1.md) | yes | `signatures.json` (context strings), `ed25519.json` (`signed_object`) | R21 | **suite** |
| A6 new | What every base keeps, the locks: the id rule over keys of any length; the identity log's frame (kind 2, fields 1, 2, the genesis's 5); the space's envelope (sealed fields 0–4, AEAD, nonce, `entry key`, `epoch id`, the epoch seal, the inner kind, fields 7, 8 and the protocol record, read in `start`) ([D131](../decisions.md#d131-what-every-base-keeps), D159) | [evolution.md](../spec/evolution.md#what-every-base-keeps) | yes: a genesis of an unknown base is held and read by the locks alone | `identity.json`, `space.json` ("A genesis held unjudged") | R21 | **ready** |

The text rendering ([#text-rendering](../spec/encoding.md#text-rendering))
is for tools and examples, and is not frozen.

### B. Signatures and keys: the identity suite

The base's suite is [crypto.md's identity suite](../spec/crypto.md#the-identity-suite)
(D183 to D201): roots SLH-DSA-SHAKE-128s and Ed25519 together, device and
admin keys ML-DSA-44, keys named by fingerprint. B1 to B6 are the rows of
2026-12-05 brought up to it; B7 to B12 are its parts that had no row.

| # | What | Where | Built | Vectors | Serves | Status |
|---|---|---|---|---|---|---|
| B1 | The identity suite: BLAKE3; SLH-DSA-SHAKE-128s and Ed25519 roots; ML-DSA-44 device and admin keys; X25519; ML-KEM-768; the two AEADs; CPace; BIP-39 | [crypto.md](../spec/crypto.md#the-identity-suite) | yes (`ml-dsa` 0.1.2 and `slh-dsa` 0.2.0, pinned; `ed25519-zebra`; `ml-kem` 0.3) | across the files; `signatures.json` | R4, R21 | **suite** |
| B2 | Verification: Ed25519 by ZIP-215 wherever used (a root's half, space suite 1, call keys), keys of small order refused in all fourteen encodings; ML-DSA-44 and SLH-DSA as their documents say | [#signature-verification](../spec/crypto.md#signature-verification) | yes (`ed25519-zebra`, the small-order check in `verify`) | `ed25519.json`: 227 ZIP-215 cases; `signatures.json`: verifications that fail | R4, R21 | **suite**. The simplicity review called it the most important line on the list: two readers that disagree on one signature split a log |
| B3 | `derive()`: BLAKE3 key derivation under `"cardinal 2 " \|\| purpose`, extended output for longer keys | [#derivations](../spec/crypto.md#derivations) | yes | `derive.json`: 20 purposes | R21 | **ready**; the prefix says `cardinal 2` since the fresh start ([D194](../decisions.md#d194-a-fresh-start-and-the-base-strings-say-cardinal-2)) |
| B4 | Hybrid public key record `{1: x25519, 2: ML-KEM key}`, closed; its fingerprint; "malformed", with FIPS 203's check on arrival | [#hybrid-public-keys](../spec/crypto.md#hybrid-public-keys) | yes: the node now refuses any key but 1 and 2 (`hybrid.rs`), as D126 asked | `hybrid.json` | R4, R21 | **suite** |
| B5 | Hybrid key pair from a seed; the 96-byte private material that wraps carry | same | yes | `hybrid.json` | R19 | **suite** |
| B6 | `seal`: X25519 plus ML-KEM-768, `derive("seal", ...)`, ChaCha20-Poly1305 with nonce 0, output `{1: E, 2: ct, 3: c}` | [#sealing](../spec/crypto.md#sealing) | yes | `seal.json` | R4, R12, R19 | **suite** |
| B7 new | Roots: 64-byte key, 7,920-byte signature, both halves required, a plain AND ([D184](../decisions.md#d184-a-root-signs-twice-slh-dsa-and-ed25519)); the private key from 80 bytes of `derive("root key", entropy)` split as root-1.md says ([D195](../decisions.md#d195-the-identity-suites-safeguards)) | [#roots](../spec/crypto.md#roots), [algorithms/root-1.md](../algorithms/root-1.md) | yes | `signatures.json` (Root 1), `identity.json`, `bip39.json` | R1, R4, R19, R21 | **suite**: whether the AND needs a binding, and the departure from FIPS 205's random bit generator, are the cryptographer's (D184, D195) |
| B8 new | Device and admin keys: ML-DSA-44, pure, hedged; 1,312-byte key, 2,420-byte signature, the private key kept as its seed ([D183](../decisions.md#d183-roots-are-fixed-device-keys-are-swappable)) | [#device-and-admin-keys](../spec/crypto.md#device-and-admin-keys), [algorithms/ml-dsa-44.md](../algorithms/ml-dsa-44.md) | yes | `signatures.json` (ML-DSA-44) | R4, R21 | **suite** |
| B9 new | Context strings `cardinal 2 object`, `cardinal 2 add key`, `cardinal 2 restore`; hedged signing; verify before release (D195). The last two are how a signature is made, not what is stored: listed so that the review reads them with the rest | [#context-strings](../spec/crypto.md#context-strings), [#hedged-signing](../spec/crypto.md#hedged-signing), [#verify-before-release](../spec/crypto.md#verify-before-release) | yes | `signatures.json` (Context strings; hedged signatures fixed through the internal functions) | R4, R21 | **suite** |
| B10 new | Weak keys: an ML-DSA-44 key whose `t1` is all 0 or 1023; an Ed25519 key or root half of small order; an `add_key` of either is not written as its table says | [#weak-keys](../spec/crypto.md#weak-keys) | yes | `signatures.json` (Weak keys) | R4, R21 | **suite**: the weak-key arithmetic is the cryptographer's (D195) |
| B11 new | Fingerprints `BLAKE3(algorithm id \|\| key)`; algorithm ids, 32 bytes, the hash of each algorithm's document, a draft name until the freeze; where a key is named by fingerprint and where it is carried whole ([D185](../decisions.md#d185-keys-are-named-by-fingerprint-algorithm-included), [D200](../decisions.md#d200-each-signature-algorithm-is-a-document-named-by-its-hash)) | [#fingerprints](../spec/crypto.md#fingerprints), [identity.md](../spec/identity.md#keys-named-by-fingerprint) | yes (`suite.rs`) | `signatures.json` (fingerprints, algorithm ids), `identity.json`, `keys.json` | R4, R21 | **ready**; the draft ids become document hashes at the freeze (C4) |
| B12 new | The documents published with the base and named by their own hash: [algorithms/root-1.md](../algorithms/root-1.md), [algorithms/ml-dsa-44.md](../algorithms/ml-dsa-44.md), and [space suite 1](../suites/space-1.md) (Ed25519 space keys named by their 32 bytes, `"cardinal sig 1"`, the frames of a group call, what it replaces) | as named | yes | `signatures.json`, `ed25519.json` | R4, R12, R21 | **suite** |

[Space suite 2](../suites/space-2.md) is a draft named by its own hash,
built in node round 1214a and pinned by `space-2.json`, and not normative
until its own outside review ([D130](../decisions.md#d130-every-genesis-names-its-base));
it is not on this list ([question 22](#9-questions-for-the-author)).

### C. Strings that stored data depends on

Every fixed text that goes into a hash, a derivation, a seal or a
signature, sorted by whether stored data depends on it. Strings that only
running devices use are listed too, so that nothing is missed; they are not
frozen. Brought up to the identity suite on 2026-12-17.

| String | Used in | Stored? |
|---|---|---|
| derive purposes `seal`, `root key`, `recovery key`, `entry key`, `epoch id`, `reach node`, `hybrid key` | crypto.md table | yes |
| seal contexts `"identity key"`, `"key chain"`, `"recovery wrap"`, `"recovery share"` (each `\|\| identity id`), `"space key" \|\| epoch id` | identity.md, spaces.md | yes |
| `cardinal 2 object`, `cardinal 2 add key` | crypto.md, every identity signature and proof of possession | yes |
| `"cardinal sig 1"` | space suite 1's entries | yes |
| `"cardinal guardian"` | identity.md, guardian commitments (a keyed hash) | yes |
| `BLAKE3(entry id \|\| varint(i))`, node ids | state.md | yes |
| `BLAKE3("identity log" \|\| identity id)`, the log's set label | identity.md, sync.md; a storage host keeps logs under it | yes |
| `"cardinal draft algorithm: "`, `"cardinal draft space suite: "`; the zero base | the draft names in `add_key` field 7 and protocol record field 3, and the base in field 5 | yes, until the freeze (C4) |
| derive purpose `convergence`; `"cardinal 2 gear"` | blobs.md | no: only a writer uses them; a reader takes the key from the reference. A change costs dedupe with old content |
| derive purposes `mailbox`, `discovery`, `presence`, `one-time`, `pairing channel`, `invite`, `token`, `pair`, `pair typer key`, `pair shower key`, `handshake`, `rekey`, `restore`; `"cardinal 2 mac1"`, `"cardinal 2 handshake"`, `"cardinal 2 rekey"`, `"cardinal 2 pair"` and its companions `typer`, `shower`, `confirm`; `cardinal 2 restore` | link, hosts, contact, BLE | no: running devices only (mailbox keys live as long as an envelope waits, [section 4](#4-what-is-not-frozen-and-how-a-change-there-is-signalled)) |
| `"cardinal recovery fingerprint"`, `"cardinal change fingerprint"` | identity.md, words shown to people | no: computed by two running devices at one time |
| `"cardinal call frame v2"` and video's `v2` strings; space suite 2's `cardinal space 2 …` strings; `"cardinal draft format: "`, `"cardinal draft carrier: "`, the clipboard's | calls.md, suites, basics, carriers | no |

The `"bundle"` seal context went with bundles (K4), and `"cardinal device
proof"` with the device proof ([D191](../decisions.md#d191-a-session-carries-a-device-claim-not-a-signed-proof)).

| # | What | Status |
|---|---|---|
| C1 | The stored derive purposes and seal contexts above | **ready** (the outputs are suite: they ride on B3 and B6) |
| C2 | Node ids and the identity log label | **ready** (also G1 and D8) |
| C3 | **Which strings name the suite.** The base's say `cardinal 2`, in the derivation prefix and the identity suite's contexts; a space suite's are its document's, as `"cardinal sig 1"` is space suite 1's ([D126](../decisions.md#d126-every-signed-text-names-its-suite-and-a-hybrid-key-holds-two-keys), D194). `"cardinal guardian"` goes into a keyed hash and is unchanged; seal contexts need nothing, since `seal` derives its key under the prefix | **ready**; built; pinned by `derive.json` and `signatures.json` |
| C4 new | **Draft names that stand for hashes until the freeze**: the zero base, `BLAKE3("cardinal draft space suite: 1")`, and the two draft algorithm ids. At the freeze each becomes its document's hash, which changes every fingerprint, id and vector that holds one ([evolution.md](../spec/evolution.md#the-base-is-frozen), D130, D136, D200) | **ready** as a rule; computing the hashes and the vectors again is a step of the freeze itself ([section 6](#6-what-is-owed-before-the-base-closes), (a)) |

### D. Identity log

| # | What | Where | Built | Vectors | Serves | Status |
|---|---|---|---|---|---|---|
| D1 | Identity entry: fields 0–5, 4 reserved, the protocol record in every genesis ([D130](../decisions.md#d130-every-genesis-names-its-base)); one signature; 65,536 bytes as encoded, signatures included; each parent once ([D171](../decisions.md#d171-eight-identity-readings)); log order | [identity.md](../spec/identity.md#entries) | yes | `identity.json` (a genesis, a device added, a new encryption key, space keys) | R4, R21 | **ready**; the vector D127 owed is there |
| D2 | Powers 1–3; ops 1 `add_key` (field 1 the whole key, 7 its algorithm), 2 `remove_key` (by fingerprint), 3 `set_encryption_key`, 4 `wrap`, 10 `set_protocol`; root replacement; an op not written as its table says is allowed to no key ([D137](../decisions.md#d137-four-more-op-shapes-are-allowed-to-no-key), D171) | [#keys-and-powers](../spec/identity.md#keys-and-powers), [#operations](../spec/identity.md#operations), [#roots](../spec/identity.md#roots) | yes (op numbers match `identity/src/entry.rs`) | `identity.json` for `add_key` and `set_encryption_key`; none for `remove_key`, `wrap`, `set_protocol`, a root replacement | R1, R4 | **ready** for numbers and shapes; the fields that hold keys are suite |
| D3 | Proof of possession: under `cardinal 2 add key`, over `binding \|\| fingerprint(key) \|\| varint(power) \|\| link key`, the genesis binding being the root's fingerprint, a root's ending at `varint(power)` | #operations | yes | `identity.json` (proof message, proof) | R1, R4 | **suite** |
| D4 | Wraps `{1: target fingerprint, 2: encryption key fingerprint, 3: sealed}`; the key chain carrying every tip, chained by whoever holds one ([D172](../decisions.md#d172-the-key-chain-carries-every-tip), D196); recovery wraps; seals in the genesis end in the root's fingerprint | [#the-identity-encryption-key](../spec/identity.md#the-identity-encryption-key) | yes | `keys.json` | R1, R4 | **ready** as shapes; what they seal is suite |
| D5 | The identity rules: strata, revocation, roots, contested and frozen and the cut ([D146](../decisions.md#d146-an-ambiguous-identity-is-a-non-member-from-its-cut)), a `recover` naming only its signer (D134), entries refused on arrival (D149), two bases at once (D152), no key while frozen (D154), an algorithm the device lacks ([D211](../decisions.md#d211-an-algorithm-a-device-lacks-holds-the-log-only-when-it-could-matter)), a confirmation from a log held unjudged (D271) | [model/rules.md](../model/rules.md), [#evaluating-a-log](../spec/identity.md#evaluating-a-log), [#refused-on-arrival](../spec/identity.md#refused-on-arrival) | yes: the node runs a byte-identical copy of rules.md (`crates/identity/rules/rules.md`), with differential tests against the Python model | model scenarios and fuzzer; `guardians.json` (a recovery in effect, the entries still valid) | R4, R19, R20, R21 | **ready**: what a recovery keeps is settled by the review (D212), and who signs a guardian's acts by D186 |
| D6 | The protocol record `{1: base hash}`, in every genesis; its field 3 malformed in an identity under this base ([D136](../decisions.md#d136-a-space-names-its-suite-and-a-device-lists-its-space-keys), D153); `set_protocol` inside a root replacement; a base the device does not know, read by the locks alone ([D118](../decisions.md#d118-a-genesis-naming-an-unknown-base-is-held-unjudged-whatever-its-signatures-hold), D176) | [evolution.md](../spec/evolution.md#declaring-what-you-speak), [#a-base-a-device-does-not-know](../spec/evolution.md#a-base-a-device-does-not-know) | yes; the node names the zero base in every genesis | `identity.json` ("A genesis held unjudged") | R21 | **ready**: the three points below are answered |
| D7 | The phrase: 24 BIP-39 words with checksum, no PBKDF2; the root from `derive("root key", entropy)` (B7); the recovery seed from `derive("recovery key", entropy)` | [#recovery-phrase](../spec/identity.md#recovery-phrase) | yes | `bip39.json`, `signatures.json` (Root 1, from its entropy) | R1, R19 | **ready** from words to seeds; the root's algorithm is suite (B7) |
| D8 | The identity log's set label | [#distribution](../spec/identity.md#distribution) | yes | `sync.json` (`identity_log_label`) | R4, R15 | **ready** |
| D9 new | `add_space_key`, op 11: the key it is for by fingerprint, the suite's hash, the space key; alone in its entry; one for each suite; in effect only where its listing is valid; a key its suite refuses is no key; listed for every suite the software implements; kept in a removal (D136, [D187](../decisions.md#d187-every-device-lists-a-space-key-for-every-suite-it-implements), D204) | [#space-keys](../spec/identity.md#space-keys) | yes (op 11 in `identity/src/entry.rs`) | `identity.json` ("The admin device's space key", "A space key") | R4, R12, R21 | **ready** |

**D6, the three points.** Answered on 2026-12-05, as below; D130 then
went further than point 1's question: every genesis names its base,
before the freeze and after.

1. **Draft data names the zero base.** *Answered: a fresh start
   ([D116](../decisions.md#d116-draft-data-is-a-fresh-start-at-the-freeze)).* The node writes a protocol record
   naming 32 zero bytes in every identity genesis (DEVIATIONS, Identity,
   "A base this software does not know"). At the freeze, base 1 software
   either reads the zero base as base 1, or as a base it does not know.
   The first keeps today's identities and misreads any that differ from
   base 1; the second is a fresh start, as at 0.1.13. Question 4.
2. **A device must reach the record before anything the suite decides.**
   *Answered: held unjudged, whatever the signature records hold (D118).*
   evolution.md said a device that meets an unknown base says "Update to
   check Ben's identity". But the signature record's types were fixed by
   the suite (A4), and the node read a signature as exactly 64 bytes. A
   genesis of a suite with longer signatures was refused as malformed
   before its field 5 was read. One sentence fixed it: a genesis whose
   body names a base the device does not know is held unjudged, whatever
   its signature records hold. (D132 then took "update" out of what
   software says.)
3. **crypto.md said "Each identity declares one suite in its genesis
   entry".** *Fixed: the base named in the genesis fixes the suite (D118).* It declares a base, and the base fixes the suite
   (identity.md, field 5). A wording fix.

### E. Recovery (R19 and R20)

Every row here waited on the recovery review
(an internal review of 2026-12-03, not published). The
author, 2026-12-05: guardians go in
([D119](../decisions.md#d119-guardians-are-in-base-1-what-a-recovery-keeps-is-owed)).
The formats are marked for base 1. What a recovery keeps and what it
rejects was settled by the person's review of each space
([D212](../decisions.md#d212-after-a-loss-the-person-reviews-each-space),
2026-12-14), and E7 was read against it on 2026-12-15. All are built and
pinned by [vectors/guardians.json](../vectors/guardians.json), which shows
a recovery by guardians end to end: real personas, two guardians'
`endorse` and `confirm`, the `recover` in effect and the guardian key
rebuilt from their shares (node rounds 1212d, 1215v and 1215w). Read
again on 2026-12-17 against D262 to D300.

| # | What | Where | Built | Serves | Status |
|---|---|---|---|---|---|
| E1 | `set_recovery` (op 5, fields 1–8), threshold, delay; at most 32 guardians (D179); with no data recovery, field 5 left out and field 6 out or empty (D171, D198); as many records as commitments (D137); commitments `keyed_hash(salt, "cardinal guardian" \|\| persona id)` | [identity.md](../spec/identity.md#hidden-guardians) | yes | R19, R20 | **ready** for base 1; pinned |
| E2 | `recover` (op 6, fields 1–5): the new root whole, 64 bytes, signed by it alone (D134, D149), fields 3 and 5 required (D137) | [#operations](../spec/identity.md#operations) | yes | R19 | **ready** for base 1; pinned |
| E3 | `endorse`, `confirm` (share in field 4), `object` (ops 7–9); `endorse` and `confirm` signed only by the root of the guardian's persona ([D186](../decisions.md#d186-guardians-sign-with-their-personas-root)) | [#guardian-decisions](../spec/identity.md#guardian-decisions) | yes | R19, R20 | **ready** (was suite): who signs is decided (D186) and built; the root signature itself is B7; pinned |
| E4 | Guardian record `{1: i, 2: salt, 3: share}`; Shamir over GF(2^8) with SLIP-0039's polynomial; share `{1: i, 2: bytes(32)}` (D171) | #hidden-guardians, [#data-recovery](../spec/identity.md#data-recovery) | yes (`shamir.rs`, `guardians.rs`) | R19 | **ready** for base 1; pinned |
| E5 | Guardian key from 32 random bytes, and recovery wraps to it | #data-recovery | yes | R19 | **ready** for base 1; pinned |
| E6 | Personas: the root and the recovery key pair both from 32 bytes of entropy ([D265](../decisions.md#d265-a-personas-entropy-makes-its-recovery-key-too)); its devices added as admins ([D266](../decisions.md#d266-a-personas-devices-are-admins)); account kinds 16 `persona` and 17 `guardians` | [#personas](../spec/identity.md#personas), [profiles.md](../spec/profiles.md#account) | yes | R17, R19 | **ready** for base 1; pinned |
| E7 | Relationship kinds 12–17: guardian persona, guardian request, held copy, held copy full, recovery proposal, carried entry; kind 17 also carries a guardian's alert to the person ([D298](../decisions.md#d298-readings-from-node-round-1217f), [D300](../decisions.md#d300-readings-from-node-round-1217g)), with the same fields | [profiles.md](../spec/profiles.md#guardians-and-recovery-normative) | yes, at the spec's numbers (`relationship.rs`) | R19 | **ready** for base 1; pinned (one node of each kind, empty names, [D264](../decisions.md#d264-only-folders-files-and-links-have-names)) |
| E8 | Invitation field 9 and contact field 13, recorded alike on both sides ([D263](../decisions.md#d263-both-sides-record-the-identity-being-recovered)); the setting `guardians: never confirm <id>` | [contact.md](../spec/contact.md#invitations), identity.md | yes | R19 | **ready** for base 1; pinned |

The restore by the sheet is built; the sheet's form is K5.

### F. Spaces

| # | What | Where | Built | Vectors | Serves | Status |
|---|---|---|---|---|---|---|
| F1 | Space entry fields 0–9 (9 reserved); signed by a space key of the space's suite ([D187](../decisions.md#d187-every-device-lists-a-space-key-for-every-suite-it-implements)); ops may be empty, as a join with nothing else to say (D162); space id; a genesis known by fields 1 and 2 both absent | [spaces.md](../spec/spaces.md#entries-and-sealed-entries) | yes | `space.json` (a genesis and a later entry, signed and sealed); `state.json` | R2, R3 | **ready** |
| F2 | Sealed entry: fields 0–4 (5 retired), nonce from `keyed_hash(entry key, plaintext)`, associated data, XChaCha20-Poly1305, 256 KiB rejected by any holder (D175), the checks, the sealed id; stored entries not padded ([D189](../decisions.md#d189-envelopes-are-padded-stored-entries-are-not)) | same | yes | `space.json` (sealed entries and ids) | R3, R21 | **ready**; the vector owed is there |
| F3 | Epochs: key, id, wraps in sealed field 4 under `"space key" \|\| epoch id`, wraps hash in field 8, `rotate` carrying the keys it supersedes; an epoch is a suggestion (D145); entry field 10, the keys its writer knew ([D354](../decisions.md#d354-a-key-change-says-which-keys-it-knew)), which entries from before it lack and the freeze may require | [#epochs](../spec/spaces.md#epochs) | yes | `space.json` (The epoch), `keys.json` (an epoch's wrap), `derive.json` | R4, R12 | **ready** (the seal is suite) |
| F4 | Roles 0–3, what each may write read from the entry alone, one owner or none | [#members-and-roles](../spec/spaces.md#members-and-roles) | yes | none | R12, R16 | **ready** |
| F5 | Control ops 1–9 and their fields, strict ([D197](../decisions.md#d197-space-ops-are-strict-too)): `start` 1–9, field 9 a fresh start ([D294](../decisions.md#d294-a-fresh-start-leaves-deleted-things-behind)), fields 3, 4, 6 and 8 all or none ([D168](../decisions.md#d168-twelve-wire-readings)); `keep` 1–4, field 3 reviewed (D212), field 4 the listed entries alone ([D338](../decisions.md#d338-a-group-outlives-the-phone-that-started-it), not built); `succeed` 1–5, field 4 the successor genesis's sealed id ([D174](../decisions.md#d174-a-succeed-names-its-genesiss-sealed-id)), field 5 the new owner of a space handed on ([D334](../decisions.md#d334-a-group-change-survives-the-device-that-made-it), not built) | [#control-operations](../spec/spaces.md#control-operations) | yes (`space/src/entry.rs` reads and writes `start` 9, `keep` 3, `succeed` 4; op 9 refused) | `space.json` for a genesis's `start` only | R12 | **ready**. `add_member` field 3 serves R17, "specified, not tried". No vector of a successor's `start`, a `succeed`, a `keep`, `rotate` or `leave` ([question 21](#9-questions-for-the-author)) |
| F6 | The space rules: authors, witnessing, `keep`, closed spaces, the successor that stands; an ambiguous author a non-member from its cut (D146); suite moves M1–M4 ([D190](../decisions.md#d190-a-space-moves-to-a-stronger-suite-by-its-genesis), D210); a space entry checked before it is stored, against a key listed valid or not ([D207](../decisions.md#d207-a-space-entry-is-checked-before-it-is-stored), D213 to D216) | [model/rules.md](../model/rules.md), [#authors](../spec/spaces.md#authors), [#succession](../spec/spaces.md#succession), [#moving-to-a-stronger-suite](../spec/spaces.md#moving-to-a-stronger-suite) | yes | model only | R4, R12 | **ready** |
| F7 | The state at the cut: `start` fields 4, 6 and 8, reach nodes left out; field 4's blob sealed under the successor's first epoch ([D140](../decisions.md#d140-a-canonical-states-blob-is-sealed-under-the-epoch-of-the-entry-that-names-it)); a fresh start's state without the nodes deleted there, nor anything beneath one (D294, D298) | [#the-successor](../spec/spaces.md#the-successor) | yes (`State::without_deleted`) | `state.json` (`in_a_successor`, `fresh_start_after_restore_canonical`) | R12 | **ready** |
| F8 | A space's base and suite, and moving to another: an owned space by a suite move (D190), a relationship by a new genesis ([D188](../decisions.md#d188-a-relationship-moves-to-a-stronger-suite-by-a-new-genesis)), an account never | [#control-operations](../spec/spaces.md#control-operations), [#following](../spec/spaces.md#following), [contact.md](../spec/contact.md#moving-a-relationship) | yes (node round 1214a: `group-move`, `contact-move`) | none | R21 | **ready** (was suite): answered below, and built |
| F9 new | Protocol record field 3, the space's suite by the hash of its document, in every space genesis; one without it is malformed; a suite the device does not read holds the space unjudged ([D136](../decisions.md#d136-a-space-names-its-suite-and-a-device-lists-its-space-keys)) | [#control-operations](../spec/spaces.md#control-operations), [evolution.md](../spec/evolution.md#a-space-suite-a-device-does-not-know) | yes | `space.json` (The genesis) | R21 | **ready** |

**F8.** A space moves to a new base only by succession
([D112](../decisions.md#d112-a-base-changes-by-succession-in-a-space-by-root-replacement-in-an-identity)).
Three things followed that the text did not say on 2026-12-05.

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

*Built since* (2026-12-12 to 2026-12-14): a space suite is named in each
genesis (F9), an owned space moves by a suite move (D190), and a
relationship by a new genesis that its contact records then name (D188,
D208, D209); the old relationship is kept as history, and its read
positions in the journal (H17). An account still never moves: a change of
base for it is a fresh start.

The plain answer before it, and the one the first suite 2 proposal took: a change of suite
is a fresh start, and evolution.md says so. A base change that keeps the
suite moves owned spaces by succession, and leaves relationships and
accounts where they are. Either way the cost is stated: **the first freeze
is, for every account, permanent.** (On 2026-12-05 this said "for every
relationship"; since D188 a relationship moves by a new genesis, so it is
the account that has no way to move.)

### G. State

| # | What | Where | Built | Vectors | Serves | Status |
|---|---|---|---|---|---|---|
| G1 | Node ids (16 bytes), the root, the reach node's id | [state.md](../spec/state.md#nodes) | yes | `state.json` | R2 | **ready** |
| G2 | Shared ops 32–36 and their fields, strict (D197); an index as a parent (D66); only a folder, a file and a link have a name, every other core kind and a document node the empty one ([D264](../decisions.md#d264-only-folders-files-and-links-have-names), D267) | [#operations](../spec/state.md#operations), [#a-node-made-in-the-same-entry](../spec/state.md#a-node-made-in-the-same-entry), [#nodes](../spec/state.md#nodes) | yes | `state.json`; `guardians.json` (nodes with the empty name) | R2 | **ready** |
| G3 | Op 37 `checkpoint`: field 1 the entry's parents or left out, fields 2 and 3 always ([D203](../decisions.md#d203-five-readings-from-the-third-node-round), D176); the state blob sealed under the checkpoint entry's epoch (D140) | [#checkpoints](../spec/state.md#checkpoints) | yes: written by a light device, checked by every holder, and a light holder starts from its person's (DEVIATIONS, State; `light.rs`) | `space.json` (A checkpoint, with its state blob) | R23 | **ready** (was owed): built first, as D120 asked |
| G4 | Merge rules: accepted for state, ops that do not count, registers and `beside`, moves, deletes, placeless kinds, restore, what the owner takes down ([D335](../decisions.md#d335-a-groups-owner-may-take-a-message-down), not built) | [#merge-rules](../spec/state.md#merge-rules) | yes | `state.json` (the restore cases) | R2, R3, R11 | **ready** |
| G5 | Canonical state, kind 13, node record fields 1–13 and their order (13 taken down, D335, not built); exact or refused, field 6 always written ([D155](../decisions.md#d155-a-canonical-state-is-exact-or-refused)) | [#canonical-state](../spec/state.md#canonical-state) | yes (succession and checkpoints read and write it) | `state.json`, `space.json` | R12, R23 | **ready** |
| G6 | A node of an unknown kind is in the state, kept and not shown; a Basic's nodes, of a kind named by hash, in a conversation ([D297](../decisions.md#d297-windows-read-and-write-a-basics-nodes-in-conversations)) | [#operations](../spec/state.md#operations) | yes (`basics.rs` writes them) | none | R3, R16 | **ready** |

### H. Profiles

| # | What | Where | Built | Vectors | Serves | Status |
|---|---|---|---|---|---|---|
| H1 | Profile numbers 1–4 and 6 (5 retired); field 15 author-owned, which the owner may take down (D335, not built); the placeless kinds | [profiles.md](../spec/profiles.md#shared-rules-normative) | yes | none | R11, R12 | **ready**; profile 6, the journal, is H17 |
| H2 | Account kinds 1–7, 10, 11, 13, 18, 21 and their fields, except those in H3 to H6 and H11 to H18; device, placement and approval nodes name keys by fingerprint | [#account](../spec/profiles.md#account) | yes; numbers checked against `account.rs` and `apps.rs` | `guardians.json` (persona, guardians, a recovery contact) | R1, R6, R11, R13, R16 | **ready** |
| H3 | Records of a person's "no" to naming hosts: account kind 2 field 5, kind 14, the reach node's `no record` (key 31084432587055983) | #account, [#reach](../spec/profiles.md#reach), [hosts.md](../spec/hosts.md#telling-others-where-to-reach-you) | yes | none | R7 | **ready**: kept (the author, 2026-12-05, [D122](../decisions.md#d122-the-records-of-a-no-to-naming-hosts-and-of-networks-are-in-base-1)) |
| H4 | Account kind 15, `network` | #account | yes | none | R7 (D76) | **ready**: kept (D122) |
| H5 | Account kinds 8 `storage label`, 9 `token`; kinds 12, 19 and 20 retired | #account, [#not-in-base-1](../spec/profiles.md#not-in-base-1) | no writer of 8 or 9 found; no constant for 8, 9, 12, 19 or 20 in `account.rs` | none | R15 | **out**: 8 and 9 retired, since storage for others needs no record of where things are ([D331](../decisions.md#d331-a-contact-can-store-for-another)), H19; the people seen, first kind 12 and then 12, 19 and 20 ([D164](../decisions.md#d164-the-people-seen-are-the-persons-in-the-account)), moved to the journal (H17) and those numbers are retired |
| H6 | Text that stored records hold as names: settings `read markers`, `ask routers`, `restore point <fingerprint>` ([D161](../decisions.md#d161-a-restore-point-is-an-account-setting-and-restore-goes-on-as-a-device)), `guardians: never confirm <id>` (E8); secret purposes `discovery`, `presence`; persona purposes `guardian`, `agent`; the category `People` | #account, [hosts.md](../spec/hosts.md#a-persons-own-host), [identity.md](../spec/identity.md#how-guardians-act) | yes | `guardians.json` (`guardians: never confirm`) | R7, R13, R19 | **ready**; the settings the node writes that no spec file names are H18 |
| H7 | Files kinds 1–3 and their fields; content inline under 1 KiB | [#files](../spec/profiles.md#files) | yes | `state.json` (files entries) | R2 | **ready** |
| H8 | Relationship kinds 1–8, 10, 18–21; which node is the conversation | [#relationship](../spec/profiles.md#relationship) | yes, numbers match `relationship.rs` | none | R6, R11, R14, R15 | **ready**; fields added since are H11 and H14 |
| H9 | Group kind 11; the conversation's fields 1–3; whose word counts (D101); a group made for a call | [#group](../spec/profiles.md#group) | yes (`group.rs`) | none | R10, R12 | **ready**; member field 4 is H15 |
| H10 | The reach node's fields 1 and 2; the host entry `{1: endpoints, 2: static key, 3: token}` | [#reach](../spec/profiles.md#reach) | yes | `mailbox.json` (`reach_node_set`) | R7 | **ready**; field 3 is H16 |
| H11 new | Names with whose claim they are: contact field 14, the public name; an introduction's field 3, the introducer's claim, and field 8, the self-given name heard ([D143](../decisions.md#d143-an-introduction-carries-claims-with-who-makes-them)); a name that travels at most 256 bytes, and over it in a space node the entry not accepted for state ([D181](../decisions.md#d181-a-name-that-travels-is-at-most-256-bytes), D198, D203) | #account, #relationship, [identity.md](../spec/identity.md#display-names) | yes (`PUBLIC_NAME` 14; introduction field 8) | none | R13, R14 | **ready** |
| H12 new | Account space node field 7, introduce unasked, kept across a rejoin ([D167](../decisions.md#d167-introducing-unasked-is-set-per-group), D300); field 6 no longer used, the read position being in the journal ([D237](../decisions.md#d237-the-journal-is-the-persons-read-position-a-read-marker-is-a-courtesy)) | #account | yes (`INTRODUCE_UNASKED` 7) | none | R14 | **ready**; "no longer used" is to read "retired" ([section 7](#7-candidates-to-cut-before-freezing)) |
| H13 new | Account invitation node field 11, the move it makes ([D208](../decisions.md#d208-a-move-invitation-says-it-is-a-move)), and field 12, the suite by hash ([D217](../decisions.md#d217-an-invitation-says-its-suite)), not answered where malformed or unknown ([D233](../decisions.md#d233-a-malformed-or-unknown-invitation-suite-is-not-answered)) | #account | yes (`MOVES` 11, `INVITATION_SUITE` 12) | none | R6, R21 | **ready** |
| H14 new | Relationship message field 4, an invitation record a move sends ([D218](../decisions.md#d218-a-move-invitation-travels-in-a-typed-field)); a read marker without field 1 in a moved relationship ([D224](../decisions.md#d224-a-read-marker-in-the-new-space-covers-the-old)); an introduction request without field 6 ([D244](../decisions.md#d244-a-person-may-ask-a-contact-to-reintroduce-them)) | #relationship | yes (`MESSAGE_INVITATION` 4) | none | R6, R11, R14 | **ready** |
| H15 new | Group member node field 4, asked to take on, counted only as the owner set it ([D293](../decisions.md#d293-an-owner-hands-a-group-on-to-a-member-who-agrees), D298) | #group | yes (`TAKE_ON` 4; `group-hand-on`, `group-take-on`) | none | R12 | **ready** |
| H16 new | Reach node field 3, locked out: the newest epoch the member holds and cannot open ([D144](../decisions.md#d144-a-member-locked-out-of-an-epoch-says-so-and-a-person-answers), D175) | #reach | yes (`LOCKED_OUT` 3) | none | R12 | **ready** |
| H17 new | The journal: profile 6, kinds 1 `person seen`, 2 `seen as`, 3 `seen in`, 4 `read position`, and account kind 21 naming it; who holds it, replacing it, two at once, after a recovery ([D235](../decisions.md#d235-what-the-devices-notice-moves-to-a-journal) to D238, D246, D248, D258) | [#journal](../spec/profiles.md#journal) | yes (`journal.rs`, `account.rs` `JOURNAL` 21) | none | R13 | **ready** |
| H18 new | Journal kind 5, *setting*, and the names the spec gives: `introductions: dismissed <id>`, `recovery steps` and its record; other names are software's own notes (`guardians: applied <id>`), frozen as names nobody else reads ([D301](../decisions.md#d301-three-settings-move-to-the-journal)) | [#journal-settings](../spec/profiles.md#journal-settings) | yes, node 587b2bd (round 1217h) | none | R14, R19 | **ready** |
| H19 new | How many copies: account settings `copies` and `copies away`, account space node field 8; storing for a contact: host offer field 1, `for`, and a storage grant under it ([D329](../decisions.md#d329-copies-are-a-target-and-what-you-view-is-yours-to-drop), [D331](../decisions.md#d331-a-contact-can-store-for-another)) | [blobs.md](../spec/blobs.md#how-many-copies), [hosts.md](../spec/hosts.md#storing-for-a-contact) | no | none | R5, R15, R19, R23 | **specified 2026-12-21**, to be built and run before the freeze |

After the freeze no core profile gains a small-integer kind or field: the
base never grows. What a later feature adds to a base space comes as a
kind named by hash, as mail's heading does
([basics/mail.md](../basics/mail.md)), or in a new base. So whatever the
account will need for R13 is either in base 1 or arrives that way; what
R15 needs is H19.

### I. Applications

| # | What | Where | Built | Vectors | Serves | Status |
|---|---|---|---|---|---|---|
| I1 | Application document, kind 14: fields, kind and field records, the nine types, the words' rules, malformed | [profiles.md](../spec/profiles.md#the-application-document) | yes, as stage 3's first step (`cardinal-calendar`; the calendar's document checked against basics/calendar.md in node round 1216e). The field type *space* (D236) waits for an application that needs it | none | R16 | **owed**: in base 1 once the calendar has run on it ([D123](../decisions.md#d123-the-application-document-waits-for-the-calendar)); vectors owed |
| I2 | Document node, kind 0, fields 1–2, the empty name ([D267](../decisions.md#d267-a-document-node-has-the-empty-name)) | [#document-nodes](../spec/profiles.md#document-nodes) | yes | none | R16 | **owed**, with I1 |

Applications' own documents, Basics among them (calendar, mail, and
since D297 [ways](../basics/ways.md) and [links](../basics/links.md)),
freeze themselves: each is named by its hash, and a change is a new
application. They are not on this list. What the base must hold for a
Basic's nodes in a conversation is G6 and the author-owned rule (H1).

### J. Blobs

| # | What | Where | Built | Vectors | Serves | Status |
|---|---|---|---|---|---|---|
| J1 | A chunk: ChaCha20-Poly1305 under its own key, nonce 0, no associated data; id = `BLAKE3(ciphertext)`; at most 256 KiB + 16 bytes, refused above (D159) | [blobs.md](../spec/blobs.md#encryption), [#fetching](../spec/blobs.md#fetching) | yes | `blob.json` | R18 | **ready** |
| J2 | Index, kind 5: levels, entries; a reader takes any tree that adds up within the bounds ([D160](../decisions.md#d160-a-blob-reader-takes-any-tree-that-adds-up)) | [#index](../spec/blobs.md#index) | yes | `blob.json` (`synthetic_tree`) | R18 | **ready**. The split at 3,000 is a writer's rule and is not frozen |
| J3 | Reference `{1: id, 2: key, 3: size, 4: levels}`, the top index at `levels - 1` (D176), at most 8 levels, known by its shape at any depth | [#references](../spec/blobs.md#references), [#retention](../spec/blobs.md#retention) | yes | `blob.json` | R11, R18 | **ready** |
| J4 | The empty blob | [#chunking](../spec/blobs.md#chunking) | yes | `blob.json` (`empty_blob_reference`) | R2 | **ready** |

Chunk boundaries, the gear table and the convergence secret decide only
deduplication, and are not frozen (the simplicity review's B1).

### K. Records kept beside spaces

| # | What | Where | Built | Vectors | Serves | Status |
|---|---|---|---|---|---|---|
| K1 | Endpoint `{1: carrier, 2: address, 3: port}`; carriers 1 and 2, or 8 bytes of a document's hash; endpoints kept as they came; addresses first, a host name never alone ([D142](../decisions.md#d142-addresses-first-dns-is-a-convenience), D163) | [hosts.md](../spec/hosts.md#grants), [evolution.md](../spec/evolution.md#carriers-are-named-by-hash) | yes | `invitation.json`, `grant.json` (endpoints inside) | R7 | **ready** |
| K2 | Grant, kind 9: fields 1–9 (4 retired), signed by a device key of the host named by fingerprint and checked against the host's log ([D205](../decisions.md#d205-three-readings-from-the-identity-suite-round)) | [hosts.md](../spec/hosts.md#grants) | yes (`hosting.rs` signs them) | `grant.json` | R7, R15 | **ready**: field 3 names roles (D128); the vector D127 owed is there |
| K3 | Invitation, kind 6 (5 and 6 retired), and its text form `cardinal:` with base32, read in upper case and with white space around it (D168) | [contact.md](../spec/contact.md#invitations) | yes | `invitation.json` (Ana's, and a recovery helper's with field 9) | R6, R19 | **ready**: an invitation is used once ([D125](../decisions.md#d125-an-invitation-is-used-once)); the vector D127 owed is there |
| K4 | Bundle, kind 12: a file of objects, sealed or not | [later.md](../later.md#bundles), formerly sync.md | no | none | none named | **out**: cut to later.md, kind 12 retired (D124) |
| K5 | The recovery sheet: the words, a host's address, its static key in Crockford base 32 with 3 bytes of its hash | [hosts.md](../spec/hosts.md#restore) | yes | `bip39.json` for the words only | R1, R19 | **out** (was ready): the sheet's host and its key form leave the specification ([D133](../decisions.md#d133-test-vectors-are-strict-json-for-test-programs-only), D176), and evolution.md lists it as not in the base; hosts.md keeps the form until [recovery-device.md](recovery-device.md) is decided. The words are D7, the restore point H6 |

### What the vectors pin

The base's vectors are in core [vectors/](../vectors/), with what each
file pins in [vectors/README.md](../vectors/README.md#what-the-files-pin):
the encoding, the primitives and derivations, the phrase, blobs, identity
entries with proofs and space keys, wraps, recovery wraps and key chains,
guardians end to end, a sealed space entry with its epoch's wraps and a
checkpoint, invitations, a grant, state with a fresh start's initial
state, and sync and the link. The node's `vectors/` hold the same files,
byte for byte. The spec's own [sync.md vectors](../spec/sync.md#vectors)
pin rateless reconciliation.

Every vector [D127](../decisions.md#d127-test-vectors-are-part-of-the-base)
owed is there but the application document's, which waits for the
calendar ([D123](../decisions.md#d123-the-application-document-waits-for-the-calendar));
the sheet's key form left the list with the sheet (D133). `pairing.json`
(D270's field 6) and `removal.json` (D287, D296) pin the wire, not the
base; `signatures.json` and `space-2.json` pin documents named by their own
hash.

Every stored format D303 names is pinned, in `identity-ops.json`,
`succession.json`, `account.json`, `journal.json` and `relationship.json`
(round 1217v, [D303](../decisions.md#d303-every-stored-format-has-a-test-vector)). What no vector pins: account kinds 8 and 9 and approval
field 7 (not in base 1), fields only ever written by a `set` of a shape
pinned already, and the application document (D123).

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

**2026-12-17**, beside the counts of 2026-12-05:

| Status | 2026-12-17 | 2026-12-05 |
|---|---|---|
| ready | 65 | 50 |
| owed | 3 | 3 |
| out | 3 | 2 |
| suite | 12 | 10 |
| **total** | **83** | **65** |

Ready: A1–A4, A6, B3, B11, C1–C4, D1, D2, D4–D9, E1–E8, F1–F9, G1–G6,
H1–H4, H6–H17, J1–J4, K1–K3. Owed: H18 (text), I1 and I2 (the calendar
runs). Out: H5, K4, K5. Suite: A5, B1, B2, B4–B10, B12, D3. Some rows have
a second status, which the row says (B11, C1, C4, D2, D4, D7, E3, F3).
Vectors owed are listed in
[D127](../decisions.md#d127-test-vectors-are-part-of-the-base), not counted
here.

What moved since 2026-12-05:

- **Added, 18 rows**: A6; B7 to B12; C4; D9; F9; H11 to H18. All ready
  but H18 (owed) and B7, B8, B9, B10, B12 (suite).
- **suite to ready**: A4, the signed object's frame, since the suite is
  decided and the frame reads any suite's records; E3, since D186 decided
  who signs a guardian's acts; F8, answered and built (D188, D190).
- **owed to ready**: G3, checkpoints, built (D120, D140).
- **ready to out**: K5, the sheet's key form, which left the
  specification (D133, D176).
- **"suite" itself changed meaning**: on 2026-12-05 it waited for the
  suite to be decided and written; now it waits for the cryptographer.

2026-12-05: ready A1–A3, B3, C1–C3, D1, D2, D4–D8, E1, E2, E4–E8, F1–F7,
G1, G2, G4–G6, H1–H4, H6–H10, J1–J4, K1–K3, K5; owed G3, I1, I2; out H5,
K4; suite A4, A5, B1, B2, B4, B5, B6, D3, E3, F8. Before the answers of
that day: ready 35, decide 22, suite 8.

## 4. What is not frozen, and how a change there is signalled

### What passes between running devices

| What | Where | Today's version signal |
|---|---|---|
| Link packets, the handshake, frames, streams, services, priorities; the device claim (D191); a removed device answered with its removal (D287, D296) | [link.md](../spec/link.md) | none; the handshake follows the suite; `reset` reasons (D158) |
| Sync messages; a guardian's alert pushed over it (D292) | [sync.md](../spec/sync.md#messages) | none: an op a device does not know is ignored (D158) |
| Blob service | [sync.md](../spec/sync.md#blob-transfer) | none |
| Mailbox, rendezvous, relay and storage ops | [hosts.md](../spec/hosts.md#service-messages) | error 3, unknown |
| Envelopes (kind 11, payload kind 7), padded to 3,072 or 4,096 bytes (D189) | [hosts.md](../spec/hosts.md#envelopes) | none; and they wait for days (below) |
| Contact service: hello, genesis, done, `device` (D201) | [contact.md](../spec/contact.md) | none |
| Pairing: CPace, its messages and strings, step 5's two packets (D169) and field 6, the removed key's fingerprint (D270), the `_cardinal-pair._udp` advertisement | [contact.md](../spec/contact.md#pairing) | none |
| Probes, tags, local discovery | [hosts.md](../spec/hosts.md#probe) | none |
| Ephemeral messages: ring, answer, end, join, ongoing, declined, key; call frames and routing words | [calls.md](../spec/calls.md) | calls 1, a version of its own (D129); formats named by hash |
| Recovery and change fingerprints shown to people | [identity.md](../spec/identity.md#how-guardians-act) | none |
| The local interface | [interface.md](../interface.md) | `api` number (5 since D273); numbers only added |
| The application interface | [apps.md](../spec/apps.md#the-application-interface) | `api`; add-only from `api` 1 |
| Basics' wire formats: voice, video, clipboard | [basics/](../basics/README.md) | named by their documents' hashes |
| An implementation's own store | [implementing.md](../implementing.md#the-store-says-which-format-it-is) | the store says which format it is |

**Checked 2026-12-17.** Pairing step 5's field 6 (D270) is sent and not
kept: the admin device carries the old device node, which is H2's. What a
removed device is sent (D287, D296) is entries of the log, already base.
A guardian's alert is the signed entries, carried by sync or, in a
relationship, as kind 17 nodes (E7). None of the three adds a row.

### What D113 showed

[crypto.md](../spec/crypto.md#what-is-deliberately-absent) says "No cipher
lists, no versions on the wire." That answers algorithm negotiation, and
the answer is right: the suite comes from the identity log and the space's
genesis, so nothing is negotiated.

It does not answer a change of a service's messages. D113 retired sync ops
1 and 5 and added 6 and 7. Its cost paragraph: 0.1.29 and 0.1.30 reconcile
nothing with each other; "The wire has no version that would let either
notice this"; every device of a person, and every contact's, needs the
update before they reconcile again. The node then had to guess: it notes
as "older software" a peer that sends op 1 or 5, or that resets with
reason 0 an exchange it opened (`crates/cardinald/src/exchange.rs`, as
read on 2026-12-05). It also found that pairing across the two does not
finish, nor an offer of a group (DEVIATIONS, "The simplified
specification").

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
reason and sync's answer for "not known" are now written (D158), and so
is the line on frame types (D168, 12); D132 replaced W2's "needs an
update" with "speaks something this app doesn't".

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
  would gain). A device that hears "not known" from a peer tells its
  person (as written on 2026-12-05: "Ben's laptop needs an update"; since
  D132: "Ben's laptop speaks something this app doesn't"), and uses the
  older service with that peer.
- **W3. Overlap is the software's choice.** Software that makes such a
  change keeps answering the old name for as long as it has peers that
  speak only it. How long is not a rule.

**Why this is not negotiation.** Nothing chooses an algorithm. The session
is already authenticated when a stream opens, so only the peer itself can
answer "not known"; nobody in the middle can force the older service.

**What W1 to W3 do not cover.**

- **The handshake and packets.** A changed handshake is a change of suite,
  which the peer's identity log says. A new packet type is already met
  with silence. A frame type a device does not know is acknowledged and
  ignored (D168).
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

**Decided, 2026-12-12** (D183 to D201): roots SLH-DSA-SHAKE-128s and
Ed25519 together, fixed for an identity's life; device and admin keys
ML-DSA-44, each naming its algorithm so that an identity moves key by key;
keys named by fingerprint; guardians sign with their persona's root; a
space names its own suite, and space suite 1 keeps Ed25519 with a space
key; a fresh start, with the base's strings saying `cardinal 2`. It is in
[crypto.md](../spec/crypto.md#the-identity-suite) and built in node
`fresh-start`; the cryptographer's review is owed
([section 6](#6-what-is-owed-before-the-base-closes), (c)). What follows is
the choice as it was put to the author on 2026-12-04, kept as the record.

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

## 6. What is owed before the base closes

Rewritten 2026-12-17. Each item says which rows it holds back. The table
of items owed from earlier, as it stood on 2026-12-05, is at the end.

### (a) To build or run

1. **Run the fresh-start line.** Every row that changed since node 0.1.30,
   and every row added, has run in the node's tests and the GTK port's
   drives only: node `fresh-start` is in no release (the newest tag,
   v0.1.31, is not in its history), so the author has not lived with it,
   as answer 13 asks. **Holds:** in effect the whole list, since the fresh
   start changed every format; by name A4–A6, B3, B11, C3, C4, D1, D2, D5,
   D6, D9, E1–E8, F1–F9, G2, G3, G5, G6, H1, H2, H5, H6, H11–H17, J1–J3,
   K1–K3. [Question 20](#9-questions-for-the-author).
2. **The calendar runs on the application document.** **Holds:** I1, I2
   (D123).
3. **Three stored settings** the node wrote in the account and nothing in
   spec/ named: moved to the journal and named there by D301 (question 19);
   owed to the node. **Holds:** H18.
   [Question 19](#9-questions-for-the-author).
4. **Small text.** Account space node field 6 says "no longer used", where
   encoding.md's word for a key used once and never again is "retired"
   (**holds:** H12, by wording only). Several lines of the node's
   `DEVIATIONS.md` read stale against its code (section 8); not a spec
   matter, but a second implementer reads that file.
5. **At the freeze itself.** The draft names become hashes: the base's,
   space suite 1's, and the two algorithm documents' (C4), which changes
   every fingerprint and id that holds one; every vector is computed
   again. **Holds:** nothing now; it is the freeze's own step. B11, B12,
   C4, D6 and F9 name what changes.
6. **Not on this list, and not holding it:** R22's text gaps for a second
   implementer (wire); the review's Q3 and Q6 (wire); space suite 2
   (a document of its own, [question 22](#9-questions-for-the-author)).
7. **A trial of [sub spaces](sub-spaces.md)**, asked for by the author,
   2026-12-22: a space with thousands of readers and one writer, held by
   unchanged base 1 software. It shows whether R24 needs anything of base 1.

### (b) Vectors owed (D127)

1. **The application document's.** **Holds:** I1, I2, with the calendar
   (D123).
2. Every other vector D127 listed is in [vectors/](../vectors/README.md):
   an identity entry with its proof (D1, D3), a sealed space entry (F2),
   wraps, key chains, recovery wraps and an epoch's wraps (D4, F3),
   guardian commitments and shares (E1, E4), an invitation (K3), a grant
   (K2); and D131's genesis of other key lengths (A6). The sheet's key
   form left with the sheet (K5).
3. **Not owed yet, and proposed**: vectors for the formats in "What the
   vectors pin" that none pins (D2, F5, H2, H11–H17, and the rest named
   there). **Holds:** nothing unless the author says so,
   [question 21](#9-questions-for-the-author).

No second implementation has checked any vector yet (vectors/README.md);
R22 asks for that, and it is not on this list.

### (c) The cryptographer's review of the identity suite

crypto.md: "Requires review by a cryptographer before any part is
frozen", and evolution.md: "the freeze waits for that review". What the
decisions left to the reviewer by name: whether the root's plain AND needs
a binding (D184); the weak-key arithmetic, and the phrase's root derivation
departing from FIPS 205's random bit generator (D195); the CPace "quantum
annoying" argument, cited from memory (D193, wire); the hybrid `seal`
composition and the handshake (crypto.md's own warning). Worth adding for
the reviewer: the node pins pre-1.0 releases of `ml-dsa` (0.1.2) and
`slh-dsa` (0.2.0). No cryptographer has been found yet.

**Holds:** every **suite** row, A5, B1, B2, B4–B10, B12, D3; and the
second status of C1, D2, D4, D7, E3 and F3, whose shapes are ready
and whose keys or seals are the suite's.

### (d) What may wait for an app or two, and for larger memberships

- **The application document waits for the calendar** (the author,
  2026-12-05, D123): I1, I2, as in (a) 2 and (b) 1. The field type
  *space* for an application's private side waits for the first
  application that needs it (D236): it would be a field type of I1.
- **Larger memberships** (D177): base 1 holds about 200 members a space.
  A person's own space read by up to about 10,000 friends (R24) comes as a
  new base or space suite that spaces reach by succession, so it holds no
  row of base 1: F5, F6 and F8 are the path it takes.
- **Storage for others** (R15): specified 2026-12-21, with four fields in
  base 1 (H19) and account kinds 8 and 9 retired (H5). How copies are kept,
  dropped, checked and served is not in the base.

### Items owed from earlier, as on 2026-12-05

| Item | Where it was owed | Still open? (2026-12-05) | 2026-12-17 |
|---|---|---|---|
| Ringing made normative, with the formats a caller offers given by name | [D65](../decisions.md#d65-two-lines-a-small-base-and-basics-that-are-endorsed-and-not-normative) cost; calls.md | **Open, being written** on core branch `ringing` | **Closed** by D129: [calls.md](../spec/calls.md), calls 1, wire |
| A way for an op to name a node made earlier in the same entry | D65 cost (mail's heading) | **Closed** by [D66](../decisions.md#d66-a-node-goes-under-one-made-earlier-in-its-entry-named-by-index) | closed |
| A cryptographer's review "before any part is frozen" | [crypto.md](../spec/crypto.md); [link.md](../spec/link.md) for the handshake | **Open** | **Open**: (c) |
| Core kinds 15–63 "reserved until the base is frozen" | encoding.md | **Closed** by D128 | closed |
| Whether the protocol record stays | D104 cost | **Closed** by D112 | closed; in every genesis since D130 |
| Whether policy field 1 stays | D102 | **Closed** by D111 | closed |
| Document nodes, "decided before the freeze" | [proposals/applications.md](applications.md) | **Closed** by D105; the format is I1 | closed |
| Run the table of what has run "again before freezing" | [applications.md](applications.md#freeze-what-has-run), answer 13 | **Open**: this list is a first pass at it | **Open**: (a) 1; that table's "one `set_protocol`" and extensions are still out of date |
| Review questions Q1–Q4, Q6, Q7 | an internal review, not published | Q1, Q2 closed by D122; Q7 by D125; Q3, Q4, Q6 open | Q4 **closed** in effect by the suite: D191's device claim rests on the handshake's ML-KEM steps, so ML-KEM stays. Q3 and Q6 wire, not checked again |
| The recovery review | requirements.md R19, R20 | **Closed** (D119, D212) | closed |
| Text gaps for a second implementer: who gets a session, "proofs are omitted", the busy code for `relay`, a pairing message larger than a datagram, reset reasons | wire-hosts.md (b) | **Open**, checked by search only | the busy code (D163, error 2), the pairing datagram (D169, D201) and reset reasons (D158) are written; the rest not checked again. Wire, owed for R22, not the freeze |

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

**2026-12-17.** Every row added names what it serves. Two candidates:

- **`guardians: applied <id>`** (H18). It records what the person's
  devices did (marked the guardians, gave them the account, rotated the
  key), not what the person decided, and each step is done again
  harmlessly. By D235's line, the account holds what the person decided;
  this could be each device's own note instead. It serves R19 only as a
  shortcut. [Question 19](#9-questions-for-the-author).
- **Fields and kinds marked "no longer used" or "not used"** rather than
  retired: account space node field 6 (H12), relationship kind 9.
  Nothing to cut, but the word that promises "never used again" is
  "retired" ([encoding.md](../spec/encoding.md#unknown-fields)).

## 8. What could not be verified

**2026-12-17.**

- Whether the fresh-start line has run in answer 13's sense: no release
  carries it, and only the node's tests and the GTK port's drives were
  seen (section 6, (a) 1).
- Whether the calendar and the application documents have run, the author
  living with them (I1, I2).
- The identity suite's cryptographic claims (B and D3): the AND, weak
  keys, the phrase derivation, hedging. Sizes are quoted from the spec,
  not recomputed.
- Statuses were read from the spec, decisions.md and the node's constants
  and readers; no node test was run in this recount, and no client was
  read.
- Lines of the node's `DEVIATIONS.md` that read stale against its code:
  "nothing writes a fresh start or hands a group on by a request" (lines
  26–30) and "Fresh starts. Nothing writes a successor marked a fresh
  start" (1974), against commit a1ddc2d (`group-start-fresh`,
  `group-hand-on`); "Not built: alerts" (917), against D292 and
  `guardians.rs` `alert_objects`; "Not built: a guardian's log on an
  unknown base" (792), against D271 and `confirm_held` in the node's
  rules. Checked by search, not by running.
- That nothing in the node writes account kinds 8, 9, 12, 19 or 20: a
  search found no constant or writer, which is not proof.
- Whether the review's Q3 and Q6 were answered outside the repository.
- The R22 text gaps in section 6, checked by search, not read through.

**2026-12-05**, as written then:

- Whether the calendar and the application documents have run in answer
  13's sense, the author living with them (I1, I2).
- The suite 2 proposal's cryptographic claims: the weak ML-DSA keys,
  X-Wing's text, the call keys. And its sizes, costs and phone estimates,
  which are quoted, not recomputed.
- That nothing in the node writes account kinds 8 and 9: a search found no
  writer, which is not proof.
- Whether grants to another identity are built in full: the code signs
  them for hosting a contact, while one DEVIATIONS line says there are
  none. (2026-12-17: that line is gone.)
- Whether the review's Q1 to Q7 were answered outside the repository.
- The R22 text gaps in section 6, checked by search, not read through.
- Only node 0.1.30 was read; no client, and no running device.

## 9. Questions for the author

Ranked by how much else waits on them. Each has a recommendation; each is
the author's call. Questions 1 to 18 were answered on 2026-12-05; 19 to 22
were added on 2026-12-17 and are not answered.

1. **Root keys: freeze on suite 1 now, or make suite 2 the base's suite
   first?** Recommendation: suite 2 first, as a fresh start while only the
   family uses Cardinal, frozen once it has run and the cryptographer has
   read it. A suite 1 freeze makes every identity and relationship a later
   fresh start, when others depend on it.

   **Answered:** option C, with a suite for each space (pq-signatures.md,
   second version). Its normative text waits for the outside review;
   evolution.md says the identity suite is not settled and the freeze waits
   for it ([D117](../decisions.md#d117-identities-are-post-quantum-from-birth-and-each-space-names-its-suite)).
   Then ruled point by point on 2026-12-12 (D183 to D201) and written in.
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
   Settled by D212.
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
19. **Three settings the reference node keeps in your account are written
    nowhere in the specification. Write them in, or keep some out of the
    account?** Your *account* is the private space only your own devices
    hold, where they keep what you decided: your contacts, devices and
    settings. A *setting* there is a small record of a name and a value,
    which every one of your devices reads. The three are:
    `introductions: dismissed <id>`, which keeps an introduction request
    you closed from being offered again on your other devices (D300);
    `recovery steps`, where you are in the steps after a recovery and
    which of your devices you said you still have (D296); and
    `guardians: applied <id>`, the node's note that after you changed your
    guardians it marked them, gave them your account and changed your
    key. Another maker's software on one of your devices would not know
    them, and would offer the closed request again, or lose your place in
    the recovery steps (row H18). Recommendation: write the first two into
    profiles.md's account section, with the value of `recovery steps` as
    the node writes it. Keep `guardians: applied` out of the account, as
    each device's own note, since doing those steps again is harmless and
    the account is for what you decided (D235); if you would rather keep
    it, write it in too.

    **Answered:** all three move to the journal, as journal settings
    (kind 5); the first two are named in profiles.md, the third is the
    node's own note ([D301](../decisions.md#d301-three-settings-move-to-the-journal)).
20. **Must base 1 wait until the household has lived with the new line?**
    *Base 1* is the first frozen version of what Cardinal signs and
    stores. The *fresh-start line* is the node built since 2026-12-05 to
    the new identity suite, journal, space suites and the rest; it is
    version 0.2.0 in its source, and in no release yet. Answer 13 says
    base 1 holds what has run, the author living with it included. Every
    row this list calls ready has run only in the node's tests and the GTK
    port's drives. Recommendation: yes. Release the fresh-start line
    beside 0.1.19, as D183 planned, live on it, and count a row ready for
    the freeze only after that; until then this list's "ready" means
    built and tested.

    **Answered:** yes: base 1 waits until the household has lived on a
    released version of the new line; until then "ready" means built and
    tested ([D302](../decisions.md#d302-base-1-waits-until-the-new-line-has-been-lived-on)).
21. **Should every stored format have a test vector before the freeze, not
    only those D127 listed?** A *test vector* is a fixed input and the
    exact bytes the specification says it gives, so that another maker's
    software can check itself byte for byte. Every vector D127 asked for
    exists but the application document's. Many stored formats have none:
    some identity ops (`remove_key`, `wrap`, `set_protocol`, a root
    replacement), the space ops of a succession (`start` with its fields
    3, 4, 6, 8 and 9, `succeed`, `keep`), most account nodes, the
    journal's four kinds, most relationship nodes, a group's member node,
    and reach node fields 2 and 3 ("What the vectors pin", above).
    Recommendation: yes for every op and every node kind another
    implementation must write byte for byte, computed by the reference
    service as the others were; not for merge cases the model and the
    existing state vectors already cover.

    **Answered:** yes ([D303](../decisions.md#d303-every-stored-format-has-a-test-vector)).
22. **Is space suite 2 published with base 1, or left as a draft?** A
    *space suite* is a short document, named by its hash, that says how a
    space's entries are signed; each space names one in its first entry.
    Space suite 1 signs with Ed25519, which a large enough quantum
    computer could forge, and is published with base 1. Space suite 2 is
    fully post-quantum; it is built in the node and pinned by
    `space-2.json`, but it is a draft, not normative until its own outside
    review (D130). Spaces made under base 1 in suite 1 can move later by
    succession, and relationships by a new genesis (D188, D190), so base 1
    does not wait for it. Recommendation: do not hold base 1 for it; give
    it to the same cryptographer with the identity suite, and publish it
    beside base 1 if the review is done by then, so that people can choose
    it from the start.

    **Answered:** do not hold base 1 for it; the same cryptographer reads
    it ([D304](../decisions.md#d304-base-1-does-not-wait-for-space-suite-2)).

