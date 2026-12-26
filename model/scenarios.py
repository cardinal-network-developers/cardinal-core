"""Targeted scenarios: each review finding that still applies, with the
outcome the rules must give.

    python3 model/scenarios.py
"""

import os
import sys
import traceback

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W  # noqa: E402
from world import Builder, counts_on_settings, may_confirm, walk  # noqa: E402

SCENARIOS = []


def scenario(fn):
    SCENARIOS.append(fn)
    return fn


def guarded(b, name="I", threshold=2):
    """Identity with root R0, admin A0, device D0, and guardians G1-G3."""
    for g in ("G1", "G2", "G3"):
        b.identity(g, "r" + g, admin="a" + g, devices=("d" + g,))
    b.identity(name, "R0", admin="A0", devices=("D0",),
               guardians=("G1", "G2", "G3"), threshold=threshold)


def unguarded(b, name="I"):
    b.identity(name, "R0", admin="A0", devices=("D0",))


def confirm(b, g, name, decision, signer=None, parents=None):
    return b.write(g, name, signer or "r" + g, [("confirm", decision)], parents)


def keys(r):
    return {k for (k,) in r["effective"]}


def roots(r):
    return {k for (k,) in r["root_eff"]}


def effect(r):
    return {d for (d,) in r["in_effect"]}


# ------------------------------------------------------------ identity

@scenario
def recovery_takes_effect():
    b = Builder()
    guarded(b)
    b.write("I", "rec", "N", [("recover", "N", ("D0",), "I")])
    confirm(b, "G1", "c1", "rec")
    confirm(b, "G2", "c2", "rec")
    r = b.ident("I")
    assert "rec" in effect(r) and roots(r) == {"N"}, r
    assert keys(r) == {"D0"}, keys(r)
    assert not r["frozen"]


@scenario
def a_recovery_its_root_did_not_sign_names_nothing():
    """Anyone can write an entry into a log. A `recover` naming another's
    key, signed by someone else, must not give that key a second power
    (which would make it `ambiguous` and void what it signed), nor make it
    a root."""
    for g in (False, True):
        b = Builder()
        guarded(b) if g else unguarded(b)
        b.write("I", "forged", "X", [("recover", "D0", (), "I")])
        b.write("I", "byadmin", "A0", [("recover", "D0", (), "I")])
        r = b.ident("I")
        assert keys(r) >= {"D0", "A0"}, keys(r)
        assert roots(r) == {"R0"} and not r["contested"], r


@scenario
def T13_one_guardian_alone_does_nothing():
    b = Builder()
    guarded(b)
    b.write("I", "rec", "N", [("recover", "N", (), "I")])
    confirm(b, "G1", "c1", "rec")
    r = b.ident("I")
    assert not effect(r) and roots(r) == {"R0"} and not r["contested"] and not r["frozen"]


@scenario
def T6_objection_changes_nothing():
    b = Builder()
    guarded(b)
    b.write("I", "rec", "N", [("recover", "N", (), "I")])
    b.write("I", "obj", "A0", [("object", "rec")])
    confirm(b, "G1", "c1", "rec")
    confirm(b, "G2", "c2", "rec")
    assert "rec" in effect(b.ident("I"))


@scenario
def U1_conflicting_recovery_freezes_never_revives():
    b = Builder()
    guarded(b)
    b.write("I", "rec1", "N1", [("recover", "N1", (), "I")])
    confirm(b, "G1", "c1", "rec1")
    confirm(b, "G2", "c2", "rec1")
    before = b.ident("I")
    assert "rec1" in effect(before) and not before["frozen"]
    # years later: G2's stolen device, holding G2's persona root, and G3
    # confirm a recovery that does not know the first
    b.write("I", "rec2", "N2", [("recover", "N2", ("A0",), "I")], parents=["I"])
    confirm(b, "G2", "c2b", "rec2", parents=["G2"])
    confirm(b, "G3", "c3", "rec2")
    after = b.ident("I")
    assert after["frozen"], "equivocating guardians must freeze, not revive"
    assert "rec1" in effect(after)


@scenario
def U1B_guardian_change_hostage_freezes():
    b = Builder()
    guarded(b)
    b.write("I", "s1", "A0", [("policy", "I", ("G1", "G2", "G3"), 2)])
    confirm(b, "G1", "c1", "s1")
    confirm(b, "G2", "c2", "s1")
    b.write("I", "s2", "A0", [("policy", "I", ("X1", "X2", "X3"), 2)], parents=["I"])
    confirm(b, "G2", "c2b", "s2", parents=["G2"])
    confirm(b, "G3", "c3", "s2")
    assert b.ident("I")["frozen"]


@scenario
def T2_former_guardians_after_change_can_only_freeze():
    b = Builder()
    guarded(b)
    for h in ("H1", "H2", "H3"):
        b.identity(h, "r" + h, admin="a" + h)
    b.write("I", "s", "A0", [("policy", "I", ("H1", "H2", "H3"), 2)])
    confirm(b, "G1", "c1", "s")
    confirm(b, "G2", "c2", "s")
    b.write("I", "rec", "N", [("recover", "N", (), "I")])          # after s
    confirm(b, "G1", "c1b", "rec")
    confirm(b, "G2", "c2b", "rec")
    r = b.ident("I")
    assert "s" in effect(r) and r["frozen"]


@scenario
def T2_former_guardians_backdating_can_only_freeze():
    b = Builder()
    guarded(b)
    for h in ("H1", "H2", "H3"):
        b.identity(h, "r" + h, admin="a" + h)
    b.write("I", "s", "A0", [("policy", "I", ("H1", "H2", "H3"), 2)])
    confirm(b, "G1", "c1", "s")
    confirm(b, "G2", "c2", "s")
    b.write("I", "rec", "N", [("recover", "N", (), "I")], parents=["I"])
    confirm(b, "G1", "c1b", "rec")
    confirm(b, "G2", "c2b", "rec")
    assert b.ident("I")["frozen"]


@scenario
def U2_only_a_guardian_root_confirms():
    # D186: a confirmation or endorsement signed by a guardian's device or
    # admin key is invalid and counts for nothing, so a break of the device
    # key algorithm cannot forge a recovery
    for k in ("dG1", "aG1"):
        b = Builder()
        guarded(b)
        b.write("I", "rec", "N", [("recover", "N", (), "I")])
        confirm(b, "G1", "c1", "rec", signer=k)
        confirm(b, "G2", "c2", "rec")
        assert "rec" not in effect(b.ident("I")), k
        assert ("c1",) not in b.ident("G1")["valid"], k
    b = Builder()
    guarded(b)
    b.write("I", "rec", "N", [("recover", "N", (), "I")])
    b.write("G1", "e1", "dG1", [("endorse", "rec")])
    b.write("G1", "e2", "rG1", [("endorse", "rec")])
    r = b.ident("G1")
    assert ("e1",) not in r["valid"] and ("e2",) in r["valid"], r


@scenario
def U2_concession_backdated_stolen_guardian_device_counts():
    # A stolen guardian device holds the guardian's persona root, and a
    # confirmation it writes with old parents casts that guardian's vote. A
    # majority of guardians is still needed.
    b = Builder()
    guarded(b)
    b.write("G1", "g1rm", "aG1", [("rem", "dG1")])
    b.write("I", "rec", "N", [("recover", "N", (), "I")])
    confirm(b, "G1", "c1", "rec", parents=["G1"])
    confirm(b, "G2", "c2", "rec")
    assert "rec" in effect(b.ident("I"))


@scenario
def U3_backdated_root_cannot_strip_admins():
    b = Builder()
    guarded(b)
    b.write("I", "own", "R0", [("add", "R1", 3), ("rem", "R0")])
    b.write("I", "thief", "R0", [("add", "R2", 3), ("rem", "R0")], parents=["I"])
    b.write("I", "strip", "R2", [("rem", "A0")], parents=["thief"])
    r = b.ident("I")
    assert r["contested"] and not r["frozen"]
    assert "A0" in keys(r), "a contestant's ops must wait"
    assert r["current_key"] == {("I",)}
    # guardians settle it, choosing parents that leave out the thief
    b.write("I", "rec", "N", [("recover", "N", ("A0", "D0"), "I")], parents=["own"])
    confirm(b, "G1", "c1", "rec")
    confirm(b, "G2", "c2", "rec")
    r = b.ident("I")
    assert not r["contested"] and roots(r) == {"N"} and "A0" in keys(r)
    assert ("strip",) not in r["valid"]


@scenario
def U3_without_guardians_a_contest_freezes():
    b = Builder()
    unguarded(b)
    b.write("I", "own", "R0", [("add", "R1", 3), ("rem", "R0")])
    b.write("I", "thief", "R0", [("add", "R2", 3), ("rem", "R0")], parents=["I"])
    assert b.ident("I")["frozen"]


@scenario
def concession_old_phrase_from_before_guardians_can_freeze():
    b = Builder()
    unguarded(b)
    for g in ("G1", "G2", "G3"):
        b.identity(g, "r" + g, admin="a" + g)
    b.write("I", "s", "R0", [("policy", "I", ("G1", "G2", "G3"), 2)])
    b.write("I", "own", "R0", [("add", "R1", 3), ("rem", "R0")])
    # a thief holding the old phrase forks the root: guardians can settle that
    b.write("I", "thief", "R0", [("add", "R2", 3), ("rem", "R0")], parents=["I"])
    r = b.ident("I")
    assert r["contested"] and not r["frozen"]
    # but naming rival guardians under the old, guardian-less policy freezes
    b.write("I", "s2", "R2", [("policy", "I", ("X1", "X2", "X3"), 2)], parents=["thief"])
    assert b.ident("I")["frozen"]


@scenario
def F3_guardians_named_after_an_unguarded_fork_freeze():
    b = Builder()
    unguarded(b)
    for g in ("G1", "G2", "G3"):
        b.identity(g, "r" + g, admin="a" + g)
    b.write("I", "own", "R0", [("add", "R1", 3), ("rem", "R0")])
    b.write("I", "thief", "R0", [("add", "R2", 3), ("rem", "R0")], parents=["I"])
    assert b.ident("I")["frozen"]
    b.write("I", "s", "R1", [("policy", "I", ("G1", "G2", "G3"), 2)], parents=["own", "thief"])
    assert b.ident("I")["frozen"], "freezing must be monotone"


@scenario
def kept_key_work_concurrent_with_recovery_is_revoked():
    # found by the fuzzer: a thief holding a kept admin key added a key with
    # old parents, and it survived the recovery
    b = Builder()
    guarded(b)
    b.write("I", "rec", "N", [("recover", "N", ("A0",), "I")])
    b.write("I", "t", "A0", [("add", "K9", 2)], parents=["I"])
    confirm(b, "G1", "c1", "rec")
    confirm(b, "G2", "c2", "rec")
    b.write("I", "after", "A0", [("add", "D9", 1)], parents=["rec"])
    r = b.ident("I")
    assert "K9" not in keys(r) and {"A0", "D9"} <= keys(r), keys(r)


@scenario
def late_approval_of_a_change_freezes_rather_than_undoes():
    # found by the fuzzer: a change approved by confirmations that arrived
    # late used to switch off a recovery already in effect
    b = Builder()
    guarded(b)
    b.write("I", "s", "A0", [("policy", "I", (), 0)])
    b.write("I", "rec", "N", [("recover", "N", (), "I")])
    confirm(b, "G1", "c1", "rec")
    confirm(b, "G2", "c2", "rec")
    early = b.ident("I")
    assert "rec" in effect(early) and not early["frozen"]
    confirm(b, "G2", "c2s", "s")
    confirm(b, "G3", "c3s", "s")
    late = b.ident("I")
    assert "rec" in effect(late) and late["frozen"]


@scenario
def U5a_kept_key_can_be_removed_later():
    b = Builder()
    guarded(b)
    b.write("I", "rec", "N", [("recover", "N", ("D0",), "I")])
    confirm(b, "G1", "c1", "rec")
    confirm(b, "G2", "c2", "rec")
    b.write("I", "n1", "N", [("add", "A1", 2)])
    b.write("I", "n2", "A1", [("rem", "D0")])
    r = b.ident("I")
    assert keys(r) == {"A1"}, keys(r)


@scenario
def U5b_keep_overrides_an_earlier_removal():
    b = Builder()
    guarded(b)
    b.write("I", "x", "A0", [("rem", "D0")])
    b.write("I", "rec", "N", [("recover", "N", ("D0",), "I")])
    confirm(b, "G1", "c1", "rec")
    confirm(b, "G2", "c2", "rec")
    b.write("I", "after", "D0", [("spacekey", "D0", "s1")])
    r = b.ident("I")
    assert "D0" in keys(r) and ("after",) in r["valid"]


