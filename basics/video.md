# Video

Status: draft. **Not normative.** Built in Cardinal's GTK, Android and
Windows clients and the reference service, between two people, tested with
test pictures only; [viewports](#viewports), [groups](#groups) and
[cameras](#cameras) are in the reference service only, so far. Its name, until published, is the draft name for
`video vp8 1` ([calls.md](../spec/calls.md#formats)).

What a frame on a call's video channel holds. Agreed 2026-11-20
([D73](../decisions.md#d73-a-ring-names-its-formats-video-is-vp8-in-rtp-sound-first)): VP8 for now, the existing priority classes with
sound first, two people first and large groups later, draft names with a
guard.

**Codec.** VP8 (RFC 6386), because no royalties are owed on it, GStreamer
ships an encoder on every Ubuntu desktop, and Android has one on every
device since 4.1. One stream per device, 640×360 at 15 frames a second to
begin with, at most 1280×720 at 30, or the part of that picture its
receivers keep ([viewports](#viewports)).

**Frames are RTP packets.** Each datagram's application frame is one RTP
packet (RFC 3550) carrying VP8 as RFC 7741 says, payload type 96, a 90 kHz
clock, at most 1000 bytes. RTP already does what a picture larger than one
datagram needs: a sequence number, a timestamp per picture, the marker bit
on its last packet, and RFC 7741's descriptor saying where a picture and a
key picture start. Any RTP stack takes it as it comes: the GTK client hands
the packets to GStreamer's `rtpjitterbuffer ! rtpvp8depay ! vp8dec` and
sends what `vp8enc ! rtpvp8pay mtu=1000` makes. I first drew a format of my
own for the pieces; RTP is the same thing, already written down, and
Android and Windows have it too.

**Key pictures.** A sender sends a key picture every two seconds, so a
receiver that lost one, or came in late, waits at most that long. RTCP
feedback (a picture-loss indication, RFC 4585, and receiver reports) may
share the channel later, told apart from RTP as RFC 5761 does; no client
sends any yet. In a group a receiver asks for one with `key`
([groups](#groups)).

**Rate.** A sender starts at 500 kbit/s, constant. Adapting to the link,
from RTCP receiver reports, is for later; until then 640×360 at 15 a
second at 500 kbit/s is what is sent. Sound comes first: video is sent in
the **interactive** class, voice in real-time, so a link short of room
drops pictures before words.

**Groups** are [below](#groups): two sizes, asked for by each receiver,
passed on as voices are.

**Nobody is asked until a camera is on.** Each device tells the others on
the call whether its camera is on ([cameras](#cameras)). A window asks its
person whether to see someone's video only when that someone's camera comes
on, "Ana is sharing video. Show?", and never at the start of a call. A
person whose own camera is on is not asked: having one's camera on is
taking the others' video.

**Turning it off.** A person can send no video and still take it, or take
none: a device that answers with only voice in field 4 is sent no video.
Receiving video is each side's own choice, per call, and nobody is made to
see anyone. Turning video on during a call is a new `join` (in a group) or
`answer` (between two) with the new list. Between two people either side
may send one, on the session the call is on, the caller too: from then on
the list names what *that* side takes, of what the ring offered, and the
other sends it only that, starting or stopping video at once. Until a side
answers again it takes what the first answer took. Sending is the
sender's own: a window that shows nothing of its camera sends nothing.
Software from before this ends a call on an `answer` it was not waiting
for, so a device answers again only when its person changes what they
take, or their camera comes on ([cameras](#cameras)).


## Cameras

Agreed 2026-11-23. A call asks nobody to take video until someone's camera
is on, and so each device says whether its camera is on: whether it is
sending video now, or would be to anyone who took it. Like a viewport it is
ephemeral, travels with the call, and is never stored.

**What a window does with it.** When another party's camera comes on, a
window whose own camera is off asks its person "<name> is sharing video.
Show?", and takes that party's video on a yes: between two people a new
`answer` taking video, in a group a level for that sender. A window whose
own camera is on asks nothing and shows them. A camera going off ends the
question: there is nothing to show. A window does not ask at the start of a
call, and an answer to a ring takes voice only unless its person's camera is
already on, or they chose video when they answered.

**A camera on takes video.** Between two people, a service whose window
says its camera came on takes the other side's video at once, if the ring
offered it and its answer did not: a new `answer` naming what it took, and
video. An answer it sends while its camera is on takes video too, and a
caller whose camera is on answers again so as soon as an answer without
video comes. Its person is not asked. Since that second `answer` can come
before the answering device has started carrying the call, a device takes
a new `answer` on its live call from the session the call is on even then. In a group each window chooses its levels, and one
whose camera is on asks for what it shows without asking its person.

**On the wire** it is a frame on the video channel, sent in the real-time
class:

```
3 || on (1)
```

`on` 1 when the camera is on, 0 when it is off; any other value, or another
length, is not a camera word. No RTP packet, viewport or picture begins
with 3. A device says it when its camera changes, and again every five
seconds while it is on; one said to be on and not said again for twelve
seconds is taken to be off. Between two people it goes as it is, on any
call whose ring offered video, whether or not the other side took it, since
that is what the other side asks by. In a group it is framed and signed as
a viewport is:

```
voice (8) || number (4, big-endian) || signature (64) || camera
```

the signature over `"cardinal call camera v2" || space id || call id ||
voice || number || camera`. The number is its device's own count of camera words, beginning
at the time in fiftieths of a second. A device checks one as it checks a
viewport, keeps the newest number of each voice, and passes a newer one on
to every other link, so that everyone on the call has every sender's.

**Between window and service** it is a record on the `call-media`
connection ([interface.md](../interface.md)),
`{0: 7, 1: camera}`, a boolean, from the window: when it opens, and
whenever its camera comes on or goes off. The service tells those on the
call, and takes the camera to be off when the window's connection goes. It
says what it was told in `call`: between two people `camera`, whether the
other side's camera is on, and in a group `camera` on each of `voices`. A
camera coming on or going off is a change to `watch`. A service from
before this says no `camera`; a window that finds none asks at the start of
a call, as before.


## Viewports

Agreed 2026-11-22. A receiver fills its screen with the picture, and the
sender sees what its receivers see.

**A receiver says its shape.** Each device showing a person's video tells
the sender the shape of its viewport, the area the picture fills: width and
height, as two small integers, best in lowest terms (`16, 9`; a phone held
upright, `9, 19`). It says so when it starts showing the video, and again
whenever the shape changes, as when the phone turns or the window is
resized. A viewport is ephemeral: it travels with the call and is never
stored.

**A receiver fills its viewport.** It scales the picture to cover the
viewport and keeps the centre: no bars. For a picture whose width over
height is S, in a viewport whose width over height is R, it keeps

- a fraction **min(1, R/S)** of the picture's width, and
- a fraction **min(1, S/R)** of its height,

centred. One of the two is always 1. Bars are only for a person who chose
to see the whole picture, or while no picture has come, and are then the
application's background colour, never black.

**The sender's self-view shows the union**: the centred area with the
widest width fraction and the tallest height fraction among its receivers'
crops, which is all that anyone sees. A sender may encode only that area,
cropping before it encodes; a receiver then crops what comes by the same
rule, against the shape that came, and sees what it would have. With no
viewport from anyone, none yet or software from before viewports, it shows
and sends the whole picture. In a group the self-view also draws a subtle
yellow reticle around the **intersection**: the centred area every receiver
keeps, with the narrowest width fraction and the shortest height fraction.
Within a self-view showing the union, the reticle is the centred
`w_min / w_max` of its width by `h_min / h_max` of its height. A face kept
inside it is seen by everyone. With one receiver the union is the
intersection, and there is no reticle.

For example, a 16:9 camera (S = 16/9) sent to a phone held upright (R =
9/16) and a 16:10 laptop (R = 8/5): the phone keeps 81/256 of the width, a
little under a third, and all the height; the laptop 9/10 of the width and
all the height. The self-view shows the middle 9/10 of the camera's width,
and in a group, the reticle the middle 81/256 of the camera, about a third
of what the self-view shows.

**On the wire** a viewport is a frame on the video channel
(`first16(BLAKE3(space id || call id || format name))`), sent in the
real-time class:

```
1 || width (2, big-endian) || height (2, big-endian)
```

each side from 1 to 65535. No RTP packet begins so, RTP's first byte
starting with the bits 10, so a receiver tells a viewport from video by its
first byte. Between two people it goes as it is, and only on a call that
took video. In a group it is framed and signed as a group call's sound is
([calls.md](../spec/calls.md#frames)):

```
voice (8) || number (4, big-endian) || signature (64) || viewport
```

the signature over `"cardinal call viewport v2" || space id || call id ||
voice || number || viewport`, so that a viewport is never taken for sound. The
number is its device's own count of viewports, beginning at the time in
fiftieths of a second, as frames do. A device on a group call checks a
viewport as it checks a frame, against the devices of the group's members;
it keeps the newest number it has seen of each voice, and passes a newer
one on to every other link, since every sender needs every receiver's. A
link's viewports count towards the frames a device takes from it. A device
says its viewport again every five seconds, since datagrams are lost and
devices join late, and a viewport not heard again for twelve seconds is
gone.

**Between window and service** a viewport is a record on the `call-media`
connection ([interface.md](../interface.md)),
`{0: 3, 1: width, 2: height}`. A window sends its own when it starts
showing the call and whenever it changes; the service tells those on the
call, says it again every five seconds, and forgets it when the window's
connection goes. A window is given each receiver's as it comes, with `3:
from`, the voice it is, in a group, and forgets one not given again for
twelve seconds.


## Groups

Agreed 2026-11-22. In a group each sender encodes its picture in two
sizes, each receiver asks each sender for the size it shows, and devices
pass pictures on as they pass on voices, never decoding them. The case to
get right is a household: four to six people, mostly on one network.

**What a window shows** is its own choice. As starting defaults a phone
shows up to four faces at once and a desktop application up to six; each
device decides what it can handle. Which faces, and how they are laid out,
is the window's too: pinning someone is asking them for large and laying
the others out around them.

**Two sizes.** A sender encodes its picture twice, each size its own RTP
stream with its own sequence numbers and key pictures: **small**, about
320 pixels wide at a low rate, and **large**, about 960 wide. Each is
cropped to the union of the viewports of those it goes to
([viewports](#viewports)). It need encode only the sizes asked of it,
which its service tells it, and may leave out large.

**Levels.** A receiver asks of each sender for a **level**: 0 none, 1
small, 2 large. Levels are ordered, and each asks for an upgrade over the
one below, which may not be granted: a device asked for a level sends the
largest size it **has** up to that level, never a larger one. So asked for
large it sends small when small is all it has, and asked for small it never
sends large. A device has a size of a sender when a picture of it came, or
for its own, was sent, in the last second. A device on a weak or metered
link asks for less.

**Passed on like voices.** A device takes a sender's pictures from one link,
and asks only that one: the sender's own device, if linked with it;
otherwise the link that first brought the newest of the sender's frames
(sound, presence, viewport or picture) heard in the last twelve seconds,
unless that link itself asks this device for the sender. There it asks
every level it needs of that sender: its own window's, and each that its
links ask of it. So a device whose links ask one for small and another for
large asks for both, and passes small to the one and large to the other; a
device that only carries the call asks for its links alone. It passes a
picture it has not seen on to each link that asked for its sender at a
level whose largest size had here is the picture's, and to no other. Each
link so carries only what is asked of it, however many are on the call.

**On the wire** a picture is a frame on the video channel, in the
interactive class, framed and signed as a viewport is:

```
voice (8) || number (4, big-endian) || signature (64) || 2 || size (1) || RTP packet
```

size 1 small or 2 large, the signature over `"cardinal call picture v2" ||
space id || call id || voice || number || 2 || size || RTP packet`. The number is its
device's own count of the pictures of that size, beginning at the time in
fiftieths of a second, as frames do. A device checks a picture it has not
seen as it checks a frame, against the devices of the group's members,
remembers which of the last 512 numbers of each sender's size it has seen,
and passes on only pictures that hold. It takes at most 1000 pictures a
second from one link, apart from its frames, and drops the rest unread.

**In a space whose suite signs frames with call keys**, as space suite 2
does, pictures, viewports and camera words are signed as that space's
frames are ([calls.md](../spec/calls.md#call-keys)), with the same call
keys and windows: after the number comes the key byte, the call key's
sequence modulo 256, and the signature is the call key's. A picture is

```
voice (8) || number (4, big-endian) || key (1) || signature (64) || 2 || size (1) || RTP packet
```

signed over `"cardinal space 2 call picture" || call id || voice || number
|| key || 2 || size || RTP packet` in space suite 2. A viewport and a
camera word likewise carry the key byte, and are signed under `"cardinal
space 2 call viewport"` and `"cardinal space 2 call camera"`, with the key
after the number. One under a key not held is dropped, as a frame is, and
one whose signature fails lets its link go.

Levels and key pictures are words between neighbours, as `prune` and
`graft` are, never passed on as they came: datagrams in the real-time class
on the call's **asks** channel, `first16(BLAKE3(space id || call id ||
format name || "asks"))`.

- **`levels`**: `1` followed by up to 64 of `voice (8) || level (1)`,
  everything this device asks of that link, in place of what it asked
  before. A voice may be named twice, with two levels, by a device whose
  links want both. A level above 2 counts as 2. A device says it when it
  changes and again every two seconds while it asks anything, and an empty
  one when it stops; a link's levels not said again for six seconds are
  forgotten.
- **`key`**: `2 || voice (8) || size (1)`, a key picture of that size of
  that sender is wanted, as when a receiver starts on a size or lost a
  picture. A device heeds it only from a link that asks it for that sender:
  it tells its window if the voice is its own, and otherwise asks the link
  it takes that sender from; at most once a second for each sender and
  size.

Words about a voice that is not one of the group's members' devices are
ignored.

**Between window and service**, on the `call-media` connection
([interface.md](../interface.md)):

- A window says its level for each sender, `{0: 4, 1: level, 3: from}`,
  when it starts showing them and whenever it changes; 0 stops them. The
  service holds a window's levels until it says otherwise or its
  connection goes.
- It sends its pictures as `{0: 2, 1: RTP packet, 2: format, 4: size}`; in
  a group, one without a size is not sent.
- It is given the pictures that come, `{0: 2, 1: RTP packet, 2: format, 3:
  from, 4: size}`, only those of the size its levels select.
- It is told which sizes are asked of it, `{0: 5, 1: small, 2: large}`, two
  booleans, when that changes and every five seconds.
- It asks a sender for a key picture with `{0: 6, 3: from, 4: size}`, and
  is told `{0: 6, 4: size}` when someone asks it for one: its next picture
  of that size is then a key picture.


## What is still to settle

- **Large groups.** [Groups](#groups) above is made for a household. Large
  video conferencing over the call mesh is the goal: it should do what a
  central server cannot, and is to be designed when it is built.
- **Adapting the rate** from RTCP receiver reports, and, between two
  people, asking for a key picture after a loss.
- **Other formats** are other documents: H.264 is left out for its patents
  until its liability is understood, AV1 can come later, and so can
  formats of a different kind, such as a face's motion sent as numbers and
  rebuilt on the far side.
