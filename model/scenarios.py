"""Targeted scenarios: each review finding that still applies, with the
outcome the rules must give.

    python3 model/scenarios.py
"""

import os
import sys
import traceback

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from world import Builder, counts_on_settings, may_confirm  # noqa: E402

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
    return b.write(g, name, signer or "a" + g, [("confirm", decision)], parents)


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
    # years later: G2's stolen device and G3 confirm a recovery that does not
    # know the first
    b.write("I", "rec2", "N2", [("recover", "N2", ("A0",), "I")], parents=["I"])
    confirm(b, "G2", "c2b", "rec2", signer="dG2")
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
    confirm(b, "G2", "c2b", "s2", signer="dG2")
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
def U2_confirmation_after_device_removal_does_not_count():
    b = Builder()
    guarded(b)
    b.write("G1", "g1rm", "aG1", [("rem", "dG1")])
    b.write("I", "rec", "N", [("recover", "N", (), "I")])
    confirm(b, "G1", "c1", "rec", signer="dG1")                   # after removal
    confirm(b, "G2", "c2", "rec")
    assert "rec" not in effect(b.ident("I"))


@scenario
def U2_concession_backdated_stolen_guardian_device_counts():
    # A stolen guardian device that confirms with old parents casts that
    # guardian's vote. A majority of guardians is still needed.
    b = Builder()
    guarded(b)
    b.write("G1", "g1rm", "aG1", [("rem", "dG1")])
    b.write("I", "rec", "N", [("recover", "N", (), "I")])
    confirm(b, "G1", "c1", "rec", signer="dG1", parents=["G1"])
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
    b.write("I", "after", "D0", [("confirm", "G1")])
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
    b = Builder()
    guarded(b)
    b.write("I", "rec1", "N1", [("recover", "N1", (), "I")])
    b.write("I", "rec2", "N2", [("recover", "N2", (), "I")], parents=["I"])
    confirm(b, "G1", "c1", "rec1", signer="aG1")
    confirm(b, "G1", "c1b", "rec2", signer="dG1", parents=["G1"])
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
    # her laptop builds on it, as it would after following. That witnesses
    # nothing: what ends a space is kept on purpose, or not at all
    b.swrite("S", "a3", "Ana", "aAna", [("reach",)], parents=["t"])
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
def a_successor_s_genesis_is_kept_never_witnessed():
    b = Builder()
    people(b, "Ana", "Ben")
    # a plain genesis by the phone is witnessed by the laptop building on it
    b.space("S", "Ana", "pAna")
    b.swrite("S", "w", "Ana", "aAna", [("add_member", "Ben", 1)])
    # a successor's genesis by the phone is not, however much is built on it
    b.space("T", "Ana", "pAna", members=[("Ana", 3), ("Ben", 1)], succeeds="S")
    b.swrite("T", "tw", "Ana", "aAna", [("app",)])
    b.swrite("T", "tb", "Ben", "pBen", [("app",)])
    b.write("Ana", "rm", "aAna", [("rem", "pAna")])
    assert {"S", "w"} <= valid(b.sp("S")) and not valid(b.sp("T"))
    # kept, it stands with everything written in it
    b.swrite("T", "k", "Ana", "aAna", [("keep", "pAna", ("T",))], head="rm")
    assert {"T", "tw", "tb", "k"} <= valid(b.sp("T"))


