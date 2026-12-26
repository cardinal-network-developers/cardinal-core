# Evolution

Status: draft. Normative.

Once this project is open, nobody owns it. People on different planets, or
just in different communities, will build on it, and nobody should have to
ask anyone's permission to do so. This document says how the protocol
changes without a registry, an authority, or silent disagreement.

## The problem with numbers

Application kinds and profiles are already named by hash
([encoding.md](encoding.md#kinds)), so two applications can never collide.
The core is different. Identity ops, space control ops, and core kinds are
small integers, and their meaning decides **validity**: which keys count,
who is a member. If Mars gives identity op 12 one meaning and Earth gives it
another, every device still preserves the bytes, but the two planets decide
validity differently. An identity valid on one is invalid on the other, and
nobody notices until it matters. That is the worst kind of split.

## The base is frozen

The **base protocol** is what is signed and stored, the rules that give it
its meaning, and the test vectors that pin both, frozen as one document.
Its **base hash** is `BLAKE3` of that document, computed once when it is
frozen and published with it. Nobody ever extends its small integers. A
device that implements the base knows every kind, op and field it will
ever meet in what is signed and stored.

What passes between running devices is not in the base. It is in
documents of its own, each with a version, and it changes as
[Changing the wire](#changing-the-wire) says. What is signed and stored
keeps its meaning forever; what passes between running devices may change,
with a version ([requirements.md](../requirements.md#what-cardinal-must-do),
R21; [D114](../decisions.md#d114-the-base-is-what-is-signed-and-stored)).

Until the base is frozen, its parts are written in the files of this
specification beside the wire's, as the tables below say, and its base hash
is 32 zero bytes, the **zero base**. Drafts make no promise of
compatibility. At the freeze the base is published as one document, drawn
from the parts the first table names, and the rest stays in documents of
its own.

**The zero base is never base 1.** Software made to a draft names the zero
base in every genesis it writes. Software made to a frozen base holds what
names the zero base as it holds any
[base it does not know](#a-base-a-device-does-not-know). So nothing a
draft wrote is read as base 1: base 1 is a fresh start, and people make
their identities, contacts and spaces again
([D116](../decisions.md#d116-draft-data-is-a-fresh-start-at-the-freeze)).
A genesis that names no base at all is
[malformed](#declaring-what-you-speak), in a draft as after the freeze.

### What the base holds

| Part | Written, until the freeze, in |
|---|---|
| The encoding: varints, values, canonical form, limits, kinds, unknown fields, signed objects, the registry of core kinds. Not the text rendering, which is for tools | [encoding.md](encoding.md) |
| The identity suite: its algorithms, derivations, hybrid public keys, sealing, how a signature is verified; and every fixed text that what is stored depends on | [crypto.md](crypto.md), and where each text is used |
| The identity log: entries, keys and powers, operations, how a log is evaluated, recovery, personas, the log's label | [identity.md](identity.md) |
| Spaces: entries and sealed entries, authors, roles, control operations, which entries are valid, succession, epochs | [spaces.md](spaces.md) |
| The rules of validity, as a program | [model/rules.md](../model/rules.md) |
| State: nodes, operations, merge rules, checkpoints, canonical state | [state.md](state.md) |
| The core profiles' kinds and fields, the reach node, and the application document | [profiles.md](profiles.md), but not its calls |
| Blobs: how a chunk is encrypted, the index, references, the empty blob. Not where chunks are cut, which decides only deduplication, nor how copies are kept, dropped and counted, which is each device's doing; only the values that say how many are wanted | [blobs.md](blobs.md) |
| Records kept beside spaces: endpoints, grants, invitations and their text form. Not the recovery sheet's form, which is a convenience ([D133](../decisions.md#d133-test-vectors-are-strict-json-for-test-programs-only)) | [hosts.md](hosts.md), [contact.md](contact.md) |
| Test vectors for all of the above | [vectors/](../vectors/README.md): those [D127](../decisions.md#d127-test-vectors-are-part-of-the-base) owes, as drafts, but the application document's, which wait for the calendar ([D123](../decisions.md#d123-the-application-document-waits-for-the-calendar)) |

The freeze list ([proposals/freeze-list.md](../proposals/freeze-list.md))
says, item by item, which of these is ready, which is left out of base 1,
and what each still owes.

**The base's identity suite** is post-quantum from an identity's birth:
roots SLH-DSA-SHAKE-128s and Ed25519 together, device and admin keys
ML-DSA-44, keys named by fingerprint
([crypto.md](crypto.md#the-identity-suite),
[D117](../decisions.md#d117-identities-are-post-quantum-from-birth-and-each-space-names-its-suite),
[D183](../decisions.md#d183-roots-are-fixed-device-keys-are-swappable)
to [D195](../decisions.md#d195-the-identity-suites-safeguards)). It was
written in before its outside review, which it still owes, and **the
freeze waits for that review**, and for the suite to be built and run.

**A space names its own suite**, its **space suite**: how its entries are
signed and checked. A space suite is a document of its own, named by its
hash ([below](#declaring-what-you-speak)). Space suite 1, today's spaces,
is [suites/space-1.md](../suites/space-1.md), and is published with the
base at the freeze. A fully post-quantum space suite is written beside it
as a draft, not normative, in [suites/space-2.md](../suites/space-2.md)
([D130](../decisions.md#d130-every-genesis-names-its-base),
[D136](../decisions.md#d136-a-space-names-its-suite-and-a-device-lists-its-space-keys)).

### What is not in the base

What passes between running devices, which no device reads back from
storage later:

- the link: packets, the handshake, frames, streams and services,
  priorities ([link.md](link.md));
- sync's messages and exchanges, fetching, blob transfer and notices
  ([sync.md](sync.md));
- hosts' service messages, envelopes, probes and local discovery, and the
  restore exchange ([hosts.md](hosts.md));
- the contact service and pairing ([contact.md](contact.md));
- ephemeral messages, ringing and calls ([spaces.md](spaces.md#ephemeral-messages),
  [calls.md](calls.md));
- the fingerprints shown to people ([identity.md](identity.md#how-guardians-act));
- the local interface ([interface.md](../interface.md),
  [D108](../decisions.md#d108-the-local-interface-is-a-standard-of-its-own))
  and the application interface ([apps.md](apps.md#the-application-interface)),
  each versioned by its `api` number;
- Basics' wire formats, named by their documents' hashes;
- an implementation's own store, which says which format it is
  ([implementing.md](../implementing.md)).

Each is normative for the software that speaks it, so that software from
different makers works together
([requirements.md](../requirements.md#what-cardinal-must-do), R22). None of
it is frozen.

### What belongs in the base

This test decides what the core holds at all, as against an application:
the base, and the documents of the wire beside it. Every implementation
carries both for good, so they hold as little as they can. Something is
part of them only if both are true:

- **It is needed.** The service has to understand it with no application
  installed, or two people whose software came from different makers could
  not get started without it.
- **It is settled.** Its shape was the same ten years ago, and is expected
  to be the same ten years on.

By that test the core holds the mechanisms of this specification, and of
what people do with them only this much: a person's account, with their
devices, hosts and [contacts](contact.md#who-a-person-knows); files and
shared folders; a conversation between two people or in a group, with plain
messages. Ringing and carrying a call are wire, versioned in [calls.md](calls.md).
The tables in [profiles.md](profiles.md) say exactly what.

Everything else is an application ([apps.md](apps.md)). Its kinds and ops
are named by hash, like anyone's, and no small integer is ever set aside
for one. What an application adds to something the base defines, it adds so
that software without it still shows the plain thing: a letter is still a
message, and a call nobody here can decode still says that someone called.

## Anything new is named by hash

Anything new is a document, named by its hash, `BLAKE3` of the document:
an [application](profiles.md#applications-normative), whose kinds are
named so already ([encoding.md](encoding.md#kinds)), a
[carrier](#carriers-are-named-by-hash), a
[space suite](#declaring-what-you-speak), or a new base. Two documents never
share a name, so two of them never collide, and no registry is needed, now
or ever. Thirty-two bytes, not sixteen: an attacker who could find two
documents sharing a shorter name could put their own in place of a popular
one.

Nothing else adds to the base. There are no extension ops, no extension
fields in the base's own nodes, and no extension that changes what is
valid ([D104](../decisions.md#d104-no-protocol-extensions)). An op or a
field the base does not define is what the base says of any such op or
field: a control op nobody defined is allowed to no role
([spaces.md](spaces.md#control-operations)), an identity op nobody defined
to no key ([identity.md](identity.md#operations)), and an unknown field
changes nothing ([encoding.md](encoding.md#unknown-fields)). What a later
feature adds to a space of a core profile comes as a node of a kind named
by hash, as [mail's heading](../basics/mail.md) does, or in a new base.

A new base, such as one that changes the signature suite, is just a new
document with a new base hash. Two communities that fork the base itself
end up with different base hashes, and every device can see which one a
contact speaks.

**There is no official forward path.** A base is named only by its hash,
never by a name or a number it gives itself, so that branches never
collide. Nothing says that one base comes after another, and a device
cannot tell a later base from a branch someone else made. Which bases
software reads is its maker's choice. Where to find software that reads a
base stays out of band: no base document carries a link. Software may
show a short form of a base's hash, so that two people can compare
([D132](../decisions.md#d132-software-says-what-it-knows-and-no-forward-path-is-promised)).

## Carriers are named by hash

A way of carrying packets that the base does not define, a radio or a
network yet to come, is a document named by its hash, and an
[endpoint](hosts.md#grants) names it where UDP and TCP have 1 and 2. There
the name is the first 8 bytes of the document's hash, not all 32.

A short name is safe here and nowhere else. A kind or an op decides what
signed data means, so a name someone could forge would let them put their
meaning on another's words. A carrier decides only how a device tries to
connect. The session it reaches proves itself by the host's key, whichever
way the packets went, so a forged name gains nobody anything: the device
tries the wrong way and connects to no one. Only chance collisions matter,
and 8 bytes leave none worth counting. The bytes saved matter: a
[reach node](profiles.md#reach) has to fit in one envelope.

No small integer is set aside for a carrier again. A device skips an
endpoint whose carrier it does not know. The carriers the authors endorse
are in [carriers/](../carriers/), Bluetooth Low Energy first.

## Declaring what you speak

An identity, or a space, says which base it speaks with a **protocol
record**, which names one base, and for a space its space suite:

| Key | Field | Type |
|---|---|---|
| 1 | base hash | bytes(32) |
| 2 | | retired ([D104](../decisions.md#d104-no-protocol-extensions)) |
| 3 | space suite | bytes(32): the hash of the suite's document. In a space's genesis only, and in every one |

**Every genesis names its base**, this specification's included, before
the freeze and after it. A base, with its suite, is a document named by
its hash, as [anything new](#anything-new-is-named-by-hash) is, and the way
a base is named is used from the first day, so that nothing about naming
one is first tried when a second one arrives. A genesis with no protocol
record is malformed, and a device rejects it: no record is ever read as
meaning a base. Until the freeze, a genesis names the zero base
([above](#the-base-is-frozen);
[D130](../decisions.md#d130-every-genesis-names-its-base)).

**Every space's genesis names its space suite**, in field 3, space suite 1
included. A space suite is named as a base is, by the hash of its
document, never by a name or number it gives itself. A space's genesis
whose protocol record has no field 3 is malformed, as one with no protocol
record is: no field 3 is ever read as meaning a suite. Until the freeze, a
suite's draft name stands for its hash, `BLAKE3("cardinal draft space
suite: " || short name)`, the short name in UTF-8: space suite 1's is
`BLAKE3("cardinal draft space suite: 1")`, written in every genesis that
uses it, as the zero base is
([D136](../decisions.md#d136-a-space-names-its-suite-and-a-device-lists-its-space-keys)).
An identity has no space suite, since suites are proper to spaces: under
this base, an identity's protocol record that has a field 3 is
malformed. A genesis carrying one is malformed, as one without a protocol
record is; a `set_protocol` carrying one is allowed to no key, so its
entry is invalid and stays in the log ([identity.md](identity.md#operations)).
That is this base's rule, not a [lock](#what-every-base-keeps): a record
naming a base the device does not know is held unjudged with its field 3
unread ([D153](../decisions.md#d153-an-identitys-field-3-is-this-bases-rule)).

- **An identity** names its base in its genesis entry, field 5
  ([identity.md](identity.md#entries)), and moves to a new one with
  `set_protocol` (identity op 10), which only admin and root keys may
  write; a [root replacement](identity.md#roots) may carry one beside its
  `add_key` and `remove_key`. An identity's root algorithm is fixed at its
  genesis, since a replaced root stays in the log and a forged replacement
  of it contests the identity: a later root algorithm is a new identity. A
  later base may still add algorithms for device and admin keys, to which
  an identity moves key by key ([below](#a-change-of-suite)). Two `set_protocol` ops, neither in the other's
  causal past, that name the same base agree. Two that name different
  bases leave the identity's base unknown, and a device holds the whole
  log unjudged, as it would one naming a base it does not know
  ([below](#a-base-a-device-does-not-know)): it relies on no entry of it,
  before them or after. A `set_protocol` whose causal past holds both,
  naming one base, settles it, and a device that knows every base named
  in the log then judges the whole log again, from its genesis
  ([D152](../decisions.md#d152-two-bases-at-once-hold-the-whole-log)).
  The person's own devices settle it; nothing picks one for them.
- **A space** names its base and its space suite in its `start` op,
  field 5, and keeps both for as long as it lasts. Nothing in a space
  changes either
  ([D112](../decisions.md#d112-a-base-changes-by-succession-in-a-space-by-root-replacement-in-an-identity)):
  a space moves to a new base, or a new suite, by
  [succession](spaces.md#uses), whose genesis names the new one.

### A base a device does not know

What is valid is the base's to say, so a device that holds a protocol
record naming a base its software does not know cannot check that identity
or that space. It does not rely on it, and never judges it in part: not
up to the record, and not as far as it can. An identity whose base two
`set_protocol` ops left unknown is held the same way
([above](#declaring-what-you-speak)). It reads only what
[every base keeps](#what-every-base-keeps).

Only a record that counts can do this: a genesis's, or that of a
`set_protocol` in an entry that is valid by the base the device knows, which
it judges the log by this once, and for nothing else. One in an entry
invalid by that base, such as one signed by a device key, or by a removed
key outside what the removal had seen, holds nothing, as an
[algorithm](identity.md#operations) named so holds nothing: otherwise anyone
who ever stole a key could stop everybody from checking its owner.

A device reads the body of a genesis, and its protocol record, before
anything that base decides. A genesis that names a base the device does not
know is held unjudged, whatever its signature records hold: their keys and
signatures may be of lengths this base does not use, and that does not make
the genesis malformed to this device
([D118](../decisions.md#d118-a-genesis-naming-an-unknown-base-is-held-unjudged-whatever-its-signatures-hold)).
For a space, the genesis is the inner entry, read once its sealed entry is
opened.

- **An identity.** Of the genesis, the device reads its kind, that field 1
  is absent, and its protocol record; of each later entry of the log, its
  kind, field 1 and field 2, whatever its signature records hold. It
  checks the signed-object frame the id rule reads (the wrapper and the
  signature records closed, keys sorted and unique, the body one canonical
  record) and the log's frame (field 1 naming this log, field 2 not empty,
  each parent once), and nothing of this base's sizes: a later base's
  entries may be larger, and the device holds as much as it chooses ([D176](../decisions.md#d176-eight-base-and-blob-details)). It keeps
  the entries and judges none: it relies on no key and no entry of the
  log. An entry its keys signed in a space waits, as one whose author's
  log the device does not have ([spaces.md](spaces.md#authors)).
- **A space.** The device opens each sealed entry with the epoch key that
  a wrap carries to its person ([spaces.md](spaces.md#distribution)), not
  a key an op of that base hands on,
  checks its nonce, and reads the inner entry's kind and its fields 7 and
  8, which it checks against the sealed entry's fields 1 and 4, and, of
  the genesis, its protocol record. It holds the space unjudged: it does
  not accept it, and does not follow a successor that names it; it stays
  in the space it holds ([spaces.md](spaces.md#following)). Every other
  entry of the space waits with its genesis.

Whatever of these a device cannot read, it rejects as malformed, as it
would any garbage. A later sealed entry of a space held unjudged that does
not answer these checks is not held or served; one whose epoch key no wrap
has given the device yet waits ([D271](../decisions.md#d271-readings-from-node-round-1216e)).

Software says so plainly, naming who or what it cannot check, and says
what it knows, not what to do: "This app can't check Ben's identity: it
uses a format this app doesn't read", "This app can't follow Garden club:
it uses a format this app doesn't read". It never says "update", "newer"
or "older": it cannot know which of these the other is
([above](#anything-new-is-named-by-hash)). A device whose software reads
that base judges them as any other.

### A space suite a device does not know

A space whose genesis names a base the device knows, and a space suite its
software does not read, is held unjudged as a space of a base it does not
know is ([above](#a-base-a-device-does-not-know)): the device opens each
sealed entry, checks its nonce and the inner fields 7 and 8, reads the
genesis's protocol record, relies on nothing else, and does not accept the
space or follow a successor that names that suite. It never judges it in
part, and the genesis's signature records may be of lengths this device
does not use, which does not make it malformed. Software says so in the
same words: "This app can't follow Garden club: it uses a format this app
doesn't read". A device whose software reads that suite judges the space
as any other.

### A change of suite

Decided by the author
([D117](../decisions.md#d117-identities-are-post-quantum-from-birth-and-each-space-names-its-suite)):

- **An identity's root is fixed at its birth.** A replaced root stays in
  the log, so moving an identity to a new root algorithm does not protect
  it once the old one can be forged. A later root algorithm is a new
  identity. **Device and admin keys are not:** each names its algorithm in
  its `add_key`, a later base may add algorithms, and an identity moves to
  a new one key by key, adding new keys and removing old ones; what a
  forger writes with an old key concurrent with its removal is what a
  recovery already voids for a stolen admin. A device that does not know a
  key's algorithm judges the log without that key's signatures, and holds
  it unjudged when that key could change the result
  ([identity.md](identity.md#operations),
  [D211](../decisions.md#d211-an-algorithm-a-device-lacks-holds-the-log-only-when-it-could-matter)).
- **An owned space moves by succession**, to a successor whose genesis
  names the new suite.
- **A space nobody can succeed moves by people**, not by a rule: a member
  copies what they hold into a new space, of the suite they choose, and
  invites the others. There is no mechanism for it in this specification.
- **A relationship** moves by a new genesis, made by one side and taken
  by the other ([contact.md](contact.md#moving-a-relationship),
  [D188](../decisions.md#d188-a-relationship-moves-to-a-stronger-suite-by-a-new-genesis)).

## What every base keeps

A few parts of this base are **locks**: every base keeps them, so that a
device can find, name and hold what a base it does not know wrote, and say
plainly what it cannot check
([above](#a-base-a-device-does-not-know)). They are the whole of what is
promised beyond one base, and are kept small and in one place:

- **The id rule.** An identity id and a space id are the id of the
  genesis: `BLAKE3` of the encoding of `{1: body, 2: keys}`
  ([encoding.md](encoding.md#signed-objects)), over the keys' bytes
  whatever their length, for any suite, with the signatures in the order
  that section gives. The hash is not expected to change,
  and a change to it would be a new base, not a new suite.
- **The identity log's frame.** An identity entry's kind, 2; its field 1,
  `identity`, absent in the genesis; its field 2, `parents`; and the
  genesis's field 5, `protocol` ([identity.md](identity.md#entries)).
- **The space's envelope.** The sealed entry's fields 0 to 4 and what each
  means ([spaces.md](spaces.md#entries-and-sealed-entries)); its AEAD,
  XChaCha20-Poly1305 with the record of fields 0, 1 and 2 as associated
  data; its nonce, the first 24 bytes of `BLAKE3.keyed_hash(entry key,
  plaintext)`; the entry key, `BLAKE3.derive_key("cardinal 2 entry key",
  epoch key)`, and the epoch id, the first 16 bytes of
  `BLAKE3.derive_key("cardinal 2 epoch id", epoch key)`, whatever prefix a
  later base's `derive()` takes; the [seal](crypto.md#sealing) that carries
  an epoch key to a member, with its context `"space key" || epoch id`
  ([spaces.md](spaces.md#distribution)), as this base makes it; and, of
  the inner entry, its kind, 4, its field 7, `epoch`, its field 8, `wraps
  hash`, and the genesis's protocol record: the inner entry's field 5 is a
  list of op records, `start` is the one whose key 0 is 1, and the record
  is its field 5.

The locks are read in this base's [encoding](encoding.md), and the id rule
reads a [signed object](encoding.md#signed-objects)'s body and its
signature records' keys: as far as a lock needs those, they are kept with
it.

A space's suite, the protocol record's field 3, and
[`add_space_key`](identity.md#space-keys) are this base's, not locks. A
device that does not know a base reads neither, since it judges nothing
of that base; a later base may name space suites as it likes.

**A lock binds no one.** A base may ignore one, as anyone may write a
document. Whatever a device still cannot read is malformed to it, as any
garbage is. A lock is only a more firmly promised part of this
specification
([D131](../decisions.md#d131-what-every-base-keeps)).

## Changing the wire

Before the freeze, a change to what passes between running devices needs
nothing: drafts promise no compatibility. After it, a change follows three
rules ([D115](../decisions.md#d115-a-changed-service-on-the-wire-gets-a-new-name)):

- **W1. A changed service gets a new name.** A change that an older device
  would misread gives the service a new name, and the old name is never
  given to anything else, as [interface.md](../interface.md) does for its
  numbers. Adding an op, or an optional field, needs nothing: a device
  already ignores an op or a field it does not know. The name may be a
  small number from the link's table of services, or the 32-byte hash of
  the service's document, which the link already takes for an
  application's own protocol ([link.md](link.md#streams)).
- **W2. "Not known" is said, not guessed.** A device that has a stream
  opened for a service it does not know resets it with reason 1, service
  not known ([link.md](link.md#streams)); one sent a request whose op it
  does not know answers so, as hosts' error 3 does, and on a service with
  no error reply resets the stream with reason 2, message not known. Sync
  has no requests to answer: it ignores an op it does not know (W1), so a
  later sync op is one that is safe to ignore, or comes under a new
  service name. A device that hears "not known" from a peer tells its
  person what it knows, "Ben's laptop speaks something this app doesn't",
  and uses with that peer the old name, where it still speaks it.
- **W3. Overlap is the software's choice.** Software that makes such a
  change keeps answering the old name for as long as it has peers that
  speak only it. How long is not a rule.

This is not negotiation. Nothing chooses an algorithm: the suite comes from
the identity log. The session is already authenticated when a stream
opens, so only the peer itself can answer "not known", and nobody in the
middle can force the older service.

Two parts of the wire fall outside these rules:

- **The handshake and packets.** A changed handshake is a change of suite,
  which the peer's identity log says. A packet of a type a device does not
  know is met with silence, as any packet it cannot use is.
- **Envelopes wait.** An envelope deposited in the old form sits in a
  mailbox for up to the grant's retention. Software that changes the
  envelope reads the old form for one retention period after the change.

Pairing happens before any session: a changed pairing advertises under a
new service type or channel tag, which is W1 again. A grant names roles,
not services on the wire ([hosts.md](hosts.md#grants)), so a renamed
service leaves every stored grant meaning what it meant.

A frame of a type a device does not know is acknowledged and ignored
([link.md](link.md#frames)).

## Basics

**Basics** is the name for the applications the authors endorse and build
into their own software first: mail, the sound of a call, and whatever
follows ([basics/](../basics/README.md)). They are for what has to work
between people who use different software, beyond identity and the exchange
of data, above all where one big silo now stands between people; and for
the rules by which anybody builds an application of their own and shares it,
such as [how it appears](../basics/looks.md). A personal application, such as
a shopping list, is not one: it may have a thousand formats side by side
([D381](../decisions.md#d381-what-belongs-in-basics)). None of it is
normative, and nothing in this specification depends on it. Basics are applications like
any other and keep the same rules: no number is set aside for them, and
there is nothing in them a device must know. What makes one a standard is
that implementers take it up, and it is a standard among those who do.
Applications, and the software that implements them, arrive by means
outside Cardinal ([requirements.md](../requirements.md#not-required)).

## What this costs

- Nothing changes what is valid but a new base, which every implementation
  takes up as a whole.
- Forks are possible and visible. A community can always go its own way,
  and everyone can tell which way a contact went.
- The wire changes without a new base, so software keeps an old service
  for as long as its peers need it, and a person is told when a peer's
  software speaks something theirs does not.
- No forward path is promised. A person whose contact speaks a base their
  software does not read is told only that, and finds software that reads
  it, if they want it, out of band.
- The first freeze is a fresh start: nothing written to a draft is carried
  into base 1.
