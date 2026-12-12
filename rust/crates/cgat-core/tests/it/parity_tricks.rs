//! TEST-3: our own trick links in `parser.tsv`, by the same comparison as the
//! WPT files.

use crate::corpus;
use crate::parity_wpt::{Tally, Want};

#[test]
fn parser_tsv() {
    let mut tally = Tally::default();
    for row in corpus::rows("parser.tsv") {
        let want = match row["expect_engine"].as_str() {
            "check" => Want::Href(row["expect_href"].clone()),
            "refuse" => Want::NotWeb,
            "suspicious" => Want::Unreadable,
            other => panic!("{}: unknown expect_engine {other:?}", row["id"]),
        };
        tally.compare(&row["id"], &row["input"], want, &row["expect_host"]);
    }
    tally.finish("parser.tsv", 0, 14);
}