@scenario
def U5c_keys_added_after_a_recovery_stay():
    b = Builder()
    guarded(b)
    b.write("I", "rec", "N", [("recover", "N", (), "I")])
    confirm(b, "G1", "c1", "rec")
    confirm(b, "G2", "c2", "rec")
    b.write("I", "n1", "N", [("add", "D9", 1)])
    assert keys(b.ident("I")) == {"D9"}


@scenario
def U6_policy_change_and_recovery_have_one_reading():
    b = Builder()
    b.identity("G", "rG", admin="aG")
    b.identity("H", "rH", admin="aH")
    b.identity("I", "R0", admin="A0", guardians=("G",), threshold=1)
    b.write("I", "X", "R0", [("add", "R1", 3), ("rem", "R0")])
    b.write("I", "S", "R1", [("policy", "I", ("H",), 1)])
    confirm(b, "G", "cS", "S")
    b.write("I", "Rec", "N", [("recover", "N", (), "S")])
    confirm(b, "H", "cR", "Rec")
    r = b.ident("I")
    assert {"S", "Rec"} <= effect(r) and roots(r) == {"N"} and not r["frozen"]


@scenario
def U14_one_guardians_two_devices_confirming_both_sides_freezes():
    # each device holds the guardian's persona root, and confirms unaware
    # of the other
    b = Builder()
    guarded(b)
    b.write("I", "rec1", "N1", [("recover", "N1", (), "I")])
    b.write("I", "rec2", "N2", [("recover", "N2", (), "I")], parents=["I"])
    confirm(b, "G1", "c1", "rec1")
    confirm(b, "G1", "c1b", "rec2", parents=["G1"])
    confirm(b, "G2", "c2", "rec1")
    confirm(b, "G3", "c3", "rec2")
    assert b.ident("I")["frozen"]


@scenario
def T4_retired_admin_cannot_backdate():
    b = Builder()
    unguarded(b)
    b.write("I", "rm", "R0", [("rem", "A0")])
    b.write("I", "late", "A0", [("add", "D9", 1)], parents=["I"])
    r = b.ident("I")
    assert "D9" not in keys(r) and ("late",) not in r["valid"]


@scenario
def T5_root_change_with_other_ops_is_invalid():
    b = Builder()
    unguarded(b)
    b.write("I", "x", "R0", [("add", "R9", 3), ("rem", "R0"), ("add", "Z", 2)])
    r = b.ident("I")
    assert roots(r) == {"R0"} and "Z" not in keys(r)


@scenario
def T9_key_whose_add_was_revoked_was_never_added():
    b = Builder()
    unguarded(b)
    b.write("I", "bad", "A0", [("add", "K3", 1)])
    b.write("I", "rm", "R0", [("rem", "A0")], parents=["I"])
    r = b.ident("I")
    assert "K3" not in keys(r) and ("bad",) not in r["valid"]


@scenario
def T21_keys_added_before_removal_stay():
    b = Builder()
    unguarded(b)
    b.write("I", "ok", "A0", [("add", "K3", 1)])
    b.write("I", "rm", "R0", [("rem", "A0")])
    assert "K3" in keys(b.ident("I"))


# ------------------------------------------------------------ spaces

def people(b, *names):
    for n in names:
        b.identity(n, "r" + n, admin="a" + n, devices=("p" + n,))


def valid(r):
    return {x for (x,) in r["valid"]}


def successor(r):
    return {s for (s,) in r["successor"]}


@scenario
def U7_witnessing_does_not_loop_through_members():
    b = Builder()
    people(b, "Ana", "Bob")
    b.space("S", "Ana", "aAna")
    b.swrite("S", "X", "Ana", "pAna", [("add_member", "Bob", 1)])
    b.swrite("S", "W", "Ana", "aAna", [("app",)])
    b.swrite("S", "bob", "Bob", "pBob", [("app",)])
    b.write("Ana", "lost", "aAna", [("rem", "pAna")], parents=["Ana"])
    r = b.sp("S")
    assert {"X", "W", "bob"} <= valid(r) and ("Bob", 1) in r["member"]


@scenario
def roles_are_only_given():
    # adding someone again takes nothing away: there is no lowering, and an
    # admin's additions stand whatever is written beside them or after
    b = Builder()
    people(b, "Ana", "Ben", "Cy")
    b.space("S", "Ana", "aAna")
    b.swrite("S", "e1", "Ana", "aAna", [("add_member", "Ben", 2)])
    b.swrite("S", "again", "Ana", "aAna", [("add_member", "Ben", 0)])
    b.swrite("S", "add", "Ben", "pBen", [("add_member", "Cy", 1)])
    b.swrite("S", "cy", "Cy", "pCy", [("app",)])
    b.swrite("S", "old", "Ben", "pBen", [("add_member", "Cy", 2)], parents=["e1"])
    r = b.sp("S")
    assert {"add", "cy", "old"} <= valid(r)
    assert {("Ben", 2), ("Ben", 0), ("Cy", 1), ("Cy", 2)} <= r["member"]


@scenario
def a_role_counts_from_the_entry_that_gave_it():
    b = Builder()
    people(b, "Ana", "Ben")
    b.space("S", "Ana", "aAna")
    b.swrite("S", "e1", "Ana", "aAna", [("add_member", "Ben", 0)])
    b.swrite("S", "e2", "Ana", "aAna", [("add_member", "Ben", 1)])
    b.swrite("S", "early", "Ben", "pBen", [("app",)], parents=["e1"])   # still a reader there
    b.swrite("S", "late", "Ben", "pBen", [("app",)], parents=["e2"])
    r = b.sp("S")
    assert "early" not in valid(r) and "late" in valid(r)


@scenario
def leaving_is_a_statement():
    b = Builder()
    people(b, "Ana", "Cy")
    b.space("S", "Ana", "aAna")
    b.swrite("S", "e1", "Ana", "aAna", [("add_member", "Cy", 1)])
    b.swrite("S", "bye", "Cy", "pCy", [("leave",)])
    b.swrite("S", "back", "Cy", "pCy", [("app",)])
    b.swrite("S", "old", "Cy", "pCy", [("app",)], parents=["e1"])
    r = b.sp("S")
    assert {"bye", "back", "old"} <= valid(r) and ("Cy", 1) in r["member"]


@scenario
def succession_closes_the_old_space():
    b = Builder()
    people(b, "Ana", "Ben")
    b.space("S", "Ana", "aAna")
    b.swrite("S", "e1", "Ana", "aAna", [("add_member", "Ben", 2)])
    b.swrite("S", "inflight", "Ben", "pBen", [("app",)], parents=["e1"])
    b.swrite("S", "succ", "Ana", "aAna", [("succeed", "T")], parents=["e1"])
    b.swrite("S", "after", "Ben", "pBen", [("app",)], parents=["succ", "inflight"])
    b.swrite("S", "addafter", "Ben", "pBen", [("add_member", "Ben", 2)], parents=["succ"])
    r = b.sp("S")
    assert {"succ", "inflight"} <= valid(r) and not {"after", "addafter"} & valid(r)
    assert successor(r) == {"T"}


@scenario
def only_the_owner_ends_a_space():
    b = Builder()
    people(b, "Ana", "Ben", "Eve")
    b.space("S", "Ana", "aAna")
    b.swrite("S", "e1", "Ana", "aAna", [("add_member", "Ben", 2)])
    b.swrite("S", "coup", "Ben", "pBen", [("succeed", "B")])
    b.swrite("S", "crown", "Ben", "pBen", [("add_member", "Ben", 3)], parents=["e1"])
    b.swrite("S", "eve", "Eve", "pEve", [("succeed", "E")], parents=["S"])
    b.swrite("S", "work", "Ana", "aAna", [("app",)])
    r = b.sp("S")
    assert not {"coup", "crown", "eve"} & valid(r) and "work" in valid(r)
    assert not successor(r) and {m for (m, ro) in r["member"] if ro == 3} == {"Ana"}


@scenario
def of_two_successors_the_smallest_id_stands():
    # two of the owner's devices each succeed before hearing of the other
    b = Builder()
    people(b, "Ana", "Ben")
    b.space("S", "Ana", "aAna")
    b.swrite("S", "e1", "Ana", "aAna", [("add_member", "Ben", 1)])
    b.swrite("S", "s2", "Ana", "aAna", [("succeed", "T2")], parents=["e1"])
    b.swrite("S", "s1", "Ana", "pAna", [("succeed", "T1")], parents=["e1"])
    b.swrite("S", "x", "Ben", "pBen", [("app",)], parents=["s2"])
    r = b.sp("S")
    assert {"s1", "s2"} <= valid(r) and "x" not in valid(r) and successor(r) == {"T1"}
    # a succeed that descends from one is invalid like any entry there, and
    # names nothing, however small the id it names
    b.swrite("S", "s0", "Ana", "aAna", [("succeed", "T0")], parents=["s1"])
    r = b.sp("S")
    assert "s0" not in valid(r) and successor(r) == {"T1"}


@scenario
def V2_a_stolen_phone_s_succession_stands_or_falls_with_its_key():
    b = Builder()
    people(b, "Ana", "Ben")
    b.space("S", "Ana", "aAna")
    b.swrite("S", "e1", "Ana", "aAna", [("add_member", "Ben", 1)])
    b.swrite("S", "b1", "Ben", "pBen", [("app",)])
    # a thief holding Ana's phone succeeds the space, from an old point
    b.swrite("S", "t", "Ana", "pAna", [("succeed", "T")], parents=["e1"])
    b.swrite("S", "b2", "Ben", "pBen", [("app",)], parents=["t", "b1"])
    r = b.sp("S")
    assert successor(r) == {"T"} and "b1" in valid(r) and "b2" not in valid(r)
    # Ana removes the phone. The succeed is void, the space is open again,
    # and nothing honest was lost
    b.write("Ana", "rm", "aAna", [("rem", "pAna")])
    r = b.sp("S")
    assert not successor(r) and "t" not in valid(r) and {"e1", "b1", "b2"} <= valid(r)
    # or she keeps it, and puts things right in the successor. A keep counts
    # by its signature alone, so it works in the space it closes
    b.swrite("S", "k", "Ana", "aAna", [("keep", "pAna", ("t",))], parents=["t"], head="rm")
    r = b.sp("S")
    assert successor(r) == {"T"} and "t" in valid(r) and not {"b2", "k"} & valid(r)


@scenario
def a_group_change_survives_the_phone_that_made_it():
    # D334: the laptop followed, and built on both
    b = Builder()
    people(b, "Ana", "Ben")
    # a plain genesis by the phone is witnessed by the laptop building on it
    b.space("S", "Ana", "pAna")
    b.swrite("S", "w", "Ana", "aAna", [("add_member", "Ben", 1)])
    # so are a succeed by the phone and the successor's genesis
    b.space("T", "Ana", "pAna", members=[("Ana", 3), ("Ben", 1)], succeeds="S", cut=("w",))
    b.swrite("S", "s", "Ana", "pAna", [("succeed", "T")])
    b.swrite("T", "tb", "Ben", "pBen", [("app",)])
    b.swrite("S", "ack", "Ana", "aAna", [], parents=["s"])
    b.swrite("T", "tw", "Ana", "aAna", [])
    b.write("Ana", "rm", "aAna", [("rem", "pAna")])
    r = b.sp("S")
    assert {"S", "w", "s"} <= valid(r) and "ack" not in valid(r) and successor(r) == {"T"}
    assert {"T", "tb", "tw"} <= valid(b.sp("T"))
    assert walk(b.w, "S", "Ben") == (("S", "T"), "here")
    # nothing of hers built on them: they wait for her, and one keep in each
    # brings the change back
    c = Builder()
    people(c, "Ana", "Ben")
    c.space("S", "Ana", "aAna", members=[("Ana", 3), ("Ben", 1)])
    c.space("T", "Ana", "pAna", members=[("Ana", 3), ("Ben", 1)], succeeds="S", cut=("S",))
    c.swrite("S", "s", "Ana", "pAna", [("succeed", "T")])
    c.swrite("T", "tb", "Ben", "pBen", [("app",)])
    c.write("Ana", "rm", "aAna", [("rem", "pAna")])
    assert not successor(c.sp("S")) and not valid(c.sp("T"))
    c.swrite("S", "k", "Ana", "aAna", [("keep", "pAna", ("s",))], parents=["s"], head="rm")
    c.swrite("T", "k2", "Ana", "aAna", [("keep", "pAna", ("T",))], head="rm")
    assert walk(c.w, "S", "Ben") == (("S", "T"), "here") and "tb" in valid(c.sp("T"))


