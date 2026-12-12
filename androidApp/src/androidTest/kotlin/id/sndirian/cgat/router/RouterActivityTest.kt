package id.sndirian.cgat.router

import android.app.Activity
import android.content.Intent
import android.net.Uri
import android.os.SystemClock
import androidx.test.ext.junit.runners.AndroidJUnit4
import androidx.test.platform.app.InstrumentationRegistry
import androidx.test.runner.lifecycle.ActivityLifecycleMonitorRegistry
import androidx.test.runner.lifecycle.Stage
import id.sndirian.cgat.main.MainActivity
import id.sndirian.cgat.verdict.EXTRA_CODE
import id.sndirian.cgat.verdict.EXTRA_LINK
import id.sndirian.cgat.verdict.VerdictActivity
import org.junit.Assert.assertEquals
import org.junit.Test
import org.junit.runner.RunWith

/** Scripted links only; nothing here is fetched (LEAK-4). */
@RunWith(AndroidJUnit4::class)
class RouterActivityTest {
    private val instrumentation = InstrumentationRegistry.getInstrumentation()

    private fun tap(link: String?): Intent =
        Intent(Intent.ACTION_VIEW, link?.let(Uri::parse))
            .setClass(instrumentation.targetContext, RouterActivity::class.java)
            .addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)

    /** Waits for a [target] that [accept]s; an earlier warning recreated late also hits the monitor. */
    private fun <T : Activity> startAndWaitFor(
        target: Class<T>,
        intent: Intent,
        accept: (Activity) -> Boolean = { true },
    ): Activity {
        val monitor = instrumentation.addMonitor(target.name, null, false)
        instrumentation.targetContext.startActivity(intent)
        val deadline = SystemClock.uptimeMillis() + 5_000
        var started: Activity? = null
        while (started == null && SystemClock.uptimeMillis() < deadline) {
            val left = maxOf(1, deadline - SystemClock.uptimeMillis()) // 0 would wait forever
            started = monitor.waitForActivityWithTimeout(left)?.takeIf(accept)
        }
        instrumentation.removeMonitor(monitor)
        return checkNotNull(started) { "${target.simpleName} did not start" }
    }

    private val Activity.link get() = intent.getStringExtra(EXTRA_LINK)

    /** The links of every warning not yet destroyed, a recreated one included. */
    private fun liveWarnings(): List<String?> {
        var links = emptyList<String?>()
        instrumentation.runOnMainSync {
            val registry = ActivityLifecycleMonitorRegistry.getInstance()
            links = Stage.entries.filter { it != Stage.DESTROYED }
                .flatMap { registry.getActivitiesInStage(it) }
                .filterIsInstance<VerdictActivity>()
                .map { it.link }
        }
        return links
    }

    @Test
    fun aTappedLinkEndsOnTheVerdictScreenWithTheEnginesCode() {
        val verdict = startAndWaitFor(VerdictActivity::class.java, tap("https://example.com/a"))
        assertEquals("https://example.com/a", verdict.link)
        assertEquals(-4, verdict.intent.getIntExtra(EXTRA_CODE, 0)) // NotChecked: the library loaded and answered
        verdict.finishAndRemoveTask()
    }

    @Test
    fun aSecondLinkReplacesAnOpenWarning() { // SEC-9
        val first = "https://example.com/first"
        val second = "https://example.com/second"
        startAndWaitFor(VerdictActivity::class.java, tap(first)) { it.link == first }
        val shown = startAndWaitFor(VerdictActivity::class.java, tap(second)) { it.link == second }
        val deadline = SystemClock.uptimeMillis() + 5_000 // the system destroys the cleared task a little later
        while (liveWarnings() != listOf(second) && SystemClock.uptimeMillis() < deadline) SystemClock.sleep(50)
        assertEquals(listOf(second), liveWarnings())
        shown.finishAndRemoveTask()
    }

    @Test
    fun aViewIntentWithNoLinkOpensHome() { // SEC-20
        startAndWaitFor(MainActivity::class.java, tap(null)).finishAndRemoveTask()
    }
}
