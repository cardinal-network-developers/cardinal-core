# Clients

There is one Cardinal for every platform, and a thin window for each. A window
is native to its platform: its fonts, colors, controls and keys are the
platform's own, so it never surprises anyone who uses that platform. What it
*does* is the same everywhere, and this is where that is written down. The
interface it speaks is in [interface.md](interface.md), and what a
person should experience in [experience.md](experience.md).

**The rule.** A window draws what the service says and sends what the person
asked for. If a window has to decide what something means, that decision belongs
in the service, so that every client behaves the same.

**The layout.** People on the left, and a conversation beside them, holding its
messages and its calls. Files, your devices and adding someone are places in the
same list. On a phone these are pages. Simple, clean and completely unsurprising.
Groups are listed with people, most recent first, each with how many are in it.
Chats are in the order of the later of the last message and when the chat came to
be here (the contact connected, the group joined), as the service gives them, a
time ahead of this device's clock counting as now; one with neither comes last.
A group [made for a call](spec/profiles.md#a-group-made-for-a-call) is not
among them: it is listed with the person's calls, the most recent call first.
A group someone added the person to, and an introduction waiting for them, are
shown above them all until answered.

## The same words everywhere

The words below are one way to say each thing, in English. They are an
option, not the standard: a window in any language says the same things in
its own words, as plainly ([D277](decisions.md#d277-the-words-given-are-one-way-to-say-it)). What is fixed is what is said, and
that it is said the same way everywhere in one window.

| Where | Words |
|---|---|
| a trusted contact | Trusted |
| a contact reached through a host | Through always-on devices only |
| how someone is reached right now | Connected directly, Connected through an always-on device, Not connected right now |
| a message | Waiting for *name*, Sent, Read |
| a call | Ringing, Is calling you, then the time |
| what is on or off in a call | Mute, Camera; on a phone, Speaker. The word stays; the button is lit while that is on, and its picture says what is so now: the microphone crossed out while muted, the camera crossed out while it is off |
| sound that cannot be used | Cardinal cannot use this computer's microphone, so they cannot hear you. Cardinal cannot use this computer's speakers, so you cannot hear them. No sound is coming from your microphone. Check that it is on and not muted. |
| no way to call | You reach *name* through always-on devices only, so calls are off. You can change that in About *name*. |
| what someone is called: your own name for them, the [petname](spec/identity.md#display-names) | Your name for them; Saved as *name*; Rename |
| the name you give them to others, the [public name](spec/profiles.md#account) | Introduce as |
| the name they give themselves | Calls themselves, Calls herself, Calls himself, as the person chooses; shown in quotation marks: “Bob” |
| a name someone else gives them | *name* calls them…: Carol calls him Robert from accounting, Garden club calls him Robert H.; shown in italics |
| the person's own name and picture, in Settings | Your name; Your picture; Choose a picture; Change; Remove. Beneath: Your contacts see your name and picture, unless they picked others for you. Nobody else does, but for the name on an invitation or in a group. |
| a changed name, or a picture taken away | Your contacts will see it soon. They may keep a copy of the old picture. |
| a contact's own picture, and one the person picked for them | Their picture; Use this picture; Your picture for *name*; Use theirs again |
| a name they gave themselves before | Called themselves “Bobby” until 20 Nov |
| two people with names that match | Same name as *name* |
| a message's actions | Reply, Copy, Edit, Delete for both of you, and the reactions 👍 ❤️ 😂 😮 😢 🙏 |
| a reply | Replying to *name*: the start of what it answers; Replying to a message that was deleted |
| a changed message | Edited, between the time and how far it got |
| a file with a message | its name and size, Save; Attach a file; Sending with your message: *names*; Saved *name* |
| the Cardinal folder | Files: Your Cardinal folder, the same on every device you own; People: A folder for each person you know, shared with them; Shared with *name*: you both see what is here |
| what to do with a file | Open, Show in folder, Save as…, Save to my files, Share with…, Rename, Delete; Add files, New folder |
| sharing a file | Share *name*, Search people, A message, if you like, Share; Shared with *name* |
| deleting a file | Delete *name*? It goes from all your devices. It goes for *name* too. |
| a file kept | Saved to your files; Added *name*; Added *n* files |
| files a sudden stop cut short | *n* files were being saved when Cardinal stopped. What it had of them is in your Cardinal folder, with “(recovered)” in the name |
| changes that could not be saved | *n* changes in your Cardinal folder could not be saved. They are still on this device. |
| a file only someone else may change | read-only, as the platform shows it; nothing more is said |
| a device that is full | This *device* is full. *n* files here are not on your other devices yet, so removing them to make room would lose them. They stay here until they are somewhere else too. Then what would do it: Turn on *device*, which has room for them; Add a device; Ask someone to store for you |
| an invitation's address | Where they can reach this device. Left empty, your always-on device answers, or this one on this network if you have none. |
| how long an invitation lasts | It works once, and stops working after 30 days. |
| an invitation that works only nearby | This works while you are near each other, or on the same network. Where a friend's device could pass them on: *friend*'s always-on device can bring them to you from anywhere. Whoever you send this to can see its address. Make it work from anywhere. Then: This works from anywhere, through *friend*'s always-on device. Nothing is said where the person's own device can be reached |
| an invitation used while nobody is there to answer it | Nobody at the other end is on right now. Keep this open, and it goes on trying. Stop |
| helping someone come back | In About *name*: Help *name* come back…; Do this only if you are sure it is *name*, in person or by voice. Whoever uses this code with *name*'s 24 words becomes *name* here. Show the code, Cancel. Then the code, and: On their new device they choose “I lost my devices”, then “I have my 24 words”. This works from anywhere, through *host*. Or: This works while you are near each other, or on the same network. If *name* is far away, someone else they know may be able to help. It ends when you close this |
| coming back with a contact's code | Get help from someone you know; Ask them to open your name in Cardinal and choose “Help *your name* come back…”. Then scan their code, or paste it here |
| coming back, and nobody has the account | *name*'s device can bring back who you are, and what you and *name* share. Nobody who answered has your own files or your list of people. Where the log has others: You had *n* other devices. Do any of them still work? One of them still works; then: Add this device from that one, and everything comes with it. All of them are gone; then: Start again without them? Your other devices are taken off as lost, and cannot come back by themselves. Start again, Cancel. Always: Try again later |
| back, and the other devices still theirs | You are back. Your other devices are still yours too, and each goes on receiving everything: what you write, and what is sent to you. If one of them is lost, remove it here. Then each by its name, with Remove… and I still have it, until each is answered |
| back, and the contact not reached yet | You are back, but this device could not reach *name* again: *why*. Ask them for an ordinary invitation |
| offering to store for someone | In About *name*: Keep a copy of *name*'s things…; what the one who stores is told, as the service gives it; Keep up to *size* on *device*, each device that can to tick; Offer, Cancel. Where no device can: the service's reason |
| an offer to store for you | *name* offers to keep a copy of your things on *devices*, up to *size*. Then what the one stored for is told, as the service gives it. Yes, thank you; No thanks |
| storing, under way | *name* keeps a copy of your things, *size* so far. You keep a copy of *name*'s things, *size* of *size*. Change…; Stop |
| ending it | To the one stored for: *name* will stop keeping a copy of your things. *n* files would then have only one copy, where some would. To the one who stores: You will stop keeping a copy of *name*'s things. *name* is told, and what is here goes after *n* days. Delete it now. Stop, Cancel |
| asking for it | Ask someone to keep a copy; then the people it fits, and a message to send or change: Could your always-on device keep a copy of my things? You would not be able to open them. In Cardinal, open my name and choose to keep a copy of my things. |
| bringing someone back from what you store | Help *name* come back…, as for anyone: the same code brings back everything you keep for them, with no address or key to type ([D341](decisions.md#d341-the-words-work-with-any-contacts-help)) |
| how many copies | How many copies to keep of what you write: *n*, on all your devices together. Of those, with other people: *m*. Let Cardinal choose |
| whether there are enough | Everything you wrote has *n* copies or more. *n* files have fewer copies than you asked for, *size*. *n* files have only one copy, on this *device*. Not counted yet. Nothing large enough to count, and no other device or person keeps anything: Your things are on this device only, with what goes with too few. Nothing large enough to count otherwise: You have no large files to count yet. Where there are too few: Add a device; Ask someone to keep a copy. A copy with someone else is wanted and there is none: None of your files has a copy away from your own devices |
| who keeps your files | Each device by name, whose it is, everything or *n* files, and when it was last heard from; where a check failed: *device* no longer has some of your files. Making another copy |
| an invitation as a QR code | Show QR code, Hide QR code; on a phone, Scan a QR code and Point the camera at the QR code they are showing you |
| a group | New group, Name, Who is in it, Make group; *n* people; Members, Add people, Remove from group, Leave group |
| a group offered | *name* added you to *group*. Join, No thanks |
| a group offered, when they have an always-on device | Where it has people the person has not connected with: You have not connected with *names*. Then: Sharing your always-on device helps the people in *group* reach you when your other devices are off. They, and anyone added later, can see its address, *address*. Join and share it, Join without sharing it, No thanks |
| rejoining a group shared with before | Your always-on device is still shared with *group*. Change |
| a recovery of you under way | A recovery of you is under way. If this isn't you, object. Object |
| a change of your guardians made on another of your devices | Your phone asked to change your guardians. If this isn't you, object. Object |
| an alert on a device that may not object | Only your admin devices can object. Object from one of them. |
| the heading applications' spaces stand under | Apps |
| an application, once, above its spaces | its name, and New beside it; its own sentence where it has no space yet, or another has the same name |
| the way to all spaces of an application, where not all stand below it | All *n* |
| an application's own page | its sentence, New, and all its spaces; where there are many, Look for a name. None yet. None of them has that name |
| what Cardinal has neither an arrangement nor a look for | From other programs. Other programs keep these. Cardinal can only show what is in them. Each application by its name, and how many |
| what is shared with a person | on their page, Apps, beside Files; then Apps with *name*: What you share with *name* |
| a space, below its application | its name; beneath, who else is in it: With *name* and *name*. Or: Only you. Or: Ended: kept to read |
| a space where no application stands above it, as where pages may be brought into one | its name; beneath, what it is, unless it is called that, and who else is in it: Recipes, with *name* and *name* |
| one a friend shares | *name* wants to share *list* with you, and what it is, in its own sentence. Join, No thanks. It opens on Join |
| a new one | New, on the line of its application; then a name to give it |
| pages to be brought into one | Bring in from a PDF or photos. First: Copy this text, and give it to any AI with your pages. What you give it goes to whoever makes that AI; Cardinal sends nothing. What should it know? Such as the size you make. Copy the text. Then: Choose the pages; Paste the answer |
| what came of them, before it is kept | what it is called and what is in it: Harbour Scarf: 9 rows, 2 materials, 3 pages; What repeats; The AI is not sure of; Look at this on the page; Not taken in; then all of it, as it will look. Keep it in *Knitting*, Keep it in a new space, Cancel. Where something does not add up: Copy a text that has the AI look again |
| an answer that stops before its end | The answer stops before its end. Copy this for the AI, and paste the rest here |
| an answer that cannot be used | why, in a sentence, and Copy what to tell the AI |
| a pattern begun elsewhere | I am at this row; All before it is done, and it is next. Where it goes round: Which time is this? about *n* in all |
| a thing done over again | Start again: nothing in it is ticked any more; Another one: the same once more, with nothing ticked |
| a change in one that waits | Waiting to reach *name*, your other devices |
| its look cannot be used | This space's look cannot be used, and why. It is shown plainly |
| nothing says what is in it | Cardinal cannot show *name*: what it holds is not described in a way this version can read |
| recovery words typed into something of an application's | These look like your 24 recovery words. Whoever has them can become you. Cardinal never asks for them here. Take them out, Keep them |
| a program asks to delete something of yours that nobody else is in | Delete *name*? You can bring it back for *n* days. Delete, Cancel |
| a program asks to delete something that ended for you | Delete *name*? It ended for you, and this deletes what you kept to read. You can bring it back for *n* days. Delete, Cancel |
| a program asks you to leave something others are in | Leave *name*? The others keep it. You can come back for *n* days. Leave, Cancel. Where you are not its owner or an admin, in place of the days: To come back, *names* would have to add you again. Where you own it and no admin stays: Who looks after it? and the others, to choose from. Where your devices passed messages on: *a* and *b* may lose touch with each other here |
| a program asks to share something of yours | Share *name*. Two choices: Share it: everyone in it sees every change from now on. Send a copy: theirs to keep. What anyone changes later stays their own. Then who |
| your own name for something a program keeps | Rename; Your name for it. Where others are in it: The others keep their own name for it. If you share it with someone new, they get this name |
| a program asks to send a copy | Send a copy of *name*, and what it holds: 24 recipes. Theirs to keep. What anyone changes later stays their own. Then who |
| a copy, in a conversation | A copy of *name*, what it holds, and its size where it is large. Keep it. For one thing, where the reader has one place for it: Add to *Recipes*; where they have several: Keep it in, and those to choose from, and A new one. Afterwards: In *Recipes*. While it comes: Fetching…; where it cannot: Not all of it is here yet. Try again when *name* is online. Malformed: This copy is damaged and can't be kept |
| what programs may have, in Settings: its first page, which only opens others | Programs you allowed, each with what it has: Shopping, Chores, Recipes, or Nothing of yours; on which device, only where another device has one of that name too. Your things, each kind with how many. Recently deleted, with how many. Where no program has anything: No program may see anything of yours |
| a program's page there | Each kind of thing, with Can see and change, or Can see, and All, Some or None. Take everything back; then: *program* has nothing of yours now. What it is and where, under Details |
| how much of one kind a program has | What may *program* see and change?, or What may *program* see? All, now and later; Only those you choose; None. Under those to choose from: It also has what it starts itself. With none to choose from: You have nothing in *Recipes* yet. Where it was refused: You said no, and it does not ask any more |
| the person's things of one kind, in Settings | Each by its name, with who else is in it: With *name* and *name*; With *name*, *name* and *n* others; or It ended |
| one of them | Who is in it: each, or Only you. Programs that may see it: each on or off, with Can see it, and change nothing, where it may not; or None. Rename…; Leave…, or Delete… where nobody else is in it. Turned off for a program that had all: *program* still has your other *Recipes*. New ones only if you choose them |
| recently deleted, a page beside what programs may have, also while nothing is there | Recently deleted; What you delete or leave is kept here for a while, and then erased. Until then, Bring back puts it back on all your devices. Nothing here now. *name*, *n* days left on this device; Bring back, Erase now… For one others are in: Bring back adds you to it again. For one that ended: It ended. Bring back lets you read what you had. For one you can't bring back: *names* can add you again. While it waits for a review: Kept while someone else may have your recovery words. For one left earlier: Left earlier, still kept here; Clear away |
| something a program keeps that ended for you, in Settings | It ended. You can still read it. Delete… |
| it was deleted, left, brought back or erased | You deleted *name*. It is under Recently deleted; You left *name*. It is under Recently deleted; *name* is back; *name* is erased from this device |
| erasing now | Erase *name* now? It can't be brought back. Enter your recovery words. Your other devices erase it when they next connect. Where someone stores for you: *name*'s device lets it go within *n* days. Where others were in it: Others who had it still do. Erase now, Cancel |
| handing a group on | Hand the group on…; *name* hasn't taken it on yet. Withdraw; to the member: *owner* wants to hand *group* to you. You would look after it. Take it on? Take it on, No thanks |
| a fresh start | Start fresh…; Messages and files that were deleted are left behind, and can't be brought back there. To the members: *name* started *group* fresh. Messages and files that were deleted were left behind, and can't be brought back here. |
| added as a group moved on | You added *names* to *group* just as it moved on, so they aren't in it now. Add *name* again, OK |
| a message the owner takes down | To the owner, on someone else's message: Remove for everyone; Nobody will see this in *group* any more, and *name* will see that you removed it. Anyone who has already seen it may have kept it. Remove, Cancel; Put back. To everyone, where it stood: *owner* removed a message from *name* |
| a group change a lost device made | That stands: Your lost *device* removed *name* from *group*. Undo, if this wasn't you. That waits: Your lost *device* removed *name* from *group*, and the group waits for you to say so. Keep, Not me |
| someone a lost device added | Your lost *device* added *name* to *group*. Take them out, if this wasn't you. Take them out, OK. Where they were made an admin: Your lost *device* added *name* to *group*, as an admin. To someone who is not the owner: If this wasn't you, ask *owner* to take them out. OK. Where nobody owns it: Nobody can take them out |
| a group another of your devices handed on | Your *device* handed *group* to *name*. Was this you? Yes, No. After that device is lost: Your lost *device* handed *group* to *name*. That was undone. Was it you? |
| what a removed device wrote that a group carried | What *device* wrote in *group* before the group moved on stays there: *n* messages. Delete its messages |
| someone added to a group who can see the address, and whom the person has not been told of | *name* was added to *group*, and you are not connected with them. They can see your always-on device's address. Keep sharing it, Stop sharing it |
| the same choice later, in About the group | Share my always-on device with this group; shown only where there is one to share |
| a yes that waits for the always-on device | Your always-on device cannot be reached right now. It will be shared with *group* when it can. |
| a new always-on device, when the person is in groups | Share *device* with your groups? It helps the people in them reach you when your other devices are off. *groups, each to tick*. People in a group can see its address. Share, Not now |
| refusing someone who is in a group that can see the address | *name* is in *groups* and can still see your always-on device's address there. Stop sharing it there, Keep sharing it |
| someone who left a group | not among Members; beneath them, Left the group: *names* |
| Cardinal's data from an earlier version | Cardinal's data on this device was written by an earlier version, and this version cannot read it. Nothing was changed. Keep using the earlier version, or copy out the files you want with it and then start again here. Where the window starts the service itself: Start again on this device |
| starting again | Start again on this device? This removes Cardinal's data from this device: who you are on it, the people you know and your conversations, and the files Cardinal keeps here (*size*). It cannot be undone. Where there are any: *n* files kept only on this device stay. Start again, Cancel |
| Cardinal's data from a later version, or one it cannot tell | Cardinal's data on this device was written by a later version, and this version cannot read it. Nothing was changed. Update Cardinal on this device to use it. Or, where it cannot tell: …was written by another version… Nothing was changed. Starting again is not offered for either |
| Cardinal's data that cannot be read at all | Cardinal cannot tell what its data on this device is, so it has not started. Nothing was changed. Starting again is not offered |
| Cardinal already running on the same data | Cardinal is already running. |
| taken out of a group | *name* removed you from *group*. You keep what was shared with you until now. |
| a group handed on | *name* handed *group* to *name*. Stay in it, No thanks |
| someone in a group who can no longer be trusted | *name* can no longer be trusted, beside their name; to the owner, Take them out; where they own it, Nobody can take them out. Any of you can start again in a new group; beneath, They added *names* |
| people the person refused in a group | *n* people you refused are in *group* |
| a group moved by an owner who can no longer be trusted, offered or joined | *name* moved *group* here, and can no longer be trusted |
| what a group held before the person came, that their devices could not check | Put here by *name*; your devices could not check it |
| an introduction | *name* would like you to meet *name*. Meet, No thanks; *name* introduced you to *name*, who said yes. Connect, No thanks; Introduce to…; Ask to meet |
| how two people met | You used their invitation, They used your invitation, *name* introduced you, *name* introduced you in *group* |
| a group call | Call everyone; *n* on the call; Leave call |
| ringing some of a group | Call…, and then who; on a call under way, Add people, who are then rung, and Ring beside someone in the group who is not on it |
| a group made for a call | listed with calls, under its name; Keep this group, and then it is listed with groups |
| a group call ringing | *group*; where the service says who, *name* is calling; Looked after by *names* |
| a ring that joins a group | Answering adds you to *group*. Where the always-on device must be asked about, the words of a group offered, and: Answer and share it, Answer without sharing it, Decline |
| a group declined on another device while its call rings, or a caller who gives up | the ringing stops, and nothing more is said; only the caller giving up is a missed call |
| who looks after a group | Owner, Admin, beside a member's name; Make admin |
| each step of a recovery | Step *n* of 7, and the step's title |
| step 4's proof | Word number *n*, two of them; wrong: Those are not words *n* and *m*. Look again at what you wrote down. |
| a contact to reach again | Recorded by your *device*; Invite…, Ask someone…, Refuse; after asking: Asked *name* to put you back in touch with *name*. |
| steps 5 to 7 | *n* left, Done, Set aside; Set this aside; Go to your conversations |
| a removed device | This device was removed. Pair it again, Not now |
| a suite | Suite *n*, and what it holds against; Move to a stronger suite…, asked first: Move *name* to suite *n*? |
| where a moved conversation's parts meet | Moved from suite *a* to suite *b*. Anything that reached the conversation above after *when* is not shown. |
| the journal | Your journal: what your devices note for you alone; Start afresh |
| starting before sign-in | Starts before anyone signs in. Beneath it, on Linux: For a computer that stays on. Cardinal starts with it, and goes on when you log out. No keyring is open before you sign in, so this device's secrets are kept in files only your account can read. Then, once on, always both: Cardinal goes on here when you log out., and the service's words for the secrets |
| set to stay on, and it would stop (`stops_at_logout`) | Cardinal stops when you log out. This computer is set to stay on for you, so Cardinal should go on running here. Keep it running. Where the switch is not on yet, asked first: Keep Cardinal running when you log out? It then starts with this computer too, before anyone signs in. No keyring is open then, so this device's secrets are kept in files only your account can read. If the disk is not encrypted, encrypting it protects them. |
| this device left out of a space | You can't read what is new in *space* since *when*: when someone last changed who can read it, you were left out. The others in it are told, and any of them can let you in again. / If you write there, you can let everyone in again from here on, yourself too. What you could not read stays so. |
| the answer (`refresh`) | Let everyone in again; then: Everyone in *space* can read it again[, but *names*]. |
| a member who cannot read a space | *name* can't read what is new in *space*[, since *when*]. / *name* last changed who can read it[, *when*]. / It has been changed again since. / *name* can no longer be trusted, so letting everyone in again would leave them out as well. / *name* is contested: two people hold their recovery words. Letting everyone in again would leave them out as well. |
| `succeed_without` | *names* can no longer be trusted, in *space*, which you own. Take them out: until then, whoever holds their devices can still write there. |
| the list, contested / frozen | Contested / Can no longer be trusted |
| a group's `carried_by` | What *group* held before you came was put here by *name*; your devices could not check it. |
| one refused | 1 person you refused is in *group*. |
| `secrets` | This device's secrets are kept safe by *key_in*. / Cardinal keeps this device's secrets in files only your account can read: *why_words* (or ", as you chose" / ", since it starts before anyone signs in"). / The disk they are on is encrypted. / …is not encrypted: encrypting it protects them. / Whether the disk they are on is encrypted is not known: encrypting it protects them. |
| event 4 | Saved as *name*. |
| event 6 | One of *name*'s devices listed something this app refused, so what that device writes in some of your conversations is not accepted here. |
| event 7 | You and *name* both moved your conversation at once, in ways that don't fit together. Nothing changed: either of you may move it again. |
| a card told until seen; refused seen | OK |

These say plainly what can be said plainly
([experience.md](experience.md#words-a-person-need-not-know)). Where the
service gives a sentence (`writes_wait`, `untrusted`, `handed_on`,
`why_not`, event 5's `text`), the window shows it as it is, with a capital
and a full stop.

Files are the [one folder](spec/profiles.md#one-folder-for-everything-guidance):
the person's own files, and People with a folder for each person, shared with
them. A file opens in whatever the platform opens such files with. Save to my
files keeps a copy in the person's own files, and Share with puts one in the
folder shared with someone, with a message only if one is written. Pictures
that come with a message are shown in the conversation.

The same Share with is offered where the platform shares files: on Linux in
the file manager's menu, on Windows in Send to (both added only when the
person chooses), and on Android in every app's share sheet. Files from
elsewhere are copied into the folder shared with that person, or, with a
message, sent in it (which puts them there too). A link is shared as what it
leads to. A client takes only what the sharing app could hand over itself:
never a path it would read with the client's own rights.

A call rings wherever the person is. On a phone it rings as a phone call does,
with the screen off or another app open: it turns the screen on and shows over
the lock screen, until answered or declined. The window shows over the lock
screen only while there is a call. Held to the ear, the screen goes dark.

When the service does not answer, a window asks which data is there
([interface.md](interface.md)) and shows why it will not
start: the phone's and Windows' ask the service's program, which they start
themselves, and the Linux window asks the `cardinal` command. A window that
starts the service offers to start again, and only over data from an
earlier version, since data from a later one is what an update would read.

A person's always-on device is shown to a group only on their say, in every
group: no answer is a no, and a device is named unasked only in a
relationship ([hosts.md](spec/hosts.md#telling-others-where-to-reach-you),
[D166](decisions.md#d166-hosts-are-named-unasked-only-in-a-relationship)). The service
says when to ask and who would see what; the window asks in the words above
and sends the answer. It never decides this itself. A yes is to the group,
whoever is added to it later: when the service says someone new can see the
address, the window tells the person, and nothing waits for them. A group that shows no
always-on device may be one the person said no to, and nothing records
which: so a device set up later is shared with no group until the person
picks, and the window asks once, when it is set up.

**Names.** Every name shown says whose it is, by its words and its
typography, never by colour alone
([D141](decisions.md#d141-three-sources-of-a-name-and-what-the-same-name-warning-compares)).
A name the person gave is plain; a name someone gives themselves is in
quotation marks; a name someone else gives is in italics, with who gave it.
The person's own contacts carry a check mark wherever people are listed.

- **The list of people** leads with the person's own name for each, and
  with the name they give themselves, in quotation marks, where the person
  has given none. Beneath it, the name they give themselves.
- **In a group**, a contact leads with the name the person introduces them
  as, where there is one, since that is the name the person stands behind
  there, and otherwise with their own name for them; anyone else leads with
  the name they give themselves, in quotation marks. Beneath, the name the
  group gives them, with whose it is.
- **A message** says who wrote it by that same leading name. The first
  message of a run has the name they give themselves beneath it. Where a
  same-name warning stands, it is beside the leading name, in brackets, on
  every message.
- **Tapping someone's picture**, anywhere, opens their names: Saved as,
  Introduce as, Calls themselves, each name others give with who and when,
  the names they gave themselves before, and the groups they have been seen
  in. Hover may show the same, but only ever what tapping shows: a phone has
  no hover, and neither has a keyboard.
- **A picture** follows the name's rule: the one the person picked for a
  contact, else the one the contact gives themselves, else a letter. The
  service gives a window the one to show (`picture`). In About it says whose
  it is, and offers to keep the contact's as the person's own, so that it no
  longer changes with theirs. For one the person picked it offers to use
  theirs again, or, where the contact gives none (`their_picture`), to take
  the picture away. A window that takes a person's own picture
  lets them cut a square out, turns and shrinks it to 512 pixels or fewer,
  and saves it as a JPEG, at a lower quality if need be, until it is
  16 KB or less. The service checks it all the same.

In a group call the window decodes each voice apart and mixes them, and sends
nothing while its person is silent, so that a large group stays light. Calling
a group with a call going on joins that call.

Where the platform knows it, the window tells the service whether the device is
plugged in and whether its network is metered, when it starts and whenever
either changes, so that the device [helps others](spec/hosts.md#devices-that-help)
only when it costs its person nothing they would notice. A phone does this from
its background service, since nobody may have opened the window.

A QR code holds the invitation's text exactly
([contact.md](spec/contact.md#invitations)). It is drawn dark on light whatever
the theme, with a light border four squares wide, and only when asked for: an
invitation is a house key, and a screen can be seen from across a room. A phone
connects as soon as it reads one, since scanning is the asking. A `cardinal:`
link opened from elsewhere, or from a conversation, only fills in the field. A
window says to its platform that it opens such links, and never takes them from
another program that does.

**Apps.** Cardinal opens the spaces of applications itself
([apps.md](spec/apps.md#the-persons-own-window)). They stand under one heading, *Apps*,
beside people and files. Each application is listed once, with a way to begin a new
space of it, and at most five of its spaces below it, which fold away; its name
leads to a page of its own with all of them. What other programs keep stands at the
foot, folded away
([D384](decisions.md#d384-each-application-listed-once-and-back-to-where-it-was-opened),
[D386](decisions.md#d386-a-few-of-each-applications-spaces-and-all-of-them-on-its-own-page)).
What friends offer for the taking has its place there later. A space somebody shares waits above the
conversations with its Join, and under *Apps* too where that is another page. One
opens from *Apps*, from the conversation it was shared in, from the same page of
what is shared with a person, which their own leads to, and from an icon of its own
where the person puts one.
Back leads to the one of these it was opened from. Join opens it at once, and where
it is not here yet the window says so and opens it as it arrives.

- It is drawn by the look the person picked for it on this device, or else the
  one the space brings, or one the window has for that application, or a ready
  arrangement ([looks.md](basics/looks.md)). Ticking, adding, changing, moving and undoing
  are the window's own and the same in all of them.
- The window's own frame, with the space's name and who is in it, stays around it.
  A window asks for the recovery words only where no such space is on the screen,
  and warns where somebody types them into one.
- The look for everyone is the owner's to give. What they pick while they are
  alone in a space is that too, so whoever joins begins with it. With others
  in it a pick is for that device alone, and the menu has *Use this look for
  everyone*. Nobody else is offered that; they pick for themselves.
- Sharing, sending a copy, renaming, leaving and deleting are asked in the words
  above, straight away, without naming a program.
- Pages are brought in with the help of an AI the person has
  ([import.md](basics/import.md)). The window copies a text and takes an answer. It
  opens no AI, names none, and shows all of what came back before any of it is kept.
- While something with rows to tick is open, the screen stays on, and a second tap
  within a moment of the first is not taken for another row.
- A change that has not reached someone in it, or any other device of the
  person's, some ten seconds after it was made is said beside the space's name or
  at the foot of the page, with whom it waits for, and no longer once it has.
  This device knows only what it handed over itself: a change another
  device passed on may still be shown as waiting until the two meet.
- A program that does more goes on beside it, on the same space, opened as any
  program is.

**This device.** Where the service has it (`starts-at-boot`), the window
lets the person say that the device starts before anyone signs in, and
then says how its secrets are kept. That it now goes on at logout does not
replace this. What the service answers to the switch, a refusal or its
`note`, stays until the person closes it and can be copied, since it may
hold what an administrator is to type. On a computer set to stay on whose
service would stop at logout (`status`'s `stops_at_logout`), the window says
so, with a button that puts it right, and of any other says nothing
([D376](decisions.md#d376-a-computer-set-to-stay-on-does)). The Storage page, where the window
shows what each space takes (`space-usage`), names the person's journal as
such ([D289](decisions.md#d289-readings-from-the-gtk-suites-and-device-pieces)).

## Recovery, step by step

Getting back after a loss is one guided sequence, the same on every
platform, so that a person who lost everything is never left to find the
next thing themselves. Each step is one screen. The service holds where
the recovery has got to (the reference service's `recover`), and the
window draws that, so the person can close it, come back, or carry on from
another device, and land on the same step. What the person sets aside of
steps 5 to 7, and the devices they say they no longer have, or still have
after the sheet, are held in the person's
[journal](spec/profiles.md#journal-settings), as the setting `recovery steps`, where each of their
devices reads them; a new recovery replaces them ([D296](decisions.md#d296-readings-from-node-round-1217e), [D301](decisions.md#d301-three-settings-move-to-the-journal)).

First setup offers it beside "This is my first device" and "I already use
Cardinal on another device": **I lost my devices**, then *my guardians can
help* or *I have my 24 words*. The second asks for the words, then offers to
scan the code of a contact who helps or to type the host a recovery sheet
prints, and says that any contact can show such a code.

1. **Ask your guardians.** The person asks a guardian for a recovery
   invitation, which the guardian makes under the people they guard, and
   pastes it or scans it ([identity.md](spec/identity.md#how-guardians-act)).
2. **Read the words to each guardian.** The window shows the words the
   guardians check, to be read aloud in person or by voice, never sent as
   text. It says how many guardians have confirmed and how many are needed,
   and adds another guardian the same way. It asks nothing about when the
   devices were lost ([D212](decisions.md#d212-after-a-loss-the-person-reviews-each-space)).
3. **Wait.** Once enough have confirmed, the guardians' delay runs. The
   window says about how long is left, as each guardian's wait runs from
   when they saw enough endorse, and that nothing needs doing; the person
   may close it.
4. **Write down your new words.** A recovery keeps no old key, so the old
   words no longer work. The new 24 words are shown, proved as at first
   setup, and nothing goes on until they are.
5. **Pair your devices again.** The devices and hosts the account
   remembers are listed, and each comes back by pairing, as a new device
   does ([hosts.md](spec/hosts.md#restore)). One the person no longer has
   is left off; one lost to a thief is already removed. On a device whose
   key was removed, the window offers to pair again where the service says
   so, and on the person's word where it has not heard: a removed device
   may be told by nobody ([D285](decisions.md#d285-readings-from-the-gtk-recovery-steps)).
6. **Reach your people.** Every contact is listed with the device that
   recorded them, until reached, with an invitation and a refusal beside
   each ([D242](decisions.md#d242-after-a-recovery-software-lists-every-contact-to-reach-again)).
   The person sends each invitation themselves, by whatever way they share,
   or asks a contact already reached to introduce them again
   ([D244](decisions.md#d244-a-person-may-ask-a-contact-to-reintroduce-them)).
7. **Review your spaces.** Each conversation and group the lost devices
   wrote in, with **Keep all** and, beside what the device wrote last, **This wasn't me**,
   or **The last change wasn't me** where it is no message: everything before
   it is kept. In the conversation each message has **Not me, from this one on**
   ([spaces.md](spec/spaces.md#after-a-loss-the-person-reviews-each-space)).
   Only what the person wrote waits: a conversation or group goes on for
   everyone meanwhile, with the people they added
   ([D338](decisions.md#d338-a-group-outlives-the-phone-that-started-it)).
   Above them, where more than one waits on this device, stands
   **Keep everything**, with *Says of all 3 places at once that it was you.*
   under it. It is asked once more, *This says that what waits in all 3
   places was you. It cannot be taken back.*, and then keeps each as its own
   **Keep all** would, leaving out what was marked as not theirs, which the
   question says. One that fails holds up no other, and the page says which
   is left, and why
   ([D374](decisions.md#d374-of-a-lost-device-the-person-is-asked-whether-somebody-else-could-have-used-it)).
   The count of those waiting stays on show until none are left
   ([D243](decisions.md#d243-a-window-shows-how-many-reviews-wait)).

Steps 5 to 7 can be done in any order, and left and come back to; the
window says what is left of each, and the sequence ends when all three are
done or set aside by the person. The words' way skips 1 to 4: the person
types the words, and the host printed on the sheet or a contact's code
([hosts.md](spec/hosts.md#with-a-contacts-help)), and carries on at 5,
where the person's other devices are still theirs: each lost one is
removed, as [below](#removing-a-device), and what is set aside of it is
reviewed at 7 ([D285](decisions.md#d285-readings-from-the-gtk-recovery-steps)).
Where a contact's code led to no copy of the account, every other device is
already removed at 5, and at 6 there is no list of contacts yet: the window
shows the people in the groups that came back instead, with an invitation
or an introduction beside each, and room to invite anyone else.
After a lost device's removal, while the person still has other devices,
only step 7 applies, reached from the count. After either, a person who
guards others is told whom, on the device that recovered or removed, so they can tell each to renew them as a
guardian ([D247](decisions.md#d247-after-a-loss-software-tells-the-person-whom-they-guard)).

### Removing a device

Wherever a device is removed, on the page of the person's devices, after the
24 words or after the sheet, it is asked in two pages, each answer with what
follows under it. No answer is chosen beforehand, and closing either page, in
any way, removes nothing
([D374](decisions.md#d374-of-a-lost-device-the-person-is-asked-whether-somebody-else-could-have-used-it)).

| Page | Answer | Under it |
|---|---|---|
| Remove *device*? | I no longer use it | What it wrote is kept. |
| | It was lost or stolen | You are asked one thing more. |
| Could somebody else have used it? | No, nobody else could have used it | Everything it wrote is kept, for good. If something it wrote arrives only later, you are asked about that. |
| | Yes, or I'm not sure | The last things it wrote, with nothing of yours from another device after them, are set aside, here and for the people you share with, until you say it was you. Nothing is lost. |

- The first page says that the device can read and change nothing from now on,
  and what it added that stays. The second says what counts as no: *If it was
  locked when it went missing, and nobody else can open it, nobody could have
  used it.* Below the answers stands what the device changed in groups and what
  becomes of that if somebody might have used it.
- Only "Yes, or I'm not sure" is `lost` to the service. "No" goes as "I no
  longer use it" does.
- Before the removal of a device nobody else could have used, what it wrote is
  fetched, which can take some seconds. The window then says that it goes on:
  *Removing Phone…*
- After a "No" the person is told too whom they guard, by what `guarding` lists,
  since the device held what they need for that: *Phone held what you need to
  guard Lu. If somebody ever gets into it, tell them, so they can make you their
  guardian again.*

## Scenarios

Every client passes each of these, driven as a person would drive it, and judged
by what the service holds rather than by what the window shows.

| Scenario | Linux | Android | Windows |
|---|---|---|---|
| A device with no owner opens on setup | window | window | logic |
| Nothing is saved before the words are proved | window | window | logic |
| Wrong words save nothing, and the right ones finish | window | service | logic |
| An invitation connects two people | window | window | logic |
| An invitation's QR code reads back whole | window | window | logic |
| An invitation read off a QR code connects two people | window | | logic |
| A `cardinal:` link fills in the field, and connects nobody by itself | window | window | |
| A message arrives with nobody asking | window | window | logic |
| Opening a conversation marks only it read | window | | |
| The other person sees that it was read | window | window | logic |
| A typed message reaches the other person | window | window | logic |
| How someone is reached is kept by the service | window | | logic |
| Renaming someone is kept by the service, and they are told nothing | window | window | logic |
| A picture chosen once is seen by the person's contacts, and by nobody else in a group | | | |
| A contact's own picture is shown where the person picked none, and gives way to one they pick | | | |
| Refusing asks first, hides them, and can be undone | window | | logic |
| A reaction, a reply, an edit and a delete reach the other person | window | window | logic |
| A file goes with a message, and is saved whole | window | window | logic |
| A file in a shared folder opens, fetched from the other person | window | window | logic |
| Save to my files keeps a copy | window | window | logic |
| Add files puts a file where the other person sees it | window | window | logic |
| Share with sends a file with a message | window | window | logic |
| Files shared from the platform (file manager, Send to, share sheet) go with or without a message | window | window | window |
| What another app could not hand over itself is refused | | window | |
| Rename, delete and a new folder | window | | logic |
| Delete asks first | window | window | |
| A picture in a conversation is shown | window | window | logic |
| The phone's own Files app reads, writes and renames in the Cardinal folder | | window | |
| A call rings, is answered, and carries sound both ways | window | window | logic |
| A call carries sound through the window's own microphone code | window | | |
| A call rings a phone whose screen is off, over its lock screen | | window | |
| A ring is declined from the notification | | window | |
| Hanging up ends it on both sides | window | window | logic |
| The window survives the service going away | window | | |
| A group is made, offered, joined and talked in | window | window | logic |
| A message in a group says who wrote it | window | window | logic |
| An introduction waits above the list, and saying yes reaches the other side | window | window | logic |
| An introduction, said yes to on both sides, connects two people | service | | logic |
| How two people met is kept | service | | logic |
| A group call carries every voice, each decoded apart and mixed | | | logic |
| A group with someone the person has not connected with asks before sharing the always-on device, and joins with either answer | window | window | logic |
| Someone in a group who can see the address is told of; Keep sharing keeps it, Stop sharing empties what the group sees | window | window | logic |
| The same choice is made later in About the group | window | window | logic |
| Data from an earlier version is refused in words, and nothing is changed | window | window | logic |
| Data from a later version, or one it cannot tell, is refused in its own words, with no way to start again | window | window | logic |
| Start again says what will be removed, asks first, and clears | | window | logic |
| Someone who left a group is listed beneath its members, and is not counted | window | window | logic |
| A program asks to delete a list only its person is in: Cancel changes nothing, and Delete takes it from the windows of all their devices | | | |
| Recently deleted lists it with the days left on this device; Bring back puts it in the windows of all their devices as it was, and Erase now does nothing without the right words | | | |
| A list someone was taken out of can be deleted, and is no longer listed | | | |
| A program asks to leave a list its person owns and shares: whoever is chosen to look after it does, and the others keep it | | | |
| A recipe book is joined on a device with no program for it, and a recipe in it is open within ten seconds, with no question about programs | | | |
| A list is open in Cardinal and in a program at once: what is ticked in either shows in the other | | | |
| Something ticked while everyone else's devices are off is said to be waiting, for whom, and no longer once they have it | | | |
| A space with no look, or a broken one, shows in the ready arrangement, and the broken one is told of | | | |
| A program shares a list, and its person sends a copy instead: the other keeps it, and what either changes later stays their own | | | |
| One thing is sent as a copy: kept, it goes where the reader has others, and with several the window asks which | | | |
| A list renamed on one device has its new name on the other, also where it is open; the others in it see their own name still | | | |
| Remove from group says what the service says, and takes nobody out | window | window | logic |
| A group made for a call is listed with calls, and Keep this group lists it with groups | | | |
| Make admin gives a member the role, and the others see it | | | |
| A call in a group only offered rings, says who is calling and who looks after the group, and answering joins the group | | | |
| Declining such a call leaves the offer where it was | | | |
| Answering such a call says that the person was shown they join the group, and without that nothing is joined | | | |
| Declining the group on another device while its call rings stops the ringing here, and it is not a missed call | | | |
| A caller who gives up before anyone answers stops the ringing on the devices it rang | | | |
| Someone added to a call under way is rung, and nobody else is | | | |
| Calling some of a group rings only them | | | |
| Add people on a call between two ends it and rings both in a group, and the other person's device rings whichever of the two it heard of first | | | |
| A plugged-in device carries a group call its person is not on | service | | |
| A group where everyone knows everyone settles into a tree | service | | |
| Someone who left a group call joins it again | service | | |
| A link is made again when a device's network comes back | service | | |
| The window says whether the device is plugged in and metered | | window | logic |
| A guardian recovery runs from first setup through steps 1 to 7, and lands on the same step after the window is closed | | | |
| Reach your people lists every contact with the device that recorded them; an invitation reaches one again and takes them off the list; a refusal does too | | | |
| The count of reviews waiting shows on a device that survived a removal, and Keep all and This wasn't me bring it to none | | | |
| Of a lost device it is asked whether somebody else could have used it; closing either page removes nothing. After a no, what it wrote last is kept, nothing waits, and it is cut off though it is still on; what arrives only later is asked about | | | |
| Keep everything is asked once more, and brings the count to none; what was marked as not the person's is left out, and one that fails is said, with the rest kept | | | |
| Back with the recovery sheet, the person carries on at step 5, and each lost device is removed as lost | | | |
| Details says a conversation's suite and offers a move only where one is possible; nothing is sent before the person's word | | | |
| A moved conversation shows where its parts meet, with the suite and the cut | | | |
| Someone refused who is added to a group is told of, naming nobody, until the person has seen it | | | |
| A contact met through a device since removed is said to be, in the conversation | | | |
| What a window MUST tell of contested and frozen people and of spaces it cannot read is shown, and answered only on the person's word | | | |

*window* means driven through the real window, *logic* through everything but the
window, *service* against the service directly. Windows has only *logic* because
the window needs a Windows machine to run.
