# An algorithm a device lacks, in the model

**Decided as D211, 2026-12-14; the spec text is in identity.md. Kept as the record of how it was modeled.** Draft, 2026-12-14. Not normative. What putting the proposed rule for
an algorithm a device lacks into [model/rules.md](../model/rules.md) and
the fuzzer found, as the author asked ("model first"). Branch
`unknown-algorithm`. Nothing here is in [identity.md](../spec/identity.md)
or [decisions.md](../decisions.md) yet: the spec text and D211 below are
for the author to approve.

## The problem

[identity.md](../spec/identity.md#operations), "An algorithm the device
does not know": an `add_key` whose field 7 names an algorithm the
device's software lacks makes the device hold the whole log unjudged
(D183). Algorithm ids are hashes, so anyone holding any key ever named in
the log, a removed device included, can name an algorithm no software
will ever have. That entry is stored, since only the two kinds in
"Refused on arrival" are refused. So they can hold that identity's log on
every device, for good, and no removal undoes it.

## The rule as proposed

An unknown algorithm holds the log only when the entry naming it is valid
without it. The device judges the log as if keys of algorithms it lacks
signed nothing. If an entry adding such a key comes out valid, the log is
held, as today. If every such entry is invalid, the op is just part of an
invalid entry, and the log is judged as usual.

## How it is modeled

- **Inputs.** `add_key` carries an algorithm: `A1` for the base's
  ML-DSA-44, `A2` for a later real one, and `A9` for an id a thief made
  up. Roots carry none, since a root's algorithm is fixed (D183). A device
  is a set of algorithms. `unknown(K)`: an `add_key` of the log names K
  with an algorithm the device lacks. A fingerprint covers the algorithm,
  so a key has exactly one.
- **"Signs nothing."** An entry signed by such a key gets
  `unsigned(E,K)` instead of `signer(E,K)`. Its ops are read as any are,
  because reading an op needs no signature. Every validity rule needs a
  `signer`, so none of its entries is valid.
- **`unjudged`**: a positive rule in the last layer. Nothing depends on
  it, so it adds no layer, and both programs stay stratified (`check.py`:
  identity, 107 rules in 13 layers). With every algorithm known, the new
  inputs are empty and every result is unchanged.
- `evaluate_identity(world, ident, ids, algs=None)` evaluates a log as
  the device with `algs` sees it; `None` means a device that has every
  algorithm.

## What leaving such entries out can change

The question was whether a device without the algorithm reaches the same
result as one with it, every time it judges the log at all. Such a key
cannot be a root, so its entries can matter in only four ways:

1. **Its own entries, if it comes into effect.** It comes into effect by
   a valid `add_key`, which is the proposed hold. It also comes into
   effect by **a recovery that keeps it**, whether or not the entry that
   added it is valid: for example, an add concurrent with the recovery.
   The proposal missed this case. The fix is to hold when an applied
   recovery's keep list names such a key (scenario
   `UA_a_recovery_that_keeps_such_a_key_holds_the_log`).
2. **Guardian decisions.** A `set_recovery` under a guarded policy may be
   signed by any key named in its past and not removed, valid or not: the
   signer only proposes, and the guardians decide. So a key whose
   `add_key` was invalid can still propose a change that the guardians
   approve, and on a device that has the algorithm the change is in
   effect. Read literally, "signs nothing" makes the device without it
   judge the change not in effect, and then judge the whole log
   differently. The proposal missed this case too. The fix: a decision is
   judged by the key its signature record **claims** (`claims`). The log
   is held when one whose signature the device cannot check is in effect
   (`UA_a_guardian_change_such_a_key_proposed_holds_the_log`,
   `UA_without_the_claim_a_lacking_device_would_differ`).
3. **Guardians' logs.** A confirmation counts if it is valid in the
   guardian's log as of that confirmation. If the device holds that log
   unjudged, it cannot say whether the confirmation counts, so it holds
   this log too (`confirm_held`,
   `UA_a_guardian_whose_log_the_device_holds`).
