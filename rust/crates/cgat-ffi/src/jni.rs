//! The Android shim: copies the Java byte array and calls the core (RUST-16).

use std::ffi::c_void;
use std::panic;

use cgat_core::{ErrorCode, MAX_LINK_BYTES};
use jni_sys::{JNI_FALSE, JNI_VERSION_1_6, JNIEnv, JavaVM, jbyteArray, jint, jobject, jsize};

use crate::guard;

/// Runs once when Kotlin loads the library. The empty hook stops a panic
/// message, which can hold a link, from reaching Logcat (RUST-6).
#[unsafe(no_mangle)]
pub extern "system" fn JNI_OnLoad(_vm: *mut JavaVM, _reserved: *mut c_void) -> jint {
    guard(|| {
        panic::set_hook(Box::new(|_| {}));
        JNI_VERSION_1_6
    })
}

/// `Engine.nativeCheck(link: ByteArray): Int`.
#[unsafe(no_mangle)]
pub extern "system" fn Java_id_sndirian_cgat_engine_Engine_nativeCheck(
    env: *mut JNIEnv,
    _engine: jobject,
    link: jbyteArray,
) -> jint {
    guard(|| {
        // SAFETY: the VM calls this with its own `env` for the current thread
        // and a reference to the array that stays live for the whole call.
        unsafe { check_array(env, link) }.unwrap_or(ErrorCode::BadCall as jint)
    })
}

/// `None` when the VM handed over something unusable or raised an exception.
///
/// # Safety
/// `env` is null or the calling thread's `JNIEnv`, and `link` is null or a
/// live reference to a `byte[]`.
unsafe fn check_array(env: *mut JNIEnv, link: jbyteArray) -> Option<jint> {
    if env.is_null() || link.is_null() {
        return None;
    }
    // SAFETY: a non-null `env` points to the VM's function table.
    let table = unsafe { (*env).as_ref() }?;
    // SAFETY: `link` is a live `byte[]`, checked for null above.
    let len = unsafe { (table.GetArrayLength?)(env, link) };
    let len = usize::try_from(len).ok()?;
    if len > MAX_LINK_BYTES {
        return Some(ErrorCode::TooLong as jint);
    }
    let mut copy = [0u8; MAX_LINK_BYTES];
    // SAFETY: `len` is the array's own length and fits in `copy`.
    unsafe { (table.GetByteArrayRegion?)(env, link, 0, len as jsize, copy.as_mut_ptr().cast()) };
    // SAFETY: `env` is valid. A pending exception is left for Kotlin to throw.
    if unsafe { (table.ExceptionCheck?)(env) } != JNI_FALSE {
        return None;
    }
    Some(cgat_core::code(cgat_core::check(&copy[..len])))
}
