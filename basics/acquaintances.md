# Who knows them

**Not normative. Draft 1; not built.** Named by its hash when published, as every Basic is
([README.md](README.md)). Until then, its kinds are named `BLAKE3("cardinal basics acquaintances, draft 1")`.

A person shows their contacts whom else they know, so that anyone can see who says what about an identity:
"10 of your 12 contacts who know a Teddy Brewster know this one." It is the second of the three sources of who
someone is: what they say of themselves, **what others say**, and what a person has seen themselves
([D141](../decisions.md#d141-three-sources-of-a-name-and-what-the-same-name-warning-compares)).

The author, 2026-12-20: "When I initially conceived this I wasn't hiding contact lists, at least as a default ...
Cardinal is plainly different in that you CAN hide friends by failing to report them. But that doesn't mean that
we must hide them. What this gains is a preponderance of evidence for an identity." And on names: "if I could just
see the list of who says what, my brain can draw its own conclusions of who they are very quickly."

## What it answers

- **A go-between.** Someone met through one friend is known only by that friend's word. If the friend put an
  identity of their own in the real person's place, the person's other contacts who know the real one point
  elsewhere, and the mismatch shows.
- **Who is who.** Two people of one name in a group: the one your friends know is likely yours.
- **Routes.** Reaching a friend of a friend, by mail or a [passed envelope](../proposals/passed-envelopes.md),
  starts from knowing which friends know them.

## What a list holds

Each person's list is written into each of their [relationship spaces](../spec/profiles.md#relationship), as a
[card](card.md) is, and not into one space all their contacts share, whose members would show every contact,
listed or not. One node per contact listed, set by its author alone:

| Kind | Name | Fields |
|---|---|---|
| 1 | known | 1: identity id of the contact listed; 2: the author's public name for them, where one is saved (the contact's field 14, [profiles.md](../spec/profiles.md#account)); 3: the name they give themselves, as the author's devices last heard it (field 12); 15: author-owned = 1 |
| 2 | not listed | 1: the identity id of the other member of this relationship; 15: author-owned = 1. Its author asks not to be listed by the other member, nor to list them |

- **Never a petname**, never a note, a category, a picture of the author's own, or whether the contact is a
  guardian, trusted, or anything else the author holds of them. A list says only "I know this identity, and I
  call them this to others". It holds no roles, so no gap in it marks anyone.
- **No public name: their own.** Where the author saved none, the node has no field 2, and a reader is shown the
  name they give themselves (field 3), marked as theirs; the identity counts either way (the author, 2026-12-20).
- **"Introduce them as…"** is how software asks for and shows the public name, wherever it does: when a contact is
  made, prefilled with the name they give themselves; on a contact's page; and in the list view. It is the name
  introductions already carry ([contact.md](../spec/contact.md#introductions)), so one name serves both
  (the author, 2026-12-20).
- **Listed by default.** Software lists every contact the author has, but one where either side has written a
  `not listed` in their relationship space. Writing one takes the link off both people's lists: the author's
  software deletes its `known` node for that contact in every relationship, and the contact's software, seeing it,
  does the same for the author. So a link is shown only where both let it be, and one person's no leaves no
  one-sided gap for anyone to read. Deleting a `not listed` lists them again.
- **A person may list nobody**, by their software's setting. A hosting service, or any identity that serves many
  people, lists nobody: its contacts are its customers. Since a link is shown only where both let it be, no
  customer's list shows it either. Silence means nothing: a contact who lists nobody,
  or not this one, adds no evidence either way.
- **Changes.** Listing or unlisting one contact writes one entry in each relationship, as changing a card does.
  Software may gather a day's changes into one.

## What a reader is shown

From the lists of **their own contacts only**: identities a stranger makes up and lists among themselves count
for nothing, since none of them is the reader's contact.

For an identity, the reader's software can show:

- what it says of itself (its own name, as the base carries it);
- each of the reader's contacts who lists it, with the public name they give it, raw, as written:

  > **Says he is:** Theodore Roosevelt
  > **Ben:** Teddy Brewster · **Carl:** Teddy · **Dana:** Mr. Brewster · **Eve:** Theodore Roosevelt · and 6 more
  > **In Cousins,** added by Dana as Mr. Brewster
  > **2 of your contacts list a different identity as Teddy Brewster.**

- where the reader shares a [group](../spec/profiles.md#group) with it, the name the group shows it by, which
  whoever added it chose, labelled with the group and that member: "In Cousins, added by Dana as Mr. Brewster";
- how many of the reader's contacts list it. The count is of identities, which compare exactly; names are shown,
  never merged, since people write "Teddy", "Mr. Brewster" and misspellings, and the reader judges.

Which names count as alike, for "a different identity as Teddy Brewster", is the software's to choose and say.
None of it changes what the base trusts: it is evidence for the person, shown as what others say.

## What it costs

- **Whom a person knows is seen by their contacts.** Anyone who becomes a contact learns the person's listed
  contacts, as on most social networks. The default is the author's choice; the per-relationship no protects
  anyone who must not be seen as known, and it works from either side.
- **Space.** One small node per listed contact in each relationship: about a person's contact count squared, at
  most about 200 × 200 nodes for the largest, each written once.
- **It shows only one step.** A reader sees their contacts' contacts. Further is each step's own lists, read by
  someone who is a contact at that step.

## Settled with the author, 2026-12-20

- With no public name, the name they give themselves, marked as theirs.
- Software asks "Introduce them as…" when a contact is made, and uses those words for the public name everywhere.
- A group's names for its members, given by whoever added them, are shown beside the lists, labelled with the group
  and the adder.
