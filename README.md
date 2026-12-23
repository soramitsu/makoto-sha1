# SHA-1 for existing protocol fields

This package serves two compatibility uses in Iroha. Torii's ISO 20022 bridge
computes the OCSP `byKey` responder identifier from the certificate's public
key bits. The WebSocket dependencies compute the handshake digest over the
client key text and the protocol GUID. Reserve this package for protocol
fields that already specify SHA-1. New collision-resistant designs require a
modern hash. [SHA-1 vectors](https://www.rfc-editor.org/rfc/rfc3174.html)
and [WebSocket example](https://www.rfc-editor.org/rfc/rfc6455.html#section-1.3)

Declare a local `sha1` path dependency. Call `digest` on a byte slice, or
`new`, `update` and `finalize` on successive chunks. The result is 20 bytes.
Finalizing a prefix preserves the stream. Keep the complete message below
2⁶⁴ bits.

Run from the package directory.

```sh
kamotsu test --native
cargo fetch --locked --manifest-path conformance/Cargo.toml
python3 conformance/compare.py --kamotsu "$(command -v kamotsu)"
```

After the one-time Cargo fetch, the comparison runs offline. It imports the
Makoto source package and checks 11 digest inputs against both locked Rust
versions, 0.10.7 and 0.11.0. The inputs include padding boundaries, a split
stream, a public P-256 point and the RFC WebSocket example. Outside the
arm64 macOS native target, use `test` and `--backend interpreter`.
The contracts specify the message schedule,
rounds, incremental state, padding and big-endian result. The examples
cover each public operation. The original test vectors also check the
one-block and two-block padding paths and a nonconsuming prefix read.
To rehearse the local proof and verify the release independently, run

```sh
kamotsu build --release --unreviewed
kamotsu verify --unreviewed target/release/sha1.ofuda target/release/sha1
```

The rehearsal uses the 0.1 profile. Publication requires separate
specification approval.

## Use with Kamotsu

This [Makoto](https://github.com/soramitsu/makoto) source library uses the package name `sha1`. With a matching Kamotsu toolchain on your path, run these commands from a directory for sibling checkouts.

```sh
git clone https://github.com/soramitsu/makoto-sha1.git sha1
kamotsu --package sha1 check
kamotsu --package sha1 test
```

A sibling application can import the package from its `Kamotsu.toml`.

```toml
[dependencies]
sha1 = { path = "../sha1" }
```

## License

[Apache License 2.0](LICENSE).