@scenario
def a_hand_on_is_kept_never_witnessed():
    b = Builder()
    people(b, "Ana", "Ben", "Cy")
    b.space("S", "Ana", "aAna", members=[("Ana", 3), ("Ben", 1), ("Cy", 1)])
    b.space("T", "Ben", "aBen", members=[("Ben", 3), ("Ana", 2), ("Cy", 1)], succeeds="S",
            cut=("S",))
    b.swrite("S", "s", "Ana", "pAna", [("succeed", "T", "Ben")])
    assert walk(b.w, "S", "Cy") == (("S",), "offer")
    # the laptop builds on it, which keeps nothing
    b.swrite("S", "on", "Ana", "aAna", [], parents=["s"])
    b.write("Ana", "rm", "aAna", [("rem", "pAna")])
    assert not successor(b.sp("S"))
    b.swrite("S", "k", "Ana", "aAna", [("keep", "pAna", ("s",))], parents=["s"], head="rm")
    assert successor(b.sp("S")) == {"T"}


@scenario
def a_hand_on_that_does_not_say_so_is_not_followed():
    # a thief leaves out the new owner, so that Ana's laptop would vouch for
    # the change like an ordinary one: it is not what it says, to everyone
    for told, owner in ((None, "Mal"), ("Mal", "Ana"), ("Ben", "Mal")):
        b = Builder()
        people(b, "Ana", "Ben", "Mal")
        b.space("S", "Ana", "aAna", members=[("Ana", 3), ("Ben", 1)])
        b.space("T", owner, "a" + owner, members=[(owner, 3), ("Ben", 1)], succeeds="S",
                cut=("S",))
        op = ("succeed", "T", told) if told else ("succeed", "T")
        b.swrite("S", "s", "Ana", "pAna", [op])
        assert walk(b.w, "S", "Ben") == (("S",), "mismatch"), (told, owner)


@scenario
def a_space_with_no_owner_never_ends():
    b = Builder()
    people(b, "Ana", "Ben", "Cy")
    b.space("R", "Ana", "aAna", members=[("Ana", 1), ("Ben", 1)])
    b.swrite("R", "m1", "Ben", "pBen", [("app",)])
    b.swrite("R", "add", "Ana", "aAna", [("add_member", "Cy", 0)], parents=["m1"])
    b.swrite("R", "pa", "Ana", "aAna", [("succeed", "T")], parents=["m1"])
    b.swrite("R", "pb", "Ben", "pBen", [("succeed", "T")], parents=["pa"])
    b.swrite("R", "m2", "Ana", "aAna", [("app",)], parents=["pb"])
    r = b.sp("R")
    # nobody may add to it, and nobody's succeed, nor both, ends it
    assert {"m1", "m2"} <= valid(r) and not {"add", "pa", "pb"} & valid(r), valid(r)
    assert not successor(r)


@scenario
def a_genesis_names_one_owner_its_author_or_none():
    for members in ([("Ana", 3), ("Ben", 3)],      # two owners
                    [("Ana", 1), ("Ben", 3)],      # an owner who did not write it
                    [("Ana", 1), ("Ben", 2)],      # no owner, yet an admin
                    [("Ben", 1)]):                 # its author is not in it
        b = Builder()
        people(b, "Ana", "Ben")
        b.space("S", "Ana", "aAna", members=members)
        b.swrite("S", "x", "Ben", "pBen", [("app",)])
        assert not valid(b.sp("S")), members


@scenario
def removed_device_entries_need_a_witness():
    b = Builder()
    people(b, "Ana")
    b.space("S", "Ana", "aAna")
    b.swrite("S", "p1", "Ana", "pAna", [("app",)])           # seen by the laptop
    b.swrite("S", "w", "Ana", "aAna", [("app",)])
    b.swrite("S", "p2", "Ana", "pAna", [("app",)], parents=["p1"])   # never seen
    b.write("Ana", "rm", "aAna", [("rem", "pAna")])
    r = b.sp("S")
    assert "p1" in valid(r) and "p2" not in valid(r)
    b.swrite("S", "k", "Ana", "aAna", [("keep", "pAna", ("p2",))], head="rm")
    assert "p2" in valid(b.sp("S"))


@scenario
def a_removed_device_s_additions_fall_with_it():
    # the one way an entry is voided from outside its own past: a signature
    # it rests on stops counting
    b = Builder()
    people(b, "Ana", "Ben")
    b.space("S", "Ana", "aAna")
    b.swrite("S", "add", "Ana", "pAna", [("add_member", "Ben", 1)])
    b.swrite("S", "ben", "Ben", "pBen", [("app",)])
    assert {"add", "ben"} <= valid(b.sp("S"))
    b.write("Ana", "rm", "aAna", [("rem", "pAna")])
    r = b.sp("S")
    assert not {"add", "ben"} & valid(r) and ("Ben", 1) not in r["member"]
    b.swrite("S", "k", "Ana", "aAna", [("keep", "pAna", ("add",))], head="rm")
    assert {"add", "ben"} <= valid(b.sp("S"))


@scenario
def a_group_outlives_the_phone_that_started_it():
    # D338: Ana's one phone started the group, said something, and added Ben
    # and Cy; the phone is lost, and the new one has written nothing there
    b = Builder()
    people(b, "Ana", "Ben", "Cy", "Mal")
    b.space("S", "Ana", "pAna")
    b.swrite("S", "a1", "Ana", "pAna", [("app",)])
    b.swrite("S", "addB", "Ana", "pAna", [("add_member", "Ben", 2)])
    b.swrite("S", "addC", "Ana", "pAna", [("add_member", "Cy", 1)])
    b.swrite("S", "b1", "Ben", "pBen", [("app",)])
    b.swrite("S", "c1", "Cy", "pCy", [("app",)])
    b.swrite("S", "a2", "Ana", "pAna", [("app",)])
    before = b.heads("Ana")[-1]
    b.write("Ana", "rm", "aAna", [("rem", "pAna")])
    assert not valid(b.sp("S")) and not b.sp("S")["member"]
    # what others rest on is kept alone: the group goes on for them, and
    # what Ana said, before the additions or after, waits for her
    b.swrite("S", "k", "Ana", "aAna", [("keep", "pAna", ("S", "addB", "addC"), "alone")],
             head="rm")
    r = b.sp("S")
    assert {"S", "addB", "addC", "b1", "c1", "k"} <= valid(r) and not {"a1", "a2"} & valid(r)
    assert r["member"] == {("Ana", 3), ("Ben", 2), ("Cy", 1)}
    # whoever has the phone adds someone now, with old parents: not listed,
    # so it does not count, nor what they write
    b.swrite("S", "late", "Ana", "pAna", [("add_member", "Mal", 2)], parents=["a1"], head=before)
    b.swrite("S", "m1", "Mal", "pMal", [("app",)], parents=["late"])
    r = b.sp("S")
    assert not {"late", "m1"} & valid(r) and ("Mal", 2) not in r["member"]
    # her review keeps the rest
    b.swrite("S", "k2", "Ana", "aAna", [("keep", "pAna", ("a2",))], head="rm")
    r = b.sp("S")
    assert {"a1", "a2"} <= valid(r) and not {"late", "m1"} & valid(r)


@scenario
def keeping_an_addition_alone_keeps_nothing_before_it():
    # the same entry, kept alone and kept as any keep does: only the second
    # vouches for what the phone wrote before it
    for alone in (True, False):
        b = Builder()
        people(b, "Ana", "Ben")
        b.space("S", "Ana", "aAna")
        b.swrite("S", "thief", "Ana", "pAna", [("app",)])
        b.swrite("S", "add", "Ana", "pAna", [("add_member", "Ben", 1)])
        b.write("Ana", "rm", "aAna", [("rem", "pAna")])
        b.swrite("S", "k", "Ana", "aAna",
                 [("keep", "pAna", ("add",)) + (("alone",) if alone else ())], head="rm")
        assert "add" in valid(b.sp("S")) and ("thief" in valid(b.sp("S"))) != alone
    # and for its own key, a phone keeps nothing this way either
    b = Builder()
    people(b, "Ana", "Ben")
    b.space("S", "Ana", "aAna")
    b.swrite("S", "add", "Ana", "pAna", [("add_member", "Ben", 1)])
    b.swrite("S", "self", "Ana", "pAna", [("keep", "pAna", ("add",), "alone")])
    b.write("Ana", "rm", "aAna", [("rem", "pAna")])
    assert "add" not in valid(b.sp("S"))


@scenario
def U13_keep_after_recovery_from_nothing():
    b = Builder()
    guarded(b, "Ana")
    b.space("S", "Ana", "A0")
    b.swrite("S", "old", "Ana", "D0", [("app",)])
    b.write("Ana", "rec", "N", [("recover", "N", (), "Ana")])
    confirm(b, "G1", "c1", "rec")
    confirm(b, "G2", "c2", "rec")
    b.write("Ana", "n1", "N", [("add", "A9", 2)])
    r = b.sp("S")
    assert not {"old", "S"} & valid(r)
    b.swrite("S", "k", "Ana", "A9",
             [("keep", "D0", ("old",)), ("keep", "A0", ("S",))], head="n1")
    r = b.sp("S")
    assert {"S", "old", "k"} <= valid(r), r["valid"]


@scenario
def a_frozen_member_keeps_what_it_wrote_before_the_cut():
    # freezing cuts an identity off from its cut (D146): what it wrote
    # citing a head before the cut stands, whenever it arrives; what cites
    # a head past it is held for good
    b = Builder()
    people(b, "Ana")
    b.identity("Tom", "R0", admin="aTom")
    b.space("S", "Ana", "aAna")
    b.swrite("S", "e1", "Ana", "aAna", [("add_member", "Tom", 1)])
    b.swrite("S", "t1", "Tom", "aTom", [("app",)])
    b.write("Tom", "own", "R0", [("add", "R1", 3), ("rem", "R0")])
    b.write("Tom", "thief", "R0", [("add", "R2", 3), ("rem", "R0")], parents=["Tom"])
    r = b.ident("Tom")
    assert r["frozen"] and r["ambiguous"] and cut(r) == {"own", "thief"}, r["cut"]
    b.swrite("S", "t2", "Tom", "aTom", [("app",)], head="Tom")
    b.swrite("S", "t3", "Tom", "aTom", [("app",)], head="own")
    b.swrite("S", "t4", "Tom", "aTom", [("app",)], head="thief")
    r = b.sp("S")
    assert {"t1", "t2"} <= valid(r) and not {"t3", "t4"} & valid(r), r["valid"]
    # nothing later unfreezes it, or releases what it holds
    b.write("Tom", "more", "aTom", [("add", "D9", 1)], parents=["own", "thief"])
    b.swrite("S", "t5", "Tom", "D9", [("app",)], head="more")
    r = b.sp("S")
    assert {"t1", "t2"} <= valid(r) and not {"t3", "t4", "t5"} & valid(r), r["valid"]


def cut(r):
    return {c for (c,) in r["cut"]}


def contest(b, name="Tom"):
    """A guarded member whose phrase a thief holds: both replace the root."""
    for g in ("G1", "G2", "G3"):
        if g not in b.w.entries:
            b.identity(g, "r" + g, admin="a" + g, devices=("d" + g,))
    b.identity(name, "R0", admin="aTom", devices=("pTom",),
               guardians=("G1", "G2", "G3"), threshold=2)


@scenario
def a_contested_member_s_entries_count_only_before_the_cut():
    b = Builder()
    people(b, "Ana")
    contest(b)
    b.space("S", "Ana", "aAna")
    b.swrite("S", "add", "Ana", "aAna", [("add_member", "Tom", 1)])
    b.write("Tom", "pre", "aTom", [("add", "qTom", 1)])
    b.write("Tom", "own", "R0", [("add", "R1", 3), ("rem", "R0")])
    b.write("Tom", "thief", "R0", [("add", "R2", 3), ("rem", "R0")], parents=["pre"])
    # the thief's root adds a device of its own: a root entry, so it waits
    b.write("Tom", "tdev", "R2", [("add", "X1", 1)], parents=["thief"])
    r = b.ident("Tom")
    assert r["contested"] and not r["frozen"] and cut(r) == {"own", "thief"}, r["cut"]
    assert "X1" not in keys(r)
    b.swrite("S", "before", "Tom", "pTom", [("app",)], head="pre")
    b.swrite("S", "mine", "Tom", "pTom", [("app",)], head="own")     # the person's own
    b.swrite("S", "theirs", "Tom", "aTom", [("app",)], head="thief")  # a stolen admin key
    b.swrite("S", "x1", "Tom", "X1", [("app",)], head="tdev")
    r = b.sp("S")
    assert "before" in valid(r), r["valid"]
    assert not {"mine", "theirs", "x1"} & valid(r), r["valid"]
    # a held entry witnesses nothing: the person's admin builds on a phone
    # entry, past the cut, and the phone is then removed
    b.swrite("S", "p2", "Tom", "pTom", [("app",)], head="pre")
    b.swrite("S", "on", "Tom", "aTom", [("app",)], parents=["p2"], head="own")
    b.write("Tom", "rmp", "aTom", [("rem", "pTom")], parents=["own"])
    r = b.sp("S")
    assert not {"p2", "on", "before"} & valid(r), r["valid"]


