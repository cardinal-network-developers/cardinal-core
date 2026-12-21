# Experience

The protocol exists so that people can do ordinary things without thinking
about it. This document lists what a person should experience. Each item is
a requirement on the protocol as much as on applications: if the protocol
makes one of these impossible, the protocol is wrong.

## Words a person need not know

Where something can be said without the person knowing a word's technical
sense, say it that way: key, certificate, scope, epoch, entry, blob, chunk,
hash, session, host (say "always-on device" or name the machine), token,
sync conflict (say "two versions"), identity (say the person's name),
petname (say "your name for them", or "saved as"), nickname (it reads as
what others call someone). This is a preference, not a ban: where the
plain way would say less, or say it wrong, use the word. People learn some
of it as they go ([D275](decisions.md#d275-plain-words-are-a-preference-not-a-ban)).

## Setup

- **First device: under two minutes, no account.** Install, type your name,
  write down 24 words (or print a recovery sheet). Optionally pick
  guardians from your contacts later. There is no sign-up, email, phone
  number, or password.
- **Every other device: one code.** "Add this device" shows a short code
  like `4-anchor-harbor-quick` on the new device; type it on your laptop or
  home computer, the devices that manage the others. Everything appears.
- **The recovery sheet** is printed or written once. It holds the 24 words
  and the address of one always-on device. Software reminds you, gently and
  rarely, until you have one, and until you have chosen guardians.

## Daily use

- **One folder, everywhere.** Files appear on every device. Phones and small
  laptops show everything and fetch on open. Nothing asks which device has
  what.
- **Share by putting things where people are.** Drag a file into a
  conversation, or invite someone to a folder. There is no "upload," no
  link expiry, no service choice.
- **Messages, files, and calls live in the same place.** A conversation with
  a person holds everything you share with them.
- **Offline is normal.** Everything works on a plane. Nothing is "pending"
  in a way that blocks the person. Changes go out when they can.
- **Background work stays in the background.** Sync and backup never make a
  call stutter or a page load slowly. The link's priority classes exist for
  this.
- **Continue where you left off.** Open the laptop and the document you were
  editing on the desktop is current. For applications whose state lives in
  spaces, this is automatic.

## Things that go wrong

- **Two versions.** When two people, or two devices, changed the same thing
  apart, the person sees both, labeled by who and where, and picks or
  merges. Nothing is lost and nothing is chosen silently.
- **Lost phone.** On the laptop or home computer: "This phone is lost."
  Everything it wrote that your other devices had already seen is kept. The
  software shows anything else it wrote, and you keep what you recognize.
  The phone is cut off from everything, and contacts' devices learn it the
  next time they connect.
- **Sold or replaced a device.** "I'm done with this laptop." Everything it
  did is kept, and nothing it does later counts.
- **Lost everything.** On a new device: enter the 24 words and the
  always-on device's address. Or ask three of your guardians to approve:
  each reads a short code off your new device. After the waiting period,
  everything returns.
- **Someone has my words.** The software notices the conflicting change,
  says so plainly, and walks the person through asking guardians to settle
  it. Without guardians, it says that the identity is frozen and helps the
  person start over.
- **Beyond recovery.** With no words, no device, and no guardians able to
  act, nothing can prove the old identity is yours. You make a new one and
  ask each contact, by whatever human means you share, to replace the old
  one with it. Their software then stops trusting the old identity and
  offers to copy your shared spaces' contents into new spaces with you.
  This is slow and manual by design: anything faster would also work for a
  thief.
- **A contact asks to be replaced.** This is exactly what a scammer would
  ask, so the software slows the person down. Before replacing anyone it
  says, in substance: "Only do this if you have confirmed it is really
  them, in person or by voice. Scammers pretend to be friends who lost
  their account." It shows when the old identity was frozen, and why, and
  never offers to replace a contact whose old identity is still in good
  standing.
- **Starting fresh.** A space whose history has grown too long is succeeded
  by a new one, by whoever made it. What should carry over does; the old one
  can be archived or dropped. Someone added to a group reads all of it; to
  bring someone in without what came before, whoever made the group starts
  it afresh with them in it. A conversation between two people is never
  succeeded: its history grows slowly. A friendship that has gone wrong is
  not settled this way. Either person can refuse the other, and each keeps
  what they had.
- **Someone is taken out of a group.** Whoever made the group removes them.
  For everyone else nothing moves: the conversation, the files and the
  people are where they were, and nobody is asked anything. The person
  removed is told, keeps what was shared with them until then, and sees
  nothing after.
- **Something this software doesn't read.** When a contact or a group has
  moved to something this software cannot check, it says what it knows,
  not what to do: "This app can't check Ben's identity: it uses a format
  this app doesn't read", and relies on none of it. Nothing half-works.
  There is no official forward path: which formats software reads is its
  maker's choice ([evolution.md](spec/evolution.md#anything-new-is-named-by-hash)).
- **Running out of copies.** "Your photos are only on this laptop" is a
  warning the software can give, because the person's devices check where
  the copies are ([blobs.md](spec/blobs.md#counting-copies)). Fixing it is
  one button: add a friend's always-on device, or your own.

## How sound my setup is

**Draft, 2026-12-20, from the author's idea.** A person's window can look at their own setup and say, area by area,
what is sound and what is weak, with a simple way and an advanced way to shore up each weak spot. It is local: it
reads what this person's devices already hold, and nothing of it is sent anywhere.

The areas, each a question a person would ask:

1. **Getting back in.** "If I lose my devices, can I get back?" Recovery words written down, and proved once;
   guardians, how many, whether enough of them are active and when each was last heard from; a second device of
   their own; an always-on copy to restore from.
2. **My data.** "Is what I care about kept safe?" Each space held on at least two of their devices or a host;
   files held only on this device ([Running out of copies](#things-that-go-wrong)); devices that have not synced
   lately; disk space; two versions waiting.
3. **Being reachable.** "Can people reach me when my phone is off?" An always-on device, of their own or a
   contact's that hosts them; messages that wait with nothing to hold them; their router giving a port on a network
   of theirs; hosts gone quiet.
4. **Only me.** "Is it only me in here?" Devices not used for months; how many devices may add others; programs
   approved on a desktop that cannot keep them apart; anything frozen or disputed; software up to date.

Each item says, in plain words: sound, worth a look, or at risk; one line of why; and two ways to fix it:

> **Being reachable: worth a look.** Nothing holds your messages while your phone is off, so friends' messages wait
> until you are back.
> **Simple:** Ask Ben to host you. Ben has an always-on device and trusts you.
> **Advanced:** Set up a cloud host: an identity of its own, which you run on a small cloud server to host you. It
> holds your spaces sealed, relays and helps your devices connect, and can read nothing.

- **No score.** Plain words per area, never a number to chase, no streaks.
- **It tells once.** One quiet notice when an area turns to "at risk"; otherwise it waits on its page.
- **Asking for help is ordinary.** Hosting each other is how Cardinal works
  ([D280](decisions.md#d280-a-yes-to-sharing-stands-after-a-rejoin-and-the-question-says-what-sharing-is-for)): "Ask Ben to host you" reads as a
  normal thing to do, never as a risk. Only people it fits are suggested: trusted contacts with an always-on device.
- **A cloud host is its own identity.** It is set up as a contact that hosts the person, so it holds only its own
  keys and the person's spaces sealed (a light holder where it can be), and can be cut off as any host can. Nothing
  of the person's keys is on the server.

What the node gives the window for it, beyond what the local interface has: what is held only on this device;
when each guardian was last heard from; when each host last answered; whether the recovery words have been proved;
and each space's count of copies the person's devices can see. Each is a small addition to the interface, numbered
when built.

## Trust is visible

- Contacts are shown by the names **you** gave them.
- A suggested name from someone not in your contacts is visibly marked as
  unverified.
- An introduction always says who introduced.
- An identity whose keys are in dispute is shown as disputed until it is
  resolved.
- An application asking for access to a space says which space and what it
  will be able to do, in a sentence.

## Measures

These are the targets to test against:

| Measure | Target |
|---|---|
| install to first synced file on a second device | under 5 minutes |
| an edit on one device visible on another on the same LAN | under 1 second |
| ... over the internet, both online | under 2 seconds |
| time for a call to connect, both online | under 2 seconds |
| background sync's effect on a concurrent call | none audible |
| a person told something irreversible happened without being asked first | never |
