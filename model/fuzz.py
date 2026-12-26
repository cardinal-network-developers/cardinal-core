"""Random histories, checked against properties the rules must keep
whatever happens.

    python3 model/fuzz.py [identity-cases] [space-cases] [seed] [web-cases] [honest-cases]
                          [suite-cases]
    python3 model/fuzz.py --digest [cases] [seed]

Identity histories mix honest work with a thief who steals the phrase or a
device and writes with old parents, guardians who confirm late, twice, from
stolen devices, or under replaced policies, recoveries under any policy,
keys added twice at different powers, thresholds that are not a majority,
decisions with extra ops, and policies without guardians and their
controllers.
Honest identity histories have an owner whose devices may be partitioned
from each other, guardians whose software follows the chain rule
(world.may_confirm) with partial views of each other's confirmations, and
thieves who steal devices, admins, or the phrase and write anything.
Guardian webs are worlds of identities that guard each other (a pair with a
third guardian, a three-cycle, a mesh of four), where any of them may be
stolen from, contested, recovering or frozen while it confirms another's
decisions, and thieves confirm with stolen or freshly minted keys on old
branches of a guardian's log.
Space histories have an honest member, Ana, whose keys are never stolen:
the owner, or one of the two members of a space with no owner. Others add,
leave, name successors and write genesis ops in any order with any parents;
thieves hold other members' keys and write as them with old parents and old
heads; a stranger who was never a member does the same; devices are removed
in identity logs; keep ops; a member who becomes frozen; and a guarded
member whose phrase a thief holds, contested, and perhaps recovered.

Properties checked:

  D  determinism: the result is the same however the entries are ordered,
     and under different Python hash seeds (run in subprocesses);
  M  monotone: for a causally closed subset S1 of S, if S1 is frozen so is
     S, and a decision in effect in S1 is in effect in S or S is frozen; in
     spaces, a signature that counts in S1 counts in S, and an entry valid
     in S1 is valid in S unless it descends from a succeed whose signature
     came to count only in S;
  R  recovery: if S is not frozen, every key in effect was kept by the
     latest recovery or added after it, and every root descends from it;
  B  backdating: no valid entry by a removed key is outside the removal's
     causal past; no valid space entry descends from the end of its space;
  A  authors: every valid space entry has an author whose key counted;
  H  honest guardians: guardians following the chain rule, with an honest
     owner, never cause a freeze, whatever thieves do;
  O  honest member: a member whose keys are not stolen keeps its place and
     every entry it wrote, in the whole and in every closed subset;
  P  power: every removal in effect goes strictly down in power, except a
     root replacing itself and a recovery; a space has the one owner its
     genesis named, or none, nobody is added to a space with no owner, and
     a genesis that names its owner wrongly starts nothing;
  K  a key removed by a recovery gains nothing: every valid entry it signed
     is in the recovery's causal past, and no decision it signed descending
     from the recovery is in effect;
  E  nobody ends another's work: without one identity's space entries, no
     one else's entry becomes valid, unless that identity named a successor
     the entry descends from;
  N  nobody writes in a space before a valid entry in their causal past
     added them;
  W  a valid space entry by a key since removed was built on, or kept, by
     an entry of the same author under another key, whose signature counts;
     and a hand-on among them was kept;
  S  at most one successor stands, the smallest id the owner named in a
     valid entry; a space with no owner never ends;
  C  the cut (D146): an identity has a cut if and only if it is contested
     or frozen; for a causally closed subset S1 of S with the same applied
     recoveries, a head past the cut in S1 is past it in S; and no space
     entry whose signature counts cites a head past its author's cut.

Suite histories (suite_history) have an owner, Ana, who succeeds her space
ordinarily or by suite moves, and a forger who breaks suite 1 at a random
step (see suite_history). Devices hold the whole world or random parts of
it, have the suites 1, 2, 3 or only 1 and 2, and walk from the earliest
space as world.walk does. The honest entries alone say where a walk should
end. Checked under M1-M4 with condition 2 read as "some valid succeed"
(failures count), and, for comparison only, under the spec's "each" and
under the rules before M1-M4:

  F  the forger changes nothing: when the honest walk passes a suite move
     the device can check, the walk with everything the forger wrote is
     the same walk;
  G  after a move, a walk follows no space the forger made;
  V  two devices that hold every honest entry and different parts of what
     the forger wrote end in the same space, when a move is passed;
  U  with the same identity logs, more honest space entries never take
     away a move the walk passed;
  D  a walk is the same however the entries are ordered.

For guardian webs, D also covers the order in which identities are
evaluated, and every evaluation must terminate without the same evaluation
recurring.
"""

import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from datalog import check  # noqa: E402
import world as W  # noqa: E402
from world import (Builder, Entry, World, PROGRAMS, ancestry, evaluate_identity,  # noqa: E402
                   evaluate_space, genesis_shape, genesis_suite, is_move, may_confirm, view,
                   walk)


class Failure(Exception):
    pass


def need(cond, prop, msg):
    if not cond:
        raise Failure(f"{prop}: {msg}")


def reorder(world, rng):
    """The same entries, inserted in a different random order."""
    w = World()
    left = list(world.entries.values())
    rng.shuffle(left)
    while left:
        for e in left:
            if all(p in w.entries for p in e.parents + world.refs(e)):
                w.put(e, world._kind[e.log])
                left.remove(e)
                break
    return w


def closed_subset(world, rng, must):
    pick = [x for x in world.entries if rng.random() < 0.5]
    return world.closure(pick + must)


def anc_of(world, log):
    return ancestry({x: e for x, e in world.entries.items() if e.log == log})


# ------------------------------------------------------------ identity

