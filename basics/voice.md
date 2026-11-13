# Voice

Status: draft. **Not normative.** Built in Cardinal's GTK, Android and
Windows clients.

What a frame of a call holds when the call is someone's voice. The service
rings, finds the other devices, and carries each frame without looking at
it ([profiles.md](../spec/profiles.md#calls-guidance),
[apps.md](../spec/apps.md#the-local-interface)). What is in a frame is the
application's, and this is one answer.

## A frame

A frame is, in order:

1. a sequence number: four bytes, most significant first, counting from 0
   and rising by one with each frame its sender makes;
2. one Opus packet (RFC 6716) holding 20 ms of sound, mono, at 48 kHz.

The service carries each frame whole. A sender chooses its bit rate; the
two desktop clients use 32 kbit/s.

A listener orders frames by sequence number and decides for itself how long
to wait for a late one. In a call with several people each voice has its
own sequence and is decoded on its own, then mixed. A sender need not send
silence.

## What is still to settle

- **Nothing says a call is in this format.** A `ring` names no format, so
  the three clients agree only because they were written together. Before
  this document is published, a ring has to be able to say which formats
  its caller offers, each by its document's name, and an answer which one
  it takes. That belongs to the base, and is to be designed together with
  video, which needs it first.
- **What a device does with a call in a format it lacks.** It says that
  someone called and that this software cannot take the call. It does not
  ring as if it could.
- **Echo.** Nothing here is about echo cancellation; it is each client's
  own, and the two desktop clients have none yet.
