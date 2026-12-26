# Proposal: sub spaces, for a space with thousands of readers

**Proposed 2026-12-22, from an idea of the author's. Not built, and not
normative.** The author has answered the
[questions](#questions-for-the-author): sub spaces are filled one at a time,
one writer is enough, and the trial comes before the freeze. It is an answer to
[R24](../requirements.md#what-cardinal-must-do): a person's own space that up
to about 10,000 friends read. A space today holds about 175 people
([D345](../decisions.md#d345-nobody-is-added-to-a-group-too-large-to-remove-anyone-from)).

The author, 2026-12-22: "I am still reaching for an elegant extension beyond
173 members of a space. Sub spaces whose only purpose is to share a new epoch
key? Every member in the sub space knows that spaces epoch key and that is
used to seal the parent space epoch key. Only the subspace that removes a user
needs every key sent and only in that sub space."

## Words used here

- The **main space** is what people think of as the space: Ana's posts.
- An **epoch key** is the key a space's entries are encrypted under for a
  time. A new one is started when somebody should read no further
  ([spaces.md](../spec/spaces.md#epochs)).
- A **wrap** is an epoch key sealed to one person, about 1.2 KB.
- A **sub space** is a small space of Ana's own. Its members are some of her
  readers, and all it holds is the main space's current epoch key.

## How it works

Ana has 10,000 friends who read her posts. They are in 100 sub spaces of 100.
She owns the main space and every sub space, and is the only writer in each.

- **Ana posts.** She writes one entry in the main space, as today.
- **Cy starts reading.** Ana's device adds Cy to one sub space. Cy's device
  opens it, finds the main space's key there, and reads the main space.
  Nothing is written in the main space, and the other 9,900 get nothing.
- **Ben loses his phone**, so nobody holding it may read further. Before Ana's
  next post her device does three things:
  1. starts a new epoch in Ben's sub space: 100 wraps, which only those 100
     people receive;
  2. starts a new epoch in the main space;
  3. writes the main space's new key in each of the 100 sub spaces, one small
     entry in each.
- **Ana takes Dan out.** The same, except that in step 1 she
  [succeeds](../spec/spaces.md#succession) Dan's sub space by one without him.
  The main space goes on as the same space.

**Nothing is sealed from outside.** That was the author's worry about the
idea. Ana's devices are inside every sub space, so the main space's key is an
ordinary entry there, encrypted under the sub space's own epoch as every entry
is. The sub space's epochs are ordinary epochs too, started for the reasons
that already exist. There is no new kind of key, wrap or seal.

## What it costs

Sizes are from the [test vectors](../vectors/README.md), rounded, for the
example above. Space suite 2 is the one a quantum computer cannot break, and
its signatures are larger.

| | One flat space, as today | With sub spaces |
|---|---|---|
| Someone's phone is lost: each reader receives | 12 MB, which does not fit in an entry | about 2 KB in suite 1, 8 KB in suite 2; the 100 in that sub space, 120 KB more |
| The same: Ana's device writes | 12 MB | 120 KB, and 100 entries of 0.4 KB in suite 1 or 3 KB in suite 2 |
| Someone starts reading: each other reader receives | an entry of about 1.6 KB, and the newcomer's identity log | nothing, but for the 100 in that sub space |
| Identity logs each reader keeps, at about 40 KB for a person with two devices | 10,000: 400 MB | 100: 4 MB |

**Over a year**, supposing that each reader loses a device or leaves once, and
that Ana posts three times a day: almost every post is then preceded by a new
epoch, which is at most 1,100 of them. A reader receives about 2 to 9 MB for
those, and about 12 MB for the changes in their own sub space. With 50 people
in each the second falls to 3 MB, and Ana writes twice as many small entries.
So the size of a sub space is software's choice, and 50 to 100 looks right.

No list of everyone has to fit in one entry any more, so the 256 KiB limit
stops being what bounds the space. What bounds it is Ana's own devices
([below](#what-it-does-not-solve)).

## The rules it needs

1. **One owner.** The main space's owner owns every sub space, and is its only
   writer. Everyone else in a sub space is a reader, so by the rules there are
   today nobody else can put a key there. A device takes a key from a sub space
   only for a main space whose genesis names the same owner, and only if the
   key gives the [epoch id](../spec/spaces.md#entries-and-sealed-entries) of an
   epoch there.
2. **One level.** A sub space has no sub spaces.
3. **When a new epoch is due.** Before an owner's device writes in the main
   space, it starts the epochs that are due in the sub spaces. If any sub space
   has been succeeded, or its epoch has changed, since the main space's key was
   last written there, the main space is due one too. A contest does not wait
   for a post, as [today](../spec/spaces.md#a-contest).
4. **It heals.** A sub space that does not hold the main space's current key is
   given it by any of the owner's devices that notices. So a device that
   stopped halfway leaves readers waiting, and nobody locked out for good.
5. **Writers are members of the main space**, as now, since everyone has to be
   able to check that a writer belongs. The 175 or so places there are for them.
6. **Readers follow the main space** when it is succeeded, if their sub space
   gives them the successor's key. Today a device follows only a successor that
   [names it](../spec/spaces.md#following); the new profile would say this for
   its readers.
7. **Who may be given the main space.** Whoever is in one of its sub spaces, by
   the owner's devices and by each other. A host needs nothing new: the owner
   [allows](../spec/hosts.md#serving-a-spaces-members) the token given in the
   sub space both sets.
8. **People see one space.** Software lists Ana's posts and never a sub space.
   It tells readers and writers how many people read it, since the member list
   of the main space no longer says so. Adding a reader gives the same note as
   [today](../spec/spaces.md#distribution): they read everything it ever held.

## Whether it needs a new base

[D177](../decisions.md#d177-large-friend-spaces-come-by-succession-not-a-break)
expected large spaces to come with a new base. As far as I can find, this
needs none. A sub space is a space of a new profile, and the main space says
which sub spaces it has in a node of a new kind; both are
[named by hash](../spec/evolution.md#anything-new-is-named-by-hash), as
anything added later is. Every entry, epoch and wrap is one base 1 has, and
what makes an entry valid does not change. Rules 6 and 7 are about what a
device follows and whom it answers.

So getting there would be: update the software. A space of 173 friends could go
on as it is, and the next friend would go into its first sub space.

**What older software does.** A reader's older software cannot use a sub space,
so that friend has to update first. An older device of Ana's own could start an
epoch in the main space and not pass the key on. The readers would then wait
until an updated device of hers is on. Software should say so before the first
sub space is made.

This has been checked against the text only. Before it is relied on, a trial
should show an unchanged base 1 device holding such a main space.

## The other ways

[later.md](../later.md#large-groups) names two. Both keep one flat space.

| | A reader receives, for each new epoch | Ana's device makes, for each | New in the protocol |
|---|---|---|---|
| Sub spaces | 2 to 8 KB; 120 KB more in the sub space that changed | about 100 wraps and 100 small entries | a profile and a node kind |
| Each reader fetches only their own wrap | roughly 2 to 5 KB, always | 10,000 wraps, 12 MB, kept wherever readers fetch from | how wraps are stored and asked for |
| A tree of keys, as in MLS | roughly 20 KB | about 14 wraps | a tree every device agrees on, also after changes made at the same time |

Fetching one's own wrap costs a reader the least. It costs Ana 12 MB before
almost every post. The tree is the least work for her and the largest design,
and it is hardest where changes happen apart and meet later, which is how
Cardinal works. Both also leave open how 10,000 readers avoid holding each
other's identity logs. Sub spaces answer that by themselves.

**Doing nothing** leaves a person at about 175 friends in one space. They can
make a second space and post twice.

## What it does not solve

- **A crowd in which everyone talks**, such as a large message board. Readers
  cannot write in the main space. This is for one writer with a large
  audience. The author, 2026-12-22: "I think the main use of large spaces is to
  follow on social media etc. message boards may need to go much larger with
  everyone a writer but we'll solve that when we come to it." How readers
  comment is a question for the application.
- **A second writer has to wait for Ana.** If Ben writes in the main space and
  starts an epoch there, he is in no sub space to pass its key on. His post
  reaches the readers once a device of Ana's is on. R24 asks for one writer.
- **Ana's own load.** Her devices hold every reader's identity log, 400 MB for
  10,000, and check them all for lost devices. She needs one device with room
  that is usually on.
- **Telling 10,000 people that there is a post.** How notices reach so many,
  and what her host has to send, is the same question in every design, and is
  open.
- **A removed reader keeps what they had**, and reads new posts until Ana's
  device has done the three steps. That is so of any space.
- **Handing the space on.** Each sub space would have to be handed on too. At
  first, software would not offer it.

## Questions for the author

1. **Who shares a sub space?** The people in one see each other's names, as in
   any group: about 100 of Ana's friends, where a flat space would show all
   10,000. The author, 2026-12-22: "The owner decides who goes where. For now
   just fill them one at a time." So software puts each new reader in the
   first sub space with room, and starts another when none has any. A way for
   the owner to choose can come later, and changes nothing in the format.
2. **Is one writer enough to begin with?** The author, 2026-12-22: "One writer
   is enough".
3. **When?** The author, 2026-12-22: "run the trial before the freeze". It is
   on the [freeze list](freeze-list.md#a-to-build-or-run). Nothing else here
   has to be settled before the freeze, if the trial bears it out, and the rest
   can be built when an application needs it.
