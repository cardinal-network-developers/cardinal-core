# Links to applications

**Not normative. Draft 1; drawn by the GTK window.** Named by its hash when published, as
every Basic is ([README.md](README.md)). Until then, its kind is named
`BLAKE3("cardinal basics links, draft 1")`, as the clipboard's is, so that a program that proposes a link
([apps.md](../spec/apps.md), `propose`) and a window that draws it agree.

A link is a message that points into an application: a game to join, a
document to open, a song, a place on a map. The reader's window shows it as
a card with the application's name and **Open**, so that cooperating
applications feel like one place, while each stays its own.

## Where it lives

A link is an ordinary message
([profiles.md](../spec/profiles.md#relationship), kind 2) in a conversation
or a group, with one node of this document's kind under it, created in the
same entry, as a [letter's heading](mail.md) is:

| Field | Value |
|---|---|
| 1 | what it is, in the writer's words: "Join my world", "Budget 2027" (text) |
| 2 | the application: its document's hash (bytes(32)) |
| 3 | what to open: a URI the application handles (text) |
| 4 | a [blob reference](../spec/blobs.md#references), where what is linked is content the writer hands over, which the reader's device fetches as any attachment |
| 5 | where to get the application ([ways.md](ways.md#getting-the-application)) |
| 15 | author-owned = 1 |

The message's own text says the same in plain words, with the address, so
that a reader whose software does not know this document still sees what
it is and can copy it. A link counts only if the message's own author made
it.

An application's *space* is not linked this way: it is offered through the
relationship as the base already offers one
([apps.md](../spec/apps.md#approvals)), with the question about the
person's always-on device. A link is for what lies outside Cardinal, or for
content handed over by reference.

## What the reader sees

A card with field 1, the application's name, and **Open** where this device
has something that handles it; the window passes field 3, or the fetched
content of field 4, to it through the platform. Where it has nothing, the
card shows the message's text and **Get it** where field 5 says where.
Whether this device has the application is decided on this device and told
to nobody.

Opening is always the reader's choice, never done on arrival.

## Why it is shaped this way

- **The plain thing still shows.** The message carries its meaning in text,
  so nothing is lost where the card cannot be drawn.
- **Content can travel without a space.** A reference can be handed to
  anyone, and the chunks it names served by id, so that a writer can share
  something, paid for or not, without making a space for it.
- **No application learns of another.** The window draws the card and
  passes the link on; the application gets only what was linked.
