//! TEST-3: the engine reads a link as browsers do. The cases are the vendored
//! WPT files, run by WPT's own rules (`url/url-constructor.any.js`,
//! `toascii.window.js` and `IdnaTestV2.any.js` at 7171919f) through the
//! engine: an http or https URL must normalise to WPT's href, another scheme
//! is refused, and what browsers fail the engine cannot read.

use cgat_core::{ErrorCode, Verdict, check, normalise};

use crate::corpus;
use crate::json::{self, Json};

#[derive(Debug)]
pub enum Want {
    Href(String),
    NotWeb,
    Unreadable,
}

#[derive(Default)]
pub struct Tally {
    skipped: usize,
    deviations: usize,
    failures: Vec<String>,
}

impl Tally {
    /// `host` is the host WPT expects, used only to sort a difference into
    /// the one known class.
    pub fn compare(&mut self, label: &str, link: &str, want: Want, host: &str) {
        let got = normalise(link.as_bytes());
        let same = match (&want, &got) {
            (Want::Href(href), Ok(ours)) => href == ours,
            (Want::NotWeb, Err(ErrorCode::NotWeb)) => true,
            (Want::Unreadable, Err(ErrorCode::Empty | ErrorCode::NotUrl)) => true,
            _ => false,
        };
        if same {
        } else if !matches!(want, Want::Unreadable)
            && got == Err(ErrorCode::NotUrl)
            && invalid_xn(link, host)
        {
            // TEST-3: the engine blocks an http or https link of the class
            // instead of reading it; another scheme (`file://xn--/p`) stays refused.
            if matches!(want, Want::NotWeb) || check(link.as_bytes()) == Ok(Verdict::BrokenXn) {
                self.deviations += 1;
            } else {
                self.failures
                    .push(format!("{label}: an invalid xn-- host that is not blocked"));
            }
        } else {
            self.failures
                .push(format!("{label}: want {want:?}, got {got:?}"));
        }
    }

    /// Fails on any difference outside the known class, and when the number
    /// skipped or the size of that class moves, so neither changes silently.
    pub fn finish(self, file: &str, skipped: usize, deviations: usize) {
        assert!(
            self.failures.is_empty(),
            "{file}: {} cases differ from the browsers:\n{}",
            self.failures.len(),
            self.failures.join("\n")
        );
        assert_eq!(
            (self.skipped, self.deviations),
            (skipped, deviations),
            "{file}: (skipped, invalid xn-- deviations) changed"
        );
    }
}

/// The one known difference (doc 12, TEST-3): an all-ASCII host with an
/// `xn--` label that is not valid Punycode. The URL Standard passes an ASCII
/// host through lowercased; url 2.5.9, like Node, cannot read it, and the
/// engine blocks the link instead (TEST-3). The expected host is always
/// ASCII, so the input must hold it as typed (lowercased): a valid IDN read
/// from non-ASCII input, such as `faß.de`, stays a failure.
fn invalid_xn(link: &str, host: &str) -> bool {
    host.split('.').any(|label| label.starts_with("xn--"))
        && link.to_ascii_lowercase().contains(host)
}

fn cases(file: &str) -> Vec<Json> {
    let text = std::fs::read_to_string(corpus::dir().join("wpt").join(file)).expect("WPT file");
    let Json::Arr(items) = json::parse(&text) else {
        panic!("{file} is not an array")
    };
    // Plain strings in the array are comments.
    items
        .into_iter()
        .filter(|c| matches!(c, Json::Obj(_)))
        .collect()
}

fn text<'a>(case: &'a Json, key: &str) -> Option<&'a str> {
    case.get(key).and_then(Json::str)
}

#[test]
fn urltestdata() {
    let mut tally = Tally::default();
    for case in cases("urltestdata.json") {
        // The engine reads absolute links only.
        if text(&case, "base").is_some() {
            tally.skipped += 1;
            continue;
        }
        let input = text(&case, "input").expect("input");
        let want = if matches!(case.get("failure"), Some(Json::Bool(true))) {
            Want::Unreadable
        } else if matches!(text(&case, "protocol"), Some("http:" | "https:")) {
            Want::Href(text(&case, "href").expect("href").to_owned())
        } else {
            Want::NotWeb
        };
        let host = text(&case, "hostname").unwrap_or("");
        tally.compare(&format!("{input:?}"), input, want, host);
    }
    tally.finish("urltestdata.json", 342, 8);
}

/// A host case runs as `https://<input>/x`, as both WPT runners do.
fn host_cases(file: &str, skipped: usize, deviations: usize) {
    let mut tally = Tally::default();
    for case in cases(file) {
        let input = text(&case, "input").expect("input");
        if file == "IdnaTestV2.json" && input.is_empty() {
            // WPT: "cannot test empty string input through new URL()".
            tally.skipped += 1;
            continue;
        }
        let (want, host) = match text(&case, "output") {
            Some(out) => (Want::Href(format!("https://{out}/x")), out),
            None => (Want::Unreadable, ""),
        };
        tally.compare(
            &format!("{input:?}"),
            &format!("https://{input}/x"),
            want,
            host,
        );
    }
    tally.finish(file, skipped, deviations);
}

#[test]
fn toascii() {
    host_cases("toascii.json", 0, 7);
}

#[test]
fn idna_test_v2() {
    host_cases("IdnaTestV2.json", 1, 757);
}

#[test]
fn the_known_class_needs_an_ascii_input_host() {
    assert!(invalid_xn("https://XN--A.example/x", "xn--a.example"));
    assert!(!invalid_xn("https://faß.de/x", "xn--fa-hia.de"));
}
