//! The link checks. This file is the public API; each step a link passes
//! through has its own module (STRUCT-9).
#![forbid(unsafe_code)]

mod parse;

/// Longest link the engine reads, in bytes. SEC-2 owns the number.
pub const MAX_LINK_BYTES: usize = 8 * 1024;

/// Why a link got no verdict. The numbers cross the C API, so they never
/// change and are never reused (RUST-3).
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
#[repr(i32)]
pub enum ErrorCode {
    Empty = -1,
    TooLong = -2,
    NotUtf8 = -3,
    /// The link is an http or https URL, and the checks behind the parse are not built yet.
    NotChecked = -4,
    /// The engine panicked. Set by `cgat-ffi`, never by this crate.
    Panic = -5,
    /// The caller broke the C API's contract. Set by `cgat-ffi`.
    BadCall = -6,
    /// The WHATWG parser cannot read the link. The plan calls it suspicious.
    NotUrl = -7,
    /// The link parses with a scheme other than http or https, which the
    /// engine refuses before any check.
    NotWeb = -8,
}

/// A verdict on a link. The numbers cross the C API beside the negative
/// error codes, so they never change and are never reused (RUST-3).
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
#[repr(i32)]
pub enum Verdict {
    /// Blocked: the host has an `xn--` label that is not valid Punycode or
    /// IDNA, which no real site has (TEST-3).
    BrokenXn = 1,
}

/// Checks one link. Until the checks land, every link that parses ends in
/// `NotChecked`, which the app shows as "can't check".
pub fn check(link: &[u8]) -> Result<Verdict, ErrorCode> {
    match parse::read(link) {
        Ok(_) => Err(ErrorCode::NotChecked),
        Err(ErrorCode::NotUrl) if parse::has_broken_xn_host(link) => Ok(Verdict::BrokenXn),
        Err(code) => Err(code),
    }
}

/// The number for the C API: a verdict, or a negative error code.
pub fn code(result: Result<Verdict, ErrorCode>) -> i32 {
    match result {
        Ok(verdict) => verdict as i32,
        Err(code) => code as i32,
    }
}

/// The address the browser receives: the link as the WHATWG parser writes
/// it, or why the engine refuses it (RUST-3).
pub fn normalise(link: &[u8]) -> Result<String, ErrorCode> {
    parse::read(link).map(String::from)
}
