package id.sndirian.cgat.engine

/**
 * The native link checker. First use loads the library, and a failed load throws
 * to the caller, which shows "can't check" (RUST-14, SEC-20).
 */
object Engine {
    // The same numbers as cgat-core: MAX_LINK_BYTES (SEC-2 owns it) and ErrorCode.
    private const val MAX_LINK_BYTES = 8 * 1024
    private const val EMPTY = -1
    private const val TOO_LONG = -2
    private const val NOT_UTF8 = -3

    /** cgat-core's Verdict::BrokenXn: the host has a broken `xn--` label, and the link is blocked (TEST-3). */
    const val BROKEN_XN = 1

    init {
        System.loadLibrary("cgat_engine")
    }

    /** The engine's code for [link]: a verdict such as [BROKEN_XN], or a negative code that means "no verdict". */
    fun check(link: String): Int {
        if (link.isEmpty()) return EMPTY
        // A lone surrogate would become '?', a URL delimiter, where a browser reads U+FFFD: refuse it instead.
        val bytes = try {
            link.encodeToByteArray(throwOnInvalidSequence = true)
        } catch (_: CharacterCodingException) {
            return NOT_UTF8
        }
        if (bytes.size > MAX_LINK_BYTES) return TOO_LONG
        return nativeCheck(bytes)
    }

    private external fun nativeCheck(link: ByteArray): Int
}
