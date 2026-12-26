"""Abstract entries, input facts, and evaluation of identity logs and spaces.

Entries are plain records: no bytes, no signatures. A signature is modeled
by the `signer` field, which only the holder of a key may set; the fuzzer
gives each actor only the keys it holds.

Identity log ops:
    ("add", K, power[, alg])     add_key; power 1 device, 2 admin, 3 root. A
                                 device or admin key names its algorithm
                                 (field 7), "A1" when left out; a root has
                                 none, since its algorithm is fixed (D183)
    ("rem", K)                   remove_key
    ("policy", P, guardians, t[, controller])
                                 set_recovery; P is the policy it changes
                                 (None in genesis); controller is the root
                                 that may change a policy naming no guardians
    ("recover", N, keeps, P)     recover: new root N, keys kept, under policy P
    ("confirm", D)               a guardian's confirmation of decision D
    ("sek",)                     set_encryption_key
    ("object", D)                advisory
    ("spacekey", K, S)           add_space_key: a space key of suite S for
                                 key K; alone in its entry, and written by
                                 an admin, a root, or K itself
    ("misshapen", OP)            OP not written as its table says, such as
                                 a root's add_key with a link key: read as
                                 an op nobody defined, allowed to no key,
                                 naming no key and deciding nothing

Space ops:
    ("start"[, OLD, CUT])        genesis only; OLD names the space it succeeds,
                                 and CUT, a tuple of OLD's entries, is the cut
    ("suite", Q)                 genesis only, exactly once: the space suite Q
                                 (protocol record field 3, D136)
    ("add_member", M, role)      role 0 reader, 1 writer, 2 admin; 3 owner,
                                 which only a genesis gives, and only to its
                                 own author
    ("leave",)                   a member's statement; changes no validity
    ("succeed", S)               names the space S as successor
    ("keep", K, entry ids[, "alone"])    "alone": of the listed entries only (D338)
    ("app",)                     application data; writers and up
    ("reach",)                   reach node; anyone
"""

import os
from dataclasses import dataclass

from datalog import evaluate, read_rules

RULES = os.path.join(os.path.dirname(os.path.abspath(__file__)), "rules.md")
PROGRAMS = read_rules(RULES)

# Space suites, by the list each one's document gives of the suites it
# replaces. "1" is Ed25519, "2" a post-quantum suite, "3" a later one. "X"
# is a document a forger wrote itself, listing suite 1: no real software has
# it. A suite is a document named by its hash, so anyone can write one; what
# counts is which ones a device's software has (KNOWN).
REPLACES = {"1": (), "2": ("1",), "3": ("1", "2"), "X": ("1",)}
KNOWN = frozenset({"1", "2", "3"})

# Algorithms of device and admin keys (add_key field 7, D183). "A1" is the
# base's ML-DSA-44, "A2" one a later base adds, "A9" an id a thief made up,
# which no software will ever have. An algorithm id is a hash, so anyone can
# name one. A key's fingerprint covers its algorithm, so a key has one. A
# device's software has a set of them; `algs=None` is a device that has
# every one named, the reference every other device is compared with.
BASE_ALG = "A1"


def key_alg(op):
    """The algorithm an add_key names for its key: None for a root."""
    return (op[3] if len(op) > 3 else BASE_ALG) if op[2] < 3 else None


@dataclass(frozen=True)
class Entry:
    id: str
    log: str                       # identity id or space id
    parents: tuple
    signer: str
    ops: tuple
    # spaces only
    author: str = None
    head: str = None               # cited head of the author's identity log