@scenario
def a_recovery_releases_what_kept_keys_wrote():
    b = Builder()
    people(b, "Ana")
    contest(b)
    b.space("S", "Ana", "aAna")
    b.swrite("S", "add", "Ana", "aAna", [("add_member", "Tom", 1)])
    b.write("Tom", "own", "R0", [("add", "R1", 3), ("rem", "R0")])
    b.write("Tom", "thief", "R0", [("add", "R2", 3), ("rem", "R0")], parents=["Tom"])
    b.write("Tom", "tdev", "R2", [("add", "X1", 1)], parents=["thief"])
    b.swrite("S", "mine", "Tom", "pTom", [("app",)], head="own")
    b.swrite("S", "admin", "Tom", "aTom", [("app",)], head="own")
    b.swrite("S", "x1", "Tom", "X1", [("app",)], head="tdev")
    assert not {"mine", "admin", "x1"} & valid(b.sp("S"))
    # the guardians recover, keeping the phone and not the admin key
    b.write("Tom", "rec", "N", [("recover", "N", ("pTom",), "Tom")], parents=["own"])
    confirm(b, "G1", "c1", "rec")
    confirm(b, "G2", "c2", "rec")
    r = b.ident("Tom")
    assert not r["ambiguous"] and not cut(r) and roots(r) == {"N"}, r
    r = b.sp("S")
    assert "mine" in valid(r), r["valid"]
    assert not {"admin", "x1"} & valid(r), r["valid"]


@scenario
def a_settled_contest_is_no_part_of_a_later_cut():
    # a recovery that builds on both sides settles the first contest; a
    # second contest after it cuts only from its own forks
    b = Builder()
    people(b, "Ana")
    contest(b)
    b.space("S", "Ana", "aAna")
    b.swrite("S", "add", "Ana", "aAna", [("add_member", "Tom", 1)])
    b.write("Tom", "own", "R0", [("add", "R1", 3), ("rem", "R0")])
    b.write("Tom", "thief", "R0", [("add", "R2", 3), ("rem", "R0")], parents=["Tom"])
    b.write("Tom", "rec", "N", [("recover", "N", ("pTom",), "Tom")], parents=["own", "thief"])
    confirm(b, "G1", "c1", "rec")
    confirm(b, "G2", "c2", "rec")
    assert not b.ident("Tom")["ambiguous"]
    b.write("Tom", "own2", "N", [("add", "N1", 3), ("rem", "N")], parents=["rec"])
    b.write("Tom", "thief2", "N", [("add", "N2", 3), ("rem", "N")], parents=["rec"])
    r = b.ident("Tom")
    assert r["contested"] and cut(r) == {"own2", "thief2"}, r["cut"]
    b.swrite("S", "after", "Tom", "pTom", [("app",)], head="rec")
    b.swrite("S", "held", "Tom", "pTom", [("app",)], head="own2")
    r = b.sp("S")
    assert "after" in valid(r) and "held" not in valid(r), r["valid"]


@scenario
def a_stolen_device_key_with_old_parents_counts_until_removed():
    # the cut stops nothing written citing a head before it: a thief with
    # the phone writes as of before. The person's admin key, from before the
    # cut, keeps its power to remove the phone; revocation then discards
    # what the phone wrote outside the removal's past, unwitnessed
    b = Builder()
    people(b, "Ana")
    contest(b)
    b.space("S", "Ana", "aAna")
    b.swrite("S", "add", "Ana", "aAna", [("add_member", "Tom", 1)])
    b.write("Tom", "own", "R0", [("add", "R1", 3), ("rem", "R0")])
    b.write("Tom", "thief", "R0", [("add", "R2", 3), ("rem", "R0")], parents=["Tom"])
    b.swrite("S", "old", "Tom", "pTom", [("app",)], head="Tom")
    assert "old" in valid(b.sp("S"))
    b.write("Tom", "rm", "aTom", [("rem", "pTom")], parents=["own"])
    r = b.ident("Tom")
    assert r["contested"] and "pTom" not in keys(r), keys(r)
    assert "old" not in valid(b.sp("S"))


@scenario
def guardians_who_decided_both_ways_cut_at_both_decisions():
    b = Builder()
    people(b, "Ana")
    contest(b)
    b.space("S", "Ana", "aAna")
    b.swrite("S", "add", "Ana", "aAna", [("add_member", "Tom", 1)])
    b.write("Tom", "w", "aTom", [("add", "qTom", 1)])
    b.write("Tom", "rec1", "N1", [("recover", "N1", ("pTom",), "Tom")])
    confirm(b, "G1", "c1", "rec1")
    confirm(b, "G2", "c2", "rec1")
    b.write("Tom", "rec2", "N2", [("recover", "N2", ("pTom",), "Tom")], parents=["w"])
    confirm(b, "G2", "c2b", "rec2", parents=["G2"])
    confirm(b, "G3", "c3", "rec2")
    r = b.ident("Tom")
    assert r["frozen"] and cut(r) == {"rec1", "rec2"}, r["cut"]
    b.swrite("S", "before", "Tom", "pTom", [("app",)], head="w")
    b.swrite("S", "one", "Tom", "pTom", [("app",)], head="rec1")
    b.swrite("S", "two", "Tom", "pTom", [("app",)], head="rec2")
    r = b.sp("S")
    assert "before" in valid(r) and not {"one", "two"} & valid(r), r["valid"]
    # a decision under a policy its own past had replaced: the decision
    # alone is the cut, since the change before it is agreed
    c = Builder()
    contest(c)
    for h in ("H1", "H2", "H3"):
        c.identity(h, "r" + h, admin="a" + h)
    c.write("Tom", "s", "aTom", [("policy", "Tom", ("H1", "H2", "H3"), 2)])
    confirm(c, "G1", "c1", "s")
    confirm(c, "G2", "c2", "s")
    c.write("Tom", "rec", "N", [("recover", "N", (), "Tom")])
    confirm(c, "G1", "c1b", "rec")
    confirm(c, "G2", "c2b", "rec")
    r = c.ident("Tom")
    assert r["frozen"] and cut(r) == {"rec"}, r["cut"]


@scenario
def what_was_written_on_a_change_stands_past_a_late_decision():
    # former guardians decide under the policy the person had already
    # replaced. The cut is the last agreed state: their decision alone. What
    # the person wrote on the change, which both claims agree on, stands
    b = Builder()
    people(b, "Ana")
    contest(b)
    for h in ("H1", "H2", "H3"):
        b.identity(h, "r" + h, admin="a" + h)
    b.space("S", "Ana", "aAna")
    b.swrite("S", "add", "Ana", "aAna", [("add_member", "Tom", 1)])
    b.write("Tom", "s", "aTom", [("policy", "Tom", ("H1", "H2", "H3"), 2)])
    confirm(b, "G1", "c1", "s")
    confirm(b, "G2", "c2", "s")
    b.write("Tom", "w", "aTom", [("add", "qTom", 1)], parents=["s"])
    b.write("Tom", "rec", "N", [("recover", "N", (), "Tom")], parents=["s"])
    confirm(b, "G1", "c1b", "rec")
    confirm(b, "G2", "c2b", "rec")
    r = b.ident("Tom")
    assert r["frozen"] and cut(r) == {"rec"}, r["cut"]
    assert "qTom" in keys(r) and roots(r) == {"R0"}, r
    b.swrite("S", "on_s", "Tom", "pTom", [("app",)], head="s")
    b.swrite("S", "on_w", "Tom", "qTom", [("app",)], head="w")
    b.swrite("S", "late", "Tom", "pTom", [("app",)], head="rec")
    r = b.sp("S")
    assert {"on_s", "on_w"} <= valid(r), r["valid"]
    assert "late" not in valid(r), r["valid"]
    # a head that holds both the change's work and the decision is past it
    b.write("Tom", "both", "aTom", [("add", "zTom", 1)], parents=["w", "rec"])
    b.swrite("S", "z", "Tom", "zTom", [("app",)], head="both")
    r = b.sp("S")
    assert {"on_s", "on_w"} <= valid(r) and not {"late", "z"} & valid(r), r["valid"]


@scenario
def an_identity_that_is_not_ambiguous_has_no_cut():
    b = Builder()
    contest(b)
    b.write("Tom", "own", "R0", [("add", "R1", 3), ("rem", "R0")])
    b.write("Tom", "own2", "R1", [("add", "R3", 3), ("rem", "R1")])
    r = b.ident("Tom")
    assert not r["ambiguous"] and not cut(r) and not r["past_cut"], r


# ------------------------------------------------------------ guardian webs

def mutual(b):
    """A and B guard each other; G guards both. Threshold 2 of 2."""
    b.identity("G", "rG", admin="aG", devices=("dG",))
    b.identity("A", "RA", admin="aA", devices=("DA",), guardians=("B", "G"), threshold=2)
    b.identity("B", "RB", admin="aB", devices=("DB",), guardians=("A", "G"), threshold=2)


@scenario
def mutual_guardians_recover_concurrently():
    b = Builder()
    mutual(b)
    b.write("A", "rA", "NA", [("recover", "NA", ("DA",), "A")])
    b.write("B", "rB", "NB", [("recover", "NB", ("DB",), "B")])
    # each confirms the other's recovery with the root its own recovery replaces
    confirm(b, "B", "cB", "rA", signer="RB")
    confirm(b, "A", "cA", "rB", signer="RA")
    confirm(b, "G", "cG1", "rA")
    confirm(b, "G", "cG2", "rB")
    for x, n, d in (("A", "NA", "DA"), ("B", "NB", "DB")):
        r = b.ident(x)
        assert roots(r) == {n} and keys(r) == {d} and not r["frozen"], (x, r)
    # the same answer whichever identity is evaluated first, from scratch
    for order in (("A", "B"), ("B", "A")):
        c = Builder()
        mutual(c)
        for e in sorted(b.w.entries.values(), key=lambda e: list(b.w.entries).index(e.id)):
            if e.id not in c.w.entries:
                c.w.put(e, b.w._kind[e.log])
        got = [roots(c.ident(x)) for x in order]
        assert got == [roots(b.ident(x)) for x in order], (order, got)


@scenario
def mutual_guardians_confirm_after_own_recovery():
    b = Builder()
    mutual(b)
    b.write("A", "rA", "NA", [("recover", "NA", ("DA",), "A")])
    confirm(b, "B", "cB", "rA", signer="RB")
    confirm(b, "G", "cG1", "rA")
    assert roots(b.ident("A")) == {"NA"}
    b.write("B", "rB", "NB", [("recover", "NB", (), "B")])
    # A's new root confirms B's recovery, and so does G. Judged as of its own
    # past, which holds no confirmation of A's recovery, NA is not yet A's
    # root there, and only a root confirms (D186), so A's vote does not count.
    # In the spec guardians act through personas, which have no guardians and
    # are never recovered, so this does not arise.
    confirm(b, "A", "cA", "rB", signer="NA")
    confirm(b, "G", "cG2", "rB")
    assert roots(b.ident("B")) == {"RB"} and roots(b.ident("A")) == {"NA"}


def race(b, x, root, parents):
    """A phrase thief and the owner both replace root `root`."""
    b.write(x, x + "own", root, [("add", root + "1", 3), ("rem", root)], parents)
    b.write(x, x + "thief", root, [("add", root + "T", 3), ("rem", root)], parents)


@scenario
def frozen_guardian_confirmation_does_not_count():
    b = Builder()
    guarded(b)                                     # G1-G3 have no guardians
    race(b, "G1", "rG1", ["G1"])
    assert b.ident("G1")["frozen"]
    b.write("I", "rec", "N", [("recover", "N", (), "I")])
    confirm(b, "G1", "c1", "rec")                  # sees both sides: frozen
    confirm(b, "G2", "c2", "rec")
    assert not effect(b.ident("I"))
    confirm(b, "G3", "c3", "rec")
    assert effect(b.ident("I")) == {"rec"}


