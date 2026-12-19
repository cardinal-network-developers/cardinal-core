# Model

The authority rules of Cardinal Core, as a program a machine can check.

| File | What it is |
|---|---|
| [rules.md](rules.md) | **Normative.** The identity and space validity rules, in a small stratified logic notation, with prose |
| [datalog.py](datalog.py) | Parser, stratification checker, and evaluator for that notation |
| [world.py](world.py) | Abstract entries (no bytes, no signatures), the input facts the rules read, evaluation of identities and spaces, the guardian software rule (`may_confirm`), whose word counts on a group's settings (`counts_on_settings`), and following successors across spaces (`walk`) |
| [check.py](check.py) | Checks that the rules are stratified: one result for any set of entries |
| [scenarios.py](scenarios.py) | One scenario per review finding that still applies, and per rule of a space, with the outcome the rules must give |
| [fuzz.py](fuzz.py) | Random histories with honest actors, thieves and strangers, including identities that guard each other, suite moves with a forger who breaks the old suite, and keys of algorithms a device lacks, checked against determinism and against what the rules are for |

Python 3, standard library only. From the repository root:

```
python3 model/check.py
python3 model/scenarios.py
python3 model/fuzz.py [identity-cases] [space-cases] [seed] [guardian-web-cases] [honest-cases] [suite-cases] [algorithm-cases]
```

The defaults run 300 adversarial identity histories, 300 honest identity
histories, 300 space histories, 150 guardian webs, 300 suite-move
histories and 300 algorithm histories, and then compare results under
three Python hash seeds in separate processes.

## What the fuzzer checks

| Property | Statement |
|---|---|
| D | The same result however entries are ordered, and under different Python hash seeds |
| M | Freezing and decisions in effect only accumulate. A space only grows: in a causally closed subset, a signature that counts keeps counting, and a valid entry stays valid unless it descends from a `succeed` whose signature came to count only in the whole |
| R | If not frozen, every key in effect was kept by the latest recovery or added after it, and every root descends from it |
| B | Nothing valid by a removed key is outside the removal's past; nothing valid descends from the end of its space |
| A | Every valid space entry has an author whose key counted |
| H | Guardians following the chain rule, with partial views of each other and an honest owner whose devices are partitioned, never freeze an identity, whatever thieves do |
| O | A member whose keys are not stolen, the owner or one of two in a space with no owner, keeps its place and every entry it wrote, in the whole and in every closed subset |
| P | Every removal in effect goes strictly down in power, except a root replacing itself and a recovery. A space has the one owner its genesis named, or none; nobody is added to a space with no owner; a genesis that names its owner wrongly starts nothing |
| K | A key removed by a recovery gains nothing: everything valid it signed is in the recovery's past, and no decision it signed after is in effect, except a change it only proposed that guardians approved |
| E | Nobody ends another's work: without one identity's space entries, no one else's entry becomes valid, unless that identity named a successor the entry descends from |
| N | Nobody writes in a space before a valid entry in their causal past added them |
| W | A valid space entry by a key since removed was built on, or kept, by an entry of the same author under another key, whose signature counts; and a `succeed` among them was kept |
| S | At most one successor stands: the smallest id the owner named in a valid entry. A space with no owner never ends |
| C | An identity has a cut exactly when it is contested or frozen; with the same recoveries applied, a head past the cut in a closed subset is past it in the whole; no space entry whose signature counts cites a head past its author's cut ([D146](../decisions.md#d146-an-ambiguous-identity-is-a-non-member-from-its-cut)) |

Algorithms a device lacks (D211;
[notes](../proposals/unknown-algorithm-model.md)). Devices with only the
base's algorithm, or also a later one, A2, judge logs where the owner adds
keys of A2, thieves name keys of A2 or of A9, an algorithm they made up,
from stolen keys before and after their removal, and write with them, and
guardians add keys of A2 to their own logs. A forger who does not hold a
key of A2 writes entries claiming its signature, which only a device
without A2 keeps.

| Property | Statement |
|---|---|
| L | A device that lacks an algorithm holds the log unjudged, or reaches the result one that has it reaches: the same valid entries, decisions, keys, roots, encryption key, freeze, contest and cut, in the whole and in every closed subset; and, with entries whose signature only it cannot check, the same result on every entry both hold, unless the forger holds the private key of a key it adds |
| T | A log held for an algorithm the device lacks is held for a reason a device that has it also finds: a valid entry adding a key of it, an entry by an admin in effect removing one, an applied recovery keeping one, a decision in effect signed by one, or a guardian's confirmation from a log held so. So a thief whose entries naming a made-up algorithm are all invalid holds nothing |
| D | Both of these devices reach the same result however the entries are ordered |