def identity_history(rng):
    b = Builder()
    gs = ("G1", "G2", "G3")
    for g in gs:
        b.identity(g, "r" + g, admin="a" + g, devices=("d" + g,))
    guarded = rng.random() < 0.7
    b.identity("I", "R0", admin="A0", devices=("D0",),
               guardians=gs if guarded else (), threshold=2 if guarded else 0)
    owner = {"root": "R0", "admin": "A0", "devices": ["D0"]}
    thief = set()
    thief_entries = set()
    n = [0]
    algs_on = rng.random() < 0.5                       # keys of other algorithms
    algof = {}                                         # key -> algorithm, if not A1

    def addop(k, p):
        return ("add", k, p) + ((algof[k],) if k in algof else ())

    def nid(p):
        n[0] += 1
        return f"{p}{n[0]:03d}"

    def ilog():
        return [x for x, e in b.w.entries.items() if e.log == "I"]

    def honest_parents():
        view = [x for x in ilog() if x not in thief_entries]
        return b.heads("I", within=b.w.closure(view))

    def old_parents():
        return [rng.choice(ilog())]

    def decisions():
        return [x for x in ilog() if any(op[0] in ("recover", "policy") for op in b.w.entries[x].ops)
                and b.w.entries[x].parents]

    def policies():
        return [x for x in ilog() if any(op[0] == "policy" for op in b.w.entries[x].ops)]

    if guarded and rng.random() < 0.2:
        # the old phrase is stolen; guardians recover; later the guardians
        # agree to drop themselves, and the thief, holding the removed root,
        # acts on the policy without guardians
        thief.add("R0")
        rec = b.write("I", nid("r"), "N0", [("recover", "N0", ("A0",), "I")], ["I"])
        for g in gs[:2]:
            b.write(g, nid("c"), "r" + g, [("confirm", rec)])
        owner["root"] = "N0"
        op = ("policy", "I", (), 0) + (("N0",) if rng.random() < 0.7 else ())
        drop = b.write("I", nid("s"), "N0", [op])
        for g in gs[:2]:
            b.write(g, nid("c"), "r" + g, [("confirm", drop)])
        x = b.write("I", nid("t"), "R0", [("policy", drop, gs, 2)],
                    rng.choice([[drop], b.heads("I")]))
        thief_entries.add(x)

    for _ in range(rng.randint(6, 20)):
        if algs_on and rng.random() < 0.15:
            alg_action(b, rng, "I", nid, owner, thief, thief_entries, algof, honest_parents,
                       old_parents, gs)
            continue
        a = rng.random()
        if a < 0.08:                                   # owner adds a device
            if rng.random() < 0.15:                    # or names a key a second time
                k = rng.choice(owner["devices"] + [owner["admin"]])
                b.write("I", nid("e"), owner["root"] if rng.random() < 0.5 else owner["admin"],
                        [addop(k, rng.choice([1, 2]))],
                        honest_parents() if rng.random() < 0.6 else old_parents())
                continue
            d = nid("D")
            owner["devices"].append(d)
            b.write("I", nid("e"), owner["admin"], [("add", d, 1)], honest_parents())
        elif a < 0.14:                                 # owner removes a device
            d = rng.choice(owner["devices"])
            b.write("I", nid("e"), owner["admin"], [("rem", d)], honest_parents())
        elif a < 0.20:                                 # owner replaces the root
            r = nid("R")
            b.write("I", nid("e"), owner["root"], [("add", r, 3), ("rem", owner["root"])],
                    honest_parents())
            owner["root"] = r
        elif a < 0.26:                                 # owner changes guardians
            pol = rng.choice(policies())
            new = tuple(rng.sample(gs, rng.randint(0, 3)))
            t = len(new) // 2 + 1 if new else 0
            if new and rng.random() < 0.15:            # a threshold that is no majority
                t = rng.choice([0, len(new) // 2, len(new) + 1])
            op = ("policy", pol, new, t)
            if not new and rng.random() < 0.8:         # names the root that controls it
                op += (owner["root"],)
            b.write("I", nid("s"), owner["root"] if rng.random() < 0.5 else owner["admin"],
                    [op], honest_parents())
        elif a < 0.29:                                 # something is stolen
            thief.add(rng.choice(["R0", "R0", owner["root"], owner["admin"],
                                  rng.choice(owner["devices"])]))
        elif a < 0.32:                                 # an admin removes an admin
            if "A1" not in owner["devices"] and rng.random() < 0.5:
                b.write("I", nid("e"), owner["admin"], [("add", "A1", 2)], honest_parents())
                owner["devices"].append("A1")
            else:
                k = rng.choice(sorted(thief | {owner["admin"]}))
                b.write("I", nid("t"), k, [("rem", rng.choice(["A0", "A1"]))],
                        old_parents() if rng.random() < 0.5 else b.heads("I"))
        elif a < 0.52 and thief:                       # the thief writes, backdated
            k = rng.choice(sorted(thief))
            x = nid("t")
            kind = rng.random()
            if kind < 0.35 or k.startswith(("R", "T")) and kind < 0.6:
                r = nid("T")
                thief.add(r)
                ops = [("add", r, 3), ("rem", k)]
            elif kind < 0.5:
                ops = [("rem", rng.choice([owner["admin"]] + owner["devices"]))]
            elif kind < 0.7:
                t = nid("K")
                thief.add(t)
                ops = [("add", t, rng.choice([1, 2]))]
            elif kind < 0.78:
                pol = rng.choice(policies())
                ops = [("policy", pol, ("X1", "X2", "X3"), 2)]
            elif kind < 0.85:                          # drop guardians, controlling it
                pol = rng.choice(policies())
                ops = [("policy", pol, (), 0, k)]
            elif kind < 0.92:                          # name a key again, at another power
                ops = [addop(rng.choice([owner["admin"]] + owner["devices"] + sorted(thief)),
                             rng.choice([1, 2]))]
            else:
                ops = [("sek",)]
            if rng.random() < 0.1:                     # not written as its table says
                ops[0] = ("misshapen", ops[0])
            b.write("I", x, k, ops, old_parents() if rng.random() < 0.7 else b.heads("I"))
            thief_entries.add(x)
        elif a < 0.64:                                 # someone starts a recovery
            nroot = nid("N")
            keep = tuple(k for k in [owner["admin"]] + owner["devices"] if rng.random() < 0.5)
            if algs_on and thief and rng.random() < 0.2:   # keeps a key it should not
                keep += (rng.choice(sorted(thief)),)
            pol = rng.choice(policies())
            par = honest_parents() if rng.random() < 0.7 else old_parents()
            ops = [("recover", nroot, keep, pol)]
            if rng.random() < 0.05:                    # without its link or recovery key
                ops = [("misshapen", ops[0])]
            if rng.random() < 0.1:                     # a decision with company
                ops.append(rng.choice([("add", nid("K"), 1), ("recover", nid("N"), (), pol)]))
            b.write("I", nid("r"), nroot, ops, par)
            if rng.random() < 0.6:
                owner["root"] = nroot
        elif a < 0.92 and decisions():                 # a guardian confirms
            g = rng.choice(gs)
            ds = decisions()
            d = rng.choice(ds[-3:] if rng.random() < 0.7 else ds)
            # mostly the guardian's root; a device or admin key's counts for nothing
            signer = "r" + g if rng.random() < 0.8 else rng.choice(["a" + g, "d" + g])
            glog = [x for x, e in b.w.entries.items() if e.log == g]
            par = b.heads(g) if rng.random() < 0.7 else [rng.choice(glog)]
            b.write(g, nid("c"), signer, [("confirm", d)], par)
        elif a < 0.96:                                 # a guardian loses a device
            g = rng.choice(gs)
            b.write(g, nid("g"), "a" + g, [("rem", "d" + g)])
        else:
            b.write("I", nid("k"), owner["admin"], [("sek",)], honest_parents())
    b.thief = thief
    return b


def alg_action(b, rng, log, nid, owner, thief, bad, algof, honest_parents, old_parents, gs):
    """Keys of other algorithms (D183): the owner adds keys of a newer one,
    A2, and writes with them; a thief names keys of A9, an algorithm it made
    up, or of A2, from any key it holds, with any parents, and then writes
    with them as with any key it holds; a guardian adds a key of A2 to its own log, so
    that what it confirms later comes from a log a device may hold."""
    c = rng.random()
    if c < 0.35:                                       # the owner adds a newer key
        u = nid("U")
        algof[u] = "A2"
        signer = owner.get("admin") or owner["devices"][0]
        b.write(log, nid("e"), signer, [("add", u, rng.choice([1, 2]), "A2")],
                honest_parents())
        owner["devices"].append(u)
    elif c < 0.5:                                      # and writes with it
        mine = [k for k in owner["devices"] if algof.get(k) == "A2"]
        if not mine:
            return
        u = rng.choice(mine)
        ops = rng.choice([[("add", nid("D"), 1)], [("rem", rng.choice(owner["devices"]))],
                          [("sek",)], [("spacekey", u, "S2")]])
        b.write(log, nid("e"), u, ops, honest_parents())
    elif c < 0.85 and thief:                           # a thief names a made-up algorithm
        k = rng.choice(sorted(thief))                  # or a real newer one
        u = nid("X")
        algof[u] = "A9" if rng.random() < 0.6 else "A2"
        x = b.write(log, nid("t"), k, [("add", u, rng.choice([1, 2]), algof[u])],
                    old_parents() if rng.random() < 0.6 else b.heads(log))
        thief.add(u)
        bad.add(x)
    elif gs:                                           # a guardian adds a newer key
        g = rng.choice(gs)
        u = nid("u" + g)
        b.write(g, nid("g"), "a" + g, [("add", u, 1, "A2")])


LACKS = frozenset({"A1"})                              # a device with only the base's
HAS2 = frozenset({"A1", "A2"})                         # one that also has A2
ALG_KEYS = ("valid", "in_effect", "effective", "effective_at", "root_eff", "current_key",
            "frozen", "contested", "cut", "past_cut", "removed_at", "kpow", "applied")


def algs_of(w, ident):
    """Each key's algorithm, from the add_keys of its log."""
    out = {}
    for e in w.entries.values():
        if e.log == ident:
            for op in e.ops:
                if op[0] == "add" and op[2] < 3:
                    out[op[1]] = W.key_alg(op)
    return out


def hold_reason(w, ident, ids, algs, depth=0):
    """T: why a device lacking `algs` may hold the log, as a device that has
    every algorithm sees it, or None."""
    ids = frozenset(ids)
    full = evaluate_identity(w, ident, ids)
    lack = {k for k, a in algs_of(w, ident).items() if a not in algs}
    valid = {x for (x,) in full["valid"]}
    for x in valid:
        if any(op[0] == "add" and op[1] in lack for op in w.entries[x].ops):
            return f"valid {x} adds a key of an algorithm it lacks"
    for (d,) in full["applied"]:
        if any(op[0] == "recover" and set(op[2]) & lack for op in w.entries[d].ops):
            return f"recovery {d} keeps a key of an algorithm it lacks"
    for (d,) in full["in_effect"]:
        if w.entries[d].signer in lack:
            return f"decision {d} in effect is signed by a key it cannot check"
    kpow = dict(full["kpow"])
    for x in ids:
        e = w.entries[x]
        if (e.log == ident and kpow.get(e.signer) == 2
                and (e.signer, x) in full["effective_at"]
                and any(op[0] == "rem" and op[1] in lack for op in e.ops)):
            return f"{x} by an admin in effect removes a key of an algorithm it lacks"
    for c in ids:
        e = w.entries[c]
        if e.log != ident and any(op[0] == "confirm" and op[1] in ids
                                  and w.entries[op[1]].log == ident for op in e.ops):
            past = w.closure([c])
            if evaluate_identity(w, e.log, past, algs)["unjudged"]:
                why = hold_reason(w, e.log, past, algs, depth + 1)
                if why:
                    return f"guardian {e.log}: {why}"
    return None


def check_algs(w, ident, rng, stats, subsets=2):
    """L and T for devices lacking A2 or A9, in the whole and in closed
    subsets, and D for them."""
    full_ids = frozenset(w.entries)
    for algs in (LACKS, HAS2):
        name = "lacks A2" if algs == LACKS else "has A2"
        sets = [full_ids] + [closed_subset(w, rng, [ident]) for _ in range(subsets)]
        for n, ids in enumerate(sets):
            r = evaluate_identity(w, ident, ids, algs)
            full = evaluate_identity(w, ident, ids)
            where = "whole" if n == 0 else "subset"
            if r["unjudged"]:
                why = hold_reason(w, ident, ids, algs)
                need(why is not None, "T", f"{name}, {where}: held with no reason a device "
                     "with the algorithm sees")
                stats["alg_held"] += 1
            else:
                for k in ALG_KEYS:
                    need(r[k] == full[k], "L", f"{name}, {where}: {k} differs: "
                         f"{sorted(r[k] ^ full[k]) if isinstance(r[k], set) else r[k]}")
                stats["alg_judged"] += 1
                if any(a not in algs for a in algs_of(w, ident).values()):
                    stats["alg_judged_unknown"] += 1
        w2 = reorder(w, rng)
        r2 = evaluate_identity(w2, ident, frozenset(w2.entries), algs)
        r = evaluate_identity(w, ident, full_ids, algs)
        need(r["unjudged"] == r2["unjudged"], "D", f"{name}: unjudged differs with entry order")
        for k in ALG_KEYS:
            need(r[k] == r2[k], "D", f"{name}: {k} differs with entry order")


def check_forged(b, rng, stats):
    """Signatures a device cannot check. A forger who does not hold U, a key
    of A2 named in the log, writes entries whose signature records name U.
    A device with A2 rejects them; one without keeps them as signing
    nothing, and never builds on them. With `stolen` the forger also holds
    the private keys the thief stole, so its add_keys of them carry good
    proofs; otherwise it adds only keys of A2, whose proofs that device
    cannot check either. L: the device without A2 holds the log or judges
    every entry both devices hold as the device with A2 does."""
    w = b.w
    algof = algs_of(w, "I")
    us = sorted(k for k, a in algof.items() if a == "A2")
    if not us:
        return
    honest = frozenset(w.entries)
    anc = anc_of(w, "I")
    thief = sorted(getattr(b, "thief", ()))
    stolen = bool(thief) and rng.random() < 0.5
    forged = []
    for _ in range(rng.randint(1, 3)):
        u = rng.choice(us)
        named = [x for x, e in w.entries.items() if e.log == "I" and any(
            op[0] == "add" and op[1] == u for op in e.ops)]
        after = [x for x, e in w.entries.items() if e.log == "I"
                 and any(n == x or n in anc.get(x, ()) for n in named)]
        par = [rng.choice(after)]
        c = rng.random()
        if c < 0.3:
            ops = [("add", rng.choice(us), rng.choice([1, 2]), "A2")]
        elif c < 0.45:
            ops = [("add", f"F{len(forged)}{rng.randint(0, 999)}", rng.choice([1, 2]), "A2")]
        elif c < 0.7 and stolen:
            k = rng.choice(thief)
            ops = [("add", k, rng.choice([1, 2])) + ((algof[k],) if k in algof else ())]
        elif c < 0.8:
            ops = [("rem", rng.choice(sorted(algof)))]
        elif c < 0.9:
            ops = [("policy", "I", ("G1", "G2"), 2)]
        else:
            ops = [("sek",)]
        x = f"forged{len(forged)}"
        b.w.put(Entry(x, "I", tuple(par), u, tuple(ops)), "identity")
        forged.append(x)
        anc = anc_of(w, "I")
    lacking = evaluate_identity(w, "I", frozenset(w.entries), LACKS)
    has = evaluate_identity(w, "I", honest, HAS2)
    stats["forged"] += len(forged)
    if lacking["unjudged"] or has["unjudged"]:
        stats["forged_held"] += 1
        return
    # entries both hold, and keys the honest entries name
    common = honest | {op[1] for x in honest for op in w.entries[x].ops
                       if w.entries[x].log == "I" and op[0] in ("add", "recover")}
    diff = []
    # a key of A2 may have another power to each: that concerns only that
    # key, which is in effect on neither, or the device without A2 holds
    common -= {k for k, a in algof.items() if a not in LACKS}
    for k in ("valid", "in_effect", "effective", "root_eff", "kpow", "removed_at"):
        def mine(r):
            return {t for t in r[k] if all(not isinstance(v, str) or v in common for v in t)}
        if mine(lacking) != mine(has):
            diff.append(k)
    for k in ("frozen", "contested"):
        if lacking[k] != has[k]:
            diff.append(k)
    if not diff:
        stats["forged_same"] += 1
    elif stolen:
        stats["forged_diverged_stolen"] += 1
    else:
        need(False, "L", f"forged entries {forged} change {diff} for a device lacking A2")


def alg_history(rng):
    """Keys of algorithms a device may lack, where they matter most: an
    owner who adds keys of A2 and writes with them, thieves who name keys of
    A2 or of A9, made up, from stolen keys before and after their removal,
    and write with them, proposing changes of guardians among the rest;
    removals that keep or leave out what the thief wrote; recoveries that
    keep keys of either; guardians who confirm whatever is proposed, some
    of whom add keys of A2 to their own logs."""
    b = Builder()
    gs = ("G1", "G2", "G3")
    for g in gs:
        b.identity(g, "r" + g, admin="a" + g, devices=("d" + g,))
    guarded = rng.random() < 0.8
    b.identity("I", "R0", admin="A0", devices=("D0",),
               guardians=gs if guarded else (), threshold=2 if guarded else 0)
    b.write("I", "a1", "R0", [("add", "A1", 2)])
    algof, thief, bad = {}, set(), set()
    owner = ["A0", "A1", "D0"]
    n = [0]

    def nid(p):
        n[0] += 1
        return f"{p}{n[0]:03d}"

    def ilog():
        return [x for x, e in b.w.entries.items() if e.log == "I"]

    def honest():
        return b.heads("I", within=b.w.closure([x for x in ilog() if x not in bad]))

    def anyp():
        return [rng.choice(ilog())] if rng.random() < 0.5 else list(b.heads("I"))

    def decisions():
        return [x for x in ilog() if b.w.entries[x].parents and any(
            op[0] in ("recover", "policy") for op in b.w.entries[x].ops)]

    root = "R0"
    # so that one reason to hold does not hide the others: only some
    # histories have an owner, or guardians, with keys of A2
    owner_a2, guardian_a2 = rng.random() < 0.5, rng.random() < 0.3
    for _ in range(rng.randint(8, 20)):
        c = rng.random()
        if c < 0.12 and not owner_a2:
            c = 0.21 + rng.random() * 0.71
        if c >= 0.92 and not guardian_a2:
            c = rng.random() * 0.92
        if c < 0.12:                                   # the owner adds a key of A2
            u = nid("U")
            algof[u] = "A2"
            b.write("I", nid("e"), rng.choice(["A0", root]),
                    [("add", u, rng.choice([1, 2]), "A2")], honest())
            owner.append(u)
        elif c < 0.2:                                  # and writes with it
            us = [k for k in owner if k in algof]
            if us:
                u = rng.choice(us)
                ops = rng.choice([[("add", nid("D"), 1)], [("rem", rng.choice(owner))],
                                  [("sek",)], [("spacekey", u, "S2")],
                                  [("policy", "I", gs[:2], 2)]])
                x = b.write("I", nid("e"), u, ops, honest())
        elif c < 0.28:                                 # something is stolen
            thief.add(rng.choice(owner + [root]))
        elif c < 0.45 and thief:                       # a thief names a key of A9 or A2
            k = rng.choice(sorted(thief))
            u = nid("X")
            algof[u] = rng.choice(["A9", "A9", "A2"])
            x = b.write("I", nid("t"), k, [("add", u, rng.choice([1, 2]), algof[u])], anyp())
            bad.add(x)
            thief.add(u)
        elif c < 0.58 and thief:                       # and writes with any key it holds
            k = rng.choice(sorted(thief))
            ops = rng.choice([[("add", nid("K"), rng.choice([1, 2]))],
                              [("rem", rng.choice(owner))], [("sek",)],
                              [("policy", rng.choice(["I", "I"] + decisions()),
                                rng.choice([gs, gs, gs[:1], ()]), 1 if rng.random() < 0.2 else 2)],
                              [("spacekey", k, "S2")]])
            if ops[0][0] == "policy" and not ops[0][2]:
                ops = [("policy", ops[0][1], (), 0, k)]
            x = b.write("I", nid("t"), k, ops, anyp() if rng.random() < 0.6 else b.heads("I"))
            bad.add(x)
        elif c < 0.68 and thief:                       # the owner removes a stolen key
            k = rng.choice(sorted(thief))
            if k == root:
                continue
            signer = root if k in ("A0", "A1") or rng.random() < 0.5 else "A0"
            # leave out what the thief wrote, or keep it all
            x = b.write("I", nid("e"), signer, [("rem", k)],
                        honest() if rng.random() < 0.7 else b.heads("I"))
            if k in owner:
                owner.remove(k)
        elif c < 0.76:                                 # a recovery, keeping what it likes
            nroot = nid("N")
            keep = tuple(k for k in owner + sorted(algof) if rng.random() < 0.3)
            b.write("I", nid("r"), nroot, [("recover", nroot, keep, "I")],
                    honest() if rng.random() < 0.6 else anyp())
            if rng.random() < 0.6:
                root = nroot
        elif c < 0.92 and decisions():                 # guardians confirm, mostly
            ds = decisions()                           # what was proposed last
            d = rng.choice(ds[-2:] if rng.random() < 0.7 else ds)
            for g in rng.sample(gs, rng.choice([1, 2, 2])):
                b.write(g, nid("c"), "r" + g, [("confirm", d)])
        else:                                          # a guardian adds a key of A2
            g = rng.choice(gs)
            b.write(g, nid("g"), "a" + g, [("add", nid("u" + g), 1, "A2")])
    # at the end, keys of other algorithms write on what they see: if one
    # came into effect, by its add_key or by a recovery's keep, this counts
    for u in sorted(algof):
        if rng.random() < 0.6:
            ops = rng.choice([[("add", nid("D"), 1)], [("rem", rng.choice(owner))],
                              [("spacekey", u, "S2")], [("sek",)]])
            x = b.write("I", nid("t" if u in thief else "e"), u, ops, b.heads("I"))
            if u in thief:
                bad.add(x)
    b.thief = thief
    return b


def check_alg_history(b, rng, stats):
    w = b.w
    r = evaluate_identity(w, "I", frozenset(w.entries))
    identity_props(w, "I", r, stats)
    check_algs(w, "I", rng, stats, subsets=3)
    check_forged(b, rng, stats)
    stats["entries"] += len(w.entries)


def cut_props(r, where):
    """C: a cut exactly when ambiguous."""
    need(r["ambiguous"] == (r["contested"] or r["frozen"]), "C",
         f"{where}: ambiguous is not contested or frozen")
    need(r["ambiguous"] == bool(r["cut"]), "C",
         f"{where}: ambiguous {r['ambiguous']}, cut {sorted(r['cut'])}")
    need(r["past_cut"] >= {(c,) for (c,) in r["cut"]}, "C", f"{where}: a cut entry is before it")


def cut_monotone(r1, r, where):
    """C: with the same recoveries applied, the cut only grows."""
    if r1["applied"] == r["applied"]:
        need(r1["past_cut"] <= r["past_cut"], "C",
             f"{where}: past the cut in a subset only: {sorted(r1['past_cut'] - r['past_cut'])}")


def identity_props(w, ident, r, stats):
    """R, B and C for one identity, given its result r over the whole world."""
    anc = anc_of(w, ident)
    cut_props(r, ident)

    def ae(x, y):
        return x == y or x in anc[y]

    # R
    recs = [d for (d,) in r["in_effect"] if any(op[0] == "recover" for op in w.entries[d].ops)]
    if recs and not r["frozen"]:
        last = [d for d in recs if all(ae(o, d) for o in recs)]
        need(len(last) == 1, "R", f"recoveries in effect do not form a chain: {recs}")
        d = last[0]
        rop = next(op for op in w.entries[d].ops if op[0] == "recover")
        for (k,) in r["effective"]:
            added_after = any(ae(d, e) for (kk, e) in r["key_added"] if kk == k)
            need(k in rop[2] or added_after, "R", f"{k} in effect but neither kept nor added after {d}")
        for (root,) in r["root_eff"]:
            ok = root == rop[1] or any(
                ae(d, y) and any(op[0] == "add" and op[1] == root for op in w.entries[y].ops)
                for y in anc)
            need(ok, "R", f"root {root} does not descend from recovery {d}")
        stats["recovered"] += 1

    # P: removals in effect go strictly down
    kpow = dict(r["kpow"])
    rec_entries = {x for x, e in w.entries.items()
                   if e.log == ident and any(op[0] == "recover" for op in e.ops)}
    for (k, y) in r["removal"]:
        if y in rec_entries:
            continue
        s = w.entries[y].signer
        need(kpow.get(s, 0) > kpow.get(k, 9), "P",
             f"{y} by {s} (power {kpow.get(s)}) removes {k} (power {kpow.get(k)})")
    for (x,) in r["valid"]:
        e = w.entries[x]
        for op in e.ops:
            if op[0] == "rem" and op[1] != e.signer and op[1] in kpow:
                need(kpow.get(e.signer, 0) > kpow[op[1]], "P",
                     f"valid {x} by {e.signer} removes {op[1]} of equal or higher power")

    # K: a key removed by a recovery gains nothing
    applied = {d for (d,) in r["applied"]}
    for (d, k) in r["rec_removes"]:
        if d not in applied:
            continue
        for (x,) in r["valid"]:
            if w.entries[x].signer == k:
                need(ae(x, d), "K", f"{x} by {k}, removed by {d}, is valid outside its past")
        if not r["frozen"]:
            # a change under a policy with guardians is only proposed by its
            # signer; the guardians decide it. Any other decision counts.
            guarded = {x for (x,) in r["in_effect"] if any(
                op[0] == "policy" and op[1] is not None and w.entries[op[1]].ops and any(
                    o[0] == "policy" and o[2] for o in w.entries[op[1]].ops)
                for op in w.entries[x].ops)}
            for (x,) in r["in_effect"]:
                if w.entries[x].signer == k and ae(d, x) and x != d and x not in guarded:
                    need(False, "K", f"decision {x} by {k}, removed by {d}, is in effect")

    # B
    removals = {}
    for (k, h) in r["removed_at"]:
        removals.setdefault(k, set()).add(h)
    for (x,) in r["valid"]:
        k = w.entries[x].signer
        if k in removals:
            # removed_at(K,H) holds for every H at or after a removal; the
            # entry must not be one of them
            need(x not in removals[k], "B", f"{x} by {k} is valid after {k}'s removal")


def check_identity(b, rng, stats):
    w = b.w
    full = frozenset(w.entries)
    r = evaluate_identity(w, "I", full)

    # D
    w2 = reorder(w, rng)
    r2 = evaluate_identity(w2, "I", frozenset(w2.entries))
    for k in ("valid", "in_effect", "effective", "root_eff", "current_key", "frozen", "contested",
              "cut", "past_cut"):
        need(r[k] == r2[k], "D", f"{k} differs with entry order")

    # M
    for _ in range(2):
        s1 = closed_subset(w, rng, ["I"])
        r1 = evaluate_identity(w, "I", s1)
        need(not r1["frozen"] or r["frozen"], "M", "frozen in a subset but not in the whole")
        for (d,) in r1["in_effect"]:
            need((d,) in r["in_effect"] or r["frozen"], "M", f"{d} in effect in a subset only")
        cut_props(r1, "subset")
        cut_monotone(r1, r, "I")
        stats["subsets"] += 1

    identity_props(w, "I", r, stats)
    check_algs(w, "I", rng, stats)

    stats["frozen"] += r["frozen"]
    stats["contested"] += r["contested"]
    stats["entries"] += len(w.entries)


# ------------------------------------------------------------ honest guardians

def honest_identity_history(rng):
    """An honest owner, guardians whose software follows the chain rule, and
    thieves. The owner's devices may not see each other's latest entries, so
    the owner can propose decisions concurrently. Guardians see a random part
    of each other's confirmations, and all of their own."""
    b = Builder()
    n = rng.choice([3, 4, 5])
    gs = tuple(f"G{i}" for i in range(1, n + 1))
    for g in gs:
        b.identity(g, "r" + g, admin="a" + g, devices=("d" + g,))
    b.identity("I", "R0", admin="A0", devices=("D0",), guardians=gs, threshold=n // 2 + 1)
    owner = {"roots": ["R0"], "admin": "A0", "devices": ["D0"]}
    thief, bad, mine = set(), set(), []
    k = [0]
    algs_on = rng.random() < 0.5
    algof = {}

    def nid(p):
        k[0] += 1
        return f"{p}{k[0]:03d}"

    def ilog():
        return [x for x, e in b.w.entries.items() if e.log == "I"]

    def honest(partial=True):
        view = [x for x in ilog() if x not in bad]
        if partial and rng.random() < 0.4:             # a device that is behind
            view = [x for x in view if rng.random() < 0.6]
        return b.w.closure(view + ["I"])

    def parents(within):
        return b.heads("I", within=within)

    def current_root():
        r = b.ident("I", honest(partial=False) | frozenset(
            x for x, e in b.w.entries.items() if e.log != "I"))
        live = [x for (x,) in r["root_eff"] if x in owner["roots"]]
        return rng.choice(sorted(live)) if live else None

    def current_policy(view):
        r = b.ident("I", view | frozenset(x for x, e in b.w.entries.items() if e.log != "I"))
        ps = sorted(p for (p,) in r["current_policy"])
        return rng.choice(ps) if ps else "I"

    for _ in range(rng.randint(8, 24)):
        if algs_on and rng.random() < 0.12:
            alg_action(b, rng, "I", nid, owner, thief, bad, algof,
                       lambda: parents(honest()), lambda: [rng.choice(ilog())], ())
            continue
        a = rng.random()
        if a < 0.08:                                   # owner adds a device
            d = nid("D")
            owner["devices"].append(d)
            b.write("I", nid("e"), owner["admin"], [("add", d, 1)], parents(honest()))
        elif a < 0.12:                                 # owner removes a device
            d = rng.choice(owner["devices"])
            b.write("I", nid("e"), owner["admin"], [("rem", d)], parents(honest()))
        elif a < 0.16:                                 # owner replaces the root
            r = current_root()
            if r:
                nr = nid("R")
                b.write("I", nid("e"), r, [("add", nr, 3), ("rem", r)],
                        parents(honest(partial=False)))
                owner["roots"].append(nr)
        elif a < 0.26:                                 # owner proposes new guardians
            view = honest()
            new = tuple(sorted(rng.sample(gs, rng.randint(1, n))))
            x = nid("s")
            b.write("I", x, rng.choice([owner["admin"]] + owner["devices"]),
                    [("policy", current_policy(view), new, len(new) // 2 + 1)], parents(view))
            mine.append(x)
        elif a < 0.38:                                 # owner asks for a recovery
            view = honest()
            pol = current_policy(view)
            if rng.random() < 0.5:
                # leave out changes of that policy that are not yet approved
                r = b.ident("I", view | frozenset(
                    x for x, e in b.w.entries.items() if e.log != "I"))
                approved = {d for (d,) in r["in_effect"]}
                pending = [x for x in view if x not in approved and any(
                    op[0] == "policy" and op[1] == pol for op in b.w.entries[x].ops)]
                anc = anc_of(b.w, "I")
                view = frozenset(x for x in view if not any(
                    p == x or p in anc[x] for p in pending))
            nroot = nid("N")
            keep = tuple(kk for kk in [owner["admin"]] + owner["devices"] if rng.random() < 0.5)
            x = nid("r")
            b.write("I", x, nroot, [("recover", nroot, keep, pol)], parents(view))
            mine.append(x)
            owner["roots"].append(nroot)
        elif a < 0.44:                                 # something is stolen
            thief.add(rng.choice(["R0", owner["admin"], rng.choice(owner["devices"])]
                                 + owner["roots"][-1:]))
        elif a < 0.58 and thief:                       # the thief writes anything
            kk = rng.choice(sorted(thief))
            c = rng.random()
            pol = rng.choice([x for x in ilog() if any(
                op[0] == "policy" for op in b.w.entries[x].ops)])
            if c < 0.25:
                t = nid("T")
                thief.add(t)
                ops = [("add", t, 3), ("rem", kk)]
            elif c < 0.45:
                t = nid("K")
                thief.add(t)
                ops = [("add", t, rng.choice([1, 2]))]
            elif c < 0.6:
                ops = [("rem", rng.choice([owner["admin"]] + owner["devices"]))]
            elif c < 0.75:
                ops = [("policy", pol, gs[:1], 1)]
            elif c < 0.9:
                t = nid("T")
                thief.add(t)
                b.write("I", nid("t"), t, [("recover", t, (), pol)],
                        rng.choice([[rng.choice(ilog())], b.heads("I")]))
                continue
            else:
                ops = [("sek",)]
            x = nid("t")
            b.write("I", x, kk, ops, [rng.choice(ilog())] if rng.random() < 0.7 else b.heads("I"))
            bad.add(x)
        elif mine:                                     # a guardian considers a decision
            g = rng.choice(gs)
            d = rng.choice(mine[-4:] if rng.random() < 0.7 else mine)
            view = b.w.closure([x for x in b.w.entries if rng.random() < 0.6]
                               + [x for x, e in b.w.entries.items() if e.log == g])
            if may_confirm(b.w, view, g, d):
                b.write(g, nid("c"), "r" + g, [("confirm", d)], b.heads(g))
    return b


def check_honest(b, rng, stats):
    w = b.w
    r = evaluate_identity(w, "I", frozenset(w.entries))
    need(not r["frozen"], "H", "guardians following the chain rule froze the identity")
    w2 = reorder(w, rng)
    r2 = evaluate_identity(w2, "I", frozenset(w2.entries))
    for k in ("valid", "in_effect", "effective", "root_eff", "current_key", "frozen", "contested",
              "cut", "past_cut"):
        need(r[k] == r2[k], "D", f"{k} differs with entry order")
    s1 = closed_subset(w, rng, ["I"])
    r1 = evaluate_identity(w, "I", s1)
    need(not r1["frozen"], "H", "frozen in a subset")
    for (d,) in r1["in_effect"]:
        need((d,) in r["in_effect"], "M", f"{d} in effect in a subset only")
    cut_monotone(r1, r, "I")
    identity_props(w, "I", r, stats)
    check_algs(w, "I", rng, stats, subsets=1)
    stats["entries"] += len(w.entries)
    stats["decided"] += len(r["in_effect"])
    stats["contested"] += r["contested"]


# ------------------------------------------------------------ guardian webs

TOPOLOGIES = {
    # identity -> its guardians; every one is also an identity in the world
    "pair": {"A": ("B", "G"), "B": ("A", "G"), "G": ()},
    "cycle": {"A": ("B", "C"), "B": ("C", "A"), "C": ("A", "B")},
    "mesh": {"A": ("B", "C", "D"), "B": ("A", "C", "D"),
             "C": ("A", "B", "D"), "D": ("A", "B", "C")},
}


def guardian_web(rng):
    """Identities that guard each other. Each one may be stolen from,
    contested, recovering or frozen while it confirms another's decisions,
    and thieves holding a guardian's keys confirm with old parents, or mint a
    key on an old branch of the guardian's log and confirm with it."""
    b = Builder()
    topo = TOPOLOGIES[rng.choice(sorted(TOPOLOGIES))]
    names = sorted(topo)
    for x in names:
        gs = topo[x]
        b.identity(x, "R" + x, admin="A" + x, devices=("D" + x,),
                   guardians=gs, threshold=len(gs) // 2 + 1 if gs else 0)
    owner = {x: {"root": "R" + x, "admin": "A" + x, "devices": ["D" + x]} for x in names}
    thief = {x: set() for x in names}
    bad = set()                                         # entries a thief wrote
    n = [0]

    def nid(p):
        n[0] += 1
        return f"{p}{n[0]:03d}"

    def log(x):
        return [e for e, v in b.w.entries.items() if v.log == x]

    def honest(x):
        return b.heads(x, within=b.w.closure([e for e in log(x) if e not in bad]))

    def old(x):
        return [rng.choice(log(x))]

    def decisions(x):
        return [e for e in log(x) if b.w.entries[e].parents and any(
            op[0] in ("recover", "policy") for op in b.w.entries[e].ops)]

    def policies(x):
        return [e for e in log(x) if any(op[0] == "policy" for op in b.w.entries[e].ops)]

    def all_decisions():
        return [(x, d) for x in names for d in decisions(x)]

    def confirm_all(x, d):
        for g in topo[x]:
            b.write(g, nid("c"), owner[g]["root"], [("confirm", d)], b.heads(g))

    # Often, start with one identity already in trouble, so that it confirms
    # others' decisions while frozen, contested or recovered.
    v = rng.choice(names)
    trouble = rng.choice(["none", "frozen", "contested", "recovered"])
    if trouble == "frozen" and topo[v]:                 # its guardians equivocate
        n1, n2 = nid("N"), nid("N")
        d1 = b.write(v, nid("r"), n1, [("recover", n1, (), v)], [v])
        d2 = b.write(v, nid("r"), n2, [("recover", n2, (), v)], [v])
        confirm_all(v, d1)
        confirm_all(v, d2)
        owner[v]["root"] = n1
    elif trouble in ("frozen", "contested"):            # a phrase thief races the owner
        r1, r2 = nid("R"), nid("T")
        b.write(v, nid("e"), "R" + v, [("add", r1, 3), ("rem", "R" + v)], [v])
        e = nid("t")
        b.write(v, e, "R" + v, [("add", r2, 3), ("rem", "R" + v)], [v])
        bad.add(e)
        thief[v].add(r2)
        owner[v]["root"] = r1
    elif trouble == "recovered" and topo[v]:
        n1 = nid("N")
        d1 = b.write(v, nid("r"), n1, [("recover", n1, ("A" + v,), v)], [v])
        confirm_all(v, d1)
        owner[v]["root"] = n1

    for _ in range(rng.randint(10, 30)):
        x = rng.choice(names)
        o = owner[x]
        a = rng.random()
        if a < 0.06:                                    # owner adds a device
            d = nid("D")
            o["devices"].append(d)
            b.write(x, nid("e"), o["admin"], [("add", d, 1)], honest(x))
        elif a < 0.10:                                  # owner removes a device
            b.write(x, nid("e"), o["admin"], [("rem", rng.choice(o["devices"]))], honest(x))
        elif a < 0.14:                                  # owner replaces the root
            r = nid("R")
            b.write(x, nid("e"), o["root"], [("add", r, 3), ("rem", o["root"])], honest(x))
            o["root"] = r
        elif a < 0.18:                                  # owner changes guardians
            others = [y for y in names if y != x]
            new = tuple(rng.sample(others, rng.randint(1, len(others))))
            b.write(x, nid("s"), rng.choice([o["root"], o["admin"]]),
                    [("policy", rng.choice(policies(x)), new, len(new) // 2 + 1)], honest(x))
        elif a < 0.26:                                  # something of x is stolen
            thief[x].add(rng.choice(["R" + x, "R" + x, o["root"], o["admin"],
                                     rng.choice(o["devices"])]))
        elif a < 0.30:                                  # a phrase thief races the owner
            r1, r2 = nid("R"), nid("T")
            b.write(x, nid("e"), o["root"], [("add", r1, 3), ("rem", o["root"])], honest(x))
            e = nid("t")
            b.write(x, e, o["root"], [("add", r2, 3), ("rem", o["root"])], old(x))
            bad.add(e)
            thief[x].add(r2)
            o["root"] = r1
        elif a < 0.40 and thief[x]:                     # the thief writes in x's log
            k = rng.choice(sorted(thief[x]))
            c = rng.random()
            roots = sorted(t for t in thief[x] if t.startswith(("R", "T", "N")))
            if c < 0.4 and roots:
                k = rng.choice(roots)
                r = nid("T")
                thief[x].add(r)
                ops = [("add", r, 3), ("rem", k)]       # root replacement: a contest
            elif c < 0.7:
                t = nid("K")
                thief[x].add(t)
                ops = [("add", t, rng.choice([1, 2]))]  # a key on an old branch
            elif c < 0.85:
                ops = [("rem", rng.choice([o["admin"]] + o["devices"]))]
            else:
                ops = [("sek",)]
            e = nid("t")
            b.write(x, e, k, ops, old(x) if rng.random() < 0.7 else b.heads(x))
            bad.add(e)
        elif a < 0.52:                                  # a recovery of x starts
            nroot = nid("N")
            keep = tuple(k for k in [o["admin"]] + o["devices"] if rng.random() < 0.5)
            par = honest(x) if rng.random() < 0.7 else old(x)
            b.write(x, nid("r"), nroot, [("recover", nroot, keep, rng.choice(policies(x)))], par)
            if rng.random() < 0.6:
                o["root"] = nroot
        elif a < 0.80 and all_decisions():              # x confirms someone's decision
            mine = [(y, d) for (y, d) in all_decisions() if y != x]
            if not mine:
                continue
            y, d = rng.choice(mine[-4:] if rng.random() < 0.7 else mine)
            if thief[x] and rng.random() < 0.4:         # with a stolen key, backdated
                k = rng.choice(sorted(thief[x]))
                b.write(x, nid("c"), k, [("confirm", d)], old(x))
            else:
                p = rng.random()                        # a device that saw only its
                par = (honest(x) if p < 0.4 else          # owner's work, saw
                       b.heads(x) if p < 0.85 else        # everything, or lagged
                       old(x))
                k = (o["root"] if rng.random() < 0.8 else
                     rng.choice([o["admin"]] + o["devices"]))
                b.write(x, nid("c"), k, [("confirm", d)], par)
        elif a < 0.88 and thief[x]:                     # mint a key, then confirm with it
            k = rng.choice(sorted(thief[x]))
            t = nid("K")
            e1 = nid("t")
            b.write(x, e1, k, [("add", t, 2)], old(x))
            bad.add(e1)
            if all_decisions():
                ys = [(y, d) for (y, d) in all_decisions() if y != x]
                if ys:
                    y, d = rng.choice(ys)
                    e2 = nid("c")
                    b.write(x, e2, t, [("confirm", d)], [e1])
                    bad.add(e2)
        else:
            b.write(x, nid("k"), o["admin"], [("sek",)], honest(x))
    return b, names


RESULT_KEYS = ("valid", "in_effect", "effective", "root_eff", "current_key", "frozen",
               "contested", "cut", "past_cut")


def fresh(world, rng):
    """A reordered copy, so nothing is cached from earlier evaluations."""
    return reorder(world, rng)


def check_guardian_web(b, names, rng, stats):
    import world as W
    w = b.w
    full = frozenset(w.entries)
    res = {x: evaluate_identity(w, x, full) for x in names}

    # D, and independence from the order identities are evaluated: each copy
    # starts with an empty cache and evaluates the identities in a new order
    for _ in range(2):
        w2 = fresh(w, rng)
        order = list(names)
        rng.shuffle(order)
        for x in order:
            r2 = evaluate_identity(w2, x, frozenset(w2.entries))
            for k in RESULT_KEYS:
                need(res[x][k] == r2[k], "D", f"{x}: {k} differs with entry or evaluation order")

    # M
    for _ in range(2):
        s1 = closed_subset(w, rng, list(names))
        for x in names:
            r1 = evaluate_identity(w, x, s1)
            need(not r1["frozen"] or res[x]["frozen"], "M", f"{x} frozen in a subset only")
            for (d,) in r1["in_effect"]:
                need((d,) in res[x]["in_effect"] or res[x]["frozen"], "M",
                     f"{x}: {d} in effect in a subset only")
            cut_props(r1, f"{x} subset")
            cut_monotone(r1, res[x], x)
        stats["subsets"] += 1

    # how often guardians confirmed while in trouble themselves
    for c, e in w.entries.items():
        if any(op[0] == "confirm" for op in e.ops):
            g = evaluate_identity(w, e.log, w.closure([c]))
            stats["conf"] += 1
            stats["conf_frozen"] += g["frozen"]
            stats["conf_contested"] += g["contested"] and not g["frozen"]
            stats["conf_recovering"] += any(
                any(op[0] == "recover" for op in w.entries[d].ops) for (d,) in g["in_effect"])

    # R, B
    for x in names:
        identity_props(w, x, res[x], stats)
        stats["frozen"] += res[x]["frozen"]
        stats["contested"] += res[x]["contested"]
    stats["entries"] += len(w.entries)
    stats["depth"] = max(stats["depth"], W.depth["max"])


# ------------------------------------------------------------ spaces

PEOPLE = ("Ana", "Ben", "Cy", "Dee", "Eve")       # Eve is added by nobody honest


def space_history(rng):
    """Ana's keys are never stolen. She owns the space, or shares one that
    has no owner with Ben. Her software is honest: it adds, writes, and may
    name a successor, after which it writes nothing more in the space."""
    b = Builder()
    contest = rng.random() < 0.3                    # Ben's phrase is stolen, later
    for p in PEOPLE:
        gs = ("Cy", "Dee", "Eve") if contest and p == "Ben" else ()
        b.identity(p, "r" + p, admin="a" + p, devices=("p" + p, "q" + p),
                   guardians=gs, threshold=2 if gs else 0)
    keys = {p: ["a" + p, "p" + p, "q" + p] for p in PEOPLE}
    ownerless = rng.random() < 0.3
    late_freeze = rng.random() < 0.35               # Dee becomes frozen, later
    stolen = []
    n = [0]
    info = {"ana": ["S"], "ana_named": [], "ownerless": ownerless,
            "deciders": [] if ownerless else ["Ana"]}

    def nid(p):
        n[0] += 1
        return f"{p}{n[0]:03d}"

    def ilog(p):
        return [x for x, e in b.w.entries.items() if e.log == p]

    def slog():
        return [x for x, e in b.w.entries.items() if e.log == "S"]

    def anyone():
        """Ops for an actor who does not follow the rules: any of them."""
        c = rng.random()
        if c < 0.25:
            return [("add_member", rng.choice(PEOPLE), rng.randint(0, 3))]
        if c < 0.45:
            t = rng.choice(["T1", "T1", "T2", "T2", "Z1", "A0"])
            return [("succeed", t, rng.choice(PEOPLE)) if rng.random() < 0.4 else ("succeed", t)]
        if c < 0.52:
            return [("leave",)]
        if c < 0.58:
            return [("start",)]
        if c < 0.66:
            return [("reach",)]
        return [("app",)]

    if rng.random() < 0.06:                         # a genesis no space can start from
        info["bad_genesis"] = True
        b.space("S", "Ana", "aAna", members=rng.choice([
            [("Ana", 3), ("Ben", 3)], [("Ana", 1), ("Ben", 3)], [("Ana", 1), ("Ben", 2)],
            [("Ben", 1)], [("Ana", 3), ("Ana", 3)]]))
    elif ownerless:
        b.space("S", "Ana", "aAna", members=[("Ana", 1), ("Ben", 1)])
    else:
        b.space("S", "Ana", "aAna")
        if late_freeze:                             # Dee adds people before freezing
            b.swrite("S", "dee", "Ana", "aAna", [("add_member", "Dee", 2)])
            info["ana"].append("dee")
            b.swrite("S", "deeadd", "Dee", "pDee", [("add_member", "Cy", 1)])
            if rng.random() < 0.7:
                b.swrite("S", "cyw", "Cy", "pCy", [("app",)])

    ana_done = False
    steps = rng.randint(6, 22)
    for step in range(steps):
        if late_freeze and step == steps // 2:
            b.write("Dee", "dee1", "rDee", [("add", "rDee1", 3), ("rem", "rDee")])
            b.write("Dee", "dee2", "rDee", [("add", "rDee2", 3), ("rem", "rDee")],
                    parents=["Dee"])
        if contest and step == steps // 3:          # Ben and a thief race
            b.write("Ben", "ben1", "rBen", [("add", "rBen1", 3), ("rem", "rBen")])
            b.write("Ben", "ben2", "rBen", [("add", "rBen2", 3), ("rem", "rBen")],
                    parents=[rng.choice([x for x in ilog("Ben") if x != "ben1"])])
            b.write("Ben", "bent", "rBen2", [("add", "xBen", 1)], parents=["ben2"])
            keys["Ben"].append("xBen")
        if contest and step == 2 * steps // 3 and rng.random() < 0.6:
            kept = tuple(k for k in keys["Ben"] if rng.random() < 0.5)
            b.write("Ben", "benrec", "nBen", [("recover", "nBen", kept, "Ben")],
                    parents=["ben1"])
            for g in ("Cy", "Dee"):
                b.write(g, nid("c"), "r" + g, [("confirm", "benrec")])
        a = rng.random()
        if a < 0.08:                                   # a device is removed
            p = rng.choice(PEOPLE[1:])
            k = rng.choice(keys[p][1:])
            par = b.heads(p) if rng.random() < 0.6 else [rng.choice(ilog(p))]
            b.write(p, nid("i"), "a" + p, [("rem", k)], par)
            continue
        if a < 0.14:                                   # a key of someone else is stolen
            p = rng.choice(PEOPLE[1:])
            stolen.append((p, rng.choice(keys[p])))
            continue
        x = nid("x")
        if a < 0.40:                                   # Ana, honestly
            if ana_done:
                continue
            c = rng.random()
            heads = b.heads("S")
            if c < 0.3 and not ownerless:
                ops = [("add_member", rng.choice(PEOPLE[1:4]), rng.randint(0, 2))]
            elif c < 0.38:
                ops = [("reach",)]
            elif c < 0.56 and step > steps // 2 and not ownerless:
                # she names a successor, and perhaps another of her devices
                # names a second one before hearing of the first
                ana_done = True
                t = rng.choice(["T1", "T2"])
                b.swrite("S", x, "Ana", rng.choice(keys["Ana"]), [("succeed", t)], heads,
                         head=b.heads("Ana")[-1])
                info["ana"].append(x)
                info["ana_named"].append((t, x))
                if rng.random() < 0.4:
                    x2, t2 = nid("x"), rng.choice(["T1", "T2"])
                    b.swrite("S", x2, "Ana", rng.choice(keys["Ana"]), [("succeed", t2)], heads,
                             head=b.heads("Ana")[-1])
                    info["ana"].append(x2)
                    info["ana_named"].append((t2, x2))
                continue
            else:
                ops = [("app",)]
            b.swrite("S", x, "Ana", rng.choice(keys["Ana"]), ops, heads,
                     head=b.heads("Ana")[-1])
            info["ana"].append(x)
            continue
        if a < 0.54 and stolen:                        # a thief, as the key's owner
            p, k = rng.choice(stolen)
            par = [rng.choice(slog())] if rng.random() < 0.7 else b.heads("S")
            b.swrite("S", x, p, k, anyone(), par, head=rng.choice(ilog(p)))
            continue
        if a < 0.60:                                   # a stranger
            par = [rng.choice(slog())] if rng.random() < 0.5 else b.heads("S")
            b.swrite("S", x, "Eve", rng.choice(keys["Eve"]), anyone(), par,
                     head=b.heads("Eve")[-1])
            continue
        who = rng.choice(PEOPLE[1:4])                  # someone else, any way
        signer = rng.choice(keys[who])
        head = rng.choice(ilog(who)) if rng.random() < 0.3 else b.heads(who)[-1]
        par = b.heads("S") if rng.random() < 0.7 else [rng.choice(slog())]
        if rng.random() < 0.12:
            mine = [e for e in slog() if b.w.entries[e].author == who]
            ops = [("keep", rng.choice(keys[who]), tuple(rng.sample(mine, min(2, len(mine)))))]
            if mine and rng.random() < 0.6:            # of a key's own entries, alone
                k = b.w.entries[rng.choice(mine)].signer
                mine = [e for e in mine if b.w.entries[e].signer == k]
                ops = [("keep", k, tuple(rng.sample(mine, min(2, len(mine)))), "alone")]
        else:
            ops = anyone()
        b.swrite("S", x, who, signer, ops, par, head=head)
    b.info = info
    return b


def space_ids(w):
    return [x for x, e in w.entries.items() if e.log == "S"]


def check_space(b, rng, stats):
    w = b.w
    ids = space_ids(w)
    info = b.info
    deciders = info["deciders"]
    r = evaluate_space(w, "S", ids)

    # D
    w2 = reorder(w, rng)
    r2 = evaluate_space(w2, "S", space_ids(w2))
    for k in ("valid", "member", "author_ok", "closed", "successor"):
        need(r[k] == r2[k], "D", f"space {k} differs with entry order")

    if info.get("bad_genesis"):
        need(not r["valid"] and not r["member"] and not r["successor"], "P",
             "a space started from a genesis that names its owner wrongly")
        stats["space_entries"] += len(ids)
        return

    anc = anc_of(w, "S")
    valid = {x for (x,) in r["valid"]}
    counts = {x for (x,) in r["author_ok"]}
    named = r["named"]                              # (who, successor, entry)

    for x in valid:
        # A
        need(x in counts, "A", f"{x} is valid without a counted author")
        # N: nobody writes before a valid entry in their past added them
        e = w.entries[x]
        need(not e.parents or any(
            y in valid and any(op[0] == "add_member" and op[1] == e.author
                               for op in w.entries[y].ops) for y in anc[x]),
            "N", f"{x} is valid, and nothing valid before it added {e.author}")
        # B: nothing valid descends from the end of the space
        for s in {s for (_, s, _) in named}:
            behind = {m for (m, s2, y) in named if s2 == s and y in anc[x]}
            need(len(behind) < len(deciders), "B", f"{x} is valid after the space ended for {s}")

    # W: a valid entry by a key since removed was built on, or kept, by an
    # entry of the same author under another key, whose signature counts
    for x in valid:
        e = w.entries[x]
        gone = {k for (k,) in evaluate_identity(w, e.author, frozenset(w.entries))["removed"]}
        if e.signer not in gone:
            continue
        saved = False
        for y in counts:
            f = w.entries[y]
            if f.author != e.author:
                continue
            if f.signer != e.signer and x in anc[y] and not any(
                    op[0] == "succeed" and len(op) > 2 for op in e.ops):
                saved = True               # a hand-on is kept, never witnessed
            for op in f.ops:
                if op[0] == "keep" and op[1] == e.signer and any(
                        t == x or (len(op) < 4 and t in anc and x in anc[t])
                        for t in op[2]):
                    saved = True
        need(saved, "W", f"{x} is valid by a removed key that nothing of its author's vouches for")

    # one owner, or none: nobody is made an owner after the genesis
    owners = {m for (m, ro) in r["member"] if ro == 3}
    need(owners == (set() if info["ownerless"] else {"Ana"}), "P", f"owners are {owners}")
    if info["ownerless"]:
        need({m for (m, ro) in r["member"]} == {"Ana", "Ben"}, "P",
             "someone was added to a space with no owner")

    # O: Ana keeps her place and everything she wrote
    def honest(res, sub):
        need(("Ana", 1 if info["ownerless"] else 3) in res["member"], "O",
             "the honest member lost her place")
        for x in info["ana"]:
            if x in sub:
                need((x,) in res["valid"], "O", f"the honest member's {x} is invalid")
    honest(r, set(ids))

    # S: only those who must name a successor choose it
    succ = {s for (s,) in r["successor"]}
    mine = {t for (t, x) in info["ana_named"]}
    need(len(succ) <= 1, "S", f"two successors stand: {succ}")
    need(succ <= mine, "S", f"{succ} stands, and the honest member never named it")
    if info["ownerless"]:
        need(not succ and not r["closed"], "S", "a space with no owner ended")
    else:
        need(succ == ({min(mine)} if mine else set()), "S",
             f"the owner named {mine}, and {succ} stands")
    for s in succ:
        for d in deciders:
            need(any(w.entries[x].author == d
                         and any(op[:2] == ("succeed", s) for op in w.entries[x].ops)
                     for x in valid), "S", f"{s} stands without a valid succeed by {d}")
    stats["succeeded"] += bool(succ)

    # M: a space only grows. In a causally closed subset, a signature that
    # counts keeps counting, and a valid entry stays valid, unless a succeed
    # behind it had a signature that came to count only in the whole
    sub = w.closure([x for x in ids if rng.random() < 0.6] + ["S"])
    r1 = evaluate_space(w, "S", sub)
    counts1 = {x for (x,) in r1["author_ok"]}
    for x in counts1:
        need(x in counts, "M", f"{x} counts in a subset only")
    for (x,) in r1["valid"]:
        if x not in valid:
            late = [y for (_, _, y) in named if y in anc[x] and y not in counts1]
            need(late, "M", f"{x} is valid in a subset only, with no late succeed behind it")
    honest(r1, sub)
    stats["subsets"] += 1

    # E: nobody's entries end another's. Without one identity's entries, no
    # one else's entry becomes valid, unless that identity named a successor
    # the entry descends from
    authors = sorted({w.entries[x].author for x in ids})
    for m in authors:
        rm = evaluate_space(w, "S", ids, void={m})
        for (x,) in rm["valid"]:
            if x in valid or w.entries[x].author == m:
                continue
            need(any(y in anc[x] for (who, _, y) in named if who == m), "E",
                 f"without {m}'s entries {x} becomes valid, and {m} ended nothing before it")
        stats["counterfactuals"] += 1

    # C: nothing counts that cites a head past its author's cut
    for x in counts:
        e = w.entries[x]
        cut = evaluate_identity(w, e.author, frozenset(w.entries))["past_cut"]
        need((e.head,) not in cut, "C", f"{x} counts, citing {e.head} past {e.author}'s cut")

    frozen = {a for a in authors if evaluate_identity(w, a, frozenset(w.entries))["frozen"]}
    stats["space_frozen"] += bool(frozen)
    stats["space_contested"] += any(
        evaluate_identity(w, a, frozenset(w.entries))["contested"] for a in authors)
    stats["space_held"] += sum(
        1 for x in ids if (w.entries[x].head,) in evaluate_identity(
            w, w.entries[x].author, frozenset(w.entries))["past_cut"])
    stats["space_valid"] += len(valid)
    stats["space_entries"] += len(ids)


# ------------------------------------------------------------ suite moves

SUITE_PEOPLE = ("Ana", "Ben", "Cy", "Mal")        # Mal is the forger's own identity

# the configurations the walks are checked under: M1-M4 with condition 2 read
# as "some valid succeed" (the change these runs recommend), M1-M4 with the
# spec's "each", and the rules before M1-M4
CONFIGS = {"M1-M4": dict(moves=True, cond2="some"),
           "M1-M4, each": dict(moves=True, cond2="each"),
           "before M1-M4": dict(moves=False, cond2="each")}


def suite_history(rng):
    """Ana owns S0, in suite 1, and Ben and Cy are its members. Ana's
    software is honest: it succeeds the space it stands in, ordinarily or by
    a suite move (to suite 2 or 3), sometimes twice at once from two
    devices, and retires devices, keeping what they did or not. At a random
    step a forger breaks suite 1: from then on it writes, in any suite 1
    space, as any key of that suite at any head, with any parents: rival
    succeeds naming spaces it made with small ids, hand-ons to its own
    identity Mal (who then moves them with his own suite 2 key), succeeds
    with old parents naming the honest successor, moves into a suite of its
    own (X), suite 1 geneses that claim to succeed a suite 2 space as Ana,
    keeps, and anything else. Honest writers never build on what the forger
    wrote (it reaches them late or never), so the honest entries alone are
    causally closed, and say what should happen."""
    b = Builder()
    for p in SUITE_PEOPLE:
        b.identity(p, "r" + p, admin="a" + p, devices=("p" + p, "q" + p))
    members = [("Ana", 3), ("Ben", 1), ("Cy", 1)]
    forger = set()
    made_by_forger = set()
    removed = set()
    n = [0]

    def nid(p):
        n[0] += 1
        return f"{p}{n[0]:03d}"

    def honest_ids():
        return [x for x in b.w.entries if x not in forger]

    def hheads(space):
        # the latest valid entries: honest software never builds on an entry
        # that does not count (spaces.md#entries-and-sealed-entries)
        hv = view(b.w, honest_ids())
        r = evaluate_space(hv, space, [x for x, e in hv.entries.items() if e.log == space])
        counts = {x for (x,) in r["valid"]}
        return b.heads(space, within=counts or set(honest_ids()))

    def spaces(pred=lambda g: True):
        return sorted(x for x, e in b.w.entries.items() if e.log == x and pred(e))

    def entries_of(space):
        return sorted(x for x, e in b.w.entries.items() if e.log == space)

    def ana_keys():
        return [k for k in ("aAna", "pAna", "qAna") if k not in removed]

    b.space("S0", "Ana", "aAna", members=members)
    steps = rng.randint(8, 20)
    broken_at = rng.randint(1, steps) if rng.random() < 0.85 else None
    for step in range(steps):
        broken = broken_at is not None and step >= broken_at
        hv = view(b.w, honest_ids())
        path, _ = walk(hv, "S0", "Ana")
        cur = path[-1]
        cur_suite = genesis_suite(b.w.entries[cur])
        a = rng.random()
        if broken and a < 0.45:
            forge(b, rng, nid, forger, made_by_forger, spaces, entries_of, path)
            continue
        if a < 0.62:                                   # a member writes
            who = rng.choice(["Ben", "Cy"])
            sp = cur if rng.random() < 0.8 else rng.choice(path)
            b.swrite(sp, nid("x"), who, rng.choice(["p" + who, "q" + who]), [("app",)],
                     hheads(sp), head=b.heads(who)[-1])
            continue
        if a < 0.78:                                   # Ana succeeds the space she is in
            heads = hheads(cur)
            for k in range(2 if rng.random() < 0.2 else 1):
                key = rng.choice(ana_keys())
                if cur_suite == "1":
                    q = rng.choice(["1", "2", "3", "2"])
                elif cur_suite == "2":
                    q = rng.choice(["2", "3"])
                else:
                    q = "3"
                t = rng.choice("CDEGHJKLMNPRSTUVWY") + f"{n[0] + 1:03d}"
                n[0] += 1
                b.space(t, "Ana", key, members=members, succeeds=cur, cut=heads, suite=q,
                        head=b.heads("Ana")[-1])
                if q == cur_suite or rng.random() < 0.8:
                    b.swrite(cur, nid("s"), "Ana", key, [("succeed", t)], heads,
                             head=b.heads("Ana")[-1])
            continue
        if a < 0.86 and len(ana_keys()) > 1:           # Ana retires a device
            k = rng.choice([x for x in ana_keys() if x != "aAna"])
            if rng.random() < 0.7:                     # and keeps what it did
                for x in honest_ids():
                    e = b.w.entries[x]
                    if e.author != "Ana" or e.signer != k:
                        continue
                    if e.log == x and len(e.ops[0]) > 1:
                        b.swrite(x, nid("k"), "Ana", "aAna", [("keep", k, (x,))], hheads(x),
                                 head=b.heads("Ana")[-1])
                    elif any(op[0] == "succeed" for op in e.ops) and rng.random() < 0.5:
                        b.swrite(e.log, nid("k"), "Ana", "aAna", [("keep", k, (x,))], [x],
                                 head=b.heads("Ana")[-1])
            b.write("Ana", nid("i"), "aAna", [("rem", k)])
            removed.add(k)
            continue
        if not broken:
            b.swrite(cur, nid("x"), "Ana", rng.choice(ana_keys()), [("reach",)], hheads(cur),
                     head=b.heads("Ana")[-1])
    b.info = {"forger": forger, "made_by_forger": made_by_forger, "broken_at": broken_at}
    return b


def forge(b, rng, nid, forger, made, spaces, entries_of, honest_path):
    """One act of the forger, who has broken suite 1."""
    def fid():
        return (rng.choice("AAAB") if rng.random() < 0.8 else "Z") + nid("")[-3:]

    def put_space(name, author, key, members, old, cut, suite):
        b.space(name, author, key, members=members, succeeds=old, cut=cut, suite=suite,
                head=rng.choice(ilog(author)))
        forger.add(name)
        made.add(name)

    def ilog(p):
        return [x for x, e in b.w.entries.items() if e.log == p]

    def write(space, author, key, ops, parents):
        x = nid("f")
        b.swrite(space, x, author, key, ops, parents, head=rng.choice(ilog(author)))
        forger.add(x)
        return x

    old_suite = spaces(lambda g: genesis_suite(g) == "1")
    y = rng.choice(old_suite)
    owner = genesis_shape(b.w.entries[y], b.w)[0] or b.w.entries[y].author
    key = rng.choice(["a", "p", "q"]) + owner
    ys = entries_of(y)
    parents = [rng.choice(ys)] if rng.random() < 0.7 else list(b.heads(y))
    cut = tuple(sorted(set(rng.sample(ys, min(len(ys), rng.randint(1, 2))))))
    c = rng.random()
    if c < 0.35:                                       # a rival of its own
        f = fid()
        put_space(f, owner, key, [(owner, 3), ("Ben", 1), ("Cy", 1)], y, cut, "1")
        write(y, owner, key, [("succeed", f)], parents)
    elif c < 0.45:                                     # handed on to Mal, who moves it
        f = fid()
        put_space(f, "Mal", "aMal", [("Mal", 3), ("Ben", 1), ("Cy", 1)], y, cut,
                  rng.choice(["1", "2"]))
        write(y, owner, key, [("succeed", f, "Mal") if rng.random() < 0.7 else ("succeed", f)],
              parents)
        if rng.random() < 0.6 and genesis_suite(b.w.entries[f]) == "1":
            put_space(fid(), "Mal", "aMal", [("Mal", 3), ("Ben", 1), ("Cy", 1)], f, (f,), "2")
    elif c < 0.55:                                     # a succeed naming the honest successor
        later = [t for t in spaces(lambda g: True)
                 if b.w.entries[t].ops[0][1:2] == (y,) and t not in made]
        if later:
            write(y, owner, key, [("succeed", rng.choice(later))], [rng.choice(ys)])
    elif c < 0.62:                                     # a "move" into its own suite X
        f = fid()
        put_space(f, owner, key, [(owner, 3), ("Ben", 1), ("Cy", 1)], y, cut, "X")
        if rng.random() < 0.5:
            write(y, owner, key, [("succeed", f)], parents)
    elif c < 0.70:                                     # a downgrade
        new = [t for t in spaces(lambda g: genesis_suite(g) in ("2", "3")) if t not in made]
        if new:
            z = rng.choice(new)
            zo = genesis_shape(b.w.entries[z], b.w)[0] or "Ana"
            put_space(fid(), zo, "a" + zo, [(zo, 3), ("Ben", 1), ("Cy", 1)], z,
                      (rng.choice(entries_of(z)),), "1")
    elif c < 0.80:                                     # keeps
        write(y, owner, key, [("keep", rng.choice(["a", "p", "q"]) + owner,
                               tuple(rng.sample(ys, min(2, len(ys)))))], parents)
    else:                                              # anything, as anyone
        who = rng.choice(["Ana", "Ben", "Cy"])
        write(y, who, rng.choice(["a", "p", "q"]) + who,
              [rng.choice([("app",), ("add_member", "Mal", 2), ("reach",)])], parents)


def passes_move(w, path, known):
    return any(is_move(w, a, b2, known) for a, b2 in zip(path, path[1:]))


def check_suites(b, rng, stats):
    W._space_cache.clear()
    W._cache.clear()
    w = b.w
    forger = b.info["forger"]
    made = b.info["made_by_forger"]
    honest = [x for x in w.entries if x not in forger]
    stats["suite_entries"] += len(w.entries)
    stats["suite_forged"] += len(forger)
    views = [(w, W.KNOWN)]
    for _ in range(3):
        hpart = honest if rng.random() < 0.5 else [x for x in honest if rng.random() < 0.6]
        fpart = [x for x in sorted(forger) if rng.random() < 0.6]
        known = W.KNOWN if rng.random() < 0.7 else frozenset({"1", "2"})
        views.append((view(w, list(hpart) + fpart + ["S0"]), known))
    for vw, known in views:
        hv = view(vw, [x for x in vw.entries if x not in forger] + ["S0"])
        for name, cfg in CONFIGS.items():
            for member in ("Ben", "Cy"):
                hw = walk(hv, "S0", member, known, **cfg)
                fw = walk(vw, "S0", member, known, **cfg)
                moved = passes_move(hv, hw[0], known)
                ok = not moved or fw == hw
                # F: with a move the device can check on the honest walk,
                # nothing the forger wrote changes where it goes
                if not ok:
                    stats["F_fail", name] += 1
                    if name == "M1-M4":
                        raise Failure(f"F: honest walk {hw}, with the forger {fw}")
                # G: after a move, nothing the forger made is followed
                for i in range(1, len(fw[0])):
                    if passes_move(vw, fw[0][:i + 1], known) and any(
                            x in made for x in fw[0][i:]):
                        stats["G_fail", name] += 1
                        if name == "M1-M4":
                            raise Failure(f"G: {fw} follows a forger's space after a move")
                        break
                stats["walks", name] += 1
                stats["moved", name] += moved
                stats["diverted", name] += fw != hw and not moved
                stats["forger_end", name] += fw[0][-1] in made
    # D: the same walk however the entries are ordered
    w2 = reorder(w, rng)
    for member in ("Ben", "Cy"):
        need(walk(w2, "S0", member, **CONFIGS["M1-M4"]) == walk(w, "S0", member,
                                                               **CONFIGS["M1-M4"]),
             "D", "a walk differs with entry order")
    # V: two devices that hold every honest entry and different parts of
    # what the forger wrote end in the same space, when a move is passed
    hall = view(w, honest + ["S0"])
    hw = walk(hall, "S0", "Ben", **CONFIGS["M1-M4"])
    if passes_move(hall, hw[0], W.KNOWN):
        ends = set()
        for _ in range(2):
            v = view(w, honest + [x for x in sorted(forger) if rng.random() < 0.5] + ["S0"])
            ends.add(walk(v, "S0", "Ben", **CONFIGS["M1-M4"]))
        need(len(ends) == 1, "V", f"devices holding the same honest entries part: {ends}")
    # U: with the same identity logs, adding honest space entries never
    # takes away a move the walk passed
    idents = [x for x, e in w.entries.items() if w._kind[e.log] == "identity"]
    h1 = view(w, idents + [x for x in honest if rng.random() < 0.5] + ["S0"])
    w1 = walk(h1, "S0", "Ben", **CONFIGS["M1-M4"])
    if passes_move(h1, w1[0], W.KNOWN):
        need(passes_move(hall, hw[0], W.KNOWN), "U",
             f"a move passed in a subset {w1} is not passed in the whole {hw}")
        stats["mono_checked"] += 1


# ------------------------------------------------------------ digests

def digest(n, seed):
    """A digest of every result, for comparing runs under different hash
    seeds."""
    import hashlib
    h = hashlib.sha256()

    def put(res):
        for k in sorted(res):
            v = res[k]
            h.update(repr((k, sorted(v) if isinstance(v, (set, frozenset)) else v)).encode())

    for i in range(n):
        rng = random.Random(seed * 1_000_003 + i)
        b = identity_history(rng)
        put(evaluate_identity(b.w, "I", frozenset(b.w.entries)))
        put(evaluate_identity(b.w, "I", frozenset(b.w.entries), LACKS))
        rng = random.Random(seed * 6_000_011 + i)
        b = alg_history(rng)
        for algs in (None, LACKS, HAS2):
            put(evaluate_identity(b.w, "I", frozenset(b.w.entries), algs))
        rng = random.Random(seed * 2_000_003 + i)
        b = space_history(rng)
        put(evaluate_space(b.w, "S", space_ids(b.w)))
        rng = random.Random(seed * 3_000_017 + i)
        b, names = guardian_web(rng)
        for x in names:
            put(evaluate_identity(b.w, x, frozenset(b.w.entries)))
        rng = random.Random(seed * 5_000_011 + i)
        b = suite_history(rng)
        for cfg in CONFIGS.values():
            h.update(repr(walk(b.w, "S0", "Ben", **cfg)).encode())
    return h.hexdigest()


def hash_seed_check(n, seed):
    import subprocess
    out = set()
    for hs in ("0", "1", "4242"):
        env = dict(os.environ, PYTHONHASHSEED=hs)
        p = subprocess.run([sys.executable, os.path.abspath(__file__), "--digest", str(n),
                            str(seed)], env=env, capture_output=True, text=True, check=True)
        out.add(p.stdout.strip())
    return len(out) == 1


def main():
    if len(sys.argv) > 1 and sys.argv[1] == "--digest":
        print(digest(int(sys.argv[2]), int(sys.argv[3])))
        return 0
    n_id = int(sys.argv[1]) if len(sys.argv) > 1 else 300
    n_sp = int(sys.argv[2]) if len(sys.argv) > 2 else 300
    seed = int(sys.argv[3]) if len(sys.argv) > 3 else 1
    n_web = int(sys.argv[4]) if len(sys.argv) > 4 else 150
    n_hon = int(sys.argv[5]) if len(sys.argv) > 5 else 300
    n_suite = int(sys.argv[6]) if len(sys.argv) > 6 else 300
    n_alg = int(sys.argv[7]) if len(sys.argv) > 7 else 300
    for name in ("identity", "space"):
        errs = check(PROGRAMS[name])
        if errs:
            print(f"{name} rules are not stratified:", *errs, sep="\n  ")
            return 1
    stats = dict(entries=0, frozen=0, contested=0, recovered=0, subsets=0,
                 space_entries=0, space_valid=0, space_frozen=0, counterfactuals=0,
                 succeeded=0, space_contested=0, space_held=0, alg_held=0, alg_judged=0,
                 alg_judged_unknown=0, forged=0, forged_held=0, forged_same=0,
                 forged_diverged_stolen=0)
    web = dict(entries=0, frozen=0, contested=0, recovered=0, subsets=0, depth=0,
               conf=0, conf_frozen=0, conf_contested=0, conf_recovering=0)
    hon = dict(entries=0, recovered=0, decided=0, contested=0, alg_held=0, alg_judged=0,
               alg_judged_unknown=0)
    failures = 0
    for i in range(n_id):
        rng = random.Random(seed * 1_000_003 + i)
        b = identity_history(rng)
        try:
            check_identity(b, rng, stats)
            check_forged(b, rng, stats)
        except Failure as f:
            failures += 1
            print(f"identity case {i}: {f}")
    for i in range(n_hon):
        rng = random.Random(seed * 4_000_037 + i)
        b = honest_identity_history(rng)
        try:
            check_honest(b, rng, hon)
        except Failure as f:
            failures += 1
            print(f"honest case {i}: {f}")
    for i in range(n_sp):
        rng = random.Random(seed * 2_000_003 + i)
        b = space_history(rng)
        try:
            check_space(b, rng, stats)
        except Failure as f:
            failures += 1
            print(f"space case {i}: {f}")
    for i in range(n_web):
        rng = random.Random(seed * 3_000_017 + i)
        b, names = guardian_web(rng)
        try:
            check_guardian_web(b, names, rng, web)
        except (Failure, AssertionError, RecursionError) as f:
            failures += 1
            print(f"guardian web case {i}: {type(f).__name__}: {f}")
    algh = dict(entries=0, recovered=0, alg_held=0, alg_judged=0, alg_judged_unknown=0,
                forged=0, forged_held=0, forged_same=0, forged_diverged_stolen=0)
    for i in range(n_alg):
        rng = random.Random(seed * 6_000_011 + i)
        b = alg_history(rng)
        try:
            check_alg_history(b, rng, algh)
        except Failure as f:
            failures += 1
            print(f"algorithm case {i}: {f}")
    from collections import Counter
    suites = Counter()
    for i in range(n_suite):
        rng = random.Random(seed * 5_000_011 + i)
        b = suite_history(rng)
        try:
            check_suites(b, rng, suites)
        except (Failure, AssertionError) as f:
            failures += 1
            print(f"suite case {i}: {type(f).__name__}: {f}")
    same = hash_seed_check(20, seed)
    if not same:
        failures += 1
        print("D: results differ between Python hash seeds")
    print(f"identity: {n_id} histories, {stats['entries']} entries, {stats['subsets']} subsets; "
          f"{stats['frozen']} frozen, {stats['contested']} contested, "
          f"{stats['recovered']} recovered")
    print(f"algorithms: identity histories {stats['alg_held']} held, {stats['alg_judged']} "
          f"judged ({stats['alg_judged_unknown']} naming an algorithm the device lacks); "
          f"honest {hon['alg_held']} held, {hon['alg_judged']} judged "
          f"({hon['alg_judged_unknown']} naming one)")
    print(f"  forged signatures: {stats['forged']} entries; {stats['forged_held']} held, "
          f"{stats['forged_same']} judged alike, {stats['forged_diverged_stolen']} judged "
          f"differently by a forger holding a stolen key")
    print(f"algorithm histories: {n_alg} histories, {algh['entries']} entries; "
          f"{algh['alg_held']} held, {algh['alg_judged']} judged "
          f"({algh['alg_judged_unknown']} naming an algorithm the device lacks)")
    print(f"  forged signatures: {algh['forged']} entries; {algh['forged_held']} held, "
          f"{algh['forged_same']} judged alike, {algh['forged_diverged_stolen']} judged "
          f"differently by a forger holding a stolen key")
    print(f"honest guardians: {n_hon} histories, {hon['entries']} entries, "
          f"{hon['decided']} decisions in effect, {hon['recovered']} recovered, "
          f"{hon['contested']} contested, 0 frozen allowed")
    print(f"space: {n_sp} histories, {stats['space_entries']} entries, "
          f"{stats['space_valid']} valid, {stats['counterfactuals']} counterfactuals, "
          f"{stats['space_frozen']} with a frozen member, "
          f"{stats['space_contested']} with a contested one, "
          f"{stats['space_held']} entries past a cut, {stats['succeeded']} succeeded")
    print(f"guardian webs: {n_web} worlds, {web['entries']} entries, {web['subsets']} subsets; "
          f"{web['frozen']} frozen, {web['contested']} contested, {web['recovered']} recovered "
          f"identities; deepest nesting {web['depth']}")
    print(f"  {web['conf']} confirmations, written while the guardian was frozen "
          f"{web['conf_frozen']}, contested {web['conf_contested']}, "
          f"recovered {web['conf_recovering']}")
    print(f"suite moves: {n_suite} histories, {suites['suite_entries']} entries, "
          f"{suites['suite_forged']} by the forger, {suites['mono_checked']} monotonicity checks")
    for name in CONFIGS:
        print(f"  {name}: {suites['walks', name]} walks, {suites['moved', name]} passing a move; "
              f"F fails {suites['F_fail', name]}, G fails {suites['G_fail', name]}; "
              f"without a move the forger diverted {suites['diverted', name]}, "
              f"ended in a forger's space {suites['forger_end', name]}")
    print(f"hash seeds: {'same results' if same else 'DIFFERENT results'} under 3 seeds")
    print(f"{failures} failures")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
