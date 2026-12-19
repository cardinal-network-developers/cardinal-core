# Suite moves in the model

**Draft, 2026-12-12. Not normative.** What putting M1–M4
([pq-signatures.md §7](pq-signatures.md#7-moving-an-owned-space-to-another-suite))
into [model/rules.md](../model/rules.md) and the fuzzer found, as the
author asked ("yes, model first"). Branch `suite-moves`; nothing here is in
[spaces.md](../spec/spaces.md) or [decisions.md](../decisions.md).

## How they are modeled

- **Suites.** A genesis names exactly one suite (D136; none or two is a
  badly formed genesis). Each suite document lists what it replaces: suite 2
  replaces 1, suite 3 replaces 1 and 2, and X, a document a forger wrote,
  replaces 1. A device's software has a set of suites; a space whose suite
  it lacks counts for nothing to it (`root` reads `known`).
- **The forger** is a power, not a rule. Once suite 1 is broken it writes,
  in any suite 1 space, as any key of that suite of any identity, citing
  any head, with any parents, and it writes suite 1 geneses as anyone. It
  cannot write identity entries, nor in a suite 2 or 3 space except as its
  own identity, Mal. Validity is unchanged.
- **M1 and M2** are rules over facts about the spaces whose genesis names
  this one (`succ_genesis`, `succ_owner`), computed by evaluating each such
  space, as `confirm_ok` is computed from guardians' logs. A genesis names
  the space it succeeds by hash, so the recursion ends. `move(T)`: T's
  genesis counts in T, was written by the owner, and names a suite the
  verifier has that replaces this space's suite. A move needs no `succeed`
  and stands over every successor named by a `succeed`; of several moves,
  the smallest id.
- **M3's second sentence** is a rule over one more cross-space fact,
  `s_leads(T)`: a move descends from T. Of the ordinary successors, one that
  leads to a move stands over those that do not.
- **M3's first sentence** ("does not go back") is not a rule: a device walks
  from the earliest space it holds (`world.walk`), and the fuzzer checks
  that nothing the forger writes changes a walk that passes a move.
- **M4** needed nothing new: a `keep` counts only in its own space, so a
  successor's genesis is kept by a `keep` in the successor, in the new
  suite. With M1, the `succeed` in the old space no longer matters.
- **Following** (`world.walk`) checks conditions 1, 2 and 4 of
  [Following](../spec/spaces.md#following); the initial state is not
  modeled.

## Results

- `check.py`: both programs stratified (space: 27 rules in 7 layers).
- `scenarios.py`: 84/84, the 72 that were there and 12 new ones.
- `fuzz.py`, defaults, 4 min 38 s, 0 failures. Its suite histories: 300,
  with 6,647 entries, 1,038 of them the forger's, and 2,400 walks under each
  reading. With M1–M4 and condition 2 read as "some" (below), 1,742 walks
  pass a move, and F, G, V, U and D all hold. With the spec's "each", F
  fails 8 times. With the rules before M1–M4, F fails 180 times. Where no
  move is passed, the forger changes the walk 184 times, as expected.
- **Putting each flaw back**, one at a time. Out of 150 suite histories,
  this many fail:

  | Flaw | Scenarios failing | Fuzz |
  |---|---|---|
  | no M2: moves compete by id with ordinary successors | 6 | 18 |
  | no M3 preference | 3 | 3 |
  | M3 counts hand-ons | 1 | 1 |
  | no `replaces` check | 1 (the downgrade) | 14 |
  | the suite need not be known, for the space or for the move | 3 | 5 |
  | anyone's genesis can be a move, not only the owner's | 1 | 3 |
  | condition 2 applies to moves too | 5 | 2 |

  Taking `known` out of `root` alone fails one scenario and no history,
  since `move` checks it too.

## What the model found

1. **M1–M4 as written close the three holes, with one narrowing of M3.**
   M3's "by successions it can check" must mean successions a device
   follows on its own: written by the owner, naming the owner. Otherwise a
   forger ends an old-suite space in favour of a space its own identity
   owns (a hand-on), and that identity, with its own suite 2 key, really
   moves it. Both rivals then lead to a move, and the smaller id stands.
   Scenario `M_a_forged_hand_on_leads_nowhere`; with the narrowing taken
   out, the fuzzer finds it.
2. **Condition 2 of Following is a forger's veto** (a fourth hole, not in
   §7). "Its cut is in the causal past of each valid `succeed` that names
   it": after the break, the forger writes one more `succeed` naming the
   real successor, with old parents, and devices refuse it as not what it
   says. M1 must exempt a move from condition 2 (the model does), but an
   ordinary succession before the move in the chain is still vetoed, so a
   returning member stops short of the move. With "some valid `succeed`"
   instead of "each", the fuzzer passes. No honest device writes a second
   `succeed` naming a successor it did not make, so "each" protects
   against nothing a thief could not do more simply. Scenario
   `M_condition_2_is_a_forger_s_veto`.
3. **"Not sent until the space is known to be open" (D175) gives a move
   away after the break.** If the device sees that the old space has ended
   meanwhile, it follows and does again there what it meant. After the
   break the forger can always have ended it first, so the move would be
   made from the forger's space, with its members and state. M2 makes a
   move from the space the device holds stand whatever the old suite named,
   so a suite move should not be diverted by an old-suite `succeed`.
   Scenario `M_a_move_after_the_break_is_made_from_where_the_device_stands`.
4. **"Closes the old space at its cut" is read as "ends it".** M1 decides
   the successor and voids nothing in the old space. The `succeed` closes
   what descends from it as before. Closing everything outside the cut's
   past would void honest work in flight that a `succeed` leaves valid,
   and would make validity in one space turn on what arrives in another.
   What the forger writes there afterwards is valid in the old space,
   carried nowhere, and changes no successor. §7's "what arrives there
   later is not history" stays a rule for software.
5. **"Does not go back" yields to the person.** A move whose genesis stops
   counting (its device removed, nothing keeping it in the new suite) falls,
   as any succession by a lost device does, and the old space, in a broken
   suite, is then the forger's. Only the identity log and the new suite
   decide that, never the old suite.
6. **Who is not protected.** A device that lacks the new suite. A member
   left out of the move, who cannot open its genesis and so never sees it:
   for them the old space is the forger's, and a rival that names them
   looks like the owner's succession. A chain that hands the space on in
   the old suite before the move: which hand-on was the owner's cannot be
   told once the suite is broken. It is only ever shown as an offer, never
   followed on its own. A move made after a device has already seen and
   followed the forger's entries.
7. **The trail.** A move needs no `succeed`, so the trail must carry a
   move's genesis with the old space whether or not a `succeed` names it.
   Otherwise a returning member cannot find the move.

## Questions for the author

1. Condition 2: "some valid `succeed`" in place of "each" (finding 2)?
2. D175: a suite move is written from the space the device holds even if
   an old-suite `succeed` has ended it meanwhile (finding 3)?
3. M1's closing: "ends" rather than "voids what is outside the cut"
   (finding 4)?
4. M3: count only successions a device follows on its own (finding 1)?