4. **Proofs of possession.** The device cannot check a proof in an
   algorithm it lacks either. So it cannot tell which `add_key` of such a
   key carries a real proof. Anyone holding any named key can name an
   existing key of that algorithm again, at another power, with a proof
   they made up. The device that has the algorithm finds that op
   malformed. The device that lacks it reads two first adds, and the key
   never counts there. Three rules read a key's power or first naming:
   - **"Comes into effect."** The hold must turn on the `add_key` entry
     being valid, not on the key counting. Otherwise a made-up second add
     takes a real key out of effect on old devices only
     (`UA_an_unknown_key_named_at_two_powers_still_holds`). For the same
     reason, a recovery holds the log by its keep list, not by the key's
     power.
   - **Removals go strictly down.** An admin's `remove_key` of such a key
     is valid only if the key is a device. The fuzzer (algorithm case 227)
     found a made-up second add at device power that made an admin's
     removal valid on the old device alone. The fix: the device judges an
     admin's removal of such a key as if it were a device key, and holds
     the log if the entry comes out valid. A root's removal is valid
     whatever the key's power, and a device's never, so neither needs
     this (`UA_an_admin_s_removal_of_such_a_key_is_judged_as_of_a_device`).
   - **A key is named once.** The device never counts such a key as named
     again (`readd`), since the earlier naming may carry a made-up proof.
     An honest re-add then comes out valid, and the log is held. The
     fuzzer never builds this case, because no honest writer re-adds a
     key. It needs an attacker who knows a key's public key before the
     key is added.

   Everything else a key's power decides concerns only that key, which
   is in effect on no device unless the log is held.

Nothing else reaches past these entries. Contests and freezes need roots
or decisions; revocation (`revoked*`) and suspension touch only the entry
itself; and `named_in`, `rem_in`, `readd` reach only descendants.

**Roots and recoveries.** A recovery's new root, and a root replacement,
name no algorithm: a root's is fixed (D183). A root's `add_key` carrying
field 7 is already malformed. A root's fingerprint covers the root
algorithm, so it can never be the name of a key of another algorithm. So
a recovery naming a new root needs nothing new. A recovery that **keeps**
such a key does, as in item 1.

## A residual: signatures the device cannot check

The device that has the algorithm rejects an entry whose signature fails.
The device that lacks it cannot tell, so it keeps the entry, as signing
nothing. The two then hold different sets of entries. The fuzzer adds a
forger who claims the signature of a key of A2 that it does not hold. It
writes such entries only into the old device's view, and compares the
two results on every entry both hold.

- **Shape alone.** A forged entry reaches other entries through its ops:
  descendants (`named_in`, `rem_in`, `readd`) and keys first named at two
  powers (`ambiguous`). Honest devices never build on a forged entry (see
  below), so only `ambiguous` reaches entries both hold. Making a key
  ambiguous takes that key's proof at a second power.
- **Without the private key** of a key of a known algorithm, the forger
  can add only keys of the unknown algorithm, which never come into
  effect unless the log is held. L holds (0 failures).
- **With a stolen key's private key** (a stolen phone, D1), it can make
  D1 ambiguous on the old device alone. It needs only a branch point: an
  entry naming a key of A2 that is concurrent with D1's add. D1 and its
  honest past then count for nothing on that device, but not on devices
  with A2 (`UA_a_forged_signature_splits_only_a_stolen_key`; the fuzzer
  counts these separately and they are not failures). The same thief,
  holding any second named key, can make D1 ambiguous on every device
  with a real signature. So the damage is not new; only the split is.
  It lasts until the device gets the algorithm, checks the entries it
  could not, and drops those that fail. A rule that held the log
  whenever this happens would let the holder of a made-up algorithm hold
  the log for good, which is the problem being fixed. So the proposal is
  to accept it, with the software rule below.

**Parents** are not modeled: no device without an algorithm writes in the
histories. Suppose such a device named a forged entry as a parent. A
device with the algorithm rejects the forged entry, so the honest child
waits for it forever. So the device must never name such an entry as a
parent. That rule is only direct. If a thief builds a validly signed entry
on a forged one, a device that then builds on the thief's entry is stuck
the same way. The transitive rule would also keep that device off honest
work that devices with the algorithm built on real junk. Its entries
would then be concurrent with that work, which is valid but leaves its
view behind. This only matters for the identity's own devices, since only
they write to its log. **Question 3.**

## What the fuzzer checks

New in [fuzz.py](../model/fuzz.py), [README](../model/README.md):

- **L**: a device that lacks an algorithm either holds the log or reaches
  the result one with it reaches: valid entries, decisions, applied
  decisions, keys (and where), roots, removals, powers, encryption key,
  freeze, contest, cut. Checked in the whole and in closed subsets, for a
  device with only A1 and one with A1 and A2. With forged signatures,
  checked on what both hold, as above.
