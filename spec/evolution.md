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

The **base protocol** is this specification, frozen as one document: every
small-integer kind, op, and field defined here. Its **base hash** is
`BLAKE3` of that document, computed once when it is frozen and published
with it. Nobody ever extends the small integers. A device that implements
the base knows every small integer it will ever meet.

Until the base is frozen, the base hash of drafts is 32 zero bytes, and
drafts make no promise of compatibility.

### What belongs in the base

Every implementation carries the base for good, so it holds as little as it
can. Something is part of it only if both are true:

- **It is needed.** The service has to understand it with no application
  installed, or two people whose software came from different makers could
  not get started without it.
- **It is settled.** Its shape was the same ten years ago, and is expected
  to be the same ten years on.

By that test the base holds the mechanisms of this specification, and of
what people do with them only this much: a person's account, with their
devices, hosts and [contacts](contact.md#who-a-person-knows); files and
shared folders; a conversation between two people or in a group, with plain
messages; and ringing someone and carrying a call, whatever the call holds.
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
changes nothing ([encoding.md](encoding.md#unknown-fields)).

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

A genesis that carries no protocol record speaks the base this
specification defines. One that speaks any other base carries a record
naming it. So "no record" means exactly one base, and is never a guess.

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

- **An identity.** The device relies on no key and no entry of it, and
  holds its log unjudged. An entry its keys signed in a space waits, as
  one whose author's log the device does not have
  ([spaces.md](spaces.md#authors)).
- **A space.** The device does not accept it, and does not follow a
  successor that names it; it stays in the space it holds
  ([spaces.md](spaces.md#following)).

Software says so plainly, naming who or what it cannot check: "Update to
check Ben's identity", "Update to follow Garden club". Once updated, the
device judges them as any other.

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