class World:
    """A global set of entries across logs."""

    _serial = 0

    def __init__(self):
        self.entries = {}
        self._kind = {}            # log id -> "identity" | "space"
        World._serial += 1
        self.serial = World._serial  # cache key; id() can be reused

    def put(self, e, kind):
        assert e.id not in self.entries, e.id
        for p in e.parents:
            assert p in self.entries and self.entries[p].log == e.log, (e.id, p)
        for r in self.refs(e):
            # a reference is a hash: it can only name an entry that exists
            assert r in self.entries, (e.id, r)
        self.entries[e.id] = e
        self._kind.setdefault(e.log, kind)

    def refs(self, e):
        """Cross-log references: a confirmation names its decision; a
        successor's genesis names the space it succeeds and its cut."""
        out = []
        for op in e.ops:
            if op[0] == "confirm":
                out.append(op[1])
            elif op[0] == "start" and len(op) > 1 and op[1]:
                out.append(op[1])
                out.extend(op[2] if len(op) > 2 else ())
        return tuple(out)

    def closure(self, ids):
        out, todo = set(), list(ids)
        while todo:
            x = todo.pop()
            if x in out or x not in self.entries:
                continue
            out.add(x)
            e = self.entries[x]
            todo.extend(e.parents)
            todo.extend(self.refs(e))
        return frozenset(out)


# ------------------------------------------------------------ graph helpers

def ancestry(entries):
    """anc[x] = set of strict ancestors of x, within one log."""
    anc = {}

    def go(x):
        if x not in anc:
            s = set()
            for p in entries[x].parents:
                s.add(p)
                s |= go(p)
            anc[x] = s
        return anc[x]

    for x in entries:
        go(x)
    return anc


def log_order(entries):
    """Topological order; among ready entries, the smallest id first."""
    import heapq
    children = {x: [] for x in entries}
    waiting = {}
    for x, e in entries.items():
        waiting[x] = len(e.parents)
        for p in e.parents:
            children[p].append(x)
    ready = [x for x, n in waiting.items() if n == 0]
    heapq.heapify(ready)
    out = []
    while ready:
        x = heapq.heappop(ready)
        out.append(x)
        for c in children[x]:
            waiting[c] -= 1
            if waiting[c] == 0:
                heapq.heappush(ready, c)
    return out


def graph_facts(entries, prefix=""):
    anc = ancestry(entries)
    ids = sorted(entries)
    f = {prefix + k: set() for k in ("entry", "anc", "ae", "conc", "genesis")}
    for x in ids:
        f[prefix + "entry"].add((x,))
        f[prefix + "ae"].add((x, x))
        if not entries[x].parents:
            f[prefix + "genesis"].add((x,))
        for a in anc[x]:
            f[prefix + "anc"].add((a, x))
            f[prefix + "ae"].add((a, x))
    for i, x in enumerate(ids):
        for y in ids[i + 1:]:
            if x not in anc[y] and y not in anc[x]:
                f[prefix + "conc"].add((x, y))
                f[prefix + "conc"].add((y, x))
    return f, anc


# ------------------------------------------------------------ identity logs

ALLOWED = {
    # power -> op names a key of that power may sign (decisions excepted)
    # "protocol" is set_protocol and "spacekey" add_space_key: neither changes
    # anything these rules read. A key of any power may list its own space key
    3: {"add", "rem", "sek", "wrap", "object", "confirm", "endorse", "policy", "protocol", "spacekey"},
    2: {"add", "rem", "sek", "wrap", "object", "protocol", "spacekey"},
    1: set(),
}