@scenario
def guardian_frozen_later_keeps_earlier_confirmation():
    b = Builder()
    guarded(b)
    b.write("I", "rec", "N", [("recover", "N", (), "I")])
    confirm(b, "G1", "c1", "rec")
    confirm(b, "G2", "c2", "rec")
    race(b, "G1", "rG1", ["G1"])                   # concurrent with c1
    r = b.ident("I")
    assert b.ident("G1")["frozen"] and effect(r) == {"rec"} and not r["frozen"]


@scenario
def concession_thief_of_frozen_guardian_still_votes_once():
    """Judging a confirmation as of its own past means a thief holding a
    guardian's phrase can confirm on its own branch even after the guardian
    is frozen. It is one vote, however many branches the thief writes."""
    b = Builder()
    guarded(b)
    race(b, "G1", "rG1", ["G1"])
    b.write("I", "rec", "N", [("recover", "N", (), "I")])
    b.write("G1", "m1", "rG1T", [("add", "k1", 2)], ["G1thief"])
    b.write("G1", "m2", "rG1T", [("add", "k2", 2)], ["G1thief"])
    confirm(b, "G1", "t1", "rec", signer="rG1T", parents=["m1"])
    confirm(b, "G1", "t2", "rec", signer="rG1T", parents=["m2"])
    assert not effect(b.ident("I"))                # one guardian, two branches
    confirm(b, "G2", "c2", "rec")
    assert effect(b.ident("I")) == {"rec"}         # the stolen vote counted



# ------------------------------------------------------------ cold review V

@scenario
def V3_power_is_fixed_by_the_first_add_and_removals_go_down():
    b = Builder()
    b.identity("I", "R0", admin="A0")
    b.write("I", "e1", "A0", [("add", "A1", 2)])
    b.write("I", "t1", "A1", [("add", "A0", 1)])       # re-adding a named key
    b.write("I", "t2", "A1", [("rem", "A0")])          # an admin removing an admin
    r = b.ident("I")
    assert keys(r) == {"A0", "A1"}, keys(r)
    assert ("t1",) not in r["valid"] and ("t2",) not in r["valid"]
    # two concurrent first adds at different powers: the key never counts
    c = Builder()
    c.identity("I", "R0", admin="A0")
    c.write("I", "x", "A0", [("add", "K", 1)], parents=["I"])
    c.write("I", "y", "R0", [("add", "K", 2)], parents=["I"])
    assert "K" not in keys(c.ident("I"))


def guarded4(b):
    for g in ("G1", "G2", "G3", "G4"):
        b.identity(g, "r" + g, admin="a" + g, devices=("d" + g,))
    b.identity("I", "R0", admin="A0", devices=("D0",),
               guardians=("G1", "G2", "G3", "G4"), threshold=3)


@scenario
def V4_honest_guardians_following_the_chain_rule_do_not_freeze():
    b = Builder()
    guarded(b)
    b.write("I", "rec", "N", [("recover", "N", ("A0",), "I")])
    confirm(b, "G1", "c1", "rec")
    confirm(b, "G2", "c2", "rec")
    b.write("I", "S", "N", [("policy", "I", ("G1", "G2", "G3"), 2)])
    assert may_confirm(b.w, set(b.w.entries), "G1", "S")
    confirm(b, "G1", "c1s", "S")
    b.write("I", "rec2", "N2", [("recover", "N2", ("A0",), "I")])
    assert not may_confirm(b.w, set(b.w.entries), "G1", "rec2")   # S is not dead
    assert may_confirm(b.w, set(b.w.entries), "G2", "rec2")
    confirm(b, "G2", "c2r", "rec2")
    confirm(b, "G3", "c3r", "rec2")
    r = b.ident("I")
    assert "rec2" in effect(r) and not r["frozen"]
    # G3 has confirmed rec2, which has S in its past: it may not confirm S
    assert not may_confirm(b.w, set(b.w.entries), "G3", "S")
    confirm(b, "G3", "c3s", "S")                   # a guardian breaking the rule
    assert b.ident("I")["frozen"]


@scenario
def V9_a_split_vote_dies_and_the_guardians_move_on():
    b = Builder()
    guarded4(b)
    b.write("I", "S1", "A0", [("policy", "I", ("G1", "G2", "G3"), 2)], parents=["I"])
    b.write("I", "S2", "D0", [("policy", "I", ("G2", "G3", "G4"), 2)], parents=["I"])
    for g, d in (("G1", "S1"), ("G2", "S1"), ("G3", "S2"), ("G4", "S2")):
        assert may_confirm(b.w, set(b.w.entries), g, d)
        confirm(b, g, "c" + g + d, d)
    b.write("I", "rec", "N", [("recover", "N", ("A0",), "I")], parents=["S1", "S2"])
    for g in ("G1", "G2", "G3"):
        assert may_confirm(b.w, set(b.w.entries), g, "rec"), g
        confirm(b, g, "c" + g + "rec", "rec")
    r = b.ident("I")
    assert "rec" in effect(r) and roots(r) == {"N"} and not r["frozen"]
    # with five guardians, a 2-2 split is not dead until the fifth acts
    c = Builder()
    for g in ("G1", "G2", "G3", "G4", "G5"):
        c.identity(g, "r" + g, admin="a" + g)
    c.identity("I", "R0", admin="A0", guardians=("G1", "G2", "G3", "G4", "G5"), threshold=3)
    c.write("I", "S1", "A0", [("policy", "I", ("G1",), 1)], parents=["I"])
    c.write("I", "S2", "R0", [("policy", "I", ("G2",), 1)], parents=["I"])
    for g, d in (("G1", "S1"), ("G2", "S1"), ("G3", "S2"), ("G4", "S2")):
        confirm(c, g, "c" + g + d, d)
    c.write("I", "rec", "N", [("recover", "N", (), "I")], parents=["S1", "S2"])
    assert not may_confirm(c.w, set(c.w.entries), "G1", "rec")
    assert may_confirm(c.w, set(c.w.entries), "G5", "S1")


@scenario
def V9_dead_means_it_can_no_longer_reach_its_threshold():
    # three guardians, threshold 2: one confirmation of a concurrent change
    # leaves two guardians who could still approve, so the change is not dead
    b = Builder()
    guarded(b)
    b.write("I", "S1", "A0", [("policy", "I", ("G1", "G2", "G3"), 2)], parents=["I"])
    b.write("I", "S2", "D0", [("policy", "I", ("G1", "G2"), 2)], parents=["I"])
    confirm(b, "G1", "c1", "S1")
    confirm(b, "G2", "c2", "S2")
    b.write("I", "D", "N", [("recover", "N", (), "I")], parents=["S1", "S2"])
    assert not may_confirm(b.w, set(b.w.entries), "G1", "D")
    assert not may_confirm(b.w, set(b.w.entries), "G2", "D")
    assert may_confirm(b.w, set(b.w.entries), "G3", "S1")

@scenario
def V5_a_root_removed_by_recovery_cannot_change_an_unguarded_policy():
    b = Builder()
    guarded(b)
    for x in ("X1", "X2", "X3"):
        b.identity(x, "r" + x, admin="a" + x)
    b.write("I", "rec", "N", [("recover", "N", ("A0",), "I")])
    confirm(b, "G1", "c1", "rec")
    confirm(b, "G2", "c2", "rec")
    b.write("I", "S1", "N", [("policy", "I", (), 0, "N")])          # N controls
    confirm(b, "G1", "c1s", "S1")
    confirm(b, "G2", "c2s", "S1")
    b.write("I", "S2", "R0", [("policy", "S1", ("X1", "X2", "X3"), 2)])
    confirm(b, "X1", "x1", "S2")
    confirm(b, "X2", "x2", "S2")
    b.write("I", "rec3", "T", [("recover", "T", (), "S2")])
    confirm(b, "X1", "x1r", "rec3")
    confirm(b, "X2", "x2r", "rec3")
    r = b.ident("I")
    assert effect(r) == {"rec", "S1"} and roots(r) == {"N"} and not r["frozen"], r
    # the controller can name guardians again
    b.write("I", "S3", "N", [("policy", "S1", ("G1", "G2", "G3"), 2)], parents=["S1"])
    assert "S3" in effect(b.ident("I"))


@scenario
def V6_freezing_an_author_voids_nothing_in_a_space():
    b = Builder()
    guarded(b, "Ana")
    people(b, "Ben")
    for h in ("H1", "H2", "H3"):
        b.identity(h, "r" + h, admin="a" + h)
    b.space("S", "Ana", "A0")
    b.swrite("S", "e1", "Ana", "A0", [("add_member", "Ben", 1)])
    b.swrite("S", "ben", "Ben", "pBen", [("app",)])
    b.swrite("S", "last", "Ana", "A0", [("app",)])
    b.write("Ana", "s", "A0", [("policy", "Ana", ("H1", "H2", "H3"), 2)])
    confirm(b, "G1", "c1", "s")
    confirm(b, "G2", "c2", "s")
    # years later, former guardians act on the replaced policy
    b.write("Ana", "rec", "N", [("recover", "N", (), "Ana")], parents=["Ana"])
    confirm(b, "G1", "c1b", "rec")
    confirm(b, "G2", "c2b", "rec")
    i = b.ident("Ana")
    assert i["frozen"] and "rec" not in {d for (d,) in i["applied"]}
    assert "A0" in keys(i), "a tainted recovery is not applied"
    # those who can freeze an identity cannot destroy its spaces: nothing in
    # them depends on whether an author is frozen
    assert {"S", "e1", "ben", "last"} <= valid(b.sp("S"))


@scenario
def V7_thresholds_must_be_a_majority():
    b = Builder()
    for g in ("G1", "G2", "G3"):
        b.identity(g, "r" + g, admin="a" + g)
    b.identity("I", "R0", admin="A0", guardians=("G1", "G2", "G3"), threshold=0)
    b.write("I", "rec", "T", [("recover", "T", (), "I")])
    r = b.ident("I")
    assert not effect(r) and not roots(r) and not keys(r)
    c = Builder()
    guarded(c)
    c.write("I", "s", "A0", [("policy", "I", ("G1", "G2", "G3"), 1)])
    confirm(c, "G1", "c1", "s")
    confirm(c, "G2", "c2", "s")
    assert "s" not in effect(c.ident("I"))


@scenario
def V10_decisions_are_alone_and_signed_by_a_key_in_effect():
    b = Builder()
    guarded(b)
    b.write("I", "rec", "N", [("recover", "N", ("A0",), "I"), ("recover", "M", (), "I")])
    confirm(b, "G1", "c1", "rec")
    confirm(b, "G2", "c2", "rec")
    r = b.ident("I")
    assert not effect(r) and roots(r) == {"R0"} and not r["contested"]
    c = Builder()
    guarded(c)
    c.write("I", "x", "A0", [("rem", "D0")])
    c.write("I", "s", "D0", [("policy", "I", ("G1", "G2", "G3"), 2)])
    confirm(c, "G1", "c1", "s")
    confirm(c, "G2", "c2", "s")
    assert "s" not in effect(c.ident("I"))


# ------------------------------------------------------------ evolution

@scenario
def X1_a_root_replacement_may_change_the_protocol():
    b = Builder()
    guarded(b)
    b.write("I", "rep", "R0", [("add", "R1", 3), ("protocol", "B2"), ("rem", "R0")])
    r = b.ident("I")
    assert roots(r) == {"R1"}, r


@scenario
def X2_only_admins_and_roots_write_set_protocol():
    b = Builder()
    guarded(b)
    b.write("I", "theirs", "D0", [("protocol", "B2")])
    b.write("I", "ours", "A0", [("protocol", "B2")])
    r = b.ident("I")
    assert ("theirs",) not in r["valid"] and ("ours",) in r["valid"], r


@scenario
def X2b_only_admins_and_roots_write_wrap():
    b = Builder()
    guarded(b)
    b.write("I", "theirs", "D0", [("wrap",)])
    b.write("I", "ours", "A0", [("wrap",)])
    r = b.ident("I")
    assert ("theirs",) not in r["valid"] and ("ours",) in r["valid"], r


@scenario
def X3_an_op_nobody_defined_is_allowed_to_no_key():
    # with no extensions, an op the table does not define makes its entry
    # invalid whoever signs it, and later entries are judged as usual
    b = Builder()
    guarded(b)
    b.write("I", "odd", "R0", [("unknown",)])
    b.write("I", "after", "A0", [("add", "D1", 1)])
    r = b.ident("I")
    assert ("odd",) not in r["valid"] and "D1" in keys(r), r



@scenario
def X4_add_space_key_by_an_admin_or_root_or_the_key_it_is_for():
    # D136: a device lists its own space key; it cannot list another's
    b = Builder()
    guarded(b)
    b.write("I", "own", "D0", [("spacekey", "D0", "S2")])
    b.write("I", "other", "D0", [("spacekey", "A0", "S2")])
    b.write("I", "admin", "A0", [("spacekey", "D0", "S2")])
    b.write("I", "root", "R0", [("spacekey", "A0", "S2")])
    r = b.ident("I")
    valid = {x for (x,) in r["valid"]}
    assert {"own", "admin", "root"} <= valid and "other" not in valid, r


