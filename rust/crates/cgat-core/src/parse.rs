//! Step 1: the entry rules, then the WHATWG parse browsers use (TEST-3).

use url::{Host, ParseError, Url};

use crate::{ErrorCode, MAX_LINK_BYTES};

/// The link as an http or https URL, or why the engine refuses to read it.
/// The cap bounds every later step (RUST-7).
pub(crate) fn read(link: &[u8]) -> Result<Url, ErrorCode> {
    if link.is_empty() {
        return Err(ErrorCode::Empty);
    }
    if link.len() > MAX_LINK_BYTES {
        return Err(ErrorCode::TooLong);
    }
    let text = str::from_utf8(link).map_err(|_| ErrorCode::NotUtf8)?;
    let url = Url::parse(text).map_err(|_| ErrorCode::NotUrl)?;
    match url.scheme() {
        "http" | "https" => Ok(url),
        _ => Err(ErrorCode::NotWeb),
    }
}

/// TEST-3: an http or https link whose host is ASCII, has an
/// `xn--` label, and fails ToASCII. url 2.5.9 cannot read such a host, where
/// the URL Standard passes it through, and no real site has one.
/// Call it only after [`read`] returned `NotUrl`.
pub(crate) fn has_broken_xn_host(link: &[u8]) -> bool {
    let Ok(text) = str::from_utf8(link) else {
        return false;
    };
    // The URL Standard's own first steps: trim C0 controls and spaces, drop every tab and newline.
    let text: String = text
        .trim_matches(|c| c <= ' ')
        .chars()
        .filter(|c| !matches!(c, '\t' | '\n' | '\r'))
        .collect();
    // shortcut: reads the authority by the URL Standard's main rules only (slashes,
    // `@`, port). Drop this when a url release passes such a host through.
    let Some((scheme, rest)) = text.split_once(':') else {
        return false;
    };
    if !scheme.eq_ignore_ascii_case("http") && !scheme.eq_ignore_ascii_case("https") {
        return false;
    }
    let authority = rest
        .trim_start_matches(['/', '\\'])
        .split(['/', '\\', '?', '#'])
        .next()
        .unwrap_or_default();
    let host = authority
        .rsplit('@')
        .next()
        .and_then(|h| h.split(':').next())
        .unwrap_or_default();
    let decoded = percent_decoded(host);
    decoded.is_ascii()
        && decoded.split(|&b| b == b'.').any(|label| {
            label
                .get(..4)
                .is_some_and(|p| p.eq_ignore_ascii_case(b"xn--"))
        })
        && Host::parse(host) == Err(ParseError::IdnaError)
}

/// `%XX` decoded, as the host parser does before ToASCII; any other byte is kept.
fn percent_decoded(host: &str) -> Vec<u8> {
    let bytes = host.as_bytes();
    let hex = |i: usize| bytes.get(i).and_then(|&b| (b as char).to_digit(16));
    let mut out = Vec::with_capacity(bytes.len());
    let mut i = 0;
    while i < bytes.len() {
        match (bytes[i], hex(i + 1), hex(i + 2)) {
            (b'%', Some(high), Some(low)) => {
                out.push((high * 16 + low) as u8);
                i += 3;
            }
            (byte, _, _) => {
                out.push(byte);
                i += 1;
            }
        }
    }
    out
}
