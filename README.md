# Cardinal Core

A specification for personal communication and computing in which people own
their identity, their data, and their relationships. Nothing reaches a
person without their consent, and nobody's permission is needed to take
part.

Status: **first complete draft.** It is coherent end to end. An experimental
implementation, [Cardinal Node](https://github.com/cardinal-network-developers/cardinal-node),
is being used to settle it. The cryptographic constructions need review by a
cryptographer before anything is frozen.

## Reading order

1. [principles.md](principles.md): the problem, the goals, the tests. Ten
   minutes. Everything else answers to this.
2. [architecture.md](architecture.md): the five concepts, how they fit, and
   walkthroughs. Fifteen minutes.
3. [experience.md](experience.md): what a person should experience.
4. [decisions.md](decisions.md): why each major choice was made, and what it
   costs.
5. [spec/](spec/): the normative documents, in dependency order:

| Document | What it defines |
|---|---|
| [encoding.md](spec/encoding.md) | the one binary encoding; signed objects |
| [crypto.md](spec/crypto.md) | the cryptographic suite; sealing |
| [identity.md](spec/identity.md) | identity logs, device powers, recovery |
| [spaces.md](spec/spaces.md) | spaces, members, succession, epochs |
| [state.md](spec/state.md) | the shared tree and its merge rules |
| [blobs.md](spec/blobs.md) | chunking, encryption, and references for content |
| [sync.md](spec/sync.md) | set reconciliation; fetching; notices |
| [link.md](spec/link.md) | sessions, handshake, streams, priority, roaming |
| [hosts.md](spec/hosts.md) | mailbox, rendezvous, relay, storage, discovery |
| [contact.md](spec/contact.md) | invitations, pairing, introductions |
| [profiles.md](spec/profiles.md) | account, files, relationship, group |
| [calls.md](spec/calls.md) | ringing, answering and carrying a call; a wire document with its own version |
| [apps.md](spec/apps.md) | applications without keys, their grants and approvals; agents with their own identity |
| [evolution.md](spec/evolution.md) | the frozen base; anything new named by hash; the protocol record |

6. [model/](model/): the authority rules as a checked logic program, which
   is normative for which identity and space entries are valid, with a
   checker, scenarios for every review finding, and an adversarial fuzzer.
   See [model/README.md](model/README.md).
7. [interface.md](interface.md): the local interface between a node and the
   programs on its device that drive it, such as a person's window, whose
   behaviour is in [clients.md](clients.md). Normative for both sides, so
   that any window works with any node; versioned by its `api` number, and
   not part of the frozen base.
8. [implementing.md](implementing.md): notes to implementers. Not
   normative: ways to build a node, never what a node must do.
9. [later.md](later.md): designed for, not yet specified.
10. [basics/](basics/README.md): applications the authors endorse and build
    into their own software first, such as mail and the sound of a call.
    Not normative, and under the same rules as anyone's application.

## The five concepts

| | |
|---|---|
| **Identity** | who you are: a log of which devices speak for you and who can recover you |
| **Space** | where shared things live: encrypted, merged, replicated |
| **Blob** | content: encrypted chunks; a reference is also the key |
| **Link** | how devices talk: roaming, prioritized, silent to strangers |
| **Host** | an always-on device that helps: mailbox, introductions, relay, storage |

## First milestone

One person, several devices, a folder that is the same everywhere, with
history and conflict copies. That needs encoding, crypto, identity, spaces,
state, blobs, sync, link, pairing, local discovery, and one host. It must
replace a real rsync job before anything else is built. Guardians can wait
for the milestone after, but an identity without them is frozen, not
recovered, if its phrase is stolen; the first build should say so.

## Relationship to earlier work

This replaces the drafts in `../tools`. It keeps their principles and several
of their mechanisms, and departs from them in the places listed in
[decisions.md](decisions.md).

## License

The specification text is licensed under
[Creative Commons Attribution 4.0](LICENSE) (CC BY 4.0). Code in this
repository, such as `model/`, is licensed under either of
[Apache License, Version 2.0](LICENSE-APACHE) or [MIT license](LICENSE-MIT),
at your option. See [CONTRIBUTING.md](CONTRIBUTING.md).
