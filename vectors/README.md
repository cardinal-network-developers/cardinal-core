# Test vectors

Status: draft. The vectors [D127](../decisions.md#d127-test-vectors-are-part-of-the-base)
owes, in the strict JSON form of
[D133](../decisions.md#d133-test-vectors-are-strict-json-for-test-programs-only).
They were computed by the reference service on its branch `fresh-start`,
whose tests check that each file is exactly what it computes, and read
each value back with its own readers. A second implementation, written
from the specification alone, has checked most of the files, and asked for
those [at the end of the table](#what-the-second-implementation-asked-for).

**Regenerated for the identity suite.** The files were computed again by
the reference service's round 1212d (node commit f4fb804), with the
identity suite ([crypto.md](../spec/crypto.md#the-identity-suite)) and the
`cardinal 2` strings
([D194](../decisions.md#d194-a-fresh-start-and-the-base-strings-say-cardinal-2)):
hybrid roots and ML-DSA-44 device keys, keys named by fingerprint, the
`cardinal 2` contexts, a listed space key signing space entries, and the
link's device claim. ed25519 now pins space suite 1, a root's Ed25519 half
and call keys. **signatures** pins ML-DSA-44, roots (SLH-DSA and Ed25519),
fingerprints and algorithm ids, weak keys and the context strings, and
**space-2** pins space suite 2: a space key, a signed space entry, a call
key statement and a signed frame. Both came from node round 1214a
([proposals/pq-signatures.md](../proposals/pq-signatures.md#17-test-vectors-needed-r22)).

## JSON is a container for test programs, and nothing else

Vectors are read by test programs only, never by a running device. JSON is
what carries them to a test program, as vectors are commonly shipped. It
is not a format of Cardinal's: nothing a device stores, signs, sends, or
exchanges with a window ([interface.md](../interface.md)) uses JSON. Those
are written in the base's [encoding](../spec/encoding.md) and the wire's
formats.

**What is checked is always the hex of the base encoding.** The JSON
around a value only carries it. A test program compares bytes: what it
computes, encoded canonically, against the hex in the file, and what its
own readers make of that hex.

## The strict form

- Each file is one JSON object, in UTF-8.
- **Every byte value is a lowercase hex string**: two digits per byte, and
  nothing else, no prefix, separator or space. An encoding, an id, a key, a
  signature, a nonce, a message signed: each is such a string. Empty bytes
  are `""`.
- **No floats.** Every number is an integer, written with no fraction and
  no exponent.
- **An integer above 2^53 is a string** of its decimal digits, since a JSON
  number past that is not read alike by every parser.
- **The text rendering is a string field, for people.** Where a value is
  also given in its [text rendering](../spec/encoding.md#text-rendering),
  that is a string beside its hex, to read. A test may check that it
  agrees with the hex, but never builds a value from it.
- A file that breaks any of these is malformed, and a test program fails on
  it rather than reading round it.

Prose stays here, in this file. A vector file holds values, and the names
that say which is which:

- a file is `{"description", "sections"}`; a section is `{"heading",
  "values"}`; a value is an object with a `name` and a `what` saying what
  it is;
- `hex` holds bytes; `text` the text rendering of those bytes; `label` the
  label an input was drawn from (below); `string` a value that is text
  itself, such as the 24 words;
- a value with `"valid": false` is bytes that MUST be refused, for the
  reason its `what` or `note` gives; a signature or proof of possession
  that MUST fail, or a stored entry that must not be valid
  ([below](#what-must-be-refused));
- in the files brought from the reference service, a key ending in `_text`
  holds the text rendering of the value of the same key without it.

## What the files pin

| Topic | What it pins |
|---|---|
| identity | a genesis entry and an entry adding a device, each with its proof of possession; an entry setting a new encryption key; an entry listing a space key; `add_key` entries refused, their proofs made at another power, for another link key or for another identity |
| keys | wraps, recovery wraps, a key chain, and an epoch's wrap: every sealed record above, broken down |
| guardians | a guardian key and its shares; three guardians' personas, each from its entropy, with its genesis; commitments keyed on their ids, guardian records sealed and not, and the `set_recovery` that carries them; the key rebuilt from two shares; a `recover` under that policy, its recovery fingerprint and the policy's change fingerprint; the `endorse` and `confirm` of two guardians (the sealed share in field 4); the `recover` in effect over Ana's log and theirs, with the root and policy that result and the entries of her log still valid, and the guardian key rebuilt from the shares their confirmations carry; an `object`; the account nodes `persona`, `guardians`, a recovery contact (field 13) and the setting `guardians: never confirm <id>`; and one node of each relationship kind 12 to 17, every one of these nodes with the empty name ([D264](../decisions.md#d264-only-folders-files-and-links-have-names)) |
| identity-ops | on Ana's log after identity's entries, each alone in an entry: a `wrap` (op 4) for a tablet added with none, a `remove_key` (op 2) of it, a `set_protocol` (op 10) naming the zero base, and a root replacement ([identity.md](../spec/identity.md#roots)): `add_key` of a new root from a new phrase, with its 7920-byte proof and recovery public key, and `remove_key` of the old ([D303](../decisions.md#d303-every-stored-format-has-a-test-vector)) |
| succession | a group from its genesis to its succession, every entry signed and sealed: a member's `leave` (op 4), a `rotate` (op 5) carrying the key of the epoch it supersedes, a `keep` (op 7) marked reviewed, the successor's genesis by a fresh start, whose `start` has fields 3, 4, 6, 8 and 9, with the state at the cut and its blob, and the `succeed` (op 8) naming it, whom it leaves out and its sealed id (D303) |
| account | a node of every account kind of base 1 that guardians does not pin, as written: a contact with fields 10 and 12 and a `set` of field 14; space nodes with a placement under one by index (field 5, days), fields 3, 4, 5 and 7, and "not this host here" under one; a host, a device with fields 3 to 6, a secret, a setting, an invitation with fields 3, 10 and 12, another with field 11, cancelled, and a use of one; `self`, `network`, `journal`, and `approval` for one space and for an application, all of it and only what was chosen (D303, D366) |
| journal | each of the journal's five kinds ([profiles.md](../spec/profiles.md#journal)): a person seen with `seen as` and `seen in` under it by index, and a `set` of last seen and a `seen as` under it by id a day on; a read position, and one with no field 2; the settings `recovery steps` and `introductions: dismissed <id>` (D303) |
| relationship | a node of each relationship kind but 9 and 12 to 17 ([profiles.md](../spec/profiles.md#relationship)): messages with an attachment, a reply and an invitation, a reaction, read markers with and without field 1, the shared folder's folder, file (inline, under a folder by index) and link, an introduction and a request for one, an offer, a host offer with a serving device, its acceptance and end; `set`s of reach node fields 2 and 3 ([profiles.md](../spec/profiles.md#reach)); and a group's conversation (fields 1 and 3, and `set`s of 2 and 3) and member nodes (fields 3 and 4) (D303) |
| space | a space's genesis and a later entry, each signed and sealed, with the epoch's wraps; a checkpoint on that entry, with its state blob; sealed entries refused, their nonce or wraps not what the entry says |
| invitation | five invitations, as records and in their text form: an ordinary one, a recovery helper's, a contact's help, and the first and last of these through a host |
| grant | a host's grant |
| signatures | ML-DSA-44 and root keys from their seeds, hedged signatures under each context, signatures refused (a root's with one half good or under another context, ML-DSA-44 with a malformed hint or `z` out of range), fingerprints and algorithm ids, and weak keys refused |
| space-2 | [space suite 2](../suites/space-2.md): a space key, a signed space entry, a call key statement and a signed frame |
| pairing | pairing step 5 ([contact.md](../spec/contact.md#pairing)): each side's information message and the message with the ML-KEM half of its link key, under the pairing key of cpace's "pairing shape" case; the shower pairs again and names its removed key in field 6 ([D270](../decisions.md#d270-a-device-pairing-again-names-its-removed-key)) |
| removal | what a removed device is sent ([link.md](../spec/link.md#identity-binding), [D287](../decisions.md#d287-a-removed-device-is-answered-with-its-removal), [D296](../decisions.md#d296-readings-from-node-round-1217e)): over guardians' recovery, the ids of the entries Ana's phone is sent, in order, and of the removal |
| aead, bip39, blob, cpace, derive, ed25519, encoding, hybrid, link, mailbox, seal, state, sync | what the reference service pinned before: the encoding, the primitives, derivations, blobs, the link, envelopes, state and sync; state also pins a fresh start's initial state ([D294](../decisions.md#d294-a-fresh-start-leaves-deleted-things-behind)) |

| judged | entries of an identity and of a space that are refused, held and invalid, or valid, each for one reason; bases and algorithms nobody knows, named by a key that may and by one that may not; a person who names themselves as guardian; and what an `add_space_key` lists ([D359](../decisions.md#d359-readings-from-the-second-implementation)) |
| state-accepted, state-deletes, state-placeless, state-whose, state-two-deletes | histories of the state tree and the state after each ([below](#what-the-second-implementation-asked-for)) |

Each topic is one file of that name. The application document's vectors
wait for the calendar
([D123](../decisions.md#d123-the-application-document-waits-for-the-calendar)).
identity and space each also hold a genesis whose keys are of a length
this base does not use, with its id
([D131](../decisions.md#d131-what-every-base-keeps)). Every space genesis
names [space suite 1](../suites/space-1.md) by its draft name in protocol
record field 3, and identity holds an `add_space_key` in an entry of its
own ([D136](../decisions.md#d136-a-space-names-its-suite-and-a-device-lists-its-space-keys)).
space-2 is draft, as space suite 2 is, until the suite's outside review.

guardians shows a recovery by guardians end to end. Each guardian is a
real persona, made from its entropy as a phrase's root is, and the
policy's commitments are keyed on the ids of their geneses. Two guardians,
the threshold, endorse and confirm the `recover`; evaluated over Ana's log
and their two logs, the `recover` is in effect, and the file gives the
root and policy that result; and the new device, opening the shares their
confirmations carry with its link key, rebuilds the published `g`. The
file also gives the entries of Ana's log that are still valid after the
recovery, in log order: those of the `recover`'s causal past that are
no guardian decision, since a decision is only ever in effect or not,
never valid; the entry concurrent with the `recover` is not valid. The values of guardians were computed again for this by
the reference service's round 1215w; no other file changed.

**Names.** Only a folder, a file and a link have a name
([D264](../decisions.md#d264-only-folders-files-and-links-have-names)).
The reference service's round 1216b computed the account and
relationship nodes of guardians again with the empty name, where they had
carried labels of the reference's own, and added the valid entries above;
no other value of guardians, and no other file, changed: no other file
holds a node of a kind that has no name.

**Round 1217f.** The reference service's round 1217f added pairing
(D270: field 6 of pairing step 5) and removal (D296: the log as far as
the removal, and of the guardians' logs only the confirmations it rests
on), and one value to state: `fresh_start_after_restore_canonical` in
`a_restore`, the state after e5 without c, the node deleted there, which
a successor marked a fresh start cut at e5 starts from (D294). No other
value of state, and no other file, changed. The step-5 nonce is fixed
here, where a device draws it at random; a reader opens any nonce.

**Round 1217v.** The reference service's round 1217v added
identity-ops, succession, account, journal and relationship, the stored
formats [D303](../decisions.md#d303-every-stored-format-has-a-test-vector)
owes; no other file changed. Their inputs are drawn from labels as below;
each space in them is made as space's files space is, its epoch key
`fixed(label || " epoch key")` and each wrap sealed as `label || " wrap "
|| who`; Ben, the other person in them, is made from `fixed("ben
entropy")` as a guardian's persona is, his device's space key listed in
the entry after his genesis. Each node is the `create` or `set` the
service writes, read back by writing it again into a copy of its space,
where its entry has the id given, and reading that with the service's
readers.

### What the second implementation asked for

It listed the requirements that no file covered, where a mistake would not be
noticed. Each of these files begins with how it is read, and a history
in which two concurrent entries could decide something is there twice, once
with each of them first in log order.

- **state-accepted**: which entries are accepted for state: a field that names
  a node, a flag written as 0, a field nobody defined, and names of 256 and
  257 bytes; then a message taken down, and arrivals.
- **state-deletes**: a delete and a restore beside each other, a second delete
  of what concurrent work kept from the first, two restores beside each other,
  and what a restore brings back in a successor
  ([D355](../decisions.md#d355-a-delete-of-what-was-deleted-does-nothing)).
- **state-placeless**: a conversation put in a folder
  ([D356](../decisions.md#d356-a-conversation-is-always-at-the-root)).
- **state-whose**: a `set` of field 15, before a succession and after
  ([D357](../decisions.md#d357-whose-a-node-is-is-settled-when-it-is-made)).
- **state-two-deletes**: deletes beside each other, whose flag a node has that
  two of them took, and where it was moved since; which deletes are one; and
  deletes beside an answer, a read marker and a reaction
  ([D358](../decisions.md#d358-two-deletes-are-one-wish)).

The last four each pin one decision, and go with it if it is dropped.

## What must be refused

A reader that takes what it should refuse still passes every vector of what is
right. So these files also hold what is wrong, each `"valid": false`, or
for encoding in its list `invalid` ([D350](../decisions.md#d350-four-repairs-from-the-encryption-review)):

| File | Refused |
|---|---|
| ed25519 | ZIP-215's published cases, and those made here, under a key of small order |
| encoding | malformed encodings |
| hybrid | an encapsulation key with a coefficient out of range |
| seal | a sealed record with a bit changed in each part, and one opened under another context |
| cpace | a peer's share that is the identity, or no encoding |
| link | an initiation with no ML-KEM ciphertext and no secret |
| signatures | a root signature with one half good, and under another context; ML-DSA-44 with a malformed hint, and with `z` out of range, whose challenge fails too |
| identity | `add_key` with a proof at another power, for another link key, or for another identity: stored, as any invalid entry is, and not valid |
| space | a sealed entry under another nonce, with another wrap, or with a wrap added |
| judged | an entry with no list of ops, or an op that is no record; a later identity entry with a protocol record; a genesis with no policy, two, or one that names a policy or a controller, or with two roots; a `keep` with a flag as 0 |
| state-placeless | a canonical state with a conversation in a folder |

In all but `z`'s case, everything but what is named is good, so that
nothing else refuses it. An X25519 result of all zeros is not among them,
since [refusing it is not required](../spec/crypto.md#sealing).

The reference service's round 1222 added the refused cases of hybrid, seal,
cpace, link, signatures, identity and space, the purpose `restore` to
derive, and the `restore_binding` after the rekey to link; no other value
changed.

## Which files are the base's

The base's vectors, under its hash
([evolution.md](../spec/evolution.md#what-the-base-holds)), are account,
aead, bip39, blob, derive, ed25519, encoding, grant, guardians, hybrid,
identity, identity-ops, invitation, journal, judged, keys, relationship, seal,
space, state, the five files whose names begin with state-, and succession. link, mailbox, sync,
cpace, pairing and removal pin the wire, which is not in the base. signatures and space-2 pin
documents named by their own hash
([algorithms/](../algorithms/), [suites/](../suites/)). The files brought from the
reference service keep the layout they came with
([D176](../decisions.md#d176-eight-base-and-blob-details)).

## How the inputs are made

Every input is drawn from a label:

```
fixed(label) = the first n bytes of BLAKE3's extended output of
               "cardinal test vector " || label
```

`n` is 32 unless a vector says otherwise. Each file names the label of
each input. A key pair "from the seed `s`" is, for Ed25519, the RFC 8032
private key `s`; for a hybrid key, the pair
[generated from the seed](../spec/crypto.md#hybrid-public-keys) `s`. The
identity's root and recovery keys come from its phrase
([identity.md](../spec/identity.md#recovery-phrase)), whose entropy is
`fixed("identity phrase")`.

A seal draws two random values: the ephemeral X25519 private key and the
randomness `m` of `ML-KEM.Encaps` (FIPS 203, `ML-KEM.Encaps_internal`).
Here they are `fixed(label || " ephemeral")` and `fixed(label || " m")`,
the label being the seal's name in its file. An Ed25519 signature is
deterministic, so a signature here is what any implementation makes from
the same key.

A hybrid public key is its record `{1: x25519, 2: ML-KEM-768
encapsulation key}`, given as the hex of its encoding.