def identity_facts(world, ident, ids, algs=None):
    """Input facts of identity `ident` over `ids`, as a device whose software
    has the algorithms `algs` (every one, if None). A key of an algorithm it
    lacks signs nothing: its entries have no `signer` fact, only `unsigned`,
    naming the key their signature record claims; their ops are read as any
    are, since reading an op needs no signature."""
    entries = {x: world.entries[x] for x in sorted(ids) if world.entries[x].log == ident}
    f, anc = graph_facts(entries)
    order = log_order(entries)
    pos = {x: n for n, x in enumerate(order)}
    f["later"] = {(a, b) for a in entries for b in entries if pos[a] < pos[b]}
    for k in ("signer", "add", "readd", "rem", "selfrep", "is_selfrep", "badops", "policy",
              "change", "guardian", "threshold", "unguarded", "majority", "bad_policy",
              "ctrl", "recover", "keeps", "bad_decision", "sek", "unknown", "unsigned"):
        f[k] = set()
    # keys of an algorithm the device lacks, named by an add_key of this log
    if algs is not None:
        for e in entries.values():
            for op in e.ops:
                if op[0] == "add" and key_alg(op) is not None and key_alg(op) not in algs:
                    f["unknown"].add((op[1],))
    unknown = {k for (k,) in f["unknown"]}
    # keys each entry names: added, or a recovery's new root
    names_of = {x: {op[1] for op in e.ops if op[0] in ("add", "recover")}
                for x, e in entries.items()}
    for x in sorted(entries):
        e = entries[x]
        if e.signer in unknown:
            f["unsigned"].add((x, e.signer))   # a signature it cannot check
        else:
            f["signer"].add((x, e.signer))
        names = [op[0] for op in e.ops]
        named_before = set().union(*(names_of[a] for a in anc[x])) if anc[x] else set()
        # the device cannot check the proof of an earlier add_key of a key of
        # an algorithm it lacks, so it never counts one as named again
        readd = any(op[0] == "add" and op[1] in named_before and op[1] not in unknown
                    for op in e.ops)
        if readd:
            f["readd"].add((x,))           # a key, once named, is never added again
        for op in e.ops:
            if op[0] == "add":
                f["add"].add((x, op[1], op[2]))
            elif op[0] == "rem":
                f["rem"].add((x, op[1]))
            elif op[0] == "policy":
                gs, t = tuple(op[2]), op[3]
                f["policy"].add((x,))
                if op[1] is not None:
                    f["change"].add((x, op[1]))
                for g in gs:
                    f["guardian"].add((x, g))
                f["threshold"].add((x, t))
                if not gs:
                    f["unguarded"].add((x,))
                    if op[1] is None:      # genesis: its root controls
                        for o in e.ops:
                            if o[0] == "add" and o[2] == 3:
                                f["ctrl"].add((x, o[1]))
                    elif len(op) > 4 and op[4] is not None:
                        f["ctrl"].add((x, op[4]))
                elif len(gs) // 2 < t <= len(gs):
                    f["majority"].add((x,))
                else:
                    f["bad_policy"].add((x,))
            elif op[0] == "recover":
                f["recover"].add((x, op[1], op[3]))
                for k in op[2]:
                    f["keeps"].add((x, k))
            elif op[0] == "sek":
                f["sek"].add((x,))
        decision = "recover" in names or "policy" in names
        if decision and e.parents and len(e.ops) != 1:
            f["bad_decision"].add((x,))    # a decision is alone in its entry
        if any(op[0] == "recover" and op[1] in named_before for op in e.ops):
            f["bad_decision"].add((x,))    # a new root is a new key
        # root replacement: exactly add root N and remove the signer
        if (sorted(names) in (["add", "rem"], ["add", "protocol", "rem"]) and not readd
                and any(op[0] == "add" and op[2] == 3 for op in e.ops)
                and any(op[0] == "rem" and op[1] == e.signer for op in e.ops)):
            n = next(op[1] for op in e.ops if op[0] == "add")
            f["selfrep"].add((x, e.signer, n))
            f["is_selfrep"].add((x,))
            continue
        # decisions are judged only as decisions, never as ordinary entries;
        # whether a removal targets a lower power is decided by the rules
        # add_space_key is alone in its entry (D136)
        lone = "spacekey" not in names or len(names) == 1
        for p in (1, 2, 3):
            bad = decision or readd or not lone or any(
                n not in ALLOWED[p]
                and not (op[0] == "spacekey" and op[1] == e.signer)
                for n, op in zip(names, e.ops))
            for op in e.ops:
                if op[0] == "add" and (op[2] >= 3 or op[2] > p):
                    bad = True            # roots are added only by replacement
            if bad:
                f["badops"].add((x, p))
    return f


