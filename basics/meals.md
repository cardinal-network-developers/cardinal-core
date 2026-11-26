# Meals

**Not normative. Draft 1; not built.** An
[application](../spec/profiles.md#applications-normative) for what a
household eats and the notes of each day, as the kitchen wall shows them.
A draft has no name yet: every change to it is another application.

## The document

| Key | Value |
|---|---|
| 0 | 14 |
| 1 | `Meals` |
| 2 | `What we eat, day by day` |
| 4 | `{1: 1, 2: 1}`: shared; those added are writers unless the owner says otherwise |
| 5 | the kinds below |
| 6 | the words below |
| 8 | `en` |

| Kind | Name | Goes under | Fields |
|---|---|---|---|
| 1 | day | root | 1 date: text; 2 notes: text |
| 2 | meal | day | 1 slot: text; 2 dish: text |

None is author-owned.

## The words

Field 6 holds this text, every line ending in a line feed:

```
A meals space holds a day node for each day something is planned, and the meals of that day under it.
Day, field 1: the date, as an RFC 5545 DATE, such as 20261121, on Earth's civil calendar. Field 2: notes for the day, as plain text.
Meal, field 1: which meal: breakfast, lunch, dinner, or another word. Field 2: the dish, as plain text, such as tacos.
```
