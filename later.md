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
about 200 members ([spaces.md](spec/spaces.md#distribution)). Beyond that, a
tree of keys in the style of MLS (RFC 9420) reduces rotation to logarithmic
cost and fits in an entry.
It would change how epoch keys are distributed inside a space, and nothing
else.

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
([profiles.md](spec/profiles.md#calls-guidance)). A stream that cannot spare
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

A person's own devices help each other ([D49](decisions.md)), and trusted
contacts can ([D50](decisions.md)). One more thing could make hosts matter less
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
([D76](decisions.md)) a device asks a router only on a network its person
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
([link.md](spec/link.md#silence-and-cookies)), which hardware could do on the
port.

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
node, keyed by the mesh document's name
([evolution.md](spec/evolution.md#fields-in-a-base-node)), need say only
whether this person accepts envelopes carried by others, and how large:
their consent for strangers' phones to carry their mail. Sketched
2026-11-20 ([D74](decisions.md)); not designed.

## Post-quantum signatures

When forging Ed25519 becomes plausible, a new suite adds ML-DSA or SLH-DSA
signatures, as a new base protocol ([evolution.md](spec/evolution.md)).
Each identity moves with a [replacement](spec/identity.md#roots) of the
root carrying `set_protocol`: an entry signed by the old root key, carrying
a signature by the new root key over the entry's other contents, as
`add_key` carries a proof of possession. Larger signatures make entries larger, which matters only for
mailbox envelopes. Those may then carry heads messages instead of entries.

## Software distribution

Applications and updates are published in public spaces by their authors.
Devices follow the publishers they trust. An update is a new file in that
space, and installing it is a local decision. No store and no special
update channel are involved. A device may prefer copies already held by its
contacts' hosts. Protocol extensions travel the same way, through
[protocol publishers](spec/evolution.md#who-decides-which-extensions-to-adopt);
what remains to specify is the layout of a publisher's space and how a
device matches implementations to extension names.

## Agents that stand on their own

Today an agent's trust beyond its keys comes from the humans who vouch for
it, and its guardians are its principals ([apps.md](spec/apps.md#agents-normative-where-marked)).
A person can protect their keys physically and meet their friends; an agent
can do neither. If agents come to run on hardware that binds a key to one
agent and attests to it, such as a dedicated chip per agent, an agent could
hold an identity whose root it protects itself. That would be an
[extension](spec/evolution.md) defining a new kind of key and what its
attestation proves. Until then, agents are vouched for, not trusted on
their own.

## Search and discovery

Finding people and public spaces without global names happens through the
graph: friends' public spaces link to others, and introductions connect
people. A directory is just a public space someone curates, and is only as
trusted as its curator. None of this is protocol.

## Ephemeral conversations

A space policy under which the space is
[succeeded](spec/spaces.md#succession) every few days, carrying nothing
forward, and every member's devices delete the old space and its keys. It
gives disappearing conversations to those who want them, without imposing
that on everyone. A conversation has no owner, so each successor is one
both members' software names; what remains to specify is the policy field
that lets it do so without asking each time, and how the two agree on the
schedule. See
[decisions.md](decisions.md) D4.

## Calls with several people

A call with several people is a
[group made for the call](spec/profiles.md#a-group-made-for-a-call)
([D92](decisions.md)). What that leaves for later:

- **A move nobody hears.** A call that moves to a new group is, for now,
  one call ending and another ringing. A device whose person accepted the
  new group could instead link to the new call silently, its person still
  on the old one, and switch when it hears the mover there, as a device
  [joining again](spec/profiles.md#calls-guidance) already links first and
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

Two things the specification does not yet say, which this work ran into:

- **A member added without the history.** A group whose policy does not
  share history gives someone added later only the keys from then on.
  They cannot open the genesis, nor the entries that gave anyone a role,
  nor the nodes the group's state is made of, so they can neither judge
  the group nor compute its state; and a state handed to them whole
  would hold the very messages the policy withholds. Until that is worked
  out, nobody is added to such a group. A new space is the way a newcomer is
  given nothing from before: for a call, a new group, and for a group
  that is to last, a [succession](spec/spaces.md#succession) with a fresh
  start.
- **A call in a group that is succeeded.** A call belongs to one space,
  and its channels are named from that space's id. Taking someone out of
  a group, or lowering a role, is a succession, and nothing says what
  becomes of a call under way when its group is succeeded.

## Reconciling with less traffic

An open idea, for the sync measurements still to be made. Rateless
invertible Bloom lookup tables (Yang, Gilad and Alizadeh, "Practical
Rateless Set Reconciliation", 2024) let one side send coded symbols, as
many as it takes, until the other can decode the difference between the
two sets: about one round trip, with traffic that grows with the
difference rather than with the sets. That could serve long-delay links
better than a [summary](spec/sync.md#long-delays), which sends a short id
for everything held, and ordinary links better than the drill-down, which
takes a round trip per level. It would be a new sync op beside the two,
with the exact drill-down still the backstop. Worth trying once there are
measurements to compare it with.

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

- **Targets in observed terms.** New [space policy](spec/spaces.md) fields:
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

What remains to specify: the policy fields, the place labels, and whether
holders of a shared space make themselves known to all members or only to
its owner, since a list of holders is a list of machines to seize.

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
