package id.sndirian.cgat.router

import android.app.Activity
import android.content.Intent
import android.os.Build
import android.os.Bundle
import id.sndirian.cgat.engine.Engine
import id.sndirian.cgat.main.MainActivity
import id.sndirian.cgat.verdict.EXTRA_CODE
import id.sndirian.cgat.verdict.EXTRA_LINK
import id.sndirian.cgat.verdict.VerdictActivity

/** Receives a tapped link. A plain Activity: nothing from Compose loads before the hand-off (ARCH-1). */
class RouterActivity : Activity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        try {
            route(intent)
        } finally {
            finish() // SEC-9
        }
    }

    // Defence only: a standard-mode activity that finishes in onCreate should never get this (SEC-2).
    override fun onNewIntent(intent: Intent) {
        super.onNewIntent(intent)
        setIntent(intent)
        try {
            route(intent)
        } finally {
            finish()
        }
    }

    private fun route(incoming: Intent) {
        var link: String? = null
        try {
            if (incoming.action == Intent.ACTION_VIEW) link = incoming.dataString // the only field read (SEC-2)
            // A lambda, not Engine::check, which would load the library before routeFor can catch a failed load.
            when (val route = routeFor(incoming.action, link) { Engine.check(it) }) {
                Route.Home -> startActivity(
                    // MainActivity's own action and category, so strict intent matching accepts it (SEC-13)
                    Intent(Intent.ACTION_MAIN)
                        .addCategory(Intent.CATEGORY_LAUNCHER)
                        .setClass(this, MainActivity::class.java)
                        .addFlags(Intent.FLAG_ACTIVITY_NEW_TASK),
                )
                is Route.Verdict -> showVerdict(route.code, route.link)
            }
        } catch (_: Throwable) { // SEC-20: whatever routeFor does not catch, such as a refused start
            showVerdict(CANT_CHECK, link)
        }
    }

    private fun showVerdict(code: Int, link: String?) {
        startActivity(
            Intent(this, VerdictActivity::class.java)
                .addFlags(Intent.FLAG_ACTIVITY_NEW_TASK or Intent.FLAG_ACTIVITY_CLEAR_TASK) // SEC-9: the newest link wins
                .putExtra(EXTRA_CODE, code)
                .putExtra(EXTRA_LINK, link), // the one link extra, never setData (PRIV-1)
        )
        // Verdicts should appear at once, with no open animation. API 34+ is VerdictActivity's job.
        @Suppress("DEPRECATION")
        if (Build.VERSION.SDK_INT < 34) overridePendingTransition(0, 0)
    }
}
