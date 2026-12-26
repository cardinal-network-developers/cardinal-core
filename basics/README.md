# Basics

**Not normative.** Nothing here is part of the protocol. A device that knows
none of it is a complete Cardinal device, and two such devices can still
connect, write to each other, share files, and ring each other.

Basics are applications that the authors of the specification endorse and
build into their own software first, so that what most people expect works
the same in more than one client from the start. An endorsement and an
early implementation are all that set them apart. Anyone may publish
another way to do the same thing, and nothing in the protocol prefers
either ([evolution.md](../spec/evolution.md#basics)).

What makes one of these a standard is that implementers take it up. It is
then the standard among the people who use those implementations, and for
nobody else.

## What belongs here

**What has to work between people who use different software**, beyond who they
are and how their data travels, which is
[the base](../spec/evolution.md#what-belongs-in-the-base)'s. Above all, that is
where one big silo stands between people today, and whoever is not in it is left
out. A Basic is meant as a useful replacement for such a silo
([D381](../decisions.md#d381-what-belongs-in-basics)).

Calendars, video calls and mail are such, and one day perhaps light social media,
buying and selling, live streams and video, books and news. Each of these last is
a project of its own, for when the base has settled, people ask for it, and
somebody will maintain it. Nothing of them is designed.

**And the rules by which anybody builds an application of their own and shares
it**: how it appears on somebody else's screen, how things are brought into it,
how a copy of it is given away ([below](#an-application-of-your-own)).

**Not personal applications.** Shopping lists, recipes or knitting patterns can
have a thousand formats side by side and bother nobody. Whoever is let into
somebody's list gets its document and its look with it, so they need no agreement
beforehand. Those the authors made for themselves are described with their
programs.

## The rules they keep

The same as any application's.

- **No special codes.** Every kind, op and format here is named by the hash
  of the document that defines it
  ([evolution.md](../spec/evolution.md#anything-new-is-named-by-hash)). No
  small integer is set aside for any of them, and none will be.
- **Nothing a device must know.** The service stores, syncs and carries
  what these define without understanding it, as it does for any
  application.
- **The plain thing still shows.** Whatever one of these adds to something
  the base defines, software without it still shows the base's part, or
  says that something is there which it cannot show. Nothing fails
  silently.
- **A name is final.** A document's name is its hash, so a published
  document never changes. A change is a new document with a new name, and
  software says which ones it has. A draft has no name yet.

## What is here

| Document | What | Status |
|---|---|---|
| [voice.md](voice.md) | the sound of a call | draft; built in the three Cardinal clients, by agreement among them and not yet by name |
| [mail.md](mail.md) | letters with a subject, kept in threads | draft; not built |
| [card.md](card.md) | the name and picture a person shows their contacts, earlier names, and mentions | draft 1; built in the reference service but for mentions |
| [clipboard.md](clipboard.md) | copied on one of a person's devices, pasted on the others | draft; built in the reference service and its command line, by agreement and not yet by name |
| [calendar.md](calendar.md) | events, one calendar to a space, in RFC 5545's values | draft; built in the reference service's command-line calendar |
| [import.md](import.md) | pages into an application's space with the help of any AI, by copying a text and its answer | draft 1; built in the reference implementation, and in its windows for Android and Linux |
| [ways.md](ways.md) | the other places a person can be reached, told to one contact at a time, opened in one tap | draft; not built |
| [links.md](links.md) | a message that points into an application, shown as a card with Open | draft 1; drawn by the GTK window |
| [copies.md](copies.md) | a copy of an application's space, or of one thing in it, sent to someone to keep | draft 1; built in the reference service |
| [light.md](light.md) | what an application can be with a document and a look alone, and what needs a program | draft 1 |
| [looks.md](looks.md) | how an application's space appears, as data that travels with it, and what ticking and moving a thing writes | draft 1; built in the reference service |
| [acquaintances.md](acquaintances.md) | whom a person knows, shown to their contacts, so a reader sees who says what about an identity | draft 1; not built |

## What is not here

Whatever [the base](../spec/evolution.md#what-belongs-in-the-base) holds,
which is normative and in [spec/](../spec/). And personal applications, the
authors' own among them, however good: those are their makers' to publish.

## An application of your own

Nobody has to be asked, and nothing has to be registered. This is all of it, from
an idea to a friend who has it open in software from another maker.

1. **Write its document**: which kinds of thing there are, where each goes, and
   what each field means
   ([profiles.md](../spec/profiles.md#the-application-document)). Its hash is its
   name. A few names of fields are known to every window, such as `order`
   ([looks.md](looks.md#fields-known-by-their-names)).
2. **Write a look for it**, if it is to look like something of its own
   ([looks.md](looks.md)). Without one, a window arranges it by itself. There is
   [an example](looks.md#an-example) of both, byte by byte.
3. **Make a space of it.** Its genesis names the application in `start` field 1
   ([profiles.md](../spec/profiles.md#applications-normative)), and holds the
   [document](../spec/profiles.md#document-nodes) and the
   [look](looks.md#where-it-lives), each in a node of its own.
4. **Share it** as any space is: add the person, and
   [offer](../spec/spaces.md#holding-a-space) it to them. The document says
   whether those added may write unless the owner says otherwise.
5. **They open it.** Their software checks that the document is the one the space
   names, reads the look, and draws the space. It had to know neither before. What
   each writes is checked against the same document
   ([profiles.md](../spec/profiles.md#what-the-writers-service-checks)), and a tick
   means the same on both sides ([looks.md](looks.md#ticking)).
6. **They may go on with it.** The space holds all it takes to start another of the
   same application, with friends of their own. A [copy](copies.md) gives somebody
   what is in it today, and [import.md](import.md) brings in what is on paper.

A look can change at any time. A document cannot: a changed one is another
application, and spaces of the first stay what they were. So it is worth trying one
out for a while before others have lists in it.

A program is needed only for what a look cannot do, which is to work something out
([light.md](light.md), [apps.md](../spec/apps.md)). It works on the same spaces, beside the window.
