# Card

**Not normative. Draft 1; built in the reference service, no window draws it
yet.** Named by its hash when published, as every Basic is
([README.md](README.md)). Until then, its kind is named
`BLAKE3("cardinal basics card, draft 1")`.

A card is what a person shows their contacts of who they are: a name and a
picture ([D371](../decisions.md#d371-a-persons-own-picture)). The base
already carries a suggested name in invitations and introductions, and keeps
every person's own names and pictures for others
([profiles.md](../spec/profiles.md#account)). A card is the part that
changes after people have met.

## Where it lives

A card is a node at the top of the
[relationship space](../spec/profiles.md#relationship) of two contacts:

| Field | Value |
|---|---|
| 1 | the name the person gives themselves (text); absent where they give none |
| 2 | their picture: a [blob reference](../spec/blobs.md#references), sealed for this space; absent where they have none |
| 3 | when the person chose what the card says (uint, milliseconds by the clock of the device they chose it on), and always later than the choice before |
| 15 | author-owned = 1 |

The person's own choice is a node of the same kind in their account, without
field 15, its picture sealed for the account. Every device of theirs reads it
there.

It is not in one space that all contacts share, since that would show each
contact who the others are. Each gets the picture sealed anew, so nothing in
one space names or matches a piece of another.

**Which counts.** Of the cards the same person made in one space, the one
with the greatest field 3, and of two alike the one with the lower node id.
Two devices that chose at once thus end alike. A new card is a new node, and
the ones before it are deleted in the same entry, so a card is never half of
one choice and half of another.

**What is malformed.** A field 1 to 3 that is set apart or not of its type;
no field 3; a name that is empty, has a control character or a space at
either end, or is longer than [a name that travels](../spec/identity.md#display-names);
a picture that is not of the one size below. A malformed card counts for
nothing. A field a reader does not know is passed over, so that a later draft
may add some.

## The picture

A JPEG or PNG of at most 512 by 512 pixels, followed by zeros up to exactly
16 KiB. One size for all of them, and small enough to be one piece: whoever
stores two contacts' sealed spaces learns nothing from its length.

The file holds only what draws it:

- a JPEG: 8 bits a colour, one colour or three, baseline or progressive, with
  at most 100 scans. Left out are its comments and everything an application
  keeps in it: place, time, camera, a smaller copy of the picture from before
  it was cut, colour profiles, and what follows its end;
- a PNG: its header, palette, transparency, picture data and end, and no
  other chunk.

The sender's service writes the file again with only these parts. It does so
whatever a window gave it, and needs no decoder. It refuses with a reason a
file that is neither, is damaged, is over the limits, has its colours stored
for print, or has a note to turn it, which would be lost with the rest. A
window crops, turns and shrinks before it hands the picture over. What can be
seen in the picture is the person's to look at: a house number is not hidden
data.

The reader's service takes a picture only if it is what a sender's would have
made: one with anything left in it, or anything but zeros after it, or over a
limit, is not shown and not asked for again. It looks before any window opens
the file. A window still decodes a stranger's file, as it does with a
picture in a message.

## Giving it

- A device gives a contact the card where the one they have is older than the
  person's choice, or they have none. So someone who becomes a contact later
  gets it, and so does a relationship that
  [moved](../spec/contact.md#moving-a-relationship).
- A person who chose no picture gives a card only to those who met them
  before they chose their name. The others have the name already.
- One contact at a time, in random order, with a random pause between, some
  seconds long. Everyone at once would show whoever watches the person's
  connections how many contacts they have, and which spaces are theirs.
- The device where the choice was made gives it. The person's others wait ten
  minutes, and then give what is still missing.
- Choosing the same again writes nothing.
- Taking the picture away gives a card without one, and the contacts' devices
  stop showing it. Whoever kept a copy has it.

**Who gets none.** A card goes only where the person is already known as who
they are:

- Nobody who is not a contact. Someone in a group sees it only if they are one.
- Nobody the person has [refused](../spec/contact.md#who-a-person-knows).
  Someone refused later keeps the last one, and is told nothing.
- No [persona](../spec/identity.md#personas): it has contacts of its own, and
  neither gives them the person's card nor takes theirs. So a hidden guardian,
  who acts through one, never has a card to show.
- Not the space of a [recovery](../spec/identity.md#recovery).
- Nobody invited by a name the person never went by, since they chose to be
  someone else to them. An invitation carried over from an account that was
  started again does not say what the person was called then.

There is one card for everyone. Different ones for different people, as a
group member may be named apart ([profiles.md](../spec/profiles.md#group)),
would need no change to the form, and is not built.

## What the other side shows

The rule of [identity.md](../spec/identity.md#display-names): the person's
own petname and picture for the contact where there are any, and otherwise
the card, marked as theirs. A name from a card is one more name they gave
themselves: it takes the place of the suggested one, never of a petname,
earlier ones are kept with their dates, and the
[same-name warning](../spec/identity.md#display-names) looks at it as at any
other. "Use this picture" makes the picture the person's own for the contact,
so that it no longer changes with the card. A reader's device takes a new
name or picture from one contact at most once a minute, however often they
change it.

Software that does not know this document keeps the node and shows nothing of
it. It goes on showing the name it learned when they met.

## Earlier names

A space keeps its history, so each change of a card is already a dated
entry. Software can show "also called", oldest first, from it, with no list
kept for the purpose. The picture of a card that was replaced is let go as
any deleted attachment is.

## Mentions

Not built. A mention in a message names an identity, not text: the reader's
software shows its own name for that identity, and for one its person does
not know, the name the writer's software saw, marked as not known, with the
offer to ask for an introduction. Software that does not know mentions shows
the text the writer typed, such as "@Dave".