def confirm_facts(world, ident, ids, algs=None):
    """confirm_ok(G, D): a confirmation of D, judged in G's log as of its own
    causal past. confirm_held(G, D): one the device cannot judge, because it
    holds G's log unjudged as of the confirmation."""
    out, held = set(), set()
    decisions = {x for x in ids if world.entries[x].log == ident}
    for c in ids:
        e = world.entries[c]
        if e.log == ident:
            continue
        for op in e.ops:
            if op[0] == "confirm" and op[1] in decisions:
                past = world.closure([c])
                r = evaluate_identity(world, e.log, past, algs)
                if r["unjudged"]:
                    held.add((e.log, op[1]))
                elif (c,) in r["valid"] and not r["frozen"]:
                    out.add((e.log, op[1]))
    return out, held


_cache = {}
_active = []                       # evaluations in progress, outermost first
depth = {"max": 0}


def evaluate_identity(world, ident, ids, algs=None):
    """Evaluate identity `ident` over the causally closed set `ids`, as a
    device whose software has the algorithms `algs` (every one, if None).
    With `unjudged` true the device holds the log and relies on none of the
    rest of the result.

    Judging a confirmation evaluates the guardian's log over the
    confirmation's own causal past, which may hold confirmations of the
    guardian's decisions by other identities, and so on. Each nested
    evaluation of the same log is over a strictly smaller set, because hash
    links cannot form a cycle, so the recursion ends: sets are finite, and a
    loop would need the same evaluation to recur. The assertion checks that.
    """
    ids = frozenset(x for x in ids if x in world.entries)
    own = frozenset(x for x in ids if world.entries[x].log == ident)
    algs = frozenset(algs) if algs is not None else None
    key = (world.serial, ident, ids, algs)
    if key in _cache:
        return _cache[key]
    assert key not in _active, f"identity evaluation of {ident} recurs"
    _active.append(key)
    depth["max"] = max(depth["max"], len(_active))
    try:
        f = identity_facts(world, ident, own, algs)
        f["confirm_ok"], f["confirm_held"] = confirm_facts(world, ident, ids, algs)
    finally:
        _active.pop()
    rel = evaluate(PROGRAMS["identity"], f)
    r = {k: rel.get(k, set()) for k in (
        "valid", "in_effect", "applied", "tainted", "effective", "effective_at", "removed",
        "removed_at", "removal", "root_eff", "current_policy", "current_key", "rec_removes",
        "key_added", "votes", "suspended", "kpow", "cut", "past_cut")}
    r["frozen"] = bool(rel.get("frozen"))
    r["contested"] = bool(rel.get("contested"))
    r["ambiguous"] = bool(rel.get("ambiguous_id"))
    r["unjudged"] = bool(rel.get("unjudged"))
    _cache[key] = r
    return r


# ------------------------------------------------------------------ spaces

ROLE_OPS = {
    3: {"add_member", "succeed", "leave", "keep", "app", "reach"},
    2: {"add_member", "leave", "keep", "app", "reach"},
    1: {"leave", "keep", "app", "reach"},
    0: {"leave", "keep", "reach"},
}


