# Later

Designed for, not specified. Each item says how it fits the five concepts,
so that nothing in the core needs to change to add it. If an item turns out
to need a core change, that is a signal to reconsider the item or the core.

## Live handoff and compute

**Goal.** Leave a program running on the laptop and continue at the
desktop. Use the combined compute of your devices, and what friends lend,
without thinking about it.

**Fit.** Most of the first goal comes for free: an application that keeps
its state in a space is already current on every device. True live handoff
of a running process needs a portable execution format whose entire state
can be captured: memory, open streams, and pending work. That state can be
stored as a blob and resumed elsewhere.

The direction: applications are packages published in spaces (content-
addressed, signed by their publisher's identity), compiled to a small,
deterministic virtual machine with no ambient authority. A program can reach
only the spaces and services it was handed. Determinism makes checkpointing
exact and lets work be verified by re-running it on a second machine. The
existing `../cardinal_vm` experiment is the place to start that work. Its
interface to the rest of the system is narrow: read and write spaces, open
link channels, and nothing else.

Pooled compute is a profile: a job space where an identity posts work
(input blobs, a program reference), devices with spare capacity take it, and
results are blobs. Trust comes from whose devices you accept work from, and
optionally from duplicate execution.

## Commerce

**Goal.** Buy cucumbers from a neighbor, or pay a creator, without an
intermediary watching or able to refuse.

**Fit.** An application and a profile, never the core. Offers, orders, and
receipts are signed entries in a relationship space. Settlement is
pluggable: ordinary bank transfers referenced in a receipt; mutual credit
between people who trust each other (IOUs routed along chains of
relationships, settled occasionally); or a token issuer such as GNU Taler,
which gives the buyer privacy while keeping the seller's income visible to tax
authorities. The core needs nothing more than what it already provides:
signed, durable, mutually held records.

## Large groups

Wrapping each epoch key once per member costs about 1.2 KB per member per
rotation, and an entry holds at most 256 KiB, so the current design stops at
about 200 members ([spaces.md](spec/spaces.md#distribution)).
[R24](requirements.md#what-cardinal-must-do) asks for a person's own space
with one writer and up to about 10,000 readers, the friends who follow what
they post.

Spreading a rotation over several entries would pass the cap but not the
cost: every member syncs every entry, so each reader would download every
wrap to use one, about 12 MB a rotation at 10,000, and a feed rotates
whenever someone leaves. Two designs keep a reader's cost small:

- **Each reader fetches only their own wrap**, delivered through the
  relationship the writer already has with them, or by an id, with the
  rotating entry carrying only a commitment to the list. The writer sends
  O(N); each reader receives one wrap.
- **A tree of keys** in the style of MLS (RFC 9420): rotation costs about
  log2(N) wraps for everyone. Stronger, and a larger design.

Either changes how epoch keys are distributed inside a space, and nothing
else. It comes as a new base or space suite, settled with a cryptographer's
review, and spaces reach it by succession
([D177](decisions.md#d177-large-friend-spaces-come-by-succession-not-a-break)).

## Live streams

A live event can draw an audience far larger than a space, most of it
strangers, and more than the streamer could serve alone. Peers should absorb
what the streamer cannot, the way [notices](spec/sync.md#notices) already
spread news: each one who has a segment tells a few others, who fetch it from
whoever told them first, so capacity grows with the audience and nobody asks
the streamer for a route.

Three things would be new, and each adds to what exists:

- **A stream is not a space.** Space entries are history that every member
  evaluates, and a segment each second is 86,400 a day. A stream would be
  its own single-writer signed sequence, with a space holding a pointer to
  it. Its notice says "I hold up to N": a new `sync` op, which older devices
  ignore.
- **Finding peers.** A space's members are known from its state, so a device
  can pick neighbours at random. An audience is not listed anywhere, and
  should not be. Peers would learn of each other from each other, starting
  from any one of them, so nobody holds the whole list, including the
  streamer.
- **Agreements with deadlines.** Moving data for someone can be modeled on
  keeping it, with the same [checks](spec/blobs.md#counting-copies): a chunk
  verifies itself, so the question is only whether it came. A segment that
  arrives late is worthless, so a transfer agreement adds a deadline, and a
  late segment is dropped, not retried.

**Checking after use: a risk, not a plan.** Group calls check every frame
before playing it or passing it on, at 64 bytes a frame
([calls.md](spec/calls.md#frames)). A stream that cannot spare
that could sign a block at a time, spread across its packets so that what
arrived checks despite loss (SAIDA: Park, Chong and Siegel, 2003), and play
and pass on what comes before the check, each kind of stream undoing a failed
block in its own way: a video freezing on its last good frame, a game rolling
back. Then whoever makes data up is heard or seen until its block is checked,
and since honest devices pass it on unchecked, finding who made it needs
devices to accuse each other. A rule that lets one device's word cut another
off can be turned against honest devices, an autoimmune attack, which is worse
than what it stops. So nothing is used before it is checked until there is a
fuller account of how a device comes to distrust another and what follows from
it. The rule calls follow now is safe from that: a device lets a link go only
for a frame that link itself sent, that fails against a key the device holds.
Such a link can link again within seconds, and nothing it makes up gets past
the first device; barring it waits for the same account.

## Help beyond your own devices

A person's own devices help each other ([D49](decisions.md#d49-a-persons-devices-help-each-other)), and trusted
contacts can ([D50](decisions.md#d50-connections-follow-trust)). One more thing could make hosts matter less
still.

A device can open its own port with UPnP, NAT-PMP or PCP, which makes an
ordinary device reachable with nobody setting anything up, and so closes most of
what is left of the need for a host. Asking is how a device does its own part,
not protocol; what it does with the address it gets is
([hosts.md](spec/hosts.md#a-device-that-can-be-reached-names-itself), D72).
The reference service asks by PCP, then NAT-PMP, then UPnP, renews at half the
lifetime, and asks again when its port moves. Not every router allows any of it.

On the home pfSense (2026-11-19) PCP was answered at once, and the mapping was
renewed every hour. A device listening on 7171 behind a host's static forward
on 7171 was given outside port 7171 too, and the forward still won, so the
mapping led to the host. So the reference service is to:

- give back a mapping whose outside address is one where another of the
  person's devices is reached, and ask for another outside port;
- keep the outside address with what it saves about its own devices, not
  only in what it presents over live sessions, which a device leaving home
  took nothing of;
- name itself in its reach nodes with it.

A device outside the home network has since reached one behind a PCP
router this way in the lab, with no relay. Since 2026-11-20
([D76](decisions.md#d76-a-device-asks-a-router-and-names-itself-only-on-its-persons-networks)) a device asks a router only on a network its person
has said is theirs, which is their consent both to the port and to naming
it: a guest does not open ports on someone else's router. Each device has
its own setting for this in network settings, and one switch turns off
asking any router at all.

The better answer is a router that knows Cardinal, and the author means to
build one. Then whoever owns the network sets its policy: the router holds
grants for the identities its owner trusts to use it as a way in, rather
than giving a port to any device that asks, and it could forward a port to
help a friend's device connect. A cousin's router would let in whom the
cousin chose.

A router could also be a small host itself, as a package for pfSense or OpenWrt
to begin with. It already has the public address, so it needs no forwarded port,
and two friends' routers could be each other's way in. It is safe to leave
listening because it answers no stranger: rejecting one costs a single keyed hash
([link.md](spec/link.md#silence)), which hardware could do on the
port.

## Envelopes passed on by people you know

Limited contact beyond contacts, with no strangers on the wire: an
envelope sealed to the recipient, passed on by named contacts, each of
whom decides whether to carry it, or by the members of a group both share;
the recipient judges the route; a pull permission lets them fetch what it
names, such as mail's body: pull-only mail. Sketched 2026-12-09 in
[proposals/passed-envelopes.md](proposals/passed-envelopes.md); not
designed.

## An application's space tied to a group

Nothing ties an application's space to a group today: anyone may share one
with whomever they pick. If something ever does, a space tied to a group
follows the group's answer about naming hosts, asked once for the group,
and needs no reach node of its own, since everyone there already has the
group's. The author, 2026-12-12: "if we ever have a way to tie an app space
to an existing group, the decision should just follow the group decision
… adding an extra reach node to an app space in a group is completely
superfluous. Everyone there already has it through the group."

## A mesh of phones

Bluetooth reaches only as far as the next device ([carriers/ble.md](carriers/ble.md)).
The Bluetooth SIG's mesh (managed flooding with a hop limit, addresses
handed out by one provisioner, one network key shared by all, a few bytes
per message) is built for lights and switches, and fits none of this. A
Cardinal mesh would be store and forward of the sealed envelopes mailboxes
already take: each device in range a small travelling mailbox. Envelopes
would be addressed by a rotating drop tag derived from the space's key, so
only members make or recognize it and a carrier learns nothing of who it
is for. Both ends hold the space's key already, so a field of the reach
node need say only
whether this person accepts envelopes carried by others, and how large:
their consent for strangers' phones to carry their mail. Sketched
2026-11-20 ([D74](decisions.md#d74-trusted-contacts-find-each-other-nearby-by-a-secret-in-the-reach-node)); not designed.

## Post-quantum signatures

When forging Ed25519 becomes plausible, a new suite adds ML-DSA or SLH-DSA
signatures, as a new base protocol ([evolution.md](spec/evolution.md)).
Each identity moves with a [replacement](spec/identity.md#roots) of the
root carrying `set_protocol`: an entry signed by the old root key, carrying
a signature by the new root key over the entry's other contents, as
`add_key` carries a proof of possession. Each space moves by a
[succession](spec/spaces.md#uses) whose genesis names the new base. Larger
signatures make entries larger, which matters only for mailbox envelopes.
Those may then carry heads messages instead of entries.

Overtaken (the author, 2026-12-05,
[D117](decisions.md#d117-identities-are-post-quantum-from-birth-and-each-space-names-its-suite)):
a replaced root stays in the log, so an identity cannot be moved to a new
suite safely. Identities are post-quantum from their birth, and each space
names its suite: the identity suite is now in
[crypto.md](spec/crypto.md#the-identity-suite)
([D183](decisions.md#d183-roots-are-fixed-device-keys-are-swappable) to
[D195](decisions.md#d195-the-identity-suites-safeguards)). What stays for
later is a post-quantum space suite, drafted as
[space suite 2](suites/space-2.md), and a smaller signature, such as
FN-DSA once final, as a later space suite.

## Software distribution

Applications and updates are published by their authors in a space of
their own, which devices join to follow the publishers they trust. An
update is a new file in that space, and installing it is a local decision.
No store and no special update channel are involved. A device may prefer
copies already held by its contacts' hosts.

It needs no [public space](#public-spaces), only a **permissive** one:
the publisher's software adds, on request, whoever is within some number
of introductions of the people already in it, friends of friends to a
depth the publisher chooses. That is the publisher's software's policy,
run on its own admin device; the base sees only ordinary additions. It is
never wholly open: whoever joins is in someone's social graph, reached
through a member who asked for them (The author, 2026-12-17). The base
already allows it: an admin adds their own contacts, whom the owner need
not know, and every addition is signed by whoever made it. So the
publisher's software makes admins of those fewer than N introductions
from the publisher, reading who brought in whom from the space, and the
rest are readers; one who goes past that, since an admin may also make
admins, it takes out by succession. A member cannot pass off a release,
which the publisher's identity signs. What remains to specify is the
layout of a publisher's space, and how large such a space may grow ([D177](decisions.md#d177-large-friend-spaces-come-by-succession-not-a-break)). A link to an
application, as [ways.md](basics/ways.md#getting-the-application) and
[links.md](basics/links.md) carry one, then names the publisher's identity
and a signed reference to the release in that space: the reader's device
fetches the identity log, checks the signature, and may take the binary
from a friend who joined the space to follow the publisher's updates. Protocol
publishers, who endorsed extensions for the devices following them, went
with the extensions themselves ([D104](decisions.md#d104-no-protocol-extensions)):
applications arrive, and are trusted, by means outside Cardinal.

## Agents that stand on their own

Today an agent's trust beyond its keys comes from the humans who vouch for
it, and its guardians are its principals ([apps.md](spec/apps.md#agents-normative-where-marked)).
A person can protect their keys physically and meet their friends; an agent
can do neither. If agents come to run on hardware that binds a key to one
agent and attests to it, such as a dedicated chip per agent, an agent could
hold an identity whose root it protects itself. That would be an
[new base](spec/evolution.md#anything-new-is-named-by-hash) defining a new kind of key and what its
attestation proves. Until then, agents are vouched for, not trusted on
their own.

## Search and discovery

Finding people and public spaces without global names happens through the
graph: friends' public spaces link to others, and introductions connect
people. A directory is just a public space someone curates, and is only as
trusted as its curator. None of this is protocol, and public spaces are
themselves for later ([below](#public-spaces)).

## Ephemeral conversations

A space that is
[succeeded](spec/spaces.md#succession) every few days, carrying nothing
forward, and every member's devices delete the old space and its keys. It
gives disappearing conversations to those who want them, without imposing
that on everyone. A relationship has no owner and is never succeeded
([below](#ending-a-space-with-no-owner)), so this waits for that, or is a
group of two that one of them owns; what remains to specify is how a
space says it is to be succeeded without asking each time, and how the two
agree on the schedule. See [decisions.md](decisions.md) D4.

## Calls with several people

A call with several people is a
[group made for the call](spec/profiles.md#a-group-made-for-a-call)
([D92](decisions.md#d92-a-call-with-several-people-is-a-group-made-for-the-call)). What that leaves for later:

- **A move nobody hears.** A call that moves to a new group is, for now,
  one call ending and another ringing. A device whose person accepted the
  new group could instead link to the new call silently, its person still
  on the old one, and switch when it hears the mover there, as a device
  [joining again](spec/calls.md#joining-again) already links first and
  joins once it hears someone. The mover's software picks the moment, so
  no number of people has to be named.
- **A move that travels over the live call.** An offer travels through a
  relationship, so a mover brings along only their own contacts. For the
  rest of a large call to follow, the move would have to be said on the
  call itself, to members who are not the mover's contacts, by something
  each can check.
- **Ringing a member who is not a contact.** A ring for some of a group
  reaches only the caller's contacts. Reaching the others takes a ring
  that members pass on towards whom it names, and that rings nobody else.
- **Who may send what.** Which formats a member may send, such as a shared
  screen and call types yet to come, could be values an admin sets on
  member nodes, which every device checks, since each frame is signed by
  the device that sent it.
- **The one in the middle.** Two members who are not each other's contacts
  hear each other through a member connected to both, usually whoever
  added them, and lose each other when that member leaves the call. That
  member's software could say so while it is true, before they hang up.

One thing the specification does not yet say, which this work ran into:

- **A call in a group that is succeeded.** A call belongs to one space,
  and its channels are named from that space's id. Taking someone out of
  a group, or lowering a role, is a succession, and nothing says what
  becomes of a call under way when its group is succeeded.

## Loss on long links

The link takes any loss as a sign of congestion and narrows its window, a
little where no queue had built up. With random loss that holds a session
to a roughly fixed amount per round trip whatever the link's speed: about
100 KB at 1% loss, which a 20-minute round trip makes under 1 kbit/s. No
use meets it: on Earth the radios correct and resend below the link, and
what loss reaches it is mostly a full queue. A long link is expected to be
the same: whoever carries traffic that far codes it below Cardinal (a
superframe with fountain coding, say), and offers either delivery that is
guaranteed or a raw stream, each carrier's choice. Nothing here builds that.
If a link ever delivers random loss to Cardinal at long delay, the change
is to stop narrowing the window for a loss with no queue behind it.

## Bundles

**Goal.** Carry a set's objects without a session: on a USB stick, over a
satellite store-and-forward link, or by courier.

**What it was.** A **bundle** (core kind 12) was a file holding one
record: `{0: 12, 1: list of objects messages}`, or
`{0: 12, 2: recipient identity id, 3: sealed record}`, the list
[sealed](spec/crypto.md#sealing) to the recipient identity's encryption key
with context `"bundle"`. The receiver imported it as if the objects had
arrived by fetch. Partly built. Removed with
[D124](decisions.md#d124-bundles-are-cut); kind 12 is retired.

**Why it waits.** No use names it. Where no network reaches,
[assumption 3](requirements.md#simplifying-assumptions) has two devices
meet on a local network instead, and sync between them is the ordinary
one.

**Fit.** Everything in a set is a self-verifying object, so a file of them
needs no new check: the same objects and the same checks, carried by other
means. It would come back as a document named by its hash, or in a new
base, since kind 12 is never used again.

## Keeping without a full copy

Planned next, with a person's own files (2026-11-16). Not specified yet.

**Goal.** A person whose devices are each smaller than their data still
has every piece on enough of them, can see that it is so, and can pay a
host to keep some of it and check that it does. Small devices help by
keeping what they want.

**Where things stand.** A device either keeps a space in full or promises
nothing. Copies are counted per device that keeps everything
([blobs.md](spec/blobs.md#counting-copies)), and a device drops a chunk
only after one of those produced it
([blobs.md](spec/blobs.md#dropping-a-chunk)). So with no full copy
anywhere, nothing is counted and nothing is ever dropped.

**Fit.** Two questions, answered apart. Both are guidance to devices and
change no validity rule.

- **May this chunk go?** Asked when it is to be dropped, of any of the
  person's devices and not only those that keep everything: lock, ask, and
  drop only what as many of them produced as the person asks for (two,
  unless they say otherwise). No record is kept. Every drop leaves that
  many behind because it looked; two devices dropping the same chunk at
  once each find the other locked, and both keep it; and where too few
  hold it the device cannot drop it, and says that the devices together
  are too small. It works chunk by chunk, so it holds for a file larger
  than any one device.
- **How many copies are there?** Counted against what was promised. A
  **claim** is a record in the account space, beside the placements there
  now: this device keeps this node of this space and everything beneath
  it. A claim on the root is today's full copy. A node is whatever the
  application made it, a folder or an album or a conversation, so nothing
  here depends on a space having folders. "Keep this on this device" is
  the same record: a pin is a claim. Spot checks sample chunks beneath a
  claim, and the count for a node is the claims that cover it and pass.
  Software reports per node and warns of the weakest.
- **What is held without a claim** answers for itself when asked, so it
  counts toward dropping safely. It is not in the reported number: it
  promises nothing.
- **A share of a node,** if ever wanted, is one more field of a claim:
  the chunks beneath it whose ids fall in a stated range. A checker knows
  which those are, so it is checked as any claim is. Four devices that
  each claim an overlapping half hold everything twice, and none holds it
  all. The field is left room for and not built.

**With the count, two changes that do not wait for this.** A chunk
produced counts for its holder at once, whatever its age; only a chunk
not held waits an hour before it counts against. And a holder that has
never yet passed is "still copying", where one that passed and now fails
is "missing pieces".

**A paid host** keeps under the same claim. Two things matter then and
not before. Asking for a chunk moves it; a device that still holds the
chunk can instead send a random value and ask for a hash of the two
together, which shows the chunk was there at that moment and moves
nothing, so many more can be checked. And nothing stops a host fetching
from another to answer: that is between the person and whom they pay
([blobs.md](spec/blobs.md#counting-copies)).

**Not solved here.** Repair: when a disk dies the count falls and software
warns, but no device takes up its claim on its own. A person decides
which device does.

**For applications.** One enormous file is right for what is written once
and read after: a film, a disk image, an archive. It is wrong for a live
database. Storage copes, since a change stores only the chunks it
touched; merging does not, since two devices that change one file at once
leave two versions of all of it. Keep records as nodes: a space already
syncs and merges record by record.

What remains to specify: the claim record and who may write it for a
device, the request that proves a chunk without moving it, and what
software says when too few devices hold something.

## Redundancy targets and archives

**Goal.** A space states how well its data should be kept, such as "three
copies in two places, one away from home", and software reports how well
that is met. An organization keeps an off-site archive that never deletes.

**Fit.** Copies are already counted by what was seen
([blobs.md](spec/blobs.md#counting-copies)); this adds a target to measure
against. Everything here is guidance to devices and changes no validity
rule.

- **Targets in observed terms.** Values a space would carry:
  minimum copies seen, minimum distinct places, longest time between
  checks, and how long to keep chunks of old versions (all, a period, or a
  thinning schedule of hourly, then daily, then monthly).
- **Places are labels, not measurements.** No protocol can tell whether two
  holders share a disk or a flood plain. The person who arranges the
  holders labels them ("home", "Mom's house", "paid host"), and targets
  count distinct labels. The assumption is stated where it can be seen and
  corrected.
- **Reports are history, not forecasts.** "Two or more copies 99.6% of the
  last 30 days; one copy for 3 hours on Oct 12 while the NAS rebuilt."
  Time without a working copy depends on how fast failures are noticed (the
  check interval) and how fast copies are rebuilt, and both are measured.
- **A probability of loss**, if shown at all, is an application's what-if:
  published failure rates per kind of device and per place, updated by the
  person's own history (which barely moves them: never having had a disk
  fail says little), combined with measured detection and repair times. Its
  absolute numbers are fragile; its comparisons ("an off-site copy cuts the
  estimate a hundredfold") are not. It is never a promise.
- **Blind archive.** A host that holds a space's entries and chunks without
  its keys, never deletes, and verifies everything by hash. It cannot read
  what it keeps; restoring goes through a member. The entry history is
  already a complete record, so the archive is git-like for free. An
  archive that can read, for compliance, is a member, and members should
  see that it exists.
- **Deletion is a promise.** Any member can keep a copy, so a short
  retention target is cooperative, as [ephemeral conversations](#ephemeral-conversations)
  are. A space that archives forever should say so to members before they
  write.

What remains to specify: where a space keeps its targets, the place
labels, and whether holders of a shared space make themselves known to all
members or only to its owner, since a list of holders is a list of machines
to seize.

## Starting over

Some losses are beyond recovery: the words are gone, no device survives,
and the guardians cannot reach a threshold, or the identity is
[frozen](spec/identity.md#frozen-identities) because the evidence cannot say
who is who. Physics offers no proof of
who the person is, so the protocol offers none either. The person starts a
new identity, and each contact replaces the old one by hand, after checking
by whatever human means they trust.

The core already allows the essentials: a contact can mark an identity as
no longer trusted in their account space, and any member can copy a space's
current state into a new space with new members. What remains is tooling to
make the process bearable:

- a "replaced by" note a contact can attach to the old identity, so their
  devices show the new one wherever the old one appeared;
- offering to re-share, into new spaces, the data contacts held in common
  with the old identity;
- if the person still has a working device of a fully compromised
  identity, exporting their own data from it and importing it under the new
  one.

The corner cases are many. None needs protocol support beyond what exists,
and none should be automated so far that a thief could use it.

The warnings software shows when a contact asks to be replaced
([experience.md](experience.md#things-that-go-wrong)) are a starting point.
Scammers will find tactics no one has thought of yet, and the wording, the
friction, and the checks software asks for must change as those tactics
become known.

## Public spaces

**Goal.** Publish to whoever wants to read, with no relationship: a
blog, a shop's page, software and its updates.

**What it was.** A profile (5) whose genesis made the space public for
good, so that every sealed entry carried its epoch key in the clear
(sealed field 5, policy field 2). Readers who were not members followed a
successor by its public address (`succeed` field 3), a member's device
asked before following a successor that was public where the old space
was not, and chunks used a convergence secret of zero bytes. Nothing but
the check of the genesis was built. Removed with
[D102](decisions.md#d102-no-public-spaces), together with policy field 3,
rotating a space's keys every so many entries, which nothing built either.

**Why it waits.** No use needs it ([requirements.md](requirements.md#not-required)):
use 6 is friends, not followers, and what feels wide comes from friends
of friends a few steps away (R14). A reader with no relationship is also
the one case where a device must answer someone it does not know.

**Fit.** A profile and a way to fetch without a relationship. The
retired numbers stay retired: a new design takes new ones.

## Strangers and followers

**Goal.** Let people one does not know reach a person or read what they
publish: a shop, a doctor or a public figure taking first contact, and
readers following a public space.

**What it was.** A **front door**: a multi-use invitation published in
the person's public space, whose token had a small quota class of its own.
**Following**: a public address (core kind 10) naming hosts that served a
public space to anyone, a reader pulling from them, and a `succeed`
carrying the successor's address. A host's **public service**: labels
marked public (storage op 4), fetched by anyone over a handshake from an
unknown key, with no secret. Storage op 3, `allow`, let a token's holders
fetch a set from the owner's host while the owner's devices slept. And
WireGuard's **cookie replies** under load (link packet type 3, a non-zero
`mac2`). Removed with
[D103](decisions.md#d103-nothing-on-the-wire-for-strangers-or-the-public);
only the cookie replies were built, and `public` was partly built.

**Why it waits.** No use deals with strangers
([requirements.md](requirements.md#simplifying-assumptions), assumption 1),
and public spaces wait ([above](#public-spaces)). A friend fetches what was
shared with them from a device of the sharer's, as the reference service
already does, so `allow` served nobody. With no public service, only people
a person deals with know a device's key, so a flood is attributable and
ends with a refusal, and cookies have nothing left to stop.

**Fit.** A front door is an invitation with more uses and a quota; a public
address is a record naming hosts. Both would come back with public spaces,
under new numbers: the retired ones stay retired.

## Protocol extensions

**Goal.** Let anyone add to the base without a registry: new kinds of key,
new authority ops, fields in the base's own nodes, and publishers whose
endorsement a person's devices follow.

**What it was.** Extension ops and kinds named by a 32-byte hash, and
fields in reach and account nodes keyed by 7 bytes of one. A protocol
record listed the extensions an identity or a space used, each marked
critical or ignorable; an op was invalid unless a record before it declared
its extension, and a device that lacked a critical one judged a log up to
it and stopped, re-evaluating up to eight rounds where the declarations
turned on each other. Protocol publishers endorsed extensions from public
spaces, and an account listed the publishers it followed. Only the
judging was built, with no extension to judge. Removed with
[D104](decisions.md#d104-no-protocol-extensions).

**Why it waits.** No extension exists or is planned, and no use needs one
([requirements.md](requirements.md#not-required)): applications arrive,
and are trusted, by means outside Cardinal. The base is frozen (R21); what
would change validity is a new base, which every implementation takes up
whole.

**Fit.** The protocol record still names its base, and its field 2 is
retired. Anything that came back would take new numbers.

## Families of applications, and translations

**Goal.** Let a third party add kinds to someone else's application, such
as a recurring-chores add-on to a calendar, and show an application's
words in other languages.

**What it was.** An application document could name a parent (field 3)
and so be a child in a family; a child's kind `n` was named in a space by
`BLAKE3(child's name || varint(n))`, places could name an ancestor's
kinds, and an approval covered every space of a family. A translation was a
document of its own (fields 7 and 8) whose words replaced the original's.
Only the checks of documents were built. Removed with
[D105](decisions.md#d105-an-application-is-one-document-and-an-approval-is-for-one-space).

**Why it waits.** No Basic has a parent, and no use needs a third party's
kinds in someone's application, or the words of a document in another
language ([requirements.md](requirements.md#not-required): applications
are trusted by means outside Cardinal). An application that wants more is
a new document, and its spaces move to it by succession.

**Fit.** Both would come back as fields of the application document,
under new numbers.

## Ending a space with no owner

**Goal.** Let the members of a space with no owner, a relationship above
all, end it together: to start a conversation afresh, bound its history,
or make it ephemeral ([above](#ephemeral-conversations)).

**What it was.** Each member wrote a `succeed` naming the same successor,
agreeing by hand, and the space closed only behind every member's
naming. Not built. Removed with
[D106](decisions.md#d106-succession-is-the-owners-and-carries-what-the-cut-holds),
with `start` field 7, the keys of the old space's epochs for members added
to a successor, and the automatic posting again of work a successor did not
carry (`create` field 5).

**Why it waits.** A relationship removes nobody, and a two-person history
grows slowly: no use needs to end one. Assumption 6 keeps rapidly changing
data out of spaces ([requirements.md](requirements.md#simplifying-assumptions)).

**Fit.** The owner's succession, which stays, is the pattern: a successor
genesis, a cut, and an initial state. What is missing is a rule for
agreeing without an owner, which the model checked before and would check
again.

## Join requests, quota classes and rotating tokens

**Goal.** Take up an invitation while every device of the inviter is off;
give different tokens different limits; and keep a token from whoever can
no longer read a space.

**What it was.** A **join request** (core kind 8): an invitation could
name a host and a token there (invitation field 5), and an invitee who
found nobody home left an envelope at the host saying where to reach them.
A grant listed numbered **quota classes** (grant field 4), and a token was
registered under one. And every member **rotated** their tokens with each
epoch of a space, in three steps, keeping the old one until everyone had
the new. None of the three was built. Removed with
[D107](decisions.md#d107-grants-are-between-identities-with-one-quota-and-tokens-last).

**Why it waits.** An invitation names one of the inviter's own devices,
their host where they have one, which answers it whoever made it; when it
is off, the invitee tries again. The only token that needed another class
was the front door's ([above](#strangers-and-followers)). A token lets
its holder deposit at most its quota and opens nothing, so it is revoked
when someone leaves or is refused, not with every key change (R9).

**Fit.** A join request is an envelope with a kind of its own; classes
are a list in the grant; rotation is each member writing its reach node
again. All would come back under new numbers.

## Keeping a group's past from those added later

**Goal.** Add someone to a group so that they read what is written from
then on, and nothing from before.

**What it was.** A space's policy (`start` field 2, changed by `set_policy`,
op 6) said whether history was shared with new members. Where it was not,
an `add_member` started a new epoch, and a `rotate` carried no older keys.
Someone added so could not open the genesis, the entries that gave anyone a
role, or the nodes the state is made of, so they could neither judge the
group nor compute its state, and the specification never said what they
were given. Software added nobody to such a group. Removed with
[D111](decisions.md#d111-history-is-always-shared-within-a-space).

**Why it waits.** No use needs it
([requirements.md](requirements.md#what-cardinal-must-do)), and a
succession already does it: the owner adds the newcomer to a successor,
which starts from the state now ([spaces.md](spec/spaces.md#uses)).

**Fit.** It would need a way to hand someone a state they can check without
the entries behind it, which is what [light holders](spec/state.md#light-holders)
and checkpoints ask too. The fields would take new numbers.

## Changing a space's base in place

**Goal.** Move a space to a new base without succeeding it.

**What it was.** Space control op 9, `set_protocol`, the owner's, replaced
the protocol record the genesis gave a space. It was parsed and judged, and
nothing applied it. Removed with
[D112](decisions.md#d112-a-base-changes-by-succession-in-a-space-by-root-replacement-in-an-identity).

**Why it waits.** Partitions are normal, so entries written beside such a
change would be judged under two sets of rules, for good. A succession has
a cut: one boundary, and one meaning on each side of it (R21). No base but
this one exists yet.

**Fit.** A later base that wants changes within a space can define them
itself, and spaces reach it by one succession.

## Letters in conversations, for a mail program

A letter is a message in the conversation it is for ([basics/mail.md](basics/mail.md)), but a separate mail
program cannot read conversations ([apps.md](spec/apps.md)). The author, 2026-12-19: mail programs first keep their
letters in correspondence spaces of their own; later, an approval narrow enough that a mail program sees only the
letters in the person's conversations and their answers, never other messages, so that letters can live where the
conversations are.

## Grants for agents

An agent that acts for a person ("add date night to my calendar") should be able to do one narrow thing without
being made a writer. The author, 2026-12-19: everyday requests go through an inbox: the agent writes what it
proposes into a small space of its own, and the person's own application copies in only what their grant allows,
shown as the agent's; it costs only ordinary entries. For rare, higher-stakes grants (a pre-authorised purchase),
a one-purpose key, after the [recovery device](proposals/recovery-device.md): a persona of the person's with one
key on the agent's machine, added to the one space; when the grant is spent the person's software removes that key
and keeps what the grant allowed, so nothing else it wrote counts. It costs the persona's log about two entries per
grant, which every member holds. No base role ("contributor") until an agent that is not the person's needs one.

## A direct connection as an explicit choice

Members who are not contacts are relayed through a host, never introduced
([D327](decisions.md#d327-members-who-are-not-contacts-are-relayed-not-introduced)). The author, 2026-12-20, may later
relax what counts as a choice to trust, by asking the person: "You cannot connect reliably without a direct
connection. Allow, Disallow." A yes would let a host set up a direct connection for that space alone.
