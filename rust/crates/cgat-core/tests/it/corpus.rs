//! Reads the case files in `rust/testdata/engine/` (TEST-1, TEST-2).

use std::collections::HashMap;
use std::fs;
use std::path::PathBuf;

pub fn dir() -> PathBuf {
    PathBuf::from(env!("CARGO_MANIFEST_DIR")).join("../../testdata/engine")
}

/// Every row of a `.tsv` file, keyed by column name, with `\u{XXXX}` in the
/// `input` column decoded.
pub fn rows(file: &str) -> Vec<HashMap<String, String>> {
    let text = fs::read_to_string(dir().join(file)).expect("case file");
    let mut lines = text.lines().filter(|l| !l.starts_with('#'));
    let header: Vec<&str> = lines.next().expect("column header").split('\t').collect();
    lines
        .map(|line| {
            let cells: Vec<&str> = line.split('\t').collect();
            assert_eq!(cells.len(), header.len(), "{file}: {line}");
            header
                .iter()
                .zip(cells)
                .map(|(&col, cell)| {
                    let value = if col == "input" {
                        decode(cell)
                    } else {
                        cell.to_owned()
                    };
                    (col.to_owned(), value)
                })
                .collect()
        })
        .collect()
}

/// TEST-2: `\u{HEX}` stands for that code point; any other backslash is itself.
fn decode(cell: &str) -> String {
    let mut out = String::new();
    let mut rest = cell;
    while let Some(at) = rest.find("\\u{") {
        out.push_str(&rest[..at]);
        let end = rest[at..].find('}').expect("unclosed \\u{") + at;
        let code = u32::from_str_radix(&rest[at + 3..end], 16).expect("hex code point");
        out.push(char::from_u32(code).expect("a code point the corpus can hold"));
        rest = &rest[end + 1..];
    }
    out.push_str(rest);
    out
}

#[test]
fn escapes_decode_and_plain_backslashes_stay() {
    assert_eq!(decode(r"a\u{200D}b\u{005C}u{c\x"), "a\u{200D}b\\u{c\\x");
}
