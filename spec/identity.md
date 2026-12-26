# Identity

Status: draft. Normative.

An **identity** is a signed, append-only log of entries. The log says which
keys speak for the identity, what each may do, which key encrypts data for
the identity, and who may recover it. An identity is named by the id of its
first entry, so every key in it can change while the name stays.

An identity may be a person, a family, a company, a server, or a software
agent. The protocol does not distinguish them.

The rules that decide which entries are valid are written as a small logic
program in [model/rules.md](../model/rules.md), which is normative and is
checked by machine. This document explains them.

## Entries

An identity entry is the body of a [signed object](encoding.md#signed-objects)
with exactly one signature.

| Key | Field | Type | Notes |
|---|---|---|---|
| 0 | kind = 2 | uint | |
| 1 | identity | bytes(32) | absent in the genesis entry |
| 2 | parents | list of bytes(32) | ids of entries this one follows, each at most once, in any order; absent in genesis, otherwise non-empty |
| 3 | ops | list of op records | applied in list order; may be empty, and is never left out |
| 4 | | | reserved. Identity entries carry no time: it would tell everyone the log is synced with when the person changed their devices |
| 5 | protocol | record | genesis only, and in every genesis: the [protocol record](evolution.md#declaring-what-you-speak) this identity speaks, naming the [zero base](evolution.md#the-base-is-frozen) until the freeze; its base fixes the [identity suite](crypto.md#the-identity-suite), and an identity never changes it. A genesis without it is malformed, and so is a later entry with it, whatever it holds |

- An entry that lacks a field this table does not say is absent, that has
  one of another type, or whose op list has an item that is no record, is
  malformed: refused, and never held.
- The **identity id** is the id of the genesis entry, by the base's rule:
  `BLAKE3` of `{1: body, 2: keys}` over the keys' bytes whatever their
  length, for any suite ([evolution.md](evolution.md#what-every-base-keeps)).
- The **signer** of an entry is the key its one signature record names, by
  [fingerprint](#keys-named-by-fingerprint), and the
  entry's id covers it ([encoding.md](encoding.md#signed-objects)): the same
  body signed by another key is another entry. A `recover` entry is signed
  by the new root key it names; every other entry by a key of the identity
  ([Recovery](#recovery)).
- The **parents** of a new entry SHOULD be all current heads the author
  knows.
- An entry's signed object, as encoded, signatures included, is at most
  65,536 bytes. An entry whose parents are missing is held until they
  arrive, as many as the device chooses to hold; one it lets go is fetched
  again ([D171](../decisions.md#d171-eight-identity-readings)). An entry naming a parent twice is malformed.

**The log's frame outlives every base.** Kind 2, field 1, field 2 and the
genesis's field 5 mean what they mean here in every base
([evolution.md](evolution.md#what-every-base-keeps)). A device that holds
a log whose genesis names a base it does not know reads only these: of the
genesis, its kind, that field 1 is absent, and its protocol record; of
each later entry, its kind, field 1 and field 2, whatever its signature
records hold. It keeps the entries and judges none
([evolution.md](evolution.md#a-base-a-device-does-not-know)).

The entries form a directed acyclic graph. Entry `A` is an **ancestor** of
`B` if `A` is reachable from `B` through parents. Two entries are
**concurrent** if neither is an ancestor of the other. Concurrency is normal:
two devices that are offline at the same time both append.

The **log order** of a set of entries is a topological order in which, among
entries whose parents have all been placed, the entry with the smallest id
(compared as bytes) comes next. Log order breaks ties; it never decides
authority.

## Keys and powers

| Power | Value | May add | May remove |
|---|---|---|---|
| device | 1 | nothing | nothing |
| admin | 2 | device and admin keys | device keys |
| root | 3 | device and admin keys | device and admin keys; itself, by [replacement](#roots) |

Above root stands **recovery**: a threshold of guardians, which may replace
every key ([Recovery](#recovery)).

The order is strict on purpose. **No key can remove a key of equal power.**
Two equal keys, one honest and one stolen, are indistinguishable to any
protocol. If each could remove the other, the outcome would depend either on
a race or on a rule an attacker can game by writing entries with old
parents. With a strict order, every removal has a higher arbiter, and the
chain ends with people: the guardians.

Consequences for people:

- **Phones and most devices are device power.** Losing one is fixed from any
  admin device.
- **One or two devices kept at home are admins**: the first device, and
  usually the always-on one. Adding new devices requires an admin.
- **Losing an admin device is fixed with the recovery phrase or the
  guardians.** It is rare, and it is the case where the protocol cannot know
  which device is honest.

**Root keys** are meant to be offline. The first root key is derived from the
recovery phrase. In normal use, no device keeps a root private key after
setup. A device recovering keeps the new phrase it made, as it keeps any
secret at rest ([crypto.md](crypto.md#secrets-at-rest)), until the
recovery is in effect and the person has said they wrote it down, and then
forgets it ([D179](../decisions.md#d179-four-recovery-and-group-readings)).

Every device and admin key has a **link key**, a
[hybrid public key](crypto.md#hybrid-public-keys) used for sessions and for
sealing secrets to that device.

A root key is SLH-DSA-SHAKE-128s and Ed25519 together, 64 bytes, and its
algorithm is fixed for the identity's life. A device or admin key is
ML-DSA-44 in this base, and its `add_key` names its algorithm, so that a
later base can add another and an identity moves to it key by key, adding
new keys and removing old ones ([crypto.md](crypto.md#the-identity-suite),
[D183](../decisions.md#d183-roots-are-fixed-device-keys-are-swappable)).

There is no partial device. A device that should see only some data, such as
a shared television or a software agent, is its own identity, added as a
member to the spaces it should see ([spaces.md](spaces.md),
[apps.md](apps.md#agents-normative-where-marked)).

## Operations

Each op is a record whose key `0` is the op number.

| Op | Name | Fields | Signer |
|---|---|---|---|
| 1 | `add_key` | 1: signing key: the whole public key, of the length its algorithm gives; 2: power; 3: link key (device and admin only); 4: reserved; 5: proof; 6: recovery public key (roots only); 7: algorithm: the key's [algorithm id](crypto.md#fingerprints), bytes(32) (device and admin only) | see powers |
| 2 | `remove_key` | 1: the fingerprint of the key removed | see powers |
| 3 | `set_encryption_key` | 1: hybrid public key; 2: list of wraps; 3: recovery wraps; 4: key chain | admin or root |
| 4 | `wrap` | 1: list of wraps | admin or root |
| 5 | `set_recovery` | 1: list of [guardian commitments](#hidden-guardians); 2: threshold; 3: delay in seconds; 4: list of sealed guardian records; 5: guardian public key; 6: recovery wraps of the current encryption key; 7: id of the policy this changes (absent in genesis); 8: controller: the fingerprint of the root key that may change this policy, only when it names no guardians (absent in genesis, where the genesis root controls) | see [Guardian decisions](#guardian-decisions) |
| 6 | `recover` | 1: new root key, the whole key; 2: list of the fingerprints of the keys to keep; 3: link key of the device that will receive shares; 4: id of the policy it acts under; 5: recovery public key of the new root | the new root key |
| 7 | `endorse` | 1: id of a decision in the guarded identity's log; 2: position of the guardian's commitment; 3: its salt | the root of the guardian's persona, in the **guardian's own log** |
| 8 | `confirm` | 1: id of a decision in the guarded identity's log; 2: position of the guardian's commitment; 3: its salt; 4: sealed share (recoveries only) | the root of the guardian's persona, in the **guardian's own log** |
| 9 | `object` | 1: id of a decision | admin or root |
| 10 | `set_protocol` | 1: [protocol record](evolution.md#declaring-what-you-speak) | admin or root |
| 11 | `add_space_key` | 1: bytes(32): the fingerprint of the device or admin key of this identity it is for; 2: space suite (bytes(32)): the hash of the suite's document; 3: space key (bytes), as that suite says | admin or root, or the key field 1 names. Alone in its entry ([Space keys](#space-keys)) |

`endorse` and `confirm` are written by guardians about *another* identity,
in their own logs, so that their own revocation rules govern them and every
device of the guardian sees what the guardian has confirmed. Only the
persona's root signs them, which every device of the guardian holds through
the persona node in its account; one signed by any other key is invalid and
counts for nothing. A confirmation counts forever, so a forger of device
keys must not be able to write one ([D186](../decisions.md#d186-guardians-sign-with-their-personas-root)).

**Proof of possession.** `add_key` field 5 is a signature by the added key,
in its own algorithm, under the context `cardinal 2 add key`
([crypto.md](crypto.md#context-strings)), over `binding ||
fingerprint(key) || varint(power) || encoding of link key`, where
`binding` is the identity id, or, in the genesis entry, the root key's
fingerprint. It proves the device consented to
join this identity with that power, and it stops anyone from listing
someone else's device in their own log, or replaying its consent at another
power. Every `add_key` MUST carry a valid proof, except the genesis root
key's, whose proof is the genesis signature. A root has no link key, so its
proof ends at `varint(power)`. A device's proof is 2420 bytes, and a
root's, in a root replacement, 7920.

**An op not written as its table says is allowed to no key**: an op
missing a field its row gives, unless the row says when it is absent, or
with a field of another type than its row gives, or a list with one item of
another, `set_recovery`'s
threshold and delay included ([D171](../decisions.md#d171-eight-identity-readings)); an `add_key`
without a valid proof, of a device or admin key without a link key, without
an algorithm (field 7) or with a recovery public key (field 6), of a root
without a recovery public key or with a link key (field 3) or an algorithm
(field 7), whose key is not of the length its algorithm gives, of a
[weak key](crypto.md#weak-keys) (an ML-DSA-44 key whose `t1` has every
coefficient either 0 or 1023, a root whose Ed25519 half is of small order), or with a power other
than 1, 2 or 3;
a `recover` whose new root key is not 64 bytes, or whose Ed25519 half is of
small order;
a `recover` without the link key (field 3) or the recovery public key
(field 5);
a `set_recovery` whose list of guardian records (field 4) is not as long as
its list of commitments (field 1);
an op with a [malformed](crypto.md#hybrid-public-keys) hybrid public key
in any field, such as a link key whose ML-KEM half fails its check;
an `add_space_key` whose fields are not of the types its row gives, or
that shares its entry with any other op;
a `set_protocol` whose protocol record names this base and has a field 3,
since an identity has no space suite ([evolution.md](evolution.md#declaring-what-you-speak));
and an op the table does not define
([evolution.md](evolution.md#anything-new-is-named-by-hash)). Its entry is invalid
but stays in the log, and later entries are judged as usual. In a genesis
such an op does nothing, and the genesis stands without it: what a genesis
must hold is [below](#operations), and nothing else can spoil one.

**An algorithm the device does not know.** A device or admin key whose
`add_key` field 7 names an algorithm the device's software does not have
signs nothing to that device: none of its entries is valid there, and
every other entry is judged as usual. The device cannot check that key's
proofs either. So it never counts such a key as named again, and it
judges an admin's `remove_key` of one as if the key were a device key. It
holds the whole log unjudged, as it holds one naming a base it does not
know ([evolution.md](evolution.md#a-change-of-suite)), when that key could
change what it concludes:

- an entry adding such a key is valid;
- an admin's entry removing one is valid;
- a recovery in effect keeps one;
- a guardian decision is in effect whose signature record names one. A
  decision is judged by the key its signature record names, since its
  signer only proposes;
- a guardian's confirmation of a decision of the log comes from a log the
  device holds so, as of that confirmation.

Otherwise every entry such a key signed is invalid on every device, and the
device reaches the result one that has the algorithm reaches. An algorithm
id is a hash anyone can name: a thief who names one from a removed key,
outside a removal's past, or from a key with too little power, holds
nothing ([D211](../decisions.md#d211-an-algorithm-a-device-lacks-holds-the-log-only-when-it-could-matter)).

A device never names as a parent an entry whose signature it cannot check,
nor one that descends from such an entry: one that was forged would never
be taken by a device that has the algorithm, and what was built on it
would wait for it for good. Its software never writes a `remove_key` of a
key that is not in effect, which changes nothing anyway, and would
otherwise hold the log on every device that lacks the key's algorithm.
Software that gains the algorithm checks the signatures and proofs it kept
unchecked, drops those that fail as malformed, and judges the log again
from its genesis. Until then, on a device that lacks the algorithm, a
forged signature that claims such a key, with a stolen key's proof, can
make that stolen key count for nothing; the same thief can do as much on
every device with any second key it holds.

**A key is named once.** An `add_key` of a key already named in the entry's
causal past, by an `add_key` or as a recovery's new root, is invalid, and so
is a `recover` naming such a key as its new root. Keys are compared by
fingerprint. A device that returns
after removal makes a new key. A key's power is the one its first `add_key`
gives it; if two concurrent entries first name the same key at different
powers, the key never counts.

`add_key` carries no name for the device. Device names belong in the
account space ([profiles.md](profiles.md#account)), which only the person's
own devices read.

A **wrap** is the record `{1: fingerprint of the target key, 2: fingerprint of the
encryption key, 3: sealed record}`. The sealed record is
[`seal`](crypto.md#sealing) of the encryption private key material to the
target's link key, with context `"identity key" || identity id`.

The genesis entry's id covers what it seals, so a context that ends in the
identity id ends, for whatever the genesis seals, in the genesis root key's
fingerprint instead, as the proof's binding does.

The genesis entry MUST contain exactly one `add_key` for a root key, with
its recovery public key, MUST be signed by that key, and MUST contain
exactly one `set_recovery`, which may name no guardians, and which has no
field 7 and no field 8; a genesis that does not is malformed ([D171](../decisions.md#d171-eight-identity-readings)).
They are counted as written: a second one counts though its proof does not
hold or it has not the shape the table gives it. It SHOULD also contain `add_key` for the first
device as admin, and `set_encryption_key`. An entry that contains
`set_recovery` after genesis, or `recover`, contains nothing else.

### Roots

An identity has one root key. The set of roots changes in only three ways:

- the genesis entry adds the first root;
- a root **replaces itself**: an entry signed by root `R` whose ops are
  exactly an `add_key` of a new root, with its proof and the new phrase's
  recovery public key, and a `remove_key` of `R`, and at most one
  `set_protocol`, and nothing else. A new phrase is a replacement; a new
  root algorithm is not, since a root's algorithm is fixed for the
  identity's life
  ([D183](../decisions.md#d183-roots-are-fixed-device-keys-are-swappable));
- a [recovery](#recovery) in effect.

No entry may add a root in any other way, and no root may remove another.

### Keys named by fingerprint

A root, device or admin key is named by its
[fingerprint](crypto.md#fingerprints), `BLAKE3(algorithm id || key)`, 32
bytes, everywhere but where the whole key is carried
([D185](../decisions.md#d185-keys-are-named-by-fingerprint-algorithm-included)):

- **The whole key** is in `add_key` field 1, in `recover` field 1, in
  pairing ([contact.md](contact.md#pairing)), and in the restore `prove`
  ([hosts.md](hosts.md#restore)). Nowhere else.
- **The fingerprint** is in a signature record's field 1
  ([encoding.md](encoding.md#signed-objects)), so an entry's id is taken
  over it; in `remove_key` field 1, `set_recovery` field 8, `recover`
  field 2, `add_space_key` field 1 and a wrap's field 1; and in every
  record outside the log that names one of these keys, such as the
  account's device, placement and approval nodes
  ([profiles.md](profiles.md#account)), rendezvous and relay
  ([hosts.md](hosts.md#rendezvous)), and the device claim
  ([link.md](link.md#identity-binding)).

A verifier finds the whole key in the `add_key` that added it, in the
entry's causal past, or in the entry itself for a genesis root or a
`recover`'s new root. One whose key it cannot find yet waits, as an entry
whose parents are missing does; once its parents are all present, an
entry whose signer nothing names is [refused](#refused-on-arrival). A
space entry's key is the author's [space key](#space-keys), named as its
space suite says.

### Space keys

A **space key** is the key a [space suite](evolution.md#declaring-what-you-speak)
signs a device's space entries with. **A device has one space key for each suite, and
uses it in every space of that suite**: never one for each space. It is
listed in the identity log by `add_space_key`
([D136](../decisions.md#d136-a-space-names-its-suite-and-a-device-lists-its-space-keys)).

The base says only how the op is read and kept. What its field 3 must be,
and how it is checked, is said by the document of the suite its field 2
names. Space suite 1 signs with an Ed25519 space key that each device
lists ([suites/space-1.md](../suites/space-1.md),
[D187](../decisions.md#d187-every-device-lists-a-space-key-for-every-suite-it-implements)).

- **Alone in its entry.** An entry that holds `add_space_key` holds no
  other op: it is never in the entry that adds the device, nor beside any
  other change. A device's space keys are listed after it is added, by an
  admin or by the device itself.
- **In effect.** A space key is in effect at a head of the log if the
  entry that lists it is valid and in that head's causal past, and the key
  field 1 names is a device or admin key in effect there. It is removed
  with that key. It has no power in the identity log, and signs nothing
  but entries of spaces of its suite.
- **One for each suite.** If two space keys in effect at a head are listed
  for one key and one suite, and are not the same bytes, that key has no
  space key of that suite there. The same bytes listed twice are one
  space key.
- **A key its suite refuses is no key.** Where the suite's document
  refuses what field 3 holds, of the wrong length, say, or weak, the op
  lists no key, and counts in nothing above. Its entry stays valid, and
  the rest of the log is judged as if the op listed nothing. A suite never
  makes an identity entry invalid: software with the suite and software
  without it must agree on what is valid. Software that reads the suite
  tells its person that the key was refused, and whose it was: it fails
  loudly, never silently.
- **A suite the device does not read.** It keeps the op with the log, as
  it keeps any, and uses nothing it lists. Only that suite's spaces would
  rely on it, and the device holds those unjudged
  ([evolution.md](evolution.md#a-space-suite-a-device-does-not-know)).
- **It proves nothing of itself.** Listing someone else's space key gains
  nothing: a space entry names its author, and its signature is checked
  against that author's log.
- **One for every suite the software implements.** Software lists a space
  key, for each device or admin key it acts as, for every space suite it
  implements that signs with a space key, whether its person uses that
  suite or not: when the device is added, and when an update brings a
  suite. Its log then tells which software a device runs, which a contact
  learns anyway, and never which suites its person's spaces use, which
  nobody outside a space would otherwise learn, since a genesis is sealed
  ([D187](../decisions.md#d187-every-device-lists-a-space-key-for-every-suite-it-implements)).

## Evaluating a log

**Validity and state are pure functions of the set of entries.** Every
device that holds the same causally closed set (every parent of every entry,
and every decision a confirmation names, is in the set) computes the same
result, whatever order the entries arrived in and whatever its clock says.
Local time affects only when software acts, such as when a guardian chooses
to confirm, never what a set of entries means.

### Refused on arrival

Two kinds of entry can never count, whatever else arrives, and a device
MUST refuse them: it does not store them, does not pass them on, and never
names one as a parent
([D149](../decisions.md#d149-two-kinds-of-identity-entry-are-refused-on-arrival)).
It decides once the entry's parents are all present:

- an entry holding a `recover` that is not signed by the new root that
  `recover` names;
- an entry other than the genesis whose signer nothing in its causal past
  names: no `add_key`
  adds it, no `recover` names it as the new root or keeps it, and no
  `set_recovery` names it as the policy's controller. The one exception
  is an entry whose only op is a `recover` naming its signer as the new
  root, which is how a recovery's new root first appears.

Both depend only on the entry and its causal past, so every device refuses
the same entries, whatever order they came in. A log held unjudged
([evolution.md](evolution.md#a-base-a-device-does-not-know)) is not
judged at all, and nothing in it is refused so. Every other invalid entry
is stored and passed on like any other, stays in the log, and later
entries are judged as usual.

### The rules

The normative rules are the `identity` program in
[model/rules.md](../model/rules.md). It is **stratified**: it works in
layers that follow authority, each layer only adds facts, and a rule may
depend on the *absence* of a fact only if that fact comes from an earlier
layer. A stratified program has exactly one result, and
[model/check.py](../model/check.py) verifies that these rules are
stratified. The layers, in order (model/rules.md divides them more finely), are:

- **Powers and guardian decisions**, which depend only on guardians'
   confirmations and on the shape of entries
   ([below](#guardian-decisions)).
- **Evidence that guardians decided both ways.** Such decisions stay in
   effect, so nothing that arrives later undoes a decision, but they are not
   applied, and they [freeze](#frozen-identities) the identity.
- **What recoveries remove.**
- **Roots**, then whether the identity is **contested**.
- **Admins**, whose entries only roots and recoveries can invalidate.
- **Devices**, whose entries only admins, roots and recoveries can
   invalidate.
- **Results**: keys in effect, the current encryption key, and whether the
   identity is **frozen**. The space keys in effect follow from the keys
   in effect and the valid entries ([Space keys](#space-keys)).

Within each layer, three ideas do the work:

- **Authorization.** An entry is authorized if its signer was in effect, with
  the power its ops require, in the entry's own causal past.
- **Revocation.** An entry signed by a removed key is valid only if it is an
  ancestor of every removal of that key. The causal past of a removal is
  what the identity keeps of the removed key's work. Everything else that
  key signed, whenever it was written, is discarded.
- **Strict authority.** A key's entries can be invalidated only by a
  removal from a strictly higher layer, so nothing loops. A removal of a key
  of equal or higher power is invalid, whatever else the entry holds.

So:

- **Backdating gains nothing.** A removed key that writes new entries with
  old parents produces entries that are not ancestors of its removal.
- **The remover chooses what to keep.** A removal is written by a higher
  authority, so it may have any parents. When a person removes a device they
  sold or replaced, or lost where nobody else could have used it
  ([D374](../decisions.md#d374-of-a-lost-device-the-person-is-asked-whether-somebody-else-could-have-used-it)),
  software uses all current heads, and keeps everything the device did. When
  somebody else might have used a lost or stolen device, software shows the person
  the device's entries in the identity log that other keys have not already
  built on, and picks parents that leave out any the person does not
  recognize. Whatever else it leaves out, it keeps in the removal's past
  every entry of the device's that only lists a space key, unless that
  entry's own past holds one the person left out: left out, the listing
  is not valid at the removal, and every space entry the device ever
  signed stands for no key, witnessed or not
  ([D204](../decisions.md#d204-a-removal-keeps-a-devices-space-key-listings)).
- **Keys added by a removed key** stay unless the person removes them too.
  Software MUST show them to the person when it writes the removal.

### The identity encryption key

Spaces encrypt to identities, not devices. Each identity therefore has one
**encryption key**, a hybrid key pair whose private part is shared by all of
its device and admin keys through wraps.

- `set_encryption_key` MUST include a wrap for every device and admin key
  effective in the entry's causal past, except keys removed by the same
  entry. That is the writer's duty, not a rule of validity: an entry
  missing a wrap is valid, and a device left out is given one by `wrap`.
- An admin device that sees an effective key without a wrap of the current
  encryption key SHOULD append a `wrap` op for it.
- After any key is removed, and after any change of guardians takes effect,
  an admin MUST append `set_encryption_key` with a fresh key before the
  identity encrypts anything new.
- If concurrent `set_encryption_key` ops leave more than one current key, the
  one whose entry is last in log order is current, and of two in one entry
  the later in its op list. Devices keep every
  private key they have received, so earlier ones still decrypt.
- **Key chain.** Field 4 lists one sealed record for every encryption key
  set in the entry's causal past that no other `set_encryption_key` in
  that past follows, every tip, the losers of a concurrent change
  included, and MAY list older keys of the identity too, as a repair after
  a bad chain does
  ([D172](../decisions.md#d172-the-key-chain-carries-every-tip)). Each is
  that key's private material,
  [sealed](crypto.md#sealing) to the new public key with context
  `"key chain" || identity id`. Whoever holds the newest private key can
  therefore open every earlier one. A new device needs only a wrap of the
  current key to read every space, however long a space has been idle.
- **A tip the writer does not hold.** A writer chains every tip whose
  private key it holds, and does not wait for one it has not received. A
  device that holds the private key of a tip that the current key's chain
  does not reach, such as the device that set it, writes the next
  `set_encryption_key`, chaining it with every other tip, once it learns of
  the gap. Until then, what was sealed to that key opens only on devices
  that hold it
  ([D196](../decisions.md#d196-a-tip-the-writer-lacks-is-chained-by-whoever-holds-it)).
- **Recovery wraps.** Field 3 is a list of sealed records of the new private
  key, with context `"recovery wrap" || identity id`: one to the
  [recovery public key](#recovery-phrase) and one to the
  [guardian public key](#data-recovery) of the policy in effect in the
  entry's causal past. Any admin can write them. Only the phrase, or a
  threshold of guardians, can open them.
- **Checking.** Nobody but the holders of the keys can check a seal, so a
  device that receives a wrap, a key chain, or a recovery wrap it can open
  MUST check that it holds the key it claims to. If one is wrong, an admin
  device appends `set_encryption_key` with a fresh key and a correct chain
  built from the keys it holds, and software tells the person.

### Contested identities

An identity is **contested** while more than one root key is in effect.
Only two concurrent replacements of the same root cause that: the owner and
a thief who both hold the phrase each replaced it. Contested and
[frozen](#frozen-identities) identities are both **ambiguous**: their
entries say two things at once about who the person is, and nobody
outside can tell which is true. A contest is a fact about a set of
entries, never a time: every device that holds the same entries finds the
same contest, whenever they arrived.

**Three states, and nothing between.** Two claims that both use the
words, with guardians to settle it: **contested**, until the guardians'
recovery. Two such claims with no guardians: **frozen**. Guardians acting
both ways: **frozen**, since there is no one above guardians. Changing
guardians is changing the identity, so guardians acting under a policy
already replaced are a second claim, and freeze it. A pending recovery is
none of these.

**The cut is the last agreed state.** An ambiguous identity's **cut** is
the set of entries at which its claims part: for a contest, the concurrent
root replacements that started it, whatever replacements follow on either
side; for a freeze, the entries named [below](#frozen-identities). A head
of its log is **before the cut** if none of those entries is in its causal
past. The cut is causal, not a time: what a device wrote before it held a
cut entry stands, and what it writes once it holds one is held.

**One rule: an ambiguous identity is treated as a non-member, from the
cut.** It keeps its place and roles in every space, and nothing it did
before the cut is undone. But:

- **Its entries from the cut on are held.** A space entry whose author is
  ambiguous counts only if the identity head it cites is before the cut
  ([spaces.md](spaces.md#authors)). Any other is kept and synced, not
  applied, as an entry whose signature does not yet count is. Ambiguity is
  how others treat the identity, not a rule on its own log: what its keys
  add or remove there past the cut counts for nobody else, so a frozen
  identity's log goes on as it likes. While it is contested, and only
  then, every entry signed by a root in effect waits, except further root
  replacements, so that the guardians' recovery is built on what came
  before: neither root can add or remove keys; device and admin
  keys from before the cut keep their powers, so the person can still
  remove a stolen device. An admin key only a root can remove, so a stolen
  admin device stays until the guardians' recovery, which removes every
  key it does not keep and makes everything concurrent with it invalid:
  what the stolen admin wrote meanwhile, and the keys it added, go with
  it. Software tells the person that a stolen admin device is a reason to
  ask their guardians now.
- **It is wrapped in no epoch.** Writers leave it out of the epochs they
  start ([spaces.md](spaces.md#a-contest)).
- **Nothing it offers is taken.** Devices MUST NOT accept new space
  memberships or [contact invitations](contact.md#accepting) from it, and
  take nothing it sends about a space: no offer of a space, invitation,
  introduction it makes or asks for, call or other
  [ephemeral](spaces.md#ephemeral-messages) signal, or clipboard. Its
  entries in spaces are another matter: they are kept, synced and held as
  above, its reach node's changes included, and judged as any once a
  recovery settles a contest, or held for good once it is frozen
  ([D173](../decisions.md#d173-what-a-contested-identity-sends-refused-or-held)).
  The refusal is silent: nothing goes
  back to the sender, and the person who refused is shown why. The
  person's own software, while their identity is ambiguous, tells them
  that what they write and offer waits until it is settled.
- **The current encryption key**, while it is contested, is the latest one
  that is an ancestor of every root in effect, so neither side can move the
  identity to a key it chose. A frozen identity has **no** current
  encryption key: its keys may be someone else's for good, so nothing is
  sealed to it, and whatever would seal to it cannot
  ([D154](../decisions.md#d154-a-frozen-identity-has-no-encryption-key)).
  That binds the person's own devices too: while their identity is frozen
  they make no new space and start no new epoch, and what they already
  have stays readable. A succession wraps for no frozen member, so it
  leaves each out, and says so as it says any member left out.

**What stays open, so that it can be settled.** Sessions, and the exchange
of identity logs by the normal sync, so that each side gets the other's
entries and the guardians' decision; and the recovery itself, which runs
through a helper and the guardians' personas, other identities
([How guardians act](#how-guardians-act)).

**How it ends.** A contest ends only by a recovery, which the guardians
decide. With a recovery in effect the identity is no longer ambiguous: its
held entries are judged as any are, and those signed by keys the recovery
kept count. A contest no guardians can settle is a freeze, which never
ends.

**What a device does while its own view is ambiguous.** These are a
device's actions, taken from what it holds now; none changes how any entry
is judged, and none is undone when its view changes:

- it MUST display the identity as contested;
- a writer that learns of the contest starts an epoch at once, after asking
  the epoch's starter ([spaces.md](spaces.md#a-contest));
- guardian software MUST NOT confirm a change to a policy that names no
  guardians, which would leave the contest with no one to settle it, and
  the person's own software does not write one
  ([D271](../decisions.md#d271-readings-from-node-round-1216e)).

**Answering a theft.** Software holding the root key, normally only while the
person is entering their phrase, that finds the root replaced by an entry it
did not write MUST tell the person. If the person says the replacement was
not theirs, the software replaces the root itself, with parents that do not
descend from the hostile entry. The identity is then contested, and the
guardians decide. Without guardians, it is frozen.

### Frozen identities

Some conflicts have no one above them to settle them. An identity is
**frozen** when its entries show one of these:

- **Guardians who decided both ways.** Two decisions in effect under the
  same policy, neither an ancestor of the other, or one made under a policy
  that a change in its own causal past had already replaced. With a
  majority threshold, that means some guardian confirmed both. Such a
  decision stays in effect, so nothing later undoes it, but it is not
  applied: a recovery that is evidence of misbehaving guardians removes no
  keys.
- **A contest with no guardians to settle it.** The controller of a policy
  that names no guardians, or a root that replaced it in turn, replaced
  itself twice concurrently, and on both sides that policy was still the
  one in effect. That is two holders of the phrase, with no one to say which
  is the person.

Its cut is where the claims part: the two root replacements of an
unguarded contest; two decisions under one policy, neither an ancestor of
the other; or, for a decision made under a policy already replaced, that
decision alone, since the change in its causal past is agreed by both.

Freezing is permanent. Adding entries never unfreezes an identity, which the
fuzzer in [model/fuzz.py](../model/fuzz.py) checks. A frozen identity is
ambiguous for good, so it is a non-member from its cut for good, as a
contested one is until it is settled
([Contested identities](#contested-identities)): what it wrote before the
cut stands, and nothing after counts. Its keys no longer open sessions.
Only a succession keeps a stolen key that nobody removed from writing with
old parents, so software MUST tell the owner of each space the identity is
a member of that the space should be succeeded without it
([spaces.md](spaces.md#a-member-who-can-no-longer-be-trusted)).
Software shows
contacts that the identity "can no longer be trusted", and offers the person
and their contacts the slow, manual way forward: a new identity, recognized by
each contact in person ([later.md](../later.md#starting-over)).

A pending recovery is neither contested nor frozen. Software shows it as a
warning, to the person and to their contacts.

## Recovery

### Recovery phrase

The first root key comes from 256 bits of entropy, shown as 24 words from
the BIP-39 English wordlist, with BIP-39's checksum. The root's private key
is 80 bytes of `derive("root key", entropy)`: the three seeds of its
SLH-DSA half and the Ed25519 private key of its other half, as
[crypto.md](crypto.md#roots) says, from which the key pair follows
([D195](../decisions.md#d195-the-identity-suites-safeguards)). BIP-39's PBKDF2 step is not
used: it adds nothing to 256 bits of entropy. Keys come from the entropy
alone, so software may accept the words in any case and with any spacing;
the checksum is always required.

The phrase also gives the **recovery seed**, `derive("recovery key",
entropy)`, and from it the **recovery key pair**, a
[hybrid key pair generated from that seed](crypto.md#hybrid-public-keys).
Its public half belongs to the root key: it is `add_key` field 6 of the
entry that added the root, or `recover` field 5. A new phrase therefore
brings a new recovery key with it, in effect at once, because it is the
root's own secret and needs no one's approval. The private half exists only
where the phrase is entered.

Entering the phrase on any device recreates the root key and the recovery
key pair. The root key can remove lost devices, add new ones, or replace
itself with a new phrase.

### Guardians

`set_recovery` sets the **recovery policy**: guardians, a threshold, a
delay, and the guardian key. The log names guardians only as
[commitments](#hidden-guardians), so nobody learns who they are until they
act, and then only a [persona](#personas) of each. When guardians are named, the
threshold MUST be more than half of them and no more than all of them; a
`set_recovery` that breaks this is never in effect, and a genesis entry that
breaks it makes the whole log invalid. A policy names at most 32 guardians;
one naming more is not written as its table says ([D179](../decisions.md#d179-four-recovery-and-group-readings)).
More guardians make the identity more robust, because a majority must stay
reachable for as long as the policy lasts. Software SHOULD offer to name
guardians during first setup, and SHOULD keep asking until the person has.
Guardians named later protect against theft only from then on: whoever
held a phrase that was in use while the identity had no guardians can
freeze it.

A software agent's guardians are naturally the people it acts for. An agent
cannot meet anyone in person, so the trust its contacts place in it beyond
its keys comes from the humans who vouch for it, and its recovery is theirs
to decide.

### Hidden guardians

Whoever wants to take an identity by force goes after its guardians. So the
log does not name them, and they never act as themselves.

**A guardian acts through a persona** ([D79](../decisions.md#d79-guardians-act-through-personas)): an
identity of their own, made for guarding this one person and for nothing
else ([Personas](#personas)). When someone asks them to be a guardian and
they accept, their software makes the persona and writes its id and log in
the relationship the two share, as a guardian persona node
([profiles.md](profiles.md#guardians-and-recovery-normative)); only the two
of them see it. The asking is a guardian request node there, shown until
they answer; accepting needs no request. The policy names the persona, the
persona is what endorses and confirms, and the persona is what a recovery
helper meets. Everywhere this document says "guardian" of an identity, as
an identity that signs, opens a record or writes in its own log, it means
that guardian's persona for it. A guardian of several people has a persona
for each.

Field 1 of `set_recovery` lists one **commitment** per guardian:

```
commitment = BLAKE3.keyed_hash(salt, "cardinal guardian" || persona identity id)
```

where `salt` is 32 random bytes, different for each guardian and each
policy. Field 4 lists, in the same order, a **guardian record** for each,
[sealed](crypto.md#sealing) to that persona's encryption key with
context `"recovery share" || identity id`:

| Key | Field |
|---|---|
| 1 | position `i` of this guardian in field 1, counting from 1 |
| 2 | salt |
| 3 | the guardian's [share](#data-recovery), when the policy has a guardian key |

A sealed record does not say whom it is for. A guardian finds its own by
trying to open each one.

A guardian **reveals** itself only by acting: `endorse` and `confirm` carry
its position and salt. A verifier checks that
`keyed_hash(salt, "cardinal guardian" || id of the log the op is in)` equals
the commitment at that position. An op that fails the check counts for
nothing. Everywhere this document says "a guardian of the policy", it means
an identity revealed this way. The model names guardians directly; the
commitment is how a verifier learns the name ([model/rules.md](../model/rules.md)).

Until a guardian acts, the identity's contacts, co-members, and hosts see
only how many guardians there are and the threshold. When they act, what
anyone sees is a persona: an identity that appears nowhere else. Its acts
are entries in its own log, and travel with it to whoever checks the
recovery, the other guardians and the person's contacts included, so what
stays visible is how many guardians acted, and when. The person's own
devices know who they are, from a guardians node in the account, written
before the `set_recovery` with the contact and persona of each commitment
([profiles.md](profiles.md#account)), and from the guardian persona
nodes. Each guardian knows, because the person asked them.

**A guardian's persona is burned** only when the policy in effect no
longer names it, so the guardians who acted in a recovery are there to
confirm the `set_recovery` that follows it. That change, and any change of
guardians, asks each guardian for a fresh persona, as the person asks them
to accept the role. The new policy is the only signal, and nothing more is
written: a guardian's devices sync the person's log as a contact's, and
when the policy in effect no longer names their persona, and descends from
one that did, the guardian's software burns the persona and tells the
guardian, "Ana no longer needs you as a guardian". The person's devices
stop sending that guardian the sealed account.

### Guardian decisions

Two kinds of entry are **guardian decisions**: a `recover` entry, and any
`set_recovery` after the one in genesis. Each is alone in its entry, names
the policy it acts under, and must descend from that policy's entry.
Guardians decide both. Your court approves changes to your court.

- **Confirmations.** A guardian confirms a decision with a `confirm` op in
  the guardian's own log. A confirmation counts if it is valid, and the
  guardian is not frozen, when the guardian's log is evaluated over the
  confirmation's own causal past. It is judged as of when it was made;
  nothing later in the guardian's log changes it. That past is always
  smaller than the set being evaluated, so this never loops, even when two
  people guard each other, or guard each other while both recover.
  Each guardian counts once, however many confirmations it writes. Nobody
  guards themselves: a `confirm` or an `endorse` in the log of the identity
  it is about counts for nothing, whatever commitment it opens. Only
  the persona's root signs a confirmation ([D186](../decisions.md#d186-guardians-sign-with-their-personas-root)).
  Where the device cannot judge the guardian's log as of the confirmation
  (that log names a base, or a key algorithm, its software does not have),
  it can neither count the confirmation nor leave it out: it holds this
  log unjudged too ([evolution.md](evolution.md#a-base-a-device-does-not-know),
  [D271](../decisions.md#d271-readings-from-node-round-1216e)).

  Judging as of the past has a consequence worth stating. A guardian frozen
  later keeps the confirmations it made before, which is what makes a
  recovery final. But a thief holding a guardian's phrase or device can
  still confirm on a branch of the guardian's log that does not show the
  freeze. That is one vote, the same as any stolen guardian device
  ([D31](../decisions.md#d31-guardians-confirm-in-their-own-logs)). An identity whose guardian is frozen SHOULD
  replace that guardian, which the remaining guardians approve.
- **Signer.** A `recover` is signed by the new root key it names, which
  proves possession. A `set_recovery` under a policy that names guardians is
  signed by a key named in its causal past and not removed or replaced
  there. That signer only proposes; the guardians decide, after checking
  with the person. A `set_recovery` under a policy that names no guardians
  is signed by that policy's **controller** (field 8; the genesis root for
  the genesis policy), or by a root that replaced the controller in turn,
  and that was not itself replaced in the change's causal past. A root that
  a recovery removed is not the controller of a policy named after it, so it
  gains nothing when guardians are later dropped.
- **Approved.** Under a policy that names guardians, a decision is approved
  when distinct guardians of that policy, meeting its threshold, have
  counting confirmations of it. Under a policy that names no guardians, a
  `recover` is never approved, and a `set_recovery` is approved by its
  signature.
- **In effect.** A decision is in effect if it is approved and the policy it
  acts under is in effect. The genesis policy is in effect, and so is every
  `set_recovery` decision in effect.

Decisions only accumulate: nothing that arrives later takes one out of
effect. Confirmations arrive in any order, so a rule that ignored a decision
because of a change approved afterwards would undo something already in
effect. Instead, a decision under a policy that had already been changed in
its own causal past is evidence that guardians misbehaved, and it
[freezes](#frozen-identities) the identity, as do two decisions under one
policy that do not know each other. Former guardians therefore cannot act on
a policy they agreed to replace; acting together, they can only freeze it.

**Honest guardians never cause a freeze.** Guardian software confirms
decisions under one policy **in a chain**:

- It MUST NOT confirm a decision unless every decision under that policy the
  guardian has already confirmed is in the new decision's causal past.
- Of those, each that is a change of the policy must be **dead**: more than
  *n − t* of the policy's guardians have confirmed decisions under the policy
  that are concurrent with it, counting the confirmations the guardian's
  software holds, where *n* is the number of guardians and *t*
  the threshold. Guardians following this rule never confirm it afterwards,
  so it can no longer reach its threshold.
- It MUST sync the guardian's own log before confirming, so that a
  guardian's phone and laptop cannot confirm opposite decisions unawares.
  The guardian's own log is its persona's; its account is the persona's,
  and the person's, which holds their settings as a guardian
  ([D272](../decisions.md#d272-readings-from-node-round-1216f)).
  It reconciles the log, and the guardian's account, briefly with each of
  the guardian's own devices it can reach, and does not wait for one it
  cannot.

With a majority threshold, two decisions that would freeze the identity
both need some guardian to confirm both, and the chain rule never lets one
guardian do that while both could still take effect. The rule needs to know
only the guardian's own confirmations, plus, to move on from a split vote,
enough of the others' to see that a change is dead. A split between two
concurrent changes therefore resolves itself: once each is dead, every
guardian may confirm a decision that descends from both. With an even
number of guardians, a split can be dead at once; with an odd number, the
guardians who have not voted break it. The fuzzer checks that guardians
following this rule, with partial views of each other and an honest owner
whose devices are partitioned from each other, never freeze an identity,
whatever thieves do.

### How guardians act

Everything that follows is what software does, on its own clock. None of it
affects what a set of entries means.

1. **Recover.** The person's new device generates a new root key and a new
   phrase, and a **recovery helper**: an identity of its own, made only to
   talk to guardians, with no words of its own and nothing it would ever
   need to merge ([D77](../decisions.md#d77-guardians-recover-a-person-through-a-helper-identity-with-no-sheet)), a [persona](#personas) the new
   device holds alone. The helper meets each guardian's persona through an
   [invitation](contact.md#invitations) that names, in field 9, the
   identity being recovered, and so has a relationship with each, one per
   guardian: guardians never share a space through it. Usually the
   guardian's persona makes the invitation, since the guardian's devices
   can be reached and a new device often cannot; one the new device makes
   serves where the two are together, on one network. A recovery needs a
   network: it is not ruled out over Bluetooth, but waits on a network
   built on Bluetooth that Cardinal can run over. Neither side learns the
   other's main identity from the invitation. Guardian software shows the
   relationship as "recovery for" the person, never as a new contact, and
   the helper is dropped once the recovery is in effect or given up. What
   the two carry between them, the guardian's proposal below, the
   `recover` and every guardian's acts on it, are nodes of that
   relationship ([profiles.md](profiles.md#guardians-and-recovery-normative)).

   A guardian's device, which holds the identity's log, proposes parents:
   the latest entries that the person recognizes, leaving out any a thief
   wrote, and SHOULD leave out changes of the policy that are not yet
   approved, so that the recovery does not wait on them. It proposes no
   keys to keep. The new device signs the `recover` entry, naming the new
   root, its link key and the policy, and no keys to keep (field 2 empty):
   **every old key is removed, hosts included** ([D80](../decisions.md#d80-guardians-give-back-the-account-and-a-recovery-keeps-no-old-key)).
   Whatever is kept keeps its power and is wrapped for, and a recovery
   happens when nobody can tell which old device a thief holds; the
   person's data comes back from the guardians instead
   ([Data recovery](#data-recovery)). Guardian software MUST NOT endorse
   or confirm a `recover` that keeps any key. The guardian's device appends it to the identity's log, and the new device
   gives the same `recover` to every guardian, and carries each one's
   endorsement to the others, so that each sees the threshold. An
   endorsement names only a persona, so none learns who the others are.

   **Nobody can find guardians by asking.** A person has to know who their
   guardians are, from memory or by asking people. Software answers a
   recovery invitation only when its person acts on it, and a device whose
   person is not a guardian of the identity named tells its own person so
   and sends nothing back: guardians and others look alike from outside.
   Guardian software shows one recovery of a person at a time, and says
   plainly when a second one arrives.

   A new device lost before the recovery is in effect is started over: a
   new root, a new helper, a new `recover`. It holds the key the old
   `recover` names, and shares are sealed to it, so the person tells each
   guardian not to confirm the old one, and guardian software, once a
   guardian says so, never does. It keeps that in the guardian's account,
   as the setting `guardians: never confirm <id>` = true, where `<id>` is
   the decision's id in lower-case hex, so that every device of the
   guardian keeps to it.
2. **Endorse.** Each guardian, after confirming with the person by whatever
   human means they trust, writes `endorse` in their own log. Before
   endorsing, guardian software MUST show a short fingerprint of `recover`
   fields 1 and 3, which the person reads from their new device: five
   words from the BIP-39 English list, the first 55 bits of
   `BLAKE3("cardinal recovery fingerprint" || field 1 || field 3)`, where
   field 1 is the new root key's 64 bytes, never its fingerprint, and
   field 3 the link key's encoding
   ([D262](../decisions.md#d262-the-recovery-fingerprint-hashes-the-whole-root-key)), read
   most significant first as five 11-bit word indexes, as BIP-39 reads
   bits. An endorsement binds nothing. It tells everyone a recovery is wanted.

   Software tells the guardian, in plain words, before they endorse and
   again before they confirm: this lets whoever holds the new device act as the person, with
   everything of theirs; it is safest done in person; over the phone or a video call,
   go ahead only when sure of the voice and face, and after asking
   something only the person would know; and someone hurrying you is a
   reason to wait.
3. **Wait.** When a threshold of guardians has endorsed, the recovery is
   **pending**. Each guardian's software alerts the person's devices and
   waits the policy's delay, on its own clock, from when it saw the
   threshold: each of the guardian's devices from when it saw it, and
   nothing of this is synced ([D179](../decisions.md#d179-four-recovery-and-group-readings)). If it has seen an `object` naming the recovery, it waits twice
   the delay. It doubles once, however many objections there are.

   **An alert is the evidence, delivered.** Guardian software alerts the
   person's devices by sending them the person's log entries that make the
   recovery pending, the `recover` and the endorsements it holds, over the
   ordinary sync of an identity log, to every device of the person's it can
   reach. Where, after dialling them, it is in touch with none of the
   person's devices, it carries the same entries as
   carried entry nodes in the relationship the guardian shares with the
   person ([profiles.md](profiles.md#guardians-and-recovery-normative), kind
   17), which reach the person's devices through their hosts and mailbox as
   anything written there does; the person's devices take each as an entry
   of their own log ([D298](../decisions.md#d298-readings-from-node-round-1217f)). An identity entry does not fit an
   [envelope](hosts.md#envelopes), so the person's devices fetch these from the
   guardian's hosts: a guardian with no host reaches a person whose devices
   are reached only through their hosts only when their devices meet ([D300](../decisions.md#d300-readings-from-node-round-1217g)). The entries are signed, so nothing in an
   alert can be forged, and it tells the guardian nothing new. The person's
   devices show it, on each of them, until the recovery is in effect, or
   another recovery or change of the same policy is ("A recovery
   of you is under way. If this isn't you, object"), and offer the `object`
   below ([D292](../decisions.md#d292-an-alert-is-the-signed-entries-pushed-to-the-persons-devices)) where the device may write
   one, an admin or root device; any other says the object is made from one
   of those ([D310](../decisions.md#d310-readings-from-gtk-round-gtk2-11)).
4. **Confirm.** After the wait, and after checking the fingerprint again
   with the person, the guardian writes `confirm` in their own log, carrying
   their [share](#data-recovery). A guardian who has changed their mind
   simply does not confirm.

A change of policy is decided the same way, without step 1: guardian
software that sees a `set_recovery` alerts the person's devices in the
same way, with that entry, waits the
delay (doubled after an objection), checks with the person, and confirms.
The check is a fingerprint of the change, which the person reads from
their own device: five words made as in step 2, from `BLAKE3("cardinal
change fingerprint" || entry id || each commitment of field 1, in order)`.
The first guardians, named under a policy with none, are not asked: the
controller names them. A change that drops every guardian names, in field
8, the root that will control the policy afterwards: the current root. Guardian software SHOULD still ask each new guardian to
accept the role, which is when their persona for the person is made.

Any admin or root key of the identity may append an `object`. It cancels
nothing and binds no one. It tells guardians that a device the person holds
disagrees, and doubles their wait.

### What a recovery does

What a recovery keeps of the person's work in spaces is what the person
keeps when they [review each space](spaces.md#after-a-loss-the-person-reviews-each-space)
([D212](../decisions.md#d212-after-a-loss-the-person-reviews-each-space),
closing what [D119](../decisions.md#d119-guardians-are-in-base-1-what-a-recovery-keeps-is-owed)
left owed).

When a recovery is in effect:

- its new root key is the identity's root, with the recovery public key in
  its field 5;
- the device and admin keys in its field 2 keep their powers (software
  keeps none, [above](#how-guardians-act)). A removal of
  one of them in the recovery's causal past no longer counts; removals
  written later apply as usual;
- every other key added in its causal past is removed, and so is the root
  of every earlier recovery;
- **every entry concurrent with it is invalid**, whoever signed it,
  including entries by kept keys. A recovery keeps keys, not work done
  without knowledge of it. Entries in its causal past stand as they were;
  entries that descend from it are judged as usual;
- the new root MUST then append `set_encryption_key` with a fresh key whose
  key chain carries the earlier keys, and SHOULD append a `set_recovery`
  with a new guardian key and shares. That `set_recovery` is a decision like
  any other, and the guardians who just acted confirm it.

**What the person's contacts see.** A contact's software, seeing a
recovery in effect, says so once, plainly: the person "was recovered by
guardians they had chosen by" a date, "after" its delay, and "if in doubt,
check with them in person". Identity entries carry no time, so the date is
the one this contact's own device first saw the policy the recovery was
decided under, given as a day in its person's own time. That date proves nothing to anyone else, but it does to
this person, and a thief cannot move it earlier. Where the device first saw
the policy together with the recovery, it gives no date, and says that it
cannot tell when the guardians were chosen, so the person should be
checked with another way. It cannot say who the guardians were, and that
is the trade ([D79](../decisions.md#d79-guardians-act-through-personas)): a contact knows the guardians were
the person's own choice, made with their own keys before the loss, not how
far to trust them.

A recovery is never undone. Whether it is in effect depends only on
confirmations, and a confirmation is judged as of when it was written. A
guardian device stolen years later can confirm a conflicting decision only
by writing it concurrently with what it already confirmed, which freezes the
identity rather than reviving anything. A recovery that is itself evidence
of guardians deciding both ways is in effect but is not applied: former
guardians acting on a policy they agreed to replace can freeze the identity,
but cannot take its keys away.

### Data recovery

Getting control back is not enough; a person also needs their data. Every
space is encrypted to the identity encryption key, and that key normally
lives only on devices.

The phrase gives the recovery private key. That opens the latest recovery
wrap made to it, which gives the current encryption key, and its key chain
gives every earlier one.

For people who lose the phrase too, each policy that names guardians has its
own **guardian key**: 32 random bytes `g`, and the
[hybrid key pair generated from it](crypto.md#hybrid-public-keys), whose
public half is `set_recovery` field 5. Field 6 carries the current
encryption private key sealed to field 5, as a recovery wrap, so new
guardians can open it at once. Field 4 carries **sealed shares** of `g`.
Shares use Shamir secret sharing over GF(2^8) with the reduction polynomial
x^8 + x^4 + x^3 + x + 1, as in SLIP-0039. Each of the 32 bytes of `g` is the
constant term of its own random polynomial of degree threshold − 1.
Guardian `i`, counting from 1 in the order of field 1, receives the share
`{1: i, 2: bytes(32), the 32 polynomial values at x = i}`, as field 3 of its
[guardian record](#hidden-guardians). A guardian whose own encryption key
changes later still opens its record, through its own key chain.

**The account, held by guardians** ([D80](../decisions.md#d80-guardians-give-back-the-account-and-a-recovery-keeps-no-old-key)). The person's
devices give each guardian's persona a sealed copy of the account space:
its entries as a host would hold them, which the guardian cannot read,
since only the identity's encryption key opens its epochs. They keep it
current whenever they are in touch with the guardian's devices, through
the relationship the two share, where a held copy node names it
([profiles.md](profiles.md#guardians-and-recovery-normative)), and the
guardian's devices keep it for the persona, as much of it as they choose
to hold. Chunks the account refers to, such as contacts' pictures, MAY be
left out. A guardian learns roughly how much the person keeps, from its
size, and nothing else. In a recovery, each guardian's device gives the new
device, through the helper, what it holds: the sealed account, and the
relationship space the guardian shares with the person. Once the new
device has rebuilt the guardian key, the recovery wrap gives it the
encryption key, and that opens both. From the account it finds everything
else, as a device restored from the phrase does
([hosts.md](hosts.md#restore)), so the person has their contacts, spaces
and settings back with no host at all.

The account comes back **whole**, as the guardians held it, and so do the
relationships they give back. Every entry in them was written by a key the
recovery removed, so the new device keeps all of it, with a `keep` for each
removed key ([spaces.md](spaces.md#authors)). That keeps too whatever a
thief changed there with a stolen device before a guardian's copy was last
brought up to date, which the person puts right by hand. Likewise a
succession another of their old devices confirmed before the loss stands,
and the new device lists each for the person to undo
([spaces.md](spaces.md#a-succession-by-a-device-that-is-later-removed)). Nothing is cut at
the time the person says their devices were lost: that time would come
from a lost device's own clock, which a thief can set, and a cut too early
would lose contacts.

A guardian's `confirm` of a recovery carries, in field 4, their share sealed
to the link key named in the `recover` entry, with the same context. Shares
are released only by confirming, so no share leaves a guardian before the
wait is over. The new device collects the shares from the guardians' logs,
rebuilds `g` with Lagrange interpolation at zero, and opens the newest
recovery wrap made to that policy's guardian key.

Every `set_encryption_key` carries recovery wraps to the recovery public key
of each root in effect, and to the guardian key of the current policy.
Guardians are replaced together with their key. When a new policy takes
effect, its `g` is new, and the identity rotates its encryption key, so
former guardians cannot read anything written after. A threshold of current
guardians acting together could read the person's data. That is the same
trust that lets them restore the identity, and the person grants it
knowingly. A person who would rather lose their data than extend that trust
leaves field 5 out and field 6 out or empty, and leaves the shares out of
the guardian records; a field 5 present and empty is malformed.

**After the phrase is exposed**, the root replaces itself with a new
phrase's root, whose recovery public key takes effect at once, then appends
`set_encryption_key` with a fresh key whose recovery wraps use it. Whoever
held the old phrase can still read what was encrypted before. That is the
physics rule. They cannot read anything after.

### What recovery cannot do

These are the limits, stated plainly:

- **A colluding majority of current guardians can do anything** to the
  identity. They are the person's court.
- **A guardian's keys are that guardian's vote.** A thief who steals a
  guardian's phrase or device can confirm in that guardian's name, with
  parents from before the guardian noticed. A majority of guardians is still
  needed. The five words do not stop them: they are a check the guardian's
  software shows an honest guardian, and a thief who makes the `recover`
  reads its words from their own device. So after a recovery by guardians,
  or the removal of a lost device, software MUST tell the person whom they
  guard, from the guardian personas in their account that are not burned,
  on the device that recovered or removed the lost one, which alone knows
  the device was lost (the log does not say why a device was removed,
  [D259](../decisions.md#d259-only-the-device-that-recovers-or-removes-tells)):
  "Your lost device held what you need to guard Ana and Ben. Tell them, so
  they can make you their guardian again." It sends nothing itself. A change
  of guardians that names them again asks them for a fresh persona and
  burns the old one ([D247](../decisions.md#d247-after-a-loss-software-tells-the-person-whom-they-guard)).
- **Without guardians, two holders of the phrase freeze the identity.**
  Nothing can tell them apart, and no one stands above them.
- **Guardians who decide both ways freeze it.** So do former guardians
  acting together on a policy they replaced.

A frozen identity is not recovered. Its owner starts a new identity, and
each contact recognizes the new one in person
([later.md](../later.md#starting-over)). That is slow on purpose: anything
faster would work for a thief too.

## Personas

A **persona** is an identity a person holds for one purpose
([D78](../decisions.md#d78-a-person-may-hold-personas-identities-kept-in-their-account-for-one-purpose)): guarding one person, an agent that acts for
them, a helper in a recovery. It is an identity like any other, with its
own genesis, log and keys, and nothing in it names the person who holds
it. Others see an identity and what it does, as with any identity.

- **Its keys come back with the person's.** Its root, and its recovery key
  pair, are made from 32 bytes of entropy, as a
  [recovery phrase's](#recovery-phrase) are, so the entropy brings back
  both ([D265](../decisions.md#d265-a-personas-entropy-makes-its-recovery-key-too)), and the
  person's account keeps them in a persona node
  ([profiles.md](profiles.md#account)), so the person's devices all hold
  it, and a person restored by any means gets their personas back. It
  needs no guardians and no sheet of its own: its policy names none. Each
  of the person's devices that acts as it adds a key of its own, at admin power, to the
  persona's log, signed by the persona's root
  ([D266](../decisions.md#d266-a-personas-devices-are-admins)). When the
  person's log removes one of their devices, it stops acting as their
  personas. Its key stays in each persona's log: the device holds the
  persona's entropy, and so its root, so removing the key would protect
  nothing; telling the people one guards to renew one
  ([D247](../decisions.md#d247-after-a-loss-software-tells-the-person-whom-they-guard))
  is the answer ([D279](../decisions.md#d279-a-removed-devices-persona-key-stays)).
- **It shares nothing with the person's identity that its purpose does not
  need**: not their keys, hosts, reach nodes, presence secret or spaces.
  Its devices advertise nothing for it, and it is in no space but those its
  purpose makes and an account of its own, held by the devices that act as
  it and shared with nobody. The person's own devices carry the persona's
  log, its account and the spaces its purpose makes between them, each
  under its own label, over the sessions they already have with each
  other, as they carry a contact's log. Each holds the persona's spaces as
  sets it cannot open, among its own, and gives each to the persona's
  service on it where the persona's keys open it
  ([D278](../decisions.md#d278-readings-from-node-round-1217a)). A persona's devices need no other
  way to find each other, and nothing of it is seen outside the person's
  devices ([D274](../decisions.md#d274-a-personas-devices-meet-over-the-persons-own-sessions)). An agent says whose it is where it is added
  ([apps.md](apps.md#agents-normative-where-marked)); a guardian's persona
  says nothing.
- **It can be burned.** When its purpose is over, the person's devices
  mark it burned in the account, stop acting as it, drop what they held
  for others through it, and leave its spaces ([D272](../decisions.md#d272-readings-from-node-round-1216f)).
  A device that cannot tell which sets it holds were that persona's keeps
  them until the person removes the device ([D278](../decisions.md#d278-readings-from-node-round-1217a)).
  Its id is never used again; its keys may be dropped.
- **Software shows personas** among the person's own things, as "Yours,
  for" their purpose, never as contacts, and never in the
  [one folder](profiles.md#one-folder-for-everything-guidance).

A device that has no account yet, such as a new device in a
[recovery](#how-guardians-act), holds a persona alone, in its own storage,
and drops it when the purpose is over: there is nothing to keep it in, and
nothing of it worth keeping.

Making it hard to tell that two personas, or a persona and its holder,
belong together is not a goal, and neither is making it easy: a person
may use them as they like.

## Distribution

An identity's log is synced, as a set of signed objects, with:

- its own devices;
- every identity it has a relationship with;
- every identity it shares a space with ([spaces.md](spaces.md#holding-a-space));
- its hosts;
- its guardians, and the identities it guards.

It is synced with [sync.md](sync.md), using the set label
`BLAKE3("identity log" || identity id)`. When two devices open a session,
each reconciles the other's identity log first. This is how revocations
spread. No directory or server is involved.

Devices MUST verify every entry's signature and evaluate the log before
trusting any key in it.

A log is not secret from anyone it is synced with. They see how many keys
the identity has and their powers, how many guardians it has and the
threshold, and the shape of its history. They do not see device names,
which are not in the log, or who the guardians are
([Hidden guardians](#hidden-guardians)).

Confirmations live in guardians' logs, which a verifier would otherwise not
know to fetch. Guardian software therefore delivers each `endorse` and
`confirm`, with the guardian's log up to it, to the guarded identity's
devices, which add those entries to the set synced under the identity's
label, and so give them to its hosts. A verifier receives them with the
log, and learns who a guardian is only from a guardian that has acted.

Under an identity's label a device keeps another identity's entries only as
the causal past of an `endorse` or `confirm` that names a decision in that
log and opens a commitment of its policy. It holds back others, a bounded
number, until such an act arrives, and neither stores nor serves them
meanwhile.

## Display names

Identities have no global names. Each person keeps **petnames**, their own
labels for the identities they know, in their account space
([profiles.md](profiles.md)). An identity may suggest a name for itself in
its profile space, and suggests one with every invitation; an
introduction passes it on, beside any name the introducer gives, each
with who claims it ([contact.md](contact.md#introductions)). Software MUST show the
user's own petname when one exists, and mark any suggested name as theirs,
not the user's. A person may clear a petname, and then sees what the other
suggests, as it changes. Pictures follow the same rule.

**A name that travels is at most 256 bytes** of UTF-8: the name an identity
suggests for itself, wherever it goes (its self node, a `hello`, an
invitation, pairing, an introduction's report of it), a device's name, and
a name an introducer or an admin gives. A longer one is malformed, and is
never cut short to fit: in a space, the op that holds it in a node
[violates the profile](state.md#operations), so its entry is not accepted
for state, as a whole. The
[fields it is true of](profiles.md#shared-rules-normative) are listed with
the profiles
([D198](../decisions.md#d198-seven-readings-confirmed-and-names-in-a-space-are-strict), [D203](../decisions.md#d203-five-readings-from-the-third-node-round)). That holds about 85 characters of the scripts that
take three bytes each, and 256 of Latin letters. Software may shorten a
name when showing it, at a character boundary; that is display only.
Petnames never travel and have no bound
([D181](../decisions.md#d181-a-name-that-travels-is-at-most-256-bytes)).
