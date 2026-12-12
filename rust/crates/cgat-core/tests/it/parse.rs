use cgat_core::{ErrorCode, MAX_LINK_BYTES, Verdict, check, code, normalise};

use crate::corpus;

#[test]
fn an_empty_link_is_refused() {
    assert_eq!(check(b""), Err(ErrorCode::Empty));
}

#[test]
fn a_link_at_the_cap_is_read_and_one_byte_more_is_refused() {
    let mut link = b"https://example.com/".to_vec();
    link.resize(MAX_LINK_BYTES, b'a');
    assert_eq!(check(&link), Err(ErrorCode::NotChecked));
    link.push(b'a');
    assert_eq!(check(&link), Err(ErrorCode::TooLong));
}

#[test]
fn bytes_that_are_not_utf8_are_refused() {
    assert_eq!(check(b"https://example.com/\xff"), Err(ErrorCode::NotUtf8));
}

#[test]
fn text_the_parser_cannot_read_is_not_a_url() {
    assert_eq!(check(b"bukan link"), Err(ErrorCode::NotUrl));
    assert_eq!(check(b"https://"), Err(ErrorCode::NotUrl));
}

#[test]
fn schemes_other_than_http_and_https_are_refused() {
    for link in [
        "javascript:alert(1)",
        "intent://x#Intent;end",
        "file:///sdcard/a",
    ] {
        assert_eq!(check(link.as_bytes()), Err(ErrorCode::NotWeb), "{link}");
    }
}

#[test]
fn a_readable_link_has_no_verdict_yet() {
    assert_eq!(
        check("https://contoh.id/halaman".as_bytes()),
        Err(ErrorCode::NotChecked)
    );
}

#[test]
fn the_address_is_what_the_parser_writes() {
    assert_eq!(
        normalise(" HTTPS://Contoh.ID:443/a/../b ".as_bytes()),
        Ok("https://contoh.id/b".to_owned())
    );
}

#[test]
fn the_codes_keep_their_numbers() {
    let codes = [
        (ErrorCode::Empty, -1),
        (ErrorCode::TooLong, -2),
        (ErrorCode::NotUtf8, -3),
        (ErrorCode::NotChecked, -4),
        (ErrorCode::Panic, -5),
        (ErrorCode::BadCall, -6),
        (ErrorCode::NotUrl, -7),
        (ErrorCode::NotWeb, -8),
    ];
    for (error, number) in codes {
        assert_eq!(code(Err(error)), number);
    }
    assert_eq!(code(Ok(Verdict::BrokenXn)), 1);
}

/// TEST-3. The WPT and `parser.tsv` cases of the class are blocked
/// too (`parity_wpt.rs`); these rows cover how the host is found.
#[test]
fn a_host_with_a_broken_xn_label_is_blocked() {
    let blocked = [
        "https://xn--a.example.com/e2e",
        "HTTPS://XN--A.example.com/",
        "  http://www.xn--a.example.com  ",
        "https://bank.co.id:pw@xn--a.example.com:8080/p?q#f",
        r"https:\\xn--a.example.com\p",
        "https:xn--a.example.com",
        "ht\ttps:/\t/\txn--a.example.com/",
        "https://bank.co.id@\nxn--a.example.com/",
        "https://%78n--a.example.com/",
        "https://XN%2D-A.example.com/",
    ];
    for link in blocked {
        assert_eq!(check(link.as_bytes()), Ok(Verdict::BrokenXn), "{link}");
    }
    let not_blocked = [
        ("https://xn--bcher-kva.de/", Err(ErrorCode::NotChecked)),
        (
            "https://xn--a.example.com@bank.co.id/",
            Err(ErrorCode::NotChecked),
        ),
        ("https://xn--bcher-kva.de:99999/", Err(ErrorCode::NotUrl)),
        ("https://example.com:99999/xn--a", Err(ErrorCode::NotUrl)),
        ("ftp://xn--a.example.com/", Err(ErrorCode::NotUrl)),
        // not ASCII once decoded, so outside the class
        ("https://xn--a.%C3%9F/", Err(ErrorCode::NotUrl)),
    ];
    for (link, want) in not_blocked {
        assert_eq!(check(link.as_bytes()), want, "{link}");
    }
}

#[test]
fn no_legitimate_site_is_blocked() {
    for row in corpus::rows("legit.tsv") {
        assert_ne!(
            check(row["input"].as_bytes()),
            Ok(Verdict::BrokenXn),
            "{}",
            row["id"]
        );
    }
}
