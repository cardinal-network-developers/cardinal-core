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

**Why.** Daniel, 2026-11-13: without a clean cutoff the scope grows too
large, and with too little shared, software stops working together; and
what a call holds will change, with VR and with codecs made on the fly. His
condition on Basics: "What implementers end up accepting is the standard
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
[evolution.md](spec/evolution.md#who-decides-which-extensions-to-adopt)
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

Daniel asked whether the pointer or the thing it points to is what gets
signed. The pointer is, and it cannot be otherwise: the id comes from the
hash. It is bound all the same. Nothing in an entry is hashed or signed on
its own; the op list and its order are, once. An index and the entry's id
are exactly what the node's id is computed from.

The earlier design, his Hashable String Bundles, bound related records the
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
differ. Daniel, 2026-11-15: the list should say only that no device is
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

**Why.** Daniel, 2026-11-15: a group is trusted or it is not. That it can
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

**Why.** Daniel, 2026-11-16: an always-on device is not special, only on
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

**Why.** Daniel, 2026-11-17: the suggested petname in invitations came
from the device, so a phone was named after its person and a machine set
up without a name introduced its person as "this device". A picture is
part of who someone claims to be, as a name is: someone who keeps changing
both can be kept still by choosing one's own, and one hilarious friend can
be left to change.

**Cost.** One more node in the account, and two fields on a contact. A
claimed name that changes is seen only where software keeps field 12 up to
date or knows the card.
