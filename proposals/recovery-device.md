# Proposal: words only, a recovery device, and proving the words first

**Taken up in part, 2026-12-22.** The words work with any contact's help
([D341](../decisions.md#d341-the-words-work-with-any-contacts-help)), by an
invitation rather than a temporary identity, and the sheet keeps a host's
address as a convenience. The recovery device itself (section 2) is still
only proposed.

**Draft, 2026-12-06. Not normative.** Written for the author from his
answers of 2026-12-05 to the fresh-start notes' question 6 and the two
agreements after it ([fresh-start-notes.md](fresh-start-notes.md)). It
touches the open recovery review
(an internal review of 2026-12-03, not published), so
nothing in [spec/](../spec/) changes, and no decision is recorded, until
the author has read it. Where the current text contradicts what was
agreed, or the agreement needs more than it says, section 7 says so rather
than smoothing it over.

## What was agreed

- **The words are all a person writes down.** The sheet's host, and the
  form of its key, leave the specification. A restore takes the words and
  any device that holds the person's log: their own, or a contact's.
- **A recovery device**, the author's: a device that does not physically
  exist, whose keys the log holds sealed to the recovery public key,
  beside the recovery wraps. The words open it, and the new device then
  *is* a device the log already names: hosts, own devices and contacts take
  it through the ordinary session, and as an admin it adds the new device.
  `prove`, and the host's handshake without a secret, go. The root takes
  no part in a restore.
- **Three rules.** Sealed like the recovery wraps. Used once: the restored
  device adds itself, retires the recovery device, and seals a fresh one.
  Seen at once: any session or entry from it means the words were used,
  and devices and hosts say so. Own software leaves it out of the devices
  list.
- **The words are proved before anything is sent.** The new device, under
  a temporary identity (the guardian route's helper), sends the recovery
  public key its words give, or its hash. The contact's device seals a
  random value to it if a log it holds names that key, and to a random key
  if none does, so that the two answers look alike. The new device opens it
  and returns it, bound to the session. Only then does the contact's device
  send the person's identity log and their hosts' endpoints and static
  keys, and tell the person's devices that the words were used to ask. It
  never sends its delivery tokens or the presence secret it was given.

## What it is for

- **R19**, recover after losing every device, with the words alone: no
  sheet to keep current, and no host needed for it. The review's F3 found
  that the sheet path needs the person's own storage host; this one needs
  a device that holds the log and can be reached (section 7.6).
- **R20**, when someone else holds the person's words, it is noticed and
  said. The review's F2 found that only software holding the root notices
  a thief, while the person types the words. Here every use of the words
  to restore is a session or an entry of one key that everyone holding the
  log can recognise (section 7.5 says what it does not cover).

## 1. The words are all a person writes down

The 24 words give the root key and the recovery key pair, as
[identity.md](../spec/identity.md#recovery-phrase) has them; nothing
changes there. The recovery sheet holds the words and nothing else. Its
host's address and static key, the rule that software keeps the sheet's
host current, and the lower-case Crockford base 32 form of the key with
its 3-byte check ([hosts.md](../spec/hosts.md#restore)) go. A printed
sheet is the software's, and the specification says nothing of its
layout.

## 2. The recovery device

A **recovery device** is a device key of the identity, at admin power,
with a link key, whose private keys no device keeps. They are in the log,
sealed to the recovery public key of the root, and only the words open
them.

**Where.** `add_key` gains a field:

| Op | Field added |
|---|---|
| 1 `add_key` | 7: recovery device: [`seal`](../spec/crypto.md#sealing) of the added key's private signing key followed by its link key's private material, to the recovery public key of the root in effect in the entry's causal past, with context `"recovery device" \|\| identity id` |

- An `add_key` with field 7 adds a recovery device. Field 7 is allowed only
  with power 2 and a link key; an `add_key` that carries it otherwise is
  not written as its table says. The plaintext is the 32-byte private
  signing key, then the 96 bytes of link key material in the order
  [crypto.md](../spec/crypto.md#hybrid-public-keys) gives, 128 bytes; the
  sealed record is 1,274 bytes encoded (computed).
- In the genesis, the recovery public key is the genesis root's (`add_key`
  field 6), and the context ends in the genesis root key, as for anything
  the genesis seals ([identity.md](../spec/identity.md#operations)). So
  the genesis can add the first recovery device, signed by the root, beside
  the first admin.
- The proof of possession (field 5) is made as for any device, by the
  device that makes the key, which then seals the private keys and forgets
  them.
- Nobody but the holder of the words can check the seal, as with a
  recovery wrap ([identity.md](../spec/identity.md#the-identity-encryption-key)).
  Software that holds the words, while the person enters them, opens the
  seal of the recovery device in effect and checks it, and tells the person
  if it is wrong.
- The log marks the recovery device for everyone who holds it: hosts,
  contacts and co-members can all tell which key it is. That is what lets
  them see it used (rule 3).

**The three rules.**

1. **Sealed like the recovery wraps.** To the recovery public key of the
   root in effect, and to nothing else. When the root replaces itself with
   a new phrase, the recovery device sealed to the old recovery key is
   retired and a fresh one sealed to the new, as the encryption key is
   ([identity.md](../spec/identity.md#data-recovery), "After the phrase is
   exposed").
2. **Used once.** The new device, holding the recovery device's keys,
   writes one entry that adds the new device's own key as an admin. Then,
   as itself, the restored device retires the recovery device
   (`remove_key`), adds a fresh one, and, since a key was removed, writes
   `set_encryption_key` with a fresh key. Section 7.1 says what the power
   ladder does to this.
3. **Seen at once.** A session from the recovery device, or an identity
   entry signed by it, means the words were used. A device of the person,
   a host serving them, and a contact that sees one says so: the person's
   own devices to the person ("Your recovery words were used to add a
   device"), a contact's to its person. How a host says
   it is open (section 8).

**Own software leaves it out** of the devices it lists to its person: it
writes no device node in the account for it
([profiles.md](../spec/profiles.md#account)), and the local interface's
`devices` does not show it. Every admin still wraps the encryption key for
it, as for any admin key, so that it opens the account once restored.

## 3. Prove first: a restore through a contact

The new device reaches a device that holds the person's log. That is a
contact's, usually; section 7.6 says why. A contact's device answers no
unknown key ([link.md](../spec/link.md#silence)), so the two meet by an
[invitation](../spec/contact.md#invitations), as a helper meets a guardian
([identity.md](../spec/identity.md#how-guardians-act)): the contact's
device makes one and the person takes it up on the new device, or the
other way round where the two are on one network.

1. **A helper.** The new device makes a helper, a persona of its own, as
   the guardian route does, and takes up the invitation as the helper.
   Nothing names the person yet.
2. **Ask.** The helper sends `ask`, with the fingerprint of the recovery
   public key its words give.
3. **Challenge.** The contact's device looks, among the logs it holds, for
   one whose root in effect has a recovery public key of that fingerprint.
   It draws 32 random bytes, and sends `challenge`, holding them sealed
   with context `"restore" || h`, where `h` is the session's handshake
   hash: to that key if it found one, and to a hybrid key it makes for
   this and forgets if it did not. The two look alike, so the helper learns
   nothing of whether the contact knows the person, and neither does anyone
   who holds the words of someone the contact does not know.
4. **Answer.** The helper opens it, with the recovery private key and its
   own session's `h`, and sends the 32 bytes back as `answer`. The seal's
   context binds the challenge to this session: one passed on to another
   session does not open there.
5. **Only then** does the contact's device, if the answer matches what it
   sealed to a key it found, let the session read the person's identity
   log, on the sync service as any log is, and send `hosts`: for each host
   the person's reach node in the relationship the two share names, its
   endpoints and static key. It sends no delivery token, and not the
   presence secret: those are the contact's, given to it, and the restored
   device, as the recovery device, needs neither. It then tells the
   person's devices that the words were used to ask (how is open,
   section 8). An answer that does not match, or none, ends the session
   silently, as a challenge to a random key always does.

New messages on the `contact` service:

| Op | Message | Sent by |
|---|---|---|
| 4 | ask: `{0: 4, 1: fingerprint of a recovery public key (32)}` | the helper |
| 5 | challenge: `{0: 5, 1: sealed record}` | the contact's device |
| 6 | answer: `{0: 6, 1: bytes(32)}` | the helper |
| 7 | hosts: `{0: 7, 1: identity id, 2: list of {1: endpoints, 2: static X25519 key}}` | the contact's device |

`ask` carries the fingerprint, not the key: the contact's device seals to
the key in the log it holds, and the key itself would add nothing. The
author's text allows either; this is the writer's choice.

## 4. A restore, step by step

What hosts.md's [Restore](../spec/hosts.md#restore) would say:

1. The new device recreates the root key and the recovery key pair from
   the words, and makes its own device key and link key.
2. It reaches a device that holds the person's log and proves the words
   (section 3), and gets the log and the hosts' endpoints and static keys.
3. It opens the recovery device in effect (`add_key` field 7) with the
   recovery private key, and from then on speaks as the recovery device:
   an ordinary session, with a `device proof`, to the person's hosts and
   own devices, which take it as one of the person's devices.
4. As the recovery device it appends an entry that adds the new device's
   key as an admin, with its proof of possession, and sends it to the
   hosts with `objects`.
5. As itself, it opens the encryption key, from the recovery device's wrap
   or the latest recovery wrap, lists the labels at a storage host, and
   opens each set until it finds the account. The account records
   everything else.
6. It retires the recovery device, adds a fresh one, and writes
   `set_encryption_key` (rule 2).

## 5. What it adds and removes

| | Added | Removed |
|---|---|---|
| identity ops and fields | `add_key` field 7, recovery device | |
| seal contexts | `"recovery device" \|\| identity id` (stored); `"restore" \|\| h` (wire) | |
| contact service | ops 4 `ask`, 5 `challenge`, 6 `answer`, 7 `hosts` | |
| storage service | | op 5 `prove`, retired ([hosts.md](../spec/hosts.md#storage)) |
| link | | the restore case: a host accepting a handshake with no secret, and no ML-KEM ciphertext, from an unknown key, for the rekey and `prove` only ([link.md](../spec/link.md#keys), handshake step 3, [Silence](../spec/link.md#silence), [Identity binding](../spec/link.md#identity-binding)) |
| signed texts | | `"cardinal restore"`, which `prove` signed |
| records beside spaces | | the recovery sheet's host and the form of its key ([evolution.md](../spec/evolution.md#what-the-base-holds), "the recovery sheet's form") |

`add_key` field 7 is stored, so it is base. The contact messages are wire.

## 6. What it would change, file by file

- **[identity.md](../spec/identity.md)**: `add_key` field 7 in the table of
  [Operations](../spec/identity.md#operations), and that a recovery device
  is admin with a link key; a section **The recovery device**, after
  [Recovery phrase](../spec/identity.md#recovery-phrase), with section 2's
  rules; in Recovery phrase, that entering the words opens the recovery
  device; in [Data recovery](../spec/identity.md#data-recovery), "as a
  device restored from the phrase does" stays, pointing at the new
  restore. The "Owed before the freeze" of
  [What a recovery does](../spec/identity.md#what-a-recovery-does) is
  untouched: this is a restore, not a recovery by guardians.
- **[hosts.md](../spec/hosts.md)**: [Restore](../spec/hosts.md#restore)
  rewritten as section 4, with no sheet; storage op 5 retired; "not on the
  recovery sheet" in
  [A device that can be reached names itself](../spec/hosts.md#a-device-that-can-be-reached-names-itself)
  goes; a host that sees a session from a recovery device says so
  (section 8).
- **[link.md](../spec/link.md)**: the restore case leaves Keys, handshake
  step 3, Silence and Identity binding. Whether a handshake without an
  ML-KEM ciphertext stays for a host under a grant is section 7.3.
- **[contact.md](../spec/contact.md)**: ops 4 to 7, and a section on
  proving the words; and step 3 of
  [Accepting](../spec/contact.md#accepting), which lets an invitation
  session read only the responder's own log, gains the person's log once
  the words are proved (section 7.4).
- **[crypto.md](../spec/crypto.md)**: nothing in its tables; the two seal
  contexts are named where they are used.
- **[profiles.md](../spec/profiles.md)**: "found under the person's own
  labels when it was restored" stays; "at the host printed on the person's
  recovery sheet" goes; no device node for a recovery device.
- **[evolution.md](../spec/evolution.md#what-the-base-holds)**: "the
  recovery sheet's form" leaves the row of records beside spaces.
- Outside spec/: [interface.md](../interface.md) loses `recovery-sheet`'s
  `hosts` and the restore points on the sheet in `status`;
  [experience.md](../experience.md)'s sheet holds the 24 words only;
  [requirements.md](../requirements.md)'s note under R19 and R20 speaks of
  the words, not a sheet. The sheet's vector already left the owed list
  ([D133](../decisions.md#d133-test-vectors-are-strict-json-for-test-programs-only)).

## 7. Where the current text contradicts it, or it needs more

1. **An admin cannot remove an admin.** The recovery device is an admin,
   since it must add the new device, and "no key can remove a key of equal
   power" ([identity.md](../spec/identity.md#keys-and-powers)): an admin
   removes device keys only. So the restored device, an admin, cannot
   retire the recovery device as rule 2 says, and the root, which can,
   takes no part. Options: a rule that any admin may remove a recovery
   device (a stolen admin could then remove it, and seal none, until the
   person notices); the recovery device's own entry removing itself beside
   its `add_key`, which today's revocation rules would need to allow; or
   the root, after all. Not decided here.
2. **The lost devices stay.** For the same reason, the restored device
   cannot remove the person's lost admins; it can remove their device
   keys. Today the root that restores can. Either the words' root does it,
   which the person is asked for at the end of a restore, or they stay in
   effect.
3. **A host under a grant.** A host that is the person's own device is
   named in the log by its whole link key, and the ordinary handshake
   reaches it. A host of another identity, under a grant, is named in a
   reach node by its X25519 key alone
   ([profiles.md](../spec/profiles.md#reach)); its whole link key is in the
   grant (field 8), and the grant is in the account, which is what the
   new device is trying to reach. Without the ML-KEM key the initiation
   carries no ciphertext, and [link.md](../spec/link.md#handshake) then
   requires a secret, which the recovery device has none of: tokens are
   what the restored device must not be given. So either a handshake with
   no ciphertext and no secret stays, for a known owner key toward a host,
   relying on the rekey as the restore case does today; or a restore
   reaches the person's own devices and hosts first; or `hosts` also
   carries the grant's link key, which the contact does not have.
4. **An invitation session reads only the responder's own log**
   ([contact.md](../spec/contact.md#accepting), step 3). Proving the words
   lets it read the person's log too, and reaches nothing else. And an
   invitation makes a relationship, or reaches one again; here none is
   made, since the helper is nobody's contact. Whether the invitation says
   so (a field, as field 9 does for a guardian) or the `ask` does is open.
5. **The words also give the root.** Rule 3 sees the recovery device. A
   thief with the words can still sign with the root, and an entry signed
   by the root is marked by nothing here: the review's F2 for root
   entries stands. Software could treat every entry the root signs as the
   words used, since the root is offline in normal use; that is for the
   recovery review.
6. **Who can be reached.** Without the sheet's host, a restore needs a
   device that holds the log and that the new device can reach. A
   contact's is reached by an invitation. The person's own surviving
   device is reached by pairing if it has a screen, and then needs no
   restore at all; a host of their own with no screen answers no unknown
   key, and its address is no longer written down. So a person with no
   contacts, the household of use 1 alone, cannot restore from the words.
   The sheet served exactly them.
7. **`recover` field 5.** A recovery public key is `add_key` field 6 of the
   entry that added the root, or `recover` field 5
   ([identity.md](../spec/identity.md#recovery-phrase)); the agreement
   names field 6 only. This proposal takes the root in effect, whichever
   added it, and only it: a phrase already replaced must not get the log
   and the hosts.
8. **The recovery wraps say it twice.** The recovery device is wrapped for
   as any admin is, so its keys open the encryption key; the recovery
   wraps to the recovery public key open the same. Whether one goes is for
   the recovery review; this proposal keeps both.
9. **Guardians are unchanged.** A recovery by guardians keeps no old key,
   hosts included ([D80](../decisions.md#d80-guardians-give-back-the-account-and-a-recovery-keeps-no-old-key)),
   so it removes the recovery device too, and the new root seals a fresh
   one.

## 8. Open, for the recovery review

- **Rotation timing.** When the restored device retires the recovery
  device: at once, which leaves hosts and contacts that did not see the
  session to learn of the restore from the log; or once it has reached
  the hosts it found.
- **How a host notices,** and how it says so to the person's devices: a
  host sees a session from a key the log marks, but has no message today
  that tells owner devices anything.
- **Guardians sharing the same recovery device**: whether the recovery
  device is also sealed to the guardian key, so that a recovery by
  guardians could restore through it rather than a new root.
- **How the contact's device tells the person's devices** that the words
  were used to ask, and whether it asks its own person before it answers
  an `ask`.
- **Section 7's points 1 to 4 and 6.**
