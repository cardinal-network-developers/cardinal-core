# Card

**Not normative. Draft; not built.** Named by its hash when published, as
every Basic is ([README.md](README.md)).

A card is what a person shows their contacts of who they are: a name and a
picture. The base already carries a suggested name in invitations and
introductions, and keeps every person's own names and pictures for others
([profiles.md](../spec/profiles.md#account)). A card is the part that
changes after people have met.

## Where it lives

A card is a node in each [relationship space](../spec/profiles.md#relationship)
a person has, set by its author alone: a name, and a picture whose blob is
in that space. It is not in one profile space all contacts share, since that
would show each contact who the others are. One person may show one
contact a different card from another's, as a group member may be named
apart ([profiles.md](../spec/profiles.md#group)). By default every
relationship gets the card from the [self node](../spec/profiles.md#account)
and a picture the person chose, and changing it writes one entry in each.

## What the other side shows

The rule of [identity.md](../spec/identity.md#display-names): the person's
own petname and picture for the contact where there are any, and otherwise
the card, marked as theirs. "Use this picture" on the card, or on any
picture, makes it the person's own for the contact, so that it no longer
changes with the card.

## Earlier names

A space keeps its history, so each change of a card is already a dated
entry. Software can show "also called", oldest first, from it, with no list
kept for the purpose. Old pictures last as long as their blobs are kept;
software keeps a small copy of each.

## Mentions

A mention in a message names an identity, not text: the reader's software
shows its own name for that identity, and for one its person does not know,
the name the writer's software saw, marked as not known, with the offer to
ask for an introduction. Software that does not know mentions shows the
text the writer typed, such as "@Dave".
