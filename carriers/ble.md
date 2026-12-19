# Bluetooth Low Energy

Status: draft. **Not normative.** A carrier endorsed by the authors
([evolution.md](../spec/evolution.md#carriers-are-named-by-hash)), agreed
2026-11-20 ([D74](../decisions.md#d74-trusted-contacts-find-each-other-nearby-by-a-secret-in-the-reach-node)). Built in the reference service, on
Linux (BlueZ) and on Android. Until published, its name is the first 8 bytes of
`BLAKE3("cardinal draft carrier: ble 1")`, under the same guard as draft
formats ([calls.md](../spec/calls.md#formats)).

## What it is for

People who have their phones and nothing else, two of them on a
mountaintop, find each other, sync the spaces they share and write to each
other. And people whose reach nodes went stale meet in range, sync, and so
read each other's current reach nodes, after which they reach each other
from anywhere again. It also shows that nothing in the protocol depends on
IP.

What it gives: messages, sync and a voice call between devices in range,
at tens of kilobytes a second. What it does not: video, or anything at a
distance.

## Finding

A device advertises the service UUID `9aff7475-3349-47e9-9d08-96d65641b52f`
(random, not one from the Bluetooth SIG), with service data under it:

| Bytes | Value |
|---|---|
| 2 | the PSM it listens on, little-endian |
| 64 | exactly 4 tags of 16 bytes, each as on a local network ([hosts.md](../spec/hosts.md#local-discovery)) |

A tag carries no type. The four places hold, in any order, the tags the
device shows: one for its own devices (`t=`), one for its trusted contacts
(`c=`), one for an invitation's secret while one is outstanding, with
`k = derive("one-time", secret)`, and one for a pairing code while it shows
one, with `k = derive("pairing channel", varint(channel))`. A place left
over holds 16 random bytes.

That is how an invitation works over Bluetooth: the invitation carries the
secret, the inviting device advertises a tag made from it, and the other
finds it by scanning. Only the device whose static key an invitation names
advertises its one-time tag, so an invitation that names a host cannot be
accepted over Bluetooth.

A pairing code's three words are never put into a tag: they are 33 bits,
and anyone who recorded a tag made from them could try every code in
seconds. Its tag is made from the channel number alone, so anyone can
make it, and it says no more than `c=<channel>` says on a local network:
someone here is pairing on that channel. The typer checks each tag against the
channel number typed, [connects](#connecting) to the device whose tag
matches, and the two run [pairing](../spec/contact.md#pairing) over that
connection, CPace with its limit of three guesses included. Pairing
messages go over it as link packets do, each prefixed by its length, and
the link session that follows runs over the same connection. A link
packet's first byte is its type, and a channel never starts with a
relayed packet (type 5, which only a host forwards), so the first
packet's type is 1 to 4. A pairing message's first byte is a record's
header, whose low three bits are 5, so the first message on a connection
says which it carries.

That is more than a legacy advertisement holds, so Cardinal sends and
scans only extended advertisements (Bluetooth 5). There is no shorter
form.

A device that sees an advertisement checks each tag in it against every
secret it holds: its own discovery secret, the presence secret each trusted
contact gave it, the one-time secret of an invitation it is using, and the
channel of a pairing code its person typed. When one matches, it
connects. As on a local network, a tag is a hint to try and nothing more.

**A known limit**, as on a local network: a tag can be recorded and played
again, and a device that tries a replayed tag tells whoever replayed it
that a device nearby recognizes it. The handshake fails, so they learn
nothing more.

## Connecting

Over an L2CAP connection-oriented channel (LE credit-based, Android 10 and
later, BlueZ, Windows 10 and later) to the PSM advertised. Link packets go
over it as over TCP: each prefixed by its length as a 16-bit integer
([link.md](../spec/link.md)). The session proves itself as any does, by the
other's key.

An endpoint with this carrier has a 6-byte Bluetooth address and the PSM as
its port. Addresses rotate, so an endpoint is useful only to a device in
range now, such as one of the person's own devices told it in rendezvous.
Nothing at a distance can dial it, so it is never named in a reach node.

## The person's choice

Bluetooth is optional, and the person's: two switches, three states.

- **Off**.
- **On while Cardinal is open**: it advertises and scans while a window is.
- **On while it is closed too**: it keeps advertising and scanning in the
  background, where the system lets it.

A device whose radio cannot send extended advertisements stays off. Where
the switches are, it says why, for example: "This phone is too old for
Cardinal to find people nearby. Wi-Fi and the internet still work."

Reasonable expectations, not promises. Phones limit scanning in the
background, Android most of all, so two phones find each other quickly
while Cardinal is open, and otherwise when their systems let them scan;
on Android, running while closed needs a foreground service and its
notification, and costs some battery. Range is tens of metres.
