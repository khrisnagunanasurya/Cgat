//! A JSON reader for the vendored WPT files, so the harness needs no
//! dependency. serde_json refuses the lone surrogates in `IdnaTestV2.json`;
//! here they become U+FFFD, which is what a browser's `new URL()` receives
//! (WebIDL USVString). Panics on anything else odd: the files are fixed.

use std::iter::Peekable;
use std::str::Chars;

pub enum Json {
    Null,
    Bool(bool),
    Str(String),
    Arr(Vec<Json>),
    Obj(Vec<(String, Json)>),
}

impl Json {
    pub fn get(&self, key: &str) -> Option<&Json> {
        match self {
            Json::Obj(fields) => fields.iter().find(|(k, _)| k == key).map(|(_, v)| v),
            _ => None,
        }
    }

    pub fn str(&self) -> Option<&str> {
        match self {
            Json::Str(s) => Some(s),
            _ => None,
        }
    }
}

pub fn parse(text: &str) -> Json {
    let mut it = text.chars().peekable();
    let value = value(&mut it);
    skip_ws(&mut it);
    assert!(it.next().is_none(), "text after the JSON value");
    value
}

type It<'a> = Peekable<Chars<'a>>;

fn skip_ws(it: &mut It) {
    while it.next_if(|c| c.is_ascii_whitespace()).is_some() {}
}

fn expect(it: &mut It, word: &str) {
    for want in word.chars() {
        assert_eq!(it.next(), Some(want), "expected {word}");
    }
}

fn value(it: &mut It) -> Json {
    skip_ws(it);
    match it.peek() {
        Some('[') => {
            it.next();
            let mut items = Vec::new();
            skip_ws(it);
            if it.next_if_eq(&']').is_none() {
                loop {
                    items.push(value(it));
                    skip_ws(it);
                    match it.next() {
                        Some(',') => {}
                        Some(']') => break,
                        c => panic!("bad array at {c:?}"),
                    }
                }
            }
            Json::Arr(items)
        }
        Some('{') => {
            it.next();
            let mut fields = Vec::new();
            skip_ws(it);
            if it.next_if_eq(&'}').is_none() {
                loop {
                    skip_ws(it);
                    let key = string(it);
                    skip_ws(it);
                    expect(it, ":");
                    fields.push((key, value(it)));
                    skip_ws(it);
                    match it.next() {
                        Some(',') => {}
                        Some('}') => break,
                        c => panic!("bad object at {c:?}"),
                    }
                }
            }
            Json::Obj(fields)
        }
        Some('"') => Json::Str(string(it)),
        Some('t') => {
            expect(it, "true");
            Json::Bool(true)
        }
        Some('f') => {
            expect(it, "false");
            Json::Bool(false)
        }
        Some('n') => {
            expect(it, "null");
            Json::Null
        }
        c => panic!("unexpected {c:?}; numbers are not in the WPT files"),
    }
}

fn string(it: &mut It) -> String {
    expect(it, "\"");
    let mut out = String::new();
    loop {
        match it.next().expect("unterminated string") {
            '"' => return out,
            '\\' => match it.next().expect("unterminated escape") {
                'u' => out.push(unicode(it)),
                'n' => out.push('\n'),
                't' => out.push('\t'),
                'r' => out.push('\r'),
                'b' => out.push('\u{8}'),
                'f' => out.push('\u{c}'),
                c @ ('"' | '\\' | '/') => out.push(c),
                c => panic!("bad escape {c:?}"),
            },
            c => out.push(c),
        }
    }
}

fn hex4(it: &mut impl Iterator<Item = char>) -> u32 {
    (0..4).fold(0, |n, _| {
        n * 16
            + it.next()
                .and_then(|c| c.to_digit(16))
                .expect("bad \\u escape")
    })
}

/// One `\uXXXX` (the `\u` already read), joined with a following low
/// surrogate when there is one.
fn unicode(it: &mut It) -> char {
    let first = hex4(it);
    if (0xD800..0xDC00).contains(&first) {
        let mut ahead = it.clone();
        if ahead.next() == Some('\\') && ahead.next() == Some('u') {
            let low = hex4(&mut ahead);
            if (0xDC00..0xE000).contains(&low) {
                *it = ahead;
                return char::from_u32(0x10000 + ((first - 0xD800) << 10) + (low - 0xDC00))
                    .expect("a surrogate pair is a valid char");
            }
        }
    }
    char::from_u32(first).unwrap_or('\u{FFFD}')
}

#[test]
fn the_reader_handles_escapes_and_lone_surrogates() {
    let v = parse(r#"[{"a": "x\u00e9\ud83d\ude00\ud800\"", "b": null, "c": true}, "s"]"#);
    let Json::Arr(items) = v else { panic!() };
    assert_eq!(
        items[0].get("a").and_then(Json::str),
        Some("xé😀\u{FFFD}\"")
    );
    assert!(matches!(items[0].get("b"), Some(Json::Null)));
    assert!(matches!(items[0].get("c"), Some(Json::Bool(true))));
    assert_eq!(items[1].str(), Some("s"));
}
