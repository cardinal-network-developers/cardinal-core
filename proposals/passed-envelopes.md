# Proposal: envelopes passed on by people you know

**Ideas stage, 2026-12-09. Not normative, nothing built.** This records a
path forward so that nothing done now closes it. The author may think more
about it before anything here is designed.

## What it is for

Limited contact beyond a person's contacts, without strangers on the wire
([D103](../decisions.md#d103-nothing-on-the-wire-for-strangers-or-the-public)):

- **A small exchange with a near stranger.** A chess game with someone met
  in a group, a move at a time, without first becoming contacts.
- **Pull-only mail.** The author's idea from about 2016, which started
  Cardinal: "Here is an envelope with an email subject line. The body of
  the email is this id in this space. Here is how you reach it and
  permission to request the blob." The sender sends only a notice, and the
  reader pulls the body if they want it.
- **Help for everyone.** The author: "such services are important to
  provide for each other because it improves capability for everyone."

Listing everyone seen is for telling who is who, not for reaching them
([D148](../decisions.md#d148-your-windows-list-everyone-you-know-applications-only-whom-you-pick),
amended). What a person does after looking is theirs. Asking someone to
pass a message on by hand ("Please tell aunt Margaret that dinner is
Tuesday") is a person relaying, not a protocol tool. This proposal is the
protocol tool for when software does the passing.

## What exists

An [envelope](../spec/hosts.md#envelopes) is a sealed message of at most
1024 bytes, about one packet. Today it travels only to a host's mailbox, by
a token, sealed under a space's epoch key, so it reaches only someone who
shares a space with the sender. A blob reference carries its key and can be
handed outside its space, and chunks are served by id to any peer a device
has a session with ([blobs.md](../spec/blobs.md)). Each identity has
encryption keys anyone who holds its log can seal to.

## The shape

### An envelope routed through named people

The author: "It would go by way of known connections. 'Please send this
envelope to Bob via Bert and Tom.' Then Bert and Tom's devices decide if
they will comply. The cost is low: one envelope is a single packet,
normally."

- **Sealed to the recipient.** The content is sealed to Bob's identity's
  encryption key, with the sender's signature inside the seal. A carrier
  sees the next hop and nothing of what it carries.
- **A route of people, chosen by the sender.** Each hop is a contact of the
  one before it: the sender knows Bert, Bert knows Tom, Tom knows Bob. Each
  carrier sees only who handed it the envelope and whom to hand it to next.
  The route for each hop after that is sealed to that hop.
- **Each carrier decides.** Carrying is a favour asked of a person's device,
  within limits that person sets: whether, for whom, how many, how large. A
  refusal is silent and costs the sender one envelope. A flood traces back,
  hop by hop, to someone a carrier knows, and it ends when they refuse that
  person.
- **The recipient decides.** Bob's device sees the route the envelope came
  by, from the sender's signed route inside the seal. "Bob decides if
  there are too many hops or some untrusted intermediary, and evaluates
  whether he wants to pull the blob." His software can drop envelopes from
  routes he does not accept without showing them.
- **Not kept.** An envelope is not an entry in any space. It is held until
  delivered or until it expires, and then dropped. A chess game does not
  pile up in anyone's history.

### Inside a group

Members of a group a person shares with someone are already vouched for by
the group ([requirements.md](../requirements.md#simplifying-assumptions),
assumption 1). Within a group, the route can be the group itself: members'
devices pass the envelope along the sessions they already keep for it, as
they pass the group's news on
([sync.md](../spec/sync.md#passing-news-on)). The recipient finds theirs by
trying to open it, so carriers learn only that some member wrote to some
member. Each person says, per group, whether they take envelopes from
members who are not their contacts, as they say whether they accept
introductions. These are exactly the people the seen list shows with a
group.

### Pulling what an envelope names

An envelope that names something larger, such as mail's body, carries the
reference (its key included), where it is held, and a **pull permission**:
a one-purpose secret the holder's device accepts a handshake with, as it
accepts an invitation's
([D103](../decisions.md#d103-nothing-on-the-wire-for-strangers-or-the-public)
allows unknown keys only with an invitation the device issued). The
permission lets its holder fetch only the chunks of that reference, until
it expires or the sender revokes it. Nobody without it can connect, so
nothing is open to strangers. The pull goes either over a direct session
made with the permission, or back along a chain of contacts who agree to
relay it. Which, if either, is the recipient's choice: "maybe only through
a chain of contacts relaying or connecting directly."

### A space no one is a member of

The author: "Maybe there aren't public spaces but maybe there are a sort of
anonymous space." A sender's outbox could be a space only the sender's
devices hold, whose blobs are handed out one reference and one pull
permission at a time. No reader is a member, and no reader sees any other
reader, or anything not handed to them. Public spaces stay out
([D102](../decisions.md#d102-no-public-spaces)): nothing in such a space
can be found without being handed it.

## What it would also answer

In [later.md](../later.md):

- **Ringing a member who is not a contact**, in a group call: a ring passed
  on towards whom it names.
- **A mesh of phones**: envelopes carried by devices in range, which is the
  group form with carriers met by radio.
- **Strangers and followers**, in part: first contact through someone both
  know, not through a front door.

## Open

- How a carrier's limits are said, and whether carrying for others belongs
  among what a device that [helps others](../spec/hosts.md#devices-that-help)
  does.
- How many hops, if any, the spec bounds, or whether that is only the
  recipient's choice.
- Whether the app picker may offer someone only seen for an application
  that sends only envelopes. Today it cannot choose them, because a space
  is offered through a relationship.
- Expiry, and what a sender learns of delivery: nothing, or a signed
  receipt passed back along the route.
- Whether the route's people, which each carrier partly sees, are too much
  metadata, against carrying by group, where carriers see less.
