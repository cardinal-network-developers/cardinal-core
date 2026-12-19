# Ways to connect

**Not normative. Draft; not built.** Named by its hash when published, as
every Basic is ([README.md](README.md)).

Two people who know each other usually meet in more places than one: email,
a game, a site, a shop's page. A way to connect is one of those, which a
person chooses to tell one contact about, so that the contact's window can
list it beside them and open it in one tap. Nothing here is a directory:
each way is told to one contact at a time, by the person, and to nobody
else.

## Where it lives

A way is a node of this document's kind in the
[relationship space](../spec/profiles.md#relationship) the person shares
with that contact, one node per way, set by its author alone, as a
[card](card.md) is:

| Field | Value |
|---|---|
| 1 | what it is, in the person's words: "Email", "Minecraft", "My blog" (text) |
| 2 | the application, where it has a document: its hash (bytes(32)) |
| 3 | the address: an email address, a name in a game, a web address (text) |
| 4 | how to open it: a URI the platform opens, such as `mailto:`, `https:`, or the application's own scheme (text) |
| 5 | where to get it, a record ([below](#getting-the-application)): 1, a web address (text); later fields for the publisher's identity and a signed reference to the release |
| 6 | what the application says of itself, as its document gives it: its name and its one sentence (text) |
| 15 | author-owned = 1 |

So "I have this application" always arrives saying what it is: field 6 in
its own words, field 2 naming exactly which one, and field 5 how to get
it. A reader's window that has never heard of it can still say "Ana is on
Fernlight, a garden-planning game" and offer **Get it**. Field 6 is the
writer's copy, shown as theirs; the document, fetched by its hash, is what
counts.

A way counts only if its author created it in their own relationship with
the person reading it. One node per way, rather than one list, so that two
of the person's devices adding ways at once both keep theirs.

## Telling a contact

Nothing is told by default. The person's window offers it where it fits:
in a contact's Details ("Let Ana know how else to reach you"), and when the
person opens, from a conversation, an application they have told their
window about ("Let Ana know you're on Minecraft?"). Each way is told to the
contacts the person picks. Taking one back deletes its node; the window
says plainly that the contact has already seen it.

The person's window keeps, for itself, which ways the person has and which
applications open them. That list never leaves the device.

## What the other side shows

In the contact's Details, under **Ways to connect**, each way they told this
person, in their words, with the address. Where this device has something
that opens it, **Open**; where not, the address as text, and **Get it**
where field 5 says where. Whether this device has the application is
worked out on this device and never told to anyone. A way the person has
told the contact too is marked as shared by both ("You're both on
Minecraft"), from the person's own ways in the same relationship.

Software that does not know this document shows nothing of it, and loses
nothing: the nodes stay in the relationship
([state.md](../spec/state.md#operations)).

## Getting the application

For now, field 5 is a web address, shown as such, and opened only on the
person's word.

Later, an application's publisher is a Cardinal identity, and field 5
carries that identity and a signed reference to the release in the
publisher's space: a permissive space, which the publisher's software
lets friends of friends join on request, so that the person's friends may
already be in it. The person's device fetches the publisher's
identity log, checks the signature, and may take the binary from a
friend's device that already holds it
([later.md](../later.md#software-distribution)). Field 5 is a record so
that this can come without a new document.

## Why it is shaped this way

- **One contact at a time.** A list everyone could read would say who the
  person is everywhere at once. Told per contact, each contact learns only
  what the person chose for them.
- **Nothing installed is told.** "Open" or "Get it" is decided on the
  reader's device, so the list of what someone has installed, which
  identifies them, goes nowhere.
- **The base carries it without knowing it.** It is a node of a kind named
  by hash in a relationship, which every device stores and syncs; a window
  sets it through the [interface](../interface.md)'s requests for a Basic's
  nodes.
