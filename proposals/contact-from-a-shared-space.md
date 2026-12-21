# Proposal: becoming contacts from a shared space, and live messages across one

**Accepted, 2026-12-20, as [D324](../decisions.md#d324-becoming-contacts-from-a-shared-space) and [D325](../decisions.md#d325-live-messages-reach-every-member); the node round numbers the kind.** Written for the author after the application suite's friend-of-a-friend mail
(the application suite, 2026-12-19) and his question: "So spaces shared with non direct contacts? I am
not opposed ... The connection is still chosen even if they are not a full contact. It should be trivial to
convert them to one though." Nothing in [spec/](../spec/) changes until the author has read it.

## Where things stand

- **A contact** is a relationship space between two identities and a contact record in each one's account: the
  conversation, calls, the shared folder, introductions, the pet name and the trust settings
  ([profiles.md](../spec/profiles.md#account), [contact.md](../spec/contact.md)).
- **A shared space** is narrower: a group, a calendar, an album, a correspondence. Its members may be people who
  are not each other's contacts, and their devices reach each other for that space alone
  ([spaces.md](../spec/spaces.md#holding-a-space)). The suite has such spaces already: a group's members, and
  Mail's correspondence between Ana and Carl reached through Ben.
- **Becoming contacts from one** needs an invitation passed some other way, or an introduction by a contact both
  share ([D148](../decisions.md#d148-your-windows-list-everyone-you-know-applications-only-whom-you-pick)). Two
  people who already chose to share a space cannot simply say yes to each other.
- **Live messages** (`ephemeral`, and `send` for programs) may go to any member's device by the base's words
  ([spaces.md](../spec/spaces.md#ephemeral-messages)), but its size limits name only contacts' devices and the
  person's own, and the reference service sends only to those. So a game played in a group reaches only the
  players who are each other's contacts.

## 1. "Add as a contact", from inside a shared space

**The shape.** A member writes, in the space they share, an **invitation node** for one other member: an ordinary
[invitation](../spec/contact.md#invitations) with field 8 (`for`) naming that member's identity, so that nobody
else can use it, sealed to that identity's encryption key, so that nobody else can read it. The other member's
window shows "Ana would like to be a contact" with Accept and No thanks. Accepting uses the invitation as any is
used: a relationship space is made and both record each other as contacts, with `met` saying it came through that
space.

- **One tap each.** Ana taps "Add as a contact" on Carl in their shared space; Carl taps Accept.
- **No new channel.** It travels in the space they share, and is answered over the sessions their devices already
  keep for it, or at the invitation's endpoint as any invitation is.
- **No weaker than today.** It is the invitation an out-of-band channel would carry, given only to someone the
  inviter already shares a chosen space with, usable only by them.
- **Private within a group.** Sealed, so the group's other members see that a node was written, and not to whom
  or what. (A two-person space hides nothing it needs to.)
- **Used once, and withdrawn as any invitation:** deleting the node, or cancelling the invitation in the account,
  ends it. A no is the recipient's alone and tells the inviter nothing but that it was not used.
- **The base's part:** one node kind in every space's shared profile (or a Basic, if the author prefers it outside
  the base: then a window without it shows nothing, and the invitation's text form still works by hand), and
  "met through a shared space" in the contact record's field 10.

## 2. Live messages to everyone who shares the space

**The shape.** `ephemeral` messages for a space, and programs' `send`, reach every member's online devices, not
only contacts'. The base's limits become: at most 192 bytes from another member's device, contact or not, and 64
KiB from one of the person's own. Devices of members who are not contacts reach each other for the space as they
already may.

- It is what "the connection is chosen" means for live play: three cousins in a group, two of whom never added
  each other, can still play one game.
- A flood is the space's to answer: a member who floods is a member, whom the space's owner can take out.

## Open

1. Whether the invitation node belongs in the base (every space) or in a Basic.
2. Whether a window offers "Add as a contact" on anyone in any shared space, or only in spaces of a few people
   (a correspondence, a small group), leaving large groups to introductions.
3. Whether the person's [acquaintances list](../basics/acquaintances.md) shows the space as the evidence ("you
   share Cousins") when the invitation arrives.
