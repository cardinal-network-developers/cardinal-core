# Importing pages with an AI's help

**Not normative. Draft 1; built in the reference implementation: in its
command line, and in its windows for Android and Linux.** Nothing here goes over the
wire or into a space under a name of its own, so it needs none.

Somebody has a pattern as a PDF, or a recipe on a card in a grandmother's
hand. An AI can read it. This is how what it reads gets into a space of an
[application](../spec/apps.md), without Cardinal knowing any AI
([D373](../decisions.md#d373-patterns-ticked-off-row-by-row-and-pages-brought-in-with-an-ais-help)).

## Three steps

1. **Cardinal gives a text to copy.** It says what the application holds and
   in what form to write it down.
2. **The person gives that text and their pages to any AI**, in its own app,
   and copies the answer.
3. **Cardinal reads the answer**, says what it found, and shows it as it will
   look. Nothing is kept before the person says so.

Cardinal contacts no AI, and holds no key to one. What a person hands to an AI
goes to whoever makes it, and the window says that in one line where the text is
copied.

## The text to copy

It is made from the application's [document](../spec/profiles.md#applications-normative)
alone, so it works for an application nobody has thought of yet. It holds the
document's name, its sentence and its words, the form below, and the kinds and
fields that can be asked for. Lines of the document's words about things nobody
is asked for are left out.

**It holds nothing of the person's**: no name, nothing from the space, no
identifier. The one thing added is what they type for the purpose, such as the
size they make.

Of a text that has choices the text to copy gives them all, and the answer is one of
them; of a day or a time it asks for the day.

A tick is the person's to make, and a member is nobody an AI could know, so
neither is asked for. Nor are the fields below that Cardinal writes itself, nor
`mine`, which is for the person's own note.

A document says what an import may do with it by the names of its fields. No
document needs any of them.

| A field, or a kind | says |
|---|---|
| `repeat`, a text | things of this kind can be repeated. Cardinal writes which time it is: "Repeat 2 of 3, rows 5 to 10" |
| `until`, a text, with `loop`, an integer | they can [go round](looks.md#going-round) until something is reached. `lap` and `laps`, integers, say how often a thing was done, and about how many times there will be; `over`, a boolean, that it is enough |
| `name`, a text, in such a kind | may name several at once: "Rows 8 to 14" |
| `part`, a text, in such a kind | is given once for all that follow |
| `page`, a file | the page a thing stands on |
| a kind `page` with a file in it | the pages are kept there |
| a kind `section`, under one that can be repeated | stitch patterns side by side, one section for each |

## The form

Lines of plain text. There is nothing in it to quote or to close, so an inch
mark breaks nothing, a person can read it, and one that stops in the middle can
go on where it stopped. JSON has none of these.

```
[cardinal: Patterns]
[page: 1]
[pattern]
name: Harbour Scarf
[part: Scarf]
[row]
words: Cast on 42 sts.
[repeat 3 times]
[row]
name: Row 1
words: *K2, p2; rep from * to last 2 sts, k2.
[row]
name: Rows 2 to 4
words: Purl.
[end repeat]
[unsure: Row 3, the last number is blurred]
[end]
```

| A line | says |
|---|---|
| `[cardinal: NAME]`, `[end]` | the first and the last. Without the last, the answer was cut off |
| `[KIND]` | a new thing, under the last one it can go under. Its fields follow, one to a line: name, colon, value |
| `[page: 2]` | what follows stands on page 2 |
| `[part: Border]` | what follows is of this part |
| `[repeat 3 times]`, `[end repeat]` | what is between is done so often in all. One may stand in another |
| `[repeat until it measures 30 cm]` | it goes round until then |
| `[unsure: …]` | the AI could not read this, and says so. It is shown to the person |
| `[stitch pattern: NAME]`, `[across]` | [side by side](#side-by-side) |

A picture is given by the number of its page. An AI that can hand over files may
give a zip instead: the same lines as `answer.txt`, and pictures it cut out, by
their names.

## The AI copies, Cardinal counts

An AI reads a blurred page better than any program. It counts badly. So it gives
each repeat once, with how often, and Cardinal writes it out: rows 5 to 10 three
times are 18 rows, and each says which time it is. A repeat inside one row, such
as `*k2, p2* to the end`, stays in its words.

What is made twice, such as two mittens alike, is a repeat with its `[part: …]`
line inside, and becomes two parts: "Left mitten, 1 of 2".

### Side by side

A blanket may have eleven sections across each row, of four stitch patterns that
begin again after 2, 4, 8 and 12 rows. Its page gives each stitch pattern once,
and the order they stand in, and leaves it to the knitter to know that Row 13 is
Row 5 of one and Row 1 of the next. The AI is asked to copy just that:

```
[stitch pattern: Rope Ladder]
repeats: 4 rows
[row]
name: Rows 2 and 4
words: K1, p7, k1.
…
[end stitch pattern]
[across]
use: Ribbed Edge, 5 stitches
use: Fern, 27 stitches, first number, called Side Fern
use: Rope Ladder, 9 stitches
until: it measures about 120 cm
ending: Row 12 of Leaf Panel
[end across]
```

Cardinal joins them, up to the row after which all begin again together. Each
section of a row says which of its own rows it is on. On the way back, on even
rows, the last section comes first, unless it is `worked: in the round`.

What a page only points at is worked out here too: "Row 2 and all WS rows", "Rep
Row 3", and "5 (7) times" for a stitch pattern that stands in two widths.

## What is checked

The answer is a stranger's text. It is read with care, whatever it holds.

- What a chat window puts around it does no harm: the whole conversation, with the
  question in it, talk before and after, a code block, marks for bold, curly quotes, a line broken in two. Brackets with a
  backslash before them are taken as brackets.
- It is at most 1 MiB, and makes at most 5,000 things and 8 MiB of text, with
  its repeats written out. That is counted before any is. A repeat is at most
  1,000 times, eight stand in each other at most, a field has at most 4,000
  characters, and there are at most 60 pages.
- It makes only what the application's document has, where it may go, and
  nothing that is ticked. It can name no member, no other space, and no file but
  the pages and pictures that came with it.
- One that cannot be taken in is refused, with why, and with words to give the AI.
- A line that cannot be taken in is left out, and shown.

**What does not add up is shown, and keeps nobody out.** A number that is missing
between two rows. A repeat after which the next row has the wrong number, with how
often would fit. Sections that come to more stitches than were cast on. A row of a
stitch pattern that is not there. A row that uses or leaves another number of
stitches than its section has, which is said only where every word in it is
known. The window has words to copy, so that the AI looks at the page again.

**Cut off.** Where there is no `[end]`, the window has words to copy that ask for
the rest, with the last line it has. The parts are joined there, also where the
rest begins some lines before, or all over again.

## In a window

- The text goes out by *Copy*, or together with the pages by the device's own way to
  share, to whichever program the person picks.
- The answer comes back by *Paste*, as a file, or shared from the other program.
- One import is under way at a time. What was brought so far is kept on the device,
  in files, until it is put in or given up. A phone may stop Cardinal while the
  person is in the AI's app, and nothing is lost.
- Before it is kept, what was found is said in numbers, what does not add up is
  listed, and it can be looked at as it will be.

## A folder at once

Somebody has forty patterns, not one. An agent, an AI that can read and write
files by itself, is pointed at the folder they are in, and what it made is
brought in together
([D380](../decisions.md#d380-a-folder-of-patterns-or-recipes-brought-in-at-once-with-an-agents-help)).
The agent may be a strong one in the cloud, or a smaller one on the person's own
computer. The smaller one decides the shape.

1. **Cardinal gets the folder ready.** Beside the PDFs and photos, which stay as
   they are, it makes one folder of its own, with a place for each PDF and each set
   of photos: the text of every page that has text, every page as a picture at a
   size a model can take, and one plain text file that tells the agent what to do.
2. **The agent does one small step after another.** A command says what the next
   one is, and checks the last.
3. **Cardinal joins the steps** to one answer for each pattern, in
   [the form](#the-form) of a single import, and the window brings them in.

Everything goes over files. The agent needs a shell, files, and to run
one command. That command needs no running service and no network, and sends nothing.

### The steps

What a program can do, the model is not asked to do. Each step fits a short
memory: it says all that is needed for it, with the text of its pages, and nothing
has to be remembered from the step before.

| A step | what the agent writes |
|---|---|
| Type it up | only for a page that is a picture without text: what stands on it, line by line |
| What is there | which patterns or recipes stand on these pages, and on which each does. A page that belongs to none is named, with why |
| What it is | the things about it that are said once: its name, what it needs, what its abbreviations mean, and which parts it has, in order |
| One part | the rows of one part, one to a line, as the pattern says them |
| Look again | what did not add up once all was joined |

An application with nothing to repeat, such as *Recipes*, has no parts: the
second step holds all of it.

The rows of a part are written as patterns write them, and a program makes the
form of it:

```
[page: 2]
Change to double-pointed needles.
[repeat 3 times]
Rnd 1: *K2, p2; rep from * to end. (80 sts)
Rnds 2 to 4: Knit.
[end repeat]
[unsure: Rnd 4, the last number is blurred]
[end]
```

What stands before the first colon is the name, where it is short. A number of
stitches in brackets at the end is the count. A line without either is a step.

### Pages that are only pictures

A photo or a scan has no text, and then nothing can be held against anything: a 6
read as an 8 makes a fine row. So such a page becomes a page with text first, once,
and every later step works from that.

1. **It is typed up**, line by line as it stands, with nothing left out and nothing
   put in order. What cannot be read is written as `[?]`.
2. **A clearer picture of it is made**, by a program: the light on the page is evened
   and its lines are laid straight. A shadow or a page held askew is what a reader of
   print fails on. The page itself stays as it is, and is the one the person sees.
3. **It is read a second time by another reader**, from the clearer picture. Best is
   an ordinary program that reads print, where the computer has one: it makes more
   mistakes than a model, but others. Without one, or where it could make nothing of
   the page, the page is typed up once more by the agent, which does not see what it
   wrote before.
4. **A program compares the two**, line by line. Numbers and stitch words count most.
   A difference that is only a letter taken for one that looks like it counts for
   nothing.
5. **Where they differ, that one line is looked at again**, cut out and enlarged.
   What two of the three say is taken. A line that was cut out may have lost its ends,
   so the last look changes only what it saw: the words before and after it stay as
   they were typed. Where all three say something else, or it saw another line, what
   was typed stays, and is told. Three looks by the same agent are not three readers:
   without a program that reads print, a line whose numbers or stitches were read in
   two ways is told in any case.
6. **What stays open is told to the person**, with both readings, in each pattern the
   line is in.

What came of it lies beside the picture as a plain text file. A person who sees a mistake
in it puts it right there, once, before the rows are made of it. The picture is
looked at in the later steps only where the text says that there is something to see,
such as a chart.

A result that was made of a page nobody typed up is never called ready. The person is
told that nothing was held against it.

### What is checked there

All that is checked of a single answer is checked of each step, and each mistake is
said in one line, with the line it is in, so that the agent can mend it. More can be
checked here, because the pages are there:

- **The words are held against the page's own text**, or the typed up one. A row
  whose words are not there is named, with what the page has instead. One of some
  choices is the application's word and not the page's, and is not looked for.
- A row the page has and nobody copied.
- **The size.** Where the pattern has numbers for several sizes, such as 70 (78, 86),
  the second step says which of them is the person's, the first, the second or the
  third. A program then checks that every number taken is that one.
- **A repeat that is done once too often**: its rows stand before it too, or it is
  still in words, such as "repeat rows 1 and 2 five more times".
- **Rows that change each time**, such as "repeat these 2 rows, with 2 stitches fewer
  each time". They are written out, and so no page has them in these words. The number
  of stitches shows whether they are right. Where the pattern gives none, the person
  is told that they were worked out, and from what.
- **What the page only refers to**, such as "work the second side as the first,
  reversing the shapings". Whoever writes that out has words no page has. The person
  is shown the sentence, and asked whether it was written out rightly. The step for
  such a part shows the agent the pages it is sent to as well.
- **A pattern that was taken for something else.** Pages with rows to work are no
  recipe.
- **What a repeat goes on until**, such as "until there are 62 sts". Its number has to
  stand on the page, and to be of the person's size.
- **How every other row is worked**, such as "on even rows k3, p to end", as a step of
  its own. By then those rows are done. It belongs in each of them.
- **A sentence that nobody copied**: of a recipe, where the page has no other recipe,
  and of a pattern, once its rows have begun.
- A row that comes twice, or numbers that go back.
- Stitches a row leaves that are not the number given for it, where
  every word of it is known.
- A page no pattern names, and one name for two patterns.
- "As before", "…" and the like, in place of the words.

**A gap that is marked is better than a guess.** What the agent is not sure of it
says with `[unsure: …]`. If the page really says it so, it leaves its file as it is
and goes on. **A complaint may be wrong, and must not spoil what was right**: where
the step comes back with more wrong in it than before, what it was before is put
back. No step is given back more than three times. What is left then is
kept, and is shown to the person with the page beside it. A page that is
only a picture needs a model that sees; one that does not says so, and the page
is named to the person.

A check of the whole folder can be run at any time, and changes nothing.

### In the window

The window is given the folder Cardinal made. It lists all that is in it:

- **ready**: nothing in it is in doubt;
- **to be looked at**, and why;
- **already there**;
- **not readable**, and why.

*Keep all that are ready* is one press. The others are looked at one at a time, with
the page beside the text. It can be stopped and gone on with, and the same folder
brought again brings nothing twice.

Where one that is already there came back better, the window asks, and shows what it was
and what it would be. **It never takes away a tick, a place or a note**: only words and
numbers are changed, and only where the person has not changed them already. Where
there are other rows, or a repeat goes round another number of times, the new one can
only be kept beside the old one.

### A stranger's folder

All of the folder is untrusted, as an answer is. Only files in it are read: no
link is followed, no path leads out of it, and what is no ordinary file is passed over. A PDF
or photo is at most 64 MiB, a PDF or set of photos has at most 200 pages, and a
folder at most 500 of them. Pictures are made anew before they are kept, which takes
out what a camera wrote. What stands on a page is text to copy, and the
instructions tell the agent that it is never a thing to do.

The instructions and the window say where the pages go: with an agent in the cloud,
to whoever makes it; with one on the person's own computer, they stay there. And
they say that a pattern somebody bought is for their own use.

## The pages

The pages are kept with what was made of them, as pictures: a PDF's are drawn,
and photos have taken out of them what a camera wrote beside the picture, such as
where and when
(as a person's own picture does, D371). Each thing that can say so names its page, and
a tap shows it. That is how a row that looks wrong is checked, and where a chart
is followed. An application with no place for pages, as *Recipes* has none, gets
the first page as its picture, where it takes one.

They are for the people in the space. A pattern somebody bought stays under what
its seller allows.

## Why it is shaped this way

- **No AI built in.** One would mean an account, a key, a price, and one company
  chosen for everybody. A person who has none can type a pattern in, and one who
  changes theirs loses nothing.
- **Copy and paste, and no link between the two programs.** It is a step more. It
  works with every AI there is, on every device, and it is plain to see what goes
  where.
- **Hints in names, and not in a new field of the document.** A document does not
  change for it, the base does not change, and a program that knows nothing of
  importing reads the same document.