- **T**: a hold always has a reason that a device with the algorithm also
  finds. Either a valid entry adds such a key, an admin in effect removes
  one, an applied recovery keeps one, a decision in effect is signed by
  one, or a guardian's confirmation comes from a log held for such a
  reason. So a thief whose entries naming a made-up algorithm are all
  invalid holds nothing. With the rule before this change, T fails.
- **D** for both devices, under reordering and three hash seeds (the
  digest now covers them).

Histories: the adversarial and honest identity histories take keys of
other algorithms in half of the cases. New **algorithm histories**
(`alg_history`, a seventh count) cover the owner's A2 keys and what they
write; thieves naming A2 or A9 keys from stolen keys, before and after
removal, and writing with them, guardian changes included; removals that
keep or leave out the thief's entries; recoveries keeping keys of either;
guardians confirming what was proposed; and guardians adding A2 keys. At
the end, every key of another algorithm writes on the current heads, so
that one that came into effect shows it.

## Results

- `check.py`: both programs stratified.
- `scenarios.py`: 97/97, the 84 that were there and 13 new ones (`UA_*`).
- `fuzz.py`, defaults (seed 1), and `300 300 7 150 300 300 300` (seed 7),
  on a test machine: 0 failures each, every earlier property included; the
  suite-move counts are those of before. Seed 1: identity histories
  1,548 judged and 252 held across both devices, whole and subsets (91
  judged with a key of an algorithm the device lacks); honest histories
  1,046 judged, 154 held; algorithm histories, 300 with 6,089 entries,
  1,483 judged (534 naming such a key) and 917 held. Forged signatures:
  495 entries, 47 histories judged alike, none split. Seed 7: 1,444
  judged (504 naming one) and 956 held in algorithm histories; 566 forged
  entries, 49 judged alike, and one split by a forger holding a stolen
  key, the residual above. Hash seeds agree, the new evaluations
  included.

**Putting each flaw back**, one at a time (150 adversarial and 150 honest
identity histories, 300 algorithm histories, seed 1):

| Flaw | Scenarios failing | Fuzz failures |
|---|---|---|
| D183 as it stands: any `add_key` of an unknown algorithm holds | 8 | 144 (T) |
| no hold on a valid `add_key` | 4 | 78 |
| hold only if the key comes into effect, not on the entry | 1 | 1 (a forged second add) |
| no hold on a recovery's keep | 1 | 3 |
| a keep holds only if the key has a power (`kept_key`) | 1 | 0 |
| decisions judged by `signer`, not `claims` | 1 | 1 |
| no hold on a decision in effect it cannot check | 1 | 0 |
| no hold on a held guardian's confirmation | 1 | 25 |
| no hold on an admin's removal of such a key | 1 | 8 |
| an admin's removal judged by such a key's power | 1 | 0 |
| a key of an unknown algorithm counted as named again | 1 | 0 |

Two of these need only a scenario, because the fuzzer does not build
what they guard against. A decision in effect whose signature the device
cannot check is judged the same on both devices, by its claim, unless
the signature is forged and guardians confirmed it anyway; the fuzzer's
guardians never confirm a forged entry. A re-add needs an attacker who
knows a key before it is added. Two more, a keep read through the key's
power and an admin's removal read through it, matter only when a made-up
second add splits that power, which the fuzzer's forger reaches rarely
(algorithm case 227 under seed 1, before the fix).

## Proposed text