@scenario
def X5_add_space_key_is_alone_in_its_entry():
    # D136: never in the entry that adds the device, nor beside any other op;
    # later entries are judged as usual
    b = Builder()
    guarded(b)
    b.write("I", "with", "A0", [("add", "D1", 1), ("spacekey", "D1", "S2")])
    b.write("I", "two", "A0", [("spacekey", "D0", "S2"), ("spacekey", "A0", "S2")])
    b.write("I", "after", "A0", [("add", "D2", 1)])
    r = b.ident("I")
    valid = {x for (x,) in r["valid"]}
    assert "with" not in valid and "two" not in valid and "after" in valid, r
    assert "D1" not in keys(r) and "D2" in keys(r), r


# An op not written as its table says is allowed to no key: the model has no
# fields, so such an op is ("misshapen", op), which no power may sign. It
# names no key and decides nothing (D137).

@scenario
def X6_a_root_added_with_a_link_key_replaces_nothing():
    # a replacement whose new root carries field 3 is no replacement: the
    # old root stays, and later entries are judged as usual
    b = Builder()
    guarded(b)
    b.write("I", "rep", "R0", [("misshapen", ("add", "R1", 3)), ("rem", "R0")])
    b.write("I", "after", "A0", [("add", "D1", 1)])
    r = b.ident("I")
    valid = {x for (x,) in r["valid"]}
    assert "rep" not in valid and "after" in valid, r
    assert roots(r) == {"R0"} and "D1" in keys(r) and not r["contested"], r


@scenario
def X7_a_device_added_with_a_recovery_key_is_no_key():
    # field 6 on a device or admin add_key
    b = Builder()
    guarded(b)
    b.write("I", "dev", "A0", [("misshapen", ("add", "D1", 1))])
    b.write("I", "adm", "R0", [("misshapen", ("add", "A1", 2))])
    b.write("I", "after", "A0", [("add", "D1", 1)])
    r = b.ident("I")
    valid = {x for (x,) in r["valid"]}
    assert not {"dev", "adm"} & valid and "after" in valid, r
    assert "A1" not in keys(r) and "D1" in keys(r), r


@scenario
def X8_a_recover_without_its_keys_is_never_in_effect():
    # without field 3 or field 5, a recover decides nothing, however many
    # guardians confirm it
    b = Builder()
    guarded(b)
    b.write("I", "rec", "N", [("misshapen", ("recover", "N", (), "I"))])
    confirm(b, "G1", "c1", "rec")
    confirm(b, "G2", "c2", "rec")
    r = b.ident("I")
    assert not effect(r) and roots(r) == {"R0"}, r
    assert keys(r) >= {"A0", "D0"} and not r["frozen"], r


@scenario
def X9_a_set_recovery_with_a_record_too_few_is_never_in_effect():
    # records and commitments differ in number: the change is no change
    b = Builder()
    guarded(b)
    b.write("I", "s", "A0", [("misshapen", ("policy", "I", ("H1", "H2", "H3"), 2))])
    confirm(b, "G1", "c1", "s")
    confirm(b, "G2", "c2", "s")
    b.write("I", "rec", "N", [("recover", "N", (), "I")])
    confirm(b, "G1", "c3", "rec")
    confirm(b, "G2", "c4", "rec")
    r = b.ident("I")
    assert "s" not in effect(r) and "rec" in effect(r), r
    assert roots(r) == {"N"} and not r["frozen"], r

# ------------------------------------------------- algorithms a device lacks
#
# A device or admin add_key names its key's algorithm (field 7, D183). "A2"
# is a newer real algorithm, "A9" an id a thief made up. LACKS is a device
# whose software has only the base's "A1"; HAS2 one that also has "A2";
# None, the default, a device that has every algorithm named.

LACKS = {"A1"}
HAS2 = {"A1", "A2"}
SAME = ("valid", "in_effect", "effective", "root_eff", "current_key", "frozen", "contested",
        "cut", "past_cut", "removed", "kpow")


def judged_alike(b, log="I", algs=LACKS):
    """The device lacking algorithms judges the log, and reaches the result a
    device that has every one reaches."""
    r, full = b.ident(log, algs=algs), b.ident(log)
    assert not r["unjudged"], "held unjudged"
    for k in SAME:
        assert r[k] == full[k], (k, r[k], full[k])
    return full


@scenario
def UA_an_honest_admin_s_newer_key_holds_the_log():
    # the admin adds a key of an algorithm a later base brought: a device
    # without it holds the log; one with it judges, and the key is in effect
    b = Builder()
    guarded(b)
    b.write("I", "new", "A0", [("add", "U", 2, "A2")])
    b.write("I", "byU", "U", [("add", "V", 1)])
    assert b.ident("I", algs=LACKS)["unjudged"]
    r = judged_alike(b, algs=HAS2)
    assert {"U", "V"} <= keys(r) and ("byU",) in r["valid"], r


@scenario
def UA_a_made_up_algorithm_after_removal_is_judged():
    # A1, an admin, is removed; whoever holds it names a key of an algorithm
    # nobody has, and writes with that key: nothing it does counts, on any
    # device, and the log is judged
    b = Builder()
    guarded(b)
    b.write("I", "a1", "R0", [("add", "A1", 2)])
    b.write("I", "rm", "R0", [("rem", "A1")])
    b.write("I", "fake", "A1", [("add", "U", 2, "A9")])
    b.write("I", "u1", "U", [("rem", "D0")])
    b.write("I", "u2", "U", [("add", "V", 1)])
    b.write("I", "u3", "U", [("sek",)])
    b.write("I", "u4", "U", [("policy", "I", ("G1",), 1)])
    r = judged_alike(b)
    assert not {"fake", "u1", "u2", "u3", "u4"} & {x for (x,) in r["valid"]}, r
    assert "D0" in keys(r) and not {"U", "V"} & keys(r), r


@scenario
def UA_the_remover_chooses_whether_the_new_key_stays():
    # A1 names a key of an algorithm nobody has, before its removal. A
    # removal that leaves the entry out of its past makes it invalid, and
    # the log is judged; one that keeps it keeps the key, and the log is held
    b = Builder()
    guarded(b)
    b.write("I", "a1", "R0", [("add", "A1", 2)])
    b.write("I", "fake", "A1", [("add", "U", 1, "A9")])
    b.write("I", "u1", "U", [("rem", "D0")])
    b.write("I", "rm", "R0", [("rem", "A1")], parents=["a1"])
    r = judged_alike(b)
    assert not {"fake", "u1"} & {x for (x,) in r["valid"]} and "D0" in keys(r), r
    b = Builder()
    guarded(b)
    b.write("I", "a1", "R0", [("add", "A1", 2)])
    b.write("I", "fake", "A1", [("add", "U", 1, "A9")])
    b.write("I", "rm", "R0", [("rem", "A1")])
    assert b.ident("I", algs=LACKS)["unjudged"]
    assert "U" in keys(b.ident("I")), "kept, it is in effect"


@scenario
def UA_a_key_with_too_little_power_names_nothing():
    # a device may add no key, of any algorithm
    b = Builder()
    guarded(b)
    b.write("I", "fake", "D0", [("add", "U", 1, "A9")])
    b.write("I", "u1", "U", [("sek",)])
    r = judged_alike(b)
    assert not {"fake", "u1"} & {x for (x,) in r["valid"]}, r


@scenario
def UA_a_root_has_no_algorithm_to_lack():
    # roots are fixed (D183): a root replacement and a recovery's new root
    # name none, so a device that lacks every later algorithm judges them
    b = Builder()
    guarded(b)
    b.write("I", "rep", "R0", [("add", "R1", 3), ("rem", "R0")])
    b.write("I", "rec", "N", [("recover", "N", ("A0",), "I")], parents=["rep"])
    confirm(b, "G1", "c1", "rec")
    confirm(b, "G2", "c2", "rec")
    b.write("I", "odd", "R0", [("misshapen", ("add", "R2", 3, "A9"))], parents=["I"])
    r = judged_alike(b)
    assert roots(r) == {"N"}, r


@scenario
def UA_a_recovery_that_keeps_such_a_key_holds_the_log():
    # A0 adds U concurrently with a recovery, which makes the entry invalid;
    # the recovery keeps U all the same, and U is in effect after it. A
    # device that lacks U's algorithm holds the log. Without the keep, it is
    # judged
    for keep in (True, False):
        b = Builder()
        guarded(b)
        b.write("I", "new", "A0", [("add", "U", 1, "A2")], parents=["I"])
        b.write("I", "rec", "N", [("recover", "N", ("A0", "U") if keep else ("A0",), "I")],
                parents=["I"])
        confirm(b, "G1", "c1", "rec")
        confirm(b, "G2", "c2", "rec")
        b.write("I", "byU", "U", [("spacekey", "U", "S2")], parents=["new", "rec"])
        full = b.ident("I")
        assert ("new",) not in full["valid"], full
        if keep:
            assert "U" in keys(full) and ("byU",) in full["valid"], full
            assert b.ident("I", algs=LACKS)["unjudged"]
        else:
            r = judged_alike(b)
            assert "U" not in keys(r), r
    # a made-up proof makes U first named at two powers on a device that
    # lacks A2, so that the recovery keeps nothing there. It holds the log
    # all the same: it is the keep list, not the key's power, that decides
    seen = {}
    for has in (True, False):
        b = Builder()
        guarded(b)
        b.write("I", "new", "A0", [("add", "U", 2, "A2")], parents=["I"])
        dup = ("add", "U", 1, "A2")
        b.write("I", "dup", "D0", [("misshapen", dup) if has else dup], parents=["I"])
        b.write("I", "rec", "N", [("recover", "N", ("A0", "U"), "I")], parents=["I"])
        confirm(b, "G1", "c1", "rec")
        confirm(b, "G2", "c2", "rec")
        b.write("I", "byU", "U", [("add", "V", 1)], parents=["new", "dup", "rec"])
        seen[has] = b
    full = seen[True].ident("I", algs=HAS2)
    assert "U" in keys(full) and ("byU",) in full["valid"] and "V" in keys(full), full
    lacks = seen[False].ident("I", algs=LACKS)
    assert lacks["unjudged"] and "U" not in {k for (k, p) in lacks["kpow"]}


@scenario
def UA_a_guardian_change_such_a_key_proposed_holds_the_log():
    # A1 names U and is removed with that entry left out, so U never comes
    # into effect. U still proposes a change of guardians, which they
    # approve: the signer only proposes, so it is in effect on a device that
    # has U's algorithm. A device that lacks it cannot check who proposed,
    # and holds the log. Without the guardians' votes it is judged
    for votes in (True, False):
        b = Builder()
        guarded(b)
        b.write("I", "a1", "R0", [("add", "A1", 2)])
        b.write("I", "fake", "A1", [("add", "U", 1, "A2")])
        b.write("I", "rm", "R0", [("rem", "A1")], parents=["a1"])
        b.write("I", "chg", "U", [("policy", "I", ("G1", "G2"), 2)], parents=["fake"])
        if votes:
            confirm(b, "G1", "c1", "chg")
            confirm(b, "G2", "c2", "chg")
            full = b.ident("I")
            assert "chg" in effect(full), full
            assert b.ident("I", algs=LACKS)["unjudged"]
        else:
            judged_alike(b)


@scenario
def UA_a_guardian_whose_log_the_device_holds():
    # G1's admin adds a key of a newer algorithm. A confirmation G1 writes
    # before that counts on every device; one written after holds, on a
    # device that lacks the algorithm, the log it confirms in
    b = Builder()
    guarded(b)
    b.write("I", "rec", "N", [("recover", "N", ("A0",), "I")])
    confirm(b, "G1", "c1", "rec")
    confirm(b, "G2", "c2", "rec")
    judged_alike(b)
    b = Builder()
    guarded(b)
    b.write("I", "rec", "N", [("recover", "N", ("A0",), "I")])
    b.write("G1", "g1new", "aG1", [("add", "uG1", 1, "A2")])
    confirm(b, "G1", "c1", "rec")
    confirm(b, "G2", "c2", "rec")
    assert "rec" in effect(b.ident("I"))
    assert b.ident("G1", algs=LACKS)["unjudged"] and b.ident("I", algs=LACKS)["unjudged"]
    judged_alike(b, algs=HAS2)