def genesis_shape(e, world=None):
    """What a genesis says of its space: (owner or None, the identities it
    names, whether it is formed as spaces.md requires)."""
    named = [(op[1], op[2]) for op in e.ops if op[0] == "add_member"]
    owners = {m for (m, r) in named if r == 3}
    owner = e.author if owners == {e.author} else None
    mine = [r for (m, r) in named if m == e.author]
    starts = [op for op in e.ops if op[0] == "start"]
    # a successor's genesis names the old space and its cut together, and
    # the cut is entries of the old space (fields 3, 4, 6 and 8 all or none)
    cut_ok = all(len(op) == 1 or (len(op) == 3 and op[1] and (world is None or all(
        c in world.entries and world.entries[c].log == op[1] for c in op[2])))
        for op in starts)
    ok = (len(starts) == 1 and cut_ok
          and sum(1 for op in e.ops if op[0] == "suite") == 1
          and bool(mine)
          and owners <= {e.author}
          and sum(1 for (m, r) in named if r == 3) <= 1
          and all(0 <= r <= 3 for (m, r) in named)
          and (owner is not None or all(r < 2 for (m, r) in named))
          and all(op[0] in ("start", "add_member", "suite")
                  or op[0] in ROLE_OPS[max(mine)] - {"succeed"}
                  for op in e.ops))
    return owner, sorted({m for (m, r) in named}), ok


def genesis_suite(e):
    return next((op[1] for op in e.ops if op[0] == "suite"), None)


def genesis_old(e):
    """The space a genesis succeeds, and its cut, or (None, ())."""
    for op in e.ops:
        if op[0] == "start" and len(op) > 1 and op[1]:
            return op[1], tuple(op[2]) if len(op) > 2 else ()
    return None, ()


def space_facts(world, space, ids):
    entries = {x: world.entries[x] for x in sorted(ids) if world.entries[x].log == space}
    f, anc = graph_facts(entries, prefix="s_")
    # a space has one genesis: the entry whose id is the space's
    f["s_genesis"] = {(space,)} if space in entries else set()
    for k in ("author", "skey", "cites", "adds", "s_names", "s_keep", "s_keep_alone", "s_handon",
              "s_badops", "s_badgenesis", "decider", "s_suite"):
        f[k] = set()
    owner = None
    if space in entries:
        owner, _, ok = genesis_shape(entries[space], world)
        q = genesis_suite(entries[space])
        if q is not None:
            f["s_suite"].add((q,))
        # only the owner names a successor: a space with no owner never ends
        f["decider"] = {(owner,)} if owner else set()
        if not ok:
            f["s_badgenesis"].add((space,))
    for x, e in entries.items():
        f["author"].add((x, e.author))
        f["skey"].add((x, e.signer))
        f["cites"].add((x, e.head))
        for op in e.ops:
            if op[0] == "add_member":
                f["adds"].add((x, op[1], op[2]))
            elif op[0] == "succeed":
                # ("succeed", space), or ("succeed", space, new owner): a
                # hand-on says so itself (field 5)
                f["s_names"].add((x, op[1]))
                if len(op) > 2:
                    f["s_handon"].add((x,))
            elif op[0] == "keep":
                for t in op[2]:
                    f["s_keep_alone" if len(op) > 3 else "s_keep"].add((x, op[1], t))
        if not e.parents:
            continue                   # a genesis is judged by its shape
        for r in (0, 1, 2, 3):
            bad = False
            for op in e.ops:
                if op[0] not in ROLE_OPS[r]:
                    bad = True         # includes a start outside a genesis, and
                                       # a succeed by anyone but the owner
                elif op[0] == "add_member" and not 0 <= op[2] <= 2:
                    bad = True         # only a genesis names an owner
            if bad:
                f["s_badops"].add((x, r))
    return f, entries


_space_cache = {}
_space_active = []


