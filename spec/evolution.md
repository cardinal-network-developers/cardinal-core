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
base in every genesis it writes, and never leaves the protocol record out.
Software made to a frozen base holds what names the zero base as it holds
any [base it does not know](#a-base-a-device-does-not-know). So nothing a
draft wrote is read as base 1: base 1 is a fresh start, and people make
their identities, contacts and spaces again
([D116](../decisions.md#d116-draft-data-is-a-fresh-start-at-the-freeze)).

### What the base holds

| Part | Written, until the freeze, in |
|---|---|
| The encoding: varints, values, canonical form, limits, kinds, unknown fields, signed objects, the registry of core kinds. Not the text rendering, which is for tools | [encoding.md](encoding.md) |
| The suite: its algorithms, derivations, hybrid public keys, sealing, how a signature is verified; and every fixed text that what is stored depends on | [crypto.md](crypto.md), and where each text is used |
| The identity log: entries, keys and powers, operations, how a log is evaluated, recovery, personas, the log's label | [identity.md](identity.md) |
| Spaces: entries and sealed entries, authors, roles, control operations, which entries are valid, succession, epochs | [spaces.md](spaces.md) |
| The rules of validity, as a program | [model/rules.md](../model/rules.md) |
| State: nodes, operations, merge rules, checkpoints, canonical state | [state.md](state.md) |
| The core profiles' kinds and fields, the reach node, and the application document | [profiles.md](profiles.md), but not its calls |
| Blobs: how a chunk is encrypted, the index, references, the empty blob. Not where chunks are cut, which decides only deduplication | [blobs.md](blobs.md) |
| Records kept beside spaces: endpoints, grants, invitations and their text form, the recovery sheet's form | [hosts.md](hosts.md), [contact.md](contact.md) |
| Test vectors for all of the above | to be written ([D127](../decisions.md#d127-test-vectors-are-part-of-the-base)) |

The freeze list ([proposals/freeze-list.md](../proposals/freeze-list.md))
says, item by item, which of these is ready, which is left out of base 1,
and what each still owes.

**The base's suite is not yet settled.** The author has chosen identities
that are post-quantum from their birth, and a suite that each space names
in its genesis
([D117](../decisions.md#d117-identities-are-post-quantum-from-birth-and-each-space-names-its-suite)).
That design is under outside review, and its text comes into this
specification after the review. Until then suite 1 stands as
[crypto.md](crypto.md) has it, and **the freeze waits for it**.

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
[carrier](#carriers-are-named-by-hash), or a new base. Two documents never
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
record**, which names one base:

| Key | Field | Type |
|---|---|---|
| 1 | base hash | bytes(32) |
| 2 | | retired ([D104](../decisions.md#d104-no-protocol-extensions)) |

A genesis of a frozen base that carries no protocol record speaks the base
this specification defines. One that speaks any other base carries a record
naming it. So "no record" means exactly one base, and is never a guess.
Until the freeze, a genesis names the zero base
([above](#the-base-is-frozen)).

- **An identity** names its base in its genesis entry, field 5
  ([identity.md](identity.md#entries)), and moves to a new one with
  `set_protocol` (identity op 10), which only admin and root keys may
  write. A change of base that changes the signature suite also needs a
  new root key, so it is made inside a [root replacement](identity.md#roots),
  which may carry one `set_protocol` op alongside its `add_key` and
  `remove_key`. An identity has no successor, so this is the one way it
  reaches a new suite. Two `set_protocol` ops, neither in the other's
  causal past, that name the same base agree. Two that name different
  bases leave the identity's base unknown from them on, and a device
  holds what follows them as it would for a base it does not know
  ([below](#a-base-a-device-does-not-know)), until a `set_protocol` whose
  causal past holds both names one base. The person's own devices settle
  it; nothing picks one for them. Two that change the suite come in two
  [root replacements](identity.md#roots), and are judged as those are.
  *This bullet changes with the base's suite:* the author has decided that
  an identity's suite is fixed at its birth, and that a later identity
  suite is a new identity ([below](#a-change-of-suite)).
- **A space** names its base in its `start` op, field 5, and keeps it for
  as long as it lasts. Nothing in a space changes it
  ([D112](../decisions.md#d112-a-base-changes-by-succession-in-a-space-by-root-replacement-in-an-identity)):
  a space moves to a new base by [succession](spaces.md#uses), whose
  genesis names the new one.

### A base a device does not know

What is valid is the base's to say, so a device that holds a protocol
record naming a base its software does not know cannot check that identity
or that space. It does not rely on it, and never reads it in part: not up
to the record, and not as far as it can.

A device reads the body of a genesis, and its protocol record, before
anything that base decides. A genesis that names a base the device does not
know is held unjudged, whatever its signature records hold: their keys and
signatures may be of lengths this base does not use, and that does not make
the genesis malformed to this device
([D118](../decisions.md#d118-a-genesis-naming-an-unknown-base-is-held-unjudged-whatever-its-signatures-hold)).
For a space, the genesis is the inner entry, read once its sealed entry is
opened.

- **An identity.** The device relies on no key and no entry of it, and
  holds its log unjudged. An entry its keys signed in a space waits, as
  one whose author's log the device does not have
  ([spaces.md](spaces.md#authors)).
- **A space.** The device does not accept it, and does not follow a
  successor that names it; it stays in the space it holds
  ([spaces.md](spaces.md#following)). Every other entry of the space waits
  with its genesis.

Software says so plainly, naming who or what it cannot check: "Update to
check Ben's identity", "Update to follow Garden club". Once updated, the
device judges them as any other.

### A change of suite

Decided by the author
([D117](../decisions.md#d117-identities-are-post-quantum-from-birth-and-each-space-names-its-suite)),
and written in full with the base's suite:

- **An identity's suite is fixed at its birth.** A replaced root stays in
  the log, so moving an identity to a new suite does not protect it once
  the old one can be forged. A later identity suite is a new identity.
- **An owned space moves by succession**, to a successor whose genesis
  names the new suite.
- **A space nobody can succeed moves by people**, not by a rule: a member
  copies what they hold into a new space, of the suite they choose, and
  invites the others. There is no mechanism for it in this specification.
- **A relationship** moves as the proposal under review says
  ([proposals/pq-signatures.md](../proposals/pq-signatures.md#a-relationship)),
  which is not yet normative.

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
  opened for a service it does not know resets it with a reason that says
  so; one sent a request whose op it does not know answers so, as hosts'
  error 3 does. A device that hears "not known" from a peer tells its
  person, "Ben's laptop needs an update", and uses the older service with
  that peer.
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

Owed before the freeze, in the wire's documents: the `reset` reason and the
sync answer that say "not known" (W2), and the line that a frame of a type
a device does not know is ignored ([link.md](link.md#frames)).

## Basics

**Basics** is the name for the applications the authors endorse and build
into their own software first: mail, the sound of a call, and whatever
follows ([basics/](../basics/README.md)). None of it is normative, and
nothing in this specification depends on it. Basics are applications like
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
- The wire changes without a new base, so software keeps an older service
  for as long as its peers need it, and a person is told when a peer's
  software is too old to talk to theirs.
- The first freeze is a fresh start: nothing written to a draft is carried
  into base 1.
