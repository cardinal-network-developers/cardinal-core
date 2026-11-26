# Clipboard

**Not normative. Draft; built in the reference service, its command line,
and the GTK window.** Named by its hash when published; until then the clients agree on the
name below.

What a person copies on one of their devices can be pasted on their others,
for a few minutes: a result on the desktop, pasted on the laptop, with no file
saved in between.

## Whose

Only the person's own devices. A copy is an
[ephemeral message](../spec/spaces.md#ephemeral-messages) labeled with their
account space, whose only members are their devices, so the base already
keeps it from anyone else. Sending something to someone else is a message.

## Not kept

Nothing of a copy is written to a space. Spaces only grow, and every copy
would be kept for good. A device keeps the last copy in memory, and offers it
for ten minutes after it was made; the newest copy on any of the person's
devices is the one pasted everywhere.

A device that was offline when something was copied does not get it later.

## The message

One message on its own stream of the `ephemeral` service:

| Key | What |
|---|---|
| 0 | the name: until published, `BLAKE3("cardinal basics clipboard, draft 1")` |
| 1 | the account space's id |
| 2 | the text, UTF-8, at most 64 KiB |
| 3 | when it was copied, milliseconds since 1970 |

A device takes one only from a device of its own person, for their account
space. A time ahead of its own clock counts as now.

Text only, for now. Pictures and other kinds would ride on a notice of what
is there, fetched only when pasted, so that copying something large costs
nothing until it is wanted.

## What windows do

- **A copy from another device is told of** with where it was made and its
  start, and a way to put it on this device's clipboard. A desktop gives the
  clipboard only to a window in front, so that brings the window forward.

- **Passwords are never sent.** What a password manager marks as sensitive
  (KDE's `x-kde-passwordManagerHint`, macOS's `org.nspasteboard.ConcealedType`,
  Android's `EXTRA_IS_SENSITIVE`) is not copied to other devices.
- **One switch per device**, on by default: whether what is copied there goes
  to the others.
- Android lets no app read the clipboard in the background, so a phone sends
  what it copies when asked to (a share action or a quick-settings tile), and
  can always paste.