@scenario
def a_space_with_no_owner_ends_when_every_member_says_so():
    b = Builder()
    people(b, "Ana", "Ben", "Cy")
    b.space("R", "Ana", "aAna", members=[("Ana", 1), ("Ben", 1)])
    b.swrite("R", "m1", "Ben", "pBen", [("app",)])
    b.swrite("R", "add", "Ana", "aAna", [("add_member", "Cy", 0)], parents=["m1"])
    b.swrite("R", "pa", "Ana", "aAna", [("succeed", "T")], parents=["m1"])
    b.swrite("R", "m2", "Ana", "aAna", [("app",)], parents=["pa"])
    r = b.sp("R")
    # nobody may add to it, and one member's word ends nothing
    assert {"m1", "pa", "m2"} <= valid(r) and "add" not in valid(r) and not successor(r)
    b.swrite("R", "pb", "Ben", "pBen", [("succeed", "T")], parents=["m2"])
    b.swrite("R", "m3", "Ben", "pBen", [("app",)], parents=["pb"])
    b.swrite("R", "m4", "Ana", "aAna", [("app",)], parents=["m2"])
    r = b.sp("R")
    # closed is what descends from both namings; what had seen only one stands
    assert successor(r) == {"T"} and {"m2", "pb", "m4"} <= valid(r) and "m3" not in valid(r)
    # naming different successors agrees on none
    c = Builder()
    people(c, "Ana", "Ben")
    c.space("R", "Ana", "aAna", members=[("Ana", 1), ("Ben", 1)])
    c.swrite("R", "pa", "Ana", "aAna", [("succeed", "T1")], parents=["R"])
    c.swrite("R", "pb", "Ben", "pBen", [("succeed", "T2")], parents=["R"])
    c.swrite("R", "m", "Ben", "pBen", [("app",)])
    r = c.sp("R")
    assert not successor(r) and "m" in valid(r)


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
def a_frozen_member_is_judged_like_anyone():
    # freezing cuts an identity off by sessions and by keys, and the owner
    # succeeds the space without it. No rule voids what its keys wrote
    b = Builder()
    people(b, "Ana")
    b.identity("Tom", "R0", admin="aTom")
    b.space("S", "Ana", "aAna")
    b.swrite("S", "e1", "Ana", "aAna", [("add_member", "Tom", 1)])
    b.swrite("S", "t1", "Tom", "aTom", [("app",)])
    b.write("Tom", "own", "R0", [("add", "R1", 3), ("rem", "R0")])
    b.write("Tom", "thief", "R0", [("add", "R2", 3), ("rem", "R0")], parents=["Tom"])
    assert b.ident("Tom")["frozen"]
    b.swrite("S", "t2", "Tom", "aTom", [("app",)], head="Tom")
    assert {"t1", "t2"} <= valid(b.sp("S"))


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
    # each confirms the other's recovery with a key its own recovery removes
    confirm(b, "B", "cB", "rA")
    confirm(b, "A", "cA", "rB")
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
    confirm(b, "B", "cB", "rA")
    confirm(b, "G", "cG1", "rA")
    assert roots(b.ident("A")) == {"NA"}
    b.write("B", "rB", "NB", [("recover", "NB", (), "B")])
    # A's kept device confirms B's recovery, and so does G
    confirm(b, "A", "cA", "rB", signer="DA")
    confirm(b, "G", "cG2", "rB")
    assert roots(b.ident("B")) == {"NB"} and roots(b.ident("A")) == {"NA"}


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
    is frozen. It is one vote, however many keys the thief mints."""
    b = Builder()
    guarded(b)
    race(b, "G1", "rG1", ["G1"])
    b.write("I", "rec", "N", [("recover", "N", (), "I")])
    b.write("G1", "m1", "rG1T", [("add", "k1", 2)], ["G1thief"])
    b.write("G1", "m2", "rG1T", [("add", "k2", 2)], ["G1thief"])
    confirm(b, "G1", "t1", "rec", signer="k1", parents=["m1"])
    confirm(b, "G1", "t2", "rec", signer="k2", parents=["m2"])
    assert not effect(b.ident("I"))                # one guardian, two keys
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
def X1_unknown_critical_extension_stalls_only_the_verifier_who_lacks_it():
    b = Builder()
    guarded(b)
    b.write("I", "decl", "A0", [("protocol", ("X",))])
    b.write("I", "use", "A0", [("ext", "X", True)])
    b.write("I", "after", "A0", [("add", "D1", 1)])
    knows = b.ident("I", known=frozenset({"X"}))
    lacks = b.ident("I", known=frozenset())
    assert "D1" in keys(knows) and not knows["stalled"], knows
    assert "D1" not in keys(lacks) and lacks["stalled"] == {"use"}, lacks
    assert "D0" in keys(lacks)            # what came before still stands


@scenario
def X2_undeclared_critical_extension_is_invalid():
    b = Builder()
    guarded(b)
    b.write("I", "use", "A0", [("ext", "X", True)])
    r = b.ident("I", known=frozenset())
    assert ("use",) not in r["valid"] and not r["stalled"], r


@scenario
def X3_a_device_key_cannot_stall_its_identity():
    b = Builder()
    guarded(b)
    b.write("I", "decl", "A0", [("protocol", ("X",))])
    b.write("I", "use", "D0", [("ext", "X", True)])
    b.write("I", "after", "A0", [("add", "D1", 1)])
    r = b.ident("I", known=frozenset())
    assert not r["stalled"] and "D1" in keys(r), r


@scenario
def X4_removing_the_signer_lifts_the_stall():
    b = Builder()
    guarded(b)
    b.write("I", "decl", "A0", [("protocol", ("X",))])
    b.write("I", "add", "R0", [("add", "A1", 2)], parents=["decl"])
    b.write("I", "use", "A1", [("ext", "X", True)], parents=["add"])
    b.write("I", "rm", "R0", [("rem", "A1")], parents=["add"])
    r = b.ident("I", known=frozenset())
    assert not r["stalled"] and "A1" not in keys(r), r


@scenario
def X5_unknown_ignorable_extension_is_skipped():
    b = Builder()
    guarded(b)
    b.write("I", "use", "D0", [("ext", "Y", False)])
    b.write("I", "after", "A0", [("add", "D1", 1)])
    r = b.ident("I", known=frozenset())
    assert ("use",) in r["valid"] and not r["stalled"] and "D1" in keys(r), r


@scenario
def X6_a_root_replacement_may_change_the_protocol():
    b = Builder()
    guarded(b)
    b.write("I", "rep", "R0", [("add", "R1", 3), ("protocol", ("S2",)), ("rem", "R0")])
    r = b.ident("I")
    assert roots(r) == {"R1"}, r


@scenario
def X7_only_valid_records_of_admins_declare():
    # a device key's set_protocol is invalid, and declares nothing: what uses
    # the extension it names is an op nobody declared
    b = Builder()
    guarded(b)
    b.write("I", "theirs", "D0", [("protocol", ("X",))])
    b.write("I", "use", "A0", [("ext", "X", True)])
    r = b.ident("I", known=frozenset({"X"}))
    assert ("theirs",) not in r["valid"] and ("use",) not in r["valid"], r
    b.write("I", "decl", "A0", [("protocol", ("X",))])
    b.write("I", "again", "A0", [("ext", "X", True)], parents=["decl"])
    assert ("again",) in b.ident("I", known=frozenset({"X"}))["valid"]


@scenario
def X8_records_that_never_settle_freeze():
    # P (admin A0) declares X and Q (admin A1) declares Y; the root's E1
    # uses X and removes A1 beside Q, and its E2 uses Y and removes A0
    # beside P. With both records counting neither is valid; with neither,
    # both are. No round's answer is taken: the identity is frozen.
    b = Builder()
    unguarded(b)
    b.write("I", "base", "R0", [("add", "A1", 2)])
    b.write("I", "P", "A0", [("protocol", ("X",))], parents=["base"])
    b.write("I", "Q", "A1", [("protocol", ("Y",))], parents=["base"])
    b.write("I", "E1", "R0", [("ext", "X", True), ("rem", "A1")], parents=["P"])
    r = b.ident("I")
    assert ("E1",) in r["valid"] and not r["frozen"], r
    b.write("I", "E2", "R0", [("ext", "Y", True), ("rem", "A0")], parents=["Q"])
    r = b.ident("I")
    assert r["frozen"] and r["contested"], r


@scenario
def a_keep_for_its_own_key_keeps_nothing():
    # A phone moves the space and keeps its own succeed; the laptop builds
    # on that keep before the phone is removed. The keep is witnessed, and
    # keeps nothing: the succeed falls, until another key keeps it.
    b = Builder()
    people(b, "Ana")
    b.space("S", "Ana", "aAna")
    b.swrite("S", "w", "Ana", "aAna", [("app",)])
    b.swrite("S", "end", "Ana", "pAna", [("succeed", "T")])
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
