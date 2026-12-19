# Algorithm: root 1, SLH-DSA-SHAKE-128s and Ed25519

Status: draft. Normative. A signature algorithm of the [identity
suite](../spec/crypto.md#the-identity-suite): this document says exactly
how Cardinal uses it, and its hash is its **algorithm id**, the id an
`add_key` names and every [fingerprint](../spec/crypto.md#fingerprints)
of its keys hashes ([D200](../decisions.md#d200-each-signature-algorithm-is-a-document-named-by-its-hash)). Until the freeze, its id is
`BLAKE3("cardinal draft algorithm: root 1")`. At the freeze it is published with
the base, and its id is the hash of this document. Devices never fetch it:
software implements it, and the hash names it. Two documents that differ in
any rule have different ids, so keys used under different rules can never
be taken for each other.

It signs as an identity's root, and only there
([D183](../decisions.md#d183-roots-are-fixed-device-keys-are-swappable)).

## Keys and signatures

A **root key** is 64 bytes: the SLH-DSA-SHAKE-128s public key (32 bytes)
followed by the Ed25519 public key (32). A **root signature** is 7920
bytes: the SLH-DSA signature (7856) followed by the Ed25519 signature (64)
([D184](../decisions.md#d184-a-root-signs-twice-slh-dsa-and-ed25519)).

Both halves sign the same bytes:

```
M' = 0 || len(ctx) || ctx || M
```

the string FIPS 205's pure signing gives its internal function, `0` and
`len(ctx)` being one byte each, `ctx` the [context](../spec/crypto.md#context-strings) and
`M` the message. The SLH-DSA half is FIPS 205's `slh_sign` of `M` under
`ctx`; the Ed25519 half is Ed25519 of `M'` itself, as a message. So the
Ed25519 half is domain-separated exactly as the SLH-DSA half is.

A root signature is valid only if both halves verify: the SLH-DSA half by
`slh_verify` of `M` under `ctx`, and the Ed25519 half over `M'` as
[Signature verification](../spec/crypto.md#signature-verification) says, with the refusal
of keys of small order. One that verifies in one half only is no
signature. This is a plain AND: a forger must break both, and with a
quantum computer still needs a flaw in SLH-DSA.

**The root from the phrase.** A root's private key is 80 bytes of
`derive("root key", entropy)`: the first 48 are the three 16-byte seeds
of FIPS 205's `slh_keygen_internal`, `SK.seed`, `SK.prf` and `PK.seed`,
in that order, and the last 32 are the Ed25519 private key of RFC 8032
(section 5.1.5). The entropy is a [recovery phrase](../spec/identity.md#recovery-phrase)'s
32 bytes, or a [persona](../spec/identity.md#personas)'s
([D195](../decisions.md#d195-the-identity-suites-safeguards)).

## Weak keys

A root whose Ed25519 half is of small order signs nothing, and an
`add_key` or `recover` that names one is not written as its table says
([identity.md](../spec/identity.md#operations)). No weak SLH-DSA keys are
known: verification is hash chains to `PK.root`.

## Sizes

| | Bytes |
|---|---|
| public key | 64 |
| signature | 7920 |