@scenario
def UA_an_unknown_key_named_at_two_powers_still_holds():
    # A device cannot check a proof of possession in an algorithm it lacks
    # either. The admin adds U, of A2; D0's holder adds U again, at another
    # power, concurrently, with a proof it made up. A device with A2 finds
    # that op not written as its table says, and U is in effect; one without
    # it reads two first adds, and U never counts there. It must hold the
    # log, and does, because it is the entry adding U that is valid, not U's
    # power, that decides. Read as "U comes into effect", it would judge.
    seen = {}
    for has in (True, False):
        b = Builder()
        guarded(b)
        b.write("I", "new", "A0", [("add", "U", 1, "A2")], parents=["I"])
        dup = ("add", "U", 2, "A2")
        b.write("I", "dup", "D0", [("misshapen", dup) if has else dup], parents=["I"])
        b.write("I", "byU", "U", [("spacekey", "U", "S2")], parents=["new", "dup"])
        seen[has] = b
    full = seen[True].ident("I", algs=HAS2)
    assert not full["unjudged"] and "U" in keys(full) and ("byU",) in full["valid"], full
    lacks = seen[False].ident("I", algs=LACKS)
    assert lacks["unjudged"]
    assert ("U", 1) not in lacks["kpow"] and "U" not in keys(lacks), "U never counts there"


@scenario
def UA_an_admin_s_removal_of_such_a_key_is_judged_as_of_a_device():
    # D0's holder names X, of A2, at admin power: invalid, a device adds no
    # key, so X never comes into effect. The admin removes X all the same.
    # Removals go strictly down, so a device with A2 finds that entry
    # invalid. A device without A2 cannot check X's proof, so it cannot know
    # X's power: anyone may name X again at device power with a made-up
    # proof, and the removal would then be valid to it alone (fuzz case 227).
    # It judges the removal as of a device key, finds it valid, and holds.
    # A root's removal is valid whatever X's power: judged alike
    for signer, held in (("A0", True), ("R0", False)):
        b = Builder()
        guarded(b)
        b.write("I", "fake", "D0", [("add", "X", 2, "A2")])
        b.write("I", "rm", signer, [("rem", "X"), ("add", "D1", 1)])
        full = b.ident("I", algs=HAS2)
        assert (("rm",) in full["valid"]) == (not held), full
        if held:
            assert b.ident("I", algs=LACKS)["unjudged"]
        else:
            judged_alike(b)


@scenario
def UA_a_made_up_proof_does_not_name_a_key_first():
    # D0's holder learns the public key U of a device about to be added, of
    # A2, and names it first with a proof it made up. A device with A2 finds
    # that op malformed, and the admin's later add is U's first: valid, U in
    # effect. A device without A2 cannot tell, so it never counts U as named
    # again: the admin's add is valid to it too, and it holds the log
    seen = {}
    for has in (True, False):
        b = Builder()
        guarded(b)
        first = ("add", "U", 1, "A2")
        b.write("I", "junk", "D0", [("misshapen", first) if has else first])
        b.write("I", "new", "A0", [("add", "U", 1, "A2")])
        seen[has] = b
    full = seen[True].ident("I", algs=HAS2)
    assert ("new",) in full["valid"] and "U" in keys(full), full
    assert seen[False].ident("I", algs=LACKS)["unjudged"]


@scenario
def UA_without_the_claim_a_lacking_device_would_differ():
    # the reason guardian decisions are judged by the key their signature
    # claims: with `claims` read as `signer`, the device lacking A2 would
    # judge the change above not in effect, and so judge the log, wrongly.
    # Shown here by evaluating with `unsigned` emptied, as that reading would
    b = Builder()
    guarded(b)
    b.write("I", "a1", "R0", [("add", "A1", 2)])
    b.write("I", "fake", "A1", [("add", "U", 1, "A2")])
    b.write("I", "rm", "R0", [("rem", "A1")], parents=["a1"])
    b.write("I", "chg", "U", [("policy", "I", ("G1", "G2"), 2)], parents=["fake"])
    confirm(b, "G1", "c1", "chg")
    confirm(b, "G2", "c2", "chg")
    f = W.identity_facts(b.w, "I", [x for x, e in b.w.entries.items() if e.log == "I"],
                         algs=LACKS)
    f["confirm_ok"], f["confirm_held"] = W.confirm_facts(b.w, "I", frozenset(b.w.entries),
                                                         LACKS)
    f["unsigned"] = set()
    rel = W.evaluate(W.PROGRAMS["identity"], f)
    assert not rel.get("unjudged") and ("chg",) not in rel.get("in_effect", set())
    assert "chg" in effect(b.ident("I"))


@scenario
def UA_a_forged_signature_splits_only_a_stolen_key():
    # Finding, not a rule. The admin's entry naming U, of A2, is left out of
    # its removal, so U never comes into effect and the log is judged. A
    # forger who holds D1's private key (a stolen phone) but not U writes an
    # entry claiming U's signature, adding D1 at another power, concurrent
    # with D1's first add. A device with A2 rejects it: the signature fails.
    # One without A2 cannot tell, keeps it as signing nothing, and reads its
    # ops: D1 is first named at two powers, and never counts there.
    b = Builder()
    guarded(b)
    b.write("I", "d1", "A0", [("add", "D1", 1)], parents=["I"])
    b.write("I", "new", "A0", [("add", "U", 1, "A2")], parents=["I"])
    b.write("I", "rm", "R0", [("rem", "A0")], parents=["d1"])
    b.write("I", "byD1", "D1", [("spacekey", "D1", "S2")], parents=["rm"])
    honest = frozenset(b.w.entries)
    b.write("I", "F", "U", [("add", "D1", 2)], parents=["new"])
    has = b.ident("I", ids=honest, algs=HAS2)
    lacks = b.ident("I", algs=LACKS)
    assert not has["unjudged"] and not lacks["unjudged"]
    assert "D1" in keys(has) and ("byD1",) in has["valid"], has
    assert "D1" not in keys(lacks) and ("byD1",) not in lacks["valid"], lacks
    # the forger needs D1's private key for the proof: adding a key of A2,
    # whose proof that device cannot check either, splits nothing but that
    # key, which never comes into effect on any device
    b = Builder()
    guarded(b)
    b.write("I", "new", "A0", [("add", "U", 1, "A2")], parents=["I"])
    b.write("I", "rm", "R0", [("rem", "A0")], parents=["I"])
    honest = frozenset(b.w.entries)
    b.write("I", "F", "U", [("add", "V", 2, "A2"), ("rem", "D0")], parents=["new"])
    has, lacks = b.ident("I", ids=honest, algs=HAS2), b.ident("I", algs=LACKS)
    assert keys(has) == keys(lacks) and has["valid"] == lacks["valid"] - {("F",)}


@scenario
def a_keep_for_its_own_key_keeps_nothing():
    # A phone hands the space on and keeps its own succeed; the laptop builds
    # on that keep before the phone is removed. The keep is witnessed, and
    # keeps nothing: the succeed falls, until another key keeps it.
    b = Builder()
    people(b, "Ana")
    b.space("S", "Ana", "aAna")
    b.swrite("S", "w", "Ana", "aAna", [("app",)])
    b.swrite("S", "end", "Ana", "pAna", [("succeed", "T", "Ben")])
    b.swrite("S", "self", "Ana", "pAna", [("keep", "pAna", ("end",))], parents=["end"])
    b.swrite("S", "on", "Ana", "aAna", [("app",)], parents=["self"])
    b.write("Ana", "rm", "aAna", [("rem", "pAna")])
    r = b.sp("S")
    assert ("self",) in r["author_ok"] and ("end",) not in r["author_ok"], r
    b.swrite("S", "k", "Ana", "aAna", [("keep", "pAna", ("end",))], parents=["on"], head="rm")
    assert ("end",) in b.sp("S")["author_ok"]


@scenario
def a_group_s_settings_take_the_word_of_an_admin_of_the_time():
    # Before the promotion, or beside it, a writer's word does not count,
    # and the promotion changes nothing about it. After it, it does.
    b = Builder()
    people(b, "Ana", "Ben")
    b.space("G", "Ana", "aAna")
    b.swrite("G", "add", "Ana", "aAna", [("add_member", "Ben", 1)])
    b.swrite("G", "early", "Ben", "aBen", [("app",)])
    b.swrite("G", "raise", "Ana", "aAna", [("add_member", "Ben", 2)])
    b.swrite("G", "beside", "Ben", "aBen", [("app",)], parents=["early"])
    b.swrite("G", "own", "Ana", "aAna", [("app",)])
    b.swrite("G", "after", "Ben", "aBen", [("app",)])
    said = {x for x in ("G", "early", "beside", "own", "after")
            if counts_on_settings(b.w, "G", x)}
    assert said == {"G", "own", "after"}, said
    # an admin cannot raise themselves in the entry that speaks
    b.space("H", "Ana", "aAna")
    b.swrite("H", "a", "Ana", "aAna", [("add_member", "Ben", 1)])
    b.swrite("H", "self", "Ben", "aBen", [("add_member", "Ben", 2), ("app",)])
    assert not counts_on_settings(b.w, "H", "self")


# ------------------------------------------------------------ suite moves
#
# Proposed rules M1-M4 (proposals/pq-signatures.md section 7). A forger who
# has broken suite 1 can sign as any key of that suite, of any identity, at
# any head where the key was in effect, and holds the old spaces' epoch keys:
# in a scenario it is just an entry of a suite 1 space, or the genesis of a
# suite 1 space, signed with someone else's key. That is a power, not a rule:
# validity is unchanged. It cannot sign identity entries, nor in a space of
# suite 2 or 3. Each scenario shows the hole open with moves=False (the
# rules as they were) and closed with M1-M4.

def owned(b, name="S", suite="1", members=(("Ben", 1), ("Cy", 1))):
    b.space(name, "Ana", "aAna", members=[("Ana", 3), *members], suite=suite)
    b.swrite(name, name + "e1", "Ben", "pBen", [("app",)])
    return name


def succession(b, old, new, signer, suite="1", succeed=True, members=(("Ben", 1), ("Cy", 1))):
    """The owner succeeds `old` with `new`: its genesis, with the heads of
    `old` as its cut, and a succeed built on them."""
    heads = b.heads(old)
    b.space(new, "Ana", signer, members=[("Ana", 3), *members], succeeds=old, cut=heads,
            suite=suite)
    if succeed:
        b.swrite(old, old + "end" + new, "Ana", signer, [("succeed", new)], parents=heads)
    b.swrite(new, new + "e1", "Ben", "pBen", [("app",)])


def rival(b, old, name, parents, owner="Ana", key="aAna", suite="1", members=(("Ben", 1),)):
    """The forger, as the owner: a successor's genesis of its own, with a
    small id, and a succeed naming it with old parents."""
    b.space(name, owner, key, members=[(owner, 3), *members], succeeds=old,
            cut=parents, suite=suite)
    b.swrite(old, old + "riv" + name, "Ana", "aAna", [("succeed", name)], parents=parents,
             head="Ana")


def stands(b, space, **kw):
    return successor(b.sp(space, **kw))


@scenario
def M_hole1_a_rival_succeed_with_a_smaller_id():
    b = Builder()
    people(b, "Ana", "Ben", "Cy")
    owned(b)
    succession(b, "S", "T5", "pAna", suite="2")
    # the break: a forged succeed, with old parents, naming A1, whose genesis
    # the forger also signed as Ana in suite 1
    rival(b, "S", "A1", ["Se1"])
    b.swrite("S", "junk", "Ana", "aAna", [("add_member", "Eve", 2)], parents=["Se1"])
    assert stands(b, "S", moves=False) == {"A1"}
    assert walk(b.w, "S", "Ben", moves=False) == (("S", "A1"), "here")
    assert stands(b, "S") == {"T5"} and ("T5",) in b.sp("S")["move"]
    assert walk(b.w, "S", "Ben") == (("S", "T5"), "here")
    # M1 decides the successor and nothing else: what the forger wrote in the
    # old space is valid there, and carried nowhere
    assert {"junk", "SrivA1"} <= valid(b.sp("S"))
    # a device whose software lacks suite 2 cannot check the move, and is
    # the forger's: nothing protects it
    assert walk(b.w, "S", "Ben", known={"1"}) == (("S", "A1"), "here")