For [identity.md](../spec/identity.md#operations), in place of the
paragraph "An algorithm the device does not know":

> **An algorithm the device does not know.** A device or admin key
> whose `add_key` field 7 names an algorithm the device's software does
> not have signs nothing to that device: none of its entries is valid
> there, and every other entry is judged as usual. The device cannot
> check that key's proofs either. So it never counts such a key as named
> again, and it judges an admin's `remove_key` of one as if the key were
> a device key. It holds the whole log unjudged, as it holds one naming a
> base it does not know ([evolution.md](../spec/evolution.md#a-change-of-suite)),
> when that key could change what it concludes:
>
> - an entry adding such a key is valid;
> - an admin's entry removing one is valid;
> - a recovery in effect keeps one;
> - a guardian decision is in effect whose signature record names one.
>   A decision is judged by the key its signature record names, since its
>   signer only proposes;
> - a guardian's confirmation of a decision of the log comes from a log
>   the device holds so, as of that confirmation.
>
> Otherwise every entry such a key signed is invalid on every device, and
> the device reaches the result one that has the algorithm reaches. An
> algorithm id is a hash anyone can name. A thief who names one from a
> removed key, outside a removal's past, or from a key with too little
> power, holds nothing
> ([D211](../decisions.md#d211-an-algorithm-a-device-lacks-holds-the-log-only-when-it-could-matter)).
>
> A device never names as a parent an entry whose signature it cannot
> check. Its software never writes a `remove_key` of a key that is not in
> effect, which changes nothing anyway. Software that gains the algorithm
> checks the signatures and proofs it kept unchecked, drops those that
> fail as malformed, and judges the log again from its genesis.

[evolution.md](../spec/evolution.md#a-change-of-suite) "A change of suite"
and D183's last sentence would then say: "A device that does not know a
key's algorithm judges the log without that key's signatures, and holds
it unjudged when that key could change the result
([identity.md](../spec/identity.md#operations))."

The software rule against removing a key that is not in effect matters
here. An admin's removal of a thief's made-up key, which never came into
effect, would otherwise hold the log on every device for good, because
no device has that algorithm. The hold ends only if that admin is
removed with that entry outside the removal's past. A root's removal
holds nothing. Also note that a log in which a key of an algorithm ever
came into effect stays held on devices that lack it, even after the key
is removed, as it does today.

## D211 (for approval)

> ### D211. An algorithm a device lacks holds the log only when it could matter
>
> **Choice.** A key of an algorithm the device lacks signs nothing to it.
> The device holds the log unjudged only when such a key could change
> the result: an entry adding one, or an admin's entry removing one, is
> valid; a recovery in effect keeps one; a guardian decision whose
> signature record names one is in effect; or a guardian's confirmation
> comes from a log so held. It never counts such a key as named again,
> and it judges an admin's removal of one as if the key were a device
> key. It never names as a parent an entry whose signature it cannot
> check. Modeled first: `unjudged` in model/rules.md, scenarios `UA_*`,
> and fuzz properties L and T
> ([proposals/unknown-algorithm-model.md](unknown-algorithm-model.md)).
>
> **Replaces.** D183's "a device that does not know a key's algorithm
> holds the log unjudged".
>
> **Why.** Algorithm ids are hashes. Under D183 anyone holding any key
> ever named in a log, a removed one included, could hold it on every
> device for good, by naming an algorithm no software has. Under this
> rule, such a key holds the log only when it is in effect, or when the
> device cannot tell whether it is. The fuzzer checks that a device
> without the algorithm then reaches the same result as one with it.
>
> **Cost.** Five hold conditions instead of one, and two readings of a
> key's power for keys of algorithms the device lacks. A residual: on a
> device that lacks it, a forged signature with a stolen key's proof can
> make that stolen key count for nothing, until the device gets the
> algorithm.

## Questions for the author

1. Hold when a recovery keeps such a key, or when a guardian decision
   its signature claims is in effect (items 1 and 2), and judge decisions
   by the claimed signer?
2. Judge an admin's removal of such a key as if it were a device's, never
   count such a key as named again, and the software rule against
   removing a key not in effect (item 4)?
3. Parents: never name an entry whose signature the device cannot check
   (direct only), or also never one that descends from such an entry,
   with the cost above?
4. Accept the residual with a stolen key, which lasts until the update?

## What the node needs

The node vendors `model/` byte for byte, and its differential tests run
against it:

- `add` ops may carry a fourth element, the algorithm (`A1` if absent).
- `identity_facts(..., algs=None)` and `evaluate_identity(..., algs=None)`
  take the device's algorithms. The identity program has three new
  inputs: `unknown/1`, `unsigned/2`, `confirm_held/2`.
- `confirm_facts` now returns a pair, `(confirm_ok, confirm_held)`. Any
  caller of it must change.
- Results have `unjudged`.
- `readd` skips keys of algorithms the device lacks; `bad(X,2)` skips
  them; `signer_ok` reads `claims`.
- The node must compute `unknown` from field 7 against the algorithms it
  implements, emit `unsigned` in place of `signer` for those entries, keep
  their ops, and treat `unjudged` as held. Its differential tests should
  add a device with fewer algorithms. Until the node has a second device
  algorithm, every input is empty and nothing changes.
