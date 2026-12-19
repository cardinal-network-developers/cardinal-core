# Algorithm: ML-DSA-44

Status: draft. Normative. A signature algorithm of the [identity
suite](../spec/crypto.md#the-identity-suite): this document says exactly
how Cardinal uses it, and its hash is its **algorithm id**, the id an
`add_key` names and every [fingerprint](../spec/crypto.md#fingerprints)
of its keys hashes ([D200](../decisions.md#d200-each-signature-algorithm-is-a-document-named-by-its-hash)). Until the freeze, its id is
`BLAKE3("cardinal draft algorithm: ML-DSA-44")`. At the freeze it is published with
the base, and its id is the hash of this document. Devices never fetch it:
software implements it, and the hash names it. Two documents that differ in
any rule have different ids, so keys used under different rules can never
be taken for each other.

It signs as a device or admin key
([D183](../decisions.md#d183-roots-are-fixed-device-keys-are-swappable)).

## Keys and signatures

ML-DSA-44 (FIPS 204), the pure form, not HashML-DSA: a 1312-byte public
key and a 2420-byte signature. A device keeps its private key as the
32-byte seed `ξ` of `ML-DSA.KeyGen_internal`. It signs with `ML-DSA.Sign`
(FIPS 204, Algorithm 2) of `M` under `ctx`, which signs
`0 || len(ctx) || ctx || M`, and a signature counts only if
`ML-DSA.Verify` (Algorithm 3) under the same context returns true, with
every check that algorithm makes
([D183](../decisions.md#d183-roots-are-fixed-device-keys-are-swappable)).

## Weak keys

Every 1312-byte string decodes to a key, and some let anyone sign. A
public key whose `t1`, decoded, has every coefficient either 0 or 1023 is
weak: anyone can sign as it. A key of that kind signs nothing, wherever it
is named. An `add_key` that adds one is not written as its table says
([identity.md](../spec/identity.md#operations)), and a device refuses one
offered in [pairing](../spec/contact.md#pairing)
([D195](../decisions.md#d195-the-identity-suites-safeguards)).

## Sizes

| | Bytes |
|---|---|
| public key | 1312 |
| signature | 2420 |
| private key, kept as the seed `ξ` | 32 |
