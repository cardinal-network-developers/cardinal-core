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
| 2 | parents | list of bytes(32) | ids of entries this one follows; absent in genesis, otherwise non-empty |
| 3 | ops | list of op records | applied in list order |
| 4 | | | reserved. Identity entries carry no time: it would tell everyone the log is synced with when the person changed their devices |
| 5 | protocol | record | genesis only: the [protocol record](evolution.md#declaring-what-you-speak) this identity speaks, left out for this specification's base once it is frozen, and naming the [zero base](evolution.md#the-base-is-frozen) until then; its base fixes the suite, [suite 1](crypto.md#suite-1) for this specification |

- The **identity id** is the id of the genesis entry.
- The **signer** of an entry is the key of its one signature, and the
  entry's id covers it ([encoding.md](encoding.md#signed-objects)): the same
  body signed by another key is another entry. A `recover` entry is signed
  by the new root key it names; every other entry by a key of the identity
  ([Recovery](#recovery)).
- The **parents** of a new entry SHOULD be all current heads the author
  knows.
- Entries MUST NOT exceed 64 KiB. An entry whose parents are missing is held
  until they arrive.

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
setup.

Every device and admin key has a **link key**, a
[hybrid public key](crypto.md#hybrid-public-keys) used for sessions and for
sealing secrets to that device.

There is no partial device. A device that should see only some data, such as
a shared television or a software agent, is its own identity, added as a
member to the spaces it should see ([spaces.md](spaces.md),
[apps.md](apps.md#agents-normative-where-marked)).

## Operations

Each op is a record whose key `0` is the op number.

| Op | Name | Fields | Signer |
|---|---|---|---|
| 1 | `add_key` | 1: signing key (32); 2: power; 3: link key (device and admin only); 4: reserved; 5: proof; 6: recovery public key (roots only) | see powers |
| 2 | `remove_key` | 1: signing key | see powers |
| 3 | `set_encryption_key` | 1: hybrid public key; 2: list of wraps; 3: recovery wraps; 4: key chain | admin or root |
| 4 | `wrap` | 1: list of wraps | admin or root |
| 5 | `set_recovery` | 1: list of [guardian commitments](#hidden-guardians); 2: threshold; 3: delay in seconds; 4: list of sealed guardian records; 5: guardian public key; 6: recovery wraps of the current encryption key; 7: id of the policy this changes (absent in genesis); 8: controller: the root key that may change this policy, only when it names no guardians (absent in genesis, where the genesis root controls) | see [Guardian decisions](#guardian-decisions) |
| 6 | `recover` | 1: new root key; 2: list of signing keys to keep; 3: link key of the device that will receive shares; 4: id of the policy it acts under; 5: recovery public key of the new root | the new root key |
| 7 | `endorse` | 1: id of a decision in the guarded identity's log; 2: position of the guardian's commitment; 3: its salt | any key of the guardian, in the **guardian's own log** |
| 8 | `confirm` | 1: id of a decision in the guarded identity's log; 2: position of the guardian's commitment; 3: its salt; 4: sealed share (recoveries only) | any key of the guardian, in the **guardian's own log** |
| 9 | `object` | 1: id of a decision | admin or root |
| 10 | `set_protocol` | 1: [protocol record](evolution.md#declaring-what-you-speak) | admin or root; a change of suite only inside a [root replacement](#roots) |

`endorse` and `confirm` are written by guardians about *another* identity,
in their own logs, so that their own revocation rules govern them and every
device of the guardian sees what the guardian has confirmed.

**Proof of possession.** `add_key` field 5 is an Ed25519 signature by the
added signing key over `"cardinal add key 1" || binding || signing key ||
varint(power) || encoding of link key`, where `binding` is the identity id,
or, in the genesis entry, the root key. It proves the device consented to
join this identity with that power, and it stops anyone from listing
someone else's device in their own log, or replaying its consent at another
power. Every `add_key` MUST carry a valid proof, except the genesis root
key's, whose proof is the genesis signature. A root has no link key, so its
proof ends at `varint(power)`.

**An op not written as its table says is allowed to no key**: an `add_key`
without a valid proof, of a device or admin key without a link key, of a
root without a recovery public key, or with a power other than 1, 2 or 3;
an op with a [malformed](crypto.md#hybrid-public-keys) hybrid public key
in any field, such as a link key whose ML-KEM half fails its check;
and an op the table does not define
([evolution.md](evolution.md#anything-new-is-named-by-hash)). Its entry is invalid
but stays in the log, and later entries are judged as usual.

**A key is named once.** An `add_key` of a key already named in the entry's
causal past, by an `add_key` or as a recovery's new root, is invalid, and so
is a `recover` naming such a key as its new root. A device that returns
after removal makes a new key. A key's power is the one its first `add_key`
gives it; if two concurrent entries first name the same key at different
powers, the key never counts.

`add_key` carries no name for the device. Device names belong in the
account space ([profiles.md](profiles.md#account)), which only the person's
own devices read.

A **wrap** is the record `{1: target signing key, 2: fingerprint of the
encryption key, 3: sealed record}`. The sealed record is
[`seal`](crypto.md#sealing) of the encryption private key material to the
target's link key, with context `"identity key" || identity id`.

The genesis entry's id covers what it seals, so a context that ends in the
identity id ends, for whatever the genesis seals, in the genesis root key
instead, as the proof's binding does.

The genesis entry MUST contain `add_key` for one root key, with its
recovery public key, MUST be signed by it, and MUST contain `set_recovery`,
which may name no guardians. It SHOULD also contain `add_key` for the first
device as admin, and `set_encryption_key`. An entry that contains
`set_recovery` after genesis, or `recover`, contains nothing else.

### Roots

An identity has one root key. The set of roots changes in only three ways:

- the genesis entry adds the first root;
- a root **replaces itself**: an entry signed by root `R` whose ops are
  exactly an `add_key` of a new root, with its proof and the new phrase's
  recovery public key, and a `remove_key` of `R`, and at most one
  `set_protocol`, and nothing else. A new phrase, and a new suite, are
  replacements;
- a [recovery](#recovery) in effect.

No entry may add a root in any other way, and no root may remove another.

## Evaluating a log

**Validity and state are pure functions of the set of entries.** Every
device that holds the same causally closed set (every parent of every entry,
and every decision a confirmation names, is in the set) computes the same
result, whatever order the entries arrived in and whatever its clock says.
Local time affects only when software acts, such as when a guardian chooses
to confirm, never what a set of entries means.

The normative rules are the `identity` program in
[model/rules.md](../model/rules.md). It is **stratified**: it works in
layers that follow authority, each layer only adds facts, and a rule may
depend on the *absence* of a fact only if that fact comes from an earlier
layer. A stratified program has exactly one result, and
[model/check.py](../model/check.py) verifies that these rules are
stratified. The layers are:

1. **Powers and guardian decisions**, which depend only on guardians'
   confirmations and on the shape of entries
   ([below](#guardian-decisions)).
2. **Evidence that guardians decided both ways.** Such decisions stay in
   effect, so nothing that arrives later undoes a decision, but they are not
   applied, and they [freeze](#frozen-identities) the identity.
3. **What recoveries remove.**
4. **Roots**, then whether the identity is **contested**.
5. **Admins**, whose entries only roots and recoveries can invalidate.
6. **Devices**, whose entries only admins, roots and recoveries can
   invalidate.
7. **Results**: keys in effect, the current encryption key, and whether the
   identity is **frozen**.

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
  sold or replaced, software uses all current heads, and keeps everything
  the device did. When a device was lost or stolen, software shows the person
  the device's entries in the identity log that other keys have not already
  built on, and picks parents that leave out any the person does not
  recognize.
- **Keys added by a removed key** stay unless the person removes them too.
  Software MUST show them to the person when it writes the removal.

### The identity encryption key

Spaces encrypt to identities, not devices. Each identity therefore has one
**encryption key**, a hybrid key pair whose private part is shared by all of
its device and admin keys through wraps.

- `set_encryption_key` MUST include a wrap for every device and admin key
  effective in the entry's causal past, except keys removed by the same
  entry.
- An admin device that sees an effective key without a wrap of the current
  encryption key SHOULD append a `wrap` op for it.
- After any key is removed, and after any change of guardians takes effect,
  an admin MUST append `set_encryption_key` with a fresh key before the
  identity encrypts anything new.
- If concurrent `set_encryption_key` ops leave more than one current key, the
  one whose entry is last in log order is current. Devices keep every
  private key they have received, so earlier ones still decrypt.
- **Key chain.** Field 4 lists one sealed record per encryption key that is
  current in the entry's causal past: that key's private material,
  [sealed](crypto.md#sealing) to the new public key with context
  `"key chain" || identity id`. Whoever holds the newest private key can
  therefore open every earlier one. A new device needs only a wrap of the
  current key to read every space, however long a space has been idle.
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
a thief who both hold the phrase each replaced it.

While an identity is contested:

- every entry signed by a root in effect waits, except further root
  replacements. Neither side can add or remove keys;
- the current encryption key is the latest one that is an ancestor of every
  root in effect, so neither side can move the identity to a key it chose;
- devices MUST display the identity as contested, and contacts SHOULD NOT
  accept new space memberships from it or rotate spaces to its keys;
- guardian software MUST NOT confirm a change to a policy that names no
  guardians, which would leave the contest with no one to settle it.

A contest ends only by a recovery, which the guardians decide.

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

Freezing is permanent. Adding entries never unfreezes an identity, which the
fuzzer in [model/fuzz.py](../model/fuzz.py) checks. A frozen identity's keys
no longer open sessions. In the spaces it belongs to nothing is undone: what
it wrote stands, writers leave it out when a space's keys next change, and an
owner succeeds the space without it
([spaces.md](spaces.md#a-member-who-can-no-longer-be-trusted)). Software shows
contacts that the identity "can no longer be trusted", and offers the person
and their contacts the slow, manual way forward: a new identity, recognized by
each contact in person ([later.md](../later.md#starting-over)).

A pending recovery is neither contested nor frozen. Software shows it as a
warning, to the person and to their contacts.

## Recovery

### Recovery phrase

The first root key comes from 256 bits of entropy, shown as 24 words from
the BIP-39 English wordlist, with BIP-39's checksum. The root key seed is
`derive("root key", entropy)`, and it is the Ed25519 private key of RFC 8032
(section 5.1.5), from which the key pair follows. BIP-39's PBKDF2 step is not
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
breaks it makes the whole log invalid. The recommended default is 3 of 5
with a delay of seven days.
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

**A guardian acts through a persona** ([D79](../decisions.md)): an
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
  Each guardian counts once, however many of its keys confirm.

  Judging as of the past has a consequence worth stating. A guardian frozen
  later keeps the confirmations it made before, which is what makes a
  recovery final. But a thief holding a guardian's phrase or device can
  still confirm on a branch of the guardian's log that does not show the
  freeze. That is one vote, the same as any stolen guardian device
  ([D31](../decisions.md)). An identity whose guardian is frozen SHOULD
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
  that are concurrent with it, where *n* is the number of guardians and *t*
  the threshold. Guardians following this rule never confirm it afterwards,
  so it can no longer reach its threshold.
- It MUST sync the guardian's own log before confirming, so that a
  guardian's phone and laptop cannot confirm opposite decisions unawares.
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
   need to merge ([D77](../decisions.md)), a [persona](#personas) the new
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
   **every old key is removed, hosts included** ([D80](../decisions.md)).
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
   `BLAKE3("cardinal recovery fingerprint" || field 1 || field 3)`, read
   most significant first as five 11-bit word indexes, as BIP-39 reads
   bits. An endorsement binds nothing. It tells everyone a recovery is wanted.

   Software tells the guardian, in plain words, before they endorse and
   again before they confirm: this gives someone the person's whole
   identity; it is safest done in person; over the phone or a video call,
   go ahead only when sure of the voice and face, and after asking
   something only the person would know; and someone hurrying you is a
   reason to wait.
3. **Wait.** When a threshold of guardians has endorsed, the recovery is
   **pending**. Each guardian's software alerts the person's devices and
   waits the policy's delay, on its own clock, from when it saw the
   threshold. If it has seen an `object` naming the recovery, it waits twice
   the delay. It doubles once, however many objections there are.
4. **Confirm.** After the wait, and after checking the fingerprint again
   with the person, the guardian writes `confirm` in their own log, carrying
   their [share](#data-recovery). A guardian who has changed their mind
   simply does not confirm.

A change of policy is decided the same way, without step 1: guardian
software that sees a `set_recovery` alerts the person's devices, waits the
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

*Owed before the freeze.* What a recovery keeps and what it rejects, as
this section and [model/rules.md](../model/rules.md) have it, is under the
author's recovery review. The formats of recovery are settled for base 1;
these rules, and the guardian and recovery nodes whose meaning rests on
them ([profiles.md](profiles.md#guardians-and-recovery-normative)), are
not yet
([D119](../decisions.md#d119-guardians-are-in-base-1-what-a-recovery-keeps-is-owed)).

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
is the trade ([D79](../decisions.md)): a contact knows the guardians were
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
`{1: i, 2: the 32 polynomial values at x = i}`, as field 3 of its
[guardian record](#hidden-guardians). A guardian whose own encryption key
changes later still opens its record, through its own key chain.

**The account, held by guardians** ([D80](../decisions.md)). The person's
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
leaves fields 5 and 6 empty, and leaves the shares out of the guardian
records.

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
  needed.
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
([D78](../decisions.md)): guarding one person, an agent that acts for
them, a helper in a recovery. It is an identity like any other, with its
own genesis, log and keys, and nothing in it names the person who holds
it. Others see an identity and what it does, as with any identity.

- **Its keys come back with the person's.** Its root is made from 32
  bytes of entropy, as a [recovery phrase's](#recovery-phrase) is, and the
  person's account keeps them in a persona node
  ([profiles.md](profiles.md#account)), so the person's devices all hold
  it, and a person restored by any means gets their personas back. It
  needs no guardians and no sheet of its own: its policy names none. Each
  of the person's devices that acts as it adds a device key of its own to
  the persona's log, signed by the persona's root.
- **It shares nothing with the person's identity that its purpose does not
  need**: not their keys, hosts, reach nodes, presence secret or spaces.
  Its devices advertise nothing for it, and it is in no space but those its
  purpose makes and an account of its own, held by the devices that act as
  it and shared with nobody. An agent says whose it is where it is added
  ([apps.md](apps.md#agents-normative-where-marked)); a guardian's persona
  says nothing.
- **It can be burned.** When its purpose is over, the person's devices
  mark it burned in the account, stop acting as it, and leave its spaces.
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
its profile space, and suggests one with every invitation and
introduction ([profiles.md](profiles.md#account)). Software MUST show the
user's own petname when one exists, and mark any suggested name as theirs,
not the user's. A person may clear a petname, and then sees what the other
suggests, as it changes. Pictures follow the same rule.