def evaluate_space(world, space, ids, void=(), known=KNOWN, moves=True):
    """Evaluate a space over the closure of `ids`, as a device whose software
    has the suites `known`.

    Entries by authors in `void` count for nothing; the fuzzer uses that to
    ask what one identity's entries did to everyone else's.

    The spaces whose genesis names this one are evaluated over all their
    entries in `world` (what the verifier holds), to learn whether each is
    a suite move and whether a move descends from it. With `moves` False
    none of that is learned, and the rules are exactly those before M1-M4:
    the scenarios and the fuzzer use that to show the holes open."""
    ids = world.closure(ids)
    # entries are only ever added to a world, so its size names its state
    key = (world.serial, len(world.entries), space, ids, frozenset(void), frozenset(known),
           moves)
    if key in _space_cache:
        return _space_cache[key]
    assert key not in _space_active, f"space evaluation of {space} recurs"
    f, entries = space_facts(world, space, ids)
    f["replaces"] = {(q2, q1) for q2, qs in REPLACES.items() for q1 in qs}
    f["known"] = {(q,) for q in known}
    for k in ("succ_genesis", "succ_owner", "s_leads"):
        f[k] = set()
    if moves:
        _space_active.append(key)
        try:
            for t, e in sorted(world.entries.items()):
                if e.log != t or genesis_old(e)[0] != space:
                    continue
                rt = evaluate_space(world, t, [x for x, y in world.entries.items() if y.log == t],
                                    known=known, moves=moves)
                if (t,) in rt["root"]:
                    f["succ_genesis"].add((t, e.author, genesis_suite(e)))
                    owner = genesis_shape(e, world)[0]
                    if owner:
                        f["succ_owner"].add((t, owner))
                if rt["leads"]:
                    f["s_leads"].add((t,))
        finally:
            _space_active.pop()
    if void:
        f["author"] = {(x, ("void", a) if a in void else a) for (x, a) in f["author"]}
    authors = sorted({e.author for e in entries.values()})
    for k in ("id_effective_at", "id_removed", "id_removed_at", "id_past_cut"):
        f[k] = set()
    for a in authors:
        # the verifier's identity logs: everything it holds about the author,
        # including guardians' confirmations. Whether the author is contested
        # or frozen enters only through its cut (D146).
        r = evaluate_identity(world, a, frozenset(world.entries))
        for (k, h) in r["effective_at"]:
            f["id_effective_at"].add((a, k, h))
        for (k,) in r["removed"]:
            f["id_removed"].add((a, k))
        for (k, h) in r["removed_at"]:
            f["id_removed_at"].add((a, k, h))
        for (h,) in r["past_cut"]:
            f["id_past_cut"].add((a, h))
    rel = evaluate(PROGRAMS["space"], f)
    r = {k: rel.get(k, set()) for k in (
        "valid", "member", "author_ok", "named", "closed", "candidate", "successor", "root",
        "move", "ordinary", "leads_to")}
    r["leads"] = bool(rel.get("leads"))
    _space_cache[key] = r
    return r


# ----------------------------------------------------------------- builder

class Builder:
    """Write entries by name, for scenarios and the fuzzer."""

    def __init__(self):
        self.w = World()
        self.last = {}             # log -> last entry written

    def heads(self, log, within=None):
        ids = [x for x, e in self.w.entries.items() if e.log == log
               and (within is None or x in within)]
        parents = {p for x in ids for p in self.w.entries[x].parents}
        return tuple(sorted(x for x in ids if x not in parents))

    def identity(self, name, root, admin=None, devices=(), guardians=(), threshold=0):
        ops = [("add", root, 3)]
        if admin:
            ops.append(("add", admin, 2))
        ops += [("add", d, 1) for d in devices]
        ops += [("policy", None, tuple(guardians), threshold), ("sek",)]
        e = Entry(name, name, (), root, tuple(ops))
        self.w.put(e, "identity")
        self.last[name] = name
        return name

    def write(self, log, name, signer, ops, parents=None):
        if parents is None:
            parents = self.heads(log)
        e = Entry(name, log, tuple(parents), signer, tuple(ops))
        self.w.put(e, "identity")
        self.last[log] = name
        return name

    def space(self, name, author, signer, head=None, members=None, succeeds=None, cut=None,
              suite="1"):
        """A genesis. Its author is the owner, unless `members`, a list of
        (identity, role), names the first members instead. `succeeds` names
        the space it is a successor of, and `cut` its cut, by default the
        heads of that space. `suite` is the space suite it names."""
        if members is None:
            members = [(author, 3)]
        if succeeds:
            start = ("start", succeeds, tuple(cut if cut is not None else self.heads(succeeds)))
        else:
            start = ("start",)
        ops = (start, ("suite", suite)) + tuple(("add_member", m, r) for (m, r) in members)
        e = Entry(name, name, (), signer, ops, author=author,
                  head=head or self.last[author])
        self.w.put(e, "space")
        self.last[name] = name
        return name

    def swrite(self, space, name, author, signer, ops, parents=None, head=None):
        if parents is None:
            parents = self.heads(space)
        e = Entry(name, space, tuple(parents), signer, tuple(ops), author=author,
                  head=head or self.last[author])
        self.w.put(e, "space")
        self.last[space] = name
        return name

    def ident(self, log, ids=None, algs=None):
        return evaluate_identity(self.w, log, frozenset(ids or self.w.entries), algs)

    def sp(self, space, **kw):
        return evaluate_space(self.w, space, [x for x, e in self.w.entries.items()
                                              if e.log == space], **kw)