Suite moves (M1–M4, proposed; [notes](../proposals/suite-moves-model.md)).
A forger breaks suite 1 at a random step and can then sign as any suite 1
key, at any head, with any parents, in any suite 1 space. Devices hold all
or part of the entries, have suites 1–3 or only 1–2, and walk from the
earliest space they hold. The honest entries alone say where a walk should
end.

| Property | Statement |
|---|---|
| F | When the honest walk passes a suite move the device can check, nothing the forger wrote changes the walk |
| G | After a move, a walk follows no space the forger made |
| V | Two devices that hold every honest entry and different parts of what the forger wrote end in the same space, when a move is passed |
| U | With the same identity logs, more honest space entries never take away a move the walk passed |
| D | A walk is the same however the entries are ordered |

Each of M1–M4's parts was checked by putting the flaw back: see the notes.
So was each part of the rule for algorithms a device lacks: see its notes.

Each fix for the cold review of this program (V1–V11) was checked by
putting the flaw back and confirming that the fuzzer or a scenario finds
it. One boundary, a change counted dead one confirmation too early, is
caught only by a scenario.

The space rules were checked the same way. Twelve flaws were put into them,
one at a time: any member's `succeed` ends the space; a closed space stays
open; an addition counts whoever wrote it; a closed `succeed` still names a
successor; a `succeed` counts without its signature; a member of a space
with no owner ends it; the largest id stands; a removed key needs no
witness; the signature is not checked; roles are not checked; a badly
formed genesis counts; a succession is witnessed by being built on. A
scenario catches each. The fuzzer catches eleven of them within 700
histories, the last of those only once; a `succeed` that counts without its
signature is caught only by a scenario.

The cut (D146) was checked the same way. With an ambiguous author's
signature counting past the cut, four scenarios fail and the fuzzer's C
finds it within 20 space histories. With a fork inside an applied
recovery's past counted in a later contest's cut, a scenario fails; the
fuzzer does not build that history. The `contested` condition of `fork`
is implied by the others, so taking it out changes nothing. The cut is the
last agreed state: with the change a late decision ignored counted in the
cut as well as the decision, two scenarios fail, among them one where what
the person wrote on the change must stand. The fuzzer passes either way,
since both readings keep its properties.

**Blind spots.** The fuzzer does not model epochs, encryption or the state
tree; honest owners never drop all their guardians in the H histories,
because without guardians a phrase thief may freeze the identity by design;
E judges one identity at a time; and the hash-seed check compares a sample
of twenty histories of each kind. The rules judge one space, reading of the
spaces that succeed it only what their geneses say and whether a suite move
descends from them. Following is modeled by `walk` without the initial
state (condition 3), a frozen owner, or what software shows of work not
carried. Space keys are not modeled: an entry's signing key stands for the
device's space key of the space's suite, so a device that lacks a suite 1
key cannot be expressed. Spaces read identity logs as a device that has
every algorithm; one that holds an author's log unjudged does not
store what its keys signed in spaces until the log is judged (D215), which
the model does not show. A device that lacks an algorithm writes nothing in the
histories, so where it chooses parents is not modeled. In suite histories, honest writers never build on
what the forger wrote, so a move made after the break is protected only as
far as the honest device did not see the forger's entries.

## Why a program

Four reviews of the prose found sets of entries with no consistent reading,
or with two. Rules that say "not" can loop through each other, and nobody
can see that by reading. A **stratified** program cannot: it works in
layers, each layer only adds facts, and "not" may refer only to an earlier
layer. Such a program has exactly one result. `check.py` verifies the
layering, so the question "is there one answer?" is settled by a machine.

What the machine cannot settle is whether the rules say the right thing.
That is what the scenarios and the fuzzer's intent properties are for
([decisions.md](../decisions.md) D35). The fuzzer has found flaws the
reviews missed (D33, and the guarded-change signer noted under K).

## What the model leaves out

Bytes, signatures, encryption, epochs, and the state tree. A signature is
modeled by an entry's `signer` field, which the fuzzer gives only to actors
holding that key. The model covers exactly the question that kept going
wrong: who has authority, given a set of entries.
