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
in base 1, and is built first: the reference service builds it with light
holders from 0.1.31, where the specification is silent reading it as
[proposals/light-holders-notes.md](proposals/light-holders-notes.md) says.
As everything in the base, it goes in once it has run.

**Why.** The author, 2026-12-05, question 7. R23: a device with little room
takes part keeping less than everything, and a light holder starts from a
checkpoint. A relationship is never succeeded, so no later base reaches it:
a checkpoint left out of base 1 could never serve one.

**Cost.** The freeze waits for it to run, and for the questions of the
notes to be answered.

### D121. Account kinds 8, 9 and 12 wait outside base 1

**Choice.** Account kinds 8, `storage label`, and 9, `token`, are left out
of base 1 until storage for others (R15) is specified; kind 12, `member
seen` (R13), until it is built. [profiles.md](spec/profiles.md#not-in-base-1)
marks them. If they are not in the base when it is frozen, their numbers
are never used again, and whatever the account needs for them later comes
as a node of a kind named by hash, as mail's heading does in a
conversation, or in a new base.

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