# --------------------------------------------------------- software rules
#
# What honest guardian software does. None of this decides validity; the
# fuzzer uses it to check that guardians who follow it never cause a freeze.

def decision_policy(e):
    """The policy a decision entry acts under, or None if it is not one."""
    if not e.parents:
        return None
    for op in e.ops:
        if op[0] == "recover":
            return op[3]
        if op[0] == "policy":
            return op[1]
    return None


def is_change(e):
    return bool(e.parents) and any(op[0] == "policy" for op in e.ops)


def may_confirm(world, view, guardian, d):
    """Whether guardian software may confirm decision `d`.

    `view` is the set of entries the guardian's device holds; it always
    includes the guardian's own log, which the software syncs first.

    A guardian confirms decisions under one policy in a chain: every
    decision under that policy it has already confirmed must be in the new
    one's causal past, and each of those that is a change of the policy must
    be dead. A change is dead when more than n - t of the policy's guardians
    have confirmed decisions under the policy that are concurrent with it:
    guardians following this rule never confirm it afterwards, so it can no
    longer reach its threshold.
    """
    w = world.entries
    de = w[d]
    p = decision_policy(de)
    if p is None or p not in w:
        return False
    pol = next(op for op in w[p].ops if op[0] == "policy")
    gs, t = tuple(pol[2]), pol[3]
    if guardian not in gs:
        return False
    log = de.log
    anc = ancestry({x: e for x, e in w.items() if e.log == log})

    def confirmed_by(g, ids):
        return {op[1] for x in ids for op in w[x].ops
                if w[x].log == g and op[0] == "confirm" and op[1] in w
                and w[op[1]].log == log and decision_policy(w[op[1]]) == p}

    own = {x for x, e in w.items() if e.log == guardian}
    mine = confirmed_by(guardian, own)
    seen = {g: confirmed_by(g, view) for g in gs if g != guardian}
    seen[guardian] = mine

    def conc(a, b):
        return a != b and a not in anc[b] and b not in anc[a]

    def dead(x):
        n = sum(1 for g in gs if any(conc(y, x) for y in seen[g]))
        return n > len(gs) - t

    for x in mine:
        if x == d or x not in anc[d]:
            return False
        if is_change(w[x]) and not dead(x):
            return False
    return True


def counts_on_settings(world, space, x):
    """Whether what `x` sets, deletes or restores of a group's member and
    conversation nodes counts: its author was an admin or the owner in its
    causal past (profiles.md#group). The genesis counts whole."""
    here = {y: e for y, e in world.entries.items() if e.log == space}
    if x == space:
        return True
    valid = {y for (y,) in evaluate_space(world, space, list(here))["valid"]}
    who = here[x].author
    return x in valid and any(
        y in valid and op[0] == "add_member" and op[1] == who and op[2] >= 2
        for y in ancestry(here)[x] for op in here[y].ops)


