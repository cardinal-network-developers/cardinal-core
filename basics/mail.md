# Mail

Status: draft. **Not normative.** Not built.

A letter is writing with a subject, long if it needs to be, kept together
with its answers as a thread. It goes to a person or to a group, as a
message does, and by the same road. What differs is its shape: it has a
subject, it stays in one piece instead of scrolling by, its text is
formatted, and it waits to be read.

There is no address to write to. A letter reaches the members of a
conversation that already exists, so nobody a person has not connected
with can send them one.

## A letter

A letter is an ordinary message
([profiles.md](../spec/profiles.md#relationship), kind 2) in the
conversation of the person or group it is for. Its text is the body.

Under that message its author creates one node of this document's kind,
the **heading**:

| Field | Value |
|---|---|
| 1 | subject (text) |
| 15 | author-owned = 1 |

A message with a heading under it is a letter. A heading counts only if the
message's own author created it: anyone may create a node under a message,
and one that someone else put there is nothing. If the author made more
than one, the first in log order is the heading. Changing the subject is a
`set` on its field 1.

Software that does not know
this document keeps the heading and does not show it
([state.md](../spec/state.md#operations)), so there the letter is a long
message and its answers are replies. Nothing is lost and nothing is hidden.

## The body

The body is CommonMark text.

- Raw HTML is not rendered. It is shown as the text it is.
- An image whose destination is a number shows that attachment of the
  message, counting from 1. No other image is shown.
- A link is shown as a link. Nothing is fetched from the network because a
  letter was opened.

So a letter can be read as plain text by anything, and opening one tells
nobody that it was opened.

A body is at most what an entry holds, 256 KiB. Anything longer, or laid
out for print, is a file sent with the letter.

## A thread

A thread is a letter and every message that answers it, directly or
through another answer (the message's "in reply to"). An answer is an
ordinary message, short or long. It needs no heading of its own.

## What software with mail shows

- **Mail**: every thread from every person and group, the most recently
  active first, with its subject, who is in it, its first line, and whether
  anything in it is new.
- **In the conversation**: a letter appears once, as a card with its
  subject. Its answers are shown in the thread and not in the conversation.
- **A thread** opens as a page: the subject as its title, then each letter
  and answer with its author and time, attachments beneath, and a place to
  answer at the end.
- **Writing one** is a page with a subject line, not a one-line box.
- A letter does not interrupt as a message does. How it is announced is the
  reader's setting.

## Still to settle

1. **One entry, or two.** The heading names the message it is under, and a
   node's id comes from the id of the entry that creates it. So the
   message and its heading cannot yet be created in one entry: the base
   says an op may name a node made earlier in the same entry, and gives no
   way to write that. Until it does, a letter is two entries, and between
   them it is a plain message.
2. **What is the reader's own.** Whether a thread has been opened, whether
   it is done, and a letter not yet sent are private to one person and
   should be the same on all their devices. Where an application keeps
   such things is not yet said ([apps.md](../spec/apps.md)).
3. **People who are not already a group.** A letter to several people who
   share no conversation would make a small group named by its subject.
   Not designed.
4. **Ordinary email.** Nothing here speaks to it. A bridge would be an
   agent with an identity of its own, and another document.
