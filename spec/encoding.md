# Encoding

Status: draft. Normative.

Every structure in the protocol, whether a packet frame, a log entry, a file
tree node, or an invitation, uses this one encoding. There is no second
format.

## Why a new encoding

The protocol needs three properties together: **one encoding per value**, so
hashes and signatures are reproducible; **forward compatibility**, so an old
device keeps fields it does not understand while partitioned from newer
ones; and **a definition short enough to implement from memory**. JSON fails
the first, Protobuf the first, and CBOR meets them only through a profile
larger than this whole document. A smaller format whose only possible
encodings are canonical is simpler than any profile of a larger one.

Human auditability is provided by a canonical **text rendering**, which is
defined below. It is a property of tools, not of the wire.

## Varint

An unsigned integer is written as unsigned LEB128: 7 bits per byte, least
significant group first, high bit set on every byte except the last.

- The encoding MUST be minimal: the final byte MUST NOT be `0x00` unless the
  whole varint is the single byte `0x00`.
- A varint MUST NOT exceed 9 bytes, so values are below 2^63.

## Values

Every value starts with a varint header `h`. Let `t = h & 7` (type) and
`n = h >> 3`.

| `t` | Type | `n` means | Followed by |
|---|---|---|---|
| 0 | unsigned integer | the value | nothing |
| 1 | negative integer | the value is `-1 - n` | nothing |
| 2 | bytes | length | `n` raw bytes |
| 3 | text | length in bytes | `n` bytes of valid UTF-8 |
| 4 | list | number of items | `n` values |
| 5 | record | number of fields | `n` fields |
| 6, 7 | reserved | | decoders MUST reject |

Integers therefore range from `-2^60` to `2^60 - 1`.

A **record field** is a varint key followed by a value. Keys MUST be strictly
increasing within a record. A field that is absent is omitted; there is no
null.

Booleans are unsigned integers `0` and `1`. Text is not normalized; it is
compared byte for byte.

### Canonical form

Because varints are minimal, lengths are exact, and record keys are sorted
and unique, every value has exactly one encoding. Decoders MUST reject any
input that violates these rules, including trailing bytes after the
top-level value when the context says the input is one value.

### Limits

Nesting depth MUST NOT exceed 32. Each context that carries values states
its maximum size.

Every item of a list and every field of a record takes at least one byte.
So a length or count larger than the bytes left in the input is malformed,
and a decoder MUST reject it on reading the header, before allocating
anything for the value. The input is what the context hands the decoder as
one value: a message, a file, or the contents of a bytes field that holds
an encoding. A value is read in one forward pass, and no header can make a
decoder allocate for more than the input holds.

## Kinds