# ------------------------------------------------------ following, across spaces
#
# What a member's software does with the results of the space rules: from
# the earliest space it holds, it follows the successor that stands, while
# each succession passes the checks of spaces.md#following. Re-walking from
# the earliest space is how a device learns that a successor it followed no
# longer stands. None of this decides validity.

def view(world, ids):
    """A world holding only the closure of `ids`, with the identity logs of
    the heads its space entries cite: what one device holds."""
    keep = world.closure(ids)
    keep = world.closure(set(keep) | {world.entries[x].head for x in keep
                                      if world.entries[x].head is not None})
    w = World()
    left = sorted(keep)
    while left:
        rest = []
        for x in left:
            e = world.entries[x]
            if all(p in w.entries for p in e.parents + world.refs(e)):
                w.put(e, world._kind[e.log])
            else:
                rest.append(x)
        assert len(rest) < len(left)
        left = rest
    return w


def walk(world, start, member, known=KNOWN, moves=True, cond2="each"):
    """Follow successors from `start` as `member`'s device would.

    Returns (path, status): the spaces followed, `start` first, and why the
    walk stopped: "here" (no successor stands), "offer" (handed on, or a
    genesis that does not name its author as owner), "left out", "update"
    (a suite the software lacks), "unchecked" (the successor's genesis is
    not held), or "mismatch" (it is not what it says: its genesis does not
    count, does not name the space, names another owner than its succeed
    says, or fails condition 2).

    Condition 2 of spaces.md#following: the successor's cut is in the
    causal past of each valid succeed that names it (`cond2="each"`, the
    spec's words) or of some valid succeed that names it (`"some"`). With
    `moves`, a suite move is decided by its genesis (M1) and condition 2
    does not apply to it."""
    path, x = [start], start
    while True:
        ids = [y for y, e in world.entries.items() if e.log == x]
        r = evaluate_space(world, x, ids, known=known, moves=moves)
        succ = sorted(s for (s,) in r["successor"])
        if not succ:
            return tuple(path), "here"
        t = succ[0]
        if t not in world.entries or world.entries[t].log != t:
            return tuple(path), "unchecked"
        g = world.entries[t]
        if genesis_suite(g) not in known:
            return tuple(path), "update"
        rt = evaluate_space(world, t, [y for y, e in world.entries.items() if e.log == t],
                            known=known, moves=moves)
        old, cut = genesis_old(g)
        if (t,) not in rt["root"] or old != x:
            return tuple(path), "mismatch"
        if not (moves and (t,) in r["move"]):
            anc = ancestry({y: e for y, e in world.entries.items() if e.log == x})
            namers = [y for (y,) in r["valid"]
                      if any(op[:2] == ("succeed", t) for op in world.entries[y].ops)]
            ok = [all(c == y or c in anc[y] for c in cut) for y in namers]
            if not ok or not (all(ok) if cond2 == "each" else any(ok)):
                return tuple(path), "mismatch"
        decider = genesis_shape(world.entries[x], world)[0]
        owner, names, _ = genesis_shape(g, world)
        handed = {op[2] if len(op) > 2 else decider
                  for (y,) in r["valid"] for op in world.entries[y].ops
                  if op[:2] == ("succeed", t)}
        if not (moves and (t,) in r["move"]) and owner not in handed:
            return tuple(path), "mismatch"     # not the owner its succeed says
        if g.author != decider or owner != decider:
            return tuple(path), "offer"
        if member not in names:
            return tuple(path), "left out"
        path.append(t)
        x = t


def is_move(world, a, b, known=KNOWN):
    """Whether b's genesis names a suite the software has that replaces a's."""
    qa, qb = genesis_suite(world.entries[a]), genesis_suite(world.entries[b])
    return qb in known and qa in REPLACES.get(qb, ())
