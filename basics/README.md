# Basics

**Not normative.** Nothing here is part of the protocol. A device that knows
none of it is a complete Cardinal device, and two such devices can still
connect, write to each other, share files, and ring each other.

Basics are applications that the authors of the specification endorse and
build into their own software first, so that what most people expect works
the same in more than one client from the start. An endorsement and an
early implementation are all that set them apart. Anyone may publish
another way to do the same thing, and nothing in the protocol prefers
either ([evolution.md](../spec/evolution.md#basics)).

What makes one of these a standard is that implementers take it up. It is
then the standard among the people who use those implementations, and for
nobody else.

## The rules they keep

The same as any application's.

- **No special codes.** Every kind, op and format here is named by the hash
  of the document that defines it
  ([evolution.md](../spec/evolution.md#anything-new-is-named-by-hash)). No
  small integer is set aside for any of them, and none will be.
- **Nothing a device must know.** The service stores, syncs and carries
  what these define without understanding it, as it does for any
  application.
- **The plain thing still shows.** Whatever one of these adds to something
  the base defines, software without it still shows the base's part, or
  says that something is there which it cannot show. Nothing fails
  silently.
- **A name is final.** A document's name is its hash, so a published
  document never changes. A change is a new document with a new name, and
  software says which ones it has. A draft has no name yet.

## What is here

| Document | What | Status |
|---|---|---|
| [voice.md](voice.md) | the sound of a call | draft; built in the three Cardinal clients, by agreement among them and not yet by name |
| [mail.md](mail.md) | letters with a subject, kept in threads | draft; not built |
| [card.md](card.md) | the name and picture a person shows their contacts, earlier names, and mentions | draft; not built |
| [clipboard.md](clipboard.md) | copied on one of a person's devices, pasted on the others | draft; built in the reference service and its command line, by agreement and not yet by name |
| [calendar.md](calendar.md) | events, one calendar to a space, in RFC 5545's values | draft; built in the reference service's command-line calendar |
| [meals.md](meals.md) | what a household eats, day by day | draft; not built |
| [ways.md](ways.md) | the other places a person can be reached, told to one contact at a time, opened in one tap | draft; not built |
| [links.md](links.md) | a message that points into an application, shown as a card with Open | draft 1; drawn by the GTK window |
| [acquaintances.md](acquaintances.md) | whom a person knows, shown to their contacts, so a reader sees who says what about an identity | draft 1; not built |

## What is not here

Whatever [the base](../spec/evolution.md#what-belongs-in-the-base) holds,
which is normative and in [spec/](../spec/). And applications the authors do
not build into their own software, however good: those are their makers' to
publish.
