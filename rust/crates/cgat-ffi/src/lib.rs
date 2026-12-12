//! The C API over `cgat-core` and the Android JNI shim. Every `unsafe` block
//! in the engine is in this crate (RUST-17).

use std::panic::{self, UnwindSafe};

use cgat_core::ErrorCode;

pub mod capi;
#[cfg(target_os = "android")]
mod jni;

/// Runs the body of one export. A panic that left an `extern` function would
/// abort the app, so it becomes a code here (RUST-5).
fn guard(body: impl FnOnce() -> i32 + UnwindSafe) -> i32 {
    panic::catch_unwind(body).unwrap_or(ErrorCode::Panic as i32)
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn a_panic_becomes_a_code() {
        assert_eq!(
            guard(|| panic!("forced by the test")),
            ErrorCode::Panic as i32
        );
    }
}
