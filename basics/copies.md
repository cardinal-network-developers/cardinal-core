# Copies

**Not normative. Draft 1; built in the reference service, no window draws it
yet.** Named by its hash when published, as every Basic is
([README.md](README.md)). Until then, its kind is named
`BLAKE3("cardinal basics copies, draft 1")`.

A copy is what a space of an [application](../spec/apps.md) holds at one
moment, or one thing in it, given to someone to keep: a collection of
recipes, one recipe, an event. It is sent as a photo is. There is nothing to
join or to leave, and what either person changes later stays their own
([D368](../decisions.md#d368-a-copy-of-a-space-or-of-one-thing-in-it-theirs-to-keep)).
The service makes the copy and keeps it, for every application alike, and
no program sees where one went.

## Where it lives

A copy is an ordinary message
([profiles.md](../spec/profiles.md#relationship), kind 2) in a conversation
or a group, with one node of this document's kind under it, created in the
same entry, as a [link](links.md) is:

| Field | Value |
|---|---|
| 1 | what it is called: the sender's name for the space, "Recipes", or for one thing the program's name for it, "Apple pie" (text, one line) |
| 2 | what it holds, in the program's words: "24 recipes" (text, one line); optional |
| 3 | the application: its document's hash (bytes(32)) |
| 4 | whether it is one thing (bool); absent, a whole space |
| 5 | the [content](#the-content): a [blob reference](../spec/blobs.md#references), stored for the conversation as an attachment is |
| 6 | the [look](looks.md) the space brings, in its encoding (bytes); optional, and only of a whole space |
| 15 | author-owned = 1 |

The message's own text says the same, "A copy of Recipes, 24 recipes", so
that a reader whose software does not know this document sees what came. The
node counts only if the message's own author made it, it is the only one of
its kind they made under that message, and it has each field but 2, 4 and 6,
each of 1 to 5 of its type. A field 6 that is no look for that application is as
one left out: the copy is kept without it. Fields 1 and 2 are at most 120 characters, and the sender's
device shortens a longer name.

What fields 1 and 2 say is the sender's word, as the text of any message is.

## The content

One file: the length of a record, 4 bytes, big-endian; the record, in the
[canonical encoding](../spec/encoding.md); then the bytes of each file the
record lists, one after another in its order, and nothing after the last.

| Key | The record's value |
|---|---|
| 1 | the application document itself (bytes) |
| 2 | the things: a list of records, one at least |
| 3 | the size of each file, in bytes: a list of integers; absent where there are none |
| 4 | what each of those files is [called](../spec/profiles.md#the-application-document): a list of as many records, each with its name (1) and media type (2) where it has them; absent where none has either |

Each thing:

| Key | Value |
|---|---|
| 1 | its kind, by the number the document gives it |
| 2 | what it stands under: the place of an earlier thing in the list, from 0; absent at the top |
| 3 | its name; absent where it is empty |
| 4 | its fields, a record by the document's keys, each value of the type the document gives, but that a node is the place of a thing in the list, and a file the place of a file in key 3; absent where it has none |

The files travel within the content, and not as references beside it, so that
one reference holds all of it: it is fetched, kept while the message stands
and let go with it as one attachment, and nothing in it can name content the
sender does not hand over.

**What is in it.** What the space shows at the moment it is sent, in the
order it was made. One thing brings everything beneath it, and stands at the
top. Left out are:

- what was deleted or taken down, and earlier versions. Of a field two people
  set apart, the one value a plain reader takes is sent;
- who made or changed anything, and when;
- fields that name a member;
- things of a kind that is its author's alone (an
  [author-owned](../spec/profiles.md#applications-normative) kind), such as a
  comment or a vote: kept, it would be the keeper's own word;
- things the space's application document does not allow, and whatever is
  beneath one left out;
- a reference to a thing that is not in the copy;
- a field of the record type that holds a file reference, which the sender's
  service does not understand.

**A file with a name costs something.** Software from before key 4 takes keys 1 to 3
alone, and refuses a copy that has it. So a window gives a name only to what is no
picture ([looks.md](looks.md#what-the-person-can-do)), and a copy of recipes with photos is byte
for byte what it was. The same file under two names is there twice.

**What is malformed.** Anything else than the above: another key; a document
that is malformed, or is not the one field 3 names; a kind, place, field or
value the document does not allow; a kind or a field of those left out; a
thing whose place is not of an earlier one; one thing that is more than one
at the top; a file no thing names; a file reference anywhere in a value; more
than 65,536 things, or a record of more than 8 MiB; a content shorter or
longer than it says. A malformed copy is not kept, in whole or in part, and
the person is told so. A space too large to be a copy is not sent.

## Keeping one

The person keeps a copy where they read it, or does not. Until then nothing
is made. Keeping is on the keeper's side alone, and the sender is not told.

- **A whole space** becomes a new space of that application, the keeper's
  own, with the document and the look in its genesis and field 1 as its name, and is
  given to the person's programs as a space they
  [accept](../spec/apps.md#approvals) is. No program needs to be there yet.
- **One thing** is added, with what is beneath it, to a space of the person's
  of the same application, by its document's hash, that they may write in.
  Where they have one, to that; where they have several, they are asked
  which; where they have none, or ask for a new one, it becomes a space of
  its own, named by the application's title, and is given to their programs
  as a whole space is. A space they share with others counts among theirs,
  and those others then see it too, so a window says where it will go.

Everything in it is made by the keeper, now, in the order it had, and checked
as [any write](../spec/profiles.md#what-the-writers-service-checks) is, but that a
text that is none of a field's choices is kept as it stood. Its
files are stored for the space it is kept in, as any file put there is. So
nothing kept rests on the message: taken back or taken down later, it changes
nothing kept. Taken back before, there is nothing to keep.

**Keeping it twice.** The device writes a journal
[setting](../spec/profiles.md#journal-settings), `copy: kept <id>`, `<id>`
the message in lower-case hex, with the value `{1: the space's id; 2: for one
thing, its node there}`. While that space is the person's, and that node
stands in it, the copy counts as kept: a window shows where, and keeping it
again only answers that. What the person deleted they may keep again. They
may also ask for another besides: a new space, or one thing in another of
their spaces. The setting then names the last. Where two devices keep
it before they meet, there are two, and the person deletes one: neither
device can tell that nobody has changed the other's.

**A space they delete.** A copy kept is a space like any other, stored for
itself, so deleting and [erasing](../spec/spaces.md#deleting-a-space) it
touches neither the space it was made of, nor the message, nor what else was
kept of it. While a deletion stands the space is not one of the person's:
nothing is kept in it, also where they chose it before, and what was kept in
it counts as deleted. A copy that was sent holds everything itself, so it can
be kept though its sender has erased the space it was made of.

## Why it is shaped this way

- **The document travels with it.** Whoever has never seen the application
  can still keep the copy, and their service can check it.
- **No version is bent into another.** A changed document is another
  application, so a thing from a newer one is never guessed into a space of
  the older. It is kept in a space of its own.
- **Nobody's word is needed later.** Everything is in the message.
