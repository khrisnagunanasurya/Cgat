//! The C API. Every export runs its body inside `guard`.

use cgat_core::{ErrorCode, MAX_LINK_BYTES};

use crate::guard;

/// Checks the `len` bytes at `link` and returns the engine's code: a verdict,
/// or a negative error code.
///
/// # Safety
/// `link` is null or points to `len` readable bytes.
#[unsafe(no_mangle)]
pub unsafe extern "C" fn cgat_check(link: *const u8, len: usize) -> i32 {
    guard(|| {
        if link.is_null() {
            return ErrorCode::BadCall as i32;
        }
        // Checked before the slice exists, so an absurd length is never read.
        if len > MAX_LINK_BYTES {
            return ErrorCode::TooLong as i32;
        }
        // SAFETY: `link` is not null and the caller promises `len` readable bytes.
        let bytes = unsafe { std::slice::from_raw_parts(link, len) };
        cgat_core::code(cgat_core::check(bytes))
    })
}
