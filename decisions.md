# Decisions

Each entry records a choice, what it replaced, and what it costs. When a
decision is revisited, add a new entry rather than editing the old one.

The previous drafts are in `../tools/specs`. They are referred to here as
"the drafts."

---

### D1. Everything shared is a space

**Choice.** Files, messages, contacts, settings, groups, and public pages
are all spaces: encrypted causal logs with members, epochs, and one merge
model.

**Replaces.** The drafts' separate volumes, announcements, Double Ratchet
messaging, mailbox-specific notices, and the sender-key group design.

**Why.** "I don't want to decide how to share" is a requirement on the
architecture, not the interface. If messages and files travel by different
mechanisms, an interface must eventually expose the difference. One
mechanism also means one implementation of offline editing, merge, history,
membership, revocation, and backup, instead of five.

**Cost.** Spaces are heavier than a chat protocol for a single message:
signatures and a causal graph per entry. On modern devices this is
negligible.

---

### D2. Identity is a log, named by its first entry

**Choice.** An append-only, hash-linked log of signed operations. The name
is the hash of the genesis entry, not a key.

**Replaces.** Per-scope certificates with highest-sequence-wins.

**Why.** Highest-sequence-wins is a rotation rule, not a delegation rule,
and it fails under partition: two devices that rotate apart produce
incomparable states, and a thief can always count higher. A causal log makes
concurrency visible, gives a deterministic rule for revocation that holds
regardless of who saw what first, and turns key theft into a **detectable
fork**. A fork is evidence that friends can act on. That is what makes
social recovery possible at all.

**Cost.** Evaluating a log is more work than checking a certificate chain.
Logs are small, a few dozen entries in a lifetime, so this is a non-issue.

---

### D3. Spaces belong to identities; identities hold one encryption key

**Choice.** Space keys are wrapped to member identities, not to member
devices. An identity's devices share its encryption key.

**Replaces.** Per-device fan-out ("Model B" sessions per device pair).

**Why.** Adding a phone should not require every friend and every group to
do something. With per-device wrapping, each new device changes every space
you belong to, and every member learns your device count. With
per-identity wrapping, adding a device touches only your own log.

**Cost.** A stolen device holds the identity encryption key until rotation.
Removal therefore triggers rotation of the identity key, and of every
space's epoch at its next write. A thief with a stolen, still-unlocked
device can read what was already on it, which is true under every design.

---

### D4. No Double Ratchet

**Choice.** Forward secrecy on the wire comes from the link handshake and
its periodic post-quantum rekey. Stored data is protected by epoch rotation.
There is no per-message ratchet.

**Replaces.** The drafts' Signal-style Double Ratchet sessions per device
pair.

**Why.** The ratchet protects against a specific threat: a server keeps
ciphertext, and an attacker later steals a device's long-term key. In this
design:

- ciphertext on the wire is protected by ephemeral link keys, which are
  discarded;
- ciphertext at rest is on the person's own devices or with their chosen
  hosts, and the person *wants* their history readable on their next
  device;
- a stolen device yields its stored plaintext no matter what the protocol
  does.

A ratchet that is forward-secret against the person's own future devices
works against goal 5, "stop caring which device has what." It is the main
reason multi-device history has been so poor in ratcheted messengers.
Post-compromise recovery is still achieved, by removing the device and
rotating.

**Cost.** Envelopes waiting in a mailbox are encrypted under the space's
epoch key, not a one-time key. If a member's device is compromised before
the next rotation, envelopes still waiting could be read. Mitigation:
rotation on every removal and by entry count, and short mailbox retention.
A future "ephemeral" policy could rotate the epoch per batch of messages and
delete old keys, for people who want disappearing conversations.

---

### D5. Entries are signed, not deniable

**Choice.** Every space entry carries an Ed25519 signature from the author's
device.

**Replaces.** The drafts' deniable, MAC-authenticated messages.

**Why.** In spaces with more than two members, only signatures prove
authorship among members. And the project's founder wants every person to
be able to stand behind their words. Members of a space can prove to a third party what
another member wrote, but only by revealing the space's content, which they
could do anyway.

**Cost.** No cryptographic deniability. People who need it face a threat
model this project lists as a non-goal.

---

### D6. A new encoding, smaller than any profile of an old one

**Choice.** One binary encoding with six types, in which every value has
exactly one encoding, and records preserve unknown fields. Auditability
comes from a canonical text rendering in tools.

**Replaces.** Hashable String, Hashable String Bundles, the Binary Format
layout language, and hash-identified layout documents: four specifications
and two representations per concept.

**Why.** Canonical bytes are required for signatures. Unknown-field
preservation is required for partition tolerance: a device that has been
away for a year must not destroy data written by newer software. A
text-first wire format made every structure exist twice, and its layout
language could not express the formats it named, so prose did the real work
anyway.

**Cost.** A text editor alone no longer shows a document. A twenty-line tool
does.

---

### D7. A purpose-built link instead of QUIC or TLS

**Choice.** A WireGuard-style handshake with ML-KEM, roaming by index,
silence by MAC, and a small stream and datagram layer with three priority
classes.

**Replaces.** The drafts' Noise IK sessions over a minimal UDP profile, and
the option of overt QUIC transports.

**Why.** The drafts were right to use Noise. They lacked streams, flow
control, congestion control, priorities, and roaming, which every real
deployment needs. QUIC provides those, but brings certificate authorities,
in-band negotiation, visibility to scanners, and a specification larger than
this entire project. Writing the needed 10% is smaller and fits better.

**Cost.** A congestion controller and loss recovery are real engineering,
and must be tested against real networks. The specification states required
behavior, not an algorithm, so implementations can borrow proven ones.

---

### D8. Post-quantum key agreement from day one

**Choice.** ML-KEM-768 is mixed into the handshake, the sealing
construction, and a mandatory in-session rekey.

**Why.** Personal archives last decades. Traffic recorded today will be
decrypted by whoever eventually breaks X25519. Signatures stay Ed25519
because forging them later does not expose the past, and the identity log can
change suites when that matters.

**Cost.** Handshakes fill a full 1232-byte packet. Invitations cannot carry
an ML-KEM key, so first contact relies on the invitation secret, plus an
immediate rekey.

---

### D9. Content-defined chunks, encrypted convergently within a space

**Choice.** FastCDC chunk boundaries, per-epoch convergence secrets, and
references that carry the key.

**Replaces.** The drafts' fixed power-of-two chunks with epoch-derived keys.

**Why.** Editing the middle of a large file should transfer only what
changed. That is what makes this a replacement for rsync. Convergence within
a space deduplicates. Carrying the key in the reference makes sharing a
single file trivial and gives blind hosts a way to verify chunks.

**Cost.** Members of a space can tell whether a known file is in that space.
They are members, so they could also simply look.

---

### D10. One reconciliation protocol for everything

**Choice.** Range-based set reconciliation over object ids, with fetch by
id.

**Replaces.** The drafts' per-writer version heads with a twelve-record
limit per message.

**Why.** It works the same for devices that can read the data and for hosts
that cannot. It needs no per-peer state, and it costs a few round trips even
for millions of objects.

*Partly superseded by D113:* the algorithm is rateless set reconciliation
with push; fetching by id stays.

---

### D11. One host role, with several services

**Choice.** Mailbox, rendezvous, relay, and storage are services of one role,
under one grant.

**Replaces.** The drafts' separate mailbox and cache-host roles, and their
separate grant documents.

**Why.** In practice the same always-on device does all four. One grant, one
token scheme, one place in the account space.

---

### D12. No scopes

**Choice.** Authority is expressed as powers in identity logs and roles in
spaces. Application data is typed by profile and kind.

**Replaces.** The drafts' scope tree, read and write scope documents,
per-device scope documents, and frozen suite scope hashes.

**Why.** Scopes were a general capability mechanism, and almost every use
turned out to be one of two things: which devices speak for me, and who may
read or change this data. Both now have direct representations. The cost of
the general mechanism showed in per-device scope documents, per-volume
per-device certificates, and frozen descriptions that no longer describe
what they name.

**Cost.** Fine-grained capabilities, such as "this app may write only this
folder," are not expressible in the core. They can be expressed by giving
the app its own identity and its own space membership, which is cleaner.

---

### D13. Kept from the drafts

These were right, and survive essentially unchanged:

- the principles: no special nodes, no special codes, design for trust,
  physics as the limit of promises, the nomad test;
- consent before delivery, and the small unsolicited unit (the CMU), with
  bulk always pulled;
- delivery tokens with per-token quotas, and "a full mailbox refuses";
- silence to strangers (the drafts' "covert endpoints");
- offline root, per-device keys, mnemonic recovery;
- the physics rule for revocation;
- multicast DNS for local discovery;
- invitations as the start of every relationship.

---

### D14. Physical time is used only locally

**Choice.** Validity and state are pure functions of the set of entries. No
clock, local or remote, affects what a set of entries means. Local time
affects only when software acts: when a guardian chooses to confirm a
recovery, when a device rotates a token, when a reminder appears.

**Why.** Clocks lie, drift, and do not agree across light-minutes. Worse, a
rule that depends on when a verifier first saw something gives a different
answer to a device that joins years later. The recovery waiting period is
real, but it is measured by the guardians, who then sign, so the signature
is what every verifier sees.

---

### D15. Removal authority is strictly hierarchical

**Choice.** No key can remove a key of equal power (except roots removing
roots), and no space member can remove one of equal role (except owners
removing owners). Most devices are device power; one or two home devices are
admins; admins are removed only by the root or by guardians.

**Replaces.** The first draft of this specification, which let admins remove
each other and resolved conflicts by removing both sides.

**Why.** A reviewer showed that equal-power removal can be backdated: a
revoked admin writes a removal with old parents, and it is structurally
identical to a genuine concurrent removal. No rule without trusted time can
tell them apart, so any rule either lets the attacker win races or lets them
grief forever. A strict order gives every conflict below the top a higher
arbiter, and there backdating gains nothing. At the top, roots and owners,
backdating is still possible; D21 says what happens then.

**Cost.** Losing an admin device requires the recovery phrase or guardians.
Losing a phone, the common case, does not.


Amended by D26: owners and roots no longer remove each other.

Amended by D56: in a space nobody removes anyone. The order of removal now
applies to identity logs only.
---

### D16. Guardians decide recoveries; owners can only delay them

**Choice.** Recovery is a `recover` entry plus separate guardian
endorsements. The owner's devices can object, which doubles the waiting
period and alerts guardians, but only guardians can withdraw.

**Replaces.** The first draft's veto, which a thief holding the phrase could
always use, and which made the outcome depend on arrival time.

**Why.** The entire point of guardians is to decide between two parties who
hold the same secret. A veto handed that decision back to whoever holds the
secret. Separate endorsement entries also sync like any other entry, which
multi-signature objects did not.


Partly superseded by D24: guardians no longer withdraw; they decline to confirm.
---

### D17. The phrase is a key pair, not a symmetric key

**Choice.** The recovery phrase yields a hybrid key pair. Its public half is
in the identity log; recovery wraps are sealed to it.

**Replaces.** A symmetric recovery data key, under which every new
encryption key was wrapped.

**Why.** A reviewer showed that an admin device writing a new encryption key
had to hold the symmetric key, so a thief who stole an admin could read
every future key from the public log. With a key pair, any admin can seal
to the phrase, and only the phrase can open.

**Cost.** One ML-KEM key in the log, and one more seeded key derivation.

Amended by D34: the recovery public key belongs to the root key.
---

### D18. Changing guardians waits as long as a recovery

**Choice.** A new guardian set takes effect at each verifier only after the
old delay has passed there, and the old guardians are alerted.

**Replaces.** Guardian changes that took effect at once, judged by each
recovery's causal past.

**Why.** Judging by causal past let replaced guardians recover forever with
old parents. Judging by the latest policy alone would let a phrase thief
install friendly guardians and recover at once. A waiting period gives the
old guardians the same chance to act that recovery gives the owner.

**Cost.** Changing guardians takes a week by default.


Superseded by D25.
---

### D19. Recoveries become final

**Choice.** A recovery is final once its new root writes a valid entry.
Later withdrawals and removals of endorsing devices are ignored. Objections
double the delay only once.

**Replaces.** Recoveries that could be undone at any time by a withdrawal,
and delays that could be doubled without limit.

**Why.** Without finality, a guardian device stolen years later could undo
a recovery and revive the thief's keys. Without a limit, repeated objections
were a veto by another name, which D16 removed.

**Cost.** A guardian who changes their mind after the delay is too late.
The delay is the time to change one's mind.


Superseded by D24.
---

### D20. Removed devices' work is kept only if the owner witnessed it

**Choice.** In spaces, an entry by a removed key, retired or compromised, is
valid only if another of the author's devices built on it while still
trusting the key, or the author later listed it in a `keep` op. Software
witnesses every space before writing a removal.

**Replaces.** A rule that kept retired keys' entries unconditionally, and
kept compromised keys' entries only if witnessed, with no routine witnessing.

**Why.** Unconditional trust in retired keys let a sold laptop write as its
old owner forever. Witnessing without routine meant that marking a phone
lost could discard months of its honest messages. Routine witnesses make the
common case lose nothing, and `keep` covers recovery from nothing.

**Cost.** One small entry per space on each removal. Work a device did that
no other device saw, and that the person does not choose to keep, is lost.


Partly superseded by D27.
---

### D21. At the top, conflicts go to people

**Choice.** A contest between roots of an identity ends only by recovery,
decided by guardians. A conflict between owners of a space splits it: the
original becomes read-only, and each owner may make a copy.

**Replaces.** The claim that a root could end a contest by removing the
others, and that an owner could settle an owner conflict.

**Why.** D15 gives every conflict below the top an arbiter. At the top there
is none, and any rule would let one side win by writing entries with old
parents. Guardians exist for exactly this in identities. In a space, two
owners who each removed the other genuinely disagree, and the honest outcome
is that each keeps what they shared.

**Cost.** A space can split, which software must present clearly. A thief
with the phrase can force the owner to involve guardians.


Superseded by D26.
---

### D22. Prunable checkpoints are barriers

**Choice.** An owner's prunable checkpoint fixes the state at its frontier
for every holder. Later entries apply on top of it, and everything before it
counts as their ancestor.

**Replaces.** Pruning with skeletons, which claimed that pruned and full
holders computed the same state.

**Why.** A reviewer showed that late entries concurrent with the frontier
could reorder moves, block deletes, or change validity in ways only a full
holder could compute. Changing the rule for everyone, not just for pruned
holders, makes agreement exact.

**Cost.** A device that was offline across a barrier has its concurrent
changes applied after the checkpoint's state, rather than interleaved. A late
removal cannot invalidate entries the checkpoint already included.


Superseded by D28.
---

### D23. Encryption keys form a chain

**Choice.** Each new identity encryption key carries every key it replaces,
sealed to itself.

**Replaces.** Wrapping only the current key for new devices and recovery.

**Why.** Spaces rotate only at their next write, so an idle space can stay
under an old key for years. Without a chain, a new or restored device could
not read it, and a guardian whose own key had changed could not open their
share.

**Cost.** About 1.2 KB per replaced key, per key change, in the identity log.

---

### D24. Guardians confirm; verifiers count signatures

**Choice.** Recovery has two guardian steps. `endorse` says a recovery is
wanted and starts each guardian's wait. `confirm`, written after the wait on
the guardian's own clock, is binding and carries the guardian's share. A
recovery is in effect when a threshold of guardians has confirmed it.
Objections double the guardians' wait and bind nothing else. Thresholds are
majorities, and guardian software never confirms two decisions that do not
know each other.

**Replaces.** Waiting periods measured by every verifier, finality by the
new root's first entry, and withdrawals (D16, D19).

**Why.** A third review showed that any rule using a verifier's own clock
gives a different answer to a verifier that joins later. A contact who
received a two-year-old recovery all at once could reject it forever.
Moving the clock to the guardians, who then sign, makes the outcome a fact
about the entries. Without withdrawals, nothing can undo a recovery later,
and releasing shares only on confirmation means no share leaves early.

**Cost.** A guardian who confirms cannot take it back; the wait is the time
to change one's mind. A stolen guardian device can sign with an old log
head, so a recovery is only as safe as a majority of guardians' devices.

Amended by D30 and D31: conflicting decisions freeze the identity, and confirmations live in the guardians' own logs.
---

### D25. Guardians approve changes to guardians

**Choice.** Every `set_recovery` after genesis is confirmed by a threshold
of the guardians it replaces, like a recovery. Each guardian set has its own
random guardian key, separate from the phrase, and changing guardians
rotates the identity's encryption key.

**Replaces.** Guardian changes that took effect after a wait measured by
each verifier (D18), and shares of a seed derived from the phrase.

**Why.** The wait was clock-dependent (D24). Approval by the old guardians
is not: a phrase thief cannot install friendly guardians, and former
guardians cannot recover with old parents without creating a visible
conflict that only both majorities can end. A guardian key per set means
former guardians cannot read data written after they were replaced.

**Cost.** Replacing guardians needs a majority of the old ones to agree.
People should name enough guardians that a majority stays reachable for
years. An identity with no guardians has no protection against a phrase
thief beyond the contest itself.

Amended by D30: a conflict between guardian decisions freezes the identity; nothing ends it.
---

### D26. Nobody at the top removes a peer

**Choice.** Roots never remove roots: a root only replaces itself, and only
a recovery changes roots otherwise. Owners never remove or downgrade owners:
an owner leaves, or succeeds the space. Above space owners stand their
identities, and above identities, their guardians.

**Replaces.** Root-against-root and owner-against-owner removal, judged by
authorization alone, and space splits (D21).

**Why.** The review showed that peer removal at the top let a removed owner
backdate a removal and erase years of another owner's work, and let a
removed root re-contest an identity after recovery. Removing the power
removes the attacks. A compromised owner is a compromised identity, which
its guardians fix; a real disagreement between owners is a parting, which
succession expresses without any rule choosing a winner.

**Cost.** An owner cannot expel a co-owner. They can only leave with the
members who follow them.

*Amended by D56:* a space has one owner, or none.

---

### D27. One kind of removal; the remover decides what to keep

**Choice.** `remove_key` has no mode. In identity logs, a removed key's
entries count only if they are ancestors of its removal, so the removal's
parents say what is kept. In spaces, a removed key's entries count only if
witnessed. Whether software witnesses before removing, for a sold device, or
asks the person, for a stolen one, is a matter of software, not protocol.

**Replaces.** Retired and compromised modes, with different validity rules
in identity logs and spaces.

**Why.** Retirement that kept concurrent entries let a sold admin laptop add
keys forever with old parents. A mode the remover chooses gives the protocol
nothing it can check; a choice of parents does.

**Cost.** A thief's work that the person's other devices built on before
the theft was noticed is kept. Before anyone noticed, it was trusted.

Amended by D33: a recovery also revokes every entry concurrent with it.
---

### D28. History is never pruned by protocol

**Choice.** State is defined over full history only. A device may run light
from its own identity's checkpoint, and fetch history from a full holder
when needed. History itself is bounded by succeeding a space.

**Replaces.** Barriers and pruning (D22).

**Why.** The review showed that a barrier written by any owner could be
forged, could change after holders had pruned, and left pruned holders
unable to evaluate membership. Every fix made the barrier more like a
successor space, so the design now says so directly: a fresh start is a new
space, chosen by its owners, and accepted by its members by joining.

**Cost.** Someone must keep full history for a space to survive the loss of
its full holders. Moving to a successor is visible to members, and late
changes to the old space must be re-applied by hand.

---

### D29. The authority rules are a program, checked by machine

**Choice.** Which identity and space entries are valid is defined by a
small stratified logic program ([model/rules.md](model/rules.md)), with a
checker, a reference evaluator, targeted scenarios for every review
finding, and a fuzzer that writes adversarial histories.

**Replaces.** Validity rules written only in prose.

**Why.** Four reviews in a row found the same kind of flaw: a set of
entries with no consistent reading, or with two. Each prose fix closed one
hole and opened a subtler one, because nobody can check rules with "not"
in them for loops by reading. A stratified program has exactly one result,
and whether a program is stratified is a mechanical check. The fuzzer found
a real flaw (D33) within minutes of running.

**Cost.** Implementers read a few dozen lines of logic beside the prose,
and the model must be kept in step with the specification.

*Amended by D35:* stratification settles that there is one answer, not that
it is the right one. The fuzzer now also checks intent.

---

### D30. What no rule can settle freezes the identity

**Choice.** Guardians who decide both ways under one policy, a root contest
with no guardians, and guardians named by one side of such a contest make an
identity **frozen**: permanently, visibly, and with no protocol way back.
The person starts a new identity, and contacts recognize it in person.

**Replaces.** Conflict rules under which neither decision was in effect,
which let a later conflict revive keys a recovery had removed, or hold an
identity hostage forever (D25); and ignoring decisions under a replaced
policy (D25), which a late confirmation could turn into undoing one.

**Why.** These are cases where no one stands above the parties. Any rule
that picked a winner could be gamed by the loser writing with old parents.
Freezing is honest, and it is monotone, so it cannot be used to undo
anything. The protocol adds capability to relationships people already
have; it need not pretend to replace them when the evidence runs out.

**Cost.** Stated plainly in [identity.md](spec/identity.md#what-recovery-cannot-do):
a colluding majority of current guardians can do anything; a thief holding
a guardian's keys casts that guardian's vote; without guardians, two holders
of the phrase freeze the identity; a phrase that was in use while the
identity had no guardians can freeze it later; former guardians acting
together on a policy they replaced can freeze it. A decision is never
switched off by a later one, so a decision made under a policy already
changed in its own past freezes the identity rather than being ignored: the
fuzzer showed that ignoring it would let a late confirmation undo a
recovery. Starting over is slow and manual,
and scammers will imitate it, so the warnings software shows must evolve
([later.md](later.md#starting-over)).

*Amended by D37, D38 and D39:* the contest rule is now stated through the
policy's controller, a decision that is evidence of misbehaving guardians is
not applied, and a frozen author's entries keep counting where others built
on them.

---

### D31. Guardians confirm in their own logs

**Choice.** `endorse` and `confirm` are entries in the guardian's own
identity log, judged as of their own causal past. A `recover` entry is
signed by the new root key it names.

**Replaces.** Confirmations written into the recovering identity's log,
signed by a guardian key checked at a head the confirmation cited.

**Why.** Judging a guardian's key at a cited head ignored the guardian's own
rules, and let one stolen guardian phrase mint keys at will. In the
guardian's own log, the guardian's revocation rules apply, the guardian's
other devices see every confirmation, and judging each one as of its own
past makes guardianship between friends who guard each other well-founded.

**Cost.** A thief who steals a guardian's device or phrase can still
confirm with parents from before the guardian removed the device, or on a
branch that does not show the guardian frozen. It is one vote per guardian,
however many keys the thief mints, and a majority of guardians is still
needed. Reversing a vote when the guardian is later frozen or loses a device
would let a recovery come undone, which is worse. The fuzzer checks this
with guardians who guard each other in pairs, cycles, and meshes, while
they are themselves contested, recovering, or frozen.

---

### D32. Roles belong to memberships

**Choice.** Each `add_member` creates a membership with a fixed role, and
every space entry names the membership it is written under. Changing a role
ends one membership and adds another in the same entry. `set_role` is gone.

**Replaces.** Roles held by identities and changed in place.

**Why.** With roles held by identities, the role an entry was written under
depended on which role changes were valid, which depended on roles: a loop.
Fixed roles per membership make the layers by role static. They also fix
two review findings: adding an existing member can no longer demote them,
and a removed member can be added again and write.

**Cost.** Sixteen bytes per space entry, and a new membership id after every
change of role.

*Amended by D40:* only a membership's own identity can leave it.

*Superseded by D56:* roles are only given, so an entry has no membership to
name.

---

### D33. A recovery revokes work done without knowledge of it

**Choice.** Every entry concurrent with a recovery in effect is invalid,
whoever signed it, including entries by keys the recovery keeps.

**Replaces.** Recoveries that kept the concurrent work of kept keys.

**Why.** The fuzzer found that a thief holding a key the recovery kept
could add keys with old parents that survived the recovery. A recovery is a
reset to a point the guardians chose; work that did not know about it has
no claim to survive it.

**Cost.** Honest work done on a kept device during the waiting period, by a
device that had not yet seen the recovery, is discarded. Devices sync the
pending recovery during the wait, so this is rare.

*Amended by D38:* this applies to recoveries that are applied, not to those
that only freeze the identity.

---

### D34. The recovery key belongs to the root

**Choice.** The recovery public key is published with the root key, in its
`add_key` or `recover`. A new phrase brings its recovery key into effect at
once.

**Replaces.** The recovery public key in `set_recovery`, which after
genesis needs guardians' confirmation.

**Why.** A review showed that after a phrase was exposed, new encryption
keys were sealed to the old phrase until guardians confirmed a policy
change, or forever without guardians. The recovery key is the root's own
secret, so it needs no one's approval.

**Cost.** None beyond moving a field.

---

### D35. The fuzzer checks intent, not only determinism

**Choice.** Besides one answer for any set of entries, the fuzzer checks
what the answer should be: guardians following the software rules never
freeze an identity; an honest owner keeps its membership and everything it
wrote; removals go strictly down in power; a key removed by a recovery
gains nothing; nobody can invalidate a member of equal or higher role, and a
non-member cannot affect anyone; freezing an author keeps what others built
on it. Histories include honest actors whose software follows the rules,
thieves, and strangers. Determinism is also checked across Python hash
seeds, in separate processes. Each fix was checked by putting the flaw back
and watching the fuzzer find it.

**Replaces.** A fuzzer that checked only determinism, monotonicity, and two
structural properties.

**Why.** A cold review of the program (V1–V11) found that the machinery for
one answer worked, but the answer was wrong in ways no property looked for:
anyone could end an owner's membership; a stolen phone could erase its
owner's history; a key's power depended on hash order; guardians obeying
the rules could freeze an identity. Each of these is a statement about
intent, and each is now a property.

**Cost.** A slower fuzzer. The intent properties are themselves claims that
can be wrong or incomplete; what they leave out is listed in
[model/README.md](model/README.md).

---

### D36. Guardians confirm in a chain

**Choice.** Guardian software confirms decisions under one policy only in a
chain: each new one descends from every one it already confirmed, and those
that are changes of the policy must be dead, meaning that more than *n − t*
guardians have confirmed decisions concurrent with them.

**Replaces.** A rule that let a guardian confirm a change after confirming a
decision that descended from it, so guardians each obeying it could freeze
an identity; and that left a split vote between two changes deadlocked
forever.

**Why.** Two decisions that freeze an identity both need a majority, so some
guardian confirms both. The chain rule stops that while both could still
take effect, using only what the guardian knows for certain: its own log.
Deadness lets guardians move on from a split, because a dead change can
never reach its threshold again.

**Cost.** Moving on from a split needs enough of the other guardians'
confirmations to prove the split dead. With an odd number of guardians, the
ones who have not voted must break it.

---

### D37. A policy without guardians names its controller

**Choice.** A `set_recovery` that drops every guardian names, in field 8,
the root that may change the policy afterwards. The genesis root controls
the genesis policy. A root that replaced the controller in turn also
controls it.

**Replaces.** Any root "before revocation" may change a policy without
guardians, computed by a parallel set of rules.

**Why.** A review showed that a root removed by a recovery could, once the
guardians later agreed to drop themselves, name its own guardians and take
the identity. Who controls the policy is now fixed by the shape of entries,
which is also what keeps decisions monotone, and the parallel rules are
gone.

**Cost.** A field, and a change that drops guardians without naming a
controller leaves the policy unchangeable.

---

### D38. Evidence of misbehaving guardians freezes, but is not applied

**Choice.** A decision that is evidence of guardians deciding both ways
stays in effect, so nothing later undoes a decision, but it is not applied:
a recovery among them removes no keys and revokes nothing.

**Replaces.** Applying such decisions and freezing.

**Why.** Former guardians acting on a policy they had agreed to replace
could, by backdating a recovery, remove every key of the identity, which
destroyed spaces for everyone the identity had shared with. Freezing is
enough.

**Cost.** None found.

---

### D39. A frozen author's entries count as far as others built on them

**Choice.** A space is evaluated once as if no author were frozen. A frozen
author's entries then count if they are in the causal past of a valid entry
by an author who is not frozen. Software does not build on entries of an
author it knows to be frozen.

**Replaces.** Rejecting every entry of a frozen author.

**Why.** Those who can freeze an identity (former guardians, an old phrase)
could otherwise destroy every space the identity created or added people
to, including everyone else's work. What others built on was written before
they knew; nothing new counts. Only valid members keep a frozen author's
entries, so a stranger cannot.

**Cost.** A second evaluation of a space whose members include a frozen
identity. A frozen author's last entries that nobody built on are lost.

*Superseded by D58.*

---

### D40. Only a membership's own identity leaves it, and leaving voids only its own key's concurrent work

**Choice.** A leave or `succeed` counts only if written by the membership's
own identity, under that membership, after its creation, with a signature
that counts. Around a leave, only entries signed by the same key are void.

**Replaces.** A leave that any author's entry could write by naming the
membership, and that voided everything concurrent with it.

**Why.** A review showed that anyone, even a non-member, could end an
owner's membership and with it the whole space; and that a stolen phone
could backdate its owner's `succeed` and erase the owner's history. Same-key
voiding still stops the device that left from writing on by backdating.

**Cost.** A member's other devices can write concurrently with a leave they
had not seen, and those entries stand.

*Superseded by D56:* leaving is a statement and voids nothing. Only the
owner's `succeed` ends a space.

---

### D41. A key is named once, and removals go down in the rules

**Choice.** An `add_key` of a key already named in its causal past, or a
`recover` naming one as its new root, is invalid. A key's power is the one
its first `add_key` gives it; a key first named at two powers concurrently
never counts. The proof of possession covers the power. The rules, not the
input facts, check that a removal goes strictly down.

**Replaces.** Power read from whichever `add_key` came first in a hash
table's iteration order, and a proof that could be replayed at another
power.

**Why.** A review showed that a stolen admin could re-add an honest admin as
a device by replaying its proof, and then remove it, and that whether this
worked depended on Python's hash seed. Fixing power by the entries' shape
removes both.

**Cost.** A device that returns after removal needs a new key.

---

### D42. The core is frozen; extensions are named by hash

**Choice.** The small-integer kinds, ops, and fields are one frozen base
document, named by its hash. Everything new is an extension, named by the
hash of its document and used in place of a number. Each extension is
critical or ignorable. A verifier that meets a valid entry using a critical
extension it does not know stops trusting that log from there on, and says
so. Identities and spaces declare what they speak with `set_protocol`, which
replaces `set_suite`. Devices adopt extensions endorsed by publishers their
person follows ([evolution.md](spec/evolution.md)).

**Replaces.** A registry of core kinds that someone would have to keep, and
`set_suite`.

**Why.** Once the project is open, nobody should be its arbiter. Numbers
need a registrar; hashes do not. Two communities extending the core
independently must never give one number two meanings, because the result
would be identity logs that are valid in one place and invalid in another,
with no one told. Hash names make collisions impossible and disagreement
visible.

**Cost.** Thirty-two bytes per extension op. Agreement on validity holds
among verifiers that know the same extensions, not across all of them; one
that knows less accepts less, and says so.

---

### D43. Applications hold no keys; agents hold their own

**Choice.** On each device one Cardinal service holds keys, logs, and
spaces. Applications reach only the spaces the person grants them, by
choosing in a picker the service draws, and see members as opaque handles.
Their writes are signed by the device, as the person. An application that
must act on its own is an agent: its own identity, a member only where
added, shown as its principal's agent when the principal added it
([apps.md](spec/apps.md)).

**Replaces.** Nothing in this specification; it completes D12, which
dropped scopes and said apps could be given their own identity.

**Why.** The question is what a poorly trusted application, such as a
mini-game with friends, can learn. Scopes answered inside the protocol, at
great cost. The powerbox answers at the boundary the person can see, and
the protocol only ever sees an identity writing to a space. Friends connect
through the ordinary co-member rules, so nothing new is needed for the game
to be played together. Most applications never hold a key, so they cannot
leak one.

**Cost.** Isolation is only as good as the platform's sandbox. Agents that
verify entries learn their co-members' identity logs.

---

### D44. Reveal a field only to those who need it, only when it is used

**Choice.** The identity log names guardians only by salted commitments; a
guardian is revealed only by its own `endorse` or `confirm`, which carries
the salt. Device names are not in the log at all. Identity entries carry no
time. A [table](architecture.md#who-sees-what) states what each party sees.

**Replaces.** Guardian identity ids in `set_recovery`, visible to everyone
the log was synced with; the display label in `add_key`; and a time on every
identity entry.

**Why.** Metadata invites attacks outside the protocol. Anyone who wants to
take an identity by force goes after its guardians; anyone tracking a person
learns from when they change devices. Hiding these is not a cryptographic
guarantee, since a guardian can always be found some other way, but it
stops many attacks from starting. Verification never needed them: a
commitment is checked when the guardian acts, which is the only time its
identity matters.

**Cost.** Confirmations must be delivered with the guarded identity's log,
since verifiers no longer know which guardians' logs to fetch. The number of
guardians and the threshold stay visible.

---

### D45. Copies are counted by what was seen, not by what was claimed

**Choice.** Software counts a holder as a copy only after random chunk
checks through the ordinary `blob` service. A holder that fetches a chunk
stops counting until it passes checks again, so a rebuild after a disk
failure needs no declaration. Holders that fetch the same chunks
repeatedly stop counting. Redundancy targets, place labels, and archives
are left to [later.md](later.md#redundancy-targets-and-archives).

**Replaces.** The account space's record of which devices and hosts hold
copies, taken as the count.

**Why.** "N copies, survives N-1 failures" assumes the copies are real and
fail independently, and neither can be verified without owning the
hardware. A count of copies seen recently is something software can
measure and state honestly. Checks look like ordinary requests, so a
holder cannot keep only what is checked, and counting by observation makes
an honest rebuild and a missing copy the same thing: not held right now.

**Cost.** A holder that relays chunks from a third party, or two holders on
one disk, still pass. Catching deliberate deceit is left to the people
involved. Checks cost a little bandwidth.

Amended by D46: fetching no longer stops a holder counting, and counting
copies is guidance, not a requirement.

---

### D46. Only a missing chunk fails a holder

**Choice.** Counting copies is guidance: each device chooses how far to
look, from trusting the account space's record, to spot checks, to looking
for anomalies such as answers slower than the holder's round trip. Spot
checks are the reasonable default. A holder fails only by not producing a
chunk it should keep, or producing a wrong one. Fetching, once or
repeatedly, is never held against it.

**Replaces.** D45's rules that a holder that fetches stops counting until
it passes checks after a wait, and that one fetching the same chunks
repeatedly stops counting.

**Why.** A check is an ordinary request, so a device cannot tell another
holder's check of it from a fetch: two holders checking each other would
reset each other forever. Working around that took allowances by volume,
waits, and rechecks during checks, and none of them caught a holder set on
cheating. What matters is whether the chunk is there, and a check sees
that directly: a rebuilding holder fails while chunks are missing and
passes once it has them, still with nothing declared. Catching deceit pays
off only once holders cannot be trusted. Until then, checks find accidents
and show the state of the data from tests rather than assumptions.

**Cost.** A holder that keeps nothing and fetches each checked chunk from
elsewhere as it is asked passes. It passed under D45 too, by relaying.

---

### D47. Paths kept on one device are listed in a file

**Choice.** A `.cardinalignore` file in a folder lists, in gitignore
syntax, paths that each device keeps to itself and never writes to the
space ([profiles.md](spec/profiles.md#paths-kept-on-one-device)).

**Replaces.** The files profile's folder field 1, a list of glob patterns
stored on the folder node, which no implementation used.

**Why.** A file is easier to reason about: it is seen and edited with any
editor, it comes along when a folder is copied in, and its syntax is one
people already know. Patterns in a node field are invisible, need a
command to see or change, and would have needed a syntax of their own.

**Cost.** The sync engine reads a file's content to decide what to sync.
Files under 1 KiB are stored inline in entries, so every device holding
the state has them; a larger one is read once its chunks are here.

---

### D48. Every device carries the news

**Choice.** A device that writes to a set, or stores objects new to it, tells
a few peers entitled to the set, and they do the same
([sync.md](spec/sync.md#notices)). Which peers and how many is each device's
own choice. In a large space a device keeps sessions with its own devices and
about six others, chosen at random. A writer deposits in the mailboxes of at
most about eight offline members per write, and not again for a member until
it has heard from them. `heads` works for any set, and devices ignore `sync`
ops they do not know.

**Replaces.** The rule that a writer sends each entry to every online device
of every member, and to the mailbox of every offline one; the rule that all
sync traffic is background; and the step of token rotation in which each
member deposits its reach node with each other member.

**Why.** Fan-out from the writer costs the writer in proportion to the space,
and fails when the writer cannot reach someone that others can. Passing news
on costs each device the same small amount, and gives every device several
paths. Sets already say what is new, so a notice stops by itself, with no hop
count or message ids. Reconciling already guarantees convergence, so notices
only have to be fast, not reliable, and one `heads` message covers everything
before it, so a later notice repairs a lost one. All of this adds no message
type: `heads`, `want` and `objects` were there.

Simulated with 600 devices (200 members with 3 each), each opening 6 sessions
and telling up to 8 peers: a notice reaches 100% of them in about 6 hops, and
99.99% of live devices when a fifth are silent, for about 6 notices per
device. With 3 sessions each, the worst run reached only 0.2%, when a writer's
neighbours were all silent, so "a few" means about six. A writer that had
sent 600 messages sends 8.

A device does not announce an object before its parents, and while it holds
an object for missing parents, any notice for that set sends it back to
reconcile. Without these, a device that reconciled too early, with a peer
still fetching the parents, ignored the next notice, because it named an object
already held, and waited minutes for the periodic reconcile. The stress test
showed this happening before there was any forwarding.

A rule that every device deposits for a few offline members would have been
worse than the old one: 150 online devices each making 8 deposits is 1,200 per
write. Someone offline is in no hurry, and needs only one waiting notice, so
only the writer deposits, and only until it has heard from them.

**Cost.** A device hears most news several times, which is the price of not
coordinating, though each copy is tiny. News takes several hops instead of
one, so a space of many members is a little slower to reach everyone than a
direct send to a device that was reachable. A member of a large space who
returns when nobody else is online sees only that something changed, until
someone is. Notices are interactive, so a peer could misuse that class, but
only on its own session.

**Left open.** Live streams ([later.md](later.md#live-streams)) need their
own sequence, a way to find peers without a member list, and agreements with
deadlines. Nothing here stands in their way: the duty to pass news on is
stated for any set, fan-out and peer choice are local, no field ties a notice
to a space or a member list, and a new notice op is ignored by older devices.

---

### D49. A person's devices help each other

**Choice.** Each of a person's devices offers `rendezvous` and `relay` to the
others, with no grant, whether or not it is a host or can receive connections.
They also tell each other where they have reached their own devices. Help goes
one hop, and a device on battery or a metered connection should not relay.

**Replaces.** The rule that only a host, under a grant, introduces devices and
relays for them. D11 stands: a host is still one role with several services.

**Why.** Neither service takes anything a host alone has. A session already
shows a device where its peer is, as `link.md` says of STUN: every peer does
that. So the network no longer stops helping itself when a host is lost. Hosts
are few, and a target; the devices of a person are many, and their addresses
are in no list. This keeps working through a denial of service against hosts, a
home server that is switched off, and the setups of people who will never run
one.

It also does much of what a mailbox would for a returning device. Any of a
person's devices can tell a device what it missed, so one that comes back needs
a way in and nothing more.

Tested with simulated NATs and a device that was not a host: two devices behind
NATs were introduced in 14 ms, stayed connected when it left, and when their
NATs could not be punched it relayed between them.

**Cost.** Hosts cannot go. A device with no session has to reach something that
can receive a connection, and when every device of a person is behind a NAT and
all their sessions have ended, only a host or a forwarded port will do. A helper
sees that two of its own devices are talking, which it could tell anyway. A
device can only relay within what its own uplink allows, and more messages pass
between a person's devices.

Trusted contacts can help too ([D50](#d50-connections-follow-trust)), and devices
could open their own ports ([later.md](later.md#help-beyond-your-own-devices)).

---

### D50. Connections follow trust

**Choice.** A person knows others in three ways: trusted contacts, whom they
know and trust with information about them; contacts, whom they know and do
not; and members, whom they have only been told about, through a space they
share ([contact.md](spec/contact.md#who-a-person-knows)). All three are
remembered. A device opens link sessions only with its own devices, its hosts,
and trusted contacts who trust it back, and a session between those may carry
any set both are entitled to. Everyone else is reached through a host, or
through a member connected to both.

**Replaces.** The rule that accepted members may connect to each other
directly; neighbours chosen at random among all members, now among trusted
contacts who are members; the limit of a session to one space, which now applies
only to a session reached with a token; and a host telling a requester who is
online and where before the device concerned agrees.

**Why.** A direct session shows each side the other's address. In a space of 200
people, the old rule gave a home address to all of them, which is more than the
first line of `contact.md` promises, and more than a shared interest should
cost. D44's reasoning applies: what is not revealed cannot be used against
someone. Between trusted contacts it costs nothing: naming a space both hold
reveals nothing to either, so one session can serve them all.

Knowing someone here is meant in the weak sense. Years of experience of a
pseudonym is knowledge of that identity, whoever is behind it, and trust in
agents will develop the same way. A person can be right or wrong in trusting
someone, and a protocol cannot fix that. It can only make it easy for the trust
in a person's mind to be reflected in the cryptography. So the levels are each
person's own, run one way, and are never sent. A device that does not trust
another answers it with the same silence it gives a stranger, so nobody can tell
how they are regarded. Members are remembered as well as contacts, since
impersonation matters even when there is no trust.

Invitations and introductions make trusted contacts, because ordinary people
mostly connect to other ordinary people, and it is only sometimes that a relative
is a scoundrel or an idiot. Both can do damage, and you still want to be
connected to them. So either side can choose **through hosts only** when sending
or answering an invitation, and **no introductions** can be set on any identity
at any level. The second stops what comes through someone without stopping what
they say: a friend's friend who keeps connecting with scammers can still be
read, while the scams stop there.

Holding a space already makes a member a carrier
([D48](#d48-every-device-carries-the-news)), so a member connected to two
others passes their entries between them with no relay and no new message.

**Refuse** is the one setting stronger than these, for someone a person wants
nothing to do with: no session by any route, tokens revoked, no introductions,
hidden, and a warning if someone adds them to a space with this person. An
identity takes years to build, so being refused puts a real cost on spam and
scams. It is as private as every level here. A refusal is never sent, and the
protocol offers no way to share one: a shared list is a way for people to punish
each other, and that is no job for a protocol. Blocking someone in one place
needs nothing new, because membership already does it, by `remove_member`,
unfollowing, leaving or muting, and that leaves the relationship alone.

**Cost.** A space no longer holds together by random choice. In D48's simulation
3 sessions each reached as little as 0.2%, and whom people trust is less even
than that, so a group of two circles with nobody trusted in both can split until
a host joins them. Large groups will depend on hosts, against the aim of needing
them less, and a household, where everyone is a mutual, will not. This is taken
on purpose: where the trust between people is not enough for robust
communication, they can get better guarantees, with hosts, or build more trust
and become mutuals. Trust by default will sometimes be misplaced, and a person
has to say so when it is. Being moved down can be noticed if someone watches for
it.

*Amended by D56:* taking someone out of a space is a succession. There is no
`remove_member`.

---

### D51. Calls go where they are quickest, carried by whoever can help

**Choice.** A group call's sound settles into a tree for each voice, held twice
over, by what each device sees for itself: a link that brings a voice a device
already has from two others is told to stop, and one that says it has frames a
device lacks is asked to start again (Plumtree: Leitão, Pereira and Rodrigues,
"Epidemic Broadcast Trees", SRDS 2007). Frames are signed by the device
whose voice they are. A device that is plugged in and not on a metered network
helps others: it relays for its person's devices and carries its groups' calls,
whether or not its person is on them. Nothing else about a device decides that.
Links are made again whenever a session comes back, and calling a group with a
call going on joins that call.

**Replaces.** Passing every frame on every link; frames whose voice was only
claimed; links made once, when a device answered; a call that a person who left
could not get back into; and the sense that always-on devices are a kind with
duties of their own.

**Why.** Passing everything everywhere is robust and costs the square of the
group: ten people who all know each other would each send every voice to eight
others. Picking links by latency alone can split the call into islands. The
answer in the literature is to start with everything, let duplicates show which
links are not needed, and keep those as spares that can be called back. That
needs no coordination and no map of the group, and the tree it leaves follows
the quickest paths, since a link is kept because its frames came first. Keeping
two links per voice instead of one means a link that goes loses no sound while
the tree heals.

Carrying by condition and not by kind follows from what a device can give: any
device that is plugged in with a good connection to several people should take
part in routing. Always-on devices matter because others can reach them, through a
forwarded port or a public address, not because they do anything a device that
happens to be on cannot. A phone on its charger at home helps as much as a
server. So a member who knows two people who do not know each other bridges
them as long as one of their devices is plugged in, even when they do not pick
up.

Signing matters once a call includes people who do not know each other, or
someone added under another name: without it, anyone on the call could speak
as anyone else. For the same reason nothing a single member says is taken on
trust: a device checks even frames that come straight from their device,
remembers each voice's recent numbers so nothing is played twice, ignores
routing words about voices that are not in the group, carries one call per
group however many rings come, and joins a call another device says is going
on only once it hears someone else on it. An independent review found each of
these open before they were closed, and a test now attacks each one.

**Cost.** A signature is 64 bytes on frames of about 80, which nearly doubles
what a voice costs on the wire. TESLA (Perrig et al., 2000), or signing batches, would cost less but
adds delay; for calls a signature is checked only when a frame is new, so the
computing is small. A device
that carries a call uses its uplink for others while plugged in. And a device
cannot tell whether its network is metered on every system: Linux takes none to
be, so a laptop on a phone's hotspot helps until its software says otherwise.

---

### D53. Conversations show messages as they arrive

**Choice.** A device shows a conversation's messages in the order they
became valid on it, and what became valid together in log order. An entry
still waits for its parents. Log order still settles conflicts in state.

**Replaces.** Showing messages in log order.

**Why.** Log order is where an entry's parents put it, not when it was
written, so a message written with old parents sorted into what others had
already read; and among concurrent entries the smallest id comes first,
which a writer can choose by trying variations. Placing each message where
history merged it, rather than where it branched, is the intent, but every
version of that computed alike on every device can be steered:

- If a writer's own later entries count as merging, a member who backdates a
  chain of messages has each one merged by the next, and the chain sorts
  back to where it branched.
- If only another identity's entries count, then in a conversation of two,
  Ana's run of messages is merged only when Mal next writes, while Mal's
  backdated message is merged by Ana's ordinary next one. Mal's message then
  sorts above the run Ana had already read, and the only second member it
  took was the victim.

Doing better needs agreement between members, as consensus protocols such as
Hashgraph reach. The order a device came to hold things in is the merge
point as that device saw it, cannot be steered by anyone else, and is what
Matrix clients show for live events, with history fetched later in graph
order. For state, log order is still right: an op written with old parents
sorts earlier, where it loses "later wins", and choosing an id to sort later
gains only what writing later gives anyone.

**Cost.**
- The order lives on one device. It is not part of the canonical state or of
  checkpoints, so a device that reinstalls, restores, or starts from a
  checkpoint shows that history in log order, where a message written with
  old parents sits among them.
- Two devices, even one person's phone and laptop, can show messages written
  at the same moment in different orders.
- What counts as arriving together depends on how a sync is batched.

---

### D54. The folder promises what a disk promises, and no copy goes until another is seen

**Choice.** A write flushed to the folder survives a crash or power cut of the
device, and is committed when the device starts again. A commit is a snapshot
of what is on disk: a file written continuously is committed every 2 seconds
whatever its state, and keeping it consistent is the application's part. A
chunk is renamed into place only after it is flushed, and checked against its
id before it is reused. A device drops a chunk current state references only
by Lock, Check, Delete against a full holder its account space names, and
tells the person when it is full and can free nothing.

**Replaces.** A folder whose durability was unspecified, and on-demand
retention limited only by its budget.

**Why.** The review of 2026-11-05 found four ways the folder lost data: edits
not yet committed were lost on a crash even after an application flushed
them; a file written more often than every 200 ms was never committed while
it was written; a chunk renamed into place before it was on disk, and reused
because a file of that name existed, could spread a truncated chunk to every
device; and a phone over its budget could delete the only copy of files it
wrote offline. Applications are written against what a disk promises, so the
folder makes the same promises and no others. No file system offers a flush
that commits only a consistent state, so consistency across writes belongs
to the application, as it does for any copy. Missing data is far worse than
the small delay of flushing a chunk before naming it. Lock, Check, Delete
comes from the discussion of partial retention: a device that stops answering
for a chunk before it checks another cannot be counted by that other while it
deletes, so two devices checking each other never both delete.

**Cost.** A flush before each chunk is named, and a hash of each chunk read
from disk. Checking that a holder keeps a chunk fetches it back, as a spot
check does, so freeing space costs the transfer of what is freed; a proof of
possession would cost less. A device whose person has no full holder keeps
everything it holds, and fills sooner, saying so. Another device can open a
database committed mid-write in a state its application would not have left
it, until the next commit.

---

D52 and D55 are not in this file. They were drafted on the branches
`space-validity` and `frozen-members`, never merged, and replaced by D56 and
D58. The drafts are kept under the tags `superseded/space-validity` and
`superseded/frozen-members`. D53 was written with D52 and is carried over
from it.

### D56. A space only grows, and has one owner

**Choice.** Nothing in a space takes anything away. Members are added and
roles are given; no member is removed and no role is lowered in place.
Removing someone, lowering a role, or dropping a member who can no longer be
trusted is the owner [succeeding](spec/spaces.md#succession) the space with a
new one. A space has one owner, the author of its genesis, or none; a space
with no owner has fixed members, who end it together. `remove_member` is
gone, `leave` is a member's statement, and an entry no longer names a
membership.

**Replaces.** Removal and lowering in place, judged entry by entry against
whatever was written at the same time: the space half of D15, D32 and D40.
Several owners, any of whom could succeed a space (D26). And D52 and D55,
which were drafted and never merged.

**Why.** Reconciling needs agreement, and taking something away is where
agreement is hard. An entry written before its author heard of a removal and
one written afterwards with old parents look the same, and no rule without
trusted time tells them apart (D15). Every answer so far was a rule about
what is concurrent with what: layers by role, memberships as objects, a
leave that voids only its own key's work, a lowered admin's additions, and
then messages kept if someone who had not heard built on them. Each closed a
finding and left the next. A succession needs no such rule: the successor's
genesis says who is in it and what it starts from, and nothing in it is
older than that. The specification already had it, for owners who part and
for bounding history. One way to take something away is enough, and
[principles.md](principles.md) says to delete the other.

What is left is settled by each entry's own causal past, so a device judges
an entry once. That also removes, at its root, the cost a review found:
judging every entry against every other, on each new message.

One owner follows from the first choice. A succession has to be followed
without asking, or each removal would stop to ask every member. With two
owners, whose successor to follow would need a rule, and either of them, or
a thief holding one of their devices, could win it, with nobody above them.
With one owner every conflict is between one person's devices, which their
identity log settles. This is D26 taken one step further: nobody at the top
removes a peer, so at the top there is one.

**Cost.**

- The owner is the only one who can remove anyone. Two parents can both add
  to a family group; one of them can remove. If the owner is gone or frozen,
  the members can still talk and add, and any of them can start a new space
  from what they hold, which the others join by hand.
- A member who should go can keep writing until the owner acts. Sessions and
  keys cut off a member who left or is frozen sooner than that (D58).
- A removal costs a wrap for every member and a new snapshot of the state:
  in proportion to the space, not to the change.
- A removal changes the space's id, so everything that names a space has to
  follow a succession (D57).
- What a member wrote just before being left out, and nobody had seen,
  stays in the old space. D52 would have kept the part someone had answered.
- A relationship has no owner, so its policy and protocol are what its
  genesis gave it until both members start afresh.
- A member who was left out can go on writing in the old space, with old
  parents, entries that are valid there. They are outside the cut, so nothing
  carries them and no device that followed shows them, but a device that has
  not yet followed takes them like any others. Removal in place voided them.

---

### D57. A succession carries a space across whole

**Choice.** A member's device follows a successor made by the same owner
without asking, after checking that its initial state is the old space's at
the cut it names. That state is fixed for good: the genesis pins the
identity logs it was judged with. A successor made by anyone else is an
offer. The initial state carries every node under the id it had. Chunks keep
their keys and stay where they are. The old space's tokens serve the
successor until each member replaces its own, and what a person arranged for
the old space holds for the new one.

An entry the successor does not carry is posted again by the device that
wrote it, and by no one else: application ops only, never without asking
into a space with someone the work was written without, and a change is
posted **beside** whatever its writer had not seen, never over it. A
successor marked a fresh start is followed by nothing. Of several successors
that one owner's devices named, the one with the smallest id stands.

A `succeed` and a successor's genesis are never witnessed by being built on.
If the key that signed them is removed, they count only if kept: when the
person confirms the succession on another device, when the device is
retired, or when it is lost and the person says so. A hand-off is kept only
if the person says it was theirs.

**Replaces.** A successor that every member was offered and accepted;
entries concurrent with a `succeed` shown as changes to re-apply by hand;
and an initial state "computed from the `succeed` entry's causal past",
which had no single meaning once two entries could name one successor, and
which changed whenever a key was removed afterwards.

**Why.** Once a succession is the ordinary way to remove someone, it has to
be invisible to everyone it does not concern. Nothing bulky needs to move. A
reference carries its key, and a member left out already held every key the
old space had, so encrypting old content again would protect nothing.

Devices must agree on whether to follow, or a removal splits the group. So
what they check cannot depend on when they check it. The state at the cut is
judged over the cut's own causal past, with the identity logs as the genesis
pins them, and a key removed later changes nothing about it.

Work by members who had not heard of the succession is moved by no rule,
because only a holder of both spaces could check where it came from, and a
member who joins later holds one. The author's own device can say it again
with no question of authority. `beside` exists because a new entry in a
successor descends from its genesis and from everything written there
since: without it, an edit posted again would silently replace edits its
writer never saw, where before the succession they would have stood in
conflict. Control ops are not posted again, because the owner may have
ended the space to undo exactly what they did.

Building on an entry is something a device does without its person. If
that were enough to make a succession last, a thief's would last as soon as
the owner's laptop followed it, and a second review showed what that costs:
a succession with an empty cut carries nothing, so one stolen phone could
empty a space for everyone, for good. So what ends or begins a space is
kept on purpose or not at all, and an unkept succession by a removed device
never happened: everyone returns to the old space, and nothing is missing.
Where a succession only changed who is in the space, the owner can keep it
and put it right in the successor, since whoever held the device could act
only as the owner. A hand-off is the one thing the owner could not undo
from inside, so it is never followed, or kept, without a person saying so.

**Cost.**

- Four fields on `start`, two on `succeed`, one on `create`, two in the
  canonical state, and a flag on `set` and on `delete`.
- A succession lasts past the loss of the device that made it only if it was
  kept. A person with one device, who loses it, has every succession they
  made to keep or lose when they remove it.
- A key of the owner that is still in effect can name a rival successor
  with old parents, long after everyone moved, and if its id is smaller it
  stands until that key is removed. Nothing tells a stolen device doing
  that from two devices that had not heard of each other.
- Work is not posted again, without asking, into a space with someone it
  was written without. After two successions that left different people
  out, or a removal that fell, people are asked.
- An entry that was valid at the cut and is voided afterwards, because its
  key was removed later, stays in the successor's state until someone
  deletes it there. Removal in place dropped it by rule.
- A change posted beside can show a conflict that the full history would
  have settled.
- Posting again depends on the device that wrote an entry coming back. If it
  never does, the entry stays in the old space. Members who answered each
  other across a partition wait on each other's devices.
- While tokens are being replaced, a member who was left out can still fetch
  the successor's ciphertext from hosts, and fill a mailbox up to its quota,
  as after any rotation.
- Until the owner removes it, a stolen owner device can move a group, or
  offer it to a stranger.
- Two of an owner's devices that each succeed a space before hearing of the
  other leave one side to move again.
- In a space with no owner, a proposal that was not taken up cannot be
  withdrawn. The other member can take it up later, and the proposer's
  device then asks its person instead of following.
- A public space's address changes with every succession. Readers follow
  the old one forward.
- A member who was away through several successions needs each space on the
  way to check the next. Where one is gone, the member is asked instead.

---

### D58. A frozen member is cut off, not voided

**Choice.** Whether an author is frozen plays no part in which space entries
are valid. A frozen identity is cut off by what already cuts people off:
devices open no session with it, writers leave it out when a space's keys
next change, and the owner leaves it out of a successor. A succession
written by a frozen owner is not followed without asking.

**Replaces.** D39's second evaluation of a space, under which a frozen
author's entries counted only as far as others had built on them; and D55.

**Why.** D39 answered an earlier rule, "reject every entry of a frozen
author", which let whoever could freeze an identity destroy its spaces.
Holding nothing against a frozen author's entries gives the same protection
with no rule at all. What freezing says is that someone else may hold the
identity's keys for good. That is a reason to stop sharing with it, which
keys and a succession do. It is rarely a reason to distrust what it writes:
in both ways an identity freezes, the keys that sign space entries are still
the person's own devices. A phrase thief's root cannot add keys while the
identity is contested, and a recovery that is evidence of misbehaving
guardians is not applied (D38). Voiding their new work protected nobody.

**Cost.** One path is weaker than under D39. A recovery that was applied
stops being applied when a decision that conflicts with it comes into effect
(D38), so the keys it had removed count again, in an identity that is now
frozen. Whoever holds one of those keys can write in that identity's spaces,
and what reaches a member is valid, until writers change the keys and the
owner succeeds the space. Under D39 such an entry counted only if a member
who had not heard of the freeze built on it. Getting there takes a majority
of an identity's guardians misbehaving or stolen from. In a space with no
owner, the other member can only stop using it.

A frozen admin's keys can also still add someone, with old parents, and
start an epoch. Writers who know of the freeze use no epoch it starts and
wrap for no one it adds whom they had not heard of. A writer who has not
yet learned of it does both, until the owner succeeds the space.

---

### D59. An id says who signed

**Choice.** A signed object's id covers its body and the keys that signed
it: `BLAKE3` of `{1: body, 2: keys}`. A sealed entry's nonce is a keyed hash
of the whole signed object it seals, not of the entry id.

**Replaces.** An id that was the hash of the body alone, with signatures
outside it "so adding a co-signature does not change what was signed". No
kind of object ever used a co-signature.

**Why.** Found by building it. The body alone did not say who signed, so
anyone holding a key could sign someone else's entry again: the same entry
id, another signing key, another sealed entry. The rules read one signing
key for an entry and nothing said which. A device that kept the first form
to arrive judged the entry by whichever key that was, so a member could void
anyone's entry on a device by getting there first, and two devices holding
the same entries could disagree. The same was open in identity logs. An
implementation can work around it, by keeping every form and choosing a key
by a rule, but each implementer would choose a different rule.

With the keys in the id, a second signer makes a second object, and the gap
is gone for every kind of signed object at once, at no cost on the wire.
What is left is the author signing twice, which changes only the signature
bytes. Those forms mean the same, so nothing depends on which a device
holds.

The nonce follows from the same finding. Derived from the entry id, it was
the same for every signed form of an entry, so two different plaintexts
could be sealed under one key and one nonce. Derived from the plaintext, it
never is.

**Cost.**

- Every id changes, and with it every stored object. Nothing written before
  this can be read after it, and nothing can be converted: an entry would
  have to be signed again by the key that signed it, and those keys are on
  other devices, or gone. What was stored before is cleared and set up
  again. That is acceptable only while nothing important is stored, and
  only if an old store is cleared whole. An implementation that opened one
  would be left holding chunks it could no longer account for
  ([implementing.md](implementing.md#storage)).
- An object signed by several keys must know them all before any signs. No
  object is.
- The author of an entry can still sign it again, as often as it likes, and
  each signing is another sealed form that holders store. It could as well
  write that many entries.
- The records around a body, which no signature covers, can no longer hold
  a key this specification does not define. Whatever is added later goes in
  the body.
- A signing key of small order is refused, which ZIP-215 alone would
  accept: anyone could sign as it.

**Other ways.** Naming the signing key in the body of each kind of entry
does the same, costs about 35 bytes an entry, and has to be done again for
every kind. Leaving the formats alone and saying which of several keys
counts lets anyone with a key add a form to any entry, and every device
keeps them all.

A review of the first draft found that an id covering body and keys was not
enough on its own: a host could add an unknown field to a sealed entry, and
a member one to the record around the body, and each made a new form that
passed every check. That is why those records are now closed.

---

### D60. When to rotate is each device's own account

**Choice.** A writer rotates for what it has seen happen since the current
epoch reached it: a member's encryption key changed, or it learned of a
freeze. It keeps the record that lets it tell. Two more reasons are read
from the entries, the same on every device: a member left by a `leave` the
epoch's first entry does not descend from, and a member was added at the
same time as a rotation.

**Replaces.** "Since the epoch began", which did not say by whose account.
And a draft, kept under the tag `superseded/wrapped-for`, in which each
entry listed the keys its wraps were made for and rotation was one test
over those lists.

**Why.** Found by building it. Nothing in a space says whom an epoch was
wrapped for, so after a restart, or on a person's other device, software
could not tell whether the current epoch already left someone out. The
implementer chose a rule of its own, which never rotated on learning that
a key had changed, and said another implementer would choose differently.

The draft made the answer the same on every device by writing the keys
down. A review of it found, among others:

- any member, a reader included, could attach such a list to any entry and
  make every writer rotate, as often as it liked;
- a key set by an entry that later stopped counting was neither current
  nor earlier, so a thief who had set one kept the epoch and the owner was
  shut out;
- one public key can be named in two identity logs, so a bare key did not
  say whose it was;
- a member left out for a reason that later lapsed, such as a `leave`
  written by a stolen phone, was never wrapped for again;
- two devices, each behind on a different member's log, rotated against
  each other.

Each has a patch, and the patches meet. Epochs are not in the model, so
nothing would have checked the result. The rule kept is the old one with
its account named. It errs one way: it can rotate twice for one change. It
does not depend on a list anyone can write, and a key change that is seen
late still rotates, which is what healed the cases above before.

The addition made at the same time as a rotation is new. The old text gave
that member the old key and nothing gave them the new one.

**Cost.**

- Two of a person's devices, or two writers, can each rotate for one
  change: a wrap for every member, twice.
- A device has to keep a record with each epoch. One that loses it rotates
  for nothing it missed, and relies on another writer that saw the change.
- A writer that learned of a freeze before an epoch arrived, from a writer
  that had not, does not rotate again. The frozen member reads until that
  writer learns (D58).
- An addition that came to count only after an epoch was started on top of
  it is still not given the key. That waits for the next rotation.
- When to rotate stays outside the model.

**Later.** Making the test the same on every device needs, at least: who
may write such a list and on which entries; identity and key together, not
a key alone; a rule for keys set by entries that stopped counting; a way to
tell someone left out on purpose from someone missed; and epochs in the
model first.

---

### D61. A reach node is its member's from the start

**Choice.** Every identity has one reach node in every space. It is not
created: its id follows from the identity's id, it always exists, and only
that identity sets it.

**Replaces.** A reach node that a member created, of a kind only the
relationship profile numbered.

**Why.** Found by building it. A reader may write nothing but its own reach
node, a `keep` and a `leave`, so whether a reader's entry is valid depends
on telling that op from every other. A created node is known by its kind,
and the kind is in the state, which is worked out from the valid entries.
Validity waited on state, and state on validity. The implementer broke the
circle with a search of the author's earlier entries, and said another
implementer would break it differently. The search also fails in a
successor, where the node came across in the initial state and no entry
there created it.

With an id that follows from the author's, the test reads one op and
nothing else. The same change gives each member exactly one reach node,
which nothing enforced before, gives a successor the same ones, and gives
every profile a reach node without each profile numbering a kind for it.

**Cost.**

- One more node, beside the root, that exists without being created.
- A reach node cannot be deleted; a member empties it. Someone left out by
  a succession is not there to empty theirs, so the state at the cut leaves
  it out, which is one more thing every follower has to do alike.
- Relationship kind 9 is spent.

### D62. A space is public from its genesis or never

**Choice.** Whether a space publishes its keys is read from its genesis
alone. `set_policy` does not change it. Making a private space public, or
the reverse, is a succession, and a member's device does not follow a
successor that is public where the old space was not until its person
agrees. Someone invited into a relationship refuses one whose genesis makes
it public, and an offer of a group says so if the group is public.

**Replaces.** A public flag the owner could set at any time, read "as the
entry and its causal past give it".

**Why.** Found by building it. A member must reject an entry that shows its
key in a space that is not public, and one that does not in a space that
is. With the flag changeable, that depended on which `set_policy` entries
were valid, which can change later, on parents that had not arrived, and on
two changes made at once, for which there was no rule; and an entry once
rejected is not judged again. The implementer read the genesis and said no
second implementer could do otherwise.

It was also a hole. An owner could turn a private group public, and from
then on every member's device published what its person wrote, without
asking them. And an inviter could make a conversation public from its
first entry, since the invitee checked the profile and the members and not
the policy.

**Cost.**

- Publishing a space that was private makes every member answer once.
- What the space held at the cut is published by the owner alone. That was
  always in an owner's power: they can read it.

### D63. A node of an unknown kind is kept and not shown

**Choice.** A `create` is accepted whatever its kind and wherever it puts
the node, unless a profile says in so many words that it is not, and the
core profiles do not. Such a node is in the state and the canonical state
like any other. Software that does not know the kind does not show it.

**Replaces.** Silence. The text said what an undefined op does and nothing
of an undefined kind.

**Why.** Found by building it. The implementer accepted any kind in a
conversation or a group, and in a files space dropped from the state any
entry that created something other than a folder, a file or a link. That
is the opposite of what unknown fields and ignorable extensions already
do: older software would discard, whole, an entry that newer software
applies, and the two would disagree about the folder.

"Ignore" has to mean kept in the state and not shown. Devices compare
canonical states when they follow a succession and when they take a
checkpoint, so software that left such a node out would not agree with
software that kept it.

An op is different, and stays strict: nobody can apply an op they do not
know, so an undefined one violates the profile for everyone, and new ops
come as extensions.

**Cost.**

- A writer can fill a space with nodes nobody shows. A writer could
  already fill it with nodes everybody shows.
- Software that maps a space to a folder has to step over what it does not
  know, at any depth.

### D64. Whether a space names a person's hosts is theirs to say, and to change

**Choice.** Three additions to
[D61](#d61-a-reach-node-is-its-members-from-the-start) and to asking first.
A person's answer to "name my hosts here" is kept with the space in their
account, and they may say no anywhere, among contacts too. The entry that leaves a space empties its author's reach node. When
someone who is not a contact is added to a space where a person's hosts are
named, software tells the person and offers to empty it.

**Replaces.** An answer nothing recorded, a reach node that went on naming
its member's hosts after they left, and silence on who comes later.

**Why.** Found by building it. With nowhere to keep the answer, the
implementer's software filled a reach node in again wherever every other
member was a contact, and so had to refuse to empty one there. A member who
left stopped writing, so their hosts stayed named to everyone, and to
whoever was added afterwards. And a group of contacts, where hosts are
named unasked, can gain a stranger at any time by an admin's act.

None of this unsays anything. A space only grows, so what a reach node held
is in its history for whoever can read that. Emptying it changes what the
space says from then on, which is what software reads.

**Cost.**

- One more field in the account, and one more thing software has to tell
  its person.
- The history still holds the old value, and a new member who is given the
  history can read it.

### D65. Two lines: a small base, and Basics that are endorsed and not normative

**Choice.** Something is part of the base only if the service needs it with
no application installed, or two people on different makers' software could
not get started without it; and only if its shape has been settled for ten
years. By that test the base holds a person's account with their contacts,
files, conversations with plain messages, and ringing someone and carrying
a call. Everything else is an application.

**Basics** are the applications the authors endorse and build into their
own software first: mail, and the sound of a call. They are not normative.
No number is set aside for them and there is nothing in them a device must
know. One is a standard among the implementers who take it up, and for
nobody else.

**Replaces.** No stated line. profiles.md held whatever had been built.

**Why.** The author, 2026-11-13: without a clean cutoff the scope grows too
large, and with too little shared, software stops working together; and
what a call holds will change, with VR and with codecs made on the fly. The
author's condition on Basics: "What implementers end up accepting is the standard
for those who decide to use those implementations", and they keep the same
"no special codes" rule as anyone.

The two things that seemed to sit on the line each came apart. Contacts
are a trust record the service decides every connection from, which is
base, and an address book, which is an application. A call is a ring and a
road, which only the service can provide, since no application is running
when someone calls, and what travels on the road, which the service
already carries without looking.

Others have been here. XMPP kept a small core of contacts, presence and
messages with everything else as extensions, and its clients disagreed
about which extensions they had until a baseline was named each year. Here
the naming is an endorsement by a publisher, which
[evolution.md](spec/evolution.md) then
already had: the authors are one publisher among many.

Reactions, read markers and edits do not pass the first test strictly.
They are built, small, and the same in every messenger, and they stay. The
test is for what is new.

**Cost.**

- Two clients from different makers are promised only the base: text,
  files, and a ring. They talk by voice if both took up the same document.
- Mail's subject cannot be a field of the base message, which would be a
  number set aside. It is a node of mail's own kind under the message, and
  that needs an op to name a node made earlier in the same entry, which
  the base allows and gives no way to write.
- Ringing is still guidance. Making it normative, with the formats a
  caller offers given by name, is owed before the base is frozen.

### D66. A node goes under one made earlier in its entry, named by index

**Choice.** Where `create` and `move` hold a parent id, they may hold an
unsigned integer: the index, in the same entry's op list, of an earlier
`create`. The node that `create` makes is the parent. A device turns the
index into the id when it takes the entry.

**Replaces.** A sentence that could not be carried out. state.md accepted
an op naming a node whose `create` was "earlier in the entry itself", but a
node's id is made from its entry's id, which covers the op that would have
to hold it.

**Why.** Recorded as a gap by the first implementer and again by the
second, and then needed: a letter is a message with a heading under it
([D65](#d65-two-lines-a-small-base-and-basics-that-are-endorsed-and-not-normative)),
and the two must not arrive apart. So must a calendar event and its
attendees, or a new folder and the files in it. Without this each is two
entries, and what an entry promises, all or nothing, does not cover the
pair.

The author asked whether the pointer or the thing it points to is what gets
signed. The pointer is, and it cannot be otherwise: the id comes from the
hash. It is bound all the same. Nothing in an entry is hashed or signed on
its own; the op list and its order are, once. An index and the entry's id
are exactly what the node's id is computed from.

The earlier design, the author's Hashable String Bundles, bound related records the
other way: each record had its own hash, the same inside a bundle or out of
it, so one could name another by hash and the bundle could be taken apart.
A node cannot be named by its content, because it changes, and because two
new empty folders with one name must be two things.

The first draft allowed an index wherever an op holds a node id, six fields
in all. A review found nothing broken in it, and found that four of the six
did no work: a `create` already gives its node its fields, name and place,
so nothing in the same entry needs to set, move, delete or restore it. Kept
to the two parent fields, the rule needs no word about what a reader may
write, and cannot make a `delete` that nothing concurrent could touch. The
same review found three older gaps, closed with it: values one entry writes
to one field had no order in the canonical state; a delete's "causal past"
did not say whether it took in the entry's own earlier ops; and a wrong
type where a node id belongs was undecided.

**Cost.**

- Two fields take two types.
- An index names a parent and nothing else. A value inside a node's fields
  is not rewritten, since the service cannot know which fields of a kind it
  does not know hold ids. So a reply cannot answer a message made in the
  same entry.
- Posting again has to renumber, because the ops left out move the rest.

### D67. What the review of the node found in the text

**Choice.** Seven gaps closed, each found by reviewers reading Cardinal
Node against the specification.

- **Which space is the account.** The one a device made, was given by its
  person's own device, or found under its person's own labels: account
  profile, written by the identity, naming it as owner and nobody else. No
  other space is ever taken for it.
- **What an offer may be.** Never an account space or a relationship. It
  is shown as coming from whoever added the person.
- **Nothing is written before acceptance,** a rotation included.
- **What makes an op the op its table says:** every field of the type the
  table gives, display fields included. Otherwise it is an op nobody
  defined.
- **A field key is below 2^60.**
- **Rotation.** A member the device held no key for when an epoch reached
  it, and who was not added under that epoch, may not have been wrapped
  for; their first key is a change.
- **Reach nodes.** Someone added again has been added. A public space is
  never set unasked. A member who has left still empties a reach node that
  names their hosts again.

**Replaces.** Silence in each case, except the rotation record, which
said a member added afterwards joins it with their first key, and so
took a member whose log was late for one who had been given the key.

**Why.** Three reviewers, 2026-11-14. The worst: a contact could offer a
"group" whose genesis claimed the account profile, and the device took the
first space with that profile for its own account, because nothing said
which space the account is. The rest let two implementations differ on
validity (which bad field voids an op), crash on a field key the canonical
state cannot write, or leave a member without the key for good.

**Cost.**

- A device has to remember which space is its account, where it used to
  look for one.
- A member whose log arrives late costs one more epoch from each device
  that was missing it.

### D68. The list of hosts is the answer, and an endpoint is open

**Choice.**

- **The list is the answer.** Whether a person's hosts are named in a
  space is what their reach node there holds, and nothing else. An empty
  list is their no, and says only that no host is named: not whether they
  have one.
- **Naming a host where the list is empty is the person's act,** on the
  device that sets it, except on joining among contacts and in a
  relationship. Software on its own only keeps current what a list names.
- **Empty wins.** Where two devices set the list at the same moment and
  one set it empty, it is empty.
- **Someone added late** is told of, not asked about (D69). Refusing
  someone is asked about as part of refusing.
- **The order of the list is the person's preference,** and binds nobody.
- **An endpoint's carrier** is 1, 2, or the first 8 bytes of the hash of
  the document that defines it. An address under UDP or TCP is bytes of any
  length. A device skips an endpoint it cannot use and keeps it as it came.

**Replaces.** The answer kept as a flag in the account (D64), two lists
that both counted whatever they held, an order that meant nothing, and an
endpoint that was UDP or TCP over an address of 4 or 16 bytes, with no word
on anything else.

**Why.** The answer was in the account and its effect in the space, and
the two sync apart: a device that had the space's news and not the
account's saw an empty list against an old yes, and named the hosts again
(review of 2026-11-14, P10). Kept in the list, answer and effect cannot
differ. The author, 2026-11-15: the list should say only that no device is
selected, so that declining and having none look the same to the others;
the order is worth keeping because the person knows what nobody can
measure, such as which host is a friend's favour; and a table of carrier
numbers is a registry, however small, so carriers are named by hash like
everything else. The name may be short because a forged one gains nothing:
the session proves itself by the host's key.

**Cost.**

- A person's own devices cannot tell a no from having no host either. So a
  host set up later is named in no group until the person says where, and
  software asks once, then.
- A yes given at the same moment as a no elsewhere is lost, and has to be
  given again.
- After refusing someone, only the device refused on asks about the groups
  they are in. The flag in the account let every device ask.
- A person can no longer say no in a relationship, short of refusing the
  contact. Nothing offered that before.

### D69. A yes is to the space, whoever is added to it

**Choice.** Agreeing that a space names one's hosts is agreeing for the
space as it grows. When someone who is not a contact is added, software
tells the person and offers to stop; it asks nothing, and the person's
devices go on keeping the list current. Each device keeps its own note of
whom it has told its person of. The question on joining says "and anyone
added later".

**Replaces.** D64's rule that software MUST tell the person of such an
addition and set nothing in the reach node until they answered, and the
reading of the next `set` as that answer.

**Why.** The author, 2026-11-15: a group is trusted or it is not. That it can
grow was the risk from the start, and it is bounded, because being added
takes an admin's word; what matters is that addresses cannot be scanned
for free, not that none ever spreads. The old rule also protected little:
whoever is added reads the address from the history whatever the person
then answers. And it cost reachability, since a changed address was not
written until the person had tapped something. The review's findings P6
and P7 (a yes not tied to the people shown) are not defects under this
rule, and nothing is built for them.

**Cost.**

- An address reaches someone the person was never asked about. They are
  told afterwards.
- Each of a person's devices tells them separately.

### D70. A device keeps its own entry, and the list is a recommendation

**Choice.** In a reach node, a device changes on its own only the entry
that names itself. Nothing removes a host that seems to serve no longer,
and nothing writes only to make two lists one. The list says where a
member may be found and promises nothing; whether a host can be reached is
found out by trying. Every token a host was given for a space serves until
it is revoked.

**Replaces.** D68's "taking out a host that serves the person no longer"
by any device, and the rule that a device seeing two lists sets the one
result.

**Why.** The author, 2026-11-16: an always-on device is not special, only on
more and easier to reach, and that should be discovered, not asserted; the
list is a handy recommendation where no route is known, with no guarantee.
The tidying it replaces was the part that kept breaking. Each device
judged another's entry by its own view of the account, which syncs apart
from the space: two hosts rewrote each other's tokens without end (found
2026-11-15), and the second review found a device that had heard of a
host's stop and not its start removing it for as long as it was behind
(R2), a token dropped in settling that still let a refused contact in
(R3), and a message left under such a token that was never opened (R4).

**Cost.** A host that is switched off while its own device cannot write
stays listed, and others try it in vain. Two lists set at once stay two
until someone has a reason to write.

### D71. Who you say you are is yours, once; what you call others is yours alone

**Choice.** The name a person suggests for themselves is one node in their
account, the self node, set at setup and changed from any of their devices.
Invitations, introductions and groups carry it. A device's name is only
which machine it is: by default the machine's own name, renamed at will,
and neither changes the other. A contact's petname and picture are the
person's own: either can be set from anything, such as a picture the
contact sent, which is copied so that it stays as it was, and either can be
cleared, so that the person sees what the contact suggests, marked as
theirs. The card a person shows their contacts (a name and a picture), the
history of a contact's names, and mentions by identity are Basics
([card.md](basics/card.md)), not base.

**Replaces.** The one configured name that was both the device's name and
the name the person suggested for themselves.

**Why.** The author, 2026-11-17: the suggested petname in invitations came
from the device, so a phone was named after its person and a machine set
up without a name introduced its person as "this device". A picture is
part of who someone claims to be, as a name is: someone who keeps changing
both can be kept still by choosing one's own, and one hilarious friend can
be left to change.

**Cost.** One more node in the account, and two fields on a contact. A
claimed name that changes is seen only where software keeps field 12 up to
date or knows the card.

### D72. A device that can be reached names itself as a host

**Choice.** A device that can receive connections from outside its own
network, through a port its router gave it, a forwarded port or a public
address, grants itself to its own identity and names itself in its
person's reach nodes as a host, with up to three outside addresses, the
newest first. It writes only for an address not named already, and takes
itself out when turned off or when none of its addresses has been its own
for a month. Unasked, it names itself only where every other member is a
trusted contact; anywhere else it is the person's choice. Nothing in the
reach node format changes.

**Replaces.** An outside address held only in memory and offered only over
live sessions, to the device's own devices and its hosts.

**Why.** On the home pfSense, 2026-11-19, the router gave a device a port
at once, and it did nothing: the laptop left home without the address, and
contacts never heard of it. The author's design: a device that has an address
publishes it, through the reach nodes it already keeps, and its services
need not be trusted or used by anyone. It is just that at times it is the
best there is. As with D70, the list is a recommendation and a device
keeps only its own entry. Trusted contacts only, unasked, because nobody
else gets a session with it and a home address is what
[contact.md](spec/contact.md#who-a-person-knows) keeps from those a person
was only told about. That is a recommendation, since nothing can check it.
Three addresses, so that a device moving among a few places stops writing
once it has been to each.

**Cost.** A write in each space where the device is named for every new
outside address, kept in history until succession. Stale addresses cost
whoever tries them an attempt each, and one may belong to someone else by
then, who stays silent. A laptop that is a host keeps a mailbox only while
it is on.

### D73. A ring names its formats; video is VP8 in RTP, sound first

**Choice.** A `ring` names the formats its caller offers (field 5), an
`answer` the ones it takes (field 4), each by its document's name; naming
none is voice, as before. Each format other than voice has its own channel,
in the interactive class, so sound always goes first. Video is VP8 in RTP
packets (RFC 7741) ([basics/video.md](basics/video.md)). Drafts are named
`BLAKE3("cardinal draft format: " || short name)` until published, and only
in software not yet released to the public.

**Why.** The author, 2026-11-20: VP8 is fine for now, H.264's liability is not
understood; use the existing priority classes with audio first; two-person
video first, large video conferencing later as a test of what the network
can do without a central server; draft names, but not as a loophole app
developers keep using. voice.md had asked for formats in the ring, to be
designed with video.

**Cost.** A ring with formats is larger, so at most two formats with a
caller under the 192 bytes older software reads. A released client must
wait for a published document before it can offer a new format.


### D74. Trusted contacts find each other nearby, by a secret in the reach node

**Choice.** Each identity keeps one **presence secret** in its account and
gives it to each trusted contact as field 2 of its reach node in the
relationship they share. A device advertises on a local network, beside
its own-device tag `t=`, a tag `c=` made with it, and a trusted contact's
device that recognizes the tag connects. Refusing someone, or no longer
trusting them, makes a new secret. Tags carry no time: a tag is a hint to
try, and the session that follows proves the device's key. The reach node
becomes the identity's own entry in the space: what a device would dial is
an endpoint in field 1, future carriers included; anything else a
capability needs is a field of its own, the base's or an extension's keyed
by its name. Bluetooth Low Energy is a carrier
([carriers/ble.md](carriers/ble.md)) with the same tags under a random
128-bit service UUID, optional, and the person's: off, on while Cardinal
is open, or on while it is closed too.

**Replaces.** Local discovery for a person's own devices only, and contacts
on one network finding each other only through a host or while an
invitation's session lasted.

**Why.** 2026-11-19, a phone and another person's device on one LAN could
not find each other once the invitation's session ended: neither had a
host the other could use, and nothing brought them together though they
were metres apart. The author wants Bluetooth soon, as a way in with no network
at all, and to show the protocol does not depend on IP: "people just need
the option to connect regardless of local infrastructure", two people
alone on a mountaintop with sync and messages, and recovering reach
information when it went stale. Answers, 2026-11-20:

- Trusted only. An invitation, or adding one's own device, works over
  Bluetooth too, with a one-time secret from the code.
- The secret is a field of the reach node, not a node of its own: own
  nodes by name would have changed `set` and how a reader's write is
  judged, and a member syncs every node anyway. Reach holds what is
  dialled, future carriers included; each other capability its own field.
- One secret per identity, not per contact or space, so that an
  advertisement carries one tag, not one per contact, which would not fit
  a Bluetooth advertisement and would show roughly how many people one
  trusts.
- No time in the tag. A replay gains a wasted try and nothing else, and
  whatever is carried over the connection has its own protection.
- A 128-bit UUID, not one from the SIG. Bluetooth is optional, two
  switches and three states, and is application-level: its document gives
  reasonable expectations only.
- Android and Linux first.

**Cost.** Everyone a person trusts can recognize that person's devices
anywhere they advertise, and could make a tag that sends someone else's
device to try them, which then fails at the handshake. One secret per
circle of contacts would narrow that later. A new secret is a write in
every trusted relationship. One keyed hash per trusted contact for every
advertisement seen. On phones, finding each other in the background is up
to the system, and running while closed costs battery.

*Amended by D83:* a pairing code goes over Bluetooth by a tag made from its
channel number alone, never from its words.

### D75. A person's own devices read their "no" from the account

**Choice.** When a person says no to naming their hosts in a space, their
device writes the empty list as before, and also records the no on that
space's node in the account ("no hosts here"); taking out one host by hand
records "not this host here" for it. A host names itself wherever the
person has not said no, within the rules on asking. A yes by hand writes
the list and clears the record. Joining a space with no host to name,
relationship or group, leaves the list unset.

**Replaces.** A no recorded only as the empty list, which "nothing in the
space or the account records"; the rule that naming a host where the list
is empty is only ever the person's act; the relationship exception, under
which a device that becomes a host adds itself (and the open question of
whether it does so once or on every check, which this makes moot); and
groups joined with no host being set to an empty list.

**Why.** The author, 2026-11-20: the doubt between "no" and "none" was only
ever meant for what others can see, never for the person's own devices.
The account space is where a person's devices keep their decisions about a
space; it already had a node for each. With the no in only one place, a
list emptied by mistake (the bug of 2026-11-19, which left two
contacts unable to find each other) looked exactly like a no, needed a
manual yes to undo, and an explicit host and a self-named one followed
different rules. On groups: "a device writes when it has something useful
to say."

**Cost.** The decision lives in two places, the list others read and the
record only the person reads, and two devices acting at once can leave
them apart. The rule leans one way: the record only stops hosts naming
themselves, so at worst a host stays out until the person says yes again,
and a no is never overridden.

### D76. A device asks a router, and names itself, only on its person's networks

**Choice.** Software asks quietly, in a notice and in network settings, "Is
this your network?". No is the default. The answer is kept in the account,
so a yes on one device holds on all of them, and a network is known by its
router's hardware address. Only on a network marked as the person's does a
device ask the router for a port and name itself with the outside address
(D72). Each device has its own setting in network settings, and one switch
turns off asking any router.

**Replaces.** Asking every router, and naming whatever address one gave,
wherever the device was.

**Why.** The author, 2026-11-20. A laptop visiting a cousin's house whose
router answers UPnP would name the cousin's outside address to the
person's trusted contacts, push the person's own home address out of the
three it keeps, and leave a stale entry for a month. A guest should not
open ports on someone else's router at all. Nothing is detected: "you
might bring multiple devices to a cousin's house". The real answer is a
router that knows Cardinal, whose owner grants the identities they trust
use of it as a way in, and can forward ports to help friends connect
([later.md](later.md#help-beyond-your-own-devices)); this is meanwhile.

**Cost.** At home nothing improves until the person answers the notice
once. A lone device somewhere new is never named there unless its person
says so. A network is known by its gateway's hardware (MAC) address, which
anyone who has been on it can copy, so another network could pass for the
person's. What that gains is metadata, not access: the device asks that
router for a port and names its outside address to the person's trusted
contacts, whose devices then try an address the impostor holds, showing
it their addresses and when they are online; nothing gets through, since a
session needs the person's keys. The author, 2026-11-20: "so much for so
little." A device that cannot read its gateway's hardware address, as
Android has not let applications since version 10, marks no network and
never asks a router; phones roam, and mobile carriers give no ports.

### D77. Guardians recover a person through a helper identity, with no sheet

**Choice.** The new device makes a **recovery helper**, an identity of its
own with no words, made only to talk to guardians, and meets each guardian
through an ordinary invitation, marked with the identity being recovered,
in a relationship of its own: one per guardian, so guardians stay hidden
from each other. It gives the same `recover` to each and carries their
endorsements between them. The same identity is recovered; the helper is
dropped. The recovery keeps the hosts the guardians know from the
person's reach nodes, where the person's log names them, and removes every
other old key. The fingerprint is five words from the BIP-39 list. Nobody
can find guardians by asking: a recovery invitation is answered only when
its person acts, a non-guardian's device sends nothing back, and guardian
software shows one recovery of a person at a time. Software warns plainly
about recovery over the phone. Keeping a lost device's work stays as
built: a device and a time, with a warning that the time is that device's
own clock.

**Replaces.** In the reference service, a help code from the guardian
(addresses, key and a one-day secret) and a service of its own,
`"cardinal-node recovery help 1"`; a recovery keeping only the host whose
sheet key the person typed; a fingerprint of ten base-32 characters.

**Why.** The author, 2026-11-20: "we use everything we've built for connecting":
invitations, relationships, mailboxes and, later, Bluetooth, so a guardian
need not be online at the same moment, and two guardians who are strangers
see each other's endorsements through the new device (the service could
not recover a person with no host and no surviving device). The helper
needs no words: losing it costs a restart, "unless you are embarrassed to
ask the same guardian to verify you twice". The sheet holds the 24 words,
so whoever has the sheet needs no guardians: guardian recovery must work
without it, and the hosts come from the guardians instead, checked against
the log. Words, because they are read aloud, and match the pairing code;
"I'd be wary of over the phone recovery. You can't prevent people from
doing it, but warning wording will be important." Keeping work: "Exact
state is secondary to regaining identity."

**Cost.** A throwaway identity, about 6 KB, and a relationship for each
guardian. A host taken in the same loss as everything else, a NUC carried
off in a burglary, is kept until the person removes it. A person who
cannot remember their guardians has to ask around. A recovery started
over waits the delay again.

*Amended by D81:* a recovery needs a network, so not over Bluetooth yet.

### D78. A person may hold personas: identities kept in their account for one purpose

**Choice.** A **persona** is an identity a person holds for one purpose:
guarding one person, an agent that acts for them, a helper in a recovery.
Its root is made from 32 bytes of entropy, kept in a persona node in the
person's account, so all their devices hold it and it comes back with the
account; it needs no guardians or sheet of its own. It shares nothing with
the person's identity that its purpose does not need, and is burned when
the purpose is over. Software shows personas as "Yours, for" their
purpose, never as contacts or in the one folder. A device with no account
yet, a new device in a recovery, holds its helper alone and drops it.
Neither hiding who holds a persona nor revealing it is a goal.

**Replaces.** A separate kind of identity for each use: the recovery
helper of D77, and the agent of apps.md, which said only that an agent is
its own identity.

**Why.** The author, 2026-11-20, on guardians: "Guardians are an identity that
vouches for you. But it needn't be an identity that gets used for anything
else. Burn when done and issue new." And: "Personas may be a general tool."
Three uses had already appeared (guardian personas, the recovery helper,
agents run by a person), each an identity held for one purpose, so it is
defined once. On anonymity, the author's rule: not going out of the way to help
people stay anonymous, nor trying to prevent it. It is a non-goal, and the
author is unbothered if features are used that way.

**Cost.** An identity, about 6 KB at genesis, for each persona, and a node
in the account. Whoever holds the person's account holds their personas: a
thief with an unlocked device has them too, as they have the rest.

### D79. Guardians act through personas

**Choice.** A guardian acts through a [persona](spec/identity.md#personas)
made for guarding one person. Their software makes it when they accept the
role, and writes its id and log in the relationship the two share, in a
guardian persona node. The policy's commitments and sealed records name
the persona. The persona makes the recovery invitation, meets the helper,
endorses and confirms. The rules on approval, the wait and objections are
unchanged. A persona is burned once a recovery it acted in is in effect,
or when the policy no longer names it, and the next `set_recovery` asks for
fresh ones. A recovered person's contacts are told they "were recovered by
guardians they chose on" a date, "after" the delay, and "if in doubt,
check with them in person".

**Replaces.** Guardians acting in their own logs, and D77's claim that
relationships of their own keep guardians hidden from each other: an
`endorse` or `confirm` is an entry in the guardian's own log, signed by
them, and travels with it to everyone who checks the recovery, so the
other guardians, and afterwards every contact holding the person's log,
learned who they were.

**Why.** Found in review, 2026-11-20. Guardians are hidden so that nobody
can find them to pressure or recruit them, and a recovery undid that, for
good. Signing a `recover` with the guardian key rebuilt from the shares
would hide them too, but the log could then no longer enforce the wait or
an objection. The author: "Guardians are an identity that vouches for you. But
it needn't be an identity that gets used for anything else. Burn when done
and issue new." Everything built stands; only who signs changes. A
persona for each person guarded, so nothing links "guards Ana" with
"guards Bo".

**Cost.** Some trust: contacts learn that guardians the person chose
vouched, not who they were, so they cannot weigh them. The author: "That may
be enough and a preferable trade off." How many guardians acted, and when,
stays visible. An identity for each guardian and person guarded. A
guardian who loses their own account loses their personas with it, and the
people they guard lose a guardian, as before.

*Amended by D81:* a persona is burned only when the policy in effect no
longer names it.

### D80. Guardians give back the account, and a recovery keeps no old key

**Choice.** The person's devices give each guardian's persona a sealed
copy of the account space, which the guardian cannot read, and keep it
current through the relationship the two share. In a recovery each
guardian gives the new device what it holds: the sealed account, and the
relationship space it shares with the person. The guardian key rebuilt
from the shares opens the encryption key, and that opens both, so contacts,
spaces and settings come back with no host and no sheet. A recovery keeps
no old key, hosts included: the `recover` names none, and guardian
software endorses and confirms no `recover` that keeps one. Software ends
with "Pair your other devices again", listing what the account remembers.

**Replaces.** D77's hosts from guardians: the hosts the guardians knew from
the person's reach nodes, checked against the log, were kept, and a
recovery with no host left the person their identity and nothing else,
with an empty account.

**Why.** The author, 2026-11-20: "B, sealed copy with the guardians, and
recover whatever they have." Guardians already hold what recovers
everything, so a copy they cannot open adds no trust, and it makes
guardians enough with no host, for the people most likely to have none.
With the account back from the guardians, a host was no longer needed for
data, only for convenience, and review had shown what keeping one cost:
any key kept keeps its power and is wrapped for, and a device that named
itself as a host (D72), a laptop or phone, is exactly what gets lost, and
a thief holding it could write it into a reach node to be kept. Keeping
nothing is the one rule a thief cannot game; pairing a host again is a
minute in the house where it sits.

**Cost.** Storage on each guardian's devices, about the size of the
person's account, and a guardian learns roughly how big it is. The copy
is as fresh as the last time the two were in touch. Until each host is
paired again it serves nobody for the person: contacts trying it fail, and
mail left there waits. A person's spaces other than the account and the
guardians' relationships come back only as their other holders are
reached.

### D81. After a recovery, unkept successions fall; a persona lasts while a policy names it; Bluetooth tags have no type

**Choice.** Four answers, 2026-11-21, to what the reference service met:

- **What a recovery by guardians brings back.** It keeps no old key, so no
  device survives to write a `keep` before the removal, and that rule
  applies only where one does. A succession a removed key wrote, and that
  nothing keeps, falls: the old space stands, and nobody is asked. The
  person's ordinary work does come back, and so do the account the
  guardians give back, their contacts and their settings.
- **A recovery needs a network.** It is not ruled out over Bluetooth: it
  waits on a network built on Bluetooth that Cardinal can run over.
- **A guardian's persona is burned only when the policy in effect no longer
  names it**, so the guardians who just acted confirm the `set_recovery`
  that follows a recovery. The new policy is the only signal: a guardian's
  devices sync the person's log, and when the policy in effect no longer
  names their persona, and descends from one that did, their software
  burns it and tells the guardian. The person's devices stop sending that
  guardian the sealed account. Nothing more is written.
- **Bluetooth tags carry no type.** A device checks each tag against all
  its secrets. An extended advertisement always carries exactly four tags,
  with random bytes in the places left over; the short form carries one
  tag each refresh, cut as before. A replayed tag tells whoever replays it
  that a device nearby recognizes it: a known limit, as on a local network.

**Replaces.** The node's reading after a recovery: asking about each
succession the lost devices made, keeping those the person confirmed, and
fetching spaces from contacts for a week after. A new device's recovery
invitation over Bluetooth. D79's "burned once a recovery it acted in is in
effect", which contradicted "the guardians who just acted confirm it", and
the node's 30-day limit that worked around it. Tag types 1, 2 and 3.

**Why.** Found in the node's readings, triaged 2026-11-21. After a
recovery no device can keep a succession before it falls, and asking later
asks the person about changes a thief may have made in their name;
unkept, a succession never happened, and nothing is missing from the old
space. A helper and a persona meet through an invitation and a
relationship, which need a network. The guardians who acted are the ones
the follow-up `set_recovery` asks to confirm. A type says what a tag is
for, and a varying count says how many secrets a device shows; four
places, filled or random, say neither.

**Cost.** Successions a person made with devices lost in the recovery, and
never kept elsewhere, are undone: a member they took out is back in the old
space until they succeed it again. Nobody with only Bluetooth can be
recovered yet. The personas that acted, which the recovery showed to
everyone who checks it, stay in office until the next policy is in effect.
Every advertisement is full size, and a device makes four checks per
secret for every advertisement it sees.

*Amended by D83:* there is no short form; a device without extended
advertisements leaves Bluetooth off.

### D82. No JSON in the specification; the local interface is the base encoding

**Choice.** No document of the specification, core or Basics, uses JSON.
The local interface between the service and a person's clients
([interface.md](interface.md)) carries one record of the
base encoding per message, with numbered fields, over a channel that marks
where each message ends: a `SOCK_SEQPACKET` socket on Linux and Android, a
named pipe in message mode on Windows. Key 0 of a request is its number,
from a table, as a link service names its messages; key 0 of a reply is 0
or an error's number, with why in key 1. Keys, ids and hashes are bytes;
frames of a call are bytes, never hex. Numbers are only ever added. The
text rendering defines its own escapes, and a length or count larger than
the bytes left in the input is refused before anything is allocated.
Implementations may use JSON inside themselves: in their own files, in
bridges and in test vectors.

**Replaces.** One JSON request per line and one JSON reply per line, with
binary values as hex, and a text rendering whose text was "a JSON string".

**Why.** The author, 2026-11-21: no JSON in any specification the author approves;
implementations may use it inside. There is one encoding, and its text
rendering, with the tables' names, already serves people reading traffic.
A second format in the specification is a second thing to get right
everywhere, and JSON has no bytes. Boundaries from the channel need no
length field.

**Cost.** A client needs the base encoding, which is short, and the tables;
`curl` and a text editor no longer talk to the service. Linux refuses a
message larger than the sender's socket buffer, so a message is at most
256 KiB: a reply that would be larger fails, and the requests that list
without limit (a long conversation, a huge folder) will need pages.

### D83. The node's fourteen questions answered; sync opens with a summary on long delays

**Choice.** The author's answers, 2026-11-21 and 22, to what the reference
service's readings left open:

- **Pairing.** Over Bluetooth, a tag made from the channel number alone,
  and the same CPace with three guesses over the connection. The session
  id mixes the channel with 16 random bytes from each side, no address.
  The admin's first message names the power; the new device shows it and
  signs exactly that.
- **Delete and restore.** A restore clears exactly the flags its delete
  set; the canonical state gives each deleted node a delete number, shared
  by one delete's nodes, so this holds after a succession. A delete of a
  deleted node does nothing.
- **A local change** builds on everything held; a `set` or `delete` of
  something with a change the person was not shown is written beside.
- **Extensions.** The protocol record marks each critical or ignorable,
  and the mark decides on every device, one that knows the extension
  included. An undeclared extension's op is an op nobody defined.
- **After a guardian recovery** the account comes back whole, and a
  succession kept before the loss stands. Contacts give the date their
  own device first saw the policy, or none, with a warning.
- **Admin-only group values** count for nothing in a successor until its
  owner sets them in the genesis.
- **Sync.** Ordinary links keep the drill-down, in turns of one or more
  messages, and spread `want`s across peers, an empty device included;
  ids are fetched as soon as known. A long-delay link MAY open with a
  summary of salted short ids; the responder sends the whole set if
  `E = n_mine × n_theirs / 2^b` is above 2^-20, otherwise everything absent,
  and the exact drill-down is the backstop.
- **Busy** has no reply and no fixed timeout; silence is not confirmed,
  never gone.
- **Two records of one contact** both count, the cautious answer winning,
  until the next change merges them.
- **Bluetooth** uses the long form only; a phone without it stays off.
- **A malformed ML-KEM key** makes its identity entry invalid.
- **Smaller.** `reset` carries its final size; a grant's limit left out is
  none and 0 is zero; a guardians node records each commitment's contact
  and persona.
- **The applications proposal** is agreed as revised, to be folded in once
  built.

**Replaces.** The node's readings: no Bluetooth pairing, wire addresses in
the session id, a power found by trying both; nothing in a carried state
to say what one delete took; older parents for a local change; every
unknown extension critical; no date for contacts; one reply per sync
message and a 20-second wait for a busy peer. D81's short Bluetooth form;
0 for no limit; the `guardians: named` setting.

**Why.** Found in the readings, triaged 2026-11-21. Most answers make two
implementations judge the same bytes alike. The author: never let a sloppy
construction quasi-work; a witness date proves nothing to others but does
to you; recovering your work is fine; a successor is technically a new
space. Long delays were the author's: on a link to another planet each round trip
costs minutes or hours, and one summary does most of the work. Spread
`want`s keep the load off any one peer, which "I hold nothing" would not.

**Cost.** Bluetooth still shows that someone is pairing on a channel, and
pairing takes one more round trip. Extensions are declared with a mark. A
thief's changes to the account before the guardians' copy was last updated
come back, for the person to undo. A group's successor has no name until
its owner sets one. A summary costs a few bytes per id, and a large `E`
sends a whole set. Older phones never find anyone nearby.

*Partly superseded by D113:* the drill-down and the summary are retired;
one rateless exchange with push serves every link, and wants stay spread.

### D84. After a recovery, a kept group change is shown to undo

**Choice.** After a recovery by guardians, a succession another of the
person's old devices confirmed before the loss still stands without
asking (D83), and the new device lists every such change for the person:
"These changes were confirmed by your old devices before you lost them.
Undo any you don't recognise." Each has an undo, which is the owner putting
it right: a removal by succeeding again with whoever was dropped, a role
change by changing it back. A space handed on cannot be undone so, since
its new owner holds it, and software says that plainly. Nothing is held
back meanwhile; the list stays until the person dismisses it.

**Replaces.** Kept changes standing silently after a recovery.

**Why.** A thief with two of the person's devices can make a change on
one and confirm it on the other. Holding every kept change back would
undo the person's own work too; showing each, with an undo, lets them
catch the thief's.

**Cost.** The person may have to read a list after a recovery. An undone
removal is a new succession, which members follow. A thief's hand-off
stays.

### D85. What history costs, and history for a number of days

**Choice.** A device can count, per space, the bytes of live chunks,
history-only chunks and the log, for what it holds. A retention policy
**history for N days** joins full, on demand and history in the account's
placement record: history-only chunks are dropped N days after this
device first saw them become so, with no copy check. A person can also
have a device drop them at once ("empty now"). How many days, and whether
emptying reaches all of the person's devices, is software's choice.

**Replaces.** History kept forever or not at all, as the record said.

**Why.** The author, 2026-11-22: people should see what history costs and
let old versions go after a while, the way a recycle bin is emptied.
Nothing current refers to a history-only chunk, so dropping one never
loses current state.

**Cost.** A placement field. The figures are exact only for what the
device holds. Emptying never shrinks the log, nor reaches other members'
copies; a succession is the deep clean, and waits.

---

### D86. Every device keeps a known way to its trusted contacts

**Choice.** Keeping a way to each trusted contact's devices is every
device's part, in proportion to what it can afford. Each device keeps, per
device of a trusted contact, a [known path](spec/hosts.md#known-paths): the
last address that worked and when it was confirmed, confirmed about every
30 minutes, and when the network changes or the device wakes, by a 28-byte
**probe** (link type 6) that only a device of a person who trusts the
prober answers, with 12 bytes (type 7); anyone else hears nothing. A probe
carries a nonce and no time, so it does not depend on clocks agreeing; a
device answers a nonce once in ten minutes. A probe
with no answer doubles the wait, up to four hours; being seen anywhere puts
it back. A device that helps others (plugged in, unmetered) is an
**anchor**: it keeps the sessions trusted contacts' devices open to it,
at most 64, pinging to hold their NATs open, and serves `connect` field 3
from them for its own devices. A device that does not help sends no
keepalive on contacts' sessions it is not using. A device that cannot
receive connections reaches its anchors and those of trusted contacts at
known paths, at most eight, when it wakes and when its network changes. A
device looking for someone asks its own devices first, then known paths,
then hosts, and last probes its own IPv4 subnet (/23 at most, once in five
minutes).

Every device keeps live sessions with its
[neighbours](spec/sync.md#neighbours): in each group it is in (three or
more members, small ones included) about six devices of trusted contacts
who are members, and whatever its groups at least eight trusted contacts'
devices as lifelines, mixing those last talked to with random ones; at
most 32 in all. A device that does not help keeps three a group, at least
three lifelines and eight in all, and sends no keepalives of its own: its
anchors keep its sessions alive, and it only answers. It pings its
neighbours only while it helps (as an anchor does), or when none of the
devices it keeps sessions with is an anchor, and then about every two
minutes, not every 25 seconds; it knows an anchor by its pings, every half
minute or so. One session serves every space both hold. A two-person
space adds no neighbours beyond the lifelines: its two people reach each
other by known paths, and a write opens a session at once. These are
defaults; more capable devices may keep more. A neighbour dialled and not
reached within a minute rests, ten minutes at first, twice as long each
time it is not reached again, up to four hours, and is not chosen while it
rests, even with no other left. A device that does not help dials
nothing on a timer: only when it wakes, its network changes, or its person
turns to someone. In touch with nobody (no session with its own devices,
no anchor), it dials its own devices and neighbours two minutes after it
was left alone, then twice as long each round, up to an hour. A device
that helps tries one it does not reach after a second, then twice as long
each time, up to 20 minutes
([hosts.md](spec/hosts.md#staying-reachable)).

**Replaces.** Looking for a trusted contact only while turning to them,
keeping nothing between, with nobody holding a way that others could ask;
neighbours only in spaces with many members; and a probe carrying the
time, which a device whose clock was off could not use.

**Why.** Field report, 2026-11-23: a trusted contact's Android phone, with
no host on either side and on the same home Wi-Fi, could not be found until
Bluetooth was turned on; multicast does not carry reliably on Wi-Fi and
phones. The author: keeping a known path to every trusted contact's devices is
everyone's responsibility, in proportion to what a device can afford; not
an open channel everywhere, but a known, recently confirmed way to reach
them. "No route to host" must not become the rule for people without a
host, and a contact whose phone is off must not have the town burnt down
looking for them. On neighbours, the author: they are what keeps a family
group from becoming a frustrating mess of sporadic delivery; and even with
only one-to-one relationships a device needs a few lifelines, someone who
can introduce it, carry news and keep it findable. Two-person spaces stay
out of it, or every trusted contact would be a live session. On
keepalives, the author (same day): a phone that does not help sends none of its
own where an anchor holds its sessions. Each ping wakes its radio, and
radio wakeups are what being reachable costs a phone's battery; anchors,
plugged in and unmetered, carry reliability. Where nobody in its circle has
an anchor, a phone pings, but seldom. On dialling, from the review of
0.1.21: a phone with no host re-dialled its own devices and contacts every
few seconds while they were unreachable; the author's rule is that a device
that does not help spends no radio wakeups on upkeep, dials on waking, on
a network change and on use, and otherwise answers.

**Cost.** A device with a hundred trusted contacts' devices sends a 28-byte
probe to each about every 30 minutes while they are away from it, under
200 bytes a minute, and much less for those that do not answer. An anchor
holds up to 64 sessions, a ping each every 25 seconds or so. A phone
handshakes with up to eight anchors when it wakes or moves. A sweep is
up to 2,048 packets of 28 bytes, at most once in five minutes, and only
when someone is being looked for and nothing else worked. A phone keeps at
most eight neighbour sessions, which cost it nothing beyond answering where
an anchor holds them, and with no anchor among them a ping each about every
two minutes; an anchor at most 32 within its 64. Two minutes outlasts
many NATs' mappings, so in a circle with no anchor a phone behind one can
miss news until it next pings or wakes; that is what its battery saves. A probe recorded
and sent again elsewhere, or here after ten minutes, tells its sender that
a device there recognizes the tag, as a replayed advertisement does; that
a trusted device is present is an accepted leak, as for nearby tags
(D74, D81).

---

### D87. A trusted contact can be hosted, for reach

**Choice.** Any trusted contact can be hosted by another, on the devices of
the host's person that can be reached from outside their network
([hosts.md](spec/hosts.md#hosting-a-contact)). The host's person offers in
the relationship the two share, from any of their devices, on all of those
that can serve unless they name some; the contact says yes there; either
ends it there at any time. Four relationship kinds hold it: 18 host offer,
19 host accepted and 20 host ended under it, and 21 host serving, one for
each serving device, holding its grant to the contact. Devices are added,
dropped and the quota changed by writing serving nodes, with no new yes.
The grant gives mailbox, rendezvous and relay, no storage, and one quota
class: 256 envelopes outstanding, 256 deposits a day and 50 MB of relay a
day, for the person hosted, all their tokens together, changeable by the
host. The person hosted issues the tokens
through their own sessions with each serving device, as owner devices, and
names each serving device in their reach nodes where every other member is
a trusted contact and they have not said no; on the end, they take it out.
A serving device refuses a token already active on it for anyone else, and
a revoke ends only the asker's own tokens. Envelopes wait until collected
by the owner devices still in the person's log that fetched within 30
days, and a week after the end. A person who stops trusting their host
ends the hosting. The serving device is the hosted phone's anchor: it
tells the devices present there when an envelope waits (mailbox op 7,
`waiting`), and they present themselves on a new session or network and
collect when told, on a new session, on waking and on a new network,
never on a timer, backing off from 30 seconds to 30 minutes when the host
cannot be reached. The offer says
plainly what a serving device sees: who leaves envelopes, when and how big,
and whom the person reaches through it; when their devices are online, the
public addresses they come from and the local addresses they present;
never contents.

**Replaces.** "One grants the other rendezvous and relay with a small quota
class", which said neither how the grant is given, how it ends, nor who
issues tokens; and the rule that a served identity records its grant in its
account, for a grant to a contact.

**Why.** The author, 2026-11-23: Grandma's phone is behind a router, and she
has no host; the author's always-on device has one. The calendar hub and the
first apps need people without hosts to be reachable when their phone is
off, without anyone running a server for them. The relationship is where
the two already agree on things, and only they read it (D44): the offer,
the yes and the grant are seen by nobody else, and an end is a node either
can write, so neither needs the other to stop. One hosting, a set of
serving devices, because a person's devices come and go as hosts (D72,
D76) and a new offer each time would ask Grandma again for nothing new.
Tokens stay the hosted person's, so the host learns tokens, sizes and times,
as any host does, and nothing more. Naming only among trusted contacts,
because the serving devices' endpoints are the host's home address. Step 1
is reach only; holding sealed sets for the person is step 2.

**Cost.** A host's address is told to the trusted contacts of someone else:
the host's person agrees to that in offering. Each serving device keeps a
mailbox per person hosted, up to 256 envelopes in all, and relays up to
50 MB a day for them while it helps others, however many tokens they
register. A device of the person hosted that never comes back holds
envelopes at the host for 30 days, or until it is taken out of their log. Two of the person's devices naming a host
at once leave two tokens, as for any host.

*Amended, 2026-11-23: each device gives what it can.* A person can host a
contact on any of their devices that help others or are named as hosts,
not only on those reachable from outside. A device says in its own device
node, field 3 ("is always on"), whether it helps others now, written when
that changes, so that its person's other devices can list it. One
reachable from outside serves with mailbox, rendezvous and relay, at its
endpoints; one reached only through its own sessions, behind a router with
no port forwarded, serves with rendezvous and relay alone, with no
endpoints: it is the hosted phone's anchor, and introduces and relays the
hosted person's devices to each other and to its own person's devices,
among those in session with it, and keeps no mailbox. "Host Grandma" lists
each device with what it can give, and says why not only where no device
can give anything. The person hosted names in their reach nodes, and
collects from, only a serving device that keeps a mailbox at endpoints
others can reach; they present themselves to every serving device they are
in session with. A serving device keeps its grant to what it can give now,
and no longer deletes its serving node when it cannot be reached from
outside: it drops the mailbox and its endpoints, and the person hosted
takes it out of their lists. What the offer says is said of each device:
one with no mailbox sees no envelopes. *Why.* The author, 2026-11-23: a
household whose always-on device sits behind a router was told it could
host nobody, though that device can still introduce and relay for everyone
in session with it. *Cost.* Strangers to the host's person cannot reach
the hosted person through a device with no mailbox, since nobody is told
where it is; a device that helps others only while plugged in writes its
device node each time that changes.

---

### D88. Each group has its folder in Groups

**Choice.** Every group the person has joined and not left appears in the
one folder as `Groups/<name>`, its shared folder, by the name its
conversation node's field 1 gives, and follows that name when it changes.
`Groups` exists while the person is in some group. A group with no name is
`Group`; two with one name are `name` and `name (2)`, in the order of the
id each was first made with, as far back as the device knows its
successions, so that a succession does not reorder them. A group only
offered has no folder, nor one that has ended with nothing here in its
place, as for a member left out of its successor: its conversation says
what happened. A succeeded group shows its successor's folder under the
same name, with the files that came across. Renaming the folder renames
the group where the person is its owner or an admin; anyone else's rename
is refused with the platform's error for a lack of permission. Removing
the folder itself is refused, as for a relationship's: leaving is what
takes it away. Inside it the rules of a files space hold. `Groups` is the
groups' own: a files space entry named `Groups` appears as `Groups (2)`,
as for `People`, and so do contacts whose category (contact field 9) is
`Groups`, whose category folder is named as such an entry would be. The
local interface's *file* and *place* records add `group`, the group's id,
beside `who`.

**Replaces.** "Later others such as `Groups`", which left a group's shared
folder, though a group has the relationship kinds, nowhere to be seen.

**Why.** The author, 2026-11-24, made a group, and texting and attachments
worked, but no folder appeared for it. A group is where a family or a club
keeps what it shares, and the one folder is where a person's spaces are.
The name is the admins' to give, so only they rename it; a rename that
seems to work and then springs back, or is quietly dropped, would leave
the person believing something that is not so, so it is refused where it
is asked. The
groups' category wins over a contact's category of the same name because
it is the person's software that makes it, and a contact's category is
free text the person typed: theirs moves aside, as their own folder of
that name does. A group that ends for someone goes as leaving does, since
writing there could go nowhere.

**Cost.** Two groups with one name are told apart only by a number that
another device may give the other way round. A contact category typed as
`Groups` is shown under another name than the one typed. Someone left out
of a group no longer sees its files in the folder, though their device
still holds them until cleanup.

*Amended, 2026-11-24: The author's answers.* The author agreed to the rename rule
as written and to a group's folder going when the group ends for someone.
Sharing takes a group as well as a contact: `share` puts files in a
group's folder, and with `text` in a message in its conversation. A name
that is both a contact's and a group's is refused, and the person says
which, by naming the group as such or by an id; nothing guesses. The local
interface's `share` adds `group` (field 4).

### D89. Someone looks after a group its owner leaves

**Choice.** Four things, for a member leaving a group and for those left.

1. *Someone in charge.* An owner's software MUST NOT write their `leave`
   in a group where others remain unless at least one of them is an
   admin. Leaving first asks "Who looks after <group>?" and makes the
   members chosen admins: `add_member` with the admin role, in the entry
   that leaves or one before it, and no succession. The protocol is as it
   was: a `leave` without this is still valid, and this is what software
   offers. Handing the group on entirely stays a step of its own, by
   [succession](spec/spaces.md#succession).
2. *Say whom you have been passing messages between.* A leaver cannot know
   whether two other members are each other's contacts: that is in their
   own relationship spaces, which the group never sees, by design. So no
   device claims to be anyone's only link. What it can tell is what it did:
   each device keeps, per group and on that device alone, the pairs of
   other members it passed messages between and when it last did, for
   thirty days. Before any member leaves, where their device did so for two
   members neither of whom names a host in the group's reach nodes, it says
   so by name: "Your devices have been passing messages between Ben and
   Cy, and neither has named a host in Garden club. They may not reach
   each other once you leave." It offers to introduce them first, or to
   leave anyway. Otherwise there is no warning.
3. *Say when there is no route.* Where a member's own device finds that
   nothing carries what its person writes to another member (not a trusted
   contact, no host named, and nobody else in the group who is one of
   those), or nothing could carry what that member writes to them, the
   group's conversation says so: "You can't reach Ben right now: nobody in
   Garden club connects you." Silence is wrong. Each device judges this from
   its own view, so it is certain, not a guess: this is the reliable signal
   that item 2 can only hint at.
4. *An owner who left can come back.* A leave takes no role away. An owner,
   or an admin, who left, and whose devices still hold the group, adds
   themselves back with `add_member`, and has accepted it by doing so
   ("one who is added again has no longer left"). The others' devices take
   what a member who left sends of the space, judged as anyone's, and send
   it nothing; whoever writes next starts a key that is theirs too, and
   with it they read what was written while they were away. Software that
   deletes what it holds of a group on leaving gives this up.

The local interface: `group-leave` takes `admins` and `anyway`, and gives
the admins made; `group-leaving` (86) says who looks after the group,
whether the person must choose someone (`choose_admin`), and
`relayed_for`; `group-rejoin` (87) comes back, and `groups` lists in
`rejoin` the groups one can; each *member* in `group-members` gives
`reach`, `through` and `reaches_you`.

**Why.** The author, 2026-11-24, owned a group with two others,
both plain members, and left it. Nothing asked them to leave anyone
in charge, and two things broke. No admin was left: nobody remaining could
add anyone, the author included, so the group was stuck. And there was no route
between the others: one had joined with `--keep-host`, so the other had no
host of theirs to use. Members who are not trusted contacts reach each
other through the group's reach nodes, or through a member connected to
both; the author was that member, so after they left the two could not
reach each other, and messages silently did not arrive. Asking the leaver first
keeps the group in someone's hands without succession, which would end the
group's id for everyone. A warning that claimed the leaver was the others' only link
would need to know who are each other's contacts, which the group is built
not to show (D44: reveal a field only to those who need it); what the leaver's devices
carried is the leaver's own to know, and with no host named on either side it is a
fair reason to say "may". The certain answer is each member's own: whom
their device cannot reach, said where they look, the conversation. And a
leave never took roles away, so the owner who left can undo it, which is
the way out for a group already stuck.

**Cost.** One more question on leaving, and a refusal for owners who do not
answer it. The warning may come when the two are contacts after all, and
may not come when another of the leaver's devices did the passing on, or
when the passing was more than thirty days ago. A device keeps a small
record of which members it carried between: pairs of identities and a
time, kept on that device, sent nowhere. A device takes what a member who
left sends it of the space, though nothing is sent back. The no-route line
can be pessimistic in one way only: "through" another member says that
member holds what was written, not that it goes further.

---

### Without a number: deleted files, and earlier versions, in the local interface

**What.** The local interface gains `deleted` (227) and `undelete` (228),
and `save` takes `version`. `history` and `restore` are described in
[apps.md](spec/apps.md) and no longer marked as the node's own, and with
`deleted` and `undelete` they take any path of the one folder, the shared
folders in `People` and `Groups` too. The *version* record says `by`, who
wrote it, where it was someone else.

**Why no number.** Nothing here is chosen: it fills in the local interface
for what the specification already says. Every earlier version of every
file is in the history, and restoring one is a `set` of the old value
([profiles.md](spec/profiles.md#mapping-to-a-disk-guidance)); a deleted node
comes back with a `restore`, which brings back what the same delete took
beneath it and nothing more
([state.md](spec/state.md#deletion-yields-to-concurrent-work)); and two nodes
of one name in a folder are shown as `name` and `name (2)`. The one line
added to profiles.md says what follows from those: a deleted file brought
back keeps its name, and beside another of that name the two are shown as
any two are. No op, field of a space, or rule of what devices write
changes. Where more than one of a name was deleted in one folder, `undelete`
is refused without an `id` rather than guessing which was meant.

---

### D90. What comes back gives way to what is there

**Choice.** Of the nodes of one name in a folder, the one that has been
there longest keeps the name, and the others are `name (2)`, `name (3)`,
or the next number free, in the order they came. A node comes into a
folder with the `create` or `move` that put it there, a rename being a
move, or with the `restore` that brought it back from deleted; what a
restore brings back beneath the node it names keeps its order there. A
deleted file brought back beside a file of its name is therefore
`name (2)`, and the file already there stays `name`. Arrivals are in log
order, and within an entry in the order of its ops, so every device names
them alike. The canonical state gains field 12, *arrival*: a node's place
in that order, which a successor or a checkpoint starts from, so that a
succession does not reorder them
([state.md](spec/state.md#canonical-state)). It is left out where it
equals the rank (field 10), and a record that gives it equal to the rank
is malformed, so a state has one encoding and one written before this
reads as it did.

**Replaces.** The order of creation, under which an older file brought
back took the name and pushed the newer one to `name (2)`, and the line
of the unnumbered entry above that a deleted file brought back is shown
"as any two are". The node also lost that order through a succession: a
carried node's creating entry is not in the successor, and nodes carried
with one name fell back to the order of their ids.

**Why.** The author, 2026-11-24: "the thing coming back should give way to
what is already there." Someone who has been working on `a.txt` since the
old one was deleted knows that file by that name, and so may a program
or a link that opens it; an undelete that took the name from under it
would change which file they open without their doing anything to it. The
one coming back is the one the person is acting on just then, and the
reply of `undelete` says where it landed. A move is the same situation,
a node coming into a folder where another already has its name, so it is
counted the same way; the author confirmed this on 2026-11-24. Arrival rather than creation needs a field in the carried
state, since the entries that moved or restored a node are not in a
successor; creation order (the rank) still orders sequences, such as a
conversation's messages, and keeps its meaning.

**Cost.** A uint on the record of each node whose arrival is not its
rank: after one early node is moved or restored, that is many records,
since the place of every node arriving after it moves by one. A state
written by software before this has no field 12 and reads as arrival in
order of creation, which is what that software showed; such software
reading a newer state ignores the field, as it does any key it does not
know, and goes on naming by creation until it updates. A checkpoint
written before this, of a state where some node was moved or restored
after others were made, no longer matches its root, and is treated as
any checkpoint that has become false. A file a person renames to a name
another file has, or moves into a folder that has one, shows as
`name (2)` at once, where before the older of the two kept the name.
Devices on software from before this and after it can compute different
initial states for one successor, where something in the space was moved
or restored; the author accepted that break on 2026-11-24, the alpha having
no users outside the family, whose devices update together.

---

### D91. A file manager's trash is refused in the one folder

**Choice.** At the top of the one folder, where a mapping to a disk
shows it as a mount, a file or folder named `.Trash`, or `.Trash-`
followed by anything, cannot be made, nor anything renamed to such a
name; nor can anything be made in, or moved into, one already there. Each
is refused with the platform's error for an operation not permitted. A
trash folder already there is shown and left as it is: what is in it
can be moved out, and it can be deleted. And `deleted` leaves out names
that start with `.` unless asked, by its argument `hidden`; `undelete`
brings one back by its name whether it was listed or not.

**Replaces.** Nothing was said of a file manager's trash, and a device
took one as any other folder; `deleted` listed every deleted name.

**Why.** On Linux, a file manager's Delete moves the file to a trash
folder at the top of the mount it is on, following the freedesktop.org
trash specification: `.Trash` if there is one, else `.Trash-` and the
person's user number, made then if it is not there. In the one folder
that is a move into a new folder, which syncs to every device of the
person's, where a Windows or Android device shows it as a plain folder,
while what was deleted is not in `deleted` at all. Cardinal keeps deleted
files itself. Refusing the trash folder makes the file manager offer to
delete at once instead, and that delete is one Cardinal keeps and
`undelete` brings back. A trash folder made before this is not hidden or
removed, since what is in it is the person's files. Names starting with
`.` are mostly what programs make and remove again, such as a word
processor's lock file beside an open document, and a list of what was
deleted that holds them hides what the person deleted themselves.

**Cost.** A file manager no longer has its own Trash and Restore in the
one folder: the person asks for Cardinal's deleted files instead, by
`deleted` or a client's view of it. Anything made by a program under
those names at the top is refused, whatever it was for. Considered and
left for later: the mapping serving `.Trash-<uid>` itself, as a view of
Cardinal's deleted files written in the trash specification's layout, so
that the file manager's Trash lists them and its Restore is an
`undelete`. That needs the view kept in step with the space, deletes
elsewhere showing in it, and a move out of it being a restore, which is
more than the trash it replaces is worth now.

---

### D92. A call with several people is a group made for the call

**Choice.** A call with more than two people is a call in a group, and
where no group holds just the people wanted, software makes one for the
call. It is an ordinary group with one mark: field 3 of its conversation
node, a bool, set true in its genesis
([profiles.md](spec/profiles.md#a-group-made-for-a-call)).

1. *The mark is the genesis's.* A group is made for a call only while
   the field holds exactly one value, the group's own genesis wrote it,
   and it is true. The conversation node is the one the genesis created:
   of the nodes of its kind the first created, the lowest in rank, which
   a successor carries, deleted or not; another that a writer made is
   not it. Any other write there, by anyone and of any value,
   makes the group an ordinary one, and nothing in the same space sets
   the mark again. A value a successor carried was written in another
   space and counts for nothing there: a successor is made for a call
   only if its own genesis says so, which the owner's software writes
   where the group it succeeds was one.
2. *What software does with it.* It lists such a group with calls, not
   with groups, and may leave it without being asked. When, and whether,
   is the software's own choice: the specification names no time. Leaving
   is leaving, by the rules there already are. "Keep this group" is a
   `set` of the field to false, which makes it an ordinary group for
   every member, for good.
3. *Nothing else is new.* Whoever may add to the group may add to the
   call. A call group's files are its shared folder and follow the group
   through succession; a call that moves to a new group moves nothing.
4. *Recent calls.* Each device keeps for itself, for every group it holds
   or is offered, the last call there that ended on it, when and how.
   Nothing is written into a space. The note follows a group to the group
   that succeeds it.
5. *History.* A group may be made with a policy that does not share its
   history. Nobody is added to such a group until the specification says
   how someone added without the history judges it.

The local interface: `group-create` takes `for_call` and `history`;
`group-set` takes `for_call`, false only, true being refused; each
*group* and *offer* of `groups` gives `for_call` and `last_call`, a
*call ended*, which gains `at`; and `group-role` (82), until now the
node's own, is described: it is how the owner or an admin makes a member
an admin, and how the owner lowers a role, by succession, and it is
refused for a member who has left, since giving a role would add them
back. `hello`'s `api` is 3.

**Replaces.** Nothing: no client could add someone to a call. A bridge was
considered and not taken: one device on two calls, passing the sound of
each to the other.

**Why.** The author, 2026-11-25: bridging is "a bit of a hack"; do it with
spaces, so that people on a call keep the benefits of a shared space, as
close to what people are used to as possible. A call is always in one
space, so a space made for the call needs no new call mechanism: the
group call there already is carries it, with each voice signed by its own
device. A bridge needs two calls on one device, and sound decoded and
encoded again by a device that would then be speaking for others.

The mark is a field of a base profile because nothing else can be: an
extension adds a field only to a node one identity writes
([evolution.md](spec/evolution.md), before D104), and the
conversation node is not one. It meets the test for the base. Without it,
two people whose software came from different makers would disagree about
whether a thing is a call or a group; and a call among several people that
is not a standing group is as old as the telephone. Software that does not
know the field shows the plain thing, a group.

Only a genesis sets the mark because software acts on it by itself. If
any admin's word could set it, an admin could mark a family's group, and
every member's software might then list it with calls and leave it: one
person's word taking others out of a group. A genesis is the owner making
the group: whoever joins it, joins it as it was made. Taking the mark
away is the cautious direction, so anyone's write does it. The rule is
also read from the state alone: the state records which entry wrote each
value, not who, so a rule about which entry needs no roles, and a member
who never held the space a group succeeded reads it the same as everyone.

No time is named because the specification has no defaults. The author,
2026-11-24: "Cardinal does not have defaults. My implementation might."
Recent calls are kept by each device and not in the group because a call
is never stored: an entry for each call would put who called whom, and
when, into every member's history for good.

**Cost.**

- Each such call is a space: a genesis with a wrap for each member, an
  offer in each relationship, and entries in each member's account that
  stay in its history after they leave.
- Members of a call group see each other's identities and logs, as members
  of any space do.
- Only a person's own contacts can be added by them, since an offer
  travels through a relationship. Members who are not each other's
  contacts hear each other through a member connected to both, and lose
  each other if that member leaves the call, as on a telephone's
  three-way call.
- Keeping a group cannot be taken back. Once anything else is written to
  the field, the group is an ordinary one for as long as it lasts.
- Any member who may write can keep a group for everyone, with any write
  to the field, though software offers it only to the owner and the
  admins. It can only make software do less.
- An owner can still turn a group that was never made for a call into
  one, by succeeding it with a genesis that sets the mark; an owner can
  do more than that by succession. Software does not: it sets the mark in
  a successor only where the group succeeded was one.
- A write that stops counting, because the key that signed it was removed
  and nothing witnessed it, was never made, and the mark is then as it
  was. That is so of every entry.
- Recent calls are each device's own: a call taken on the phone, while
  the laptop was off, is not in the laptop's list.
- What a holder does with a group that every member has left is not said.
- A group that does not share its history takes nobody new. What such a
  policy promised was never specified beyond the adding entry: someone
  added under it cannot open the genesis, so cannot judge the group at
  all ([later.md](later.md#calls-with-several-people)).
- Software from before this (0.1.27) takes the field as any key it does
  not know: the entry is valid and accepted for state, the value is kept
  and synced, and canonical states agree. It lists a call group as a
  group and never leaves it by itself. An owner on such software who
  succeeds a call group does not set the mark again, so the successor is
  an ordinary group. A service from before this ignores `for_call` and
  `history`, and makes an ordinary group: a client checks `api`.
- Left for later ([later.md](later.md#calls-with-several-people)): a move
  to a new group that nobody hears, a move that travels over the live
  call so that members who are not the mover's contacts can follow, who
  may send which format, and a note for the person whose device connects
  two others.

---

### D93. A ring reaches someone a group is offered to, and answering joins it

**Choice.** A `ring` in a group that a person has been added to and has not
accepted rings, where all of this holds
([calls.md](spec/calls.md#someone-only-offered-the-group)):

1. their device holds an offer of the group written by a contact, and in
   the group the offer names, a valid entry of that contact's added them,
   the genesis included, with no valid `leave` of theirs descending from
   it;
2. the ring names that group, or the group that succeeds it and that the
   device follows: an offer of a group is an offer of the group that
   succeeds it. A ring in a group that has ended does not ring;
3. the device holds the group the ring names, opened and showing both as
   members who have not left;
4. the ring comes from a device of that contact and names them as caller;
5. the person has not declined the group.

A ring there from anyone else, or one passed on, does not ring. A ring
that comes before the offer, or before the group has opened, is kept, the
last from each contact, and rings once the rest holds. So is a group's
ring that reaches a device still on a call between two with the very
person who rings: it rings once that call has ended. A kept ring's time
runs from when it came: kept for no longer than a call rings, it rings
for what is left of that.

The call rings only while all five hold. When one stops holding the
ringing stops: as declined where the person declined the group, on that
device or another, and as missed otherwise. All five are checked again
when the call is answered: where one no longer holds, the answer fails
and joins nothing. A group the person joined meanwhile on another device
is no such thing, and the call rings on.

Answering is accepting the group, and the answer has to say that the
person was told so. The device joins the group as joining does, and then
joins the call; where the call stops ringing meanwhile, the group stays
joined. Declining the call is not declining the group: the offer stays
until the person joins or declines it. Until they accept, their device
passes no ring on, links to nothing and carries nothing, and following a
successor writes nothing for them. Of its own person's devices it takes
only the `join` of one that answered.

Someone offered a space takes it from the devices of whoever added them,
and with it the identity logs of everyone its entries name: without the
owner's log it cannot be judged, and the offer would never show.

A caller who leaves a group call that nobody else is on tells the devices
it rang, with an `end`, and they stop ringing as for a call nobody
answered. Only the caller's own device is heard in this, by a device its
own ring reached; a member who passed a ring on stops nobody's ringing.
A ringing device that carries the call and hears someone else on it takes
the `end` for the caller leaving, and rings on.

The local interface: where *call* `joins` is true, `call-answer` must
carry `join`, true (102 gains 4), or it fails with the sentence that
answering joins the group, the call still ringing. `join` for a call
between two people is refused; in a group already joined it changes
nothing, as `reach` there changes nothing. `call-answer` takes `reach`,
the person's answer about naming their hosts, as `group-join` does, and
without it fails with the question where they must be asked, the call
still ringing. While a group call rings, `call` gives `caller`, who rang,
only on a device that a ring reached from one of the caller's own
devices; `admins`, the group's owner and its admins; `for_call`; and
where the group is only offered, `joins` and the offer's `reach`.
`group-decline` of a group whose call rings ends the ringing, as
`declined` here and `declined_elsewhere` on the person's other devices;
a ringing that stops for any other lapse ends as `missed`. `call-answer`
looks at `join` first, then at everything that let the call ring, then at
`reach`.

**Replaces.** Being added was an offer and nothing more: until a person
accepted, nothing of the group reached them, and a ring in it was dropped.
Someone asked into a call had first to find the offer and join, and then
be rung again.

**Why.** The author, 2026-11-25: answering a group call is accepting the
group, and the ringing screen must say that it is a group call, who is
calling, and who the group's admin is. A call that someone is added to has
to ring them, or it is not adding them to a call.

Whoever added them is a contact, since the offer came through the
relationship the two share, and may ring them as in any call. So nobody
rings who could not ring before; what is new is which space the call is
in, and the screen says that. It rings only from that person's own
devices, never passed on, so a stranger in the group rings nobody through
an offer, and the caller shown is certain. It waits for the group to open
so that the screen can say who looks after the group, and so that
answering has something to join: a device gives nothing of an offered
space to anyone until it opens and shows both as members, and that rule
stands.

The answer about hosts travels with the answer to the call, since joining
may need it ([D75](#d75-a-persons-own-devices-read-their-no-from-the-account))
and nothing may assume it: where the person must be asked, their software
asks where the call rings.

Found by an independent review of the node, 2026-11-25. Any member who is
a contact can write an offer node for a group someone else added the
person to, so "wrote an offer" was weaker than "whoever added them": the
entry that added them is what counts. An owner who takes someone out
succeeds the group, and the offer still names the old one, so without the
offer following the group, someone only offered could no longer be rung.
A window made before this would answer such a ring with a plain
`call-answer` and join its person to a group unannounced, so consent is
said in the answer, not taken from it. And a caller who hung up left the
others ringing: someone only offered could then answer into an empty
call, and join a group for nothing.

Found by building it, the same day. "Add people" on a call between two
ends that call and rings a group, and the ring could reach the other
person's device before the `end` did, and be dropped as a ring to a
device on a call. The device rung is the one that can tell when its own
call has ended, so it is the one that waits; and it waits no longer than
the ring would have rung, so no new time is named. And an admin who is
not the owner could add only people the owner already knew: anyone else
held the group and could not judge it, having no way to the owner's log
until they had accepted.

**Cost.**

- A device keeps a ring for a space it does not hold yet: one from each
  contact, for as long as a call rings.
- One tap writes into a group. The screen has to say so, and where the
  person has a host and someone in the group is not their contact, it
  has a question to ask while the call rings.
- A person offered a group is rung only by whoever added them. A call
  that another member starts does not ring them until they join.
- A window made before `join` cannot answer a call that joins a group: it
  is told why, and the person joins the group first, or updates.
- A device rung only by a ring that was passed on is not told when the
  caller gives up, and rings on until it stops by itself.
- A device on a call between two holds a ring from the person it is
  talking to for as long as a call rings. If that call ends late, it
  rings for the little time the ring has left.
- Someone who has only been offered a group is given the identity logs of
  its members before they have said yes: they could already read the
  group itself.
- Someone who answers just as the call stops has joined a group and has
  no call.
- A device that follows a successor for someone who has not accepted
  holds a group its person never said yes to, as it held the one before.
- In a group already joined, the caller of a ring that was only passed on
  is not shown: a member who passes a ring on could name anyone.
- Software from before this (0.1.27) offered a group and rung in it does
  as it always did: the ring is dropped and the offer is shown. No field
  on the wire is new. The `end` a caller sends on giving up is the `end`
  there always was, put to one more use: software from before this does
  not send it, and rung for a group call, takes it for a device leaving
  and rings on.

---

### D94. A ring may be for some of a group

**Choice.** In a group, a `ring` with `3:` 1 is for the people whose
devices it is sent to, and nobody else
([calls.md](spec/calls.md#ringing-some)). The caller's device
sends it to the devices of the members its person named, and no `ring`
to the rest. A device takes it only from a device of the caller it names,
rings, and does not pass it on. Each one is its caller asking, so it
rings though the device rang for that call before, within how often a
member may ring; the caller's device sends it once to each device for
each time its person asks, on one session, however many sessions it has
with that device. A `ring` that has a `3:` other than 1 is ignored.

It is how someone just added to a group whose call is under way is rung,
and how part of a group is called. It makes no call of its own: it is a
call in the group like any other, rung to fewer, and a member who was not
rung and calls the group joins it as any call going on there.

For now it reaches only members who are the caller's contacts.

The local interface: `call-start` in a group takes `ring` (101 gains 5),
the members to ring. On a group whose call the person is on, live or
still calling, it rings them into that call. One who is not a member, has
left, is the person themselves, or is not a contact of theirs they have
not refused, makes the request refused, with nobody rung. Otherwise it
answers at once and rings whom it finds; that nobody named can be reached
now is no refusal.

**Replaces.** A ring in a group went to every member device the caller
had a session with, and each passed it on. Nothing rang one member alone.

**Why.** The author, 2026-11-25: add someone to a call, and call part of a
group. Someone added to a call has to be rung without ringing again
everyone who is already on it, or who said no. The ring names nobody:
the device it reaches is whom it is for. A list of names would tell each
of them who else was asked, and a ring has to stay within the 192 bytes
earlier software reads, which a list of three would not. Not passed on,
because without the names a device passing it on could not tell whom it
was for. Ringing again on each asking, because a call can go on for an
hour and someone who missed the first ring may be wanted still; that is
safe only because no copy of such a ring exists but its caller's own.

**Cost.**

- Only the caller's contacts are rung this way. A member who is not one
  is rung by ringing the whole group, or not at all, until a ring can be
  passed on towards whom it names
  ([later.md](later.md#calls-with-several-people)).
- Calling part of a group is not a private call. It is the group's call,
  and any member who calls the group meanwhile is in it.
- A member can ring another again and again, up to how often a member
  may ring.
- Software from before this (0.1.27) reads such a ring as any ring in a
  group: the record is well formed to it, and it does not look at `3:`
  there. It rings, and passes the ring on without the `3:`, so that every
  member it reaches rings too; and having rung for a call once, it does
  not ring for it again. So ringing some is ringing some only where the
  devices rung have this.
- A service from before this ignores `ring` and rings the whole group: a
  client checks that `api` is 3 before it offers to ring some.

D95 to D100 concern reconnecting after a recovery. They are still being
decided, and are not in this release.

### D101. On a group's settings the word of an admin of the time counts, and their place means nothing

**Choice.** In a group, a `set`, `delete` or `restore` of a member node or a
conversation node, and the fields its `create` gives, count only if the author
was an admin or the owner [in the entry's causal past](spec/profiles.md#group).
What does not count does nothing to the state and touches nothing; the rest of
its entry stands. Both kinds are
[placeless](spec/state.md#deletion-yields-to-concurrent-work), in a
relationship the conversation node as well: found by kind wherever they are,
and not taken by a delete of anything else.

**Replaces.** Only `set` was under a rule, read by whoever was ever an admin,
so a later promotion made an old word count. A writer could delete what they
could not change, the conversation with every message in it, or move it into
a folder and delete that.

**Why.** The author, 2026-12-01: the same rule for all of them, judged as a space
judges what a role may write, so that it is settled with the entry and no
later role changes it. And why should folders matter here at all: these nodes
are settings, so no place of theirs, and no rule about what is beneath a
folder, has anything to guard. A relationship has the rule of place and not
the rule of role, its two members being equals. An account has neither: only
its person writes there, and what is under a node is about it. Field 3 keeps
its own rule (D92), since losing that mark only makes a group ordinary.

**Cost.** An admin who wrote beside their own promotion says it again. Software
from before this computes another state where a writer set, deleted or
restored one, where somebody set one before being made an admin, or where a
deleted folder held one, until it is updated; a succession of such a group
made by the one does not check with the other.

### D102. No public spaces

**Choice.** No space publishes its keys. The public profile (5) goes, and
with it everything only it used: sealed-entry field 5 (the epoch key in
the clear), policy field 2 (public), `succeed` field 3 (the successor's
public address), the fifth condition for following and the "made public"
offer, readers of a public space, how = 4 ("their front door") in a
contact's field 10, and the zero convergence secret for chunks. Policy
field 3, rotating after a number of entries, goes too. Their numbers are
retired and never used again ([encoding.md](spec/encoding.md#unknown-fields)):
a sealed entry with a field 5 is rejected, as one with any field its table
does not give, and a policy or a `succeed` that carries a retired field
means what it would without it. The policy record, `set_policy` and policy
field 1, history shared with those added later, stay for now: whether
field 1 stays is not yet decided.

**Replaces.** Public spaces ([D62](#d62-a-space-is-public-from-its-genesis-or-never)),
and a policy that rotated a space's keys every so many entries.

**Why.** The author, 2026-12-03, by
[requirements.md](requirements.md#not-required): no use needs public
spaces or a global view. Use 6 is friends, not followers, and what feels
wide comes from friends of friends a few steps away (R14). Nothing but the
check of a genesis was built. Rotating by count serves no requirement: keys
change when a member's key changes or someone leaves, which is what R4 and
R12 ask.

**Cost.** Nobody publishes to whoever wants to read until public spaces
come back ([later.md](later.md#public-spaces)), with new numbers. The front
door, following and the public host service lose their reason, and go in
D103. A long-lived space keeps one epoch until a member's key changes or
someone leaves.

### D103. Nothing on the wire for strangers or the public

**Choice.** The front door, following and the public address (core kind
10), a host's public service, storage ops 3 (`allow`) and 4 (`public`), and
cookie replies (link packet type 3) are removed, and their numbers retired.
A device takes a handshake from an unknown static key only with an
invitation it issued, and a host also with a delivery token it serves or
for a restore. A host serves its sets and chunks to its owner's devices,
and the owner's identity log to token holders, and to nobody else. `mac2`
stays in the handshake as 16 zero bytes, and a packet with anything else
there is dropped. The sync summary for long delays, and bundles carried by
hand, are not touched: they wait on a measurement.

**Replaces.** The front door and the public host service, and the cookie
replies of [link.md](spec/link.md) as WireGuard has them.

**Why.** The author, 2026-12-03, by
[requirements.md](requirements.md#simplifying-assumptions), assumption 1:
you know everyone you deal with, or a person you know introduced them.
With public spaces gone ([D102](#d102-no-public-spaces)), all of these
served people a person does not know. `allow` let a friend fetch a shared
photo from the sharer's host while the sharer slept; a device of the
sharer's that is on serves it as well, which is what the reference service
does. Cookies defend against a flood by someone who knows a device's key,
and now only people a person deals with know it: a flood is theirs, and
ends with refusing them.

**Cost.**

- A shop, a doctor or a public figure cannot be reached by people they
  have not invited ([later.md](later.md#strangers-and-followers)).
- A friend whose sharer has no device on cannot fetch a photo from the
  sharer's host. Hosts that keep copies for others (R15) say who may fetch
  when they are specified.
- A device flooded by someone who knows its key has no cookie to send; it
  drops what it cannot handle, and its person refuses whoever it is.
- `mac2` keeps 16 bytes in every handshake packet, so that their sizes do
  not change. A service from before this that sends cookie replies under
  load is not answered by one after it, which drops packet type 3.

### D104. No protocol extensions

**Choice.** Nothing adds to the base but a new base. Extension ops, fields
an extension adds to a base node, critical and ignorable marks, declaring
an extension before using it, the opaque entries and repeated evaluation
that followed from them, and protocol publishers with the account's list
of those it follows, are removed ([evolution.md](spec/evolution.md)). An op
the base does not define is allowed to no key and no role, whatever its key
0 holds. The protocol record and `set_protocol`, in identities and in
spaces, stay for now with field 1, the base hash; field 2, the extensions
used, is retired. The reach node's `no record`, the one field an extension
gave a base node, becomes a field of the base under the key it had
([profiles.md](spec/profiles.md#reach)). The model's extension rules,
scenarios and fuzzing go with them.

**Replaces.** Extensions named by hash, critical and ignorable, and
protocol publishers
([D42](#d42-the-core-is-frozen-extensions-are-named-by-hash)).

**Why.** The author, 2026-12-03: "Applications arrive out of band. They
are verified out of band. The only thing that needs to survive is a
description of the data and links the application uses. Any program that
generates data in the correct format and hands it to a node is a valid
implementation. This isn't verified... Cardinal simply handles connection
and identity." [requirements.md](requirements.md#not-required) lists
checking applications' data as not required, and R21 freezes the base. No
extension exists or is planned; the machinery for one was about a hundred
lines of the specification and a fixpoint in the model, for nothing to
judge.

**Cost.**

- Anything that changes validity waits for a new base, taken up whole.
- Whether the protocol record stays at all is not yet decided. Until it is,
  a record names a base and nothing more, and what a device does with a
  base it does not know is only what it tells its person.
- `no record` keeps a key wider than any other the base defines, so that
  lists written by earlier software keep their meaning.
- Software from before this judged an op with a 32-byte key 0 by the
  records before it. Every such op was undeclared there too, since none was
  ever written, so both judge it invalid.

### D105. An application is one document, and an approval is for one space

**Choice.** An application is one document. Children, families, kinds named
by `BLAKE3(child's name || varint(n))`, places that name an ancestor's
kinds, and translations are removed; application document fields 3, 7 and
8 are retired, and a document that has one is malformed. A space of an
application names kind `n` of its document as the integer `n`, and holds
one document node, made in its genesis. An approval (account kind 18)
covers one space, on one device, for one program: field 4 is now that
space's id ([apps.md](spec/apps.md#approvals)). A program asks for a space
of an application it implements, and the service's picker asks the person
which; a new space a program starts is approved for it as it is made.
Kept for now: the writer's service checking a program's ops against the
space's application document
([profiles.md](spec/profiles.md#what-the-writers-service-checks)), and a
program being told which nodes do not fit that document.

**Replaces.** Approvals for every space of a family, now and later, and the
families and translations of
[proposals/applications.md](proposals/applications.md) as
[profiles.md](spec/profiles.md#applications-normative) had them.

**Why.** The author, 2026-12-03: "Applications arrive out of band. They
are verified out of band. The only thing that needs to survive is a
description of the data and links the application uses." A space names
its application, and the document describes its kinds, fields and links;
nothing else is needed. R16 says the person grants which spaces, and
[experience.md](experience.md#trust-is-visible) has an application
asking for access say which space; an approval of a whole family could not
let Calendar see one calendar and not another.

**Cost.**

- A person who uses one program for many spaces approves each of them.
- An approval written before this names an application in field 4, which
  is no space's id, so it covers nothing: the person approves again, space
  by space.
- A child document, or a translation, from a draft is malformed now, and a
  program that sends one in `hello` is refused.
- `approve` takes `application` (argument 3) where it took `family`, and
  answers one space. A program from before this sends only `family`, and
  nobody is asked anything.

### D106. Succession is the owner's, and carries what the cut holds

**Choice.** Only an owner succeeds a space. A space whose genesis names no
owner, a relationship among them, is never succeeded and never ends: a
`succeed` in it is allowed to no role. `start` field 7, the old space's
keys handed to a successor, is retired: members added to a successor read
only the successor. Nothing is posted again on its own: work the successor
did not carry stays valid in the old space, software shows each person
what of theirs was not carried, and they may send it again, as a new entry
written now. `create` field 5, the ids a node had when it was posted again,
is retired, and so are the rules for remapping ids, waiting for others'
`create`s, and writing beside in a successor. A device that follows still
says again its person's no to naming hosts, and a `leave`. Kept: the fresh
start (`start` field 9), which now means that software offers to send
nothing again, and checkpoints and light holders
([state.md](spec/state.md#light-holders)), which are on the roadmap (R23).
The model's space rules lose `quorum`: the owner is the one `decider`.

**Replaces.** Ending a space with no owner by every member's `succeed`;
old keys in a successor's genesis; and posting again by the device that
wrote it ([D57](#d57-a-succession-carries-a-space-across-whole)). Late work
goes back to what [D28](#d28-history-is-never-pruned-by-protocol) said:
re-applied by hand.

**Why.** The author, 2026-12-03, by
[requirements.md](requirements.md#what-cardinal-must-do): R12 asks that an
owner remove people, and nothing asks that two equals end what they share.
A relationship's history grows at the speed of two people. Old keys served
only to read old versions, while the messages and files a new member needs
are in the initial state. Posting again was about eighty lines and a field
in every `create`, to save work that is not lost: it stays valid in the old
space, which every member keeps, and people settle what software cannot
(assumption 5).

**Cost.**

- Two people cannot start their conversation afresh, or make it ephemeral,
  except as a group one of them owns
  ([later.md](later.md#ending-a-space-with-no-owner)).
- Work written beside a succession reaches the successor only when its
  author sends it again; until then the others see it only in the old
  space's history.
- Someone added to a successor cannot read back into the spaces before it.
- Software from before this posts work again by itself, with `create`
  field 5. Its entries are valid; the field is read as unknown, so a node
  it posts is a new node, and ops that named the old one name nothing.

### D107. Grants are between identities, with one quota, and tokens last

**Choice.**

- **One quota per grant.** A grant (core kind 9) has one quota, field 9:
  envelopes outstanding, deposits a day and relay bytes a day, for each
  token registered under it. Field 4, the numbered quota classes, is
  retired, and so is the class in a mailbox `register`.
- **No self-grants.** A grant is between two identities, and its host and
  served identity are never the same. A person's own host says so in its
  device node in the account: field 4, that it is a host; field 5, that it
  keeps a mailbox; field 6, its endpoints
  ([hosts.md](spec/hosts.md#a-persons-own-host)). Tokens and storage
  labels for it are kept under that device node.
- **Tokens last.** A token does not change with the space's epoch, and
  serves the space's successors. A device revokes the tokens it gave out in
  a space when its person leaves it, replaces one held by someone its
  person refuses, and revokes one being abused.
- **No join requests.** Core kind 8 and invitation field 5 are retired. An
  invitation names one of the inviter's own devices, which answers it
  whichever device made it; when it is off, the invitee tries again.

Host names stay in endpoints. [implementing.md](implementing.md#a-host-named-by-dns)
says to keep what a name resolved to, so that a device survives the name
failing or being withdrawn.

**Replaces.** Quota classes, a person's own device granting itself
(D72's "grants itself"), rotating tokens in three steps with every epoch
(hosts.md, Delivery tokens), and join requests
([contact.md](spec/contact.md#when-the-inviter-is-offline) as it stood).

**Why.** The author, 2026-12-03, by
[requirements.md](requirements.md#what-cardinal-must-do), R7, R9 and R15.
The only token that needed a class of its own was the front door's, gone
with D103. A self-grant said in a signed grant what the device node already
said, with a rule to make the two agree; a person's devices trust each
other (assumption 4), so their own record is enough, and grants are left
for what R15 asks: one household serving another. A deposit is at most the
quota, under a token the recipient issued, and opens nothing: rotating
with every epoch protected nothing R9 asks for, and was never built. Join
requests served an invitation whose inviter had no device on, and the
reference service already names the inviter's host as one of their
devices.

**Cost.**

- A token given in a space stays usable by whoever had it, a device since
  removed or a member left out of a successor, until its giver leaves or
  refuses them, and a mailbox's record under it grows for as long. Each
  deposit is still bounded by the quota.
- Someone with no device on cannot be reached by their invitation, until
  one is; one whose only always-on device is another household's takes
  invitations only while a device of their own is on, or in person.
- Different tokens of one host cannot have different limits.
- Software from before this grants itself. Such a grant, with the same
  identity on both sides, is no grant now; the device node says what it
  said, once the device writes fields 5 and 6.

### D108. The local interface is a standard of its own

**Choice.** The local interface, between the service on a device and a
person's windows, moves out of [apps.md](spec/apps.md) into
[interface.md](interface.md), at the top of the repository beside
[clients.md](clients.md). It is normative for the programs that speak it and
the nodes they speak to, versioned by its `api` number, and not part of the
frozen base: nothing in it is signed or stored. Its text is unchanged but
for where its links point, and its first sentence, which had it last only
until applications were sandboxed. apps.md keeps applications, their grants
and approvals, the application interface, and agents.

**Replaces.** The local interface as a section of apps.md, whose status
line called it guidance.

**Why.** The author, 2026-12-03: any program should work with any node
implementation, so the interface stays a published standard. R22 asks that
a programmer with these documents alone can build software that works with
everyone else's, such as a Mac client; a client that drives someone else's
node is such software. R21 freezes what is signed and stored, and lets
what passes between running programs change with a version, which is what
this interface is. Its 570 lines were a third of apps.md and none of the
protocol between people.

**Cost.** One more document to read and keep in step, and the requests
marked as one implementation's own (†) are still listed in it, so that
their numbers stay taken.

### D109. Reaching a contact again is an invitation

**Choice.** An invitation session between two identities that are already
each other's contacts reconciles both identity logs and the relationship
space they share, and nothing else: no new space, no petname question. Each
device tells its person "Reached Ana again"
([contact.md](spec/contact.md#reaching-a-contact-again)). A device never
makes or takes a second relationship with someone its person already has
as a contact. A refused identity's session still ends silently.

**Replaces.** An invitation session that ended silently when the claimed
identity was already a contact.

**Why.** The author, 2026-12-03, by
[requirements.md](requirements.md#what-cardinal-must-do), R6: after meeting
once, reach someone "by an invitation sent any way at all". A recovered
device, or one whose addresses changed while both were apart, may hold no
working way to a contact, and the contact none to it; any invitation, sent
by text, by mail or in person, puts them back in touch, and the identity
logs it reconciles carry the new device to the contact (R4). It asks no new
mechanism: the session, its checks and the relationship space are those an
invitation already has.

**Cost.** An invitation that a contact uses is spent on them, as any use
is: one meant for someone new, passed on to a contact, reaches that contact
again and no one else. Software from before this ends such a session
silently, so reaching each other again this way needs both sides to have
it.

**Also decided** (the author, 2026-12-03). Where only one side still has
the other as a contact, as after a lost account or a contact record taken
out, the session reaches them again on both sides: the side with the record
sends the genesis of the relationship space they share, and the other checks it as it
would a genesis and takes it back, with a petname from its person
([contact.md](spec/contact.md#reaching-a-contact-again)). A refused
identity is still refused. This replaces "ends with `done` and nothing
made", which left a person unable to bring back a contact whose record they
had lost.
The genesis carries the answer, so no message is added: an inviter that
has the contact sends the shared space's genesis instead of making a
space, and an invitee that has the contact and is sent a new one answers
with the shared one.

### D110. An invitation remembers whom it was meant for

**Choice.** The inviter may give an invitation, when making it, the
petname of whoever they mean it for. It is kept in the invitation's node in
their account (kind 10, field 3) and never sent. When the invitation is
used, the inviter's device offers that name as the petname, and shows the
name the other suggests for themselves beside it when the two differ
([contact.md](spec/contact.md#accepting)).

**Why.** The author, 2026-12-03: with several invitations out, someone who
suggests no name, or a strange one, is still known as the person the
invitation was sent to. It serves R6 and the experience's "contacts are
shown by the names you gave them"
([requirements.md](requirements.md#what-cardinal-must-do)).

**Cost.** One optional text field. It is an expectation, not a proof:
an invitation sent to the wrong person, or passed on, reaches someone else,
and software shows the difference rather than hiding it.

### D111. History is always shared within a space

**Choice.** Every member of a space reads its whole history, from its
genesis on. Each `rotate` carries the keys of every epoch it supersedes,
always ([spaces.md](spec/spaces.md#distribution)), and an `add_member` wraps
the current epoch for whoever it adds and starts no epoch of its own. The
policy record goes, with `start` field 2 and `set_policy` (space control op
6); their numbers are retired and never used again: a `set_policy` is
allowed to no role, and a `start` with a field 2 means what it would
without it. To give someone a space's present without its past, the owner
succeeds the space, a fresh start if wanted, and adds them to the
successor, which starts from the state at the cut; since
[D106](#d106-succession-is-the-owners-and-carries-what-the-cut-holds) a
member added to a successor reads only the successor
([spaces.md](spec/spaces.md#uses)). The local interface's `group-create`
loses `history`, and `group-add` and `group-rejoin` lose the refusals that
went with it ([interface.md](interface.md#requests)).

**Replaces.** A policy that withheld a space's history from those added
later, the `rotate` that carried older keys only if history was shared, the
`add_member` that started an epoch where it was not, and the rule that
software added nobody to such a group
([profiles.md](spec/profiles.md#a-group-made-for-a-call)).

**Why.** The author, 2026-12-03, by
[requirements.md](requirements.md#what-cardinal-must-do): no use needs a
group's past kept from someone added to it. The present is computed from
every entry, so a member who cannot open the earlier ones can neither
compute the state nor check the genesis; profiles.md admitted it did not
say what such a member was given, and software added nobody to such a
group. A succession already gives a newcomer the present without the past.

**Cost.**

- Someone added to a group reads what it held before they came. An owner
  who does not want that succeeds the group first, which ends the old one
  for everyone ([later.md](later.md#keeping-a-groups-past-from-those-added-later)).
- A group made by earlier software not to share its history (`start`
  field 2) has epochs whose `rotate` carried no older keys, and that
  software goes on writing them so until it is updated. It added nobody to
  such a group; someone added to it now opens nothing from before the last
  of those epochs, so its owner succeeds it before adding anyone.

### D112. A base changes by succession in a space, by root replacement in an identity

**Choice.** The protocol record stays, and names one base for an identity
and one for a space. Space control op 9, `set_protocol`, is retired and its
number never used again: a space's base is the one its genesis names, in
`start` field 5, and a space moves to a new base only by a successor whose
genesis names it ([spaces.md](spec/spaces.md#uses)). Members whose software
does not know that base cannot follow, are told so, and keep the old space.
Identity op 10, `set_protocol`, stays, inside a root replacement where the
suite changes: an identity has no successor, so it is the one way to a new
signature suite. And the rule missing since
[D104](#d104-no-protocol-extensions): a device that holds a protocol record
naming a base it does not know cannot check that identity or that space. It
does not follow or rely on it, never reads it in part, and its software
says so plainly: "Update to check Ben's identity"
([evolution.md](spec/evolution.md#a-base-a-device-does-not-know)).

**Replaces.** A space's owner changing its base in place, and the open
question of D104's cost, what a device does with a base it does not know.

**Why.** The author, 2026-12-03. Partitions are normal
([requirements.md](requirements.md#not-required)), so a change of base
within a space would leave the entries written beside it judged under two
sets of rules, for good. A succession has a cut: one boundary, and one
meaning on each side of it, which is what R21 asks of what is signed and
stored. A later base that wants changes within a space can define them
itself, and spaces reach it by one succession
([later.md](later.md#changing-a-spaces-base-in-place)). Reading part of a
log or a space by rules one does not hold would show something that half
works; saying "update" is plain.

**Cost.**

- Moving a space to a new base ends it, as any succession does: members
  whose software is older stay behind in the old space until they update,
  and work written beside the succession stays there.
- Until they update, someone whose software is older relies on nothing of
  a contact who moved to a new suite: no session, no entry. Old keys that
  were good before the move are not read either.
- A `set_protocol` in a space is now allowed to no role. Nothing wrote one:
  the reference service judged them and wrote none.

**Also decided** (the author, 2026-12-03):

- A genesis with no protocol record speaks this specification's base; any
  other base is named. Spaces and identities written so far name none, and
  stay valid.
- Until they update, older software relies on nothing of a contact who
  moved to a new suite, as above: confirmed.
- Two concurrent `set_protocol`s in one identity naming different bases
  leave its base unknown until a later one that has both in its causal
  past names one. The person's own devices settle it
  ([evolution.md](spec/evolution.md#declaring-what-you-speak)).

### D113. Rateless reconciliation with push is the one way to reconcile

**Choice.** Two devices reconcile a set in one way: rateless set
reconciliation (Yang, Gilad and Alizadeh, "Practical Rateless Set
Reconciliation", 2024), with push
([sync.md](spec/sync.md#reconciliation)). The opener sends coded symbols of
its set, or lists its ids where that is cheaper, an empty list from a
device that holds nothing. The responder peels the difference out, asking
for more symbols as it needs them, or for a list, which is exact, when a
list is cheaper. The side that finds the difference asks the other to push
what it lacks, pushes the opener's stripe of what the opener lacks if the
opener named one, and lists the rest, which is fetched with `want`. The
opener sets the limits on what comes to it unasked: it names a stripe or
none, and resets the stream past what it will take. Each of several peers
is named a different stripe, so pushes are spread as wants are. Sync ops 6
(symbols) and 7 (answer) are new. Op 1 (reconcile, the range drill-down)
and op 5 (summary) are retired, and their numbers never used again.

Where the measured code left room, the specification chooses:

- a symbol's count on the wire is an unsigned varint, not a signed one: a
  symbol on the wire codes one set, so a negative count could only be
  malformed;
- the index sequence is the paper's reference mapping, in binary64
  arithmetic with every step rounded as IEEE 754 says, with the step of at
  least 1 that the measured code added, and stopping below 2^60;
- unasked objects go only to the opener, for the stripe it named; anything
  else is pushed only when asked for with `push me`;
- every list is ascending, `count` stays one value through the exchange,
  and every symbol of an exchange codes each side's set as it was when the
  exchange began;
- an id peeled on the wrong side, or listed on the wrong side, makes the
  message malformed.

**Replaces.** Range-based reconciliation with fingerprints and turns
([D10](#d10-one-reconciliation-protocol-for-everything)), and the summary
of salted short ids on long delays, with its drill-down backstop
([D83](#d83-the-nodes-fourteen-questions-answered-sync-opens-with-a-summary-on-long-delays)).
The open idea in later.md, which had RIBLT as a third op beside the two.

**Why.** The author, 2026-12-03, after the reference service's
measurements (node branch `iblt`, `benchmarks/reconcile.md`): "I think the
terrestrial wins are worth it." With symbols kept between exchanges,
several `want`s in flight and windows that grow, one id missing of 100,000
took 1.2 ms on a LAN against 4.9 ms by the drill-down, 91 ms on the
internet against 324 ms, and 20 minutes to Mars against 80 by the
drill-down and 101 by the summary. Rateless reconciliation with push was
fastest, or within 5% of the fastest, in 115 of the 120 cells measured
(five links, one and three peers, differences from one id to a whole set).
A device that holds nothing got a third of the set from each of three
peers and nothing twice, done in 17 s on the internet against 18 s by the
drill-down and 50 s by the summary, which sends everything from every peer.
Its own traffic was 5 to 16 times less than the drill-down's from 100
differences up. It serves [R3](requirements.md#what-cardinal-must-do):
devices that meet again merge in about one round trip whatever they hold.
It serves R7: a phone awake for a moment, or a device reached through a
host or a relay, where each round trip costs most, gets what it lacks
first. And it keeps long-delay links free, as
[assumption 7](requirements.md#simplifying-assumptions) needs: the same
exchange serves a link to another planet, with no second mode to choose.

**Cost.**

- A wire change. Software from before this (the reference service 0.1.29
  and earlier) reconciles only with ops 1 and 5, and software after it only
  with 6 and 7. Neither answers the other's ops: software after this
  ignores ops 1 and 5, and the reference service 0.1.29 ends a stream on an
  op it does not know. So the two reconcile nothing; an opener gets no
  answer, or its stream ended. Notices, `want` and `objects` are unchanged, so new objects whose
  parents are held still travel between them; what a notice missed, and
  parents found only by reconciling, wait until both are updated. The wire
  has no version that would let either notice this, and the specification
  has no rule for it beyond drafts promising no compatibility
  ([evolution.md](spec/evolution.md#the-base-is-frozen)). Every device a
  person has, and every contact's, needs the update before they reconcile
  again.
- One more algorithm to get bit-exact: the check, the index sequence in
  binary64 arithmetic, and peeling. A language without correctly rounded
  binary64 or 64-bit unsigned integers has to emulate them. Vectors are in
  [sync.md](spec/sync.md#vectors).
- Coding grows with the set, not with the difference. Kept symbols take
  that away for small differences; past them the set is coded again. So
  where 10,000 ids differ on a LAN it lost to the drill-down, 162 ms
  against 132 ms. Phones were not measured.
- One missing id costs a first batch of symbols, 11 to 31 KB as the
  measured code sized it to the link, against about 5 KB for the
  drill-down.
- The check is keyed with the label alone, so two ids with the same check
  collide in every exchange of their set until both sides hold both. They
  never peel apart, and the exchange ends in a list. By chance that is
  rare; a member can make such a pair with about 2^32 hashes, and it costs
  only lists.
- A peer can push objects nobody asked for up to the receiver's limit,
  where a `want` asked for each.
- Unmeasured: real daemons with both sides opening at once, peers that
  hold different parts of a set, more than three peers, and peers that
  send symbols that never decode or push junk.

**Also decided** (the author, 2026-12-03): peers that answer sooner are
asked for more, as before D113. A push is capped by the opener (op 6 field
9), so a stripe pushed by a slow peer is a small head start, and the bulk
goes by `want`, each peer asked for its next batch as it answers one. Fixed
stripes with no cap would have let the slowest peer set the pace.
Pushing is an offer, never owed: a device on a slow link pushes nothing,
so its peers fetch from each other as they find what they lack, and it
sends each object about once rather than updating every peer itself, as
before D113.

### D114. The base is what is signed and stored

**Choice.** The base, whose hash is frozen, holds what is signed and
stored, the rules that give it its meaning, and the test vectors that pin
both: what the freeze list marks
([proposals/freeze-list.md](proposals/freeze-list.md#2-the-inventory)).
What passes between running devices is outside it, in documents of its
own, each with a version: the link, sync's messages and exchanges, the
hosts' services and envelopes, the contact service and pairing, ephemeral
messages, ringing and calls, the local interface and the application
interface. Until the freeze the two share files, and
[evolution.md](spec/evolution.md#the-base-is-frozen) says which parts are
the base; at the freeze the base is published as one document drawn from
them.

**Replaces.** "The base protocol is this specification, frozen as one
document: every small-integer kind, op, and field defined here."

**Why.** The author, 2026-12-05, answering the freeze list's question 2.
[R21](requirements.md#what-cardinal-must-do): "What is signed and stored
keeps its meaning forever. What passes between running devices may change,
with a version." Read as written, the old text froze the link, sync and
hosts protocols too, and the two could not both hold. [D108](#d108-the-local-interface-is-a-standard-of-its-own)
had already taken the local interface out of the base on this ground, and
[D113](#d113-rateless-reconciliation-with-push-is-the-one-way-to-reconcile)
showed a wire change that the old text would have made a new base.

**Cost.**

- One specification in two kinds of document, and a reader has to know
  which a rule is in. Until the freeze they share files, and only the table
  in evolution.md says.
- The wire needs a way to change, which
  [D115](#d115-a-changed-service-on-the-wire-gets-a-new-name) gives.
- The small numbers of the wire, link services and sync ops among them,
  are no longer fixed by the base. Each wire document keeps its own, and
  never gives an old one a new meaning.

### D115. A changed service on the wire gets a new name

**Choice.** After the freeze, a change to the wire follows three rules,
written in [evolution.md](spec/evolution.md#changing-the-wire):

- **W1.** A change that an older device would misread gives the service a
  new name, a small number or the hash of its document, and the old name is
  never given to anything else. Adding an op or an optional field needs
  nothing.
- **W2.** "Not known" is said, not guessed: a stream for a service a device
  does not know is reset with a reason that says so, and a request whose op
  it does not know is answered so. Software that hears it tells its person
  the peer needs an update, and uses the older service with that peer.
- **W3.** Software that makes such a change keeps answering the old name
  for as long as it has peers that speak only it. How long is its choice.

Two parts fall outside them. The handshake and packets: a changed
handshake is a change of suite, which the peer's identity log says, and a
packet of a type a device does not know is met with silence. And envelopes,
which wait in a mailbox: software that changes them reads the old form for
one retention period. Pairing changes by advertising under a new service
type or channel tag, which is W1 again; a grant names roles
([D128](#d128-four-small-readings-written-down)), so a renamed service
changes no stored grant.

**Replaces.** No rule: every device updated together, as D113's cost had
it.

**Why.** The author, 2026-12-05, question 3, by the freeze list's
[section 4](proposals/freeze-list.md#4-what-is-not-frozen-and-how-a-change-there-is-signalled).
Use 5, relatives who are not technical, has tablets that go months without
an update, and [assumption 7](requirements.md#simplifying-assumptions) lets
partitions last weeks: a change like D113's would leave them half in touch,
and nobody told why. R21 lets the wire change, with a version; R22 needs
software from different makers, updated on different days, to keep
working together. It is no negotiation: nothing chooses an algorithm, and
the session is authenticated before a stream opens, so only the peer
itself can say "not known".

**Cost.**

- Software keeps an old service for as long as its peers need it.
- Owed before the freeze, in the wire's documents and not written here:
  the `reset` reason and the sync answer that say "not known", and the line
  that a frame of a type a device does not know is ignored
  ([link.md](spec/link.md#frames)).
- Before the freeze nothing changes: drafts promise no compatibility.

### D116. Draft data is a fresh start at the freeze

**Choice.** Data written to a draft is not read as base 1. Software made to
a draft names the zero base, 32 zero bytes, in the protocol record of every
genesis it writes, and never leaves the record out; software made to a
frozen base holds what names the zero base as it holds any base it does not
know ([evolution.md](spec/evolution.md#the-base-is-frozen)). So base 1 is a
fresh start, as at 0.1.13: new identities, contacts met again, spaces made
again, files copied in. identity.md and spaces.md say that a genesis leaves
the record out for this specification's base only once it is frozen.

**Replaces.** The open question of whether base 1 software reads the zero
base as base 1 (the freeze list's D6, point 1).

**Why.** The author, 2026-12-05, question 4. The zero base was never one
document: drafts differ from each other and from base 1, so reading the
zero base as base 1 would keep today's identities and misread every one
that differs. The identity suite of
[D117](#d117-identities-are-post-quantum-from-birth-and-each-space-names-its-suite)
needs a fresh start anyway, and only the author's family uses Cardinal.

**Cost.**

- Everyone who uses a draft starts again at the freeze.
- [D112](#d112-a-base-changes-by-succession-in-a-space-by-root-replacement-in-an-identity)
  says spaces and identities written before it name no base. Base 1
  software would read such a genesis as base 1; it is not carried over
  either, and software made to a draft that still leaves the record out is
  out of step with this. Whether the reference service names the zero base
  in every space genesis, as it does in every identity genesis, was not
  checked.

### D117. Identities are post-quantum from birth, and each space names its suite

**Choice.** The base's suite is the freeze list's option C with a suite
for each space, as [proposals/pq-signatures.md](proposals/pq-signatures.md)
has it in its second version: identities post-quantum from their birth,
and each space naming its suite in its genesis, space suite 1 being
today's. A change of suite:

- an identity's suite is fixed at its birth, and a later identity suite is
  a new identity;
- an owned space moves by succession;
- a space nobody can succeed moves by people: a member copies what they
  hold into a new space and invites the others, with no mechanism in this
  specification;
- a relationship moves as the proposal's section 8 says, which is not yet
  normative.

The normative text waits for the proposal's outside review. Until then
[evolution.md](spec/evolution.md#the-base-is-frozen) says that the base's
identity suite is not settled and that the freeze waits for it, and the
lines of evolution.md and crypto.md that move an identity to a new suite by
a root replacement are marked as changing.

**Replaces.** Suite 1 for identities, with a later move by a root
replacement carrying `set_protocol` ([later.md](later.md#post-quantum-signatures)).

**Why.** The author, 2026-12-05, questions 1 and 10. A replaced root stays
in the log. A forger of the old suite can write a second replacement of it,
concurrent with the real one, and the identity is contested, or frozen if
it has no guardians
([identity.md](spec/identity.md#contested-identities); model/rules.md,
where a root replacing itself is exempt). So an identity made under Ed25519
cannot be made safe by moving it, and has to be born post-quantum. Spaces
can wait, and move when their suite must change. It serves R21, and R4,
R19 and R20, which rest on root signatures. Of spaces nobody can succeed,
the author: "It is a vote-with-your-feet succession. Otherwise we'd need a
formal voting apparatus, and people could still do the former if they
didn't like the result anyway."

**Cost.**

- The freeze waits for the review, and for the suite to be built and run
  ([proposals/applications.md](proposals/applications.md#freeze-what-has-run)).
- Larger identity entries and roots that are slower to sign (the
  proposal's section 15).
- A group copied by one of its members carries none of its authors'
  signatures, and author-owned nodes become the copier's.
- Until the text is written, evolution.md and crypto.md hold lines marked
  as changing.

**Amended 2026-12-12**
([D183](#d183-roots-are-fixed-device-keys-are-swappable)): only the root is
fixed at birth; device and admin keys name their algorithm and can be
replaced key by key.

### D118. A genesis naming an unknown base is held unjudged, whatever its signatures hold

**Choice.** A device reads the body of a genesis, and its protocol record,
before anything that base decides. A genesis that names a base the device
does not know is held unjudged, whatever its signature records hold: their
lengths do not make it malformed. Every other entry of that space waits
with it ([evolution.md](spec/evolution.md#a-base-a-device-does-not-know)).
[encoding.md](spec/encoding.md#signed-objects) says the signature record's
lengths are suite 1's. And [crypto.md](spec/crypto.md#one-suite-no-negotiation)'s
"Each identity declares one suite in its genesis entry" now says that an
identity's base, named in its genesis, fixes its suite (the freeze list's
D6, point 3).

**Replaces.** A signature record read as exactly 32 and 64 bytes before
anything else, so that a genesis of a suite with longer signatures was
refused as malformed, and its person never told to update (the freeze
list's D6, point 2).

**Why.** The author, 2026-12-05, question 11. evolution.md promises
"Update to check Ben's identity"; without this, no device would ever say it
of an identity of
[D117](#d117-identities-are-post-quantum-from-birth-and-each-space-names-its-suite)'s
suite. R21: a later base must be recognisable to software that cannot read
it.

**Cost.** A decoder reads the body before it judges the signature record's
types. The reference service reads a signature as exactly 64 bytes
(`crates/encoding/src/signed.rs`, `ObjectSignature`), and changes. A held
genesis costs storage until the device is updated.

### D119. Guardians are in base 1; what a recovery keeps is owed

**Choice.** Identity recovery through guardians and personas is in base 1.
Its formats are marked for base 1: `set_recovery`, `recover`, `endorse`,
`confirm` and `object` (identity ops 5 to 9), guardian commitments, records
and shares, the guardian key and the recovery wraps to it, personas and
account kinds 16 and 17, invitation field 9 and contact field 13 (the
freeze list's E1 to E6 and E8). What a recovery keeps and what it rejects
is still under the author's recovery review, and is owed before the
freeze, not settled: [identity.md](spec/identity.md#what-a-recovery-does)
and the rules for it in [model/rules.md](model/rules.md) say so, and so are
the relationship kinds for guardians and recovery (E7), whose meaning rests
on those rules. Those kinds keep the numbers the specification gives them,
12 to 17; the reference service, which writes 12 and 64 to 68, changes at
the fresh start ([D116](#d116-draft-data-is-a-fresh-start-at-the-freeze)).

**Replaces.** Recovery as a whole paused for review
([requirements.md](requirements.md#what-cardinal-must-do), R19 and R20).

**Why.** The author, 2026-12-05, questions 5 and 6: identity recovery
through personas is settled enough; "getting the identity back should
work… a seat at the table with a thief and full recovery from a house
fire". It serves R19 and R20, and the grandmother test. Adding guardians
in a later base would mean a new base for every identity. The numbers the
specification gives cost nothing to take up at a fresh start.

**Cost.**

- Guardians are the largest part of identity.md and of the rules, and every
  implementation carries them for good.
- The freeze also waits for the review of what a recovery keeps.
- None of it is pinned by a vector yet
  ([D127](#d127-test-vectors-are-part-of-the-base)).

### D120. Checkpoints are in base 1, and are built first

**Choice.** Op 37, `checkpoint` ([state.md](spec/state.md#checkpoints)), is
in base 1, and is built first: the reference service is building it with
light holders now (node branch `light-holders`). As everything in the base,
it goes in once it has run.

**Why.** The author, 2026-12-05, question 7. R23: a device with little room
takes part keeping less than everything, and a light holder starts from a
checkpoint. A relationship is never succeeded, so no later base reaches it:
a checkpoint left out of base 1 could never serve one.

**Cost.** The freeze waits for it to run. Today the reference service
parses it, and nothing writes or reads one.

### D121. Account kinds 8, 9 and 12 wait outside base 1

**Choice.** Account kinds 8, `storage label`, and 9, `token`, are left out
of base 1 until storage for others (R15) is specified; kind 12, `member
seen` (R13), until it is built. [profiles.md](spec/profiles.md#not-in-base-1)
marks them. If they are not in the base when it is frozen, their numbers
are never used again, and whatever the account needs for them later comes
as a node of a kind named by hash, as mail's heading does in a
conversation, or in a new base. *Amended 2026-12-11
([D164](#d164-the-people-seen-are-the-persons-in-the-account)): kind 12 is
defined, as `person seen`, and in base 1.*

**Why.** The author, 2026-12-05, question 8. Base 1 holds what has run
([proposals/applications.md](proposals/applications.md#freeze-what-has-run)):
no writer of kinds 8 or 9 was found in the reference service, and its
DEVIATIONS say that `member seen` nodes do not exist yet. After the freeze
no core profile gains a small-integer kind, so a kind named by hash is how
a later need is met ([evolution.md](spec/evolution.md#anything-new-is-named-by-hash)).

**Cost.**

- A kind named by hash takes 32 bytes in every node of it.
- Without kind 8, nothing in base 1 records which label a space is stored
  under at a host. The reference service keeps spaces under their ids, and
  a restore lists the labels and opens each
  ([hosts.md](spec/hosts.md#restore)). If storage for others is not
  specified by the freeze, hosts.md's "a random label the owner chose" and
  profiles.md's sentence on the storage label of a successor need a reading
  that does without it. Owed, not written here.

### D122. The records of a "no" to naming hosts, and of networks, are in base 1

**Choice.** The records of a person's "no" to naming their hosts in a
space, account kind 2 field 5, account kind 14 and the reach node's `no
record`, and account kind 15, `network`, are in base 1, as
[profiles.md](spec/profiles.md#account) and
[hosts.md](spec/hosts.md#telling-others-where-to-reach-you) have them.

**Replaces.** The simplicity review's open questions Q1 and Q2
(an internal review of 2026-12-03, not published), the
freeze list's H3 and H4.

**Why.** The author, 2026-12-05, question 18: keep both. They serve R7, as
[D64](#d64-whether-a-space-names-a-persons-hosts-is-theirs-to-say-and-to-change),
[D69](#d69-a-yes-is-to-the-space-whoever-is-added-to-it),
[D75](#d75-a-persons-own-devices-read-their-no-from-the-account) and
[D76](#d76-a-device-asks-a-router-and-names-itself-only-on-its-persons-networks)
have it, and they are built.

**Cost.** Four stored records that every implementation keeps for good.

### D123. The application document waits for the calendar

**Choice.** The application document (core kind 14) and document nodes go
into base 1 only once the calendar has run on them, in the sense of answer
13 of [proposals/applications.md](proposals/applications.md#answers): the
reference service's tests, a client's drive, and the author living with it.
[profiles.md](spec/profiles.md#the-application-document) says so.

**Why.** The author, 2026-12-05, question 9. R16. Whether the calendar had
run in that sense could not be checked (the freeze list's section 8).

**Cost.** Until then the document may change, and with it every
application's name. The freeze waits for the calendar, or base 1 goes
without the document.

### D124. Bundles are cut

**Choice.** Bundles are cut. Core kind 12 is retired and never used again,
and so is the `"bundle"` seal context. sync.md loses its section on them,
and [later.md](later.md#bundles) keeps what they were.

**Why.** The author, 2026-12-05, question 12. No use names them; where no
network reaches, [assumption 3](requirements.md#simplifying-assumptions)
has two devices meet on a local network instead.
[D103](#d103-nothing-on-the-wire-for-strangers-or-the-public) left them
waiting on a measurement, and the simplicity review's S15 asked the same.
What serves no requirement goes to later.md before it is frozen
([requirements.md](requirements.md#how-to-use-this-page)).

**Cost.** No file carries a set's objects to someone never met on a
network. The reference service builds bundles in part, and its vector
`bundle_plain` (`sync.json`) now pins nothing in this specification.

### D125. An invitation is used once

**Choice.** An invitation is used once. Invitation field 6, `uses`, is
retired. The inviter's devices keep an invitation until it is used or
cancelled, and record its use as a node under it (account kind 11); one
that has a use is no longer outstanding. Two devices of the inviter, apart, can each
accept it once, and both uses count
([contact.md](spec/contact.md#invitations)).

**Replaces.** An invitation with a number of uses, kept until they ran out.

**Why.** The author, 2026-12-05, question 13. R6 needs one person to meet
another. The only user of more than one use was the front door, gone with
[D103](#d103-nothing-on-the-wire-for-strangers-or-the-public), and the
reference service always writes 1. No requirement has relatives join by
one link sent to them all.

**Cost.** One invitation for each person invited. The local interface's
invitation record still reports `uses` ([interface.md](interface.md)),
which is now always 1.

### D126. Every signed text names its suite, and a hybrid key holds two keys

**Choice.** Every fixed text that a signature in the base covers names the
suite, as `"cardinal sig 1"` does: the proof of possession's text becomes
`"cardinal add key 1"` ([identity.md](spec/identity.md#operations)). A text
that goes into `derive()` names it through the prefix `"cardinal 1 "`, and
so does a seal's context. And a hybrid public key holds only keys 1 and 2:
one with any other key is malformed
([crypto.md](spec/crypto.md#hybrid-public-keys)).

**Replaces.** Stored texts that sign without naming the suite (the freeze
list's C3), and a hybrid key record that kept unknown fields, which then
entered its fingerprint for good (B4).

**Why.** The author, 2026-12-05, question 14. A signature made under one
suite is then never read under another (R21, R4). A fingerprint that could
cover extra bytes would give one key pair many names.

**Cost.**

- Proofs of possession the reference service writes today do not verify by
  this text, and its hybrid keys keep unknown fields (its DEVIATIONS,
  Cryptography). Both change at the fresh start.
- The wire's signed texts, `"cardinal device proof"` and `"cardinal
  restore"`, are outside the base and are not changed; each signs a
  handshake hash that the suite's handshake made. `"cardinal guardian"`
  goes into a keyed hash, not a signature, and is not changed either.
- The suite of
  [D117](#d117-identities-are-post-quantum-from-birth-and-each-space-names-its-suite)
  will rename these texts again.

### D127. Test vectors are part of the base

**Choice.** The base's test vectors are part of it, published with it
under its hash. Owed before the freeze: an identity entry with its proof of
possession; a sealed space entry; wraps, key chains, recovery wraps and an
epoch's wraps; guardian commitments and shares; an invitation; a grant; an
application document; and the recovery sheet's form of a host's key. The
reference service's `vectors/` pin much of the rest, and are to be brought
into the base, written in the [text rendering](spec/encoding.md#text-rendering)
and hex, not in JSON. The "interoperability test vectors for the Fable
suite" in the tools repository (commit 2442fb8, July 2026) are for an
earlier design, with Noise, HMAC-BLAKE3, scopes and announcements, and pin
nothing in this specification.

**Why.** The author, 2026-12-05, question 15. R22: a programmer with these
documents alone builds software that works with everyone else's. Vectors
kept in one implementation's repository are not these documents.

**Cost.** The vectors owed have to be computed, and are worth most once a
second implementation has checked them.

### D128. Four small readings written down

**Choice.** Four lines a second implementer would otherwise guess, written
as the reference service reads them:

- **Nesting depth** (the freeze list's A1): a scalar has depth 0; a list or
  a record one more than the deepest value it holds, and 1 when it holds
  none. 32 nested lists are taken, and 33 refused. Depth is counted within
  one input ([encoding.md](spec/encoding.md#limits)).
- **A signed object's body** is one canonical record and nothing else (A4).
- **Grant field 3 names roles**, mailbox, rendezvous, relay and storage,
  not services on the wire, and keeps its meaning whatever the link calls
  them later (K2; [hosts.md](spec/hosts.md#grants)).
- **Core kinds 15 to 63 are never used**: the base never grows (A2;
  [encoding.md](spec/encoding.md#registry-of-core-kinds)).

**Why.** The author, 2026-12-05, question 16. R22. The reference service
already does the first two, and its vectors pin depth (`encoding.json`,
"depth 32 (maximum)" and "depth 33"). Field 3 needs it once a service on
the wire can be renamed
([D115](#d115-a-changed-service-on-the-wire-gets-a-new-name)).

**Cost.** None to the reference service. Kinds 15 to 63 stay empty for
good; a later base is a new document, and numbers its own.

### D129. Ringing is a wire document with its own version

**Choice.** Ringing someone and carrying a call are normative, in
[spec/calls.md](spec/calls.md): calls 1, a wire document with a version of
its own, outside the frozen base. Its signals stay on the link's
`ephemeral` service, 7. A change that an older device would misread is a
new document with a new name, as W1 of the
[freeze list](proposals/freeze-list.md#the-smallest-rule) proposes; adding
a kind or a field needs nothing. profiles.md's "Calls (guidance)" is now a
pointer. "A group made for a call" stays in profiles.md, since field 3 of a
group's conversation is stored. What a call holds stays an application's:
[basics/voice.md](basics/voice.md) and [basics/video.md](basics/video.md)
are still Basics, and not normative.

calls.md says what the reference service 0.1.30 does, which Cardinal's
three clients ring and answer with today, but for three bugs fixed with
the author's approval (below). Where the service did more than
the guidance said, calls.md says what it does: how a signal is carried and
how large it may be; field 3 on `join` and `ongoing` written as 0 or 1;
an `ongoing` from a person's own device taken whatever its field 3;
timers, split into wire values and the reference service's own.

**Replaces.** The guidance in profiles.md, which said ringing belonged to
the base and was to be normative before the base was frozen
([D65](#d65-two-lines-a-small-base-and-basics-that-are-endorsed-and-not-normative),
[D73](#d73-a-ring-names-its-formats-video-is-vp8-in-rtp-sound-first)).

**Why.** The author: ringing is wire, not part of the frozen base, and it
must be normative before anyone outside the family rings (freeze list,
question 17). Nothing in a call is signed and stored, so under
[R21](requirements.md#what-cardinal-must-do) it may change, with a version.
[R22](requirements.md#what-cardinal-must-do) asks that a programmer with the
documents alone can build software that rings and answers everyone
else's; the guidance left out how a signal travels, what the service
writes in field 3, and every timer a peer counts on. R8 and R10 are the
uses it serves.

**Cost.**

- What the service does is now the rule, where it is not a bug. Three
  behaviours were first written as they were, to wait for the author, and
  are now fixed with the author's approval (2026-12-05), in calls 1
  itself, since no device speaking it misreads the fixes:
  - a rung device whose 45 seconds pass sent `end`, which a caller that had
    not ended yet read as a no, and told the person's other devices so. Now
    it sends nothing, and the caller's own 45 seconds, which began first,
    end the call as nobody answered. A 0.1.30 caller is told less, and
    ends the call so too; a 0.1.30 rung device still sends the `end`, read
    as before;
  - a call ringing between two people that gave way to a group call the
    person makes sent nothing, so its caller rang on until its time ran
    out. Now it sends `end` with no field 3, a no, as calling one person
    instead always did; a 0.1.30 caller reads it so;
  - in a group, saying no on one device sent nothing, so the person's
    other devices rang on. Now that device sends a new kind, `declined`
    (6), to its own person's other devices only, and nobody else is told.
    Not `end` with 2, though "said no on another device" is what 2 says
    between two people: in a group an `end` on a session is its device
    leaving the call's link, and a device that says no may carry the call,
    linked to its person's other devices, so a 0.1.30 device would drop
    that link. A new kind is adding, which needs nothing: a 0.1.30 device
    ignores it, as a kind it does not know in a group, and rings on as
    before.
- The wire values of calls 1 (45, 12, 5 and 2 seconds; 500 frames a
  second; 512 numbers remembered; 192 bytes) can change only where older
  devices would not misread the change, or with a new version.
- Frames carry suite 1's 64-byte signature. A suite whose signatures differ
  needs a new version of calls.md.
- The link still has no `reset` reason for "not known" (W2), so a device
  cannot tell its person that the other needs an update.

### D130. Every genesis names its base

**Choice.** No genesis is implicit. A base, with its suite, is a document
named by its hash, as any suite is, and every genesis names it in its
protocol record: an identity's in field 5, a space's in `start` field 5,
this specification's base included, before the freeze and after it. A
genesis with no protocol record is malformed, and a device rejects it
([evolution.md](spec/evolution.md#declaring-what-you-speak)). Until the
freeze every genesis names the zero base, as
[D116](#d116-draft-data-is-a-fresh-start-at-the-freeze) has it. The base's
document does not change for this: its primitives are known, and only a
change to how the record itself is defined would change it.

The same holds for space suites when they come into this specification
([D117](#d117-identities-are-post-quantum-from-birth-and-each-space-names-its-suite)):
a space's genesis names its space suite by hash, space suite 1 included,
and the proposal's "left out for space suite 1"
([proposals/pq-signatures.md](proposals/pq-signatures.md#how-a-space-names-it))
goes.

Beside space suite 1, a fully post-quantum space suite is written:
[suites/space-2.md](suites/space-2.md), from the proposal's sketch, a
draft that is not normative until the base's suite is. Whoever writes a
genesis chooses its suite. How software lets a person choose, which suite
earns which mark in a client ("locked", "quantum locked"), and which suite
a client offers by default are the implementation's: the specification
sets no default, since what a suite is worth may change over time.

**Replaces.** In D116, "identity.md and spaces.md say that a genesis leaves
the record out for this specification's base only once it is frozen"; and
in evolution.md, "A genesis of a frozen base that carries no protocol
record speaks the base this specification defines".

**Why.** The author, 2026-12-05, the fresh-start notes' question 1: "We
need to know extensions work." A record left out for one base is a way of
naming that no software uses until a second base arrives, and is first
tried then; a record in every genesis is written and read from the first
day. "No record" was also one more reading every decoder had to get
right. R21. A space suite chosen per group lets a circle of trust keep
Ed25519 for as long as it serves them and move when it no longer does
(the notes, "What a space suite holds").

**Cost.**

- 37 bytes in every genesis (computed).
- The reference service read a genesis with no record as the zero base,
  and changes: it rejects one as malformed. It writes the record in every
  genesis, a space's too, from its branch `fresh-start` on; up to 0.1.31 a
  space's genesis left it out.
- A genesis written before
  [D112](#d112-a-base-changes-by-succession-in-a-space-by-root-replacement-in-an-identity),
  with no record, is now malformed rather than base 1. None is carried
  over anyway.
- Space suite 2 is a document to keep, and is not built.

### D131. What every base keeps

**Choice.** A few parts of the base are **locks**, kept by every base, and
listed together in one short section of
[evolution.md](spec/evolution.md#what-every-base-keeps):

- **the id rule**: an identity id and a space id are the id of the
  genesis, `BLAKE3({1: body, 2: keys})` over the keys' bytes whatever
  their length, for any suite;
- **the identity log's frame**: kind 2, field 1 (`identity`), field 2
  (`parents`) and the genesis's field 5 (`protocol`);
- **the space's envelope**: the sealed entry's fields 0 to 4 and their
  meanings, the AEAD, the nonce rule, the `"entry key"` and `"epoch id"`
  derivations, the seal that carries an epoch key to a member, and of the
  inner entry its kind (4), field 7, field 8 and the genesis's protocol
  record.

A lock binds no one: a base may ignore it, and whatever a device still
cannot read is malformed to it, as any garbage is. A lock is only a more
firmly promised part of the specification.

What [D118](#d118-a-genesis-naming-an-unknown-base-is-held-unjudged-whatever-its-signatures-hold)
holds unjudged is read by the locks alone
([evolution.md](spec/evolution.md#a-base-a-device-does-not-know)). Of an
identity log whose genesis names a base the device does not know, it reads
the genesis's kind, that its field 1 is absent, and its protocol record,
and of each later entry its kind, field 1 and field 2, whatever its
signature records hold; it keeps them and judges none. Of such a space, it
opens each sealed entry, checks its nonce, reads the inner kind and fields
7 and 8 against the sealed fields 1 and 4, and the genesis's protocol
record, and holds the space unjudged. identity.md, spaces.md and
encoding.md say so where the id and the frames are defined.

**Replaces.** Nothing: no text said what outlives a base. The reference
service already reads held logs and spaces so (the fresh-start notes'
questions 2, 4 and 5).

**Why.** The author, 2026-12-05, the notes' questions 2, 4 and 5, and the
agreement after 5. A device holding something of a base it does not know
needs its id, to match it to the identity a contact or an invitation
names, and needs to find its record; how an id is computed was the base's
to say, and so could not be relied on across bases. Of the id rule: "Lock
it either way". The derivations are written out with their prefix, since
the prefix `"cardinal 1 "` names the suite
([D126](#d126-every-signed-text-names-its-suite-and-a-hybrid-key-holds-two-keys))
and a later base's `derive()` may take another. One section keeps the
promised core small and in one place. R21.

**Cost.**

- Those parts cannot change without a base that ignores a lock, which
  software of this base then rejects as malformed.
- The locks are read in this base's encoding, and the id rule reads a
  signed object's body and keys; evolution.md says these are kept as far
  as a lock needs them. Whether the encoding and the signed object's frame
  are locks in their own right is not decided here.
- Owed: a vector of a genesis whose keys are of another length than suite
  1's, with its id.

### D132. Software says what it knows, and no forward path is promised

**Choice.** Where software meets a base, or a service on the wire, that it
does not read, it says what it knows, not what to do: "This app can't
check Ben's identity: it uses a format this app doesn't read"; for W2 of
[D115](#d115-a-changed-service-on-the-wire-gets-a-new-name), "Ben's laptop
speaks something this app doesn't". It never says "update", "newer" or
"older". A base is named only by its hash, never by a name or number it
gives itself; software may show a short form of the hash, so that two
people can compare. Where to find software that reads a base stays out of
band: no base document carries a link.
[evolution.md](spec/evolution.md#anything-new-is-named-by-hash) says
openly that there is no official forward path: bases are named by hash so
that branches never collide, and which bases software reads is its maker's
choice. evolution.md, spaces.md, calls.md and experience.md no longer tell
a person to update.

**Replaces.** "Update to check Ben's identity", "Update to follow Garden
club" and "Once updated" in evolution.md and spaces.md (the promise
[D118](#d118-a-genesis-naming-an-unknown-base-is-held-unjudged-whatever-its-signatures-hold)
rested on); W2's "Ben's laptop needs an update"; and, in experience.md,
"Software too old".

**Why.** The author, 2026-12-05, agreed after the fresh-start notes'
question 4. A device cannot tell a later base from a separate branch
someone else made, so "update" promised a forward path the specification
does not have, and told the person something the software did not know.
A name a base gave itself could be given by two branches; a hash cannot.

**Cost.**

- A person told only "a format this app doesn't read" has to find out by
  other means what to do, if anything.
- An implementation's own store, which its maker versions
  ([implementing.md](implementing.md)), is not a base: what
  [clients.md](clients.md) says of data from a later version of the same
  software is not changed by this.

### D133. Test vectors are strict JSON, for test programs only

**Choice.** The base's test vectors are JSON files, a container for test
programs, in a strict form: every byte value a lowercase hex string; no
floats; an integer above 2^53 as a string; the text rendering, where
given, a string field for people. What is checked is always the hex of the
base encoding. Prose stays in [vectors/README.md](vectors/README.md), which
says that nothing a device stores, signs, sends or exchanges with a window
uses JSON. The Markdown vector files are replaced, not kept beside. And
the recovery sheet's form of a host's key leaves the vectors
[D127](#d127-test-vectors-are-part-of-the-base) owes: the author agreed
that the sheet's host and its key form leave the specification (the
fresh-start notes, question 6), and
[proposals/recovery-device.md](proposals/recovery-device.md) says what
takes their place. Until that is written, hosts.md keeps the form, pinned
by nothing.

**Replaces.** In D127, "written in the text rendering and hex, not in
JSON", and "the recovery sheet's form of a host's key" among what is owed.

**Why.** The author, 2026-12-05, the notes' question 7. Vectors are read
only by tests, never by a running device, and JSON is what vectors are
commonly shipped in, so any test program can read them. D127's "not in
JSON" misread the author's rule, which is that no format of the
specification is JSON; [D82](#d82-no-json-in-the-specification-the-local-interface-is-the-base-encoding)
already let test vectors use it. A container for tests is not one of the
specification's formats. Hex of the base
encoding keeps the check on bytes, where two implementations must agree.

**Cost.**

- A test program needs a JSON reader. In the reference service the
  protocol crates keep it a dev-dependency only, and a test enforces it.
- The Markdown vectors of 2026-12-05, readable as they stood, are gone.

### D134. A recovery names only the key that signed it

**Choice.** In [model/rules.md](model/rules.md), a `recover` gives its new
root a power, makes it a root's adding entry, and names it, only if the
entry is signed by that root: `power0`, `root_add_entry` and `named_in` each
gain `signer(D,N)`. A `recover` signed by anyone else names nothing; it is
an entry no rule lets count. A scenario in
[model/scenarios.py](model/scenarios.py) holds it.

**Why.** Found 2026-12-06 by the night's judging-before-storing round, and
approved by the author 2026-12-08. Anyone who can put an entry into a log
(a contact, a co-member) could write a `recover` naming another's device or
admin key as its new root, signed by a throwaway key. Shapes are read from
every entry, valid or not, so the key got power 3 beside its own: it became
`ambiguous`, and nothing it had signed counted, on every device that took
the entry. The rules already required the new root's signature for a
recovery to take effect (`signer_ok`); the layer of shapes did not. An
`add_key` is not open to the same, because its proof of possession binds
the power, and only the added key can make it.

**Cost.** None for an honest recovery, which its new root always signs.
Whoever holds a key can still make that key `ambiguous` (a `recover` naming
itself, or an `add_key` at another power with its own proof, concurrent
with the first): a stolen key can void what it signed before. That is
older than this decision and is not changed by it.

### D135. Every packet fits a relay, and no smaller limit

**Choice.** In [spec/link.md](spec/link.md#packets), a packet that is not
itself relayed is at most 1224 bytes, the 1232-byte datagram less the 8-byte
relay header. A data packet is 32 to 1224 bytes; it was 32 to 1200.

**Why.** Found 2026-12-08 by the link round, and approved by the author the
same day. A data packet carrying `rekey` cannot fit in 1200 bytes: the
ML-KEM-768 public key alone is 1184 bytes, and 1200 bytes leave 1168 for the
frames after the 16-byte header and the 16-byte tag. The reference service
already sent 1224. The 1200 was a habit from QUIC, not a limit anything
needs: the relay header is the only wrapper inside the 1232-byte datagram,
nothing is relayed twice, TCP's length prefix sits outside the datagram, and
a radio carrier fragments inside itself. The initiation is already 1216
bytes, so a path that cannot carry 1232 fails at the handshake whatever the
data packets are. The author chose one limit for every packet over an
exception for `rekey`: one number for a second implementer to get right.

**Cost.** A reader that refused data packets over 1200 bytes misreads the
new ones; the fresh start changes the wire anyway. Nothing else in the
specification was sized to 1200.

### D136. A space names its suite, and a device lists its space keys

**Choice.** Three things come into the base from
[proposals/pq-signatures.md](proposals/pq-signatures.md#5-space-suites):

- **The protocol record's field 3, the space's suite**, named by the hash
  of its document, as a base and a carrier are. Every space's genesis names
  one, space suite 1 included: one with no field 3 is malformed, as one
  with no protocol record is
  ([D130](#d130-every-genesis-names-its-base)). Software that reads field 3
  and does not know the suite it names holds the space unjudged, as for a
  base it does not know, and says so in
  [D132](#d132-software-says-what-it-knows-and-no-forward-path-is-promised)'s
  words: "it uses a format this app doesn't read"
  ([evolution.md](spec/evolution.md#a-space-suite-a-device-does-not-know)).
  In an identity's protocol record field 3 is malformed (amended
  2026-12-09, the author: suites are proper to spaces): a genesis with it
  is malformed, and a `set_protocol` with it is allowed to no key, so its
  entry is invalid and stays in the log, and later entries are judged as
  usual (the author: "Yes, call it invalid").
- **`add_space_key`, identity op 11**: the device or admin key it is for,
  the suite's hash, and the space key's bytes
  ([identity.md](spec/identity.md#space-keys)). The base says how it is
  read and kept; each suite's document says what the bytes must be and how
  they are checked. A device has one space key for each suite, used in
  every space of that suite, never one for each space. An admin or root
  writes it, or the key it is for. It is alone in its entry, never in the
  entry that adds the device. A key its own suite refuses is no key, and
  its entry stays valid; software that reads the suite tells its person.
- **A document for space suite 1**,
  [suites/space-1.md](suites/space-1.md): today's spaces, signed with
  Ed25519 by the device's or admin's own key, with no space key. Until the
  freeze it is named by its draft name, `BLAKE3("cardinal draft space
  suite: 1")`, as space suite 2 is by its own, and written in every
  genesis, as the zero base is. Space suite 2's list of what it replaces
  names it.

A suite's draft name is `BLAKE3("cardinal draft space suite: " || short
name)`, after the carriers'. Neither field 3 nor `add_space_key` is a
lock ([D131](#d131-what-every-base-keeps)): a device that does not know a
base reads neither. In [model/rules.md](model/rules.md), `badops` allows
`add_space_key` to admin and root keys and to the key it names, alone in
its entry; two scenarios hold it.

**Replaces.** In [suites/space-2.md](suites/space-2.md), "its entry is
invalid" for a space key of the wrong length or weak: the key is refused
and the entry stays valid. In the proposal, "left out for space suite 1",
already gone by D130, and "the admin's entry that adds a device carries
its `add_space_key` ops". The fresh-start notes' question 8 is answered.

**Why.** Approved by the author 2026-12-08 ("Ruling 1"). Space suite 2
rested on what the base did not define, and the night round that built it
(night-builds/2026-12-06.1, suite-2.md) found two failures in software
without it. That software judged a suite-2 genesis malformed, where
[D118](#d118-a-genesis-naming-an-unknown-base-is-held-unjudged-whatever-its-signatures-hold)
means it to be held unjudged, because it did not read field 3; and it read
`add_space_key` as an op nobody defined, which made the identity entry
holding it invalid. With both in the base, software that lacks a suite
still reads what names it, and holds rather than rejects. A suite must
never make an identity entry invalid, or software with and without the
suite would disagree on validity; so a refused key is no key, and the
software that refuses it fails loudly, not silently. An entry of its own
keeps a suite's verdict away from the entry that adds a device. A space
key for each space would be a key to list for every space a person joins;
one for each suite is listed once.

**Cost.**

- 35 bytes more in every space's genesis (computed).
- The reference service writes field 3 in every genesis, and rejects a
  space genesis without it. It reads `add_space_key`, keeps it, and uses
  no key it lists while it reads no suite but space suite 1.
- A log tells which suites its devices list space keys for. The proposal's
  rule against that leak, that software lists a key for every suite it
  implements, is not taken here.
- Space suite 2 still rests on space keys in the authors rule, and on
  padding, and is not built.

### D137. Four more op shapes are allowed to no key

**Choice.** [identity.md](spec/identity.md#operations)'s list of ops "not
written as its table says", each allowed to no key, gains four shapes:

- a root's `add_key` that carries field 3, a link key. A root has no link
  key, and its proof of possession ends at `varint(power)`;
- a device's or admin's `add_key` that carries field 6, a recovery public
  key;
- a `recover` without field 3, the link key of the device that will
  receive shares, or without field 5, the new root's recovery public key;
- a `set_recovery` whose list of guardian records (field 4) is not as long
  as its list of commitments (field 1).

Such an op makes its entry invalid. The entry stays in the log, it names
no key, and a decision written this way is never in effect. In
[model/world.py](model/world.py) such an op is `("misshapen", op)`, which
`badops` allows to no power; scenarios X6 to X9 in
[model/scenarios.py](model/scenarios.py) hold one shape each, and the
fuzzer writes some.

**Replaces.** The reading that an extra field on these ops is an unknown
field, or that a root's proof covers a link key it carries.

**Why.** Found by the coverage review of 2026-12-06 (gap 2): the table
said "device and admin only" and "roots only", and the list did not name
these shapes, so one implementation could ignore the field and another
refuse the entry, and the two would disagree on validity. The reference
service accepted a root `add_key` with a link key and let its proof cover
it. Approved by the author 2026-12-08: "Easier to be strict and punish
non-compliance than to force everyone to code exceptions for ever and
still have breaks."

**Cost.** None for software that writes these ops as the table says, as
the reference service does. A recovery or policy written wrongly is lost,
and must be written again.

### D138. A contest starts a new epoch at once, with no chase

**Choice.** A writer that learns a member of a space is
[contested](spec/identity.md#contested-identities) starts a new epoch in
that space at once, in an entry of its own, leaving the member out
([spaces.md](spec/spaces.md#a-contest)). It rotates them out only if the
current epoch may still wrap them, by its own record of what it knew when
the epoch reached it, which now notes whom it knew to be contested beside
whom it knew to be frozen. Where another device started that epoch, the
writer first asks that device for the member's identity log, and rotates
only if the member is still contested once it holds that, or if the device
cannot be reached. The contest ends by a recovery, whose new encryption
key calls for a new epoch, and that wraps the member again. `rotate` wraps
for no member the writer knows to be contested.

**Replaces.** identity.md's "contacts SHOULD NOT ... rotate spaces to its
keys", which the night round of 2026-12-08 (identity-flows) read as
"leave them out of new wraps" without a new epoch.

**Why.** Approved by the author 2026-12-08, on the condition that it must
not start a rotate-out, rotate-in chase when the real owner is reinstated,
say by a copy of the log carried by hand. The thief holds the words, so
the thief can open the recovery wrap of the identity's current key, and
anything wrapped for it after the contest is theirs too. Waiting for the
next write leaves what other devices write under the old epoch meanwhile.
Asking the device that started the current epoch bounds the chase: a
device that wrapped the member either never knew of the contest or saw it
end, and in the second case the asker learns of the end before it acts.
Each device rotates at most once out and once back in.

**Cost.**

- One epoch, about 1.2 KB a member, in every shared space on each device
  that learns of a contest, at once. Devices that learn of it at the same
  time each rotate once; nothing in an epoch says whom it left out, so a
  device that learns after another's rotation reached it rotates too.
- One identity-log reconciliation with the epoch's writer before each such
  rotation, where that device can be reached.
- A device that cannot reach the writer may rotate out a member whose
  contest has ended, and rotates them back in when the recovery reaches it.

### D139. Contested and frozen senders are refused silently

**Choice.** Devices refuse new space memberships and new contact
invitations from an identity that is
[contested](spec/identity.md#contested-identities) or
[frozen](spec/identity.md#frozen-identities). The refusal is silent on the
wire: nothing goes back to the sender. In an invitation's session the side
that finds the other contested or frozen, once it holds the other's log,
ends the session as for a refused identity, before it sends a genesis or
`done`, with nothing made and the use not counted
([contact.md](spec/contact.md#accepting)). The person who refuses is shown
why. A refusal never stops the exchange of identity logs, which flow by the
normal sync, so each side gets the other's entries, the end of a contest
included. The sender's own software, while their identity is contested,
tells them that invitations and offers go unanswered until their guardians
settle it.

**Why.** Approved by the author 2026-12-08. He questioned any reply to the
sender: an answer tells a thief holding the words that the contest is
known, and what to try next. The person receiving it still needs to know
why nothing happened, and the person whose identity is contested needs to
know why nobody answers.

**Strength.** MUST NOT, the author, 2026-12-09, asked whether "refuse"
meant SHOULD NOT or MUST NOT: "MUST NOT". Where one implementation
accepted what another refused, a thief would use whichever accepts.

**Cost.** Someone whose identity is contested cannot make new contacts or
be added to new spaces until their guardians settle it. A contact who
already holds a space with them, or reaches them again by an invitation,
is not refused.

### D140. A canonical state's blob is sealed under the epoch of the entry that names it

**Choice.** A successor's initial state, `start` field 4, is one blob of
the canonical state's encoding, sealed with the convergence secret of the
successor's first epoch, the one its genesis starts
([spaces.md](spec/spaces.md#the-successor)). A checkpoint's state blob,
field 3, is one blob of the same encoding, sealed with the convergence
secret of the epoch the checkpoint's own entry is written under
([state.md](spec/state.md#checkpoints)). Field 2, the state root, names
the state whatever epoch sealed it, and a reader checks the blob against
it. [vectors/space.json](vectors/space.json) pins a checkpoint with its
state blob.

**Why.** The author, 2026-12-08: the bytes of condition 3 of following
were already pinned (the canonical state record, deterministic chunks),
and only the epoch whose secret seals them was open. Pinning the
successor's epoch 0 lets every follower compute the same reference and
compare it, whatever epochs have started in the successor since. A
checkpoint needs no such rule to be checked, since its root is
epoch-free; the entry's own epoch is the one its writer holds. Field 3 is
what lets a light holder start from a checkpoint another device of its
person's wrote without working the state out itself
([D120](#d120-checkpoints-are-in-base-1-and-are-built-first)).

**Cost.** A successor's genesis is checked against its first epoch's key,
which every member it names can open. The reference service now writes
field 3 in each checkpoint and starts a light holder from one of its
person's; it still receives the entries before the checkpoint, to judge
what follows it.

### D141. Three sources of a name, and what the same-name warning compares

**Choice.** In [contact.md](spec/contact.md#who-a-person-knows):

- **Three sources of a name are kept apart**: who someone says they are
  (the name they give themselves), who others say they are (the name an
  introducer suggests or a group's admin gives them), and what this person
  has seen themselves (their own petname, how they met, the groups they
  have been seen in). Software never merges them into one name. Wherever
  it reports a person, each name comes with its source, with how they met,
  the introducer and the groups they have been seen in alongside.
- **Past names are remembered**: each name an identity has given itself
  that a device has seen, with when it first saw it and where.
- **A name someone gives themselves never passes for a petname**, and the
  person's own contacts are visibly marked wherever people are listed, by
  more than colour alone.
- **The MUST warning's match**: two names match when they are equal once
  each is put in Unicode Normalization Form C and then default case
  folded (the Unicode Standard, section 3.13), and the warning reaches
  every identity a device remembers: its contacts, the members of spaces
  it has seen, and anyone else it remembers.

Letters that look alike, warnings about mixed scripts, a confidence score,
asking the person to check in person, and a panel of what is known about
someone are the application's, and MAY.

**Replaces.** "Software MUST warn when a name matches another identity it
remembers", which said neither what a match is nor how far it reaches
(the night round of 2026-12-08, identity-flows, asked).

**Why.** Approved by the author 2026-12-08, from his essay "Who do you say
that I am?": there are three sources of identity, who people say they are,
who others say they are, and what we observe ourselves, and each is worth
something only while it is kept apart from the others. A name someone gives
themselves costs nothing to choose, so it must never look like the name
this person chose; a change of self-given name is itself something seen.
NFC and default case folding are the Unicode Standard's own caseless
matching, with libraries for both on every platform, so two applications
warn of the same pairs; anything looser is a judgement each makes for its
own people.

**Cost.** A device keeps every self-given name it has seen, which grows
with the people it meets. The reference service keeps it in a file of its
own, computes each name's source and the match, and reports none of it
over the interface yet: the fields are proposed in the night round's
report. It also trims white space at either end before comparing, which
this does not ask.

### D142. Addresses first: DNS is a convenience

**Choice.** In [hosts.md](spec/hosts.md#grants), nothing in Cardinal needs
DNS. A device MAY look host names up. A list of endpoints never names a
host by a host name alone: each host name comes with the addresses it
stands for, in the same list, wherever a device names a host (a device
node's field 6, a reach node, a grant, an invitation), and a host on
changing addresses writes its new ones as they change. A device dials the
addresses first and looks a name up, if at all, only after none answered.
[implementing.md](implementing.md#a-host-named-by-dns) says how a device
that looks names up keeps what they gave.

**Replaces.** "Host names are a convenience for hosts on changing
addresses" with no rule on what is dialled first, which let a list name a
host only by a name, so that a device that looks up no names could not
reach it; and implementing.md's advice to dial the name and fall back on
saved addresses.

**Why.** The author, 2026-12-09: "IP first. DNS look-up is optional. The
reach node should publish the IP or both, never just the host name. The
reason being that DNS is never a core requirement. It is an allowed
convenience feature." This answers the night round's question (2026-12-08)
on whether devices dial names at all, against the rule of 2026-10-30 that
names are for the recovery sheet only: devices may, after addresses.

**Cost.** A host behind a changing address writes its endpoints again when
the address changes, where a name alone would have covered it. A list
written before this rule that names a host only by a name is not
malformed; a device that looks up no names skips those endpoints, as it
skips any endpoint it cannot use.

### D143. An introduction carries claims, with who makes them

**Choice.** An introduction ([contact.md](spec/contact.md#introductions))
carries two names, each with who claims it: field 8, the name the
introduced person gives themselves, as the introducer last heard it; and
field 3, the name the introducer gives them, the introducer's own claim.
A petname is never sent. Field 3 is the public name the introducer saved
for that contact, a new contact field 14
([profiles.md](spec/profiles.md#account)), or one the introducer gives as
they make the introduction, or left out. When to ask for it is the
software's. Adding someone to a group offers the public name too.

**Replaces.** Field 3, "suggested name", which said neither whose
suggestion it was nor where it came from, so that the reference service
filled it with the introducer's petname when the introduced person had
given themselves no name (the night round of 2026-12-08, identity-rulings).

**Why.** The author, 2026-12-09, from his essay "Who do you say that I
am?": "We send what is claimed and by whom it is claimed. A pet name is not
a claim we make to other people, it is a claim we make to ourselves. So
when making an introduction: 'Alice, this is Robert from accounting.'
'Call me Bob.' When our claim is entered is up to software, but typically
when creating an introduction it would be like [no suggested name unless
we give one], unless we have saved a public petname." It is D141's three
sources carried onto the wire.

**Cost.** One more field in the introduction and one in the contact node.
An introduction written before this has field 3 meaning the introduced
person's own name; software reads it as the introducer's claim.

**Amended 2026-12-09.** A group's introductions stay automatic, for a
request naming a member who may be introduced, and never pass on the
asker's name for whom they meant ([profiles.md](spec/profiles.md#group)).
The author: "Yes, keep group introductions automatic". Any other request
waits for its person, unanswered: a decline would tell the asker that the
member may not be introduced, or that the person takes no requests from
them, which the person never chose to say. The author: "Yes, keep the
wait".

### D144. A member locked out of an epoch says so, and a person answers

**Choice.** In [spaces.md](spec/spaces.md#a-member-who-cannot-open-an-epoch):
a device that holds the entry starting an epoch, and gets no key for it
from any wrap, is locked out. Its software MUST tell its person which space
and since when. The device sets a new field 3 of its person's reach node
([profiles.md](spec/profiles.md#reach)) to that epoch's id, written with
the parents it can open, and clears it once it holds a current key.
Software shows the notice to its person, any member, the owner first,
with who started the epoch and when, and offers to answer it only where the
person may write `rotate` (readers too see it, the author, 2026-12-09:
"Yes, show readers too"); it MUST NOT rotate for it without the person's
yes. The answer is an ordinary
`rotate`. Nothing new goes on the wire beyond the one field.

**Replaces.** Silence: a member left out of an epoch, by a writer's mistake
or on purpose (wraps name no one, so nobody else can tell, and a junk key
in a wrap looks like any other), learned it only from entries they could
not open, and nothing said what to do. Also the open question from the
night round of 2026-12-08 (D138) of a device that learns of a contest late
and rotates once more: no request is answered automatically.

**Why.** The author, 2026-12-09, on learning that a writer could cut a
member out unseen: "The asker could just keep asking different writers in
a cycle. Maybe we just need humans in the loop. Maybe just a notice that
you can't read a space. And a manual rewrap option for writers ... Maybe
that is automated, except the actual new epoch. One way or another if
someone has to deal with it, then it can't spam repeatedly and someone
discovers that something is going on. The space owner?" A field of the
member's own reach node needs no new op and no new message: every role may
write it, it is kept and synced like any entry, and it reaches the owner
when they are next online. Recording in each epoch whom it left out was
weighed and left out: it would show every member who is frozen or
contested, and still could not catch a junk key.

**Cost.** A cut-out member waits for a person. The notice is seen by every
member, the one who cut them out included. A writer who cuts a member out
again each time is stopped only by the owner's succession, and a space
with no owner has no such remedy.

### D145. An epoch is a suggestion; a succession is a lock

**Choice.** In [spaces.md](spec/spaces.md#epochs): an entry's parents may
come from any epochs, and no entry is invalid for the epoch it is under. A
writer that leaves a `rotate` out of its parents writes under the epoch
before it, and the next entry that descends from both is under the newer
one again. Leaving someone out of an epoch is a choice made by the devices
that know a reason for it, as those that learn of a contest do. Only a
succession keeps a member out. Two consequences:

- A writer's other writes in a space do not wait for a contest's rotation
  ([A contest](spec/spaces.md#a-contest)).
- A locked-out member who may write `rotate` MAY start an epoch on the
  entries they can open, wrapped for every member as any `rotate` is, by
  their person's choice and never by software alone
  ([D144](#d144-a-member-locked-out-of-an-epoch-says-so-and-a-person-answers)).

**Replaces.** Nothing in the rules: they already judged entries without
regard to epochs ("backdating gains nothing"). It says so where epochs are
described, and settles two questions left open: whether writes wait for a
contest's rotation (2026-12-08, identity-rulings), and whether a writer cut
out of an epoch may rotate themselves back in (the D144 build).

**Why.** The author, 2026-12-09: "I think an epoch is a suggestion. Either
you build on it or you don't. It is in everyone's best interests if you
do." And: "Yes, real locks come from successions. Following an epoch that
cuts a person out is a choice that actors who note a contest make." A
locked-out writer cannot name an entry they cannot open, since an entry id
is inside its seal, so a rotation of theirs gains them nothing they could
not already do, and each one is a signed entry the others can see.

**Cost.** A writer cut out on purpose can start an epoch that includes
them again, and the one who cut them out can start another. Each is
visible, and the owner ends it by succession. A device that learns of a
contest may write once more under an epoch the contested side can read,
before its rotation lands.

### D146. An ambiguous identity is a non-member, from its cut

**Choice.** In [identity.md](spec/identity.md#contested-identities):
contested and frozen identities are **ambiguous**, and a contest is a fact
about a set of entries, never a time. An ambiguous identity's **cut** is
the entries that make it so (a contest's root replacements in effect; a
freeze's two decisions or two replacements), and a head of its log is
before the cut if none of them is in its causal past. One rule follows: an
ambiguous identity is treated as a non-member from its cut. It keeps its
place and roles, and what it did before the cut stands, but:

- a space entry of its counts only if the head it cites is before the cut;
  any other is held, kept and synced but not applied
  ([spaces.md](spec/spaces.md#authors));
- in its own log, root entries wait, except further replacements; device
  and admin keys from before the cut keep their powers;
- it is wrapped in no epoch, and nothing it offers is taken: memberships,
  invitations, anything it sends about a space.

Sessions and identity-log sync stay open, and recovery runs through other
identities, so it can be settled. A recovery in effect ends the ambiguity,
and held entries are judged as usual. A freeze never ends: software MUST
tell the owner of each space a frozen identity is in to succeed it, the
only thing that stops a stolen key nobody removed from writing with old
parents. What a device does from its own view (show it, start an epoch at
once, ask the epoch's starter, refuse policies with no guardians) is
behaviour, and never changes how an entry is judged.

**Replaces.** D58's "whether an author is frozen plays no part in which
space entries are valid"; D139's refusals and D138's epoch rule as rules of
their own (both now follow from this one); the reading of 2026-12-09 that a
contested person's own devices keep writing (their entries after the cut
are held too); "Neither side can add or remove keys", which said more than
the rules did (only roots cannot); and "the owner succeeds the space
without it" for a frozen member with no one told.

**Why.** The author, 2026-12-09, asking for a clean cut-off for "during a
contest": "State is written by all claimants. State is ignored by anyone
observing an ambiguous set of claims. A recovery via guardians etc is no
longer ambiguous. State is no longer ignored. ... perhaps a clarified rule
is that an ambiguous set of identity logs is treated as a non-member." And,
on a freeze: "the owner should be notified that a succession is needed so
hidden state can no longer be written." He asked whether arrival order
("when I saw this first") could catch entries backdated past the cut; it
is not used, since members would then disagree on what counts and an
honest device's late entries would be lost, and revocation already
discards what a removed key wrote outside the removal's past. D58 feared a
rule by which whoever could freeze an identity destroyed its spaces; the
cut answers that, since nothing before it is touched.

**Cost.** A contested person cannot write in their spaces until the
guardians decide, on any device. Entries a stolen device key writes with
old parents, before the cut, still count until the key is removed, or, for
a freeze, until the owner succeeds the space. A space with no owner cannot
be succeeded: there the frozen identity stays a non-member for good.

**Amended 2026-12-09.** The D146 build found that a stolen *admin* device
cannot be removed while the identity is contested, since only a root
removes an admin. The author: "Yes, accept the window and fix the text."
The guardians' recovery closes it, removing the key and invalidating what
it wrote concurrently, the keys it added included; letting one admin
remove another would let a thief with an admin device remove the person's
own.

**Amended 2026-12-09, the three states.** The author: "Ambiguous
identities are locked. Two logs with access to the words? locked. No
guardians? frozen. Two logs with guardians acting? frozen. There is no
lower level. Same rules about cutoff. Last agreed state. Changing guardians
is changing Identity." So: contested (settled only by the guardians'
recovery), and frozen (an unguarded contest, or guardians acting both
ways), and nothing between; the cut, in every case, is where the claims
part. For guardians acting under a replaced policy, that is their decision
alone, since the change in its past is agreed; everything written on the
change stands. The terms stay "contested" and "frozen", with "ambiguous"
for both: "locked" already means what a succession does (D145). He favours
freezing fairly aggressively: "device and wordlist loss are probably the
bigger threat than theft ... theft on an unlocked device will be rare.
Proper design should leave no secrets as plain text at rest."

**Amended 2026-12-09, whose rule it is.** The author: "generally lock and
freeze are how other's treat you, not how you treat yourself. I suppose you
could add devices till you are blue in the face, but your contacts won't
care." Root entries wait only while contested; a frozen identity's own log
goes on as it likes, and nothing in it past the cut counts for anyone
else.

**Owed.** [model/rules.md](model/rules.md)'s `space` program, its fuzzer
and scenarios; the reference node.

**Amended 2026-12-10.** "Wrap for no one it adds whom they had not heard
of before" did not say before what. A writer wraps a new epoch for no one
a frozen member added whom its device did not already hold as a member
when it learned of the freeze. The addition stays valid; only the key is
kept from it, which is the writer's choice since
[D145](#d145-an-epoch-is-a-suggestion-a-succession-is-a-lock), so it may
depend on what a device learned when. The owner, shown the frozen member's
additions, decides whom to carry when succeeding the space. The reference
service had wrapped for everyone a frozen admin added, so a stolen admin
device could add its thief and read on until the succession. Found by the
coverage map of 2026-12-10. The author: "Yes, only wrap for members known
before the freeze."

**Amended again 2026-12-11.** A device that first holds a space after it
learned of the freeze counts as members, for that rule, those wrapped in
the first epoch it opens there; read literally, it held no one, and would
have withheld every member the frozen identity ever added. The rule is for
frozen identities only. The author: "A, frozen only."

### D147. Secrets are kept under a key the platform protects

**Choice.** In [crypto.md](spec/crypto.md#secrets-at-rest): a device
SHOULD keep no secret as plain text at rest, holding its private keys,
encryption keys and epoch keys under a key its platform protects, where
that does not stop the device doing its job. Where it cannot, software
tells its person, and disk encryption is their answer.
[implementing.md](implementing.md#secrets-under-one-platform-key) has one
way.

**Replaces.** Silence. The reference service keeps `device.key` as hex in
an owner-only file, with the desktop keyring or a TPM noted as future
work.

**Why.** The author, 2026-12-09: "Proper design should leave no secrets as
plain text at rest." Asked whether it is reasonable and necessary, and
told that it protects a powered-off machine without disk encryption and,
above all, backups that copy a home folder, but not a machine already
running malware as its person, and that on Linux the desktop keyring stays
locked for a service started at boot, so an always-on device could not
start after a power cut: "yes SHOULD". It touches no other device, so it is
not a MUST of the protocol.

**Cost.** A dependency per platform. A Linux device started at boot keeps
its keys as before, and says so where the disk is not encrypted.

**Amended 2026-12-09.** The build found that a desktop keyring stays
locked for a service started at boot, so an always-on device whose key had
moved there could not start after a power cut until someone signed in. A
device that says it is always on keeps owner-only files until a key its
platform opens without a person, such as a TPM's, is built. The author:
"yes, (a) now and (c) later is proper. The main end goal is to not allow
devices that wander around with us to be easy targets. Those are not
always on as a general rule."

**Amended again 2026-12-09.** "Says it is always on" was the wrong test:
in the spec that is the device node's field 3, whether it helps others
now, plugged in and unmetered, which a laptop on its charger says too, and
which a platform that cannot read its power never says. The test is
whether the device is set to start before anyone signs in, because it was
installed that way or its person said so. The author agreed: "yes".

### D148. Your windows list everyone you know; applications only whom you pick

**Choice.** In the [local interface](interface.md), the person's own
windows, `contacts` is standard, not the reference service's own, and lists
the person's contacts with their names as [D141](#d141-three-sources-of-a-name-and-what-the-same-name-warning-compares)
and [D143](#d143-an-introduction-carries-claims-with-who-makes-them) keep
them; asked to, it lists everyone the device remembers having seen too,
each marked as not a contact, with where they were seen. `locked-out` and
`refresh` are standard as well, since
[D144](#d144-a-member-locked-out-of-an-epoch-says-so-and-a-person-answers)
requires what they show. In the [application interface](spec/apps.md#the-person-grants-spaces)
there is no contacts permission: the service's picker searches the
person's people, and on their asking everyone they have seen, and the
application learns only whom they chose, as handles of its own.

**Replaces.** `contacts`, `locked-out` and `refresh` marked as the
reference service's own, so that a window written to the standard could
not show the four names or a locked-out notice.

**Why.** The author, 2026-12-09: "I'd lean toward contacts or similar as a
permissioned api kind of like contacts in android. But it should be able
to find anyone you have ever seen. optionally. Is this the wrong place for
that?" Told that a window is the person and needs no permission, and that
an application reading the list is how address books leak, while the
picker gives the same reach with nothing handed over: "Yes."

**Cost.** Every implementation of the service must keep and serve the
people it has seen, which the reference service does already.
Since D164, they are kept in the account, not on each device.

**Amended 2026-12-09.** Listing everyone seen is for deciding who is who,
not for reaching them. The picker shows someone only seen, marked so, and
cannot choose them, since an offer travels in a relationship; nothing
starts an introduction on their behalf. The author: "The point of being
able to list people isn't (at least immediately) to be able to contact
them. It is to be able to make decisions about who is who. What happens
downstream of that inspection is up to you. You might ask for an
introduction. You might ask for a message to be relayed in the old
fashioned way. 'Please tell aunt Margaret that dinner is Tuesday.' Not a
protocol tool, just a person relaying a message." Relaying across several
people automatically, like mail to a friend of a friend, is for
applications later, and not designed.

### D149. Two kinds of identity entry are refused on arrival

**Choice.** A device MUST refuse two kinds of identity entry
([identity.md](spec/identity.md#refused-on-arrival)): it does not store
them, does not pass them on, and never names one as a parent. They are an
entry holding a `recover` not signed by the new root it names, and an
entry other than the genesis whose signer nothing in its causal past
names (as added, as a recovery's new root or kept key, or as a policy's
controller), except a lone `recover` naming its signer. Every other
invalid entry is stored and stays in the log, as before. A log held
unjudged is not judged, here included.

**Replaces.** Two passages that disagreed: identity.md said an invalid
entry "stays in the log", and sync.md that a receiver checks every object
against its layer's rules "before storing it", without saying which
identity entries that refuses. The reference service already refused
these two kinds, judged against every entry it had placed rather than the
entry's causal past.

**Why.** Found by the coverage map of 2026-12-10. Were one implementation
to keep such an entry and another to refuse it, an honest device of the
first could build on it, and the second could never place that honest
entry: the logs would split. Both kinds can never count, whatever else
arrives, and both depend only on the entry and its past, so every device
refuses the same ones in any order. Judged against everything placed, a
key named only in a concurrent branch would be refused or not by arrival
order; the causal past fixes that. The author, 2026-12-10: "Yes, make the
node's rule the spec's."

**Cost.** The reference service judges the signer against the entry's
causal past instead of everything it has placed. Junk that no rule lets
count is still spread no further than the first honest device.

### D150. A token is heard; membership is served

**Choice.** A delivery token is a ticket to be heard at the owner's host:
deposits, rendezvous, relay, and the owner's identity log
([hosts.md](spec/hosts.md#storage)). A host that is a device of the
owner's own and holds the token's space MAY also serve that space, and what
succeeds it, to a token session, but only when the session's device proof
names a member it holds as current: not removed, not left, not ambiguous
from its cut ([D146](#d146-an-ambiguous-identity-is-a-non-member-from-its-cut)),
and not someone a frozen member added whom it would wrap for no one. It
judges that on each request.

**Replaces.** hosts.md gave token holders the owner's log alone, while
spaces.md let a token session carry its space; the reference service
served the space to any holder of an active token.

**Why.** Found by the coverage map of 2026-12-10. A token names a space,
not a person: every member is given the same one, a member with no host
gives none, and it is not revoked by a removal through succession. Served
on the token alone, the space went on reaching whoever was taken out, who
could read none of the new epochs but saw their counts, sizes and timing.
Members reached only through hosts still need the space from somewhere, and
the device proof every token session carries already names who asks
([link.md](spec/link.md#identity-binding)). The author, 2026-12-11: "B,
check membership."

**Cost.** A host serving a space this way must hold it and judge its
membership; a host that only keeps sealed sets serves the log alone.

### D151. `connect` names the device to reach

**Choice.** Field 2 of a rendezvous `connect` without a token is the
signing key of the device the requester wants, as field 2 of `relay` is
([hosts.md](spec/hosts.md#rendezvous)). The device asked tells that device
alone, and replies about it alone, or with nothing; a device looking for
several asks once for each. With field 3 it is one of that contact's
devices, which the helper must have a direct session with. A `connect`
with a token still reaches every present owner device, each of which
answers for itself.

**Replaces.** The field was named only "device signing key". The
reference service sent its own key there and, serving, ignored it and
rang every device present.

**Why.** Found by the coverage map of 2026-12-10. The asker's key says
nothing the session's device proof does not already say. Naming the device
wanted wakes no other, and tells the asker nothing of devices it did not
ask about. The author, 2026-12-11: "A, the device to reach."

**Cost.** A device looking for all of a person's devices sends one request
for each, a few short messages more.

### D152. Two bases at once: hold the whole log

**Choice.** Two `set_protocol` ops of an identity, neither in the other's
causal past, that name different bases leave its base unknown, and a
device holds the whole log unjudged, as for a base it does not know
([evolution.md](spec/evolution.md#declaring-what-you-speak)): it relies on
no entry, before them or after. A `set_protocol` whose causal past holds
both, naming one base, settles it; a device that knows every base named
in the log then judges the whole log again from its genesis.

**Replaces.** The bullet held only what followed the two and kept judging
what came before, while "A base a device does not know" says such an
identity is never judged in part. The reference service held the whole
log from any `set_protocol` naming a base it did not know, and never
settled it.

**Why.** Found by the coverage map of 2026-12-10. Once a person has moved
where a device cannot follow, a removal it cannot read may already have
happened, a stolen phone taken out; relying on the keys from before would
go on trusting it. One rule for an unknown base and for an undecided one.
The author, 2026-12-11: "A, hold the whole log."

**Cost.** A person whose devices disagree about a base cannot be checked
by anyone until their own devices settle it. Rare: there is one base, and
an identity's suite is fixed at its birth.

### D153. An identity's field 3 is this base's rule

**Choice.** That an identity's protocol record with a field 3 is malformed
is this base's rule, not a lock
([evolution.md](spec/evolution.md#declaring-what-you-speak)). A genesis or
`set_protocol` whose record names this base and has a field 3 is malformed
or invalid as D136 says. One whose record names a base the device does not
know is held unjudged, its field 3 unread, as any such record is
([D118](#d118-a-genesis-naming-an-unknown-base-is-held-unjudged-whatever-its-signatures-hold)).

**Replaces.** D136's amendment of 2026-12-09 said "malformed" with no
limit, while "What every base keeps" says field 3 is this base's and a
device that does not know a base reads it not. The reference service
read field 3 whatever base the record named, and rejected the genesis.

**Why.** Found by the coverage map of 2026-12-10. A genesis naming an
unknown base is held whatever else it holds, and a later base stays free
to give field 3 a meaning in identities. The author, 2026-12-11: "A, only
under this base."

**Cost.** None beyond one check in the reference service.

### D154. A frozen identity has no encryption key

**Choice.** A [frozen](spec/identity.md#frozen-identities) identity has no
current encryption key ([identity.md](spec/identity.md#contested-identities)):
nothing is sealed to it, and whatever would seal to it cannot. While an
identity is contested, its current encryption key is still the latest that
is an ancestor of every root in effect.

**Replaces.** identity.md held every ambiguous identity's key to the latest
that is an ancestor of every root in effect, which for a freeze by
guardians left only the genesis key. The model rules and the reference
service restricted the key only while contested, and took a frozen
identity's latest key, which a thief may have written.

**Why.** Found by the coverage map of 2026-12-10. A frozen identity's keys
may be someone else's for good; it is wrapped in no epoch and opens no
session, so nothing needs its key, and leaving one would let a thief choose
what is sealed to it. The author, 2026-12-11: "B, no key while frozen."

**Cost.** `current_key` in model/rules.md gains `not frozen`; the reference
service returns no key for a frozen identity.

**Amended 2026-12-11.** It binds the frozen person's own devices as well:
they make no new space and start no new epoch while frozen, and what they
have stays readable. A succession leaves out every frozen member, since it
can wrap for none. The author: "A. It is definitely the behaviour we want.
D154 is about not relying on a frozen account to behave well."

### D155. A canonical state is exact or refused

**Choice.** A device refuses a canonical state that is not, byte for byte,
the canonical state of the state it describes: it reads it, writes that
state's canonical state again, and compares
([state.md](spec/state.md#canonical-state)). Field 6 is always written, 0
included.

**Replaces.** state.md said how a canonical state is made, and refused on
reading only a missing parent or a node that is its own ancestor. Order,
duplicates and whether field 6 is written at 0 were not said. The
reference service refused a duplicate id and a missing field 6, and took
any order.

**Why.** Found by the coverage map of 2026-12-10. A successor's initial
state is read from this record with nothing to compare it against, so two
readers that took different malformed records would start the same space
from different states. One rule covers every case, including those nobody
listed, and a device already writes the record. Strict, not permissive. The
author, 2026-12-11: "A, exact or refused."

**Cost.** Writing the record again on every read of one: a successor's
start and a checkpoint, rare.

### D156. A token holder need not say who it is

**Choice.** The initiator of a link session opened with a delivery token
MAY leave its device proof out ([link.md](spec/link.md#identity-binding)).
Such a session gets what needs no name: deposits, `connect` with the
token, relay, and the owner's identity log
([hosts.md](spec/hosts.md#what-a-mailbox-learns)). Fetching the token's
space needs the proof ([D150](#d150-a-token-is-heard-membership-is-served)).
An initiator that leaves it out sends another frame first, and a proof
after that is a protocol error.

**Replaces.** link.md required a proof in every session but invitations
to someone with no identity and restore, while hosts.md said a mailbox
does not learn who sent its envelopes. The reference service deposited
with no proof until D150, and then sent one.

**Why.** A contact who hosts someone would otherwise see who writes to
them, and how often, which it needs for nothing: the quota per token
bounds abuse, and an owner device judges a rendezvous by the requester's
static key. Hide what is not needed. The author, 2026-12-11: "A, no proof
to deposit."

**Cost.** A third case of a session without a proof, and a frame order
rule to tell a proof left out from one late.

### D157. A light holder fetches the history

**Choice.** A [light holder](spec/state.md#light-holders) that meets an
entry its checkpoint cannot account for, or must follow a succession,
fetches the full history from a full holder and recomputes. It asks no one
for a new checkpoint or for the state at a cut: no such request exists.

**Replaces.** state.md and spaces.md let it instead ask a full holder of
its own identity for a new checkpoint or the state at the cut, by a
request nothing defined. The reference service always fetched the history.

**Why.** Found by the coverage map of 2026-12-10. Being light is a local
choice that never changes a result, and the triggers are rare. A request
can be added later as a new op without breaking anything. The author,
2026-12-11: "A."

**Cost.** A large download on a small device when one of the triggers
arrives.

### D158. A reset says why, and sync ignores what it does not know

**Choice.** A link `reset`'s field 2 is a uint
([link.md](spec/link.md#streams)): 0 no reason given, 1 service not known,
2 message not known (an op or kind not known on a service with no error
reply of its own), 3 malformed. A reason not known is read as 0. Sync
answers nothing to an op it does not know and ignores it (W1); a later
sync op must be safe to ignore, or come under a new service name.

**Replaces.** The reason had no type or values, calls.md used 0 for
everything, and W2 owed both a reason and a sync answer for "not known",
while sync.md and W1 said an unknown sync op is ignored.

**Why.** Found by the coverage map of 2026-12-10. W2 says "not known" is
said, not guessed, and that needs a value to say it with. Sync messages are
not requests and replies, so ignoring is already the safe answer there.
The author, 2026-12-11: "yes."

**Cost.** Three reason values, and calls.md's resets sorted among them.

### D159. Three byte-level rules

**Choice.**
- Signatures are sorted by their keys' bytes, as unsigned values from the
  first, a key that is a prefix of another first; the order is part of the
  id rule ([encoding.md](spec/encoding.md#signed-objects)).
- The envelope lock reads the genesis's protocol record as field 5 of the
  op whose key 0 is 1, `start`, in the inner entry's field 5, a list of op
  records ([evolution.md](spec/evolution.md#what-every-base-keeps)).
- A chunk's or an index's ciphertext is at most 256 KiB + 16 bytes, and a
  fetcher refuses a larger one ([blobs.md](spec/blobs.md#fetching)).

**Replaces.** "Sorted by key" with no order, which only keys of one length
made safe; a lock that named `start` field 5 without saying where `start`
is; and a writer's largest chunk with no reader's bound.

**Why.** Found by the coverage map of 2026-12-10: a second implementer
would guess, and a reader had no bound on what it decrypts. The author,
2026-12-11: "yes to all three."

**Cost.** None for the first two, which the reference service already
does; the reference service adds the reader's bound.

### D160. A blob reader takes any tree that adds up

**Choice.** A blob reader refuses a tree whose lengths do not add up,
whose levels do not fall by one, or that is outside the bounds (1 to 3,000
entries an index, 8 levels, the size bound of D159), and takes any other
([blobs.md](spec/blobs.md#index)). The split at 3,000 stays a writer's rule.

**Replaces.** blobs.md said the split makes the same file give the same
tree, and the freeze list that the split is not frozen, without saying
whether a reader refuses another split. The reference service took any
tree within the bounds.

**Why.** Found by the coverage map of 2026-12-10. Strict is refusing what
is broken; a tree that adds up is not broken. Refusing every other split
would freeze the split, and every reader still agrees on every reference.
The author, 2026-12-11: "a."

**Cost.** Two writers that split differently store the same file twice.

### D161. A restore point is an account setting, and restore goes on as a device

**Choice.** A host of the person's own that they made one by their own act
is a **restore point**, recorded by an account setting `restore point `
followed by its signing key in lower-case hex, value true, written when it
becomes their host and deleted when it stops; a device that only named
itself never has one, and the recovery sheet prints a restore point
([hosts.md](spec/hosts.md#a-persons-own-host)). Restore step 5: once
the new device is an admin it is one of the person's devices, syncs with the
host as any does, and opens the account space with the latest recovery
wrap ([hosts.md](spec/hosts.md#restore)). The sentences about storage labels
are gone from step 5 and from the account's successor paragraph until R15.

**Replaces.** hosts.md kept a host by act, on the sheet, apart from one
that named itself, not on it, while the device node, "the one record", could
not tell them apart. Step 5 listed labels and opened sets, which needs
account kind 8, outside base 1. The reference service used the setting as a
reading, and went on as a device.

**Why.** Found by the coverage map of 2026-12-10. A laptop that named
itself moves, and is no place to send a person who has lost everything;
the person's act is what makes a restore point. The author, 2026-12-11:
"yes."

**Cost.** One setting for each restore point.

### D162. Joining always writes an entry

**Choice.** Joining a space writes one entry in it: the reach node where
the person has something to say there, and otherwise an entry with no ops,
which is valid and changes nothing in the state
([spaces.md](spec/spaces.md#holding-a-space)). Acceptance stays any valid entry.

**Replaces.** A member accepted by writing an entry, while joining with no
host to name wrote none, so such a member stayed only offered to everyone
until they wrote something, and how their own devices learned of the join
was unsaid. The reference service recorded it in the account alone.

**Why.** Found by the coverage map of 2026-12-10. Acceptance is an entry,
and that should hold whether or not a person has a host. Every member, and
the person's own devices, then learn of the join the same way. The author,
2026-12-11: "A."

**Cost.** One small entry for each join with nothing else to say.

### D163. Six host and contact readings

**Choice.** The reference service's readings, made the specification's:
1. Host error codes by refusal ([hosts.md](spec/hosts.md#service-messages)):
   1 no usable token or a requester the op is not for; 2 busy, a quota or
   relay bytes used up, or too soon; 3 an op not known, or a device, label
   or object not there; 4 a field missing or of the wrong type.
2. Refusing someone: a fresh token in every space they share with others;
   in the relationship with them, only a revoke
   ([hosts.md](spec/hosts.md#delivery-tokens)).
3. Local addresses pass to a requester whose observed IP address, the port
   aside, equals the owner device's ([hosts.md](spec/hosts.md#rendezvous)).
4. D142 across a list: every host's addresses before any host's name
   ([hosts.md](spec/hosts.md#grants)).
5. A device that named itself unasked takes itself out of a space's list
   when someone not trusted joins or a member stops being trusted
   ([hosts.md](spec/hosts.md#a-device-that-can-be-reached-names-itself)).
6. Two records of one contact naming different relationship spaces are not
   merged ([profiles.md](spec/profiles.md#account)).

**Replaces.** Codes with no mapping and a "busy" with no code; a fresh
token set where the refused person reads it; an address with its port,
which two devices behind one router never share; "addresses first" with
no scope; silence on a self-named device whose space changes; and a merge
that could drop a relationship.

**Why.** Found by the coverage map of 2026-12-10. Each is the reading the
reference service already made. The author, 2026-12-11: "yes to all six."

**Cost.** None beyond the text.

### D164. The people seen are the person's, in the account

*Moved to the journal by [D235](#d235-what-the-devices-notice-moves-to-a-journal): account kinds 12, 19 and 20 are journal kinds 1, 2 and 3.*

**Choice.** Account kind 12, `person seen`, with kinds 19, `seen as`, and
20, `seen in`, under it ([profiles.md](spec/profiles.md#people-seen)):
everyone the person has shared a space with, synced across their devices,
with first and last seen by their own clocks, last seen written at most
once in 24 hours, each name seen and each group seen in as a node of its
own. Never sent; kept until the person forgets.

**Replaces.** Kind 12, `member seen`, held out of base 1 until built;
D148's "each device keeps those it has seen itself"; the reference
service's local list, never synced.

**Why.** The author, 2026-12-02, agreed that the record "syncs and merges
in the account (a new device must know who everyone is)"; the coverage map
of 2026-12-10 found the spec and the service per device. The author,
2026-12-11: "B, synced in the account is what I intended."

**Cost.** The account grows by a node for each person seen and each name
and group, and an entry at most daily for each person seen again.

### D165. An own host's mailbox waits 30 days

**Choice.** A host of the person's own keeps its mailbox as a contact's host
does: an envelope waits for each owner device that has fetched within the
last 30 days, and is deleted when they have all acknowledged it or after 30
days ([hosts.md](spec/hosts.md#a-persons-own-host)). "No limit" is for what
it keeps for the person's spaces.

**Replaces.** An own host kept "what it holds with no limit", while a
mailbox waits for the devices that fetched within a retention period that
an own host does not have, so an envelope waited forever for a device that
was gone. The reference service used 30 days.

**Why.** Found by the coverage map of 2026-12-10. One rule for every
mailbox; a device silent for a month syncs its spaces directly and needs no
notices. The author, 2026-12-11: "Yes A is reasonable."

**Cost.** None.

**Amended 2026-12-12.** Kinds 13 and 14 were taken (`self`, `not this host
here`): the nodes under a `person seen` are kinds 19 and 20. Readings from
building it: seeing someone is something they wrote or sent arriving (an
entry in a group the person is in, a hello, an invitation); `seen as`
records only names from a hello or an invitation; `added by` is the
earliest `add_member` in log order; a group only offered keeps nobody;
someone forgotten who is still in a group the person is in is seen again.

### D166. Hosts are named unasked only in a relationship

**Choice.** Software sets a reach node unasked only in a relationship. In
every other space the person decides, for that space, asked when they join
or accept it if they have a host to name, told that the address reaches
whoever joins later; no answer is a no, and they may change it in the
space's settings ([hosts.md](spec/hosts.md#telling-others-where-to-reach-you)).
An application's space is asked in the window that accepts it. A device
that names itself does so unasked only in a relationship with a trusted
contact. If an application's space is ever tied to a group, it follows the
group's answer ([later.md](later.md#an-applications-space-tied-to-a-group)).

**Replaces.** Unasked naming in any space whose other members were all
contacts, trusted or not, and for a device that names itself, all trusted
contacts; a question with no place to be asked for an application's space.

**Why.** History is shared within a space (D111): whoever joins later reads
every reach node ever set there, and taking a host out when they join
unshows nothing. So naming a host in a space names it to every future
member, and only a relationship cannot grow. A contact one chose not to
connect with, in a group of trusted people, would otherwise get the host
withheld in the relationship. The author, 2026-12-12, asked "Reach nodes
can only be shared per group correct? If you share it because everyone
already has it and then someone joins you can't really make them unsee the
reach node correct?", and then: "Generally yes, But if we ever have a way
to tie an app space to an existing group, the decision should just follow
the [group's] decision."

**Cost.** One question on joining a group or accepting a space, for a
person with a host. Fewer hosts named in groups of contacts, until the
person says yes.

### D167. Introducing unasked is set per group

**Choice.** Whether an admin's or owner's software makes the introductions
members of a group ask for without asking them is that person's choice for
each group, kept in field 7 of the group's space node in their account,
true if absent ([profiles.md](spec/profiles.md#group)). It is theirs alone,
synced to their devices, and never seen by the group.

**Replaces.** "Unless it has been told otherwise", with nowhere to keep it.

**Why.** Found by the coverage map of 2026-12-10. A family group can
introduce on its own while a large one is vetted. The author, 2026-12-12,
asked "per account or per space?", and to per group: "yes."

**Cost.** One field.

### D168. Twelve wire readings

**Choice.** The reference service's readings, made the specification's:
1. Ack ranges as in QUIC: `length` and `gap` each one less than the count;
   the first range carries gap 0, and anything else is malformed
   ([link.md](spec/link.md#frames)).
2. More than 256 ids in a `want` or `heads`, or 64 in a blob request, is
   malformed ([sync.md](spec/sync.md#fetching-objects)).
3. One stream for each `want` and each notice, ended by the holder once
   it has replied.
4. A flag written "true, or left out" (`symbols` field 6, `answer` field
   5) is 1 or absent; a 0 there is malformed, so that each value has one
   encoding. Booleans with a meaning when absent keep 0 as false. The
   author: "Under that reading. yes."
5. `mac1` is keyed with the static key of the packet's receiver
   ([link.md](spec/link.md#silence)).
6. The key-phase switch: the responder replies in the old phase and
   switches sending on the first packet under the new key; the initiator
   switches both on the reply; each accepts the old phase five seconds
   after its own switch; activity is a packet since the last rekey.
7. In an invitation, the invitee sends `done`; the inviter sends its own
   once it has the answer, then ends the session unless each trusts the
   other ([contact.md](spec/contact.md#accepting)).
8. Each side fetches the other's log before `hello` or `genesis`.
9. An invitation's text is also read in upper case and with white space
   around it, nothing else.
10. Same names are trimmed before matching, and "spaces seen" are groups.
11. A `start`'s fields 3, 4, 6 and 8 are all there or none is
    ([spaces.md](spec/spaces.md#control-operations)).
12. A frame of a type a device does not know is acknowledged and ignored,
    as D115 owed.

**Why.** Found by the coverage map of 2026-12-10: each left a second
implementer to guess. The author, 2026-12-12: "yes to all the rest."

**Cost.** None beyond the text, and a vector for ack ranges.

### D169. Pairing sends the link key in two packets

**Choice.** Pairing step 5's sealed message carries the X25519 half of the
sender's link key, and a second message, `{0: 5, 1: ciphertext}`, the
1184-byte ML-KEM half, under `derive("pair typer key", K)` or
`derive("pair shower key", K)` with a zero nonce, each key encrypting once:
1206 bytes ([contact.md](spec/contact.md#pairing)). Pairing stays for
devices that can see each other, on one local network or over Bluetooth.

**Replaces.** One message of about 1450 bytes, past link.md's 1232, which
the reference service sent and left to the network to carry.

**Why.** Found by the coverage map of 2026-12-10. A VPN or an IPv6 link
can carry less than 1450 bytes. Sealed with its own nonce the key's half
comes to 1233 bytes, one too many, and sent in the clear it would let an
eavesdropper key `mac1` and recognize the device's packets later. The
author, 2026-12-12: "I am tempted to make it local only. But thinking it
through 2 packets is probably the simplest route. Every other scheme
involves sneaker net or out of band handshakes."

**Cost.** One more datagram each way, two derive purposes, and a wait for
both.

### D170. Six readings from the node round

**Choice.**
1. A side that gives no device proof sends an empty one, `{0: 14}`, in its
   place ([link.md](spec/link.md#identity-binding)).
2. A device that named itself unasked takes itself out of a relationship's
   list at once when that contact stops being trusted
   ([hosts.md](spec/hosts.md#a-device-that-can-be-reached-names-itself)).
3. A call signal of an unknown kind from a sender whose signals are not
   taken is reset with reason 0 ([calls.md](spec/calls.md)).
4. A sync message out of its place is malformed, reset with reason 3
   ([sync.md](spec/sync.md#malformed-exchanges)).
5. How long "speaks something this app doesn't" is shown is the
   software's own ([implementing.md](implementing.md)).
6. Joining a space whose key has not arrived writes the join entry when it
   opens ([spaces.md](spec/spaces.md#holding-a-space)).

**Why.** Questions from the node round of 2026-12-11. Over UDP a proof left
out could not be told from one still on its way; the rest left a second
implementer to guess. The author, 2026-12-12: "Yes to everything else."
(The mailbox's error 1 to a device it keeps no mailbox for stands as D163
has it.)

**Cost.** None beyond the text.

### D171. Eight identity readings

**Choice.**
1. A policy with no data recovery leaves `set_recovery` field 5 out and
   field 6 out or empty; a field 5 present and empty is malformed.
2. Each parent is named at most once, in any order; a repeat is malformed.
3. The 64 KiB bound is the entry's signed object as encoded, signatures
   included: at most 65,536 bytes.
4. A genesis that breaks its MUSTs is malformed.
5. An op missing a field its row gives, unless the row says when it is
   absent, or with a field of another type, is not written as its table
   says; `set_recovery`'s threshold and delay included.
6. A `set_encryption_key`'s wrap for every key is the writer's duty, not
   validity; a key left out is given one by `wrap`.
7. Entries waiting for parents are held as many as the device chooses, and
   one let go is fetched again.
8. A guardian's share is `{1: i, 2: bytes(32)}`.

And: identity.md's layer list is no longer numbered, since model/rules.md
divides it into 13; model/world.py lets admins and roots write `wrap` and
any key of a guardian `endorse`, with a scenario.

**Why.** Found by the coverage map of 2026-12-10: each left a second
implementer to guess what is valid. The author, 2026-12-12: "yes to all
eight."

**Cost.** The reference service reads a missing threshold or delay as
malformed, not 0.

### D172. The key chain carries every tip

**Choice.** A `set_encryption_key`'s key chain (field 4) carries a record
for every encryption key set in its causal past that no other
`set_encryption_key` there follows, the losers of a concurrent change
included, and MAY carry older keys of the identity
([identity.md](spec/identity.md#the-identity-encryption-key)). A reader
opens what it can.

**Replaces.** "One sealed record per encryption key that is current in the
entry's causal past", which read narrowly is the one winner, and the
reference service's repair, which chains every key it holds.

**Why.** Found by the coverage map of 2026-12-10. Something may have been
sealed to the key that lost a concurrent change before its writer saw the
winner; chained by nobody, a new device holding only the newest key could
not open it, against "a new device needs only a wrap of the current key".
The author, 2026-12-12: "A, chain every tip."

**Cost.** A record more for each key that lost a race, rare and small.

### D173. What a contested identity sends: refused or held

**Choice.** From an identity a device knows to be contested or frozen it
refuses, silently, offers of a space, contact invitations, introductions it
makes or asks for, call and other ephemeral signals, and the clipboard. Its
entries in spaces, its reach node's changes included, are kept, synced and
held, not applied ([identity.md](spec/identity.md#contested-identities)).

**Replaces.** "Take nothing it sends about a space", which could be read as
refusing to sync its entries, against "any other is kept and synced, not
applied".

**Why.** Found by the coverage map of 2026-12-10. Messages about a space
are what a thief would use; the space's own entries must stay so that a
recovery can judge them. The author, 2026-12-12: "yes, spell out the
split."

**Cost.** None beyond the text.

### D174. A succeed names its genesis's sealed id

**Choice.** `succeed` field 4 is the sealed id of the successor's genesis
([spaces.md](spec/spaces.md#control-operations)). A member who can open no
wrap of that sealed entry has been left out, whatever field 2 says, and is
told.

**Replaces.** A rule that a member who opens no wrap of the successor's
genesis was left out, with no way for it to know which sealed entry of the
trail that is, since the successor's id is inside the seal. The reference
service told a member only when field 2 named it.

**Why.** Found by the coverage map of 2026-12-10. Field 2 is display only,
and an owner could leave someone off it; the sealed id makes the MUST
checkable. The author, 2026-12-12: "A, add the sealed id."

**Cost.** 32 bytes in each `succeed`.

### D175. Six space readings

**Choice.**
1. A device judges itself locked out of an epoch only once it has finished
   reconciling the space with a peer; the notice clears once no epoch it
   names is still unopened; two devices' values are two notices
   ([spaces.md](spec/spaces.md#a-member-who-cannot-open-an-epoch)).
2. A rotation "at once, in an entry of its own" is the device's next
   entry, unless one it already wrote started the epoch.
3. A reader's light device starts from a checkpoint its own devices worked
   out and kept, never written ([state.md](spec/state.md#light-holders)).
4. Reconciling before a `succeed` may be with any holder, a host included;
   with holders but none reachable it waits and says why; with no other
   holder it goes on.
5. Software refuses an `add_member` whose next rotation would not fit in
   256 KiB; a writer's rule, not validity.
6. Any holder, a host included, rejects a sealed entry over 256 KiB.

And: ephemeral messages other than calls are each application's to
define; "every space MUST have a full holder" is now said as what it is, a
condition for the space to survive.

**Why.** Found by the coverage map of 2026-12-10; mostly the reference
service's readings. The author, 2026-12-12: "yes to all six."

**Cost.** None beyond the text.

### D176. Eight base and blob details

**Choice.**
1. Of an entry under a base the device does not know, it checks the
   signed-object frame and the log's frame, and none of this base's sizes;
   it holds as much as it chooses ([evolution.md](spec/evolution.md#a-base-a-device-does-not-know)).
   This settles D131's open question.
2. A reference's top index is at level `levels - 1`; `levels = 0` names one
   chunk of exactly `size` bytes ([blobs.md](spec/blobs.md#references)).
3. A signed object has at least one signature
   ([encoding.md](spec/encoding.md#signed-objects)).
4. A checkpoint's frontier, when given, is its entry's parents, or the op is
   malformed ([state.md](spec/state.md#checkpoints)).
5. A checkpoint's state root is checked against what its blob opens to.
6. Secrets at rest are local behaviour, not base
   ([crypto.md](spec/crypto.md#secrets-at-rest)).
7. The recovery sheet's form is already off the base table (D133).
8. The base's vectors are listed in vectors/README.md; link, mailbox, sync
   and cpace are wire.

**Why.** Found by the coverage map of 2026-12-10. The author, 2026-12-12:
"yes to all eight."

**Cost.** The reference service stops applying this base's 64 KiB to an
entry of a base it does not know.

### D177. Large friend spaces come by succession, not a break

**Choice.** Base 1 holds about 200 members a space
([spaces.md](spec/spaces.md#distribution)). The need is recorded as
[R24](requirements.md#what-cardinal-must-do): a person's own space with one
writer and up to about 10,000 readers, each reader's cost per key change
small. Its mechanism, a reader fetching only their own wrap or a tree of
keys, is open ([later.md](later.md#large-groups)), and arrives as a new
base or space suite that spaces reach by succession: update the software,
succeed the spaces, nothing else.

**Why.** The author, 2026-12-12: "We will need to go over 200 members",
then: "The expectation comes from social media uses. I suspect the form we
will use is each person sets up a space that their 'friends' join. They
post to their own space and read from friends. The most gregarious real
people might have 10k 'friends' … Other types of social media don't need
larger spaces because you are counting on 'followers' of a space getting
data relayed through friends of friends", and: "keep base 1 at 200 …
I just don't want a breaking change later. A protocol can go from 2 to
20,000 overnight … It should be as simple as 'update your client, succeed
your spaces'." Spreading a rotation over entries would pass the cap but
make every reader download every wrap.

**Cost.** A person past about 200 friends waits for the new base; until
then software refuses the add (D175).

### D178. A removed device can pass as itself to a stranger, once

**Choice.** A known limit, said in [contact.md](spec/contact.md#accepting):
in an invitation the other's log comes from the other side, so a removed
device can show a stranger a copy from before its removal. Software checks
that log again from anyone else it can, and when the removal arrives it
treats the relationship as made by a device no longer the person's, and
says so.

**Why.** Found by the coverage map of 2026-12-10. Proving the log fresh
would need something online, and invitations work offline and from one
device. The window closes at the first sync with anyone else. The author,
2026-12-12: "A, known limit, recheck the log."

**Cost.** A stranger met by a stolen device has a relationship with the
thief until a log arrives from elsewhere.

### D179. Four recovery and group readings

**Choice.**
1. A recovery policy names at most 32 guardians
   ([identity.md](spec/identity.md#guardians)).
2. A recovering device keeps the new phrase as a secret at rest until the
   recovery is in effect and the person has written it down, then forgets
   it ([identity.md](spec/identity.md#keys-and-powers)).
3. A guardian's wait runs on each of its devices from when that device saw
   the threshold; nothing of it is synced.
4. The MUST to warn when someone refused is added to a space with the
   person is met by `groups`' `refused_added` and request 90,
   `group-refused-seen` ([interface.md](interface.md#numbers)); the warning
   names nobody.

**Why.** Found by the coverage map of 2026-12-10; 1 to 3 are the reference
service's readings. The interface carried only a standing count, which
never changed when someone refused was added. The author, 2026-12-12: "yes
to all four."

**Cost.** One field and one request.

### D180. Nine calls and interface readings

**Choice.**
1. A device that takes none of a ring's formats answers `end` with field
   3 = 4, "cannot take the call"; the caller says so and the person's other
   devices go on ringing ([calls.md](spec/calls.md#formats)).
2. A message on the `ephemeral` service is at most 192 bytes from a
   contact's device and 64 KiB from one's own; larger live data goes on an
   application's own stream, and what should be kept in an entry
   ([spaces.md](spec/spaces.md#ephemeral-messages)).
3. In a space of another suite, a device that cannot sign or check a group
   call's frames does not ring, and says the call uses a format it doesn't
   read.
4. `names` of a refused contact gives `contact` false and "Someone".
5. Someone only seen is shown by the first group's name for them, else
   their last self-given name, else one passed on or claimed, else
   "Someone", sorted by that name, then identity.
6. `secrets` `why` is a token (`chosen`, `starts at boot`, `missing`), with
   `why_words` for the words.
7. An identity start finds someone only with at least 8 hex characters,
   and only if it matches one person.
8. Notices kept for a window are bounded as the software chooses, oldest
   dropped first.
9. The picker is drawn by the person's own software: the service lists, the
   window draws ([apps.md](spec/apps.md#the-person-grants-spaces)).

**Why.** Found by the coverage map of 2026-12-10. On 2 the author asked how
192 bytes would not cover typing indicators, and then: "Don't streams act
as a type of ephemeral data that knows no limits?" They do, so the small
bound stays. The author, 2026-12-12: "yes to all nine."

**Cost.** A reason value, a field, and a few sentences.

### D181. A name that travels is at most 256 bytes

**Choice.** Every name sent to anyone, a self-suggested name wherever it
goes, a device's name, a name an introducer or an admin gives, is at most
256 bytes of UTF-8, and a longer one is malformed, never cut short
([identity.md](spec/identity.md#display-names)). Software may shorten a
name for display. Petnames, which never travel, have no bound.

**Why.** Found by the node round of 2026-12-12: an unbounded suggested name
of about 900 bytes still made a pairing datagram over 1232. Asked what is
reasonable, the author was told the common references (the UK government's
70 characters for a full name; passports' 39 in the machine-readable line;
messaging apps' 25 to 64; W3C's advice against short limits) and that real
names of 80 to 120 characters occur, in Spanish and Portuguese, Arabic and
Malay, Thai, South Indian and Hawaiian naming. In bytes, 256 holds at least
70 characters in every script. The author, 2026-12-12: "yes, 256 bytes."

**Cost.** A few extreme names must be given in a shorter form.

### D182. Asking about hosts in the interface, and seven readings

**Choice.** The interface carries D166 and D167
([interface.md](interface.md#numbers)): `group-create` and `app-join` take
`reach`, as `group-join` does, left out a no written as the person's;
`group-reach` changes the answer in any joined group or application space;
`group-set` takes `introduce_unasked`, and `groups` shows it. And the node
round's questions, read so:
1. The creator of a group is asked about their host as they make it.
2. A device that named itself in a relationship takes itself out when that
   contact stops being trusted, however it came to be named; D163's "someone
   not trusted joins" no longer has a case.
3. An application space's no is written once it opens, as its join entry is.
4. Two values of a group's `introduce unasked`: any false is false.
5. An empty cut or empty `judged with` list counts as there.
6. A pairing attempt ended for a missing half counts as failed against the
   code.
7. Software may show another device's release number where it knows it; D132
   forbids saying "update", "newer" or "older", not stating a fact.

**Why.** The node round of 2026-12-12 built D166 and D167 without a way for
a window to give the answers; the readings follow from the rulings. Asked
of the author with the bundle; recorded here as proposed.

**Cost.** Three fields and two reply fields.

### D183. Roots are fixed; device keys are swappable

**Choice.** An identity's roots are SLH-DSA-SHAKE-128s, fixed for its life.
Its device and admin keys are ML-DSA-44 in base 1, and each `add_key` names
its key's algorithm, so that a later base can add another and an identity
moves to it key by key, adding new keys and removing old ones. A device
that does not know a key's algorithm holds the log unjudged, as for a base
it does not know ([evolution.md](spec/evolution.md#a-change-of-suite));
narrowed by [D211](#d211-an-algorithm-a-device-lacks-holds-the-log-only-when-it-could-matter).
The post-quantum proposal is to be ruled point by point and built, review
or not, for one breaking release that lives beside 0.1.19.

**Replaces.** D117's "an identity's suite is fixed at its birth", for
device and admin keys.

**Why.** The lock exists for roots: a replaced root stays in the log, and
once its algorithm can be forged a concurrent replacement contests the
identity for good. Device and admin keys are replaced routinely, and a
forger's writes with an old key concurrent with its removal are what a
recovery already voids for a stolen admin. So the conservative hash-based
scheme anchors the identity, and the faster-moving lattice scheme stays
replaceable. The author, 2026-12-12: "Yes SLH-DSA is a great fit for
roots … ML-DSA-44 is fine for now. Is that one that can be swapped or is a
lock on that a forever lock?", and then: "yes, roots fixed, device keys
swappable". Of the proposal and the release: "we should perhaps merge
everything we have, review or not and build from there so it all gets
rolled out in one breaking release. perhaps signed with different keys
etc. so it can live next to 0.1.19 and 'cardinal update' doesn't move to
it."

**Cost.** An algorithm field in every device and admin `add_key`, and a
rule for an algorithm a device does not know.

### D184. A root signs twice: SLH-DSA and Ed25519

**Choice.** A root key is SLH-DSA-SHAKE-128s and Ed25519 together, 64
bytes, and a root signature both, 7,920 bytes, valid only if both halves
verify, each over the same domain-separated bytes: a plain AND
([proposals/pq-signatures.md](proposals/pq-signatures.md#the-root-two-signatures-both-required)).

**Why.** SLH-DSA rests only on hash functions, but its implementations are
young; with the AND a forger must break both, and after a quantum computer
still needs a flaw in SLH-DSA. The cost is 96 bytes and one fast check on
a rare signature. Whether the plain AND needs the binding the IETF's
composite drafts add is left to the cryptographer. The author, 2026-12-12:
"A, hybrid root."

**Cost.** 96 bytes a root signature and key, and a second verification.

### D185. Keys are named by fingerprint, algorithm included

**Choice.** A signature record in the identity suite names its key by a
32-byte fingerprint, `BLAKE3(algorithm id || key)`, and an object's id is
computed over the fingerprints; a verifier finds the whole key in the
`add_key` that added it, or in the entry itself for a genesis root or a
recovery's new root, and an entry whose key it cannot find yet waits.
Everywhere else that names a device, admin or root key uses the
fingerprint; only `add_key`, pairing and restore carry whole keys. Space
suite 1's keys stay their 32-byte Ed25519 keys
([proposals/pq-signatures.md](proposals/pq-signatures.md#3-keys-named-by-fingerprint)).

**Why.** A 1,312-byte ML-DSA-44 key in every signature would add about
half again to each, and to every record that names a device. With
algorithms swappable key by key (D183), the algorithm goes in the hash so
that keys of two algorithms can never be taken for each other. The
author, 2026-12-12: "yes, fingerprints with the algorithm in the hash."

**Cost.** A verifier must hold the `add_key` before it can check a
signature; one lookup a signature.

### D186. Guardians sign with their persona's root

**Choice.** `endorse` and `confirm` are signed only by the root of the
guardian's persona, in the persona's own log; one signed by a device or
admin key is invalid and counts for nothing. Every device of the guardian
holds the persona's root through the persona node in its account, so any of
them can still act. In the model, `badops` allows the two ops only at root
power ([identity.md](spec/identity.md#guardian-decisions),
[proposals/pq-signatures.md](proposals/pq-signatures.md#4-guardians-act-with-their-personas-root)).

**Why.** A confirmation is judged as of its own past and counts forever,
and a recovery is never undone. Signed by a device key, a break of ML-DSA
would let a forger write, for a threshold of guardians, confirmations with
parents from when each key was in effect, and take the identity; the
victim's root does not help, since the recovery replaces it. Of the rules
that judge a signature as of its own past, this is the only one where a
device-key break becomes a permanent takeover, and D183 makes the device-key
algorithm the swappable one. The author, 2026-12-12: "yes, guardians sign
with the root."

**Cost.** One root signature per endorsement and per confirmation, both
rare: about 0.5 s on a desktop and 1–5 s on a phone. A stolen guardian
device still casts that guardian's vote, as before (D31).

### D187. Every device lists a space key for every suite it implements

**Choice.** Two parts.

- **Space suite 1 signs with a space key.** Under the identity suite of
  D183 a device's key is ML-DSA-44, so it cannot sign a suite 1 space. Each
  device lists an Ed25519 space key for suite 1 with `add_space_key`, one
  per suite as D136 has it; suite 1 entries, and the frames of a group call
  in a suite 1 space, are signed by it, and `keep` names it. Written into
  [suites/space-1.md](suites/space-1.md) with the identity suite.
- **The leak rule.** Software lists a space key, for each device or admin
  key it acts as, for every space suite it implements that signs with a
  space key, used or not: when the device is added, and when an update
  brings a suite
  ([identity.md](spec/identity.md#space-keys),
  [proposals/pq-signatures.md](proposals/pq-signatures.md#space-keys-in-the-identity-log)).

**Why.** Identity logs are seen by contacts, co-members and hosts. A log
whose devices list space keys only for the suites they use says, of a
person who uses only suite 1, that every one of their spaces is Ed25519:
something nobody outside a space would otherwise learn, since a genesis
is sealed, that padding cannot hide, and that tells a later forger whose
spaces are worth the work. D136 left the rule out while suite 2 was a
sketch; with suite 2 in this release it matters. The author, 2026-12-12:
"yes, list a key for every suite."

**Cost.** One identity entry per device for each suite, written once
(about 3–4 KB with a suite 2 key, computed from the proposal's sizes). A
log tells which software a device runs. Replaces D136's "not taken here".

### D188. A relationship moves to a stronger suite by a new genesis

**Choice.** A side whose software moves a relationship to another space
suite makes a new relationship space in it and sends its genesis in an
invitation session, though it has the other as a contact; the invitation
may travel as a message in the old relationship. A side that has the other
as a contact takes it only when the new suite replaces the suite of the
space its contact record names and its software has that suite: its
record then names the new space, and the old one is kept as history. Of
two made at once, each device takes the smaller id. Nothing is carried;
each side writes its standing nodes again. Wherever the spec says the
relationship two people share, it is the one their contact records name
([contact.md](spec/contact.md#moving-a-relationship),
[proposals/pq-signatures.md](proposals/pq-signatures.md#a-relationship)).
This is the one exception to D109's "never a second relationship".

**Why.** A relationship has no owner and cannot be succeeded, and D109 and
the contact record's single field 3 left no way to put the space that
carries two people's messages and calls on a stronger suite. The author
had ruled on 2026-12-05 that a space nobody can succeed moves by people,
not by a mechanism; this is that for a relationship. The author,
2026-12-12: "yes, let relationships move."

**Cost.** One entry per standing node each side rewrites. The old history
is not committed in the new suite: once the old suite falls, entries can be
added to the old space with old parents, and software shows only what it
held at the move. An invitation is spent on the move.

Also recorded here: suite moves M1–M4 of the proposal's section 7 are
accepted in principle on 2026-12-12 ("yes, model first"), and enter the
spec only once the model and fuzzer hold them.

### D189. Envelopes are padded; stored entries are not

**Choice.** An envelope's plaintext is the payload followed by zero bytes,
to exactly 3,072 or 4,096 bytes: the smaller that is at least the payload's
length and, for a sealed entry, the payload's length less the entry's
encoded signature records plus a 2,560-byte reserve. An envelope is then
3,141 or 4,165 bytes encoded (computed from encoding.md), and a host
refuses any other size; an entry that fits neither goes as heads; wrong
padding is malformed. Stored entries, notices and link packets are not
padded ([hosts.md](spec/hosts.md#envelopes),
[proposals/pq-signatures.md](proposals/pq-signatures.md#9-sizes-must-not-tell-a-host-the-suite)).

**Why.** The author chose P-envelope on 2026-12-05: "if padding the
envelopes has only a temporary cost for the lifetime of the envelope then
pay it." A mailbox host is the party most likely to be someone else, and
without padding an envelope's size says the space's suite. Padding stored
entries too (P-stored) would cost every suite 1 entry 2.6–3.3 KB, five to
six times the storage, to hide the suite from storage hosts that are
mostly the person's own devices. The author, 2026-12-12: "yes, envelopes
only, no P-stored."

**Cost.** Envelopes grow from at most 1 KiB to about 4 KiB, while they wait
in a mailbox; the worst case of unsolicited traffic grows fourfold. A
storage host, and anyone who sees a sync's packets, can tell suite 1 from
suite 2 by entry size. A suite whose signature record exceeds 2,560 bytes
would show in envelope sizes. Decided before the freeze, since the sealed
form of stored entries is frozen.

### D190. A space moves to a stronger suite by its genesis

**Choice.** A **suite move** is a succession whose genesis, written by the
owner, names a suite the device has whose document lists the old suite as
replaced ([spaces.md](spec/spaces.md#moving-to-a-stronger-suite)):

- **M1.** It is decided by its genesis and ends the old space, whether or
  not a `succeed` names it; it voids nothing there.
- **M2.** It stands over every successor named in the old suite; of several
  moves, the smallest id.
- **M3.** Of other successors, one that leads to a move stands over one
  that does not, counting only successions a device follows on its own
  (owner's, naming the owner); a device that followed a move does not go
  back.
- **M4.** It is kept, when its device is removed, by a `keep` in the new
  suite.

With them, three readings of existing rules change. Following's condition 2
reads "some valid `succeed`" for "each", and a move needs none; D175's
"not sent until known open" does not hold a move back; and the trail
carries a move's genesis whether or not a `succeed` names it.

**Why.** Section 7 of
[proposals/pq-signatures.md](proposals/pq-signatures.md#7-moving-an-owned-space-to-another-suite)
found three holes once the old suite can be forged (a rival `succeed`, a
`succeed` that stops counting, the chain behind it). The author accepted
M1–M4 in principle, model first (2026-12-12). The model (branch
`suite-moves`, [notes](proposals/suite-moves-model.md)) held them, 84/84
scenarios and 0 fuzz failures, and found four things the author then
accepted: M3 must count only successions a device follows on its own,
else a forged hand-on to the forger's own identity really moves; "each" in
condition 2 is a forger's veto (8 fuzz failures with it); D175 would make a
move after the break from the forger's space; and the trail must carry a
move's genesis. Read "closes at its cut" as "ends": voiding more would void
honest work in flight and make one space's validity turn on another's. The
author, 2026-12-12: "yes to all four."

**Cost.** Validity of a space now reads what later spaces' geneses say of
themselves, as identity validity reads guardians' logs; the recursion ends
because a genesis names the space before it by hash. Not protected, by
nature: a device without the new suite, a member left out of the move, a
hand-on in the old suite before the move.

### D191. A session carries a device claim, not a signed proof

**Choice.** Frame 14 becomes `device claim`, `{1: identity id, 2: device
signing key}`, with no signature. The receiver checks that the key is in
effect in that identity's log, and that the log lists as its link key the
whole hybrid key the session used: the X25519 half as the session's
static key, the ML-KEM half as the one the handshake encapsulated to.
Where the handshake encapsulated to no ML-KEM key of the claimant (an
invitation, the restore case) the claim rests on X25519, as the handshake
does. The empty `{0: 14}`, and who may leave a claim out (D156, D170), are
unchanged; D150's "named by the device proof" reads "named by the device
claim" ([link.md](spec/link.md#identity-binding),
[proposals/pq-signatures.md](proposals/pq-signatures.md#10-sessions-a-device-claim-no-signed-device-proof)).
Under the identity suite of D183–D185 field 2 becomes the key's
fingerprint, 73 bytes in all (computed in the proposal), with the rest of
that suite's text.

**Why.** The handshake already authenticates each side to its whole link
key, post-quantum through its ML-KEM steps, and the identity log binds the
link key to the device; a signature over the handshake adds nothing. Under
D183 it would be an ML-DSA-44 signature, 2,420 bytes and a verification on
every session. Both halves must be checked, or a forger who breaks X25519
could pair someone's X25519 half with its own ML-KEM half. The review of
the first version asked for it (its 2.3 and 4.1). The author, 2026-12-12:
"yes, a device claim."

**Cost.** None on the wire beyond the change: 64 bytes less today, about
2.4 KB less per session under the identity suite. The receiver must know
which ML-KEM key the handshake encapsulated to; it does, from the log it
looked the peer up in. Today's link vectors carry a `device proof` frame,
and change with the node.

### D192. Post-quantum group calls sign with 20-second call keys

**Choice.** In a space of a post-quantum suite, each device on a group call
makes a fresh Ed25519 call key every 20 seconds and binds it with a call
key statement signed by its space key of that suite; frames are signed by
the call key, and a device takes a voice's frames under a call key for 30
seconds, by its own clock, after its statement arrived. Written in
[suites/space-2.md](suites/space-2.md#group-calls). Suite 1 calls are signed
by the suite 1 space key (D187). How statements travel, about 2,530 bytes
and so not in a call datagram, is for a section of calls.md,
[Call keys](spec/calls.md#call-keys)
([D202](#d202-suite-2-group-calls-carry-call-key-statements-as-a-signal);
amended 2026-12-12: it said "the version of calls.md that carries them");
software without it does not ring in such a space (D180).

**Why.** A 2,420-byte ML-DSA signature does not fit beside the sound in a
1,232-byte datagram fifty times a second. The threat is a member with a
quantum computer speaking as another member during the call; a key that
lasts a call might be broken while in use, one that lasts 30 seconds
should not be. A clock is safe here because frames are live and nothing
stored is computed from them
([proposals/pq-signatures.md](proposals/pq-signatures.md#11-calls)). The
author, 2026-12-12: "yes, 20-second call keys."

**Cost.** About 125 bytes a second per device per link, and well under
0.1% of a core (measured on the desktop, estimated on phones).

### D193. What stays classical

**Choice.** Five things rest on classical cryptography by choice, and the
spec says so ([crypto.md](spec/crypto.md#what-stays-classical),
[proposals/pq-signatures.md](proposals/pq-signatures.md#12-what-stays-classical-against-a-live-quantum-attacker)):
suite 1 spaces against an insider who can forge Ed25519; pairing (CPace
over Ristretto255); invitation sessions (X25519 and the secret, then an
ML-KEM rekey); the host in a restore until the rekey; and group calls in
suite 1 spaces. All but the first are windows for a live attacker, not
lasting forgeries.

**The deadline for a suite 1 space** is the author's: "spaces don't need
to move before ECC falls. They need to move before it becomes likely that
a space member will have a quantum computer and motivation." Only someone
holding the space's keys can forge in it, so the spec says a space moves
before such a person is likely to have both, and that Ed25519 falling
somewhere is not itself the deadline
([spaces.md](spec/spaces.md#moving-to-a-stronger-suite)).

**Why.** Making pairing or invitations post-quantum needs a post-quantum
password exchange: larger messages, younger designs, and D169's pairing
redone, against an attack that must happen live and leaves nothing that
lasts. The author, 2026-12-12: "yes, accept all."

**Cost.** None now. The CPace "quantum annoying" argument (Eaton and
Stebila, 2021) is cited from memory in the proposal and is to be checked by
the cryptographer.

### D194. A fresh start, and the base strings say `cardinal 2`

**Choice.** The post-quantum identity suite (D183–D185) replaces today's in
the draft, and nothing is carried over: each person makes a new identity,
pairs their devices, meets their contacts again, and copies their files in.
Every `cardinal 1` text the base uses becomes `cardinal 2`: the derivation
prefix, the handshake, rekey, `mac1` and pairing strings, and the context
strings the identity suite signs under. Space suite 1 keeps its own
strings (`cardinal sig 1`, `cardinal call frame v1`), which its document
owns: a string names the rules it serves
([proposals/pq-signatures.md](proposals/pq-signatures.md#13-a-fresh-start)).
Written into the spec with the identity suite's text, so that spec, node and
vectors change together.

**Why.** An identity cannot move its root to a new algorithm (D183), so a
fresh start is the only way there; drafts promise no compatibility. With
new strings, old and new devices fail plainly at the handshake rather than
half-working, which matters because the new line is to run beside 0.1.19,
and a recovery phrase made before makes an unrelated root now. The label
is domain separation only and claims nothing: a hash cannot serve, since
the strings are inside the document a base hash would name, and the label
is frozen with the base for good, so it is not a draft-era name. The
author asked whether a hash would be better ("I am not sure I have any good
claim to cardinal 2"), and then, 2026-12-12: "Ok go ahead with cardinal 2."

**Cost.** Every test vector is regenerated. 0.1.19 and the new line cannot
reach each other at all; two people must be on the same line to connect.

### D195. The identity suite's safeguards

**Choice.** Five details of
[proposals/pq-signatures.md section 2](proposals/pq-signatures.md#2-the-identity-suite):

1. **Hedged signing.** ML-DSA-44 and SLH-DSA sign hedged, with fresh
   randomness; test vectors fix it through the internal functions.
2. **Verify before release.** A device MUST verify every signature it
   makes, of any algorithm, against the public key before it stores it or
   lets it leave the device, and discards one that fails.
3. **Weak keys.** An ML-DSA-44 public key whose `t1` has every coefficient
   0 or 1023 is weak and signs nothing; an `add_key` adding one is not
   written as its table says, and pairing refuses it. Ed25519 keeps the
   refusal of small-order keys; SLH-DSA has none known.
4. **The root from the phrase.** 80 bytes of `derive("root key",
   entropy)`: the first 48 the three 16-byte seeds of
   `slh_keygen_internal` (SK.seed, SK.prf, PK.seed), the last 32 the Ed25519
   private key; a persona's root likewise.
5. **Pure signing with context strings**: `cardinal 2 object` (identity
   entries, grants, every identity-level object, over the id),
   `cardinal 2 add key` (the proof of possession), `cardinal 2 restore`
   (the restore proof, over `h`).

**Why.** Deterministic lattice signatures are open to differential fault
attacks, and Ed25519's and SLH-DSA's to faults that give the key from one
bad signature; phones are in other people's hands. A weak ML-DSA key would
let anyone sign as it. BLAKE3 is not an approved pre-hash, so the pure
forms sign the id under a context. The author, 2026-12-12: "yes to all
five."

**Cost.** Verifying what it signs costs a device about 0.5 ms per ML-DSA
signature on a desktop and 3 ms on a laptop in power saving (measured),
and triples Ed25519's signing time, still far under a millisecond. The
weak-key arithmetic, and the phrase derivation's departure from FIPS 205's
random bit generator, are for the cryptographer to confirm.

### D196. A tip the writer lacks is chained by whoever holds it

**Choice.** A writer of `set_encryption_key` chains every tip it holds and
does not wait for one it lacks. A device that holds a tip the current
key's chain does not reach writes the next `set_encryption_key`, chaining
it with the other tips, once it learns of the gap
([identity.md](spec/identity.md#the-identity-encryption-key)). Answers the
node round's question on D172 (night-builds/2026-12-12.1/round-1212b.md,
question 3).

**Why.** Waiting would let a lost or offline device block key changes for
good. The device that made a losing key always holds it, so the gap closes
when it returns. The author, 2026-12-12: "a" (go on, and let the holder
repair it).

**Cost.** Until the holder writes, whatever a contact sealed to the losing
key opens only on devices that hold it. One more key change when it does.

### D197. Space ops are strict too

**Choice.** A space op, control or state, is what its table says only if
every field its row gives is there with the row's type, as D171 says of
identity ops. An empty name or list is written empty; absent is not
empty. Only a boolean (true or left out, D168), a retired field, and a
field whose row says when it is absent may be absent: `start` 3, 4, 6, 8
in a space that succeeds none, `add_member` 3 for a non-agent, `set` 3 to
clear, a checkpoint's frontier. So a `succeed` without field 4 (D174) is an
op nobody defined, and its entry is invalid
([spaces.md](spec/spaces.md#control-operations)). Replaces the earlier
rule that listed what each op must have and read anything else absent as
empty or false.

**Why.** The node round asked whether D171 applies to space ops
(night-builds/2026-12-12.1/round-1212b.md, question 5). The fresh start
leaves no old entries to stay compatible with, and a lenient reading would
leave space ops the one place where a malformed op half-works. The author,
2026-12-12: "yes, space ops strict too."

**Cost.** Writers must write empty names and lists that they may have left
out before: a byte or two each. The node's readers of every space op
change.

### D198. Seven readings confirmed, and names in a space are strict

**Choice.** The node round's readings
(night-builds/2026-12-12.1/round-1212b.md, "Spec questions") stand:

1. An empty list is there; an absent one is missing (D171).
2. `set_recovery` field 6 may be absent only when field 5 is.
3. D173's refusal covers the person's own identity: while it is contested
   or frozen, its own devices' call signals and clipboard copies are
   refused too.
4. The holders a `succeed` waits for are members who accepted the space and
   the person's own devices, not members only offered it; "waits" is a
   refusal with the reason (D175).
5. A checkpoint's frontier is "given" when field 1 is present (D176).
6. Someone seen is found by any start of their id of at least 8 hex
   characters (D180).
7. `group-create` gives `shared` and `waiting` only where the creator has
   a host or answered (D182).

And one changed: **a name over 256 bytes in a space node makes its op not
written as its table says**, so its entry is invalid, rather than being
read as no name ([identity.md](spec/identity.md#display-names)). interface.md
gains the `ended.how` values `cannot_take` and `they_cannot_take` that D180
needed.

**Why.** The author, 2026-12-12: "yes to all seven, and strict names",
after the principle that malformed is invalid and never half-works. A
writer that keeps the bound never makes one.

**Cost.** An entry carrying an over-long name loses its other ops too.

### D199. Two interface outlets: a removed device met, and recovery words written

**Choice.**

1. **D178.** When a log from anyone else shows that the device a person
   met a contact through was removed, the contact's record in `contacts`
   gains `met_device_removed` (field 28), a change to `watch`, and the
   window says "Ana's identity says the device you met was removed. Meet
   Ana again to talk." Nothing more is undone: the relationship's genesis,
   by a removed key nobody kept, stops counting by the authors rule. The
   mark clears when the two reach each other again by a new invitation,
   whose fresh relationship the contact record then names
   ([contact.md](spec/contact.md#accepting),
   [interface.md](interface.md#numbers)).
2. **D179 #2.** Request 176 `recover-words-written` (no fields) says the
   person has written the new recovery words down. Until it is sent,
   `recover-finish` gives the words back; after it, and once the recovery
   is in effect, the device forgets them.

**Why.** The node round could not build either: the node had nowhere to
say the D178 sentence, and no request said the words were written down, so
it forgot them at `recover-finish` (night-builds/2026-12-12.1/round-1212b.md).
The author, 2026-12-12: "yes to both."

**Cost.** One contact field and one request. Reaching a marked contact
again needs a new invitation, met in person or by a trusted channel.

### D200. Each signature algorithm is a document named by its hash

**Choice.** An algorithm id is 32 bytes: the hash of a short document
that says exactly how Cardinal uses the algorithm (encodings, pure signing
under a context, hedging, what a verifier accepts, weak keys), kept in the
core repository beside the suite documents and published with the base at
the freeze. Until then its id is a draft name,
`BLAKE3("cardinal draft algorithm: " || short name)`. Two documents now:
[algorithms/root-1.md](algorithms/root-1.md) (SLH-DSA-SHAKE-128s and
Ed25519) and [algorithms/ml-dsa-44.md](algorithms/ml-dsa-44.md). `add_key`
field 7 is bytes(32), and fingerprints hash it
([crypto.md](spec/crypto.md#fingerprints)). Devices never fetch the
documents; software implements them and the hash names them.

**Why.** The author asked what is hashed: "if we are simply hashing a
string name then there is zero benefit … But where does the document that
we hash live?" A bare name can be reused for different rules; a hash of
the document cannot, so keys used under different rules are never taken
for each other, and no registry is needed, as the spec's rule for anything
new says ([evolution.md](spec/evolution.md#anything-new-is-named-by-hash)).
Before the freeze the draft name is only a name, as the suites' draft
names are. The author, 2026-12-12: "yes, a document per algorithm."

**Cost.** 32 bytes per `add_key`, beside a 1,312-byte key. A page per
algorithm, moved out of crypto.md.

### D201. A new device sends its key and proof in the pairing session

**Choice.** Pairing step 5 no longer carries the device key (field 2) or
the proof of possession (field 6). A device that has no identity yet sends
both first in the session of step 6, as `contact` op 4, `device`; the typer
checks the proof against the link key and power of step 5 and ends the
session, writing nothing, on a bad proof, a key of the wrong length or a
weak one. Two people meeting send no key: each fetches the other's log,
and the device claim names the device by fingerprint
([contact.md](spec/contact.md#pairing)).

**Why.** With the identity suite, step 5's first message would hold a
1,312-byte key and a 2,420-byte proof, over 3,700 bytes, past a datagram.
The session of step 6 is already authenticated by the code's key and both
link keys, and carries anything of any size reliably, so no fragmenting is
needed and D169's two-packet link key stands. The power still comes in
step 5, so the new device shows it before signing. The author, 2026-12-12:
"yes, move them into the session."

**Cost.** The typer learns the new device's key one step later; a bad
proof now ends a session rather than an attempt, and does not count
against the code, since the code was already right.

### D202. Suite 2 group calls carry call key statements as a signal

**Choice.** A section of calls.md, [Call keys](spec/calls.md#call-keys),
applying in a space whose suite signs a group call's frames with call keys,
as [space suite 2](suites/space-2.md#group-calls) does; not a new version
of calls.md. Everything in
[proposals/calls-2.md](proposals/calls-2.md#7-open-questions) section 7, as
recommended:

- A statement travels as signal kind 7, `key` (fields 1 space, 2 call, 6
  the statement), at most 2,700 bytes, on the call's links only. Each
  device sends its own and passes each it takes once to every other link;
  a new link gets every statement held whose window is open, before any
  frame. Flooding stays until calls are much larger
  ([D177](#d177-large-friend-spaces-come-by-succession-not-a-break)).
- A device holds a voice's newest key and the one before it, takes a newer
  statement of a voice at most once in 10 seconds, ignores old ones
  unread, and lets go a link that sends one that fails. A statement whose
  sender's listing is not held yet is kept, 16 a call, for 30 seconds.
- The voice stays `first8(BLAKE3(space key))`. A frame adds one byte after
  its number, the call key's sequence modulo 256, and is signed by the call
  key over `"cardinal space 2 call frame" || call id || voice || number ||
  key || payload`. A frame under a key not held is dropped, not held, and
  is no forgery.
- A key signs for 20 seconds, and its statement goes 2 seconds before its
  first frame; both are wire values beside the suite's 30-second window.
  The first sequence is the time in seconds since 1970. The clock counts
  through sleep and is never set.
- The statement's context stays `cardinal space 2 call key`
  ([fresh-start-notes.md](proposals/fresh-start-notes.md#open-questions),
  question 9). Pictures, viewports and camera words in such a space carry
  the key byte and sign under `cardinal space 2 call picture`, `viewport`
  and `camera` ([basics/video.md](basics/video.md#groups)).

**Replaces.** D192's "the version of calls.md that carries them", and the
word, in calls 1 and in D129's cost, that a suite whose signatures differ
needs a new version of calls.md.

**Why.** No device that speaks calls 1 without this section can be on such
a call: software that does not know suite 2 holds the space unjudged, and
suite 2 becomes normative only with the section. So nothing is misread,
and D129's "adding needs nothing" holds; ringing stays on service 7, and a
device that cannot take part still says the call uses a format it doesn't
read (D180 #3). Every device on a call checks presence from every voice,
so every device needs every statement: flooding is the simple way, and the
lead keeps frames from stalling at a key change. Keeping only the newest
two keys bounds an old, broken key handed to a late joiner to one whose
every link is the attacker's, which is accepted. The author, 2026-12-12:
"yes to all twelve."

**Cost.** About 137 bytes a second a voice on every link (computed): 1,370
a link for ten people, 6,850 for fifty. A new link gets up to two
statements a voice at once. A device that restarts, loses its schedule and
comes back within 10 seconds may be unheard for up to 20.

### D203. Five readings from the third node round

**Choice.** From night-builds/2026-12-12.1/round-1212c.md:

1. **Names in a space (amends D198).** A name over 256 bytes held in a
   node is set by an op numbered 32 or above, which then violates the
   profile: its entry is not accepted for state, as a whole, and still
   syncs. D198 said "its entry is invalid", which the layers cannot do:
   validity is judged before state, and only the profile knows which field
   holds a name ([identity.md](spec/identity.md#display-names)).
2. **A checkpoint's fields (D197).** Fields 2 and 3 are always there; only
   the frontier may be left out, being only ever the entry's parents.
   state.md had said each may be left out
   ([state.md](spec/state.md#checkpoints)).
3. **state.md's example** of a node made in the same entry writes
   `create` field 4 as `{}`, as D197 requires; vectors/state.json and
   vectors/mailbox.json are taken from the node (round-1212c).
4. **Envelope size (D189).** The owner checks that the plaintext is the
   size the rule gives, the smaller whenever it serves, not only one of the
   two; "the length of the signature records" is the sum of each record's
   encoding ([hosts.md](spec/hosts.md#envelopes)).
5. **Reaching again after a removed device (D199).** A side whose contact
   record names a relationship that no longer counts goes on as a side
   with no record: the session makes a fresh relationship, the record names
   it, and the mark clears ([contact.md](spec/contact.md#reaching-a-contact-again)).

Also read as the node built them: the device met is the signer of the
contact's first entry in the relationship, and the mark is set only when
that device was removed and its entry no longer counts; "in effect" for
the recovery words is when `recover-finish` made this device the person's;
`fetch` replies of 14 envelopes, within a 64 KiB reply.

**Why.** Each answers a question the node round could not settle from the
text; 1 corrects my own wording of D198, which the author approved as
"strict names" and which stays strict: the whole entry is refused for
state. Readings, not new choices.

**Cost.** None beyond the node's.

### D204. A removal keeps a device's space key listings

**Choice.** When software removes a lost or stolen device and picks
parents that leave out entries the person does not recognize, it keeps in
the removal's past every entry of the device's that only lists a space key
(`add_space_key`, alone in its entry), unless that entry's own past holds
an entry the person left out ([identity.md](spec/identity.md#the-rules), "The remover chooses what to keep").

**Why.** A device lists its own space key in an entry it signs. A space key
is in effect only where the entry listing it is valid, so a removal that
left the listing out would make every space entry the device ever signed
stand for no key, its honest past included. The listing has no power in
the identity log, so keeping it costs nothing. Round 1212d's node already
does this; the author approved it as "keep the listing entries".

**Cost.** None beyond the node's.

### D205. Three readings from the identity suite round

**Choice.** From night-builds/2026-12-12.1/round-1212d.md, as the node
built them:

1. **The ML-KEM key a device claim checks (D191)** is the one the
   handshake actually encapsulated to on each side: for the opener, the
   peer's key it was given and dialed; for the side that answered, the
   opener's link key as the opener's log lists it
   ([link.md](spec/link.md#identity-binding)).
2. **Pairing step 6 (D201).** The new device opens the `contact` stream;
   the typer treats the session as nothing until it arrives, waits a short
   while, and ends with nothing written. Over a carrier that can fail on
   its own, such as Bluetooth, the typer may look for the shower again and
   repeat the step; nothing is added until it succeeds. How long is the
   software's (the node: 20 s for the stream, 60 s to find the device
   again) ([contact.md](spec/contact.md#pairing)).
3. **A grant's key.** Its signature record names a device key of the host
   by fingerprint, so it is checked against the host's log; a device that
   does not hold that log yet holds the grant unchecked until it does
   ([hosts.md](spec/hosts.md#grants)).

**Why.** Each answers a question the node round could not settle from the
text. Readings, not new choices; the author approved all three.

**Cost.** None beyond the node's.

### D206. The interface shows, chooses and moves a space suite

**Choice.** In [interface.md](interface.md#space-suites): *group* and
*contact* records give `suite`, the number of the suite's document;
`group-create` and `invite` take an optional `suite`, and left out the
service chooses and says which in the reply; `group-move` (91) moves a
group the person owns to a stronger suite, and `contact-move` (51) moves a
relationship, sending the move's invitation as a message in the old one;
event 6 `space key refused` tells a window that a space key was refused, as
[identity.md](spec/identity.md#space-keys) says software must. A window
never sends a move without its person's word.

**Why.** Node round 1214a built space suite 2, suite moves (D190) and
relationship moves (D188), with no way for a window to see, choose or move
a suite. Which suite is the default stays the implementation's (no
defaults in the spec). The author, 2026-12-14: "yes, write the interface
rows."

**Cost.** Four new fields, two requests and an event.

### D207. A space entry is checked before it is stored

**Choice.** A device stores a space entry only once it has checked its
signature against the author's key as the author's identity log lists it.
One it cannot check yet is not stored: the device gets the author's log
and takes the entry when it is offered again, by sync with the author or
another member, mailbox entries included. One that fails is dropped. A
space of a suite the device lacks is checked when the software gains the
suite. Identity entries of a fetch are taken before its space entries
([spaces.md](spec/spaces.md#authors)). It replaces "Members MAY hold an
entry back until they have the author's log."

**Why.** Round 1214a (question 1): an entry's id does not cover its
signature, so a copy with a garbage signature, held because its key was
not listed yet, made the real copy a duplicate, and the entry never
counted. Keeping candidates would fix that but keep unchecked entries,
which invites flooding with fake messages. Every entry is an entry of a
space someone else holds, so reconciling brings it back: the author keeps
it, and members who have it offer it. The author, 2026-12-14: "yes, write
B. I think it keeps from opening further holes that allow fake message
flooding etc."

**Cost.** An entry that came before its key's listing waits until it is
offered again, by mailbox only as long as the two never sync directly.
Identity entries need nothing: an entry's signer is in its own causal
past, so it is checked once its parents are present.

### D208. A move invitation says it is a move

**Choice.** The invitation node of an invitation that moves a relationship
holds field 11, `{1: the contact's identity id, 2: the new relationship
space's id}`. Whichever of the person's devices answers the session sends
that space's genesis in step 4, never the genesis of the space the contact
record names ([profiles.md](spec/profiles.md#account),
[contact.md](spec/contact.md#moving-a-relationship)).

**Why.** Round 1214a (question 2): every device of the person answers an
invitation, and nothing in one said it was a move, so a device other than
the mover answered it as reaching again and the move was lost; the node
kept the move in memory, lost at a restart. The person's devices already
hold the account and the new space. The author, 2026-12-14: "yes, the
record carries the move."

**Cost.** One field.

### D209. Two moves at once: smaller id, or a message

**Choice.** Of two relationship moves made at once in the same suite, each
device takes the space with the smaller id, though its record already
names its own move. One whose suite replaces the record's is taken as any
move is. Any other crossing is not settled: the device tells its person
that both moved at once, and either may move again
([contact.md](spec/contact.md#moving-a-relationship)).

**Why.** Round 1214a (question 3): once a side took its own move, its
record named a space of the new suite, so the other's genesis of that suite
did not "replace" it and the smaller-id rule was never reached. Moves to
two suites neither of which replaces the other have no right answer. The
author, 2026-12-14: "The smaller id is fine. Anything else just fails with
a message. I suspect such collisions will be relatively rare."

**Cost.** Two people who cross with moves to unrelated suites move again
by hand.

### D210. Three readings of suite moves

**Choice.** From night-builds/2026-12-14.1/round-1214a.md, as the node
built them ([spaces.md](spec/spaces.md#moving-to-a-stronger-suite)):

1. **A move's cut** is the latest valid entries of the old space that
   neither hold a `succeed` nor descend from one.
2. **A move's members** are every member of the old space who has not
   left, each with their role.
3. **A successor known only by its genesis** in a trail does not lead to a
   move until the device holds that space (the model's `s_leads` is false
   for it).

**Why.** "It goes ahead from the space the device holds" and "changes
nothing else that need not change" did not say the cut or the members, and
M3 could not be judged for a space a device does not hold. Readings, not
new choices; the author approved all three on 2026-12-14.

**Cost.** None beyond the node's.

### D211. An algorithm a device lacks holds the log only when it could matter

**Choice.** A key of an algorithm the device lacks signs nothing to it.
The device holds the log unjudged only when such a key could change the
result: an entry adding one, or an admin's entry removing one, is valid; a
recovery in effect keeps one; a guardian decision whose signature record
names one is in effect, a decision being judged by the key its record
names; or a guardian's confirmation comes from a log so held. It never
counts such a key as named again, and judges an admin's removal of one as
if the key were a device key. It never names as a parent an entry whose
signature it cannot check, nor one descending from such an entry. Software
never writes a `remove_key` of a key not in effect, and software that gains
the algorithm checks what it kept, drops what fails, and judges the log
again from its genesis ([identity.md](spec/identity.md#operations)).
Modeled first: `unjudged` in model/rules.md, scenarios `UA_*`, fuzz
properties L and T ([proposals/unknown-algorithm-model.md](proposals/unknown-algorithm-model.md)).

**Replaces.** D183's "a device that does not know a key's algorithm holds
the log unjudged".

**Why.** Round 1212d (question 2): algorithm ids are hashes, so under D183
anyone holding any key ever named in a log, a removed one included, could
hold it on every device for good by naming an algorithm no software has.
The model (97/97 scenarios, fuzz 0 failures; D183 as it stood failed 144
fuzz cases) found the narrower rule needed the recovery, guardian and
proof cases. The author, 2026-12-14: "yes, model first"; "yes, hold in
both cases"; "yes to all three"; "yes, transitive."; "yes, accept it with
the re-check".

**Cost.** Five hold conditions instead of one, and two readings of a
key's power for keys of algorithms the device lacks. A residual: on a
device that lacks it, a forged signature with a stolen key's proof can make
that stolen key count for nothing, until the device gets the algorithm. A
device lacking an algorithm builds beside, not on, work that sits on
entries it cannot check. The node vendors model/ byte for byte:
`confirm_facts` now returns a pair, and the identity program has three new
inputs.

### D212. After a loss the person reviews each space

**Choice.** What a recovery keeps of a person's work in spaces (owed by
[D119](#d119-guardians-are-in-base-1-what-a-recovery-keeps-is-owed)), and
what a lost device's removal keeps, is decided by a review, one space at a
time, on one screen, never by a time
([spaces.md](spec/spaces.md#after-a-loss-the-person-reviews-each-space)):

1. Each space shows the person's latest entries from the removed keys, with
   **Keep all**; "not me from here" leaves out an entry and what descends
   from it, as many times as needed; nothing is written until the person
   says so. It replaces the time cut (`lost_at`, `keep-work`'s `up_to`),
   which read the lost device's own clock.
2. The review's `keep` is marked reviewed (field 3). Until then, software
   shows the removed key's entries marked as not yet confirmed, never
   hidden; after, what the review left out is shown as not theirs
   (*message* `unconfirmed`, `not_theirs`).
3. After a recovery by guardians, the new device keeps at once the genesis
   of every space its returned account lists whose genesis an old device of
   the person wrote, relationships and groups alike, so conversations and
   groups carry on in the same space.
4. Successions stay as they were: an unkept one falls, a kept one is listed
   to undo (D84).

**Replaces.** The lost device's "up to the point they choose", and the
recovered person's work "kept as a lost device's is" by a time.

**Why.** The author chose the middle way of three on 2026-12-14 (only the
account back; everything back whole; the person picks): "Let's try for C.
if it spirals then b." A thief has the guardians' delay, days, to write as
the person; keeping everything would keep that, and keeping nothing would
end every conversation and every group the person started. Then: "yes,
replace the time cut with the review"; "yes, show them marked"; "yes, keep
the genesis at once"; "yes, keep the genesis of groups too." Keeping the
genesis was approved before, on 2026-12-01 (D96, not recorded then).

**Cost.** One screen after a loss, which the house fire passes with one
tap per space. A space the device cannot get yet waits for its review.
Contacts see the person's old messages marked until the review reaches
them. With the identity-log rules already in the model, this closes what
D119 left owed; the freeze list's E7 can now be read against it.

### D213. An entry waiting for its author's log may be kept in memory

**Choice.** A space entry the device cannot check yet, because the log it
holds does not list the entry's key, is still not stored
([D207](#d207-a-space-entry-is-checked-before-it-is-stored)). The device
MAY keep it in memory, unchecked, never counted and never served, up to a
bounded amount for each space, and check and take it when the author's log
comes ([spaces.md](spec/spaces.md#authors)). The bound is the software's.

**Why.** Node round 1214b found paths that never offer an entry again: the
spaces guardians give back in a recovery, and the first entries that come
with an offered group. Under D207 alone those entries were lost for good.
The author, 2026-12-14: "yes, keep them in memory as a MAY". Making every
sender send logs before entries covers the paths known, not the ones not
yet found.

**Cost.** Memory up to the bound for each space; a flood of entries no log
lists costs that and nothing more, since none is stored, counted or served
before it is checked. What is held is lost at a restart, and comes again
only by the paths that offer it.

### D214. A key is listed whether its listing is valid or not

**Choice.** For D207's check, a key is listed when any entry of the
author's log the device holds lists it, valid or not. An entry signed
under a listing that is not valid (a lost device's listing a removal left
out, or one a recovery left out) is checked against that key, stored, and
stands for no key until a keep takes it
([spaces.md](spec/spaces.md#authors)).

**Why.** Node round 1214b met the question. Read the other way, every
entry a lost device wrote after its listing fell would never be stored,
what others built on it would wait for good, and the review after a loss
([D212](#d212-after-a-loss-the-person-reviews-each-space)) would have
nothing to show. It is what D204 already assumes. A forger gains nothing:
the signature must verify against a key the author's own log named, and
the entry counts only through a keep. The author, 2026-12-14: "yes, listed
valid or not".

**Cost.** A device stores entries that may never count; they are bounded
by what the removed key signed.

### D215. An unjudged author's entries wait for the log to be judged

**Choice.** An author whose identity log the device holds unjudged (a base
it does not know, two bases at once, or a key of an algorithm it lacks that
could change the result, [D211](#d211-an-algorithm-a-device-lacks-holds-the-log-only-when-it-could-matter))
lists no key the device can check against. Their space entries are not
stored until the log is judged; D213 lets them wait in memory, and sync
brings them again ([spaces.md](spec/spaces.md#authors)). The model README,
which said such a device holds what those keys signed, now says the same.

**Why.** Node round 1214b met it. A log held unjudged is one the device
relies on nothing in and never judges in part; one whose root signature it
cannot check could have been made by anyone, so storing entries checked
against its keys would let anyone fill a device. The author, 2026-12-14:
"yes, not stored until judged."

**Cost.** A person whose log a device cannot judge is not heard by that
device in spaces until its software can judge the log; then any member
offers the entries again.

### D216. A sealed entry and a genesis are checked when they can be

**Choice.** A sealed entry the device cannot open yet is kept sealed and
checked when opened. A genesis is checked against its author's listed key
as any entry is, once the author's log is held; until then the space is
not opened. More generally, what a device cannot judge or open yet it MAY
hold until it can be used, and need not
([spaces.md](spec/spaces.md#authors)).

**Why.** Node round 1214b opened a genesis that came with an invitation or
an offer before any log was at hand, and never checked it; a forged
genesis could give a space a false starter and members. The author's log
nearly always comes first anyway (an invitation comes in a session with
its inviter, an offer from a member whose log is held). The author,
2026-12-14: "yes to both. In general anything that a device can't judge or
open can be held until it can be used but it isn't required. Holding data
you didn't create is never (loosely not the gospel) required in cardinal.
Granted there are things that wouldn't work well if you didn't cache data,
but implementers will have to choose. … for the most part we can never
demand or expect that our data will arrive in the first place. Counting on
it seems silly. We continue to host anything we expect someone else to
find."

**Cost.** A space whose genesis author's log has not come yet waits to
open. Software that holds nothing it did not write works, more slowly.

### D217. An invitation says its suite

**Choice.** The account's invitation node (kind 10) gets field 12,
`suite`, bytes(32): the space suite, by the hash of its document as a
genesis's protocol record names it (field 3,
[D136](#d136-a-space-names-its-suite-and-a-device-lists-its-space-keys)),
of the relationship space a session that uses the invitation makes. The
interface's suite numbers (1, 2) are local and never written in a space. Absent, the answering
software chooses, as for an `invite` request without one
([D206](#d206-the-interface-shows-chooses-and-moves-a-space-suite)). Whichever of the
person's devices answers reads it ([profiles.md](spec/profiles.md#account)).

**Why.** Node round 1214b kept an invitation's suite only in the memory of
the device that made it, so another of the person's devices, or the same
one after a restart, made the relationship in suite 1. Like D208's field
11, what an invitation promises is written where all the person's devices
read it. The author, 2026-12-14: "Hmm. bother. yes."

**Cost.** 35 bytes in the account node (a one-byte key, a two-byte
header, the 32-byte hash), and only in an invitation that names a suite.
The invitation code a person hands over is unchanged. First written with
the interface's suite number; the author asked "how is the suite a small
number?", and it is not, outside the interface: a suite is named by hash,
never by a number it gives itself.

### D218. A move invitation travels in a typed field

**Choice.** The relationship's message node (kind 2) gets field 4,
`invitation`: an invitation record. A move sends its invitation there,
never as a code in the text. Software uses one on its own only where its
inviter is the message's author and it is made for this person alone
([profiles.md](spec/profiles.md#relationship),
[contact.md](spec/contact.md#moving-a-relationship)).

**Why.** Node round 1214b sent the invitation as a message whose text was
its code, and the contact's software acted on text that read as one.
Someone pasting an invitation into a chat for another reason would then
move a relationship, and no one could tell which messages software acted
on. A typed field is plain, and a window can say "Ana moved your
conversation" in its place. The author, 2026-12-14: "yes, a typed
invitation field".

**Cost.** One field on the message node, no larger than the code in text.

### D219. Crossing moves are told by watch event 7

**Choice.** `watch` gets event 7, `moved at once`: 1 `identity` bytes, 2
`name` text. The service sends it when D209 takes neither of two crossing
moves; a window MUST tell its person that nothing changed and either may
move the relationship again ([interface.md](interface.md#numbers)). No
text from the service: the window words it.

**Why.** D209 says the person is told, and node round 1214b found no
outlet, so it only logged it. Events carry facts, as event 6 does, so one
service's wording does not fix every client's language. The author,
2026-12-14: "yes, event 7 with identity and name".

**Cost.** One event row.

### D220. A move names its suite; event 6 may come again

**Choice.** `group-move` and `contact-move` require `suite`, and are
refused without one. `watch` event 6, `space key refused`, is told once
for each listing while the service runs, and may be told again after a
restart ([interface.md](interface.md#space-suites)).

**Why.** Node round 1214b. A move is for naming where it goes, so there is
nothing for a service to choose; and remembering which warnings were told
across restarts would store a record for a warning. The author,
2026-12-14: "yes to both".

**Cost.** A window may show the same refused key twice across restarts.

### D221. What a relationship move writes again

**Choice.** In a relationship move each side writes again in the new space
its reach node, a host offer with its serving nodes, and a guardian
persona node; and, once the other's offer is there, a host accepted under
it where it had accepted their offer in the old space and neither ended
it. A read marker is not written again; what was read before the move is
read from the old space's markers
([contact.md](spec/contact.md#moving-a-relationship)).

**Why.** Node round 1214d. A read marker's field 1 names a message the
space holds, and the new space holds none at the move: written, the entry
did not count, and the persona node written with it was lost. A host
accepted is the other member's, under the host's offer, so it can only be
written once that offer is in the new space. The author, 2026-12-14: "yes,
replace the list".

**Cost.** None beyond the old space being kept, which it is, as history.

### D222. Another device cuts a moved conversation when it first sees the move

**Choice.** A device of the person's that did not take a relationship move
shows of the old conversation what it held when it first found the
contact record naming the new space, and nothing that arrives there
afterwards ([contact.md](spec/contact.md#moving-a-relationship)).

**Why.** Node round 1214d: only one device takes a move, and "what it held
when the move was taken" says nothing for the others. First seeing the
record is the first moment a device knows of the move; a cut written into
the record would be a new field carried for a SHOULD. The author,
2026-12-14: "yes, cut when the record is first seen".

**Cost.** A device away for a while may show old messages that came after
the move but before it learned of it.

### D223. A move writes again the held copy and an unanswered guardian request

**Choice.** Added to D221's list: in a relationship move, the person
writes again in the new space a held copy (node 14) while the policy in
effect names that guardian, and a guardian request (node 13) not yet
answered ([contact.md](spec/contact.md#moving-a-relationship)). A guardian
writes its held copy full (15) again as it would, when the copy fills.

**Why.** Node round 1214d left them in the old space. A guardian's software
reads held copies from the relationship the contact record names, so one
left behind could stop the guardian keeping the person's account current,
found out only at a recovery. A request already answered is carried by
the guardian persona node, which is written again. The author, 2026-12-14
(after asking for the question in plain words): "yes, rewrite both."

**Cost.** Two more nodes a move may write.

### D224. A read marker in the new space covers the old

**Choice.** In a moved relationship, a read marker in the new space covers
every message of the old space that software shows; nothing is written in
the old space after the move. Since the new space holds no message right
after a move, a read marker there may leave out field 1, meaning all of the
old space shown is read ([profiles.md](spec/profiles.md#relationship),
[contact.md](spec/contact.md#moving-a-relationship)).

**Why.** Node round 1214d: messages of the old space unread at the move
were never marked read. A marker written in the old space would be one
the other side is told not to show, in the space left for being weaker. A
relationship has no cut (it is never succeeded, D188): the old space is
not closed, only no longer named, and software shows of it only what it
held at the move (D222). The author, 2026-12-14, after asking how the old
space stays writable: "yes, a marker in the new space covers the old. Note
the gap it leaves and accept it. That there may be missed messages at the
move."

**Cost.** The gap, accepted: a message that reaches the old space after a
device's cut is not shown there, and the person may miss it.

### D225. A conversation says its parts

**Choice.** The `messages` reply gets field 7, `parts`: a list of
*conversation part* records, oldest first, one for each space the
conversation spans (one for a relationship that never moved). Each says
its `space`, its `suite`, the id of its `first` message, and, for an old
part, its `cut`: when this device took the move or first saw it
([D222](#d222-another-device-cuts-a-moved-conversation-when-it-first-sees-the-move)),
after which nothing arriving there is shown. A window shows where one
part ends and the next begins, and what changed
([interface.md](interface.md#numbers)). Computed by the service; nothing
is written in a space.

**Why.** Node round 1214d proposed a `moved` flag on each *message*. The
author asked what a person is actually to be told, and whether a record of
the spaces would say it better: a flag repeats one bit on every message,
says "old" without saying how weak, does not say where the cut is, and
fails at a second move. Parts say where the divider goes, each part's
suite, and the cut. The author, 2026-12-14: "yes, a list of parts in the
reply".

**Cost.** One reply field and one small record.

### D226. After a recovery the account is kept whole

**Choice.** After a recovery by guardians, the new device keeps the
returned account whole at once, outside the review, in a `keep` not
marked reviewed. After a lost device's removal the account is reviewed as
any space is, and so is every space with such work, whatever its profile
([spaces.md](spec/spaces.md#after-a-loss-the-person-reviews-each-space)).

**Why.** Node round 1214c: after a recovery the account was written by the
removed keys, so held for review it left the new device with no contacts,
no way to get the person's other spaces, and nothing to review. After a
lost device's removal the surviving devices already count the account.
The author, 2026-12-14: "yes, keep the account whole after recovery".

**Cost.** What a thief wrote in the account during the guardians' delay
(a contact added, an invitation, a setting) is kept. It is in plain view,
in the person's own contact list and settings, where they can undo it; it
is nothing said in their name to others, and the review still guards every
conversation and group.

### D227. "The genesis first" leaves out a successor's

**Choice.** After a recovery by guardians, the new device keeps at once
the genesis of each space its account lists that a removed key wrote,
except a successor's genesis, which is kept only with its `succeed`, as
the rules for a succession by a removed device say
([spaces.md](spec/spaces.md#after-a-loss-the-person-reviews-each-space)).

**Why.** Node round 1214c. Kept at once, a successor's genesis would half
take a succession a thief may have made (members dropped, a group taken
away) without the person being shown it, which those rules exist to
prevent. The author, 2026-12-14: "yes, exclude the successor's genesis".

**Cost.** A group the person's lost device succeeded waits, after a
recovery, for the person's word on the succession.

### D228. A recovered device asks its contacts for its spaces

**Choice.** After a recovery by guardians, the new device asks each
contact its account lists for every space the account lists that it does
not hold; a contact gives what it holds as a member
([hosts.md](spec/hosts.md#restore)).

**Why.** Node round 1214c: the person's hosts serve the new device nothing
until paired again, and the offers that would point it to a group sit in
relationships behind the old keys' entries the review has not reached, so
the device never asked for a group it knew it was in. The account names
the spaces; members hold them. The author, 2026-12-14: "yes, ask each
contact for listed spaces".

**Cost.** One request per contact and space not held, once, after a
recovery.

### D229. A reviewed keep is copied as reviewed, and a reviewed succession is listed to undo

**Choice.** After a recovery that no device survived, a `keep` the new
device writes again that was marked reviewed is written marked reviewed.
A succession whose old device's `keep` the person's review kept is listed
to undo, as one kept before the loss is (D84)
([spaces.md](spec/spaces.md#a-succession-by-a-device-that-is-later-removed)).

**Why.** Node round 1214c. A copy says what the original said; unmarked,
a finished review would read as not done, and its messages as unconfirmed
again. A confirmation kept through the review carries the same risk as
one kept before the loss (a thief holding two devices), so it gets the same
undo. The author, 2026-12-14: "yes to both".

**Cost.** None beyond one more kind of item on the undo list.

### D230. A set-aside message is shown in place

**Choice.** A message of a removed key, shown marked as not yet confirmed
or as not theirs (D212), is shown where it was written, in the order the
conversation's other messages are shown, never gathered at its end
([spaces.md](spec/spaces.md#authors)).

**Why.** Node round 1214c showed them after every message that counts.
Then a reply that counts answers nothing above it, and the message it
answers turns up at the end, days later. The mark already says the message
waits; every device orders the same entries alike. The author,
2026-12-14: "yes, show them in place, marked".

**Cost.** None in the spec; the reference service's paging changes.

### D231. A move message is not listed

**Choice.** A relationship message that carries a move's `invitation`
([D218](#d218-a-move-invitation-travels-in-a-typed-field)) and no text is
left out of the `messages` reply. The conversation's parts
([D225](#d225-a-conversation-says-its-parts)) show the move: where one
space ends, the next begins, and what changed
([interface.md](interface.md#numbers)).

**Why.** Such a message has nothing for the *message* record to show. A
`moved` flag on the record would say again what the parts already say,
and say less: not the suite, not the cut. The author, 2026-12-15: "yes,
leave it out; parts show the move".

**Cost.** None on the wire; one sentence on the `messages` row.

### D232. A recovered device does not ask a contact for another contact's relationship

**Choice.** After a recovery by guardians, when the new device asks each
contact for the spaces it does not hold
([D228](#d228-a-recovered-device-asks-its-contacts-for-its-spaces)), it
leaves out the person's relationships with other contacts
([hosts.md](spec/hosts.md#restore)). Groups are still asked of every
contact, since the account does not say who is in each.

**Why.** A contact is never a member of the person's relationship with
someone else, so could never give it; asking only tells each contact the
id of every other relationship the person has. Node round 1214e built it
so. The author, 2026-12-15: "yes, skip other contacts' relationships".

**Cost.** None.

### D233. A malformed or unknown invitation suite is not answered

**Choice.** A field 12 in an invitation node
([D217](#d217-an-invitation-says-its-suite)) that is not 32 bytes, or
names a suite this device's software does not make, makes an invitation
this device does not answer ([profiles.md](spec/profiles.md#account)).
Another of the person's devices whose software makes that suite may. An
`invite` that asks for suite 1 writes suite 1's hash; one that names no
suite writes no field 12.

**Why.** Malformed is invalid and fails loudly, never half-used: a device
that answered in a suite of its own choosing would break the promise the
invitation made. A device cannot make a space in a suite it does not
read. Node round 1214e built the first. The author, 2026-12-15: "yes,
refuse malformed and unknown suites".

**Cost.** None on the wire.

### D234. With read markers off, an old space's position stays in the account

*Replaced by [D237](#d237-the-journal-is-the-persons-read-position-a-read-marker-is-a-courtesy).*

**Choice.** In a moved relationship, with read markers off, the person's
own position for each old space is kept in their account, in field 6 of
that space's node, as for any space
([profiles.md](spec/profiles.md#account),
[contact.md](spec/contact.md#moving-a-relationship)).

**Why.** D224 speaks only of the marker written for the other member. With
markers off the position is the person's alone and lives in the account,
which is not the old space, so keeping it there writes nothing in the old
space. Node round 1214e built it so. The author, 2026-12-15: "yes, keep
it in the account."

**Cost.** None: an existing field.

### D235. What the devices notice moves to a journal

**Choice.** A new core profile, the *journal*: a space whose only member
is its owner, for what the person's own devices notice. People seen (with
their seen-as and seen-in nodes), and the person's own read position for
each space kept while read markers are off, move into it from the
account. The account names it; the person's devices and hosts hold it,
guardians never do; any of the person's devices may replace it with a
fresh journal holding the current state and drop the old one, with no
succession. As [proposals/journal.md](proposals/journal.md) sets out;
its questions were ruled the same day (D237, D238; the name, "yes, call
it the journal"; networks and placements stay in the account), and it is
in [profiles.md](spec/profiles.md#journal).

**Why.** The account holds what the person decided, which recovery needs,
and what their devices noticed, which it does not. The second grows all
day in a space that never forgets an old value: last seen is written up to
once a day for each person seen, with no cap on the people, and every
guardian carries the sealed account. A journal keeps the account lean for
recovery and spares the guardians. The author, 2026-12-15, after asking
whether anything already in the account belonged in a private space: "yes,
move them into a journal".

**Cost.** One profile, four journal kinds, one account kind; account kinds
12, 19, 20 and space-node field 6 retired. After a total loss with no host,
who was seen and how far the person read are lost; anyone still in a group
is seen again, and only first seen is lost.

### D236. The journal is Cardinal's own; an application keeps its private side in a space of its own

**Choice.** The journal
([D235](#d235-what-the-devices-notice-moves-to-a-journal)) holds only
what the person's own Cardinal software keeps. An application that needs
a private side of a shared space keeps it in a private space of its own
application. An application document gets a field type *space*, a space
id given to a program as its handle, allowed only in a document whose
spaces are never shared, built when the first application needs it
([proposals/journal.md](proposals/journal.md#applications-private-side)).

**Why.** The author asked what happens to a private calendar later shared
with someone else: they read its whole history (D111), so anything personal,
such as a reminder only one person's devices should ring for, can never
have been in it. That is the same shape as the journal, the person's
private side of something shared. One journal for every application would
make the service wall programs off inside one space, which it does
nowhere else: an approval is for a whole space. The author, 2026-12-15:
"yes".

**Cost.** None now; one field type when an application needs it.

### D237. The journal is the person's read position; a read marker is a courtesy

**Choice.** The person's own read position in every space is kept in the
journal ([D235](#d235-what-the-devices-notice-moves-to-a-journal)),
whether read markers are on or off; it is what the person's devices count
what is new from and withdraw notices by. A read marker in a shared space
is a courtesy to its other members: written, from the journal's position,
while markers are on, and never read back by the person's own devices as
their position. Turning markers on or off changes only whether the
courtesy is written. In a moved relationship the journal holds a
position for each of its spaces, which replaces
[D234](#d234-with-read-markers-off-an-old-spaces-position-stays-in-the-account);
the courtesy marker in the new space still covers the old as D224 says
([proposals/journal.md](proposals/journal.md#open-questions)).

**Why.** One place for the position whatever the setting: toggling what
others see moves nothing, and no device has to reconcile a marker with a
private copy. The author, 2026-12-15, against keeping the journal's copy
only while markers are off: "No, I think we use the journal as the
official state and the markers as a courtesy to the other members of the
space. That way we can toggle what we show without a bunch of back and
forth."

**Cost.** One journal write per conversation read, markers on or off.
After a total loss with no host, read positions are lost even where
markers were on.

### D238. A journal with no position may start from the person's own marker

**Choice.** A device whose journal holds no read position for a space MAY
start one from the person's own latest read marker there. The journal stays
the person's position
([D237](#d237-the-journal-is-the-persons-read-position-a-read-marker-is-a-courtesy));
a marker only seeds it, once, where there is nothing else
([proposals/journal.md](proposals/journal.md#open-questions)).

**Why.** After a total loss with no host the journal is gone, but the
person's markers come back with each conversation from its other members
([D228](#d228-a-recovered-device-asks-its-contacts-for-its-spaces)).
Without this, a recovered device would show every conversation unread from
its start while holding a marker that says how far the person read. As
D216 has it, what a device happens to hold may be used and is never
relied on. The author, 2026-12-15: "yes, seed it from the last marker".

**Cost.** None.

### D239. How long an uncheckable genesis is kept is software's choice

**Choice.** A device that holds a genesis it cannot check yet, its
author's log not having come
([D216](#d216-a-sealed-entry-and-a-genesis-are-checked-when-they-can-be)),
keeps it as long as its software chooses. One dropped is as if it never
came, and comes again with the next offer
([spaces.md](spec/spaces.md#authors)).

**Why.** Node round 1214e kept such a genesis on disk and retried it at
every log change, with no bound, and asked whether the spec says one. It
says none: no defaults in the spec, and D216 already makes holding
optional. Saying that a dropped genesis comes again makes plain that
dropping costs nothing. The author, 2026-12-15: "yes, software's choice;
dropped comes again".

**Cost.** None.

### D240. "In place" is after the last counted message it saw

**Choice.** A set-aside message
([D230](#d230-a-set-aside-message-is-shown-in-place)) is shown after the
last message that counts whose entry is in its past; several at one place
are shown in log order ([spaces.md](spec/spaces.md#authors)).

**Why.** A set-aside message has no place of its own among the messages
that count. Its past is the same on every device, and log order is too, so
every device shows it at the same place, and no clock, which a lost
device could set, decides it. Node round 1214e built it so. The author,
2026-12-15: "yes, after the last counted message it saw".

**Cost.** None.

### D241. Adding someone warns that they read the whole history

**Choice.** Before a person adds someone to a space that already has a
history, whether through their own window or an application's `share`,
their software MUST tell them that whoever is added reads everything the
space ever held, what was changed or deleted too
([spaces.md](spec/spaces.md#distribution)). Nothing else changes: the
picker offers no "only what is there now"; a person who wants that starts
the space fresh by succession, as [D111](#d111-history-is-always-shared-within-a-space)
says.

**Why.** The author asked what happens to a private calendar later shared
with someone else: they read every event it ever held, deleted and changed
ones too, and nothing told the author so. A second choice in every picker was
weighed and left out; the author, 2026-12-15: "yes, a is fine for now. b
might confuse and have people lose history they didn't intend to lose."

**Cost.** One sentence in every window that adds someone.

### D242. After a recovery, software lists every contact to reach again

**Choice.** After a recovery by guardians, software lists every contact of
the returned account that the new device has not reached yet, each with
the name of the person's device that recorded them, and offers beside each
an invitation, sent by any means, and a refusal. A contact leaves the list
once a session with one of their devices opens on the new device, or once
refused. The interface's *contact* gets `unreached` (30) and `added_by`
(31) ([hosts.md](spec/hosts.md#restore),
[interface.md](interface.md#numbers)).

**Why.** A contact's devices answer only keys they know, and the guardians
give the person's new log entries to nobody but the person's devices, so a
contact who shares no group with someone already back in touch never
hears from the new device (shown by tests on 2026-11-25). An invitation
reaches them again in the same conversation, but nothing told the person
whom to send one to; the list agreed on 2026-12-01 was lost when recovery
was simplified the next day. Every contact is listed: the account is kept
whole after a recovery
([D226](#d226-after-a-recovery-the-account-is-kept-whole)), and nothing
tells apart a contact a thief recorded during the guardians' delay, since
every old key is removed alike and entries carry the writer's clock. That
is safe because the person sends each invitation themselves, to someone
they know; one they do not recognise they refuse there. The author,
2026-12-15, after asking whether anything rolls back contacts a thief
added: "yes, list all with invite and remove".

**Cost.** Two interface fields. Contacts a thief recorded are not rolled
back; they are shown, with the device that recorded them, for the person
to refuse.

### D243. A window shows how many reviews wait

**Choice.** Until every space with work of a removed key is
[reviewed](spec/spaces.md#after-a-loss-the-person-reviews-each-space),
software MUST show how many wait, on every device of the person. The
interface's `status` gets `reviews_waiting` (41), whose change is a change
to `watch`; a window shows it until it is none, leading to `review`
([interface.md](interface.md#requests)).

**Why.** Node round 1214c found nothing told the person a review waits
but `recover finish`'s words and the `review` list. A device that survives
a lost device's removal has no recovery screen at all, and the set-aside
messages stay greyed and unconfirmed until the person acts. The author,
2026-12-15: "yes, show the count until done."

**Cost.** One interface field.

### D244. A person may ask a contact to reintroduce them

**Choice.** A person may ask a contact to introduce them to someone who is
already their contact, naming no group: an introduction node of theirs, in
their relationship with the introducer, without field 6
([profiles.md](spec/profiles.md#relationship)). The introducer's software
never makes it unasked. The introduced person's software, seeing a
contact already, says so, and their invitation reaches the asker again in
the same conversation ([contact.md](spec/contact.md#introductions)). After
a recovery by guardians the list of contacts to reach again offers it
beside each ([hosts.md](spec/hosts.md#restore),
[D242](#d242-after-a-recovery-software-lists-every-contact-to-reach-again)).

**Why.** After a recovery a contact's devices answer only keys they know,
and the person may have no way to send an invitation to a friend they
only ever talked to through Cardinal. A contact already reached who knows
both closes that gap with the introductions that exist; a request needed
a group the three share, which a pair of friends may not have. The
author, 2026-12-15: "yes, let them ask a friend to reconnect it is just
an introduction all over again."

**Cost.** One sentence on a request's field 6. The introducer learns
that the two know each other, which the asker chooses by asking.

### D245. A set-aside marker starts no position until kept

**Choice.** A read marker of the person's set aside after a loss starts
no read position ([D238](#d238-a-journal-with-no-position-may-start-from-the-persons-own-marker))
until the person keeps it in the
[review](spec/spaces.md#after-a-loss-the-person-reviews-each-space); until
then everything there counts as unread
([profiles.md](spec/profiles.md#read-positions)).

**Why.** After a recovery every marker of the person's was written by a
removed device, and could be a thief's. Node round 1215a built it so and
asked. The author, 2026-12-15: "Everything counts as unread until
review."

**Cost.** A recovered person sees their conversations unread until they
review them.

### D246. After a recovery, a new journal at once; the old one added when it comes

**Choice.** After a recovery by guardians the new device starts a new
journal at once and names it in the journal node; the old one's space
node stays. When a host gives the old journal back, the device that holds
it copies into the new one what the new one lacks from it, deletes the
old one's space node, and drops it ([profiles.md](spec/profiles.md#journal)).

**Why.** Node round 1215a built a device that waited for its hosts with no
limit, and asked how long. The author, 2026-12-15: "Can we just start a
new Journal right away and append any information we discover by
recovering the old journal? That way we never wait but also collect what
we can."

**Cost.** None beyond the copy a second journal already needs.

### D247. After a loss, software tells the person whom they guard

**Choice.** After a recovery by guardians, or the removal of a lost
device, software MUST tell the person whom they guard, from the guardian
personas in their account that are not burned, and that the lost device
held their guardian keys for each, so that they tell them. It sends
nothing itself; the person guarded renews the guardian by a change of
guardians, which asks for a fresh persona and burns the old one
([identity.md](spec/identity.md#what-recovery-cannot-do)).

**Why.** A persona's entropy is in the account, so a stolen device holds
the person's vote for everyone they guard, and the recovery's five words
do not stop a thief who makes the `recover` themselves. Nothing told the
people guarded. The author, 2026-12-01: "probably nothing more than a
notification to tell those people in person of the loss"; 2026-12-15:
"yes, a notice only."

**Cost.** One notice. The vote stays the thief's until the people guarded
renew.

### D248. Five journal readings

**Choice.** Five readings node round 1215a built, written into
[profiles.md](spec/profiles.md#journal):

1. Of two journals named at once, the one not kept loses its journal node
   and its space node in the account and is dropped; each device drops a
   journal whose space nodes are all deleted.
2. First seen is written once, except where a copy into the journal brings
   an earlier one from another journal of the person's.
3. Counting from the person's own marker
   ([D238](#d238-a-journal-with-no-position-may-start-from-the-persons-own-marker))
   writes nothing: it lasts until the device writes a position for that
   space.
4. A device holding an account that names no journal MAY make one, as the
   first device does.
5. A read position without field 2, everything read, is written only for
   a space a relationship moved from; read anywhere, it means everything
   read.

**Why.** Each was a gap the builder filled one way and asked about. The
author, 2026-12-15: "1-5 ok."

**Cost.** None: the node already does each.

### D249. Replacing the journal has a request number

**Choice.** `journal-replace` is request 229, marked †: the implementation's
own, numbered and not described here ([interface.md](interface.md#requests)).
It starts the [journal](spec/profiles.md#journal) again, and answers with the
new journal's space id.

**Why.** Node round 1215a built the replacement, reachable only by name, so
no command could reach it: the command line and windows speak only
numbered requests. The author, 2026-12-15: "yes, give it a number."

**Cost.** One row.

### D250. A marker in a later part counts for the earlier

**Choice.** Counting from the person's own marker
([D238](#d238-a-journal-with-no-position-may-start-from-the-persons-own-marker)),
in a relationship that moved, a marker in a later space of it counts for
the earlier ones, as [D224](#d224-a-read-marker-in-the-new-space-covers-the-old)
says a marker there covers them ([profiles.md](spec/profiles.md#read-positions)).

**Why.** After a move the person writes markers only in the new space, so
an old one has none of theirs to count from, and everything read before
the move would show unread. Node round 1215a built it so. The author,
2026-12-15: "yes, newer part covers older".

**Cost.** None.

### D251. A successor takes the read position

**Choice.** When a device follows a successor, the journal's read position
for the old space is written for the successor, where the journal holds
none for it ([profiles.md](spec/profiles.md#account)).

**Why.** The read position was a field of the space node, which a successor
takes over; [D237](#d237-the-journal-is-the-persons-read-position-a-read-marker-is-a-courtesy)
moved it to the journal, out of that rule, so a group succeeded after a
removal would show all of it unread. Node round 1215a built it so. The
author, 2026-12-15: "yes, carry the read position over".

**Cost.** None.

### D252. A lost device's unkept successions fall

**Choice.** A lost device's removal keeps none of its successions: each
that nothing kept yet falls, as after a recovery by guardians, and nobody
is asked. Software tells the person each succession of theirs that fell,
so that they do again what was theirs. Successions another of the
person's devices confirmed before, or kept with a retired device's work,
stand ([spaces.md](spec/spaces.md#a-succession-by-a-device-that-is-later-removed)).

**Replaces.** "Decided when a device is lost": the person was shown each
unkept succession before the removal and kept it or not, one by one.

**Why.** The node built it without asking: every
unkept succession fell. One rule for a lost device and a recovery is
simpler, and nobody is asked to judge a thief's work in a hurry, where
one wrong keep could give a group away. The author, 2026-12-15: "yes, let
them fall like after a recovery".

**Cost.** A change the person made on the lost device and never confirmed
elsewhere is undone; they are told, and make it again.

### D253. Reaching a recovered contact again brings back the old conversation

**Choice.** When two contacts reach each other again after one of them
was recovered by guardians, and their relationship no longer counts only
because that recovery removed the key that made its genesis, the session
carries that relationship, not a fresh one. The recovered side fetches it
from the other and lists it for review; neither writes in it until the
recovered person has reviewed it, and their `keep` of the genesis makes it
count again for both. Where they keep none of it, a fresh relationship is
made, as [D203](#d203-five-readings-from-the-third-node-round) says
([contact.md](spec/contact.md#reaching-a-contact-again)).

**Why.** Node round 1215b found the recovered person's old conversations
lost to both sides: the contact's device saw a genesis that no longer
counted and made a fresh relationship, though it held the whole history.
D242 promises the same conversation. The author, 2026-12-15: "I guess yes
to the suggestion. Just accepting the work it takes. Either way the
information is there so we aught to preserve it."

**Cost.** Node work: a contact's device sends a relationship whose
genesis does not count yet, and the recovered device fetches it and holds
it for review. Until the review the conversation waits.

### D254. The history note is shown on every add, as a calm note

**Choice.** The note of [D241](#d241-adding-someone-warns-that-they-read-the-whole-history)
is shown every time someone is added to a space, whatever the space
holds, and is part of the step that adds, in plain unalarming words, like
the list of what an app may use when it is installed: "Add Susan. She will
see this calendar's whole history, events current and deleted." It is
never a separate question to answer, and nothing in the interface tells
whether a space holds more than its creation
([spaces.md](spec/spaces.md#distribution)).

**Why.** Round 1215b asked whether to show it only when the space holds
something beyond its creation. The author, 2026-12-16: "I'd warn every
time but just use careful unalarming language. Kind of like installing an
android app ... not a seperate decision point, just a polite note in the
workflow."

**Cost.** None beyond D241's sentence; the proposed `history` field is not
added.

### D255. Reviews waiting counts only spaces held here

**Choice.** `reviews_waiting` ([D243](#d243-a-window-shows-how-many-reviews-wait))
counts only spaces this device holds that hold work of a removed key not
yet reviewed. A space the account names that has not arrived is not
counted; when it arrives and holds such work, it is
([interface.md](interface.md#requests)). `review` still lists spaces not
here yet.

**Why.** A device cannot tell whether a space it does not hold needs
review, and counting every one would keep the number up for spaces that
need nothing, or for good if one never comes back. Node round 1215b built
it so. The author, 2026-12-16: "yes, count only the held ones".

**Cost.** None.

### D256. group-connect takes via for a reintroduction

**Choice.** The interface's `group-connect` (81) gets `via` (4), a
contact asked to introduce this person again to `who`, a contact of
theirs already, in place of `group`; a request gives one of `group` and
`via`, never both, and the answer is `asked` as before
([interface.md](interface.md#numbers)).

**Why.** [D244](#d244-a-person-may-ask-a-contact-to-reintroduce-them)
lets a person ask a contact to reintroduce them, and node round 1215b
found no typed request that names whom to ask without a group. It is the
same act as asking a group's admin, so it takes the same request rather
than a new one. The author, 2026-12-16: "yes, add via".

**Cost.** One field; the node's service function is there.

### D257. An introduction says when it is of a contact

**Choice.** The interface's *introduction* gets `contact` (9), true where
the one introduced is this person's contact already, as when a contact
reintroduces someone recovered by guardians
([D244](#d244-a-person-may-ask-a-contact-to-reintroduce-them)). A window
then says "Carol says Ana wants to reach you again. This is your contact
Ana." `kind` stays `meet` or `introduced`
([interface.md](interface.md#numbers)).

**Why.** Node round 1215b found nothing in the record to tell a
reintroduction from a first one, and a name matched against the contact
list could match the wrong person; the node knows by identity. The author,
2026-12-16: "yes, add the contact flag".

**Cost.** One field.

### D258. The old journal's people seen are used at once, marked

**Choice.** When the old journal comes back after a recovery by guardians
([D246](#d246-after-a-recovery-a-new-journal-at-once-the-old-one-added-when-it-comes)),
its people seen, seen as and seen in (kinds 1 to 3) are used at once,
and software shows each as noted by the person's old devices, never
hidden, as [D212](#d212-after-a-loss-the-person-reviews-each-space) shows
a message not yet confirmed. Its read positions count for nothing until
kept ([D245](#d245-a-set-aside-marker-starts-no-position-until-kept)). The journal
is one line in the review; once the person has reviewed it, what was kept
is copied into the new journal, the marks go, and the old one is dropped
([profiles.md](spec/profiles.md#journal)).

**Why.** Node round 1215b found the old journal empty until reviewed,
since every entry in it is a removed key's. Read positions can be
reviewed; the people seen cannot. The author, 2026-12-16: "read positions
can be reviewed. Seen people lists cannot. Our memory isn't good enough
for that." A thief's planted record, such as their own identity seen as
someone the person knows, is shown marked where it would mislead. Dropping
the records was not chosen; nor was taking them unmarked. On preserving
what comes back ([D253](#d253-reaching-a-recovered-contact-again-brings-back-the-old-conversation)),
the author: "D253 is about information we have. If the information ceases
to be real information because of forgery then the loss happened at a
different step."

**Cost.** A mark on records of people seen until the journal is reviewed;
the old journal is held until then.

### D259. Only the device that recovers or removes tells

**Choice.** The notice of [D247](#d247-after-a-loss-software-tells-the-person-whom-they-guard)
is shown on the device that recovered by guardians or removed the lost
device, and on no other. A removal carries no mark saying the device was
lost ([identity.md](spec/identity.md#what-recovery-cannot-do)).

**Why.** Node round 1215b found that only the removing device knows a
removal was of a lost device. The person is at that device when they say
so, which is when the notice helps; a mark in the log would change a
signed format for a one-time notice and tell whoever reads the log that a
device was lost. The author, 2026-12-16: "yes, only the removing device
tells".

**Cost.** None; the node built it so.

### D260. A group says which of its successions did not stand

**Choice.** The interface's `groups` describes `did_not_stand` and
`did_not_stand_changes` in words: the successions this person made of the
group that did not stand, a lost device's that fell among them, each with
what it did (`taken_out`, `roles`), `by`, and the `device` that made it.
That is where software tells the person of each succession that fell
([D252](#d252-a-lost-devices-unkept-successions-fall)): "Your lost phone
removed Cy from Garden club. That was undone."
([interface.md](interface.md#requests)).

**Why.** Node round 1215b told the person there, in fields the interface
listed but never described. The author, 2026-12-16: "yes, describe them
that way".

**Cost.** None; the node fills them.

### D261. added_by only while unreached

**Choice.** A contact's `added_by` ([D242](#d242-after-a-recovery-software-lists-every-contact-to-reach-again))
is given only while `unreached` is true, never in everyday use
([interface.md](interface.md#requests)).

**Why.** Node round 1215b gave it only with `unreached` and asked whether
it is wanted always. Outside a recovery, conversations and `met` tell who
someone is; which device recorded them helps only when those are missing.
The author, 2026-12-16: "yes, only with unreached".

**Cost.** None; the node built it so.

### D262. The recovery fingerprint hashes the whole root key

**Choice.** identity.md's recovery fingerprint says that field 1 enters
the hash as the new root key's 64 bytes, never its fingerprint, and field
3 as the link key's encoding
([identity.md](spec/identity.md#how-guardians-act)). Nothing changes in
meaning; vectors/guardians.json pins the words.

**Why.** The node hashed the root's 32-byte fingerprint, a leftover from
shorter roots, and its words were wrong until vector round 1215v fixed it.
Spelling out the lengths keeps a second implementation from the same
slip. The author, 2026-12-16: "yes, spell out the lengths".

**Cost.** None.

### D263. Both sides record the identity being recovered

**Choice.** A contact's field 13, recovery of, is the identity being
recovered on both sides of a guardian's contact with a recovering
device's helper: field 9 of the invitation, or, where that is 32 zero
bytes, the identity the guardian named for it. The guardian's persona
records it from the start; the helper's side records it once the
persona's proposal names it ([profiles.md](spec/profiles.md#account)).

**Why.** Vector round 1215v found the two sides disagreeing: the persona's
side wrote the identity the guardian named, the helper's side kept the
zeros even after the proposal named it. The author, 2026-12-16: "yes,
both sides record the real identity".

**Cost.** A small node fix on the helper's side.

### D264. Only folders, files and links have names

**Choice.** Of the kinds this specification's profiles define, only a
folder, a file and a link have a name (`create` and `move` field 3), in
whichever profile has them. Every other one has the empty name, and a
`create` or `move` that gives it another violates the profile, so its entry
is not accepted for state. What a name means for an application's kind is
the application's document's to say, as it says what each field means
([state.md](spec/state.md#nodes)).

**Why.** Vector round 1215v found the spec silent on the names of account
and relationship nodes, and the node writing labels of its own (`guardian
persona`, `recovery`, a short hex id) that the vectors then pinned. No
core kind outside a folder reads its name: a device's name, a setting's,
a conversation's title are fields. One way to write it keeps
implementations byte-identical and keeps a field nobody reads from
becoming a place to leave notes, which in a relationship the other person
reads. An application may want the name for a tree people rename and
rearrange, where a `move` changes parent and name together. The author,
2026-12-16: "yes, empty names for core kinds".

**Cost.** The node writes the empty name and rejects any other; the
account and relationship vectors are made again.

### D265. A persona's entropy makes its recovery key too

**Choice.** A persona's root and its recovery key pair are both made from
its 32 bytes of entropy, as a recovery phrase's are: the root from
`derive("root key", entropy)`, the recovery key pair from the recovery
seed `derive("recovery key", entropy)` ([identity.md](spec/identity.md#personas)).

**Why.** Every root's `add_key` carries a recovery public key, and the
spec named only the root as made from a persona's entropy. The node and
vectors/guardians.json derive the recovery key as a phrase does, and a key
from fresh randomness could not be brought back from the account. Vector
round 1215w asked. The author, 2026-12-16: "yes, spell out the recovery
key".

**Cost.** None; the node and the vectors do so.

### D266. A persona's devices are admins

**Choice.** Each of the person's devices that acts as a persona adds its
key to the persona's log at admin power, as an identity's first device is
added ([identity.md](spec/identity.md#personas)).

**Why.** Every device of the person holds the persona's entropy and can
sign as its root, so device power would protect nothing; it would only
send routine key work, a fresh encryption key or a wrap, through the
root. The node and vectors/guardians.json make them admins. Vector rounds
1215v and 1215w asked. The author, 2026-12-16: "yes, admin power".

**Cost.** None.

### D267. A document node has the empty name

**Choice.** An application space's document node (kind 0) has the empty
name, as D264 gives every core kind but a folder, a file and a link; one
with another name violates the profile. The person's name for the space
stays where it is, in their account's space node
([profiles.md](spec/profiles.md#document-nodes)). Kinds a table lists as
retired or not used are not checked, since nothing writes them
([state.md](spec/state.md#nodes)).

**Why.** Node round 1216b found the document node outside D264's words,
since its space's profile is an application's, and the node writing the
document's title there, a copy of what the document already says. The
author, 2026-12-16: "only have one reference for who the space is for."

**Cost.** The node writes the empty name there and checks it.

### D268. A removed device pairs again and keeps its spaces

**Choice.** A device whose key the person's log has removed, as a recovery
by guardians removes every old device's, MAY pair again as a new device
does: it drops its removed keys, makes new ones, and keeps the spaces it
holds, serving them to the person's devices once added. Keeping them
trusts nothing: what its removed key wrote counts only where witnessed or
kept in the person's review. The admin device carries the old device
node's name and host settings to one for the new key
([contact.md](spec/contact.md#pairing), [hosts.md](spec/hosts.md#restore)).

**Why.** Node round 1216a found that "each comes back by pairing, as a new
device does" left a device that still holds the person's spaces no way
back but being wiped, which loses what it holds, the old journal among it,
which no contact holds ([D246](#d246-after-a-recovery-a-new-journal-at-once-the-old-one-added-when-it-comes)).
Pairing still needs the person's hands on an admin device, so a thief's
device does not come back this way. The author, 2026-12-16: "yes, pair
again and keep its spaces".

**Cost.** Node work: a device that finds its key removed offers to pair
again and keeps its data directory's spaces; the admin side carries the
device node across.

### D269. A recovered relationship counts again at once

**Choice.** When a contact carries back a relationship that no longer
counts because the other recovered
([D253](#d253-reaching-a-recovered-contact-again-brings-back-the-old-conversation)),
the recovered side keeps its genesis at once, as it keeps every space's
its account lists ([D212](#d212-after-a-loss-the-person-reviews-each-space),
item 3), and it counts again for both. Both write in it at once; the old
messages are reviewed and shown marked until then, as everywhere. D253's
"neither writes in it until reviewed" and its fresh relationship where
none is kept are withdrawn ([contact.md](spec/contact.md#reaching-a-contact-again)).

**Why.** Node round 1216a found D253 against "the genesis first", which
keeps such a genesis at once, so that "keeps none of it" could not happen;
it had exempted only relationships carried back in a session, so the same
conversation was treated by how it arrived. One rule, the one chosen so
conversations carry on. The author, 2026-12-16: "yes, one rule: keep the
genesis at once".

**Cost.** The node drops its exemption.

### D270. A device pairing again names its removed key

**Choice.** A device that pairs again after its key was removed
([D268](#d268-a-removed-device-pairs-again-and-keeps-its-spaces)) sends
the fingerprint of its removed key in field 6 of pairing step 5, until now
not used. The admin device carries across the device node of that key, if
its log has removed that key and the account has a node for it; otherwise
it adds the device as new. A field 6 that is not 32 bytes ends the attempt
([contact.md](spec/contact.md#pairing)).

**Why.** Node round 1216c found the spec did not say how the admin device
knows which node a device paired again replaces, and built a match by
name: two old devices of one name, or a name changed since, would leave
the old node listed and the device new, and another implementation could
not know to match by name. The fingerprint is exact and fits the
datagram; it is safe to take on the device's word, since only the typed
code lets a device in and the node carries only what the person's own
devices said of it. The author, 2026-12-16: "yes, send the old key id".

**Cost.** One field in the pairing message; the node replaces its match by
name.

**Readings** (node round 1216d, written in as built): a field 6 from the
typer ends the attempt, and the shower counts it as failed; a typer not
adding a device ignores field 6; a carried node keeps its name over the
one the device suggests; of several nodes of the removed key the first is
carried and all are deleted; the device pairing again writes no node of
its own.

### D271. Readings from node round 1216e

**Choice.** Written in as the node built them, each following a rule
already in the spec:

- A later sealed entry of a space held unjudged that fails its checks is
  not held or served; one whose epoch key no wrap has given yet waits. The
  key is a wrap's, never one an op of that base hands on
  ([evolution.md](spec/evolution.md#a-base-a-device-does-not-know)).
- When the person says a device no longer starts before anyone signs in,
  it moves its secrets under a platform key then, where one answers
  ([crypto.md](spec/crypto.md#secrets-at-rest)).
- A guardian confirmation whose guardian's log the device cannot judge,
  for a base as for an algorithm it lacks, holds the guarded log unjudged;
  it is neither counted nor dropped, since a device never judges a log in
  part ([identity.md](spec/identity.md#guardian-decisions),
  model/rules.md `confirm_held`).
- "Have confirmed", in the dead rule, counts the confirmations the
  guardian's software holds.
- While the person's identity is contested or frozen, their own software
  does not write a change back to no guardians, as guardian software does
  not confirm one. `guardians-set` with no `who` writes that change.
- `group-members` lists the person first, then by the name shown, then by
  identity; whoever was taken out last.

**Why.** Node round 1216e found the spec silent on each, and built the
plainest reading. The third was chosen over not counting the confirmation,
which would let devices that know the base reach another verdict.

**Cost.** None beyond the node's round.

### D272. Readings from node round 1216f

**Choice.** Written in as the node built them, each following a rule
already in the spec ([identity.md](spec/identity.md#personas)):

- In the chain rule, the guardian's own log is its persona's, and the
  account synced before confirming is the persona's and the person's,
  which holds their settings as a guardian.
- When the person's log removes one of their devices, it stops acting as
  their personas, and their other devices remove its key from each
  persona's log, signed by the persona's root. The entropy stays on a lost
  device; telling the people one guards to renew one
  ([D247](#d247-after-a-loss-software-tells-the-person-whom-they-guard))
  is the answer to that.
- A burned persona: each device that acts as it stops, and drops what it
  held for others through it.

**Why.** Node round 1216f built every device of a guardian acting as the
persona (D266) and found the spec silent on these.

**Cost.** None beyond the node's round. How a persona's devices find each
other is asked separately.

### D273. The interface lists what windows need of the node's own

**Choice.** [interface.md](interface.md) lists what the node built and a
window needs: request 18 `pair-again`
([D268](#d268-a-removed-device-pairs-again-and-keeps-its-spaces)),
described, no longer the node's own and no longer 230; *contact* 32 and
*past name* 5 `old_devices`, the mark of someone or a name known only
from the old devices' journal, not yet reviewed
([D258](#d258-the-old-journals-people-seen-are-used-at-once-marked));
fields 8 `lost_held` and 9 `lost_held_words` on `guarding` and the four
requests that answer as it does
([D247](#d247-after-a-loss-software-tells-the-person-whom-they-guard));
*guarded* 16 `persona_devices`, how many of the person's devices act as
the persona; and `group-rejoin`'s fields 5 to 7, which its words already
gave it by answering as `group-create` does. A service on this base says
`api` 5 and nothing less, so its clients keep no reading of 2 to 4.

**Why.** Node rounds 1216a to 1216f and the GTK port found windows needing
these and the interface not listing them. `pair-again` had been numbered
in the applications' range; it had shipped in no release.

**Cost.** The node renumbers 230 to 18.

### D274. A persona's devices meet over the person's own sessions

**Choice.** The person's own devices carry a persona's log, its account
and the spaces its purpose makes between them, each under its own label,
over the sessions they already have with each other
([identity.md](spec/identity.md#personas)). There is no setting saying
where each device's persona listens, and no session between persona
devices as such.

**Why.** Node round 1216f had each device write an account setting with
the port its persona listened on, for the others to dial. That added a
setting and a listener to the spec, and left a device that had never
reached another persona device without the persona's account, unable to
make or take a recovery invitation. The person's devices already sync with
each other and already hold the persona's keys, so carrying the persona's
things the same way needs nothing new and reaches every device. The
author, 2026-12-17: "yes" to carrying the account as the log is carried.

**Cost.** The node drops its `persona device` setting and the dialing.

### D275. Plain words are a preference, not a ban

**Choice.** experience.md's list of words a person never sees becomes words
a person need not know: where something can be said without the word's
technical sense, say it that way; where the plain way would say less or
say it wrong, use the word. Nothing tests for the words. D199's and D178's
sentence becomes "Ana's devices say the one you met was removed", and the
node's own sentences for an untrusted or contested person are said
plainly, for one "Two people hold your recovery words and each replaced
them; your guardians are to decide which is you".

**Why.** The GTK port found the window's check failing on clients.md's own
words and D199's sentence using "identity". The author, 2026-12-17: "Not
saying technical terms isn't a hard fast rule. We are just trying to avoid
talking past ordinary people, Not play a game of taboo. ... Hopefully
people DO learn some of it by osmosis."

**Cost.** The node rewords its sentences; the window drops its word check
or makes it a note.

### D276. Which untrusted, and a count of locked-out notices

**Choice.** *conversation* gains 15 `contested` and 16 `frozen`, and
*member* 19 `contested` and 20 `frozen`, as `contacts` says them; `status`
gains 42 `locked_out_notices`, how many members' notices `locked-out`
would list, whose change is a change to `watch`
([interface.md](interface.md)).

**Why.** The GTK port found a member list could not tell a contested
person from a frozen one, and a window had to poll `locked-out` to learn
of a notice. The author, 2026-12-17: "yes".

**Cost.** Three fields in the node.

### D277. The words given are one way to say it

**Choice.** The words clients.md gives are one way to say each thing, in
English: an option, not the standard. A window in any language says the
same things in its own words, as plainly. The words a window chose where
clients.md gave none are added to its table as such an option.

**Why.** The author, 2026-12-17: "You may write them as an option. I'd
prefer not to preference english. (I do prefer english, but want Klingons
to run with it as well)".

**Cost.** None.

### D278. Readings from node round 1217a

**Choice.** Written in as the node built them:

- The person's devices hold a persona's spaces as sets they cannot open,
  among their own, and give each to the persona's service where the
  persona's keys open it ([identity.md](spec/identity.md#personas)).
- The recovery proposal is written by the device of the persona's that met
  the helper, once; one that goes off first writes it when it is back
  ([profiles.md](spec/profiles.md#relationship)).
- `group-rejoin` answers `shared` and `waiting` for the person's hosts as
  the group stands, since rejoining asks nothing ([interface.md](interface.md)).
- A device that cannot tell which sets it holds were a burned persona's
  keeps them until the person removes the device.

**Why.** Node round 1217a, building D273 and D274, found the spec silent
on these.

**Cost.** None beyond the node's round.

### D279. A removed device's persona key stays

**Choice.** When the person's log removes one of their devices, it stops
acting as their personas, and nothing more: the person's other devices do
not remove its key from the persona's log. D272's removal is withdrawn, and
with it any record of which persona key is which device's
([identity.md](spec/identity.md#personas)).

**Why.** Node round 1217a found that removing the key needs a record,
in the persona's account, of which key each device acts with. The removal
protects nothing: a lost device holds the persona's entropy, and so its
root, and whoever has it can make keys again. What does protect the people
one guards is being told whom one guards, to ask them to renew one
([D247](#d247-after-a-loss-software-tells-the-person-whom-they-guard)).
The author, 2026-12-17: "yes, drop the removal".

**Cost.** The node drops its `person device` setting and the removal.

### D280. A yes to sharing stands after a rejoin, and the question says what sharing is for

**Choice.** A person who leaves a space and comes back keeps the answer
they gave about naming their host there: a yes stands, software names the
host again on rejoining and says so ("Your always-on device is still
shared with Orchard"), and the person may change it as ever. Wherever
software asks whether to name a host in a space, it says what sharing is
for, that the people there reach the person through it when the person's
other devices are off, and who will see the address. It never presents a
no as the safer choice, nor claims what a no will cost, which depends on
who else is in the space
([hosts.md](spec/hosts.md#telling-others-where-to-reach-you), clients.md).

**Why.** The GTK port found a rejoin answering as if the person had said
no. Leaving is not a no, and the address is in the space's history for
whoever joins anyway. The author, 2026-12-17: "Yes. Though We should be
careful with wording. The risk isn't just exposure if you share, it is
unreachability is you don't". On the first wording, "they reach you only
while one of your devices is on": "isn't accurate. It depends on the space
and who is in it. If it has another contact or they happen to remember
your reach node from seeing it once. They can still reach you either
through the contact. But the risk is that if everyone thinks not sharing
is somehow just better then cardinal collapses."

**Cost.** The node keeps the yes across a rejoin; the windows' words for
the question say what sharing is for.

### D281. "Not me from here" is offered on every message awaiting review

**Choice.** Software offers "Not me from here" on every entry of the
removed keys that awaits the person's review, where the space shows them:
each such message in a conversation, marked as awaiting review. The
review screen shows the latest and leads there
([spaces.md](spec/spaces.md#after-a-loss-the-person-reviews-each-space)).

**Why.** The GTK port found the review showing only the newest entry of
each run of a lost device's: of three messages a thief wrote in a row, the
person saw one, and marking it kept the two before. The author,
2026-12-17: "mark in the conversation".

**Cost.** Windows offer it in conversations; the node already takes any
waiting entry.

### D282. Declining an offered space, naming it in a share, a lost mark, and the review requests described

**Choice.** Request 230 `app-decline` says no to an application's space
offered, which `app-offers` lists no longer. *app question* 8 `space_name`
is, for a share, the person's name for the space. *group change* 9 `lost`
says whether the device that made a change that did not stand was removed
as lost or by a recovery. And `remove-device`, `review`, `review-keep` and
`guarding`'s `lost_held` are described, no longer only numbered
([interface.md](interface.md)).

**Why.** The GTK port could only join an offered space, could not name the
space in the note on every add, inferred a lost device from its absence,
and had to read the node to use the review. The author, 2026-12-17: "yes
to all five".

**Cost.** One request and two fields in the node.

### D283. People are named by id wherever a window acts on them

**Choice.** *message* 16 and *last message* 5 `author`, the start of the
writer's identity, left out of the person's own; *member* `suggested` of
every member, contact or not; `guarding` 10 `asked_ids` (and the four
requests that answer as it does), and `guardians` 14 `asked_ids`, 15
`ready_ids` and 16 `ids`, each in the order of the names beside it. And
`group-rejoin` gives `same_name` as interface.md already says, as
`group-create` does ([interface.md](interface.md)).

**Why.** The GTK port's names piece found a window naming people by text
where two may share a name: it could not tell which of two members shown
by one name wrote a message, which is when the same-name warning matters
([D141](#d141-three-sources-of-a-name-and-what-the-same-name-warning-compares)),
and it accepted a guardianship by name. The author, 2026-12-17: "yes, add
the ids".

**Cost.** Six fields and one fix in the node.

### D284. Readings from node round 1217c

**Choice.** Written in as the node built them ([interface.md](interface.md),
[profiles.md](spec/profiles.md#group)):

- *introduction* 10 `contact_name` and 11 `contact_own`: of someone already
  a contact, what this person calls them, so D257's sentence names them.
- *introduction request* 11 `introduced`: this person has introduced them
  and the one named has not said no, so a window does not offer it again.
- `introduction-accept` of a request's id is the person's yes to it, and
  introduces the two as a group's introduction is made, whatever the group
  says of either. Only a contact can be introduced, since an introduction
  travels in the introducer's relationship with each; a request naming
  anyone else is answered only with a no.
- An introduction carrying the other's yes, of someone already a contact,
  is not listed.
- An application's space declined stays unlisted if offered again.
- A change's `lost` is read from what was kept.

**Why.** Node round 1217c, building D282 and the GTK port's introduction
findings, found the spec silent on these.

**Cost.** None beyond the node's round.

### D285. Readings from the GTK recovery steps

**Choice.** Written into [clients.md](clients.md#recovery-step-by-step) as
the GTK port built them: on a removed device the window offers to pair
again where the service says so, and on the person's word where it has not
heard, since a removed device may be told by nobody; after the sheet's
way, at step 5 the person's other devices are still theirs, and each lost
one is removed as lost and its work reviewed at 7; and the window's words
for the steps, as options (D277).

**Why.** The GTK port's recovery piece found step 5 written only for a
recovery by guardians, which removes every old key, where hosts.md's
restore removes none.

**Cost.** None. The service holding what the person set aside of steps 5
to 7, which the text already asks, and how long the guardians' delay has
left, which step 3 already shows, are owed to the node.

### D286. An introduction the other refused closes the request, untold

**Choice.** Where a person introduces the asker of a request to whom it
names, and that one says no, the request is answered on the person's side,
shown as such ("Ana said no"), and not offered again. The asker is not
told ([profiles.md](spec/profiles.md#group)).

**Why.** Node round 1217c found the request listed again after the other's
no, so a window would offer to introduce them again. Ana said no to
meeting the asker, not to having them told; the spec already holds that a
decline must not tell the asker what nobody chose to say. The author,
2026-12-17: "yes".

**Cost.** The node closes the request on the other's no.

### D287. A removed device is answered with its removal

**Choice.** A device whose session claim names a key removed from the
claimed identity's log, as the log it holds shows, sends the claimant the
log entry that removed it before closing the session, whether it is one of
that person's devices or a contact's
([link.md](spec/link.md#identity-binding)). A removed device that was off
when it was removed then learns it the next time it reaches anyone who
knows, and offers its person to pair again
([D268](#d268-a-removed-device-pairs-again-and-keeps-its-spaces)).

**Why.** The GTK port's recovery piece found a removed device that was off
never hearing of its removal: nobody answers it afterwards, so "Pair it
again?" came only on the person's word. The entry is signed and carries no
secret. The author, 2026-12-17: "yes".

**Cost.** One message before closing such a session.

### D288. Readings from node round 1217d

**Choice.** Written into [interface.md](interface.md) as the node built
D283: `author` is given in groups only; `suggested` of every member but
the person; `names` with `group` gives a member who is no contact the same
`self_given`; `group-rejoin`'s `same_name` is of the name the group gives
the person coming back, since a rejoin gives nobody a name; and
`inspect-identity` and `recover-start` take an identity whole, where every
other request that takes a person also takes its start.

**Why.** Node round 1217d found the spec silent on these.

**Cost.** None beyond the node's round.

### D289. Readings from the GTK suites and device pieces

**Choice.** Written into [clients.md](clients.md) as the GTK port built
them: where the service has `starts-at-boot`, the window lets the person
set it and says how the secrets are kept, and Storage names the journal;
the window's words for suites, moved conversations, the journal and
starting before sign-in, as options (D277); and two scenarios for moving a
conversation.

**Why.** The GTK port's pieces 7 and 8 found clients.md silent on these.

**Cost.** None.

### D290. The service says whether a move is possible

**Choice.** *contact* 33 and *group* 29 `move_to`: the suite a move would
go to, one this software implements whose list of replaced suites names
the space's suite, and for which every member's devices list a space key
([D187](#d187-every-device-lists-a-space-key-for-every-suite-it-implements));
of a group, only for its owner. Left out where there is none, and a window
offers a move only where it is given ([interface.md](interface.md#space-suites)).

**Why.** The GTK port decided for itself that suite 2 replaces suite 1 and
that only an owner moves a group, where clients.md's rule puts such a
decision in the service. The author, 2026-12-17, asking where the suite
comes from: "All the software needs to support it. At least the software
for that application. So I guess yes." Each member's devices listing a
space key for the suite is how a device knows their software supports it.

**Cost.** Two fields in the node.

### D291. Conditions in either field, lapsing with the window, and a space's kind in storage

**Choice.** `conditions` takes `plugged_in` or `metered` alone, the one
left out keeping the service's own reading, and what a window said lapses
when its connection to the service closes. *space usage* 9 `kind` gives
each space's kind, as `status`' *space* does ([interface.md](interface.md)).

**Why.** A Linux window knows a metered network but leaves power to the
service, and could say nothing without both; a closed window's word stood
for good; and Storage matched spaces by the first bytes of their ids. The
author, 2026-12-17: "yes and yes".

**Cost.** The node's `conditions` and one field.

### D292. An alert is the signed entries, pushed to the person's devices

**Choice.** When a recovery of a person becomes pending, or a change of
their policy is seen, each guardian's software alerts the person's devices
by sending them the log entries that show it (the `recover` and the
endorsements it holds, or the `set_recovery`) over the ordinary sync of an
identity log, to every device of the person's it can reach: directly,
through a host the person names, or through their mailbox. The person's
devices show it on each of them until it is in effect or withdrawn, and
offer to object ([identity.md](spec/identity.md#how-guardians-act)).

**Why.** The spec said guardian software "alerts the person's devices"
without saying what an alert is, and a person's devices learned of a
recovery only when ordinary sync brought the entry, which a thief's new
device can keep from them. The guardians hold the evidence; pushing it
needs no new message, cannot be forged, and tells them nothing new. The
author, 2026-12-17: "yes, push the signed entries".

**Cost.** Guardian software pushes a log it already holds; the person's
devices show what they then hold, with a field a window reads.

### D293. An owner hands a group on to a member who agrees

**Choice.** An owner may hand a group on to a member, in two steps: the
owner asks (`group-hand-on`, 92), and the member answers (`group-take-on`,
93), shown what it means. On a yes the member's device makes the
successor, which they own, and the owner's device writes the `succeed`
naming it; the other members are offered it as any space handed on
([spaces.md](spec/spaces.md#following), [interface.md](interface.md)).

**Why.** The node could hand a group on but no request reached it, so an
owner who stepped away left a group nobody could ever take anyone out of.
A successor's genesis must be written by its owner, so the member's device
makes it, and nobody becomes an owner without agreeing. The author,
2026-12-17: "yes, two-step offer and answer".

**Cost.** Two requests and a listing in the node; a window offers it in
About the group.

### D294. A fresh start leaves deleted things behind

**Choice.** A successor marked a fresh start (`start` field 9) has as its
initial state the old space's state at the cut without the nodes deleted
there, and members' devices check it so. Nothing deleted comes along or
can be restored there; the members who had the old space keep it as it
was. The owner starts a group fresh with request 94 `group-start-fresh`,
every member and role kept ([spaces.md](spec/spaces.md#the-successor),
[interface.md](interface.md)).

**Why.** The spec's "add someone without the past" started the successor
from the state at the cut, which keeps deleted nodes with their fields so
that they can be restored: someone added "without the past" could still
read what was deleted, which the note on every add warns of
([D254](#d254-the-history-note-is-shown-on-every-add-as-a-calm-note)). And no
request reached a fresh start at all. The author, 2026-12-17: "yes, leave
deleted things behind".

**Cost.** Followers compute the state at the cut less what was deleted for
a fresh start; one request.

### D295. Fields for two things the spec already shows

**Choice.** *group* 30 `not_added` and 31 `not_added_ids`: whom this person
added after the cut of the succession that moved the group, whom the
successor does not hold. `remove-device` 6 `carried`, each a *carried
work* (`group`, `name`, `messages`, `other`): what the removed device wrote
that a successor carried, offered for deletion ([interface.md](interface.md)).

**Why.** spaces.md already says an addition made after the cut is shown to
whoever made it, and that software removing a key shows what that device
wrote that a successor carried and offers to delete it; the node's gap
list found no field for either.

**Cost.** Three fields in the node.

### D296. Readings from node round 1217e

**Choice.** Written in as node round 1217e built, or is to build, them:

- A removed device is answered with the log as far as its removal: the
  entries the removal rests on, and for a recovery the guardians' acts it
  depends on, never what was written after it, and nothing else; it is let
  finish the handshake for that ([link.md](spec/link.md#identity-binding)).
- What the person sets aside of recovery steps 5 to 7, and the devices
  they no longer have or still have, are held in the account (moved to
  the journal by [D301](#d301-three-settings-move-to-the-journal)); `recover`
  gives them, with `confirm_from_ms` for step 3, and request 179
  `recover-steps` sets them ([clients.md](clients.md#recovery-step-by-step)).
- A guardian is listed to reach again too, since the new device meets
  only their persona ([hosts.md](spec/hosts.md#restore)).
- *introduction request* 12 `refused`; *pair again* 3 `back`.

**Why.** Node round 1217e found the spec silent on these. The first is
narrower than the round built (the whole log), after
[metadata minimisation](spec/link.md#identity-binding): a removed device,
which may be a thief's, learns nothing of what came after.

**Cost.** The node trims what it sends a removed device to the
removal's causal past.

### D297. Windows read and write a Basic's nodes in conversations

**Choice.** Requests 52 `basic-nodes`, 53 `basic-set` and 54 `basic-delete`
let the person's own windows, never a program, read and write nodes of a
kind named by hash in a relationship or a group: author-owned, checked as
any such node, and refused for a base kind or another profile's space
([interface.md](interface.md)). Two Basics are drafted on them:
[ways.md](basics/ways.md), the other places a person can be reached, told
to one contact at a time, and [links.md](basics/links.md), a message that
points into an application, shown as a card with Open.

**Why.** The author, 2026-12-17, asked for both as extensions in Basics,
"a common language for cooperating applications" as friction-free as a
walled garden, touching the base only "in the case we need some odd bit
of data that the node understands". Programs may not write into a
relationship and never learn of one another ([apps.md](spec/apps.md#the-limit)),
so only the person's window can publish a way to connect, and no request
reached such a node. One generic request keeps the service knowing no
Basic. On a link to get an application, the author: "long term that link
should be a way to get the publisher's identity log and a signed link to
a binary in a semi open space that your friend may have joined to get
updates allowing you to potentially pull from them"
([later.md](later.md#software-distribution)).

**Cost.** Three requests in the node.

### D298. Readings from node round 1217f

**Choice.** Written in as node round 1217f built, or is to build, them:

- A guardian's alert that reaches none of the person's devices directly
  goes as carried entry nodes (kind 17) in the relationship the guardian
  shares with the person, which reaches them through their hosts and
  mailbox; a host takes objects only from its owner's devices, and a
  mailbox carries only space entries, so this is the way through them. An
  alert is shown until the recovery is in effect, or another recovery or
  change of the same policy is: nothing in a log withdraws one
  ([identity.md](spec/identity.md#how-guardians-act)).
- Handing on asks by member node field 4, set by the owner, seen by the
  group; the author, 2026-12-17: "the group seeing the ask is fine ... In
  most cases I assume it would have been discussed in an appropriate venue
  before the request is sent." 92 takes `ask` (false withdraws); *group*
  32-34 say who is asked ([spaces.md](spec/spaces.md#following)).
- A fresh start leaves out every deleted node and everything beneath one.
- `basic-set` with `text` writes a message and the Basic's node under it
  in one entry, as [links.md](basics/links.md) needs; a `kind` is refused
  unless it is 32 bytes.

**Why.** Node round 1217f, building D292-D297, found the spec silent on
these.

**Cost.** The node carries alerts by relationship and writes a message and
a node in one entry.

### D299. The node's own requests that windows use are described

**Choice.** interface.md's Requests table describes the 32 requests of the
node's own that a window uses (guardians, guarding, recovery, the sheet,
`starts-at-boot`, `read-markers`, storage, router, network, Bluetooth,
`journal-replace`, `conflicts`), and they are no longer marked †. The 29
still marked † are the command line's, the space explorer's and tests'
([interface.md](interface.md)).

**Why.** A second implementer could not build a window from the spec alone
while these were only numbered. Written from node round 1217f's reading of
the node's handlers. The author, 2026-12-17: "yes, do 2 and 3 in that
round".

**Cost.** None to the node; a window built from the spec now meets these
as described.


### D300. Readings from node round 1217g

**Choice.** Written in as node round 1217g built them:

- A guardian carries an alert in the relationship where, after dialling,
  it is in touch with none of the person's devices. An identity entry
  never fits an envelope, so the mailbox carries a notice and the
  person's devices fetch the entries from the guardian's hosts: a guardian
  with no host reaches a person kept to hosts only when their devices
  meet ([identity.md](spec/identity.md#how-guardians-act)). The person's
  devices take every carried entry of their own identity from whichever
  contact carried it; each is signed and checked as the log checks any.
- `conditions`: each field said stands until the connection it was said
  on closes; one never said keeps the service's own reading.
- Declining a request whose introduction the other refused writes nothing
  the asker sees: the setting `introductions: dismissed <id>` (in the
  journal, [D301](#d301-three-settings-move-to-the-journal))
  keeps it from the person's other devices, as `guardians: never confirm
  <id>` does for guardians.
- The first `recover-steps` call writes the account's steps where a
  recovery here has not yet.
- A no to introducing unasked (account kind 2 field 7) is written again on
  rejoining, as D280 keeps a yes to sharing.
- `basic-set`'s refusals for `text`; *review* 6 `who`; a guardian change's
  `id` whole in `guarding` as in `guardians`; `accept`'s `for` in the
  Requests table as the Numbers table had it.

**Why.** Node round 1217g, building D298 and the window's finds, found the
spec silent on these.

**Cost.** Built; the hostless guardian's gap is accepted, as anything
carried through hosts is.

### D301. Three settings move to the journal

**Choice.** The journal gets kind 5, *setting* (1 name, 2 value), read as
the account's settings are. `introductions: dismissed <id>` (D300) and
`recovery steps` (D296), with its record, are written there, not in the
account, and named in [profiles.md](spec/profiles.md#journal-settings).
Any other name in a journal setting is a note of the writer's software,
which other software leaves alone; the node's `guardians: applied <id>`,
which spares the person's other devices redoing, harmlessly, the marking
and giving of the account after a change of guardians, is one.

**Why.** The freeze-list recount (question 19) found the node keeping
three settings in the account that no spec file named. None is something
the person decided that recovery needs ([D235](#d235-what-the-devices-notice-moves-to-a-journal)): a dismissed request
is like a read position, the steps are a checklist's place, and the third
is a note of work done. In the account each would grow a space every
guardian carries. The author, 2026-12-17, asked what belonged in the
journal instead, then: "yes, move all three into the journal".

**Cost.** One journal kind. The node writes and reads the three in the
journal. After a total loss with no host, a dismissed request may be
offered once more, and the old recovery's steps are gone, which a new
recovery writes anew.

### D302. Base 1 waits until the new line has been lived on

**Choice.** Base 1 is frozen only after the new line (cardinal2, the node
built since 2026-12-05) has been released beside the current one, as
planned (D183), and the household has used it. Until then the freeze
list's "ready" means built and tested, not run in the sense of
[proposals/applications.md](proposals/applications.md#answers) answer 13
([freeze-list.md](proposals/freeze-list.md#9-questions-for-the-author),
question 20).

**Why.** Every row ready by the recount of 2026-12-17 has run only in the
node's tests and the Linux window's drives. The author, 2026-12-17: "Yes,
live on it first".

**Cost.** The freeze waits for a release, on the author's word, and time
lived with it.

### D303. Every stored format has a test vector

**Choice.** Before base 1 freezes, every op and every node kind that
another implementation must write byte for byte has a test vector,
computed by the reference node as the others were: the identity ops
without one (`remove_key`, `wrap`, `set_protocol`, a root replacement),
the ops of a succession (`start` with fields 3, 4, 6, 8 and 9, `succeed`,
`keep`), the account's nodes, the journal's kinds, the relationship's
nodes, a group's member node, and reach node fields 2 and 3. Merge cases
the model and the existing state vectors already cover need none. This
widens [D127](#d127-test-vectors-are-part-of-the-base)
([freeze-list.md](proposals/freeze-list.md#9-questions-for-the-author),
question 21).

**Why.** A second implementer checks itself against vectors, not prose.
The author, 2026-12-17: "Yes, every stored format".

**Cost.** A vector round in the node, and a vector for each new stored
format from now on.

### D304. Base 1 does not wait for space suite 2

**Choice.** Base 1 is frozen with space suite 1. Space suite 2 goes to the
cryptographer who reviews the identity suite, and is published beside
base 1 if that review is done by then, so that people may choose it from
the start; spaces move to it later by succession, relationships by a new
genesis ([D188](#d188-a-relationship-moves-to-a-stronger-suite-by-a-new-genesis), [D190](#d190-a-space-moves-to-a-stronger-suite-by-its-genesis))
([freeze-list.md](proposals/freeze-list.md#9-questions-for-the-author),
question 22).

**Why.** Identities are post-quantum from birth; spaces can move suite
without a new base. The author, 2026-12-17: "Don't wait; same reviewer".

**Cost.** Spaces made before suite 2 is published are signed with Ed25519
until their owners move them.

### D305. Four things a window needs to show well

**Choice.** Four additions to the interface, none to anything signed or
stored ([interface.md](interface.md)):

- `remove-device` 4 `preview`: answers what removing the device named
  would show (`name`, `keys_added`, `members_added`, `carried`) and
  removes nothing, so a window shows a removed device's carried work
  before the person confirms.
- 231 `group-not-added-seen` `group`: the person puts aside the note of
  whom a move left out, on this device as `group-refused-seen` does.
- *guardian change* 19 `device`: the person's device that wrote the change,
  by name, so that their other devices alert them of it as D292 asks and
  the device that wrote it does not.
- *group change* 10 `fresh`: the move was a fresh start (D294), so the
  note says what was deleted was left behind.

**Why.** The Linux window's round gtk2-10 could not show these well: the
carried work came only after the removal, the not-added note never went,
a change of guardians a stolen device made looked like the person's own,
and a fresh start read as any move. The author, 2026-12-17, chose all
four.

**Cost.** Small node work, then the window's.

### D306. Readings from node round 1217h

**Choice.** Written in as node round 1217h built them
([profiles.md](spec/profiles.md#journal-settings)):

- A copy into a journal carries each setting whose name it lacks; a name
  it holds keeps its value, but for `recovery steps`, where the one begun
  latest is carried, so an old journal never brings an earlier recovery's
  steps over the new ones.
- An old journal's settings count for nothing until it is kept, as its
  read positions do not.

**Why.** Node round 1217h, building D301, found the spec silent on these.

**Cost.** None beyond D301.

### D307. Readings from vector round 1217v

**Choice.** Written in as vector round 1217v found them:

- Approval field 7 (the formats a program is the default handler for) had
  no type and nothing writes it; it is left out of base 1 as account kinds
  8 and 9 are ([D121](#d121-account-kinds-8-9-and-12-wait-outside-base-1)), until handlers are specified
  ([profiles.md](spec/profiles.md#not-in-base-1)).
- A successor's cut, `start` field 8's items (by identity id) and each
  item's entry ids are written in ascending order of their bytes, none
  twice, and a `start` with them in another order is malformed
  ([spaces.md](spec/spaces.md#the-successor)), as the node writes them.
  A list with one right order leaves no room for two encodings of one
  genesis, and malformed is invalid
  ([D168](#d168-twelve-wire-readings)).

**Why.** Writing a vector for every stored format (D303) found the spec
silent on both. Base 1 holds what has run (answer 13), and field 7 never
has.

**Cost.** The node checks the order when it judges a `start`.

### D308. The consistency review's fixes

**Choice.** The read-only review of 2026-12-18 (night-builds 2026-12-18.1,
review-spec.md A1-A18) found text that D270-D307 broke or did not reach,
and it is mended: a MUST that slid onto `locked_out_notices`; `groups`'
first sentence; the recovery steps now said to be in the journal; wrong
citations; the paged requests listed; `inspect-identity` taken out of the
described requests; refusals the node makes written into `basic-set`,
`recover-steps`, `group-hand-on`, `group-take-on` and `group-start-fresh`;
`ask` true where left out; kind 17's field 1 fitting an alert; "the
present without its past" only through a fresh start (D294); D278's two
readings; a garbled MUST in identity.md; the stale "group anyone can read"
row; nested references. One reading is written in: a removed device's claim
counts as checked for the delivery of its removal alone, no other stream
it opens is served, and the session then closes
([link.md](spec/link.md#identity-binding)), as the node does.

**Why.** Two days of decisions edited the spec in place; the review read
it whole.

**Cost.** None to the node. Its six questions wait for the author.

### D309. Readings from node round 1217i

**Choice.** Written in as node round 1217i built D305
([interface.md](interface.md)):

- A `remove-device` preview is refused as the removal would be and gives
  `dropped` as 0: what no longer counts is known only once the device is
  removed.
- `group-not-added-seen` puts aside those the note names then; one left out
  later is given again.
- *guardian change* `device` is left out on the device that wrote it, and
  in `guarding`: a guardian holds none of the person's device names.

**Why.** Node round 1217i found the spec silent on these.

**Cost.** None beyond D305.

### D310. Readings from GTK round gtk2-11

**Choice.** Written in as the Linux window's round gtk2-11 found them:

- A `remove-device` preview needs no recovery words, since it signs
  nothing ([interface.md](interface.md)); a removal of a device not lost
  keeps its work first, so what it carried may then be more than the
  preview showed.
- An alert offers `object` only on a device that may write one, an admin
  or root device, as the ops table has it; any other says the object is
  made from one of those ([identity.md](spec/identity.md#how-guardians-act)).
- clients.md word rows for that, and for a fresh start's note to members.

**Why.** The window's drive found Object doing nothing on an ordinary
paired phone, and a removal by an admin device not previewable before
its words.

**Cost.** The node answers a preview without words.

### D311. Rulings of 2026-12-18

**Choice.** The six questions the spec review of 2026-12-18 left for the
author, answered as recommended:

1. A member's no to taking a group on is the journal setting
   `take on: declined <id>`, `<id>` the entry that set the ask, so none of
   their devices asks again until the owner asks anew
   ([profiles.md](spec/profiles.md#journal-settings),
   [spaces.md](spec/spaces.md#following)).
2. A group handed on names every member who has not left, at their role,
   and the old owner as an admin; everyone, the old owner included, is
   offered it as any space handed on.
3. A group started fresh names every member who has not left, at their
   role. Members known frozen stay, for the owner to remove; whoever had
   left is added back by someone who looks after the group
   ([interface.md](interface.md)).
4. `basic-nodes` is paged by `after` and `limit`, in order of node id
   (replaced by [D323](#d323-basic-nodes-in-the-order-they-were-made): in the order they were made); a
   field two devices set at once gives each value, each a *basic field*
   with the same `key`.
5. Pairing a device again carries, of several device nodes of the removed
   key, the one with the lowest node id
   ([contact.md](spec/contact.md#pairing)).
6. A journal setting whose value is not of its shape is malformed and
   counts as not written; a test vector shows one (D303).

**Why.** A no that came back on the person's phone after they said it on
the laptop is what D300 fixed for introductions; 2, 3 and 5 write in what
the node does, or the rule the spec already uses for two self nodes; a
list that grows with a conversation outgrows a reply; strict, not
permissive. The author, 2026-12-18.

**Cost.** A journal setting and its vector; two request fields and two
reply fields; a frozen member carried until the owner acts.

### D312. The sheet's key checked by the service, and a new device reached at once

**Choice.**
- `restore-from-host` takes the host's key as the recovery sheet prints
  it (field 3, text), and the service checks its 3 check bytes, refusing a
  slip with "that key has a slip in it"; field 4, the key in bytes, is no
  longer used ([interface.md](interface.md),
  [hosts.md](spec/hosts.md#restore)).
- On Android, "kept by the Keystore" (D147) is the device's random key
  kept in the app's files wrapped under a key the Keystore holds
  ([implementing.md](implementing.md#secrets-under-one-platform-key)).
- When a device has been added, the admin device that added it opens a
  session to it as soon as the pairing session closes, whatever its
  conditions ([contact.md](spec/contact.md#pairing)).
- Kept as is: the 0.1.x app and this line's app both open `cardinal:`
  links.

**Why.** The Android port's questions. The check uses BLAKE3, which
Android lacks, and without it a mistyped key looks like a host that is
down; one check in the service serves every client. The Keystore never
hands out a key's bytes. A new device behind no reachable address waited
for the admin device's next round, about 2 minutes on an unplugged phone,
with no contacts. Nobody new is given 0.1.x, so only the household sees
Android's chooser. The author, 2026-12-18.

**Cost.** A restore request changes field; one session opened early.

### D313. Pairing says which labels it speaks

**Choice.** The first message of each pairing attempt, both ways, carries
field 2, the labels the device speaks: 2 for the `cardinal 2` labels.
One without it comes from software made before, which can never pair
with this: the typer ends the attempt and tells its person so; the shower
answers nothing. Neither counts against the code
([contact.md](spec/contact.md#pairing)).

**Why.** The node round of 2026-12-18 told a 0.1 code apart by running the
exchange again under 0.1's labels, which spent one of the code's three
attempts, so a typo left one retype instead of two. A marker costs no
attempt and no guess. The author, 2026-12-18.

**Cost.** One field in a pairing message; the node's probe under 0.1's
labels goes.

### D314. A set not yet held, from an own device

**Choice.** A device that one of its own devices names a set it does not
hold reads it as the identity log of the identity whose log label it is
when every object of it is an entry of that identity, checking each
object against its entry's id; otherwise it reads it as a space
([sync.md](spec/sync.md#sets)).

**Why.** A newly paired device is sent its contacts' identity logs by the
device it paired with, and they can come before the account space that
names the contacts. Read as a space, each entry was checked against the
wrong id, a correct push was refused as malformed, and the new device left
a conversation unopened until a later exchange happened to bring the log
(round 1219a, found by the Android drive on 0.2.0). The spec said the set
is fetched but not how it is told apart. The author, 2026-12-19.

**Cost.** None on the wire; one rule for the receiver.

### D315. A code on show can be stopped

**Choice.** A device shows one pairing code at a time, until the pairing
ends or its person stops it. Showing a new code ends the one before, and
a code ended is no longer listened for or advertised
([contact.md](spec/contact.md#pairing)). The local interface gains
`pair-stop`, request 19, which ends the code on show; it does nothing
where none is, and is refused once the device is being added. While a
code is on show, `pair-status` and `status`'s `pairing` give its
addresses, as `pair-show` does, for a window opened again. Every
window that shows a code offers a way back from it that asks
`pair-stop` ([interface.md](interface.md)).

**Why.** The phone's page with the code had no way out: the person waited
for the code to run out or closed the app, and opening it again brought
the code back. Nor could a new code be asked for cleanly, since the old
one went on being listened for, and when it ran out it overwrote what
the device said of the new one. The author, 2026-12-19, testing pairing
by address over WireGuard.

**Cost.** One request and two fields; `api` stays 5, since a window that meets a service
without it leaves the page all the same and that code runs out by itself.

### D316. An invitation names a host, or a device nearby

**Choice.** An invitation keeps its one address
([contact.md](spec/contact.md#when-the-inviter-is-offline)). Software
names the inviter's host where they have one. Without a host, an
invitation is for someone on the same local network as the device it
names, a VPN such as WireGuard counting as one, and names that device at
its address there. It never names an address only the device itself or
its mobile carrier can reach: a loopback address, or the private address
a carrier gives a phone. The addresses a device shows with a pairing
code follow the same rule, listing each local network's address, a
VPN's included. An address the person gives, or the one address they
told the service to listen on, is theirs to choose and is used as given.

**Why.** The author's invitation, made on his phone away from home with
WireGuard carrying only the home network, named the carrier's private
address, which nobody could reach, and the addresses shown with a pairing
code were that one and loopback, with WireGuard's missing. Both came from
asking only for the address the device's internet traffic leaves from.
In his words: most addresses are useless over a distance; a host's is
what should be used, and without one you need to be on the same network
or within Bluetooth range. Two installs on one machine reach each other
at the machine's own network address, so loopback is not needed for
them. Letting an invitation carry several addresses was weighed and not
taken: the extra addresses would rarely help anyone far away.

**Cost.** A person with no host can invite only people on the same
network (or their VPN), or meet them by pairing. Telling a local network
or a VPN from a carrier is a judgement each platform makes for itself.

### D317. Stop clears a failed pairing

**Choice.** `pair-stop` after a pairing has `failed` clears the failure:
`pair-status` says `idle`, and `status` gives no `pairing`
([interface.md](interface.md)). Before, it did nothing there, and the
failure stood until a new code was shown.

**Why.** A person who leaves the page of a failed pairing is done with
it; a window opened again should not bring the failure back. The author,
2026-12-19: "it should clear the message."

**Cost.** None on the wire; `api` stays 5. A window that meets an older
service sees the failure stand, as before.

### D318. A program proposes a post; the person picks where

**Choice.** The application interface gains `propose`: a program prepares
a message for a conversation or group (a link, a letter, a score, any
message with its application's node under it), and the person's window
asks which of their conversations or groups to send it to, shows it, and
sends it only on their choice ([apps.md](spec/apps.md#the-application-interface)).
The program learns only whether it was sent. It never reads a
conversation, and is never told where the message went. Cardinal Contact
draws the cards such messages carry ([basics/links.md](basics/links.md)).

**Why.** The application suite (2026-12-19) found that no program could
put anything into a conversation, so nothing could be "linkable with
Cardinal Contact". The author chose this over a standing permission per
conversation and over links copied by hand: nothing is sent without the
person's choice, as sharing a space already works.

**Cost.** One request in the application interface, and a page in the
person's window to pick and confirm. A program that posts often, such as
a game's daily score, asks each time.

### D319. A program sees one person as one handle

**Choice.** A program sees each person by one handle in every space it may
see, made by the person's devices as the first 16 bytes of HMAC-SHA-256,
keyed by a secret in the account (kind 22, the handle key), of the
program's platform name, a zero byte, and the person's identity id
([apps.md](spec/apps.md#what-the-application-sees)). Two programs see the
same person by handles that share nothing, and none gets an identity id.
Spaces and files stay handles per program and device.

**Replaces.** A new handle for each member in each space.

**Why.** The application suite (2026-12-19) found a calendar could not tell
that the Ben of one calendar is the Ben of another. The author asked
whether ids could be made deterministically without leaking their source,
by a hash with a secret application salt, noting that names show anyway,
so an application "might not know if it is the same Ben" but could "make
some mighty good assumptions". A keyed hash gives one handle per program
that cannot be reversed or confirmed by guessing; a program still sees
names, which are fuzzy, change and repeat, but never the exact, permanent
id. "If we hit a wall we can revisit."

**Cost.** One account node, made once. A program named differently on two
platforms sees two handles for one person.

### D320. Accepting an application's space is one tap, on every device

**Choice.** When a person accepts, in their window, a space of an
application someone offered them (an album, a calendar), that acceptance
approves it, on every device of theirs, for each program there already
approved for spaces of that application, with no second question
([apps.md](spec/apps.md#approvals)). It is recorded as a journal node,
kind 6 `taken for programs` ([profiles.md](spec/profiles.md#journal)),
which any of the person's devices may revoke.

**Why.** The application suite (2026-12-19): a shared album accepted in
the window then had to be approved again for Photos, on each device. The
author: "One tap. Per account, not per device. Can be a journal entry."

**Cost.** One journal node per space taken. A device with no program
approved for that application asks when one first asks for the space.

### D321. Reader, writer and revoke; finer grain is the application's

**Choice.** Through the person's window, a program may ask to take a
member out of a space (`unshare`) and to make a member a reader or a
writer (`set-role`); the window shows the change and makes it only on the
person's yes, by succession where the base cannot do it in place. The
window lets the person leave an application's space. Permissions finer
than reader and writer are each application's own, in its document,
honoured by every honest reader ([apps.md](spec/apps.md#the-application-interface)).
No access-control list in the base.

**Why.** The application suite (2026-12-19) found sharing add-only. The
author: "Full ACL can wait on professional grade applications. But I meant
basic reader/writer revoke options plus whatever granularity make sense
for the application."

**Cost.** Two requests in the application interface and a Leave in the
window; removing or lowering someone costs a succession.

### D322. Programs send what is live

**Choice.** The application interface gains `send`: a program sends a
payload of its own for a space it may change, as an ephemeral message of
the base ([spaces.md](spec/spaces.md#ephemeral-messages)), at most 118
bytes (the base's 192 for the whole message, less its labels; node round
1220a), to the other members' online devices, where the programs approved
for that space receive it as a `received` event on the watch stream, with
the sender's handle ([apps.md](spec/apps.md#the-application-interface)).
Nothing is kept and nothing confirms delivery. Built before the suite's
game, so that it can be played live from the start.

**Why.** The application suite (2026-12-19) found live play impossible:
only kept entries existed for programs. The author chose live from the
start over turns first: "Live features can be used however the agent want
a little or a lot."

**Cost.** One request and one event in the application interface; the
wire's `ephemeral` service already carries it. Anything over 118 bytes
waits for real-time channels.

### D323. Basic nodes in the order they were made

**Choice.** `basic-nodes` gives a Basic's nodes in the order they were
made: those the space's initial state carried first, as it ranked them,
then in log order, within an entry by the order of its ops
([interface.md](interface.md)).

**Replaces.** D311's "in order of node id".

**Why.** A letter's heading is the first its author made in log order
([basics/mail.md](basics/mail.md)), which id order cannot show; found by
node round 1220b for the application suite. The author, 2026-12-20:
"Go ahead and fix the ordering."

**Cost.** None on the wire; paging by `after` works the same.

### D324. Becoming contacts from a shared space

**Choice.** A member may write, in any space they share with someone who
is not their contact, an **invitation node** for that one member: an
ordinary invitation with field 8 naming them, sealed to their identity's
encryption key, so only they can read or use it
([proposals/contact-from-a-shared-space.md](proposals/contact-from-a-shared-space.md)).
It is in the base, a kind every space allows, numbered 29676327409049972
(`invitat`) by the node round that builds it
([profiles.md](spec/profiles.md#shared-rules-normative)). Accepting it
makes a relationship as any invitation does, `met` recording the space.
Every shared space offers it.

**Notified once per inviter.** The invitee's devices tell them of the
first invitation from an inviter, once, across all their devices (their
journal records it). A newer invitation from the same inviter quietly
replaces the older and tells them nothing. Declining tells the inviter
nothing and shows nothing more; the invitation stays in an invitations
list, where the invitee may accept it later. A refused inviter's
invitations are not listed. The inviter learns only whether it was used.
The invitee's window shows, with it, what is known of the inviter: the
spaces shared, and who among their contacts knows them
([basics/acquaintances.md](basics/acquaintances.md)).

**Why.** Two people who chose to share a space could become contacts
only through a third person or another channel. The author: "It should
be trivial to convert them to one", and on harassment: "one notification
per inviter. A new invitation supersedes the previous one quietly.
Declining ignores the invite, it can be shown later in some invitations
list. This is to prevent harassment while preserving the invitee's right
to change their mind." Chosen over a cool-down, which still lets an
inviter notify on a schedule.

**Cost.** One node kind in every space, one journal record per inviter,
and a list in the window.

### D325. Live messages reach every member

**Choice.** Ephemeral messages for a space, and programs' `send`, go to
the online devices of every member, contact or not, at most 192 bytes
from another member's device and 64 KiB from one of the person's own
([spaces.md](spec/spaces.md#ephemeral-messages)).

**Why.** A game in a group reached only the players who were each
other's contacts. The connection a shared space makes is chosen; the
author agreed it is enough for what is live and not kept.

**Cost.** Devices of members who are not contacts carry each other's
live messages for that space; a member who floods is the owner's to take
out.

### D326. Readings from node round 1220d

**Choice.** Three readings, written in:

1. A writer starts no epoch while it lacks the identity log, or the
   encryption key, of a member it would wrap; it fetches the log from the
   devices it is in touch with that hold the space, and its write waits.
   A device of a member just added, whose key that addition wrapped, has
   no reason to start one ([spaces.md](spec/spaces.md#when-to-rotate)).
2. A host that is a member's own device, serving a co-member by the
   space's token, takes that member's entries of the space and sends them
   its notices and its programs' live messages, for that space alone
   ([hosts.md](spec/hosts.md#storage)).
3. A member's device keeps a session with such a host, as sync.md asks
   of a host of a space it holds ([spaces.md](spec/spaces.md#holding-a-space)).

**Why.** The application suite found a member who was not a contact
locked out of an epoch for good in 3 of 4 runs (the writer started one
before it held their log, and D144 lets nothing answer by itself), and
two members who were not contacts unable to pass anything live once the
friend between them stepped out (D324, D325). After the round: 60 runs
with no lockout; members kept writing and sending live with no contact
made.

**Cost.** A write that needs a new key waits while a member's log cannot
be had from anyone the device is in touch with. Two members reach each
other live only where one names a device of their own as a host in the
space; through other people's hosts, only by mailbox (a proposal, for
the author).

### D327. Members who are not contacts are relayed, not introduced

**Choice.** Two members of a shared space who are not each other's
contacts reach each other through a host one of them has: the host relays
that space's entries and live messages between them, for that space
alone, and never gives either device the other's address or sets up a
direct connection ([hosts.md](spec/hosts.md#rendezvous)). Rendezvous stays
for trusted contacts (D50).

**Why.** The application suite found that once the friend in the middle
steps out of a correspondence (D324), two people who are not contacts
reached each other only where one named a device of their own as a host;
otherwise nothing they wrote arrived. Relaying lets them write and play
live without either learning an address from someone they did not choose
to trust. The author, 2026-12-20: "Relay only for now. At some point we
may relax what is considered a choice to trust. It could be an explicit
question. 'You cannot connect reliably without a direct connection.
Allow, Disallow.'"

**Cost.** Traffic through the host, and its latency. Two members with no
host at all still reach each other only through a member connected to
both, or by becoming contacts.

### D328. A friend's hosting device serves the hosted person's network

**Choice.** A device that hosts a contact may be named, and reached, by
the hosted person's network: their trusted contacts, and the members of
the spaces where they say yes to it by hand. The offer says so to the
host's person before they offer ([hosts.md](spec/hosts.md#hosting-a-contact)).
Relaying a member who is not a contact (D327) is an end-to-end session
through the host's relay, admitted with the space's token; the host tells
neither device the other's address ([hosts.md](spec/hosts.md#rendezvous),
[link.md](spec/link.md#keys)).

**Why.** Node round 1220e built D327 for the case where Ana's only host is
a friend's device; for a member who is not Ana's contact to reach it, that
member learns where the friend's device is, which the offer had promised
only to Ana's trusted contacts. The author, 2026-12-20: "the permission is
for 'in network' which all parties are."

**Cost.** A friend's home address is known to the members of the spaces
where the hosted person names it; each says yes by hand. A relayed member
costs the friend's relay allowance (a few sessions per token, a daily
byte cap, only while plugged in and unmetered).
