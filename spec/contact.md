# Contact

Status: draft. Normative.

Nothing reaches a person except from identities they have connected with. This
document defines the only ways a connection starts:

1. **Invitation**: a code or link sent by any channel.
2. **Pairing**: a short code exchanged in person, on the same local network
   or over Bluetooth. The same mechanism adds a new device to your own
   identity; the code is typed on an admin device.
3. **Introduction**: a mutual contact vouches, and both sides accept.

Each ends the same way: a session between two devices, an exchange of
identity logs, and a **relationship space** with both identities as its
members ([profiles.md](profiles.md#relationship)).

Consent is two-sided. The inviter consents by issuing the invitation; the
invitee consents by using it. Nothing else creates a relationship.

Messages on the `contact` service are records whose key 0 is an op:

| Op | Message |
|---|---|
| 1 | hello: `{0: 1, 1: identity id, 2: suggested name}` |
| 2 | genesis: `{0: 2, 1: sealed genesis entry of the relationship space}` |
| 3 | done: `{0: 3}` |

Identity logs are exchanged on the `sync` service, as usual.

## Invitations

An invitation is the record:

| Key | Field | Type |
|---|---|---|
| 0 | kind = 6 | uint |
| 1 | inviter identity | bytes(32) |
| 2 | responder static key | bytes(32): X25519 key of the endpoint in field 3 |
| 3 | endpoint | an [endpoint](hosts.md#grants) of one of the inviter's devices |
| 4 | secret | bytes(16) |
| 5 | | retired ([D107](../decisions.md#d107-grants-are-between-identities-with-one-quota-and-tokens-last)) |
| 6 | | retired (uses, [D125](../decisions.md#d125-an-invitation-is-used-once)): an invitation is used once |
| 7 | suggested name | text: the name the inviter suggests for themselves, from their [self node](profiles.md#account) |
| 8 | for | bytes(32): if present, only this identity may use the invitation |
| 9 | recovery of | bytes(32): if present, the invitation is between a [recovery helper](identity.md#how-guardians-act) and a guardian's [persona](identity.md#personas) for this identity |

A new device that does not yet know the id of the identity it recovers puts
32 zero bytes in field 9. The guardian who takes the invitation up names,
from their own contacts, whom it is for, and the new device learns it from
their persona's [proposal](profiles.md#guardians-and-recovery-normative).

An invitation's text form is `cardinal:` followed by the unpadded lowercase
base32 encoding of the record, about 200 characters. A QR code holds the
same string. Operating systems route the `cardinal:` scheme to the installed
software. No web domain is involved, because a domain would be a special
node.

The invitation is small because it carries no ML-KEM key. The handshake
mixes in the invitation secret instead ([link.md](link.md#handshake), step
5), and the session's mandatory post-quantum rekey follows immediately. An
invitation sent over a channel the attacker records is therefore exactly as
secure as that channel. Send invitations the way you would send a house key.

An invitation is used once. The inviter's software keeps each invitation
in the account space ([profiles.md](profiles.md#account)) until it is used,
or until the inviter cancels it, so every device of the inviter can accept
it. A use is recorded as its own node under it, and an invitation that
has one is no longer outstanding. Under partition two devices of the inviter can
each accept it once before either hears of the other, which is the physics
limit; both uses count. To reach several people, the inviter makes one
invitation for each. Expiry is local policy: no clock is trusted but the
inviter's own.

### Accepting

1. The invitee's device connects to the inviter's device at the
   invitation's endpoint.
2. It runs the handshake with an inviter device, using the invitation secret.
   The inviter device accepts the unknown static key because the secret
   matches an outstanding invitation.
3. The invitee sends `device proof` ([link.md](link.md#identity-binding)) if
   it has an identity, and `hello`. If the invitation has a `for` field, the
   inviter checks that the proven identity matches it. Both sides reconcile
   each other's identity logs. Neither side need hold the other's current
   log when the proof arrives, so the identity in it is only a claim: each
   side MUST then check that the other's device is a current device in that
   log, and end the session silently if not. An invitation is a secret that
   anyone holding it can use, and it says nothing about who that is.

   An invitation session MUST reach nothing but the responding side's own log
   for reading, and the relationship space of step 4 once that exists, or,
   between contacts, the one they already share
   ([below](#reaching-a-contact-again)). Each side fetches the other's log
   itself and takes nothing the other pushes. The session reaches no other
   space by what the peer claims, whether the claim names the inviter, a
   contact, or anyone else, and it ends silently if the claimed identity is
   [refused](#who-a-person-knows). A session carries one exchange, however
   many streams ask for one.
4. The inviter's device creates the relationship space, with a genesis entry
   naming both identities as writers and no owner, wrapped for both encryption
   keys, and sends it as `genesis`. The invitee MUST check what it was sent
   before keeping it: a genesis that is valid by the inviter's log, with the
   relationship profile and exactly two `add_member` ops, one
   naming each of these two identities as a writer; and a space it does not
   already hold.
5. Each device sets its [reach node](profiles.md#reach) in the space, to an
   empty list if its person has no host, and the two reconcile the space.
   It does not ask first: the only other member is the contact this
   exchange makes.
   This session may be the only one they ever have: someone
   [through hosts only](#who-a-person-knows) has no other way to learn where
   to reach the other.
6. Each device asks its person for a petname, offering the other's suggested
   name, and records the contact in the account space, with the suggested
   name in field 12. Then `done`. The inviter's device offers instead the
   name its invitation node was meant for (field 3), where it has one, and
   where the other's suggested name differs it shows both, so the person
   sees whom they expected beside whom they reached: "You meant this for
   Bob. They call themselves Thunder." A name meant for is only the
   inviter's expectation: it proves nothing about who used the invitation,
   and an invitation sent to the wrong person reaches the wrong person.

### Reaching a contact again

Where either side's person already has the other as a contact, the session
is the two reaching each other again, not a new relationship
([D109](../decisions.md#d109-reaching-a-contact-again-is-an-invitation)).
Neither side can know the other's records, so the genesis of step 4 carries
the answer, and no message is added:

- **The inviter** that has the other as a contact sends, as `genesis`, the
  genesis entry of the relationship space its contact record names (field
  3), whichever of them made it, and makes no space. One that has not makes
  a space and sends its genesis, as step 4 says.
- **The invitee** that has the other as a contact takes nothing new. If the
  genesis is of the space its record names, there is nothing to take. If it
  is of another space, it answers with the genesis of its own record's
  space, as `genesis`. An inviter that made a space takes that answer as
  below and forgets the space it made, which nobody else holds. An inviter
  that has a contact takes no answer: a device never makes or takes a
  second relationship with someone its person has as a contact, so the
  session ends with nothing made.
- **A side with no contact record** takes the genesis it is given. It MUST
  check it as step 4 checks a genesis (valid by its author's log, the
  relationship profile, exactly two `add_member` ops naming these two
  identities as writers), except that it may already hold the space, as
  after an account was lost or a contact record taken out.

Then each sets its [reach node](profiles.md#reach) in the shared space, as
it would at any time, and the two reconcile it, as in step 5, with each
other's identity logs. A side that had no contact record asks its person
for a petname and records the contact as in step 6; a side that had one
asks nothing. Then `done`, and a device whose person had the other as a
contact tells them: "Reached Ana again." The invitation's use is recorded
as any use is. A genesis that fails the check ends the session with nothing
made, as one that fails step 4 does.

So a device that was recovered, or one whose addresses changed while the
two were apart, reaches an existing contact again by any invitation, sent
by any means. A [refused](#who-a-person-knows) identity is still refused:
its session ends silently at step 3.

### When the inviter is offline

An invitation names one of the inviter's devices, by its endpoint and
static key, and that device answers it, whichever device made it: every
device of the inviter holds the invitation in the account. So software
names the inviter's device most often on and reachable, their own host
where they have one. When it does not answer, the invitee's device tries
again later; nothing is left waiting anywhere
([D107](../decisions.md#d107-grants-are-between-identities-with-one-quota-and-tokens-last)).

## Pairing

Pairing is for two devices in the same place: two people meeting, or one
person adding a device.

1. One device shows a code like `4-anchor-harbor-quick`: a channel number from
   0 to 999 and three words from the BIP-39 English list.
2. That device listens, where its service listens, on a UDP port of its
   own, and advertises the channel: on a local network, where it does
   [local discovery](hosts.md#local-discovery), `_cardinal-pair._udp` by
   multicast DNS, with TXT `c=<channel>`, on that port; over Bluetooth,
   where that is on, a tag anyone can make from the channel number
   ([carriers/ble.md](../carriers/ble.md#finding)). The advertisement says
   only that someone here is pairing on that channel, and nothing of the
   words. The device where the code is typed finds it on either carrier,
   or is given its address, as it must be where either device does no
   local discovery and Bluetooth does not find it; where an attempt over
   Bluetooth fails for the radio rather than for the code, it tries the
   local network.
3. Each attempt starts with the typer sending `{0: 4, 1: r}` and the
   shower answering `{0: 4, 1: r}`, each `r` 16 random bytes new for the
   attempt. The two devices then run CPace (Ristretto255, SHA-512) in
   initiator-responder mode, the typer as initiator, with password = the
   three words joined by single spaces, empty associated data, an empty
   channel identifier, and session identifier =
   `BLAKE3("cardinal 1 pair" || varint(channel) || the shower's r || the
   typer's r)`. No address goes into it: a device does not always know the
   address the other sees, and over Bluetooth it may not know its own.
   Each CPace message is one datagram: `{0: 1, 1: CPace share}`. The result
   is a shared key `K`, the first 32 bytes of CPace's 64-byte ISK.
4. Key confirmation: each side sends `{0: 2, 1: tag}`, with
   `tag = BLAKE3.keyed_hash(K, "cardinal 1 pair confirm" || own share)`.
   The shower sends its tag right after its share. The typer sends its own
   whether or not the shower's was right, so that a wrong code counts
   against the code. A wrong tag ends the attempt, and so does one in which
   no valid tag from the typer follows within 10 seconds. A new attempt
   abandons the one before it, which counts as failed whether or not its
   tags were right. After three failed attempts on a code, the showing
   device invents a new code. An
   attacker therefore gets three guesses against 33 bits, over either
   carrier.
5. The typer, then the shower, sends `{0: 3, 1: nonce (24), 2: ciphertext}`,
   encrypted with XChaCha20-Poly1305 under `derive("pair", K)`, with the
   sender's role as associated data: `"cardinal 1 pair typer"` or
   `"cardinal 1 pair shower"`, so that neither message can be sent back
   to its sender as the other's. The plaintext is:

   | Key | Field |
   |---|---|
   | 1 | identity id, if the sender has one |
   | 2 | device signing key |
   | 3 | full link key |
   | 4 | endpoint |
   | 5 | suggested name |
   | 6 | proof: the [proof of possession](identity.md#operations) for adding this device to the other side's identity, from a device that has no identity yet |
   | 7 | power: the typer's only, when the shower has no identity: the power, 1 device or 2 admin, at which the typer will add it |

   Only a device that has no identity yet makes a proof, and it is always
   the shower, so it has already received the typer's identity id and the
   power. It shows the power to its person, "This phone will be added to
   Ana as a device", and signs for exactly that power. A typer's message to
   such a shower without field 7, or with another value there, ends the
   attempt.
6. The devices open a link session, using `derive("invite", K)` as the
   secret. Both screens show the other side's suggested name.

CPace's key confirmation already proves that both sides typed the same code,
so no further comparison is needed.

Then:

- **Adding your own device.** The new device has no identity. Before the
  code is typed, the admin device's person chooses its power: **device**,
  unless they say this device will stay at home and manage others. The
  admin device sends that power in field 7, and appends to the identity
  log an `add_key` for the new device at that power, with the proof it
  received, and a `wrap` of the current identity encryption key. It sends
  the log. Over Bluetooth the new device knows no address of the admin's,
  so until it has the log it goes on advertising the tag of the code's
  channel, and the admin device, whatever became of the first session,
  finds it by that tag and opens another, until it stops showing the tag.
  Through the key chain
  ([identity.md](identity.md#the-identity-encryption-key)), the new device
  can open every earlier encryption key, and so the account space and every
  other space, and begins to sync. No space needs to change, because spaces
  belong to identities.
- **Meeting a person.** Steps 3 to 6 of [Accepting](#accepting).

## Introductions

Ana and Ben both know Carol. Carol introduces them:

1. In her relationship space with Ben, Carol creates an **introduction** node
   ([profiles.md](profiles.md#relationship)) with fields `1: Carol's
   identity, 2: Ana's identity, 3: Ana's suggested name, 4: a note`.
2. Ben's software shows: "Carol would like you to meet Ana." If Ben accepts,
   his device issues a single-use invitation whose `for` field is Ana's
   identity, and sets it as the node's field 5.
3. Carol's device creates the same introduction, with Ben's invitation and
   the roles swapped, in her relationship space with Ana.
4. Ana's software shows: "Carol introduced you to Ben." If Ana accepts, her
   device uses the invitation.

Either can say no instead, which sets the node's field 7 for Carol to see.
Ana can also ask first: a node of hers in her space with Carol, naming Ben
and the group they share, asks Carol to make the introduction, and Carol's
device answers it with Ben's invitation once he says yes, which Ana's
device then uses, since she asked ([profiles.md](profiles.md#group)).

Because the invitation is bound to Ana's identity, neither Carol nor anyone
else who sees it can use it. Both people consented, and both know who
vouched. If an introducer repeatedly introduces people who turn out to be
unwelcome, that is visible, and people can stop accepting that introducer's
introductions. Reputation lives where it belongs: with people who know each
other.

## Who a person knows

A person knows others in three ways, and software keeps which for every
identity it has seen:

| Who | What the person means | Direct sessions |
|---|---|---|
| **Trusted contact** | I know who this is, and I trust them with information about me | yes, if they also trust me |
| **Contact** | I know who this is, and I do not trust them with information about me | no |
| **Member** | I have been told who this is, as a member of a space we share, and have no other basis | no |

Knowing is meant in the weak sense. Years of dealing with a pseudonym is
knowing that identity, whoever is behind it, and it is how trust in an agent
develops too. A person can be right or wrong to trust someone, and no protocol
can fix that. It can only make it easy for the trust in a person's mind to be
reflected in the cryptography.

- **A person's own.** Nobody else sees which of these someone is to them, and
  it is never sent. It is kept in the account space
  ([profiles.md](profiles.md#account)), and it runs one way: each person
  decides for themselves.
- **A connection takes both.** A device opens link sessions only with the
  person's own devices, their hosts, and trusted contacts. It answers any other
  initiation as it answers a stranger's, with silence, so nobody can tell being
  untrusted from a device being off. The session an invitation opens is the one
  exception, and it ends with `done` unless each trusts the other.
- **How someone was added sets where they start.** An invitation or an
  introduction makes a trusted contact, because ordinary people mostly connect
  to other ordinary people. Either side can choose **through hosts only** when
  sending or answering one, which makes a contact instead.
- **How they met is remembered**: whose invitation, sent how, or who
  introduced them and in which group. If an introducer or a channel proves
  unreliable, everyone who came through it can be found.
- **No introductions** can be set on any identity, whatever else it is: nothing
  reaches this person through them. They cannot introduce anyone, they do not
  [help two devices meet](hosts.md#help-from-a-persons-own-devices), and an
  application that passes things along over several hops stops at them. What
  they write themselves still arrives. It limits the damage someone can do by
  being careless without ending the relationship.
- **Refuse** can be set on any identity too, for someone a person wants nothing
  to do with: no session by any route, any token they hold revoked, no
  introductions, and hidden wherever software lists people. Software MUST warn
  the person if someone adds a refused identity to a space with them. A refusal
  is never sent and cannot be shared, and it cannot take back what was already
  shared. Taking it away shows the person as they were before.
- **All three are remembered**, because impersonation matters in all three. An
  identity is held to its id from the first time it is seen. A contact has the
  petname the person gave it. A member has the name it gave itself, shown as
  that, and the space it was seen in. Software MUST warn when a name matches
  another identity it remembers.
- **People can move between them.** A member becomes a contact by invitation or
  introduction, and a person can change how they regard anyone at any time. None
  of this touches keys.

Where the trust between two people is not enough for robust communication,
they can get better guarantees, with hosts, or build more trust and become
mutuals. [D50](../decisions.md) has the reasons.
