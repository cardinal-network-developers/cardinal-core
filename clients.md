# Clients

There is one Cardinal for every platform, and a thin window for each. A window
is native to its platform: its fonts, colors, controls and keys are the
platform's own, so it never surprises anyone who uses that platform. What it
*does* is the same everywhere, and this is where that is written down. The
interface it speaks is in [apps.md](spec/apps.md#the-local-interface), and what a
person should experience in [experience.md](experience.md).

**The rule.** A window draws what the service says and sends what the person
asked for. If a window has to decide what something means, that decision belongs
in the service, so that every client behaves the same.

**The layout.** People on the left, and a conversation beside them, holding its
messages and its calls. Files, your devices and adding someone are places in the
same list. On a phone these are pages. Simple, clean and completely unsurprising.
Groups are listed with people, most recent first, each with how many are in it.
A group [made for a call](spec/profiles.md#a-group-made-for-a-call) is not
among them: it is listed with the person's calls, the most recent call first.
A group someone added the person to, and an introduction waiting for them, are
shown above them all until answered.

## The same words everywhere

| Where | Words |
|---|---|
| a trusted contact | Trusted |
| a contact reached through a host | Through always-on devices only |
| how someone is reached right now | Connected directly, Connected through an always-on device, Not connected right now |
| a message | Waiting for *name*, Sent, Read |
| a call | Ringing, Is calling you, then the time |
| a call's sound | Mute, Unmute; on a phone, Speaker, Speaker off |
| sound that cannot be used | Cardinal cannot use this computer's microphone, so they cannot hear you. Cardinal cannot use this computer's speakers, so you cannot hear them. No sound is coming from your microphone. Check that it is on and not muted. |
| no way to call | You reach *name* through always-on devices only, so calls are off. You can change that in About *name*. |
| what someone is called | What you call them, Rename |
| a message's actions | Reply, Copy, Edit, Delete for both of you, and the reactions 👍 ❤️ 😂 😮 😢 🙏 |
| a reply | Replying to *name*: the start of what it answers; Replying to a message that was deleted |
| a changed message | Edited, between the time and how far it got |
| a file with a message | its name and size, Save; Attach a file; Sending with your message: *names*; Saved *name* |
| the Cardinal folder | Files: Your Cardinal folder, the same on every device you own; People: A folder for each person you know, shared with them; Shared with *name*: you both see what is here |
| what to do with a file | Open, Show in folder, Save as…, Save to my files, Share with…, Rename, Delete; Add files, New folder |
| sharing a file | Share *name*, Search people, A message, if you like, Share; Shared with *name* |
| deleting a file | Delete *name*? It goes from all your devices. It goes for *name* too. |
| a file kept | Saved to your files; Added *name*; Added *n* files |
| changes that could not be saved | *n* changes in your Cardinal folder could not be saved. They are still on this device. |
| a file only someone else may change | read-only, as the platform shows it; nothing more is said |
| a device that is full | This *device* is full. *n* files here are not on your other devices yet, so removing them to make room would lose them. |
| an invitation's address | Where they can reach this device. Left empty, your always-on device answers, or this one on this network if you have none. |
| how long an invitation lasts | It works once, and stops working after 30 days. |
| an invitation as a QR code | Show QR code, Hide QR code; on a phone, Scan a QR code and Point the camera at the QR code they are showing you |
| a group | New group, Name, Who is in it, Make group; *n* people; Members, Add people, Remove from group, Leave group |
| a group offered | *name* added you to *group*. Join, No thanks |
| a group offered with people in it the person has not connected with, when they have an always-on device | You have not connected with *names*. If you share your always-on device with this group, they and anyone added later can see its address, *address*. Join and share it, Join without sharing it, No thanks |
| a group anyone can read | Anyone can read what is written in *group*, not only the people in it. |
| someone added to a group who can see the address, and whom the person has not been told of | *name* was added to *group*, and you are not connected with them. They can see your always-on device's address. Keep sharing it, Stop sharing it |
| the same choice later, in About the group | Share my always-on device with this group; shown only where there is one to share |
| a yes that waits for the always-on device | Your always-on device cannot be reached right now. It will be shared with *group* when it can. |
| a new always-on device, when the person is in groups | Share *device* with your groups? *groups, each to tick*. People in a group can see its address. Share, Not now |
| refusing someone who is in a group that can see the address | *name* is in *groups* and can still see your always-on device's address there. Stop sharing it there, Keep sharing it |
| someone who left a group | not among Members; beneath them, Left the group: *names* |
| Cardinal's data from an earlier version | Cardinal's data on this device was written by an earlier version, and this version cannot read it. Nothing was changed. Keep using the earlier version, or copy out the files you want with it and then start again here. Where the window starts the service itself: Start again on this device |
| starting again | Start again on this device? This removes Cardinal's data from this device: who you are on it, the people you know and your conversations, and the files Cardinal keeps here (*size*). It cannot be undone. Where there are any: *n* files kept only on this device stay. Start again, Cancel |
| Cardinal's data from a later version, or one it cannot tell | Cardinal's data on this device was written by a later version, and this version cannot read it. Nothing was changed. Update Cardinal on this device to use it. Or, where it cannot tell: …was written by another version… Nothing was changed. Starting again is not offered for either |
| Cardinal's data that cannot be read at all | Cardinal cannot tell what its data on this device is, so it has not started. Nothing was changed. Starting again is not offered |
| Cardinal already running on the same data | Cardinal is already running. |
| taken out of a group | *name* removed you from *group*. You keep what was shared with you until now. |
| a group handed on | *name* handed *group* to *name*. Stay in it, No thanks |
| an introduction | *name* would like you to meet *name*. Meet, No thanks; *name* introduced you to *name*, who said yes. Connect, No thanks; Introduce to…; Ask to meet |
| how two people met | You used their invitation, They used your invitation, *name* introduced you, *name* introduced you in *group* |
| a group call | Call everyone; *n* on the call; Leave call |
| ringing some of a group | Call…, and then who; on a call under way, Add people, who are then rung, and Ring beside someone in the group who is not on it |
| a group made for a call | listed with calls, under its name; Keep this group, and then it is listed with groups |
| a group call ringing | *group*; where the service says who, *name* is calling; Looked after by *names* |
| a ring that joins a group | Answering adds you to *group*. Where the always-on device must be asked about, the words of a group offered, and: Answer and share it, Answer without sharing it, Decline |
| a group declined on another device while its call rings, or a caller who gives up | the ringing stops, and nothing more is said; only the caller giving up is a missed call |
| who looks after a group | Owner, Admin, beside a member's name; Make admin |

These are held to the list of words a person never sees.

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
([apps.md](spec/apps.md#the-local-interface)) and shows why it will not
start: the phone's and Windows' ask the service's program, which they start
themselves, and the Linux window asks the `cardinal` command. A window that
starts the service offers to start again, and only over data from an
earlier version, since data from a later one is what an update would read.

A person's always-on device is shown to a group only on their say, wherever
someone in the group is not a person they have connected with
([hosts.md](spec/hosts.md#telling-others-where-to-reach-you)). The service
says when to ask and who would see what; the window asks in the words above
and sends the answer. It never decides this itself. A yes is to the group,
whoever is added to it later: when the service says someone new can see the
address, the window tells the person, and nothing waits for them. A group that shows no
always-on device may be one the person said no to, and nothing records
which: so a device set up later is shared with no group until the person
picks, and the window asks once, when it is set up.

A message in a group says who wrote it, by what the person calls them if they
know them, and by the name the group gives them if not. In a group call the
window decodes each voice apart and mixes them, and sends nothing while its
person is silent, so that a large group stays light. Calling a group with a
call going on joins that call.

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
link opened from elsewhere only fills in the field.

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
| A `cardinal:` link fills in the field, and connects nobody by itself | | window | |
| A message arrives with nobody asking | window | window | logic |
| Opening a conversation marks only it read | window | | |
| The other person sees that it was read | window | window | logic |
| A typed message reaches the other person | window | window | logic |
| How someone is reached is kept by the service | window | | logic |
| Renaming someone is kept by the service, and they are told nothing | window | window | logic |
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

*window* means driven through the real window, *logic* through everything but the
window, *service* against the service directly. Windows has only *logic* because
the window needs a Windows machine to run.
