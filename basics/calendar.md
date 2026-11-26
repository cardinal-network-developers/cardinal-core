# Calendar

**Not normative. Draft 1; built in the reference service's command-line
calendar (`cardinal-calendar`).** An [application](../spec/profiles.md#applications-normative):
the record below, named by its hash once published. A draft has no name
yet: every change to it is another application.

One calendar is one space, since members are per space: a person's own,
another's shared with them, and any that several keep together. Values are
those of [RFC 5545](https://www.rfc-editor.org/rfc/rfc5545), the format
every calendar already speaks, so an importer copies them and nothing is
invented.

## The document

| Key | Value |
|---|---|
| 0 | 14 |
| 1 | `Calendar` |
| 2 | `Events, shared with the people you choose` |
| 4 | `{1: 1, 2: 0}`: shared; those added are readers unless the owner says otherwise |
| 5 | the kinds below |
| 6 | the words below |
| 8 | `en` |

| Kind | Name | Goes under | Fields |
|---|---|---|---|
| 1 | calendar | root | 1 name: text; 2 colour: text; 3 zone: text; 4 frame: bytes |
| 2 | event | root | 1 title: text; 2 start: text; 3 end: text; 4 zone: text; 5 all day: boolean; 6 location: text; 7 notes: text; 8 repeat: text; 9 for: member, a list; 10 tags: text, a list; 11 uid: text |
| 3 | change | event | 1 occurrence: text; 2 cancelled: boolean; 3 title: text; 4 start: text; 5 end: text; 6 zone: text; 7 location: text; 8 notes: text |

None is author-owned.

## The words

Field 6 holds this text, every line ending in a line feed:

```
A calendar space holds one calendar node, the events of the calendar, and the changes made to single occurrences of repeating events.
Times are Earth's civil times unless the calendar names a frame.
Every value is in the one canonical form RFC 5545 gives it.
A date is a DATE, such as 20261121. A time is a local DATE-TIME with no zone and no Z, such as 20261121T180000.
A zone is an IANA time zone name, such as America/Chicago. There is no VTIMEZONE.
Calendar, field 1: the calendar's name. Field 2: a colour to show it in, as # and six lowercase hex digits; a hint only. Field 3: the zone of times that name none.
Calendar, field 4: the frame whose clock the times are on, by the name of a frame document. Absent, it is Earth. A program that does not know the frame never shows the times as Earth's.
Event, field 1: the title. Field 2: when it starts, a date or a local time. Field 3: when it ends, of the same form; a date ends the day it names.
Event, field 4: the zone of its times. Absent, the calendar's; with neither, the times are floating, the same clock time wherever one is.
Event, field 5: it lasts all day; its start and end are dates.
Event, fields 6 and 7: where, and notes, as plain text.
Event, field 8: how it repeats, as the value of an RRULE, such as FREQ=WEEKLY;BYDAY=TH.
Event, field 9: the members it is for. Field 10: tags, as plain text.
Event, field 11: the UID of RFC 5545, by which a copy or an import finds the event again. A program that makes an event gives it one.
Change: made under a repeating event, for one occurrence. Field 1: which, by its start as the event's repeat gives it. Field 2: that occurrence is cancelled.
Change, fields 3 to 8: the title, start, end, zone, location and notes of that occurrence alone, where they differ from the event's.
```

## Frames

A calendar's frame says whose clock its times are on. A frame document, by
hash, would say a frame's host and how to convert its times, such as the
light-time between two places for a flight plan. None is defined yet.

## Copies

An event sent in a conversation is an attachment of media type
`text/calendar`, a copy. The receiver's calendar program imports it into a
calendar of their choosing, and its `UID` lets a later copy update it.
