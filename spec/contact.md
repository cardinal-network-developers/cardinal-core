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
| 3 | endpoint | an [endpoint](hosts.md#grants): an inviter device, or a host |
| 4 | secret | bytes(16) |
| 5 | token | bytes(16): registered at the host, if field 3 is a host |
| 6 | uses | uint: default 1 |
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

The inviter's software keeps each invitation in the account space
([profiles.md](profiles.md#account)) until its uses run out, or until the
inviter cancels it, so every device of the inviter can accept it. Each use
is recorded as its own node, so uses on two devices both count; under
partition an invitation can be used a few more times than intended, which
is the physics limit. Expiry is local policy: no clock is trusted but the
inviter's own.

### Accepting

1. The invitee's device reaches the inviter:
   - if the endpoint is an inviter device, it connects directly;
   - if the endpoint is a host, it opens a session with the host using the
     token ([link.md](link.md#handshake), step 5), and uses `rendezvous`
     `connect` with the token. The host returns the static key and observed
     address of each online inviter device. If no direct session completes,
     the invitee relays.
2. It runs the handshake with an inviter device, using the invitation secret.
   The inviter device accepts the unknown static key because the secret
   matches an outstanding invitation.
3. The invitee sends `device proof` ([link.md](link.md#identity-binding)) if
   it has an identity, and `hello`. If the invitation has a `for` field, the
   inviter checks that the proven identity matches it. Both sides reconcile
   each other's identity logs. Neither side held the other's log when the
   proof arrived, so the identity in it is only a claim: each side MUST then
   check that the other's device is a current device in that log, and end the
   session silently if not. An invitation is a secret that anyone holding it
   can use, and it says nothing about who that is.

   An invitation session MUST reach nothing but the responding side's own log
   for reading, and the relationship space of step 4 once that exists. Each
   side fetches the other's log itself and takes nothing the other pushes. The
   session reaches no space by what the peer claims, whether the claim names
   the inviter, a contact, or anyone else, and it ends silently if the claimed
   identity is [refused](#who-a-person-knows), or is already a contact. A
   session carries one exchange, however many streams ask for one.
4. The inviter's device creates the relationship space, with a genesis entry
   naming both identities as writers and no owner, wrapped for both encryption
   keys, and sends it as `genesis`. The invitee MUST check what it was sent
   before keeping it: a genesis that is valid by the inviter's log, with the
   relationship profile, a policy that is not
   [public](spaces.md#public-spaces), and exactly two `add_member` ops, one
   naming each of these two identities as a writer; and a space it does not
   already hold.
   Anyone can seal a genesis to a public key. If the invitation is a
   [front door](#front-door), the inviter's software instead holds the request
   until its person accepts it, and creates the space only then. Until then,
   nothing the requester sends reaches the person except the request itself.
5. Each device sets its [reach node](profiles.md#reach) in the space, to an
   empty list if its person has no host, and the two reconcile the space.
   It does not ask first: the only other member is the contact this
   exchange makes.
   This session may be the only one they ever have: someone
   [through hosts only](#who-a-person-knows) has no other way to learn where
   to reach the other.
6. Each device asks its person for a petname, offering the other's suggested
   name, and records the contact in the account space, with the suggested
   name in field 12. Then `done`.

### When the inviter is offline

The invitee deposits a **join request** at the invitation's host, using the
invitation's token. It is an envelope without an epoch field, encrypted under
`derive("invite", secret)`, whose payload is:

| Key | Field |
|---|---|
| 0 | kind = 8 |
| 1 | invitee identity id |
| 2 | invitee host: endpoint, host static key, and a token for that host |

The inviter's device collects it later and reaches the invitee through the
invitee's host, with that token, exactly as in step 1. It then runs the
handshake as initiator, with the same invitation secret, and the invitee's
device accepts it because the secret matches the invitation it used. Steps 3
to 6 proceed.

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

## Front door

Some people want strangers to be able to reach them: a shop, a doctor, a
public figure. A **front door** is a multi-use invitation, without a `for`
field, published in the person's public space
([profiles.md](profiles.md#public)). Its token has a small quota class, for
example ten deposits per day. When the door is full, it is full. If it
attracts abuse, the owner replaces it. The bound is the owner's choice.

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
  sending or answering one, which makes a contact instead. Someone who comes in
  by a [front door](#front-door) starts as a contact.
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

## Following

Reading someone's public space needs no relationship: the reader pulls, and
nothing is pushed to anyone. A public space is found by its **public
address**: `{0: 10, 1: space id, 2: list of {1: endpoint, 2: host static
key, 3: label}}`, naming hosts that serve it publicly
([hosts.md](hosts.md#public-service)). Its text form is `cardinal:` and the
base32 encoding, like an invitation. Public spaces link to each other by
public address. An address goes on working when its space is
[succeeded](spaces.md#following): the old space's `succeed` carries the
successor's address, and a reader follows it.

Following does not let the followed person, or anyone else, send anything to
the follower.