The first field of every stored or transferable object is key `0`, the
**kind**. Messages on a link service also use key `0`, for the message's op
within that service; the service, named when the stream opens, says which
table applies. Core
kinds are small unsigned integers listed in the registry below, fixed by the
frozen base protocol. Every other kind is a 32-byte bytes value: the BLAKE3
hash of the document that defines it, whether an [application](profiles.md#applications-normative) or a
[protocol extension](evolution.md). Op records follow the same rule: key `0`
is a small integer defined by the base, or the 32-byte name of an extension.
No registry is needed for anything but the base, and the base never grows.

## Unknown fields

A decoder MUST accept records with keys it does not know and MUST preserve
them when it stores the record. Objects are always stored and forwarded as
their original bytes, never re-encoded from a parsed form. A device that
predates a field still syncs it intact. The exception is a record that
nothing binds, such as the wrapper of a [signed object](#signed-objects):
where a table says a record holds only its keys, a decoder MUST reject any
other.

A record means what it would mean without the keys its reader does not
know; only a [critical extension](evolution.md#critical-and-ignorable)
changes that. An op that is defined with no fields is still that op when it
carries some. A key marked reserved in a table is not written, and is read
as any unknown key is.

## Signed objects

A **signed object** is a record:

| Key | Field | Type |
|---|---|---|
| 0 | kind = 1 | uint |
| 1 | body | bytes: the canonical encoding of the inner record |
| 2 | signatures | list of signature records |

Signature record:

| Key | Field | Type |
|---|---|---|
| 1 | key | bytes(32): Ed25519 public key |
| 2 | signature | bytes(64) |

- The object **id** is `BLAKE3` of the encoding of the record
  `{1: body, 2: keys}`, where `keys` is the list of the signatures' keys,
  each a bytes(32), in order.
- Each signature is Ed25519 over the 46-byte message
  `"cardinal sig 1" || id`.
- Signatures MUST be sorted by key and keys MUST be unique.
- Every signature is over the one id, and the id covers every key. So who
  signs is settled before anyone does, and a signature added afterwards
  makes another object.
- A signed object and a signature record hold only the keys in these
  tables. Neither the id nor a signature covers anything else in them, so
  anyone could add to them or change it: a decoder MUST reject one that
  holds any other key. What an extension adds goes in the body.
- An object with a signature that does not verify is not that object, and
  a device that can check it rejects it.

**An id says what was signed, and by whom.** The same body signed by another
key is another object, with another id. So nobody can put their own
signature in place of an author's and pass the result off as the same
object, and whatever is said of an id is said of one signer.

The signature bytes are not in the id. A key's holder can sign one message
more than once and get different bytes each time; nobody else can
([crypto.md](crypto.md#signature-verification)). Two objects with one id
therefore differ only in those bytes, were both signed by the key the id
names, and mean the same.

## Text rendering

The canonical text form is used for audit tools, examples, and test vectors.

```
value   = uint | neg | bytes | text | list | record
uint    = digits                         ; 42
neg     = "-" digits                     ; -5
bytes   = "h'" hexdigits "'"             ; h'00ff', lowercase
text    = '"' *char '"'                  ; "hi\n"
list    = "[" [value *(", " value)] "]"
record  = "{" [field *(", " field)] "}"
field   = digits ": " value              ; {0: 3, 1: "x"}
```

Text is written between double quotes, each character as itself in UTF-8,
except:

| Character | Written |
|---|---|
| `"` | `\"` |
| `\` | `\\` |
| line feed, U+000A | `\n` |
| any other control character: U+0000 to U+001F, U+007F to U+009F | `\u{` its code point in lowercase hex, without leading zeros, `}`: `\u{9}` for a tab, `\u{7f}` |

So every text value has one rendering.

A tool that knows the schema MAY show field names instead of keys
(`{kind: 3, name: "x"}`). That is a display form and is never hashed.

## Registry of core kinds

| Kind | Name | Defined in |
|---|---|---|
| 1 | signed object | this document |
| 2 | identity entry | [identity.md](identity.md) |
| 3 | sealed entry | [spaces.md](spaces.md) |
| 4 | space entry | [spaces.md](spaces.md) |
| 5 | blob index | [blobs.md](blobs.md) |
| 6 | invitation | [contact.md](contact.md) |
| 7 | envelope payload | [hosts.md](hosts.md#envelopes) |
| 8 | join request | [contact.md](contact.md#when-the-inviter-is-offline) |
| 9 | host grant | [hosts.md](hosts.md#grants) |
| 10 | public address | [contact.md](contact.md#following) |
| 11 | envelope | [hosts.md](hosts.md#envelopes) |
| 12 | bundle | [sync.md](sync.md#sneakernet-and-delay-tolerant-carriage) |
| 13 | canonical state | [state.md](state.md#canonical-state) |
| 14 | application document | [profiles.md](profiles.md#applications-normative) |
| 15–63 | reserved for this specification, until the base is frozen | |

Operation records inside entries carry their own small `op` numbers, defined
in the document that defines the entry.

## Example

The record `{0: 6, 1: h'0a0b', 3: "Ana"}`:

Record header: `h = (3 << 3) | 5 = 29 = 0x1d`. Then field `0`: key `00`, value uint
6 = header `(6<<3)|0 = 48 = 0x30`. Field `1`: key `01`, bytes length 2 =
header `(2<<3)|2 = 18 = 0x12`, then `0a 0b`. Field `3`: key `03`, text
length 3 = `(3<<3)|3 = 27 = 0x1b`, then `41 6e 61`.

```
1d 00 30 01 12 0a 0b 03 1b 41 6e 61
```
