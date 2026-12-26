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
| 4 | device: `{0: 4, 1: device key, the whole public key, 2: proof}`: sent only in [pairing](#pairing), by a device that has no identity yet |

Identity logs are exchanged on the `sync` service, as usual.

## Invitations

An invitation is the record:

| Key | Field | Type |
|---|---|---|
| 0 | kind = 6 | uint |
| 1 | inviter identity | bytes(32) |
| 2 | responder static key | bytes(32): X25519 key of the endpoint in field 3 |
| 3 | endpoint | an [endpoint](hosts.md#grants) of one of the inviter's devices, by address: the only one but for those in field 12, and a host name never stands alone ([D142](../decisions.md#d142-addresses-first-dns-is-a-convenience)). It may be absent only beside field 11 ([D344](../decisions.md#d344-readings-from-building-d343)) |
| 4 | secret | bytes(16) |
| 5 | | retired ([D107](../decisions.md#d107-grants-are-between-identities-with-one-quota-and-tokens-last)) |
| 6 | | retired (uses, [D125](../decisions.md#d125-an-invitation-is-used-once)): an invitation is used once |
| 7 | suggested name | text: the name the inviter suggests for themselves, from their [self node](profiles.md#account) |
| 8 | for | bytes(32): if present, only this identity may use the invitation |
| 9 | recovery of | bytes(32): if present, the invitation is between a [recovery helper](identity.md#how-guardians-act) and a guardian's [persona](identity.md#personas) for this identity |
| 10 | restore | bool: true where the invitation is a contact's help for the person field 8 names, who has lost every device ([hosts.md](hosts.md#with-a-contacts-help)); absent otherwise, and 0 is malformed. True with no field 8, or with field 9, is malformed |
| 11 | through | `{1: endpoints, 2: static key, 3: token}`: a host that passes the session on, where field 3's address does not reach, with its X25519 key and a [delivery token](hosts.md#delivery-tokens) made for this invitation alone ([below](#an-invitation-used-from-far-away)); beside field 10, to the device field 2 names and no other ([hosts.md](hosts.md#a-helper-who-is-far-away)); 1 to 4 endpoints, each by address; beside field 9 it is malformed |
| 12 | also | list of 1 to 4 [endpoints](hosts.md#grants), each by address: where else the device of field 3 can be reached, as at its address inside the house where field 3 gives the one outside ([D387](../decisions.md#d387-an-invitation-also-gives-the-address-inside-the-house)). Absent where there is none; malformed when empty, longer than 4, or without field 3 |

**Where else.** Many routers do not lead back in from inside: a device behind
one cannot reach its own network's outside address. So an invitation that names
a device at an address outside SHOULD also give, in field 12, the address it has
inside, where the device that makes the invitation knows it. Whoever uses the
invitation tries the endpoints of both fields and goes on with the first
session that opens. It SHOULD give those of field 12 a moment before it tries
field 3 as well, so that the device is not asked for two sessions at once. An
address the person gave by hand is the only one, and field 12 is left out.
Where it says nothing useful, as for someone far away, the invitation works as
one without it.

A new device that does not yet know the id of the identity it recovers puts
32 zero bytes in field 9. The guardian who takes the invitation up names,
from their own contacts, whom it is for, and the new device learns it from
their persona's [proposal](profiles.md#guardians-and-recovery-normative).

An invitation's text form is `cardinal:` followed by the unpadded lowercase
base32 encoding of the record, about 200 characters. A reader also takes
it in upper case, as a QR code's alphanumeric mode carries it, and with
white space around it; nothing else ([D168](../decisions.md#d168-twelve-wire-readings)). A QR code holds the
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
invitation for each. An invitation may also be written in a space the
inviter shares with someone who is not their contact, as an
[invitation node](profiles.md#shared-rules-normative) for that member alone. The
member's devices find it by opening the invitation nodes of the spaces
they share, and take only one whose inviter wrote it and whose field 8
names them. Of several from one inviter, only the newest counts. Using it
is accepting it as above; each side records `met` with field 3 naming the
space. Once it is used or cancelled, the inviter's devices delete the
node. Expiry is local policy: no clock is trusted but the inviter's own.

### An invitation used from far away

Ana sends Bo an invitation by text. Her phone and his are both behind
routers, so his cannot reach hers by an address. A host her phone is in
session with passes the session on
([D348](../decisions.md#d348-an-invitation-works-from-far-away)), by the
[rendezvous](hosts.md#rendezvous) and [relay](hosts.md#relay) that every host
gives. An invitation that [helps a contact come
back](hosts.md#a-helper-who-is-far-away) says its own way of doing this.

1. **The invitation names a host** only where none of the inviter's own
   devices can be reached from outside; one that can is named in field 3 and
   accepts by itself, as any device of the inviter's may. The host is a
   contact's [serving device](hosts.md#hosting-a-contact) that can be reached
   from outside, that relays, and that the device making the invitation is in
   session with. That is a friend's address, so the person agrees to it by
   hand for whoever they send this to, once for each invitation
   ([D328](../decisions.md#d328-a-friends-hosting-device-serves-the-hosted-persons-network)).
   Software asks when the invitation is made, and says plainly that without
   it the two have to be near each other. The device makes a fresh token,
   registers it at the host, and puts the host in field 11. With no such host,
   field 11 is left out, and software says that the invitation works only
   nearby.
2. **The invitee tries the near way first**, field 3 and Bluetooth. Where
   neither has answered within a few seconds, it also opens a session with the
   host by the token, with an empty `device claim`, and asks `connect` with
   the token. Where it is in session with that host already, a friend of both
   people, it asks on that session
   ([D351](../decisions.md#d351-readings-from-building-d346-to-d348)). The
   first way to answer is used.
3. **A device of the inviter's agrees**, in `answer`, while the invitation is
   neither used nor cancelled, and sets field 3: through this host alone. Any
   of them may, since the account holds the invitation and its token. The host
   replies with the static key of each that agreed, and with no address:
   whoever comes has proved nothing yet.
4. **The two meet through the relay.** The invitee asks `relay` for one of
   those keys, in the request's field 3, and runs the invitation's handshake
   with it through the channel, whatever key field 2 gives. A host that gave a
   key of its own gets nowhere: it was never told the invitation's secret.
   From there every step of [Accepting](#accepting) is the same. Neither side
   looks for a direct path in this session. Afterwards their devices find each
   other as any contacts' do.
5. **Nobody may be awake.** A phone asleep is in session with no host, and the
   host then names no key. The invitee's software says that it is waiting for
   Ana, and tries again now and then until it gets through or its person stops
   it.
6. **The token ends with the invitation.** When it is cancelled, or once its
   session has closed after it was used, and at most an hour after the use, a
   device of the inviter's revokes it; one that was not in that session, an
   hour after it learns of the use. An envelope left under it is
   acknowledged and never opened.

What the relay carries counts against the quota, as for any token, and a host
with none left refuses as it does
[there](hosts.md#a-helper-who-is-far-away).

An invitation with field 9 names no host: it is between a guardian's
[persona](identity.md#personas) and a recovery helper, and the guardian's own
friend's host would say whose persona it is.

### Accepting

1. The invitee's device connects to the inviter's device at the
   invitation's endpoint, or [through a
   host](#an-invitation-used-from-far-away).
2. It runs the handshake with an inviter device, using the invitation secret.
   The inviter device accepts the unknown static key because the secret
   matches an outstanding invitation.
3. The exchange is one stream on the `contact` service, which the invitee
   opens: `hello`, `genesis` and `done` all go on it, each way.
   The invitee sends `device claim` ([link.md](link.md#identity-binding)) if
   it has an identity, and `hello`. If the invitation has a `for` field, the
   inviter checks that the claimed identity matches it. Both sides reconcile
   each other's identity logs, each fetching the other's before it sends
   `hello` or `genesis` ([D168](../decisions.md#d168-twelve-wire-readings)). Neither side need hold the other's current
   log when the proof arrives, so the identity in it is only a claim: each
   side MUST then check that the other's device is a current device in that
   log, and end the session silently if not. An invitation is a secret that
   anyone holding it can use, and it says nothing about who that is.

   **A known limit.** The log is fetched from the other side itself, so a
   device its person removed, a stolen phone, can show a stranger a copy
   from before its removal and pass as itself. Nothing offline can tell.
   So software checks the other's log again from anyone else it can, the
   hosts its reach node names, the person's other devices, any contact
   who holds it, and once a removal of the device it met arrives, it
   treats that relationship as made by a device no longer theirs and tells
   its person so: "Ana's devices say the one you met was removed"
   ([D178](../decisions.md#d178-a-removed-device-can-pass-as-itself-to-a-stranger-once)).
   Nothing more is undone: the relationship's genesis, signed by a key
   since removed and kept by nobody, stops counting by the
   [authors rule](spaces.md#authors) as any such entry does. The contact
   stays, marked, until the two reach each other again by a new
   invitation, which makes a fresh relationship that its record then
   names, and clears the mark
   ([D199](../decisions.md#d199-two-interface-outlets-a-removed-device-met-and-recovery-words-written)).

   But for one that [helps a contact come back](hosts.md#with-a-contacts-help),
   which first serves that contact's log, an invitation session MUST reach
   nothing but the responding side's own log for reading, and the
   relationship space of step 4 once that exists, or,
   between contacts, the one they already share
   ([below](#reaching-a-contact-again)). Each side fetches the other's log
   itself and takes nothing the other pushes unasked: what it asks to have
   pushed as it reconciles ([sync.md](sync.md#push)) it takes. The session reaches no other
   space by what the peer claims, whether the claim names the inviter, a
   contact, or anyone else, and it ends silently if the claimed identity is
   [refused](#who-a-person-knows). A session carries one exchange, however
   many streams ask for one.

   A side that has no contact record for the other, and finds once it holds
   the other's log that the other is
   [contested](identity.md#contested-identities) or
   [frozen](identity.md#frozen-identities), MUST end the session silently
   too, with nothing made and the use not counted: the inviter before it
   sends a genesis, the invitee before it sends `done`
   ([D139](../decisions.md#d139-contested-and-frozen-senders-are-refused-silently)).
   It tells its own person why. Each side has the other's log by then, and keeps it.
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
   name in field 12. Then `done`: the invitee sends it, and the inviter
   sends its own once it has taken the answer, and then ends the session
   unless each trusts the other. The inviter's device offers instead the
   name its invitation node was meant for (field 3), where it has one, and
   where the other's suggested name differs it shows both, so the person
   sees whom they expected beside whom they reached: "You meant this for
   Bob. They call themselves Thunder." A name meant for is only the
   inviter's expectation: it proves nothing about who used the invitation,
   and an invitation sent to the wrong person reaches the wrong person.
   It is a petname the person already gave, so it becomes the contact's
   petname, unless the person drops it on seeing whom they reached; then
   it is gone, and nothing else keeps it.
   Offering a name is not choosing it: the petname is only what the
   person gives or takes up themselves. A person who gives none gets none
   (field 2 written empty), and software then shows the other by the name
   they give themselves, marked as theirs
   ([D141](../decisions.md#d141-three-sources-of-a-name-and-what-the-same-name-warning-compares)).

### Reaching a contact again

Where either side's person already has the other as a contact, the session
is the two reaching each other again, not a new relationship
([D109](../decisions.md#d109-reaching-a-contact-again-is-an-invitation)).
Neither side can know the other's records, so the genesis of step 4 carries
the answer, and no message is added:

- **A relationship that no longer counts.** A side whose contact record
  names a relationship whose genesis no longer counts, made by a device
  since removed and kept by nobody
  ([Accepting](#accepting), [D199](../decisions.md#d199-two-interface-outlets-a-removed-device-met-and-recovery-words-written)),
  goes on below as a side with no contact record: the session makes a
  fresh relationship, its record then names it, and the mark that the
  device met was removed is cleared
  ([D203](../decisions.md#d203-five-readings-from-the-third-node-round)).
- **A relationship that no longer counts because the other recovered.**
  Where the genesis no longer counts only because the other lost every
  device, and a [recovery by guardians](identity.md#what-a-recovery-does)
  or a [return by their words](hosts.md#with-a-contacts-help) removed the
  key that made it, the side that has the other as a contact does not go on
  as one with no record: it sends, or answers with, that genesis, as
  below. The recovered side takes it, as a side that may already hold the
  space, and fetches the space from the other. Like any space its account
  lists, it keeps the genesis at once
  ([The genesis and the members first](spaces.md#after-a-loss-the-person-reviews-each-space)),
  which makes the relationship count again for both, and the two go on in
  the same conversation, writing in it as before. The recovered person's
  old messages in it are [reviewed](spaces.md#after-a-loss-the-person-reviews-each-space)
  as all the removed keys' work is, shown marked until then
  ([D269](../decisions.md#d269-a-recovered-relationship-counts-again-at-once)).
  ([D253](../decisions.md#d253-reaching-a-recovered-contact-again-brings-back-the-old-conversation)).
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
  second relationship with someone its person has as a contact, but to
  [move it](#moving-a-relationship), so the session ends with nothing
  made.
- **A side with no contact record** takes the genesis it is given. It MUST
  check it as step 4 checks a genesis (valid by its author's log, the
  relationship profile, exactly two `add_member` ops naming these two
  identities as writers), except that it may already hold the space, as
  after an account was lost or a contact record taken out.

Then each sets its [reach node](profiles.md#reach) in the shared space, as
it would at any time, and the two reconcile it, as in step 5, with each
other's identity logs. Each side then [offers](spaces.md#holding-a-space)
the other again, through the relationship, every space both are in, since
the other may have lost its account and with it the list of them
([D341](../decisions.md#d341-the-words-work-with-any-contacts-help)). A
device passes over, and shows nobody, an offer of a space its account
already lists. A group the other started with a device since lost counts
for nobody until they keep it, and is offered all the same, by the name it
was made or once offered with. The one who started it says yes to it as to
any offer; their device then lists it, and keeps its genesis and the
members added, as [after any loss](spaces.md#after-a-loss-the-person-reviews-each-space)
([D342](../decisions.md#d342-readings-from-building-d341)). A side that had
no contact record asks its person
for a petname and records the contact as in step 6; a side that had one
asks nothing. Then `done`, and a device whose person had the other as a
contact tells them: "Reached Ana again." The invitation's use is recorded
as any use is. A genesis that fails the check ends the session with nothing
made, as one that fails step 4 does.

So a device that was recovered, or one whose addresses changed while the
two were apart, reaches an existing contact again by any invitation, sent
by any means. A [refused](#who-a-person-knows) identity is still refused:
its session ends silently at step 3.

### Moving a relationship

A relationship has no owner, so it is never succeeded. It moves to another
[space suite](evolution.md#declaring-what-you-speak) by a new relationship
in that suite, made the ordinary way, in an invitation session ([D188](../decisions.md#d188-a-relationship-moves-to-a-stronger-suite-by-a-new-genesis)):

- **The side that moves it**, whose software chooses to, makes a new
  relationship space in the new suite, though it has the other as a
  contact, and sends its genesis as `genesis` in step 4. It may send the
  invitation in a message in the old relationship, in the message's
  `invitation` field ([profiles.md](profiles.md#relationship)), never as
  text, so that neither person types anything
  ([D218](../decisions.md#d218-a-move-invitation-travels-in-a-typed-field)). Its invitation node in the account says so (field 11:
  whom it moves, and the new space), so whichever of the person's devices
  answers the session sends that space's genesis, never the old one's, and
  the move survives a restart
  ([D208](../decisions.md#d208-a-move-invitation-says-it-is-a-move)).
- **The other side**, which has the first as a contact, takes that genesis
  only when the new space's suite replaces the suite of the space its
  contact record names, and its software has the new suite. It checks it
  as step 4 checks a genesis. Its contact record then names the new space
  (field 3), and the old one is kept, as the history before it. Otherwise
  it answers as under [Reaching a contact again](#reaching-a-contact-again),
  with the genesis its record names, and nothing moves.
- **Two moves at once.** Of two such spaces made before either side heard
  of the other, in the same suite, each device takes the one with the
  smaller id, and forgets the other, though its record already names the
  other, its own move. One in a suite that replaces the suite of the space
  its record names it takes as above. Any other is not taken: the device
  tells its person that both moved at once (the interface's `watch` event
  7), and nothing more is done, so
  either may move again. Such crossings are rare, and nothing more is
  written to settle them
  ([D209](../decisions.md#d209-two-moves-at-once-smaller-id-or-a-message)).
- **Nothing is carried.** Each side writes again in the new space the
  nodes of its own it keeps standing in a relationship: its reach node, a
  host offer with its serving nodes, a guardian persona node, a held copy
  while the policy in effect names that guardian, a guardian request not
  yet answered
  ([D223](../decisions.md#d223-a-move-writes-again-the-held-copy-and-an-unanswered-guardian-request));
  and, once the
  other's offer is there, a host accepted under it where it had accepted
  their offer in the old space and neither ended it. A read marker is not
  written again: it names a message, and the new space holds none at the
  move. What a person read before the move is read from the old space's
  markers; a read marker in the new space covers every message of the old
  space shown, and nothing is written in the old space after the move
  ([D224](../decisions.md#d224-a-read-marker-in-the-new-space-covers-the-old)).
  The person's own position for each of its spaces is in their
  [journal](profiles.md#read-positions)
  ([D237](../decisions.md#d237-the-journal-is-the-persons-read-position-a-read-marker-is-a-courtesy)). Messages
  that reach the old space after a device's cut are not shown, and may be
  missed: that gap is accepted
  ([D221](../decisions.md#d221-what-a-relationship-move-writes-again)). Software
  shows the old conversation before the new one. Once the old suite can be
  forged, anyone holding an old key could add entries to the old space
  with old parents, so software SHOULD show of it only what it held when
  the move was taken, or, on a device of the person's that did not take
  it, when it first found the contact record naming the new space, and
  nothing that arrives there afterwards
  ([D222](../decisions.md#d222-another-device-cuts-a-moved-conversation-when-it-first-sees-the-move)).

Wherever this specification says the relationship two people share, it is
the one their contact records name. The invitation's use is recorded as
any use is.

### When the inviter is offline

An invitation names one of the inviter's devices, by its endpoint and
static key, and that device answers it, whichever device made it: every
device of the inviter holds the invitation in the account. So software
names the inviter's device most often on and reachable, their own host
where they have one. Without a host, an invitation is for someone on the
same local network as the device it names, a VPN such as WireGuard
counting as one: it names that device at its address there, never at an
address only the device itself or its mobile carrier can reach
([D316](../decisions.md#d316-an-invitation-names-a-host-or-a-device-nearby)).
When it does not answer, the invitee's device tries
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
   or is given its address (one shown with the code, by the same rule as
   an invitation's: [D316](../decisions.md#d316-an-invitation-names-a-host-or-a-device-nearby)),
   as it must be where either device does no
   local discovery and Bluetooth does not find it; where an attempt over
   Bluetooth fails for the radio rather than for the code, it tries the
   local network. A device shows one code at a time, until the pairing
   ends or its person stops it: showing a new code ends the one before,
   and a code ended is no longer listened for or advertised
   ([D315](../decisions.md#d315-a-code-on-show-can-be-stopped)).
3. Each attempt starts with the typer sending `{0: 4, 1: r, 2: 2}` and the
   shower answering `{0: 4, 1: r, 2: 2}`, each `r` 16 random bytes new for
   the attempt, and field 2 the labels it speaks, `cardinal 2` below.
   Software made before field 2 sends none and speaks other labels, so
   the two can never pair: a typer answered without field 2 ends the
   attempt and tells its person the code is from that software, and a
   shower sent none answers nothing; neither counts as an attempt on the
   code, since no guess was made
   ([D313](../decisions.md#d313-pairing-says-which-labels-it-speaks)). A
   field 2 of another value is labels this software does not speak: a
   shower answers nothing, as to none, and a typer ends the attempt,
   uncounted, and tells its person the device showing the code speaks
   something it does not. The two devices then run CPace (Ristretto255, SHA-512) in
   initiator-responder mode, the typer as initiator, with password = the
   three words joined by single spaces, empty associated data, an empty
   channel identifier, and session identifier =
   `BLAKE3("cardinal 2 pair" || varint(channel) || the shower's r || the
   typer's r)`. No address goes into it: a device does not always know the
   address the other sees, and over Bluetooth it may not know its own.
   Each CPace message is one datagram: `{0: 1, 1: CPace share}`. A share that
   does not decode, or whose shared point is the identity, ends the attempt,
   as CPace has it. The result
   is a shared key `K`, the first 32 bytes of CPace's 64-byte ISK.
4. Key confirmation: each side sends `{0: 2, 1: tag}`, with
   `tag = BLAKE3.keyed_hash(K, "cardinal 2 pair confirm" || own share)`.
   The shower sends its tag right after its share. The typer sends its own
   whether or not the shower's was right, so that a wrong code counts
   against the code. A wrong tag ends the attempt, and so does one in which
   no valid tag from the typer follows within 10 seconds. A new attempt
   abandons the one before it, which counts as failed whether or not its
   tags were right. After three failed attempts on a code, the showing
   device invents a new code. An
   attacker therefore gets three guesses against 33 bits, over either
   carrier.

   A datagram may be lost, so over UDP the typer sends each message of steps
   3 to 5 again, a few times a second, until what answers it comes, its tag
   again beside its messages of step 5; and the shower answers a message it
   has had before with the same bytes as before. None of this is a new
   attempt: only a share under a new start, or another share, is one.
5. The typer, then the shower, sends two messages, since a full link key
   does not fit in one datagram with the rest
   ([D169](../decisions.md#d169-pairing-sends-the-link-key-in-two-packets)).
   First `{0: 3, 1: nonce (24), 2: ciphertext}`,
   encrypted with XChaCha20-Poly1305 under `derive("pair", K)`, with the
   sender's role as associated data: `"cardinal 2 pair typer"` or
   `"cardinal 2 pair shower"`, so that neither message can be sent back
   to its sender as the other's. The plaintext is:

   | Key | Field |
   |---|---|
   | 1 | identity id, if the sender has one |
   | 2 | not used |
   | 3 | the X25519 half of its link key (32 bytes) |
   | 4 | [endpoint](hosts.md#grants) where it takes the link session of step 6: over UDP, unless it listens on none |
   | 5 | suggested name |
   | 6 | the fingerprint of its removed key: the shower's only, when it pairs again ("Pairing a device again", below) |
   | 7 | power: the typer's only, when the shower has no identity: the power, 1 device or 2 admin, at which the typer will add it |

   An endpoint whose address is all zeros, 4 bytes or 16, stands for the
   address the pairing packets of its sender came from: a device that listens
   on every address of its own does not know which of them the other sees. Its
   port is still its own, since the session is not opened on pairing's port.

   A shower with no identity shows the power to its person, "This phone
   will be added to Ana as a device", before it signs anything. A typer's
   message to such a shower without field 7, or with another value there,
   ends the attempt. The device key and the proof are not sent here: they
   do not fit a datagram, and go in the session of step 6
   ([D201](../decisions.md#d201-a-new-device-sends-its-key-and-proof-in-the-pairing-session)).

   Then `{0: 5, 1: ciphertext}`: the ML-KEM half of its link key, 1184
   bytes, encrypted with XChaCha20-Poly1305 under `derive("pair typer key",
   K)` or `derive("pair shower key", K)`, by its role, with a nonce of 24
   zero bytes and empty associated data; each key encrypts once, so the
   fixed nonce is safe. It is 1206 bytes encoded. The receiver puts the
   halves together as the sender's link key, the record `{1: X25519 half,
   2: ML-KEM half}` ([crypto.md](crypto.md#hybrid-public-keys)).
   A side that has one of the two messages and not the other within 10
   seconds ends the attempt.
6. The devices open a link session, using `derive("invite", K)` as the
   secret. The typer opens it, over the carrier of the shower's endpoint and
   at its address and port
   ([D360](../decisions.md#d360-a-device-that-pairs-is-reached-at-the-endpoint-it-names)),
   or over Bluetooth where they paired over it. Both screens show the other side's suggested name. A device
   that has no identity yet, always the shower, sends first, opening a
   stream on the `contact` service, `device`: its whole public key, ML-DSA-44 in this
   base, and the [proof of possession](identity.md#operations) for adding
   it to the typer's identity at the power of step 5, under the link key
   it sent there. The typer checks the proof against that link key and
   power, and ends the session, with nothing written, on a proof that does
   not verify, on a key of another length, or on one that is
   [weak](crypto.md#weak-keys): a device refuses a weak key offered in
   pairing ([D195](../decisions.md#d195-the-identity-suites-safeguards)).
   The typer treats the session as nothing until that stream arrives, and
   waits for it a short while, then ends the session with nothing written.
   Over a carrier that can fail on its own, such as Bluetooth, the typer
   MAY look for the shower again and repeat this step before giving up;
   nothing is added until it succeeds
   ([D205](../decisions.md#d205-three-readings-from-the-identity-suite-round)).
   Two people meeting send no key: each fetches the other's identity log,
   and the session's [device claim](link.md#identity-binding) names the
   device by fingerprint ([D201](../decisions.md#d201-a-new-device-sends-its-key-and-proof-in-the-pairing-session)).

CPace's key confirmation already proves that both sides typed the same code,
so no further comparison is needed.

Then:

- **Adding your own device.** The new device has no identity. Before the
  code is typed, the admin device's person chooses its power: **device**,
  unless they say this device will stay at home and manage others. The
  admin device sends that power in field 7, and appends to the identity
  log an `add_key` for the new device at that power, with the proof it
  received, and a `wrap` of the current identity encryption key. It writes the
  new device's [device node](profiles.md#account) too, with the name the
  device suggested or one its person gives instead; the new device writes
  none. It sends the log. Once the new device holds it, it lists its own
  [space keys](identity.md#space-keys), one for every space suite its
  software implements that signs with a space key, each `add_space_key`
  alone in an entry it signs itself
  ([D136](../decisions.md#d136-a-space-names-its-suite-and-a-device-lists-its-space-keys),
  [D187](../decisions.md#d187-every-device-lists-a-space-key-for-every-suite-it-implements)).
  Pairing carries no space key. Over Bluetooth the new device knows no address of the admin's,
  so until it has the log it goes on advertising the tag of the code's
  channel, and the admin device, whatever became of the first session,
  finds it by that tag and opens another, until it stops showing the tag.
  Through the key chain
  ([identity.md](identity.md#the-identity-encryption-key)), the new device
  can open every earlier encryption key, and so the account space and every
  other space, and begins to sync. No space needs to change, because spaces
  belong to identities. The new device may not be able to reach the admin
  device once the pairing session closes, as when the admin device is a
  phone behind its carrier's router, so the admin device opens a session to
  it as soon as the pairing session closes, whatever its conditions, and
  does not wait for its next round
  ([D312](../decisions.md#d312-the-sheets-key-checked-by-the-service-and-a-new-device-reached-at-once)).
- **Pairing a device again.** A device whose key the person's log has
  removed, as a recovery by guardians removes every old device's, MAY
  pair again as a new device does, keeping the spaces it holds
  ([D268](../decisions.md#d268-a-removed-device-pairs-again-and-keeps-its-spaces)).
  It drops its removed keys, makes new ones, and is the device with no
  identity in the steps above. Once added, it opens the spaces it holds
  with the new keys' wraps and serves them to the person's devices as any
  of theirs does. Keeping them trusts nothing: what its removed key wrote
  counts only where witnessed or kept in the person's
  [review](spaces.md#after-a-loss-the-person-reviews-each-space), as all
  the removed keys' work does. The admin device writes a device node for
  the new key with what the old one's said of the device (its name, and
  that it is a host, keeps a mailbox, its endpoints, and its restore point
  setting), and deletes the old one's. The device pairing again sends
  the fingerprint of its removed key in field 6 of step 5, and that is how
  the admin device finds the old node
  ([D270](../decisions.md#d270-a-device-pairing-again-names-its-removed-key)).
  Where field 6 is not 32 bytes, or comes from the typer, the attempt
  ends, and the shower counts it as a failed attempt. A typer that is not
  adding the shower as a device ignores a field 6 of 32 bytes. Where it
  names no key the log has removed, or no device node of one, the admin
  device adds the device as new and writes no other node; the fingerprint
  proves nothing, and needs to prove nothing, since the typed code is what
  lets the device in. Where a node is carried, its name is the device's,
  whatever name the device suggested; the person renames it afterwards.
  Where the removed key has more than one device node, the one with the
  lowest node id is carried and all are deleted
  ([D311](../decisions.md#d311-rulings-of-2026-12-18)). The device pairing again writes no device
  node of its own: the admin device's arrives.
- **Meeting a person.** Steps 3 to 6 of [Accepting](#accepting).

## Introductions

Ana and Ben both know Carol. Carol introduces them:

1. In her relationship space with Ben, Carol creates an **introduction** node
   ([profiles.md](profiles.md#relationship)) with fields `1: Carol's
   identity, 2: Ana's identity, 3: the name Carol gives Ana, 4: a note,
   8: the name Ana gives herself, as Carol last heard it`.
2. Ben's software shows: "Carol would like you to meet Ana." If Ben accepts,
   his device issues a single-use invitation whose `for` field is Ana's
   identity, and sets it as the node's field 5.
3. Carol's device creates the same introduction, with Ben's invitation and
   the roles swapped, in her relationship space with Ana.
4. Ana's software shows: "Carol introduced you to Ben." If Ana accepts, her
   device uses the invitation.

**Each name says who claims it.** Field 8 is Ana's claim about herself,
passed on; field 3 is Carol's claim about Ana, as when Carol says "Ben,
this is Robert from accounting" and Ana says "call me Bob". A petname is a
claim a person makes to themselves, and is never sent: field 3 is the
public name Carol saved for Ana (her contact's field 14), or one Carol
gives as she makes the introduction, or left out. Ben's software shows
each name with who gave it ([below](#who-a-person-knows)), and his device
records Ana's own name from what she sends when they meet
([D143](../decisions.md#d143-an-introduction-carries-claims-with-who-makes-them)).

Either can say no instead, which sets the node's field 7 for Carol to see.
Ana can also ask first: a node of hers in her space with Carol, naming Ben
and the group they share, asks Carol to make the introduction. Where the
request qualifies, and Carol has not said otherwise for that group,
Carol's software makes it unasked; any other waits for Carol to decide
([profiles.md](profiles.md#group)). It is answered with Ben's invitation
once he says yes, which Ana's device then uses, since she asked.
Ana may also ask Carol to introduce her to someone who is already her
contact, naming no group: after a [recovery](identity.md#what-a-recovery-does),
to reach a contact she has no other way to reach. Carol's software never
makes such an introduction unasked. Ben's software, seeing that the
introduced identity is his contact already, says so: "Carol says Ana wants
to reach you again. This is your contact Ana." His invitation, once Ana's
device uses it, [reaches her again](#accepting) in the same conversation
([D244](../decisions.md#d244-a-person-may-ask-a-contact-to-reintroduce-them)).
Carol learns that Ana knows Ben, which Ana chose by asking.
In her request, field 3 is whom Ana thinks she is asking to meet, her own
claim. Carol's software shows it beside Carol's own name for the identity
field 2 names, so that a request cannot pass one person off as another:
"Ana asks to meet *Mom*. That is your contact Jane Smith, lawyer." It is
never passed on: Carol's introduction carries Carol's own claim, or none.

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
  it is never sent. For a contact it is kept in the account space
  ([profiles.md](profiles.md#account)), and the people seen in their
  journal ([profiles.md](profiles.md#people-seen)). It runs one way: each person
  decides for themselves.
- **A connection takes both.** A device opens link sessions only with the
  person's own devices, their hosts, and trusted contacts. It answers any other
  initiation as it answers a stranger's, with silence, so nobody can tell being
  untrusted from a device being off. Nor can anyone find out by claiming to be
  somebody else: a device answers only whoever has proved to hold the key they
  name ([link.md](link.md#handshake)). The session an invitation opens is the one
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
  the person if someone adds a refused identity to a space with them,
  naming nobody: "Someone you refused was added to Garden club"
  ([D179](../decisions.md#d179-four-recovery-and-group-readings)). A refusal
  is never sent and cannot be shared, and it cannot take back what was already
  shared. Taking it away shows the person as they were before.
- **All three are remembered**, because impersonation matters in all three. An
  identity is held to its id from the first time it is seen. A contact has the
  petname the person gave it. A member has the name it gave itself, shown as
  that, and the space it was seen in.
- **Three sources of a name are kept apart**: who someone says they are, the
  name they give themselves; who others say they are, the name an introducer
  suggests or a group's admin gives them; and what this person has seen
  themselves, their own petname, how they met and the groups they have been
  seen in. Software never merges them into one name. Wherever it reports a
  person, each name comes with its source: given by themselves, given by
  whom, or this person's own petname; with how they met, the introducer and
  the groups they have been seen in alongside.
- **Past names are remembered.** The person's devices remember each name an identity has
  given itself that they have seen, with when it was first seen and where
  ([profiles.md](profiles.md#people-seen)), so a
  person can see what someone called themselves before. Only what that
  identity sent itself counts: its self node, its invitations, its hello.
  A name another passes on, as an introduction's field 8 does, is that
  person's report, kept and shown with who gave it, never as a past name.
- **A name someone gives themselves never passes for a petname.** It is never
  shown so that it could be taken for one, and the person's own contacts are
  visibly marked wherever people are listed, by more than colour alone.
- **Same names.** Software MUST warn when a name matches another identity it
  remembers: its contacts, the members of the groups it has seen, and anyone else
  it remembers. Two names match when they are equal once each is trimmed of
  white space at either end, put in
  Unicode Normalization Form C and then default case folded (the Unicode
  Standard, section 3.13). Software MAY warn of more, such as letters that look
  alike or a mix of scripts, give its own confidence, or ask the person to
  check in person; those are the application's
  ([D141](../decisions.md#d141-three-sources-of-a-name-and-what-the-same-name-warning-compares)).
  A match is a warning, never a refusal, with one exception: software MAY
  refuse a petname that matches another of the person's own petnames,
  since two contacts they named alike is a mistake they can mend at once.
- **People can move between them.** A member becomes a contact by invitation or
  introduction, and a person can change how they regard anyone at any time. None
  of this touches keys.

Where the trust between two people is not enough for robust communication,
they can get better guarantees, with hosts, or build more trust and become
mutuals. [D50](../decisions.md#d50-connections-follow-trust) has the reasons.
