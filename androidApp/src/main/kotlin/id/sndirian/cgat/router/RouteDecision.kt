package id.sndirian.cgat.router

import android.content.Intent

/** A Kotlin-side failure (SEC-20). The engine's own codes are -1 to -8 (cgat-core's ErrorCode) and its verdicts 1 and up. */
internal const val CANT_CHECK = -100

/** Plain classes on purpose: a data class would put the link in `toString` (PRIV-1). */
internal sealed interface Route {
    object Home : Route

    class Verdict(val code: Int, val link: String?) : Route
}

/**
 * Where a tap ends (SEC-20). The engine has no safe verdict yet, so no route forwards.
 * [check] is `Engine.check`; anything it throws, a missing library included, ends as [CANT_CHECK].
 */
internal fun routeFor(action: String?, link: String?, check: (String) -> Int): Route = when {
    action != Intent.ACTION_VIEW -> Route.Verdict(CANT_CHECK, null)
    link == null -> Route.Home
    else -> Route.Verdict(
        try {
            check(link)
        } catch (_: Throwable) {
            CANT_CHECK
        },
        link,
    )
}
