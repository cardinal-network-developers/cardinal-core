# Looks

**Not normative. Draft 1; built in the reference service.** Named by its hash
when published, as every Basic is ([README.md](README.md)). Until then, its
kind is named `BLAKE3("cardinal basics looks, draft 1")`, which is
`ee299238b74ea280b94d53954f75a36ea2f00a3fd65f019aa6571f6f7c0b0122`.

A look says how a space of an [application](../spec/apps.md) appears: which of
its things stand where, how large, in what colours. It is data and never code.
It travels with the space, so that whoever joins sees it as it was made, with
nothing to install
([D372](../decisions.md#d372-cardinal-opens-an-applications-space-itself)).
With the application's [document](../spec/profiles.md#the-application-document)
it is all that a window needs, so a list somebody made last night in one
program opens in another that has never heard of it
([README.md](README.md#an-application-of-your-own)).

Here a **thing** is a node of a kind the application's document declares, and
the **window** is whatever program draws the space. Things have the empty name:
what one is called is in its fields.

## Where it lives

One node of this document's kind under the root, beside the
[document node](../spec/profiles.md#document-nodes), with the empty name:

| Field | Value |
|---|---|
| 1 | the look, in [its encoding](#its-encoding) (bytes) |
| 15 | author-owned = 1 ([profiles.md](../spec/profiles.md#shared-rules-normative)) |

It is made in the space's genesis, or later by the owner. Nothing depends on it: no program needs to
know of it, state and sync are the same without it, and a device that does not
know the kind keeps it as any other node. An application's document says
nothing of looks, so any application's space can have one.

**Whose counts.** The owner's, and nobody else's: a node of this kind is a
space's look only where it is author-owned and the space's owner made it. The
reader looks at that, whatever the writer's software did. Of the owner's, the one
made last counts, by its time, and of two made at one time the one with the
greater id. Where that one is malformed, there is none: an earlier one is not
taken in its place, and the window says that the space's look cannot be used.

- *It goes on in a successor.* A node keeps its maker there, so the same owner's
  look counts as before. A successor that somebody else makes, who is its owner
  from then on, has the look in its genesis once more, made by them: the space
  looks as it did, until they give it another.
- *The owner has left*, and nobody has taken the space on: their last look goes on.
- *The space names no owner*: that of whoever started it counts.

Everybody may still pick another for their own screens, which writes nothing.

**Where there is none**, a window draws the space all the same: by a look it
brings along for that application, by one the person picked on that device, or by
[a ready arrangement](#where-there-is-no-look) it chooses from the fields.

## Its encoding

One record in the [base encoding](../spec/encoding.md), at most 32 KiB, whose keys
are the numbers of these words:

| | |
|---|---|
| 1 to 4 | `mood`, `home`, `open`, `add` |
| 5 to 11 | `colour`, `second`, `paper`, `titles`, `words`, `corners`, `air` |
| 12 to 27 | `pad`, `gap`, `grow`, `fill`, `line`, `lift`, `wrap`, `most`, `align`, `spread`, `width`, `tall`, `dim`, `shape`, `wide`, `on` |
| 28 to 39 | `column`, `row`, `over`, `picture`, `text`, `say`, `pill`, `person`, `people`, `tick`, `space`, `progress` |
| 40 to 44 | `first`, `each`, `group`, `when`, `arrange` |
| 45 to 57 | `in`, `at`, `else`, `as`, `before`, `after`, `lines`, `ink`, `strike`, `italic`, `strong`, `unit`, `size` |
| 58 to 72 | `of`, `show`, `columns`, `numbers`, `skip`, `take`, `sort`, `done`, `then`, `only`, `not`, `filter`, `head`, `side`, `card` |
| 73 to 83 | `groupGap`, `title`, `small`, `about`, `facts`, `list`, `steps`, `lead`, `note`, `right`, `who` |
| 84 to 86 | `tap`, `does`, `fold` |
| 87 to 88 | `down`, `count` |

A setting's value is a text, an integer, a boolean, a list or such a record, as
the word asks. `open`, `only` and `not` hold something for each of some names of
the document's: a list of records `{1: the name, 2: what it has}`, each name once.
Kinds and fields are named by their names in the document, not by their numbers,
so that a look can be read beside it. Where two kinds, or two fields of one kind,
have one name, it is the first of them.

Numbers are only ever added at the end, and none gets another meaning. A window
that does not know a word refuses the look and draws the space without it, so a
look made with a newer word is for windows that have it.

**In this document** a look is written as the encoding's [text
rendering](../spec/encoding.md#text-rendering) has it, with the words in place of
their numbers, over several lines, and in the order that reads best:
`{text: "what", as: "title"}` is `{32: "what", 48: "title"}`. A 1 where a word
says yes or no is yes.

**What is malformed.** Anything else than what follows here: a word not in the
table, or where it may not stand; a value of another type, or none of those given
for the word; a kind or a field the space's document does not have, or of a type
the word cannot show; more than 500 boxes, or boxes more than 16 deep, or deeper
than the encoding allows. All of a look is checked before any of it is drawn, so
nothing is half shown, and it is checked twice, as it is on a narrow screen and as
it is on a [wide](#on-a-wide-screen) one. Each time, all of `home` and `open`
counts together, with what stands only on the other screen. A box that is `home`,
or of a kind in `open`, is 1 deep, and one in it 2. A ready
[arrangement](#the-ready-arrangements) counts as one box and all those it stands
for, the outermost of which is as deep as itself.

## The parts of a look

| Word | Value |
|---|---|
| `mood` | a record, [below](#the-mood). Absent, all of it is as said there |
| `home` | a box: the space's first screen. The one part that must be there |
| `open` | for some kinds by name, a box: the screen of one thing of that kind, opened by a tap on it |
| `add` | where the button for a new thing stands: `right` (if absent) or `left` at the foot, or `bar`, all across the foot of a narrow screen, and `right` on a wide one |

### The mood

| Word | Value |
|---|---|
| `colour` | `#` and six hex digits. Every other tint is worked out from it. Absent, `#3f6f5b` |
| `second` | another, for what is filled with it. Absent, `colour` |
| `paper` | what all of it stands on: `white` (if absent), `cream`, `mist` (a cool grey), `tint` (a breath of the colour), `deep` (the colour, dark), `night` (nearly black), or all of it in the `strong` colour or in the `second` |
| `titles` | the voice of the titles: `plain` (if absent), `book` (with serifs), `round`, `hand` (as if written by hand), `poster` (heavy) |
| `words` | the voice of everything else: `plain` (if absent), `book`, `round` |
| `corners` | `square`, `soft` (if absent), `round` |
| `air` | how much room there is between things: `snug`, `easy` (if absent), `wide` |

**Words can always be read.** Whatever colours a look names, a window sees to it
that words have a contrast of at least 4.5 to 1 with what they stand on, and the
edge of a tick one of 3 to 1. It darkens or lightens the words, or a filled colour
under white words.

On a device set to dark, a light paper is dark: `white`, `cream` and `mist` are
`night`, and `tint` is `deep`. A full colour stays as it was chosen.

## What a field holds

A look names a field of the thing at hand by its name, and `by`, which every thing
has: the member who made it. A field of the document's own that is called `by`
comes before that. A field that is a
[list](../spec/profiles.md#the-application-document) cannot be named in a look,
nor one of type bytes, node or record.

**It has something in it** when it is a text that is not empty, an integer other
than 0, a boolean that is 1, or anything else that is there, any day and any time
among them.

**As words**, a text is as it stands, an integer in digits, a day as such, such as
26 December 2026, a time the day it is in the place where the reader is, and with
[`unit`](#words) the hour as well, and a member the name the reader has for them.

**A picture** is a file. A JPEG or PNG is drawn everywhere, and no other kind is
sure to be. In place of a file that is none, such as a PDF, a `picture` or `over`
shows its `else`, and without one the file's
[name](../spec/profiles.md#the-application-document); tapped, it opens as it is.

**Set apart.** Of a field that holds [several
values](../spec/state.md#fields-are-multi-value-registers), because two people
changed it at once, a window makes one: texts are shown one after the other, with
` / ` between them; a boolean is set if any of them sets it; of a
[`lap`](#going-round) the highest counts; and of anything else, a text with choices
too, the last in the order of the log. The next change makes them one.

### Fields known by their names

A document needs none of these. One that has them says by it what a window may do,
in every look.

| A field, or a kind | says |
|---|---|
| the first field that is a text, and is no list and not `order` | what a thing is called |
| `order`, a text | the person may put these things in an order of their own, [below](#the-order-of-things) |
| `loop`, `lap`, `laps`, `over`, `done` | things of this kind can [go round](#going-round) |
| a boolean of the same name as one in the kind it goes in | they are [done together](#done-together) |
| `whole`, a boolean | a setting and no tick: ticked, it stays when the rest is unticked, and it is not done together with anything |
| a kind `look` | [holds a look](#three-applications-from-before) and is not shown |

What [importing](import.md#the-text-to-copy) knows by its name is there.

### The order of things

Things of one kind that are in the same thing, or in the space itself, have one
order, the same on every device. Each has a **place**: what is in its field
`order`, if that is 1 to 200 of the digits `0` to `9` and `a` to `f`; otherwise
the time it was made, in milliseconds since 1970, as twelve such digits. Places
are compared as texts are, digit by digit, a shorter one before a longer that
begins with it. Of two with one place, the one with the lower id comes first.

Moving a thing writes a place between its two neighbours into its `order`, and as
a rule nothing else. There is always one between two that differ, as long as none
that is written ends in `0`.

## Boxes

A box is a record with exactly one of the words in [the next
table](#the-kinds-of-box), which says what kind of box it is. Beside it stand the
words listed with that kind, and any of these:

| Word | Value | What it does |
|---|---|---|
| `pad` | 0 to 6, or a list of one, of two (above and below; the sides) or of four (above, right, below, left) | room inside its edge |
| `gap` | 0 to 6 | room between the boxes in it. Absent, 0, and in `each` 3 |
| `grow` | 1 to 12 | it takes what the row has left over, shared with the others by this number. In a column whose height is given, the same downwards |
| `width` | 1 to 12 | it has so many twelfths of the row, also when there is nothing in it |
| `most` | `narrow`, `reading`, `broad` | it is no wider than this, and then in the middle |
| `tall` | 1 | it is at least as high as the screen |
| `shape` | `wide` (3 to 2), `banner` (16 to 9; on a wide screen 3 to 1), `square`, `tall` (3 to 4), `circle` (a square, and a picture in it round), `fill` (none of its own: as high as the row it is in) | its width to its height. What needs more room is higher |
| `align` | `start`, `centre`, `end`, `stretch` (if absent), `words` | across: where boxes stand from side to side in a column, and from top to bottom in a row. In a column, all but `stretch` and `words` make them only as wide as they need, and words in one that is `centre` are centred. `words`, in a row: their first lines stand on one line |
| `spread` | `start` (if absent), `centre`, `end`, `apart` | along: what is done with room left over |
| `wrap` | 1 | in a row: what does not fit goes on in another line |
| `fill` | `card`, `tint`, `strong` (the colour), `second`, `ink` (dark), `person`, `none` | what it is filled with. `person` is the [colour of a member](#the-colour-of-a-member): in a group by members, that of the group; otherwise that of the thing's first field of type member, or where it holds none, of who made it |
| `corners` | 1 | it has the mood's corners |
| `line` | `below`, `above`, `around`, `left` | a hairline there; `left`, a thicker one in the colour |
| `lift` | 1 | a soft shadow |
| `dim` | a boolean field | where it is set, all in the box is faded, words only as far as they can still be read |
| `tap`, `does` | a boolean field; `back`, `here`, `past` | tapped anywhere, it [ticks](#a-box-that-ticks) |
| `on` | `wide`, `narrow` | the box is there only on such a screen |
| `wide` | a record | what is different [on a wide screen](#on-a-wide-screen) |

### The kinds of box

*Text*, *file* and so on are types of fields. Words in brackets are optional.

| Word | Value | With it | What it is |
|---|---|---|---|
| `column` | a list of boxes | | boxes under each other |
| `row` | a list of boxes | | boxes beside each other |
| `over` | a record: `picture`, a file field; [`shape`]; [`else`, a box] | `in`, a list of boxes; [`at`: `top`, `centre`, `bottom` (if absent)] | boxes on top of a picture, which is darkened just enough for their words. Without the picture, `else`, or where that is absent the boxes on the strong colour. A `shape` of the box itself comes before that of the picture |
| `picture` | a file field | [`else`, a box] | the picture, cut to its shape. Without one, `else`, or nothing |
| `text` | a text, integer, day, time or member field | [`as`], [`ink`], [`italic`], [`strong`], [`before`], [`after`], [`lines`], [`strike`], [`unit`] | what the field holds, [as words](#words). Where it holds nothing, nothing, `before` and `after` neither |
| `say` | a text | [`as`], [`ink`], [`italic`], [`strong`] | words of the look's own |
| `pill` | as `text` | [`before`], [`after`], [`unit`] | the same as a small rounded label |
| `person` | a member field | [`as`: `face`, `name`, `both` (if absent)]; [`size`: 1 to 5, 2 if absent] | a member |
| `people` | 1 | | the faces of everyone the space is shared with, but for those who left |
| `tick` | a boolean field | [`size`: 1 to 3, 2 if absent] | a tick, to tap |
| `space` | `name` | [`as`], [`ink`], [`italic`], [`strong`] | the space's name |
| `progress` | a boolean field of the kind `of` | `of`, a kind; [`as`: `bar` (if absent), `ring`, `words` ("2 of 10"), `left` ("8 left", and "All done")]; [`size`, a size of words, `small` if absent]; [`ink`]; [`strong`] | how many of the things of that kind here have it set. What goes round counts each time round, of `laps`. At the head of a group, those of the group |
| `count` | a kind | [`only`, `not`, as in [lists](#lists)]; [`before`], [`after`]; [`as`], [`ink`], [`italic`], [`strong`] | how many things of that kind are here, in digits, 0 too. At the head of a group, those of the group |
| `first` | a kind | `show`, a box | the first of the things of that kind here, in their order, drawn so |
| `each` | a kind | `show`, a box, and [more](#lists) | all the things of that kind here |
| `group` | 1 | [`as`], [`ink`], [`italic`], [`strong`] | the name of the group, and only at the head of one |
| `when` | a field, but of the types not named above; or a kind | [`show`, a box]; [`else`, a box] | `show` where the field has something in it, else `else`, or nothing. Of a kind, whether there is one here; in a thing, also in what is in it, three deep. A field comes before a kind of the same name. Of the settings any box may have, only `width`, `grow`, `on` and `wide` do anything on it |
| `fold` | a text, with more in it than white space | `show`, a box; [`as`, `heading` if absent]; [`ink`]; [`italic`]; [`strong`] | a line of the look's own that is tapped to open what is behind it. It is shut until then, and stays as the person left it, on that device |
| `arrange` | `gallery`, `checklist`, `people`, `page` | [its own](#the-ready-arrangements), and none of the settings above | a ready arrangement |

**Here** is where the box stands. On the first screen that is the space itself,
and a kind named there is one that goes in the root. In `each`, `first` and `open`
it is the thing at hand: its fields can be named, and the kinds that go in it. The
first screen has no thing, so a field stands only inside `each` or `first`. At the
`head` of a group there is the group: `group` stands for the field it is by,
wherever a field of that type may, and no other field can be named; the only kind
is that of the group; and there is no `each` or `first`.

A box that has nothing to show is not there, and leaves no gap. One of words that
has a `width` keeps its place. A column or a row is there also when it is empty.

### Words

| Word | Value |
|---|---|
| `as` | their size. In the voice of the titles, from the largest: `huge`, `display`, `title`, `heading`. In the voice of the words: `large`, `body` (if absent), `small`, `tiny` |
| `ink` | `soft`, a little fainter; `colour`, in the look's colour. Absent, plain |
| `italic`, `strong` | 1. Titles are strong already |
| `before`, `after` | texts put around it |
| `lines` | 1 to 20: no more lines than these |
| `strike` | a boolean field that crosses it out |
| `unit` | `minutes`: of an integer, 150 is said as "2 h 30 min". `clock`: of a time, its hour alone, as the reader's device writes hours, "10:00". `both`: of a time, the day and the hour |

A long word in a title makes the title smaller, and is not broken.

### On a wide screen

A screen is wide from 760 units, a unit being what Android calls a dp and the web
a px; with larger words, from as much more. There the words in `wide` take the
place of the same words of the box, and the others stay. Where one of them is
`row`, `column` or `over`, it takes the place of whichever of these the box is.
`wide` and `on` do not stand in `wide`. What the box is by both together is
checked as any box is.

### How large

So that a look comes out alike, this is what the reference implementation draws,
in units, on a narrow and a wide screen. Another window may differ a little.

| | |
|---|---|
| the steps 0 to 6 of `pad` and `gap` | 0, 4, 8, 13, 20, 32, 52; four fifths of it where the air is `snug`, five quarters where `wide` |
| words, `huge` to `heading` | 58 and 92, 36 and 50, 22 and 25, 16.5 and 18 |
| words, `large` to `tiny` | 19 and 21, 16 and 16.5, 13.5 and 14, 12 and 12.5 |
| `most` | 460, 680, 1080 |
| corners, `soft` and `round` | 12, 22 |
| a face, sizes 1 to 5; a tick, 1 to 3 | 22, 30, 42, 64, 104; 20, 25, 32 |
| `cream`, `mist`, `night` | `#fdf5e8`, `#f0f4f8`, `#17181a` |

### The colour of a member

It is the same in every window and every space, and stays whoever joins or leaves.
It is told from the name they give themselves, not from what the reader calls
them: take the name without white space at its ends, in lower case, in UTF-8; run
32-bit FNV-1a over it, which begins with 2166136261 and for each byte takes the
exclusive or with it, then multiplies by 16777619, keeping 32 bits; and shift the
result right by 16 bits. The remainder by 12 is the place, from 0, in this list:

`#b04f39`, `#2f6f73`, `#87579b`, `#94640c`, `#4569a0`, `#527232`, `#772134`,
`#723e14`, `#214d2c`, `#00474d`, `#26397c`, `#662162`

One whose name is not known is `#6b6b6b`. Two may have the same.

## Lists

`each` may have these, all optional. They are worked through in the order of this
table:

| Word | Value | What it does |
|---|---|---|
| `only`, `not` | one field of the kind and what it is: a text, an integer, for a boolean 0 or 1, or for a day or a time `past`, `today` or `ahead` | those things alone where it is that; all but those. The text "" is a field with nothing in it. An integer 0 is nothing too, and matches none. `past` is before [today](#today), `ahead` after it |
| `sort` | a text, integer, day, time, boolean or member field | by it, the lowest first, texts and names without regard to capitals, a text with choices as those stand; after them those with nothing in it, but a boolean not set is the lowest. Those that are alike stay in their order, and so do all where it is absent |
| `down` | 1 | the other way round: the highest first, and without `sort` the last in their order, which as a rule is the newest. Those with nothing in the field stay last |
| `skip` | 0 to 1000 | leaves out the first so many, as they now stand |
| `filter` | a list of one to four fields, none twice: a text, integer, boolean or member field by its name, or `{text: NAME, unit: "minutes"}` for an integer | the person may [narrow the list](#narrowing-a-list) by them. After `skip`, so that what is left out is always the same few, which the look as a rule shows above, and never the first of what the person asked for |
| `done` | a boolean field | which of them are finished |
| `then` | only with `done`: `stay`, `last` (if absent), `fold`, `away` | what becomes of finished ones: they stay where they are; go to the end; are put behind one line, "3 done", that opens when tapped, each group's under it; the same, for the whole list at its foot |
| `take` | 1 to 1000 | no more than so many |
| `group` | a text, integer, day, time or member field | groups, by what is in it, a time by the day it is for the reader. They stand in the order in which the first thing of each was made, whether it is shown or not; those of a text with choices as those stand; and those of a day or a time by the day, the earliest first, or with `down` the latest. What has nothing in the field is last, with no head |
| `columns` | 1 to 6 | at most so many beside each other: as many of them as fit at a width that can be read, and the rest go below. Nothing runs off the right edge |
| `numbers` | 1 | each has its number before it, from 1 |

And only with `group`:

| Word | Value | What it does |
|---|---|---|
| `head` | a box | what stands over each group |
| `side` | 1 | the groups stand beside each other, as many as fit in 230 units each, four at most |
| `groupGap` | 0 to 6, 5 if absent | room between them |
| `card` | a record of `pad`, `fill`, `corners`, `line`, `lift` | what is around each |

While the space has none of the things in it, the first list on the first screen
says how to begin.

**A text that is none of the choices.** Older software, or another program, may have
written one. It stands after all the choices and before what has nothing in the
field, among its like as a text without choices would. So nothing is left out of a
list because nobody offers the word for it.

### Today

The day it is where the reader is, by their device's clock. A time is compared by
the day it is there. A window that is open past midnight draws anew. Two readers may
see two different lists for some hours, as they would of any calendar.

### Narrowing a list

The look names the fields and nothing more. It cannot say which choices there are,
set one, or know that one is set. The window tells the choices from what is in the
list:

| Field | Choices |
|---|---|
| text | what is in it, where something in it repeats; twelve at most. With choices, those that are in it |
| a member, or `by` | their faces and names |
| integer | "up to" some number: at most five steps that tell some from others |
| boolean | one, by the field's name: those where it is set |

They stand above the list: of one field, its choices; of more, a word for each,
which opens its choices. Two fields narrow together, and the second offers only
what the first leaves. A field that would tell nothing apart is not offered, nor
is any while there are fewer than six things. What is narrowed is this person's,
on this device, until they close the space, so that nobody wonders next week where
the rest is.

## The ready arrangements

Each stands for boxes, and is told the names of fields. Below, a word in capitals
is what the word of that name was given; an optional one that was not given is
left out with the box or setting it stands in.

A list of fields (`small`, `facts`, `filter`), which is as one not given where it is empty, holds names, or records of words any
`text` may have, `{text: "minutes", unit: "minutes"}`. A name `N` in `small` is
`{text: N, as: "small", ink: "soft"}`, and in `facts`
`{text: N, as: "small", strong: 1}`; a record's own words come before these, and
what comes of it is checked as any box is.

**`gallery`**, with `of`, a kind, and its `picture` and `title`; and [`small`],
[`filter`]:

```
{column: [
   {row: [{space: "name", as: "display", grow: 1}, {people: 1}], align: "centre", gap: 3},
   {each: OF, filter: FILTER, columns: 2, gap: 4, wide: {columns: 4, gap: 5},
    show: {column: [
      {when: PICTURE, show: {picture: PICTURE, shape: "square", corners: 1},
       else: {column: [{text: TITLE, as: "title", lines: 4}],
              fill: "tint", shape: "square", corners: 1, pad: 4, spread: "end"}},
      {column: [
         {when: PICTURE, show: {text: TITLE, as: "heading", lines: 2}},
         {row: SMALL, gap: 2, wrap: 1}], gap: 1}], gap: 2}}],
 gap: 5, pad: 4, wide: {pad: 6, gap: 6}}
```

`SMALL` not given is an empty list.

**`checklist`**, with `of`, a kind, and its `tick` and `title`; and [`group`],
[`note`], [`right`], [`filter`]:

```
{column: [
   {column: [
      {row: [{space: "name", as: "display", grow: 1}, {people: 1}], align: "centre"},
      {progress: TICK, of: OF, as: "bar"}], gap: 3},
   {each: OF, filter: FILTER, done: TICK, then: "away", gap: 0,
    group: GROUP, groupGap: 5, wide: {side: 1, groupGap: 5},
    head: {group: 1, as: "small", strong: 1, ink: "colour"},
    show: {row: [
      {tick: TICK, size: 2},
      {column: [
         {text: TITLE, as: "body", strike: TICK},
         {text: NOTE, as: "small", ink: "soft"}], gap: 0, grow: 1},
      {text: RIGHT, as: "small", ink: "soft"}],
     gap: 3, pad: [2, 0], align: "centre", dim: TICK, line: "below"}}],
 gap: 5, pad: 4, wide: {pad: 6, gap: 6}}
```

Without `group`, its `groupGap`, `wide` and `head` are left out too.

**`people`**, with `of`, a kind, and its `who`, `tick` and `title`; and [`note`],
[`pill`], [`filter`]:

```
{column: [
   {row: [{space: "name", as: "display", grow: 1}], align: "centre"},
   {each: OF, filter: FILTER, group: WHO, done: TICK, gap: 0, groupGap: 4,
    wide: {side: 1, groupGap: 4},
    card: {fill: "card", corners: 1, pad: 4},
    head: {row: [
      {person: "group", as: "face", size: 3},
      {person: "group", as: "name", grow: 1}], gap: 3, align: "centre", pad: [0, 0, 2, 0]},
    show: {row: [
      {tick: TICK, size: 2},
      {column: [
         {text: TITLE, as: "body", strike: TICK},
         {text: NOTE, as: "small", ink: "soft"}], gap: 0, grow: 1},
      {pill: PILL}],
     gap: 3, pad: [2, 0], align: "centre", dim: TICK}}],
 gap: 5, pad: 4, wide: {pad: 6, gap: 6}}
```

**`page`**, for one thing opened, with its `picture` and `title`; and [`about`],
[`facts`], [`list`], [`steps`]. `list` is a record of `say`, a text, `of`, a kind
in it, `text`, a field of that kind, and [`lead`], another; `steps` one of `say`,
`of` and `text`. Three parts of it are:

```
WORDS = {column: [
   {text: TITLE, as: "display"},
   {text: ABOUT, as: "body", ink: "soft"},
   {row: FACTS, gap: 4, wrap: 1}], gap: 3}

LIST = {when: OF, show: {column: [
   {say: SAY, as: "title"},
   {each: OF, gap: 0, show: {row: [
      {text: LEAD, as: "body", strong: 1, width: 4},
      {text: TEXT, as: "body", grow: 1}], gap: 3, pad: [2, 0], line: "below"}}], gap: 3}}

STEPS = {when: OF, show: {column: [
   {say: SAY, as: "title"},
   {each: OF, numbers: 1, gap: 4, show: {text: TEXT, as: "body"}}], gap: 3}}
```

and it is:

```
{column: [
   {picture: PICTURE, shape: "wide", on: "narrow"},
   {column: [WORDS, LIST, STEPS], gap: 6, pad: 4, on: "narrow"},
   {row: [
      {column: [{picture: PICTURE, shape: "square", corners: 1}, LIST], gap: 5, width: 5},
      {column: [WORDS, STEPS], gap: 6, grow: 1, pad: [4, 0, 0, 0]}],
    gap: 6, pad: 6, on: "wide", most: "broad"}]}
```

## Where there is no look

A window then arranges the space from its document alone. How is its own choice,
since it is written nowhere. The reference implementation does it so:

- The first screen has the space's name, who is in it, and a list for each kind
  that goes in the root, up to four, each under its name where there are several.
- A kind with a file is a gallery. One with a boolean is a checklist, whose
  finished things are put away. Any other stands on cards.
- Beside what a thing is called stand its next text and its first number, day or
  time, each with the field's name, a time with its hour, and the face of its first
  member. A kind with no text to be called by goes by its own name.
- The first four of its other text, member and boolean fields are its `filter`.
- A kind opens as a page where things go in it, or where it has more to it than
  its line says: the picture, all its fields with their names, and what is in it.
- The colour is told from the application's name.

## What the person can do

It is the window's, the same in every look, and no look says or changes it. A tap
on a thing in a list opens its screen where the look has one for its kind, and
otherwise shows all of it, to be read or changed. They can tick, add, change,
delete, undo, look for a word, show one group alone, and where the kind has an
`order` and the list neither `sort` nor `down`, move things about. While they look
for a word, `skip`, `take` and `filter` leave nothing out, and nothing is put away.

### Sorted for oneself

How the lists of a space stand is this person's to choose, for themselves alone and
on all their devices, also where they may only read
([D385](../decisions.md#d385-a-list-sorted-for-oneself-and-an-order-of-ones-own)). It is kept
in their [journal](../spec/profiles.md#journal-settings), never in the space, and
nobody else hears of it.

| Choice | How a list stands |
|---|---|
| list order | as the look says, and moving a thing moves it for everyone |
| A to Z | in one run by what a thing is called, without its groups, and with what is finished in its place among the rest. Nothing can be moved |
| my order | as this person put the things, and the groups. Moving one writes nothing in the space |

**Which lists.** Those on the first screen, of things that stand in the space
itself. What is in a thing, such as the steps of a recipe, belongs to it: that has one
order, everyone's, on the screen of the thing as before; on the first screen it
cannot be moved while another choice than the list order is made. A list with `skip`
or `take` stays as it is, since its order says which things are in it. A to Z is for
kinds whose things are [called something](#fields-known-by-their-names). A list with
`sort` or `down` has no order of one's own, and one that has needs no field `order`.
A window offers a choice where some list on the first screen can follow it.

**By name.** Capitals, accents and other marks on letters do not count, and digits
that stand together count as the number they write: "Éclair" stands before "eggs", and
"2 candles" before "10 candles". Quotes and other signs do not count either; a name
of nothing but signs comes after the others. Those alike stay in the list order. What
is called nothing is last.

**One's own order** begins as the list order is. From the first time something is
moved, it names every thing of that kind that stands in the space, and every group.

- *A thing it does not name*, since it was added later, comes after the nearest one
  before it in the list order that is in its group; first where there is none; and
  last where none that is named comes after it in the list order.
- *A group it does not name* comes after those it does. That of the things with
  nothing in the field is last, as always.
- *Groups by a day or a time* stand by the day, and are not moved.
- What it names and is not there is passed over. A group is kept in it all the same,
  so that an aisle is where it was when something is bought there again.
- A group is named by what is in the field: a text as it is, an integer in decimal
  digits, a boolean as `yes` or `no`, and a member by the first 16 bytes of
  their identity id in lower-case hex. Groups by who made a thing are those of a field 0.
- One too long for a setting is cut off at its end.

A window writes once for a rearranging, not for each thing passed on the way, since the
journal only grows. The person can begin again from the list order.

**What it asks.** For a thing that is added or changed, the window asks for each
field in its own way: a day on a calendar; a time on a calendar and a clock, a new
one beginning at now; a text with choices by those; a boolean that the look does not
show as a tick, by a switch; a file. Every kind can be added, also one
with no text to be called by, which goes by the name of its kind.

A file goes in with its [name and media
type](../spec/profiles.md#the-application-document). A picture goes in without: what
a camera calls it tells nobody anything, and often says when it was taken.

**What it opens.** On the screen of one thing, web and mail addresses and telephone
numbers can be tapped, and go to the device's own program for them. A file does too.

What is written is as anybody else would write it: what the person leaves empty is
left out, or [cleared](../spec/state.md#operations); a tick is 1, and one taken
back 0. Adding something by exactly the name of a finished thing beside it unticks
that one instead, so that what is bought each week is one thing and not fifty.

**Starting again.** The person can have a thing and all in it unticked, to do it once
more from the beginning, or make one more of the same with nothing ticked. That
unticks what goes round, and those booleans that the look shows as ticks: in a
`tick`, a `tap`, a `done` or a `progress`. The look is the one this person has in
front of them, and without one the ready arrangement, which has a kind's first
boolean for its tick. Any other boolean is a setting, and stays. Another member may
wear another look; what is written is plain values, so nobody's device sees it
otherwise.

**What a look cannot do.** It works nothing out but how many there are, changes
nothing, names nothing outside its space, and cannot ask who is looking, nor of the
time more than whether a day is past, today or ahead. There are no sums, no
comparing of two fields, no words put together by a rule, and nothing that happens
by itself. A look is a finite tree, walked once over the things in the space, so
how long it takes to draw is known beforehand. Whatever has to work something out
is a program. Where the line runs, and why, is in [light.md](light.md).

## Ticking

These hold for every tick, in every look, and in a program that has no look at
all: each is about what is written, and two devices that followed different rules
would undo each other's work. **One tap writes one thing**, wherever that is
possible, because two devices that cannot reach each other may both be tapped, and
what they wrote is put together later.

### Done together

Where a kind, and the kind it goes in, both have a boolean of one name, `whole`
aside, the things in one of them are its **parts**, such as the sections of a row.

- A thing is done when its field is set, or when it has parts and all of them are
  done.
- A part is done when its own field is set, or when what it is in is done.
- Ticking either sets that one field, and nothing else.
- Unticking a whole clears its field. If all its parts are set, the last of them,
  in their order, is unticked too.
- Unticking a part of a whole whose field is set clears that field, sets those of
  the other parts, and clears the part's own.

### Going round

Some work has no number: these four rows, over and over, until it is 59 inches
long. So its rows are there once, and each says only how often it was done.

Things of one kind go round where the kind has all five of these fields, none a
list:

| Field | Type | What it says |
|---|---|---|
| `loop` | integer | those in the same thing with the same number here go round together. One where it is absent does not go round |
| `lap` | integer | how often this one was done. Absent, 0 |
| `laps` | integer | about how many times there will be, where somebody has an estimate |
| `over` | boolean | on any of them: it is enough, and they go round no more |
| `done` | boolean | is not written. A look is given it as if it were, as worked out below |

A text `until`, where there is one, says what is to be reached. Only a person can
say that it is.

**What is worked out**, alike on every device:

- A thing **was done** as often as its `lap` says. Where it has parts with a `lap`
  of their own beside `done`, it was done as often as the least of them says, if
  that is more.
- The **time round** is the highest of these counts, or one more where all are the
  same. Where it is over, it is the highest, and at least 1.
- A thing is done, this time round, when its count has reached the time round, or
  it is over. The first that is not is where the person is.
- A part is done when its own `lap` has reached the time round, or its whole's
  `lap` has.
- A look that names `lap` is given the time round, and one that names `laps` of
  what is over the same number. A number below 0 counts as 0, and one above
  1,000,000 as that.

**What is written.** Ticking a thing or a part writes the time round into its
`lap`, and nothing else. So a round that is ended on two devices at once ends
once, and three rows ticked on one and one on the other, from the same place, are
three. Nothing is written when a new round begins.

Unticking writes one less than the time round, into the `lap` of what was unticked
if it had reached that. For a whole whose parts have all reached it, the last part
is unticked the same way. For a part of a whole whose own `lap` had reached it,
the whole is set one lower and its other parts to the time round. Unticking what
is over clears `over` too.

For example, three rows with the same `loop`:

| `lap` of each | Time round | Done | A tap on the next one writes |
|---|---|---|---|
| none, none, none | 1 | none | 1 on the first |
| 1, 1, none | 1 | the first two | 1 on the third |
| 1, 1, 1 | 2 | none | 2 on the first |
| 2, 1, 1 | 2 | the first | 2 on the second |

### A box that ticks

`tap` makes all of a box the tick, for whoever has their hands full. Without
`does` it ticks that one thing, or takes the tick back. With `does`, which stands
only beside `tap`, it goes on from there, among the things of the kind that are in
the same thing, in their order. Both stand only where there is a thing at hand.

| `does` | |
|---|---|
| `back` | the nearest one done before this one is unticked; where that is one of what went round and is over, `over` alone is cleared. Where this is the first of what goes round, that is the last of them, in the time round before |
| `here` | the person is at this one: all before it is done, and it and all after it is not. Of what goes round, those before it are done in this time round and it and those after it one time less; the window may ask which time it is. What goes round before it is over |
| `past` | it is enough: `over` is set on the first of those that go round with this one, unless it is on one of them already |

At a part, `back` before the first one goes to the whole before; and `here` is at
its whole first, and then at the part.

## An example

An application for packing a suitcase, which nobody had before now. Its document:

```
{0: 14, 1: "Packing", 2: "What to pack, ticked off as it goes in.",
 4: {1: 1, 2: 1},
 5: [{1: 1, 2: "thing", 3: [0], 5: [
   {1: 1, 2: "what", 3: 1},
   {1: 2, 2: "bag", 3: 1},
   {1: 3, 2: "packed", 3: 3},
   {1: 4, 2: "order", 3: 1}]}],
 6: the words below}
```

The words of field 6 are:

```
A thing is one thing to pack. What: its name. Bag: which bag it goes in, in the person's own words; things are shown by it. Packed: it is in the bag.
Order: where it stands among the others, as text of the digits 0 to 9 and a to f. Without one, it stands where it was made.
```

The document's encoding is 400 bytes:

```
350070013b5061636b696e6702bb025768617420746f207061636b2c20746963
6b6564206f666620617320697420676f657320696e2e041501080208050c2501
08022b7468696e67030c0005241d010802237768617403081d0110021b626167
03081d011802337061636b656403181d0120022b6f7264657203080693114120
7468696e67206973206f6e65207468696e6720746f207061636b2e2057686174
3a20697473206e616d652e204261673a2077686963682062616720697420676f
657320696e2c20696e2074686520706572736f6e2773206f776e20776f726473
3b207468696e6773206172652073686f776e2062792069742e205061636b6564
3a20697420697320696e20746865206261672e0a4f726465723a207768657265
206974207374616e647320616d6f6e6720746865206f74686572732c20617320
74657874206f662074686520646967697473203020746f203920616e64206120
746f20662e20576974686f7574206f6e652c206974207374616e647320776865
726520697420776173206d6164652e0a
```

So the application's name is
`c6d0a633fe0db9d724b8fd2af0444133f3f4d5726e3b0bb508678f3c2b26e7a6`. A look for it:

```
{mood: {colour: "#0f7285", paper: "mist"},
 home: {column: [
   {space: "name", as: "display"},
   {progress: "packed", of: "thing", as: "left"},
   {each: "thing", done: "packed", then: "fold", gap: 0,
    group: "bag", head: {group: 1, as: "heading"},
    show: {row: [
      {tick: "packed"},
      {text: "what", grow: 1}],
     gap: 3, pad: [2, 0], align: "centre", line: "below", dim: "packed"}}],
  gap: 4, pad: 4}}
```

It shows the space's name, how many things are left, and a list in groups by bag,
a tick before each thing, with what is packed behind a line under its bag. Its
encoding is 157 bytes:

```
150115053b2330663732383507236d697374021d0c200d201c1c1526236e616d
65303b646973706c61791d27337061636b656430236c6566743a2b7468696e67
3d0d00292b7468696e672a1b6261673b350c1410000d18102b62656c6f771433
63656e74726518337061636b65641d140d25337061636b6564150e0820237768
617441337061636b65644223666f6c6446152a08303b68656164696e67
```

The space's genesis makes both nodes beside its `start`, which names the
application. Two of its things are then nodes of kind 1 under the root, with the
fields `{1: "Socks", 2: "Red bag"}` and
`{1: "Passport", 2: "Hand luggage", 3: 1}`, of which the second is packed.

## Three applications from before

*Shopping list*, *Chores* and *Recipes*, of the authors' own, were made before
this, and their documents declare a kind of their own named `look`, with one text
field `look`, in which it is written out in its words. A document that changed
would be another application, so they keep it: in a space of theirs the look is
there, and a node of this document's kind beside it is not used. The reference
service reads it there, and gives it out in the encoding above, so that a window
finds no difference. A document of another application with such a kind is read
the same way, and no new one should have it. How it is written there is described
with those applications. Software that does not read it draws their spaces as
those that have none, and nothing but the look is lost.

Those nodes are anybody's to change, so whose counts is seen by who wrote: it
counts where the owner made the node, and its text is as the owner last set it. A
successor does not carry who set a value. So whoever makes one takes out of their
own look nodes, in its genesis, a text that another member wrote, and an earlier
one of theirs counts. The program for lists of that time takes the newest whoever
made it, and may show another look than Cardinal does.

## Why it is shaped this way

- **Beside the document, not in it.** A document with a look in it could not be
  shown another way without becoming another application, and a program made for
  it would have to know of looks.
- **One look, whoever draws it.** The numbers and the limits are the same
  everywhere, so a look is refused by every window or by none.
- **Nobody's name on it.** Who made a node is known, but a look may have been
  drawn by anyone, and is shown as nobody's.
