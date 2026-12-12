//! The C API called from Rust, the way a C caller would (STRUCT-10).

use std::ptr;

use cgat_core::{ErrorCode, MAX_LINK_BYTES};
use cgat_engine::capi::cgat_check;

fn check(link: &[u8]) -> i32 {
    // SAFETY: the pointer and the length come from one live slice.
    unsafe { cgat_check(link.as_ptr(), link.len()) }
}

#[test]
fn a_null_pointer_is_a_bad_call() {
    // SAFETY: null is allowed, and the length is never read.
    assert_eq!(
        unsafe { cgat_check(ptr::null(), 12) },
        ErrorCode::BadCall as i32
    );
}

#[test]
fn an_empty_link_is_refused() {
    assert_eq!(check(b""), ErrorCode::Empty as i32);
}

#[test]
fn a_length_over_the_cap_is_refused_before_any_byte_is_read() {
    let one_byte = *b"a";
    // SAFETY: the claimed length is over the cap, so no byte is read.
    let code = unsafe { cgat_check(one_byte.as_ptr(), usize::MAX) };
    assert_eq!(code, ErrorCode::TooLong as i32);
    assert_eq!(
        check(&vec![b'a'; MAX_LINK_BYTES + 1]),
        ErrorCode::TooLong as i32
    );
}

#[test]
fn a_readable_link_reaches_the_core() {
    assert_eq!(check(b"https://contoh.id/"), ErrorCode::NotChecked as i32);
}
