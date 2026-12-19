# Notes from the fresh start

**Draft, 2026-12-05. Not normative.** Written for the author while building
the parts of D114 to D128 that the outside review of the suite cannot
change (node branch `fresh-start`, core branch `fresh-start`). Each
question is one the specification leaves open, or where the brief and the
text differ. The node took the simplest strict reading, which each
question says; nothing here changes the specification.

## Questions

1. **A draft genesis that leaves the protocol record out** (D116). Software
   made to a draft "names the zero base in every genesis it writes, and
   never leaves the protocol record out"
   ([evolution.md](../spec/evolution.md#the-base-is-frozen)). That is a
   rule for writers. For readers,
   [#declaring-what-you-speak](../spec/evolution.md#declaring-what-you-speak)
   says only that a genesis of a frozen base with no record speaks the base
   the specification defines. Does draft software take a genesis with no
   record as the zero base, or refuse it? *The node takes it as the zero
   base, as it did, and writes the record in every genesis, a space's too
   (up to 0.1.31 a space genesis left it out).*

   **Answered by the author, 2026-12-05.** No genesis is implicit. The
   base suite is made the way any suite is, a document named by its hash,
   and every genesis names its suite, frozen base included, so that the
   way a suite is named is used from the first day. A genesis with no
   protocol record is therefore malformed, in a draft and after the
   freeze. The base suite's primitives are known, so its document never
   changes; only a change to how the record itself is defined would. "We
   need to know extensions work." The author also asks for a fully
   post-quantum space suite to be defined beside it (space suite 2 of
   [pq-signatures.md](pq-signatures.md), so far a sketch), chosen per
   group under advanced options; clients show a space as "locked" or
   "quantum locked". Which suite earns which mark, and which a client
   offers by default, is the implementation's to judge, since what a
   suite is worth may change over time. Owed: the text in evolution.md
   (#declaring-what-you-speak, #the-base-is-frozen) and D116, which let a
   frozen base's genesis leave the record out; the node, which reads a
   missing record as the zero base.

2. **The id of a genesis held unjudged** (D118). A genesis of a base this
   software does not know is held whatever its signature records hold. To
   keep it, and to match it to the identity id a contact or an invitation
   names, the device needs its id; but how an id is computed is the
   base's. *The node computes it by this base's rule,
   `BLAKE3({1: body, 2: keys})`, over the keys' bytes whatever their
   length.* Should the base say that the id rule outlives a change of
   suite, or that a held genesis is found by its label alone?

   **Answered by the author, 2026-12-05.** The id rule is the base's and
   outlives every suite: an identity id and a space id are the id of the
   genesis, `BLAKE3({1: body, 2: keys})` over the keys' bytes whatever
   their length, for any suite. "Lock it either way": the hash is not
   expected to change, and a change to it would be a new base, not a
   suite. Owed: a sentence in identity.md and spaces.md, and a vector of a
   genesis with keys of another length.

   **What a space suite holds, the author, 2026-12-05.** Only what its
   signatures need: the algorithm and parameters, key and signature
   lengths, how a key is named, the signed text and context, what a
   verifier accepts, `add_space_key`, how call frames are signed, and the
   suites it replaces. Sealing (the member's identity encryption key), the
   AEADs, BLAKE3, ids and `derive()` stay in the base: "keep anything in
   base whose change would be cosmetic." The point of a swap is that a
   circle of trust can use convenient Ed25519 keys for as long as makes
   sense for it, and move to post-quantum when it does, which leaves 15 to
   20 years to find better post-quantum signatures, shorter or faster to
   verify. A suite's signatures must fit the base's padding (2,560 bytes).

3. **Seal contexts and texts into `derive()`** (D126). The brief for this
   work said texts into `derive()` and seal contexts are "prefixed
   `"cardinal 1 "`". [crypto.md](../spec/crypto.md#derivations) says a
   text that goes into `derive()` names the suite through the prefix
   `"cardinal 1 "`, "and so does a seal's context, since `seal` derives its
   key so"; the freeze list's C3 says seal contexts need nothing. *The node
   follows crypto.md: `derive()` already prefixed every purpose, and the
   seal contexts (`"identity key"`, `"key chain"`, `"recovery wrap"`,
   `"recovery share"`, `"space key"`) are unchanged.* Confirm that reading.

   **Answered by the author, 2026-12-05.** Confirmed: one prefix in
   `derive()` names the suite for every derivation and every seal; only a
   text signed directly carries the suite's name itself.

4. **What of an identity held unjudged is read** (D118). D118 says every
   other entry of a held *space* waits with its genesis; for an identity,
   [evolution.md](../spec/evolution.md#a-base-a-device-does-not-know) says
   the device "holds its log unjudged". *The node reads, of a held genesis,
   its kind (2), that field 1 is absent, and its protocol record; of a
   later entry of the same log, its kind, field 1 and field 2, whatever
   its signature records hold. It keeps them, and evaluates nothing.* Kind
   numbers and field 1 are the base's too. Is that the reading meant, and
   should identity.md say it?

   **Answered by the author, 2026-12-05.** Yes, and lock it: the frame of
   an identity log is the base's and outlives every suite and base, as the
   id rule does. Every base keeps kind 2, field 1 (`identity`), field 2
   (`parents`) and the genesis's field 5 (`protocol`). A device holding a
   log of a base it does not know reads those, keeps the entries, and
   judges none. identity.md is to say so.

   Raised with it: the device cannot tell a later base from a separate
   branch someone else made, so "Update to check Ben's identity"
   ([evolution.md](../spec/evolution.md#a-base-a-device-does-not-know))
   and W2's "Ben's laptop needs an update" promise a forward path the
   specification does not have.

   **Agreed, 2026-12-05.** Software says what it knows, not what to do:
   "This app can't check Ben's identity: it uses a format this app
   doesn't read"; for W2, "Ben's laptop speaks something this app
   doesn't". No "update", "newer" or "older". A base is named only by its
   hash, never by a name it gives itself, and software may show a short
   form of the hash so two people can compare. Where to find software
   that reads a base stays out of band: no base document carries a link.
   evolution.md is to say openly that there is no official forward path:
   bases are named by hash so that branches never collide, and which
   bases software reads is its maker's choice.

5. **A held space genesis and its sealed entry** (D118). "For a space, the
   genesis is the inner entry, read once its sealed entry is opened." *The
   node opens the sealed entry and checks its nonce, as this base says,
   then reads the base before the signature, the inner epoch and the wraps
   hash.* That treats the sealed entry's format and key derivation as
   lasting across bases. Is that intended?

   **Answered by the author, 2026-12-05.** Yes, lock the space's envelope
   as the identity log's frame is locked. Every base keeps the sealed
   entry's fields 0 to 4 and their meanings, the AEAD, the nonce rule, the
   `"entry key"` and `"epoch id"` derivations, the seal that carries an
   epoch key to a member, and of the inner entry its kind (4), field 7,
   field 8 and the genesis's protocol record. A device opens the envelope,
   reads the record, and holds a space of a base it does not know
   unjudged. A lock binds no one: a base may ignore it, and whatever a
   device still cannot read is malformed, as any garbage is. A lock is
   only a more firmly promised part of the specification.

   **Agreed, 2026-12-05.** Owed: one short section of evolution.md, "What
   every base keeps", listing every lock (the id rule, the identity log's
   frame, the space envelope) with that sentence, so that the promised
   core stays small and in one place.

6. **The recovery sheet's groups** ([hosts.md](../spec/hosts.md#restore)).
   The key is written "in lower-case Crockford base 32 ... in groups of 4".
   The text does not name the separator, nor say that the bits are taken
   most significant first. *The node writes `-` between groups, takes bits
   most significant first, and reads any of space and `-`.*
   A vector `sheet.md` pinned its form (removed with the sheet, below).

   **Answered by the author, 2026-12-05.** Yes: the specification fixes
   what a reader accepts (most significant bits first; case, spaces and
   `-` ignored; `o` as 0, `i` and `l` as 1; anything else malformed), and
   the printed layout is the software's. Raised with it: why a sheet with
   a host at all? The words give the root and recovery keys; every
   contact holds the identity log, whose recovery wraps give the
   encryption keys; and a shared space's reach nodes name the person's
   hosts. A restore might need only the words and one device that holds
   the log.

   **Agreed, 2026-12-05: the words are all a person writes down.** The
   sheet's host and its key form leave the specification. A restore takes
   the words and any device that holds the person's log: their own, or a
   contact's. **A recovery device**, the author's: a device that does not
   physically exist, whose key the log holds sealed to the recovery public
   key, beside the recovery wraps. The words open it, and the new device
   *is* a device the log already names: hosts, own devices and contacts
   take it through the ordinary session, and as an admin it adds the new
   device. `prove` and the host's handshake without a secret go; the root
   takes no part in a restore. Three rules: sealed like the recovery
   wraps; used once (the restored device adds itself, retires the
   recovery device and seals a fresh one); seen at once (any session or
   entry from it means the words were used, and devices and hosts say so,
   which serves R20). Own software leaves it out of the devices list.
   **Agreed, 2026-12-05: the words are proved before anything is sent.**
   The new device, under a temporary identity (the guardian route's
   helper), sends the recovery public key its words give, or its hash. The
   contact's device seals a random value to it if a log it holds names
   that key (`add_key` field 6), and to a random key if none does, so the
   two answers look alike and nobody learns whether the contact knows the
   person. The new device opens it and returns it, bound to the session.
   Only then does the contact's device send the person's identity log and
   their hosts' endpoints and static keys, and tell the person's devices
   that the words were used to ask. It never sends its delivery tokens or
   the presence secret it was given: those are the contact's own, and the
   restored device, as the recovery device, needs neither. The root takes
   no part.

7. **The vectors' layout** (D127). D127 asks for the text rendering and hex,
   not JSON. *Written as Markdown under [vectors/](../vectors/README.md),
   each value as its text rendering on one line and its hex, inputs drawn
   from labels as the reference service's own vectors draw them.* Is this
   the form wanted for the base? The application document's vectors wait
   (D123), and the reference service's existing `vectors/` are still
   JSON, in its repository.

   **Answered by the author, 2026-12-05.** JSON, as a container for test
   programs: vectors are read only by tests, never by a running device,
   and JSON is what vectors are commonly shipped in. Strict form: every
   byte value a lowercase hex string, no floats, an integer above 2^53 as
   a string, the text rendering as a string field for people; what is
   checked is always the hex of the base encoding. Prose stays in the
   README, which says that nothing a device stores, signs, sends or
   exchanges with a window uses JSON. The Markdown vector files of this
   branch are replaced, not kept beside. D127's "not in JSON" was a
   misreading of the author's rule (no JSON in the specification's
   formats). In the reference service, the protocol crates keep JSON a
   dev-dependency only, and a test enforces it.

## What the node does where the text is silent, without a question

- **A guardian request node** (relationship kind 13) holds only field 15,
  as profiles.md's table says. Up to 0.1.31 the node also wrote a field 1,
  `true`; it no longer does.
- **Invitation field 5**, retired by D107, was still read by the node as a
  token, though nothing wrote it. Now both 5 and 6 are read as unknown keys
  and never written.
- **Pairing across the fresh start.** A proof of possession that verifies
  only under the text before D126, `"cardinal add key"`, is named to the
  person as from software before the fresh start. That text is used for
  nothing else.

## Specification edits made on this branch

- [interface.md](../interface.md): the invitation record's `uses` is
  always 1 (D125's cost already said so).
- [evolution.md](../spec/evolution.md#what-the-base-holds): the row for the
  test vectors points at [vectors/](../vectors/README.md), and says which
  are still owed.
- [vectors/](../vectors/README.md): new, the vectors D127 owes but the
  application document's.
- Every genesis names its base
  ([D130](../decisions.md#d130-every-genesis-names-its-base), question 1):
  [evolution.md](../spec/evolution.md#declaring-what-you-speak) and
  [#the-base-is-frozen](../spec/evolution.md#the-base-is-frozen) no longer
  let a frozen base's genesis leave the record out, and say that a genesis
  with none is malformed; so do identity.md's field 5 and spaces.md's
  `start` field 5 and "A space's base".
- [suites/space-2.md](../suites/space-2.md): new, space suite 2, fully
  post-quantum, from pq-signatures.md's sketch, holding only what a space
  suite holds; a draft, not normative until the base's suite is (D130,
  questions 1 and 2). Linked from evolution.md. What a client shows, and
  which suite it offers by default, are the implementation's.
- [evolution.md](../spec/evolution.md#what-every-base-keeps): new section,
  "What every base keeps", listing the locks: the id rule, the identity
  log's frame, the space's envelope
  ([D131](../decisions.md#d131-what-every-base-keeps), questions 2, 4 and
  5). [#a-base-a-device-does-not-know](../spec/evolution.md#a-base-a-device-does-not-know)
  reads by the locks and says what a device reads of a held log and a held
  space. identity.md (the identity id; the log's frame), spaces.md (the
  space id; the envelope) and encoding.md (the id over keys of any length)
  say so where each is defined.
- No forward path
  ([D132](../decisions.md#d132-software-says-what-it-knows-and-no-forward-path-is-promised),
  after question 4): evolution.md says there is no official forward path,
  and that a base is named only by its hash. "Update to check…", "Update
  to follow…", "needs an update" and "too old" are gone from evolution.md,
  spaces.md, calls.md and experience.md. Left as they were:
  [clients.md](../clients.md)'s "data from a later version", which is an
  implementation's own store, not a base; interface.md's `old_software`,
  which names software from before D113 and tells nobody to update; and
  the proposals and decisions, which are a record.
- [vectors/README.md](../vectors/README.md): rewritten for the strict JSON
  container ([D133](../decisions.md#d133-test-vectors-are-strict-json-for-test-programs-only),
  question 7), which also takes the sheet's key form off D127's owed list.
  The vector files themselves are the node's, generated on this branch.
- [proposals/recovery-device.md](recovery-device.md): new, not normative,
  question 6 and the agreements after it. **No decision recorded**: the
  author reads it first, it touches the open recovery review, and its
  section 7 finds places where the current text contradicts what was
  agreed (an admin cannot retire an admin; a host under a grant cannot be
  reached without a secret; a person with no contacts cannot restore).

## Owed by the node

- **A genesis with no protocol record is malformed** (D130), an identity's
  and a space's: the node reads one as the zero base, and changes.
- **Held logs and spaces read by the locks only** (D131): of a held
  space, check the inner field 7 against the sealed field 1 and field 8
  against the hash of field 4, as evolution.md now says, if it does not
  already. The id over keys of any length it already computes.
- **A vector of a genesis whose keys are of another length** than suite
  1's, with its id (D131).
- **What a person is told** (D132): "This app can't check Ben's identity:
  it uses a format this app doesn't read", "This app can't follow Garden
  club: …", and for W2 "Ben's laptop speaks something this app doesn't";
  never "update", "newer" or "older"; a base shown, if at all, by a short
  form of its hash.
- **Vectors in strict JSON** (D133): the files in vectors/, replacing the
  Markdown ones (being done tonight); no sheet vector; JSON a
  dev-dependency only of the protocol crates, with a test that enforces
  it.
- **Field 3 and `add_space_key`** (D136, 2026-12-08): space suite 1
  named in every space's genesis, a genesis without field 3 malformed, a
  suite it does not read held unjudged; op 11 read, kept and judged as
  identity.md's [Space keys](../spec/identity.md#space-keys) says, its
  keys used by no suite the node reads. Node branch `base-suite`.
- Nothing yet for space suite 2 itself or the recovery device: the first
  waits for the base's suite (D117), the second for the author's reading.

## Open questions

Raised while writing the edits above; not decided by anything written.

8. **Space suite 1's document and name.** Question 1's answer has every
   genesis name its suite. D130 reads that for space suites too: a space's
   genesis names space suite 1 by hash, and pq-signatures.md's "left out
   for space suite 1" goes. That reading is the writer's; confirm it. If
   so, space suite 1 needs a document of its own, and space suite 2's list
   of suites it replaces needs that document's hash.

   **Answered by the author, 2026-12-08** (D136). Yes: every space's
   genesis names its suite in protocol record field 3, space suite 1
   included, and one with no field 3 is malformed. Space suite 1 is
   [suites/space-1.md](../suites/space-1.md), named until the freeze by
   `BLAKE3("cardinal draft space suite: 1")`, and space suite 2's list
   names it. Field 3 and a general `add_space_key` (identity op 11) are in
   the base: a key its suite refuses is no key, and its entry stays valid;
   the op is alone in its entry; a device has one space key for each
   suite, never one for each space.
9. **Two strings in space suite 2 are the writer's**, not the author's:
   the context of a call key statement, `cardinal space 2 call key` (the
   sketch gave none), and the draft name, `BLAKE3("cardinal draft space
   suite: 2")`, after the Bluetooth carrier's. *The draft name's form is
   now every suite's (D136); the context is still the writer's.*
   *Answered by the author, 2026-12-12 (D202): the context stands.*
10. **Who signs call frames.** [calls.md](../spec/calls.md#frames) (calls 1)
    signs every frame with the device's signing key, under its identity's
    suite; pq-signatures.md's space suite 1 says the space key, with the
    voice `first8(BLAKE3(space key))`. Under D117 a device's identity key
    is ML-DSA-44, whose signature does not fit a frame, so calls 1 needs a
    new version either way. Space suite 2 leaves how a voice is named and
    how statements travel to that version.
11. **Sealing is the base's.** pq-signatures.md's "What a suite is" lists
    how an epoch key is sealed as a suite's; the answer to question 2 keeps
    it in the base. Space suite 2 follows the answer; the proposal is out
    of step until it is next revised, as are its "Update to check Garden
    club" and the freeze list's D6 row, which still speak of updating.
12. **The sketch's own two**, carried into space suite 2: whether a
    device's identity key, under its own context, could be its space key
    (1,388 bytes less per device), and whether a smaller signature, such as
    FN-DSA once final, would serve better later.
13. **The encoding and the signed object's frame.** The locks are read in
    this base's encoding, and the id rule reads a signed object's body and
    keys; evolution.md says these are kept "as far as a lock needs them".
    Whether they are locks in their own right is not decided.
14. **The bound for integers in the vectors.** The answer says "an integer
    above 2^53 as a string"; the README says so, and that the string is
    its decimal digits. The encoding allows integers down to −2^60: whether
    a negative integer below −2^53 is a string too, and on which side of
    the bound 2^53 itself falls, is for the author.
15. **Recovery.** Sections 7 and 8 of
    [recovery-device.md](recovery-device.md): how the restored device
    retires an admin, the lost admins, hosts under a grant, the invitation
    session, root entries and R20, a person with no contacts, rotation
    timing, how a host notices, and guardians sharing the recovery device.