@scenario
def M_hole2_a_succeed_that_stops_counting():
    # the phone wrote both the move's genesis and the succeed; Ana retires
    # it, and keeps the genesis in the new suite (M4), and nothing in the
    # old one: the succeed stops counting
    b = Builder()
    people(b, "Ana", "Ben", "Cy")
    owned(b)
    succession(b, "S", "T5", "pAna", suite="2")
    b.write("Ana", "rm", "aAna", [("rem", "pAna")])
    b.swrite("T5", "k", "Ana", "aAna", [("keep", "pAna", ("T5",))], head="rm")
    assert not stands(b, "S", moves=False)
    assert walk(b.w, "S", "Ben", moves=False) == (("S",), "here")     # they return
    rival(b, "S", "A1", ["Se1"])
    assert walk(b.w, "S", "Ben", moves=False) == (("S", "A1"), "here")
    assert walk(b.w, "S", "Ben") == (("S", "T5"), "here")
    # a move needs no succeed at all
    c = Builder()
    people(c, "Ana", "Ben", "Cy")
    owned(c)
    succession(c, "S", "T5", "pAna", suite="2", succeed=False)
    assert stands(c, "S") == {"T5"} and not stands(c, "S", moves=False)


@scenario
def M_hole3_a_rival_before_the_space_that_moved():
    b = Builder()
    people(b, "Ana", "Ben", "Cy")
    owned(b, "S0")
    succession(b, "S0", "S1", "aAna")             # an ordinary succession, suite 1
    succession(b, "S1", "T5", "pAna", suite="2")  # the move
    rival(b, "S0", "A1", ["S0e1"])
    assert stands(b, "S0", moves=False) == {"A1"}
    # a device in T5, walking again from the earliest space it holds, goes
    # back; a member returning to S0 never reaches the move
    assert walk(b.w, "S0", "Ben", moves=False) == (("S0", "A1"), "here")
    assert stands(b, "S0") == {"S1"} and b.sp("S1")["leads"]
    assert walk(b.w, "S0", "Ben") == (("S0", "S1", "T5"), "here")


@scenario
def M_a_forged_hand_on_leads_nowhere():
    # M3 counts only successions a device follows on its own. The forger
    # names, in S0, a space whose genesis Mal (a real identity) wrote as its
    # owner, and Mal really moves it to suite 2 with his own key. Were a
    # hand-on counted, A1 would lead too, and with the smaller id stand.
    b = Builder()
    people(b, "Ana", "Ben", "Cy", "Mal")
    owned(b, "S0")
    succession(b, "S0", "S1", "aAna")
    succession(b, "S1", "T5", "pAna", suite="2")
    rival(b, "S0", "A1", ["S0e1"], owner="Mal", key="aMal")
    b.space("A2", "Mal", "aMal", members=[("Mal", 3), ("Ben", 1)], succeeds="A1", suite="2")
    assert ("A2",) in b.sp("A1")["move"] and b.sp("A1")["leads"]
    assert stands(b, "S0") == {"S1"}
    assert walk(b.w, "S0", "Ben") == (("S0", "S1", "T5"), "here")


@scenario
def M_a_downgrade_is_an_ordinary_succession():
    # S2 is a suite 2 space. Ana's devices list suite 1 space keys too
    # (D187), so the forger can sign a suite 1 genesis as Ana that names S2
    # as the space it succeeds. Suite 1 does not list suite 2 as replaced, so
    # that is no move: it needs a succeed in S2, which the forger cannot sign.
    def build():
        b = Builder()
        people(b, "Ana", "Ben", "Cy")
        owned(b, "S2", suite="2")
        b.space("A1", "Ana", "aAna", members=[("Ana", 3), ("Ben", 1)], succeeds="S2",
                cut=("S2e1",), suite="1")
        return b
    b = build()
    assert not b.sp("S2")["move"] and not stands(b, "S2")
    assert walk(b.w, "S2", "Ben") == (("S2",), "here")
    # without the list (any suite may be moved to), the downgrade stands
    saved = W.REPLACES["1"]
    try:
        W.REPLACES["1"] = ("2",)
        b = build()
        assert stands(b, "S2") == {"A1"}
        assert walk(b.w, "S2", "Ben") == (("S2", "A1"), "here")
    finally:
        W.REPLACES["1"] = saved


@scenario
def M_a_rival_move_in_a_suite_the_device_lacks_counts_for_nothing():
    # the forger writes a suite document X that lists suite 1 as replaced,
    # and a genesis in it as Ana: no real software has X
    b = Builder()
    people(b, "Ana", "Ben", "Cy")
    owned(b)
    succession(b, "S", "T5", "pAna", suite="2")
    b.space("A1", "Ana", "aAna", members=[("Ana", 3), ("Ben", 1)], succeeds="S",
            cut=("Se1",), suite="X")
    assert b.sp("S")["move"] == {("T5",)} and stands(b, "S") == {"T5"}
    assert walk(b.w, "S", "Ben") == (("S", "T5"), "here")
    # it is having the suite that closes this: software that had X would
    # take A1 as a move, and the smaller id would stand
    assert stands(b, "S", known=W.KNOWN | {"X"}) == {"A1"}
    # with no honest move, a forged succeed naming it makes A1 the ordinary
    # successor, and a device cannot follow it: it stays, and says so
    c = Builder()
    people(c, "Ana", "Ben", "Cy")
    owned(c)
    c.space("A1", "Ana", "aAna", members=[("Ana", 3), ("Ben", 1)], succeeds="S",
            cut=("Se1",), suite="X")
    c.swrite("S", "f", "Ana", "aAna", [("succeed", "A1")], parents=["Se1"])
    assert not c.sp("S")["move"] and walk(c.w, "S", "Ben") == (("S",), "update")


@scenario
def M_a_returning_member_walks_to_the_move():
    # S0 -> S1 -> S2 ordinary, S2 -> T5 the move, T5 -> U ordinary in suite 2.
    # The forger has rivals in every suite 1 space. Cy comes back holding
    # S0 and the trail.
    b = Builder()
    people(b, "Ana", "Ben", "Cy")
    owned(b, "S0")
    succession(b, "S0", "S1", "aAna")
    succession(b, "S1", "S2", "pAna")
    succession(b, "S2", "T5", "aAna", suite="2")
    succession(b, "T5", "U", "pAna", suite="2")
    rival(b, "S0", "A0", ["S0e1"], members=(("Cy", 1),))
    rival(b, "S1", "A1", ["S1e1"], members=(("Cy", 1),))
    rival(b, "S2", "A2", ["S2e1"], members=(("Cy", 1),))
    assert walk(b.w, "S0", "Cy", moves=False) == (("S0", "A0"), "here")
    assert walk(b.w, "S0", "Cy") == (("S0", "S1", "S2", "T5", "U"), "here")
    # wherever a device starts, it ends where the others are
    for x in ("S1", "S2", "T5"):
        assert walk(b.w, x, "Cy")[0][-1] == "U", x
    # held without the move, the old chain is the forger's: only a device
    # that holds the move can be protected by it
    held = W.view(b.w, [x for x, e in b.w.entries.items()
                        if e.log in ("S0", "S1", "S2", "A0", "A1", "A2")])
    assert walk(held, "S0", "Cy") == (("S0", "A0"), "here")


@scenario
def M_condition_2_is_a_forger_s_veto():
    # Following checks that the successor's cut is in the causal past of
    # each valid succeed that names it. The forger writes, with old parents,
    # one more succeed naming the real S1. M1 exempts a move, but S0 -> S1
    # is ordinary, so a member returning to S0 stops there: "not what it
    # says". With "some valid succeed", it walks on.
    b = Builder()
    people(b, "Ana", "Ben", "Cy")
    owned(b, "S0")
    succession(b, "S0", "S1", "aAna")
    succession(b, "S1", "T5", "pAna", suite="2")
    b.swrite("S0", "veto", "Ana", "aAna", [("succeed", "S1")], parents=["S0"], head="Ana")
    assert stands(b, "S0") == {"S1"}
    assert walk(b.w, "S0", "Ben") == (("S0",), "mismatch")
    assert walk(b.w, "S0", "Ben", cond2="some") == (("S0", "S1", "T5"), "here")
    # the same veto against the move itself is void: M1 exempts it
    b.swrite("S1", "veto2", "Ana", "aAna", [("succeed", "T5")], parents=["S1"], head="Ana")
    assert walk(b.w, "S1", "Ben") == (("S1", "T5"), "here")
    assert walk(b.w, "S1", "Ben", moves=False) == (("S1",), "mismatch")


@scenario
def M_a_move_is_kept_in_the_new_suite():
    # the phone made the move and is retired
    def build():
        b = Builder()
        people(b, "Ana", "Ben", "Cy")
        owned(b)
        succession(b, "S", "T5", "pAna", suite="2")
        rival(b, "S", "A1", ["Se1"])
        b.write("Ana", "rm", "aAna", [("rem", "pAna")])
        return b
    # kept in T5 by the laptop's suite 2 key (M4): it stands
    b = build()
    b.swrite("T5", "k", "Ana", "aAna", [("keep", "pAna", ("T5",))], head="rm")
    assert walk(b.w, "S", "Ben") == (("S", "T5"), "here")
    # kept only in the old space, in the old suite: a keep there keeps
    # nothing in T5, the move falls, and the forger's rival stands
    b = build()
    b.swrite("S", "k", "Ana", "aAna", [("keep", "pAna", ("SendT5", "T5"))],
             parents=["SendT5"], head="rm")
    assert not b.sp("S")["move"] and stands(b, "S") == {"A1"}
    # not kept at all: the person did not confirm what the phone did, and
    # the move is undone, as any succession by a lost device. M3's "does not
    # go back" yields here: only the identity log and the new suite decide
    # it. The old space is open again, and in a broken suite that means the
    # forger's rival stands
    b = build()
    assert not b.sp("S")["move"]
    assert walk(b.w, "S", "Ben") == (("S", "A1"), "here")


@scenario
def M_a_move_after_the_break_is_made_from_where_the_device_stands():
    # Software reconciles before it sends a succeed, and if the space has
    # ended meanwhile it follows and does again there what it meant to do
    # (D175). After the break, the forger has always ended the space first:
    # Ana's own walk takes her to its A1, and a move from there carries A1's
    # members and state. M2 makes a move from the space she stands in stand
    # whatever the old suite has named, so software should not divert a
    # move for an old-suite succeed.
    b = Builder()
    people(b, "Ana", "Ben", "Cy", "Mal")
    owned(b)
    b.space("A1", "Ana", "aAna", members=[("Ana", 3), ("Ben", 1), ("Cy", 1), ("Mal", 1)],
            succeeds="S", cut=("Se1",))
    b.swrite("S", "riv", "Ana", "aAna", [("succeed", "A1")], parents=["Se1"], head="Ana")
    assert walk(b.w, "S", "Ana") == (("S", "A1"), "here")
    succession(b, "S", "T5", "pAna", suite="2")
    assert walk(b.w, "S", "Ana") == (("S", "T5"), "here")

@scenario
def M_of_two_moves_the_smallest_id_stands():
    b = Builder()
    people(b, "Ana", "Ben", "Cy")
    owned(b)
    heads = b.heads("S")
    b.space("T7", "Ana", "aAna", members=[("Ana", 3), ("Ben", 1)], succeeds="S", cut=heads,
            suite="2")
    b.space("T6", "Ana", "pAna", members=[("Ana", 3), ("Ben", 1)], succeeds="S", cut=heads,
            suite="3")
    b.swrite("S", "ord", "Ana", "aAna", [("succeed", "A1")], parents=heads)
    assert b.sp("S")["move"] == {("T6",), ("T7",)} and stands(b, "S") == {"T6"}
    # only the owner moves a space: a genesis by a member is no move
    c = Builder()
    people(c, "Ana", "Ben", "Cy")
    owned(c)
    c.space("B1", "Ben", "aBen", members=[("Ben", 3)], succeeds="S", suite="2")
    assert not c.sp("S")["move"] and not stands(c, "S")


@scenario
def M_a_genesis_names_exactly_one_suite():
    # D136: none, or two, is badly formed, and starts nothing
    for ops in ([("start",), ("add_member", "Ana", 3)],
                [("start",), ("suite", "1"), ("suite", "2"), ("add_member", "Ana", 3)]):
        b = Builder()
        people(b, "Ana")
        b.w.put(W.Entry("S", "S", (), "aAna", tuple(ops), author="Ana", head="Ana"), "space")
        assert not valid(b.sp("S")), ops
    # a space whose suite the software lacks is held: nothing in it counts
    b = Builder()
    people(b, "Ana", "Ben", "Cy")
    owned(b, suite="2")
    assert valid(b.sp("S")) and not valid(b.sp("S", known={"1"}))


def main():
    failed = 0
    for fn in SCENARIOS:
        try:
            fn()
            print(f"ok    {fn.__name__}")
        except Exception:
            failed += 1
            print(f"FAIL  {fn.__name__}")
            traceback.print_exc()
    print(f"{len(SCENARIOS) - failed}/{len(SCENARIOS)} scenarios pass")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
