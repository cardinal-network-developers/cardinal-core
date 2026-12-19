# Proposal: a journal for what the person's devices notice

**Proposed 2026-12-15; agreed the same day ([D235](../decisions.md#d235-what-the-devices-notice-moves-to-a-journal)), its questions ruled; now in [profiles.md](../spec/profiles.md#journal), and this file stays as its rationale. Not normative.** The author asked
whether anything already in the account belongs in a private space of its
own. This answers that question and proposes a move. Questions for the
author are in [Open questions](#open-questions).

## The problem

The [account](../spec/profiles.md#account) holds two kinds of data:

- **What the person decided:** contacts, petnames, guardians, devices,
  hosts, settings, approvals, invitations. It is small, changes when the
  person acts, and a recovery cannot work without it.
- **What the person's devices noticed:** [people seen](../spec/profiles.md#people-seen)
  (kinds 12, 19, 20) and, with read markers off, how far the person read
  in each space (field 6 of a space node, and
  [D234](../decisions.md#d234-with-read-markers-off-an-old-spaces-position-stays-in-the-account)
  for a moved relationship's old spaces). It is large, it changes all
  day without the person doing anything, and a recovery needs none of
  it.

The second kind costs the first, for three reasons:

1. **The account only grows.** Spaces are grow-only (D56–D61): a value
   set again stays in the log. A person seen is kept until the person
   forgets them, with no cap, and their last seen is written up to once
   a day each. Someone in a few busy groups may see 200 people a day. At
   that rate the account gains about 200 field changes a day, and several
   megabytes a year, which it keeps forever.
2. **Every guardian carries it.** A guardian's devices hold the
   [sealed account](../spec/profiles.md#guardians-and-recovery-normative)
   and sync it whenever it changes. The person's daily noticing becomes
   their guardians' daily traffic and storage, for data that recovery
   never reads.
3. **It is what a recovery waits on.** A guardian-recovered device opens
   the account before anything else ([hosts.md](../spec/hosts.md#restore)),
   and reviews it whole after a loss
   ([D226](../decisions.md#d226-after-a-recovery-the-account-is-kept-whole)).
   A larger account means a slower first step.

This is the weakness already noted for rapidly changing data in a
grow-only space ("working spaces"), and it lands on the one space that
has to stay lean.

## The proposal

A new core profile, **journal** (value 6): a space with one member, its
owner, for what the person's own devices notice.

- **What moves into it.** People seen, seen as and seen in (account kinds
  12, 19, 20) become journal kinds 1, 2, 3 with the same fields and the
  same rules ([People seen](../spec/profiles.md#people-seen)). The person's
  own read position for each space, kept when read markers are off,
  becomes journal kind 4: `1: space id; 2: read up to (node id)`, absent
  meaning all of that space shown is read, as D224 allows for a marker.
  Account kinds 12, 19, 20 and space-node field 6 are retired.
- **What stays in the account.** Everything the person decided, unchanged.
  If the person ever names or refuses someone who is not a contact, those
  are the person's own words and go in the account, not the journal.
- **How devices find it.** The account gets kind 21, `journal`:
  `1: space id`. The first device makes the journal with the account.
  Two devices that each make one before they sync are both read: the
  people-seen rules already merge two records of one identity, and for
  read positions the later message read is taken. The next device to
  write moves both into one, as contact records merge
  ([Two records of one contact](../spec/profiles.md#people-seen)).
- **Who holds it.** The person's devices, and the person's hosts as for
  any space ([placements](../spec/profiles.md#account)). Never guardians:
  the sealed account names it, but a guardian holds only the account.
- **Keeping it small.** The owner may at any time make a fresh journal
  that starts with only the current state, name it in the account in
  place of the old one, and drop the old one. No one else holds it, so no
  one else has to agree. How often is the implementation's choice.
  Because the old journal has no other members, this needs no
  [succession](../spec/spaces.md#succession) with a cut, only a new
  space and the account node changing.
- **After a loss.** A lost-device removal: the journal is reviewed like
  any space ([D212](../decisions.md#d212-after-a-loss-the-person-reviews-each-space)),
  or simply replaced by a fresh one. A recovery by guardians: the journal
  comes back from the person's hosts once they are paired again
  ([D228](../decisions.md#d228-a-recovered-device-asks-its-contacts-for-its-spaces)
  asks contacts, who are not members, so not them). With no host it is
  lost.

## What breaks, and why that is accepted

After a total loss with no host:

- **People seen are forgotten.** Anyone still in a group the person is in
  is seen there again and remembered from then
  ([People seen](../spec/profiles.md#people-seen)). What is lost is "first
  seen": someone the person has known for years looks new. That signal
  helps tell who is who; it is not trust, and contacts keep their own
  records in the account.
- **Read positions are lost.** Conversations come back with old messages
  unread, or read up to the last read marker the person wrote where
  markers are on.

Both are conveniences. A person who wants them kept has a host, and the
rule already stands: the writer hosts what it expects to be found
([D216](../decisions.md#d216-a-sealed-entry-and-a-genesis-are-checked-when-they-can-be)).

## What else was considered

- **Leave it in the account.** Costs the account and every guardian as
  above, with no limit.
- **Succeed the account now and then.** Succession of the account touches
  guardians, held copies, recovery wraps and every device. That is too
  heavy for data recovery does not need.
- **Keep it on each device only.** D164 put people seen in the account so
  that all the person's devices agree on who is who. A device-only list
  would undo that.
- **One journal per device.** That would avoid two devices writing at once,
  but every device would have to read every other's, and a lost device's
  journal would linger. One journal, merged as above, is simpler.

## Cost

- One profile (value 6), four journal kinds, one account kind (21).
- Account kinds 12, 19, 20 and field 6 are retired. On the "2" line no
  one holds old data, so nothing needs migrating.
- Hosts that hold the account would also hold the journal, if the person
  places it there.
- Nothing in the local interface changes: `contacts` `seen` and the read
  counts read from wherever the service keeps them.

## Applications' private side

Ruled ([D236](../decisions.md#d236-the-journal-is-cardinals-own-an-application-keeps-its-private-side-in-a-space-of-its-own)):
the journal holds only what the person's own Cardinal software keeps.
An application that needs a private side of a shared space, such as a
reminder on a shared calendar event that only its setter's devices ring
for, keeps it in a private space of its own application, never in the
shared space: sharing a space later shows its whole history (D111), so it
could not have been kept there even while the space was private. To point
from the private space to the shared one across the person's devices, an
application document gets a field type *space*: a space id, given to a
program as its handle and withheld where the program is not approved for
that space, allowed only in a document whose spaces are never shared. It
is built when the first application needs it, calendar reminders being
the expected first.

Noted on the way: the service's sharing picker does not ask whether the
person shares the space's history or only its present (a fresh
successor, [spaces.md](../spec/spaces.md#uses)).

## Open questions

1. **The name.** Ruled: the journal. The author, 2026-12-15: "yes, call
   it the journal" (over "margins" and "private side").
2. **Read markers on.** Ruled
   ([D237](../decisions.md#d237-the-journal-is-the-persons-read-position-a-read-marker-is-a-courtesy)):
   the journal always holds the person's read position, markers on or
   off; a read marker is a courtesy copy for the other members, written
   while markers are on. The author, 2026-12-15: "we use the journal as
   the official state and the markers as a courtesy to the other members
   of the space. That way we can toggle what we show without a bunch of
   back and forth."
   Seeding ruled the same day
   ([D238](../decisions.md#d238-a-journal-with-no-position-may-start-from-the-persons-own-marker)):
   a device whose journal has no position for a space MAY start it from
   the person's own latest read marker there.
3. **Other account data.** Ruled: networks (kind 15) and placements
   (kind 7) stay in the account. Each is the person's choice, or written
   only when a device meets something new, and a host's placements tell a
   recovered device where its spaces are. The author, 2026-12-15: "yes,
   both stay in the account".
