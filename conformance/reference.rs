//! Compare both versions of the SHA-1 crate locked by Iroha on public inputs.
use sha1_10::Digest as _;
use sha1_11::Digest as _;

fn emit(parts: &[&[u8]]) {
    let mut first = sha1_10::Sha1::new();
    let mut second = sha1_11::Sha1::new();
    for part in parts {
        first.update(part);
        second.update(part);
    }
    let digest = first.finalize();
    assert_eq!(&digest[..], &second.finalize()[..]);
    for byte in digest {
        print!("{byte} ");
    }
    println!();
}

fn main() {
    emit(&[b""]);
    emit(&[b"abc"]);
    for len in [55, 56, 63, 64, 65] {
        emit(&[&vec![0xa5; len]]);
    }
    let all_bytes: Vec<_> = (0..=255u8).collect();
    emit(&[&all_bytes]);
    emit(&[&[0x11; 63], &[], &[0x22; 67]]);
    // Public P-256 generator in the uncompressed point representation.
    let mut point = vec![4];
    for word in [
        0x6b17d1f2e12c4247u64,
        0xf8bce6e563a440f2,
        0x77037d812deb33a0,
        0xf4a13945d898c296,
        0x4fe342e2fe1a7f9b,
        0x8ee7eb4a7c0f9e16,
        0x2bce33576b315ece,
        0xcbb6406837bf51f5,
    ] {
        point.extend_from_slice(&word.to_be_bytes());
    }
    emit(&[&point]);
    emit(&[
        b"dGhlIHNhbXBsZSBub25jZQ==",
        b"258EAFA5-E914-47DA-95CA-C5AB0DC85B11",
    ]);
}
