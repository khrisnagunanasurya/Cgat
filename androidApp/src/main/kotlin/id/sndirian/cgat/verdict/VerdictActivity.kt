package id.sndirian.cgat.verdict

import android.content.ClipData
import android.content.ClipDescription
import android.content.ClipboardManager
import android.graphics.Color
import android.os.Build
import android.os.Bundle
import android.os.PersistableBundle
import android.provider.Settings
import android.view.HapticFeedbackConstants
import androidx.activity.ComponentActivity
import androidx.activity.SystemBarStyle
import androidx.activity.compose.setContent
import androidx.activity.enableEdgeToEdge
import androidx.compose.runtime.mutableStateOf
import id.sndirian.cgat.engine.Engine
import id.sndirian.cgat.shared.ui.blocked.BlockedScreen
import id.sndirian.cgat.shared.ui.theme.CgatTheme
import id.sndirian.cgat.shared.ui.warning.WarningRoute

internal const val EXTRA_LINK = "link"
internal const val EXTRA_CODE = "code"

/** Hosts the warning screens. Not exported: only the router and the entry activities start it (SEC-1). */
class VerdictActivity : ComponentActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        val blocked = intent.getIntExtra(EXTRA_CODE, 0) == Engine.BROKEN_XN // every other code is "can't check"
        // Before setContent (UI-2). Bar icons follow the screen, not the system theme: the screens are light only.
        val bars = if (blocked) SystemBarStyle.dark(Color.TRANSPARENT) else SystemBarStyle.light(Color.TRANSPARENT, Color.TRANSPARENT)
        enableEdgeToEdge(bars, bars)
        super.onCreate(savedInstanceState)
        // LEAK-7: saved state with no retained ViewModel means the process died behind the warning.
        if (savedInstanceState != null && lastNonConfigurationInstance == null) {
            finishAndRemoveTask()
            return
        }
        viewModelStore // created now, so a rotation before the first frame still retains something
        if (Build.VERSION.SDK_INT >= 33) setRecentsScreenshotEnabled(false) // PRIV-6
        // Verdicts should appear at once; below 34 the router asks. This did not stop the cross-task fade on API 35 (doc 03).
        if (Build.VERSION.SDK_INT >= 34) overrideActivityTransition(OVERRIDE_TRANSITION_OPEN, 0, 0)
        val reduceMotion = Settings.Global.getFloat(contentResolver, Settings.Global.ANIMATOR_DURATION_SCALE, 1f) == 0f
        val link = intent.getStringExtra(EXTRA_LINK)
        setContent {
            CgatTheme(reduceMotion) {
                if (blocked) {
                    BlockedScreen(
                        onClose = ::finishAndRemoveTask,
                        onSignSettled = ::rejectTick,
                        signCanPlay = { entered.value },
                    )
                } else {
                    WarningRoute(link, ::copyLink, ::finishAndRemoveTask)
                }
            }
        }
    }

    // The window may still be fading in after the first frame; the sign waits for this.
    private val entered = mutableStateOf(false)

    override fun onEnterAnimationComplete() {
        super.onEnterAnimationComplete()
        entered.value = true
    }

    // Below API 30 Android swaps REJECT for a long-press buzz, so older phones get none.
    private fun rejectTick() {
        if (Build.VERSION.SDK_INT >= 30) window.decorView.performHapticFeedback(HapticFeedbackConstants.REJECT)
    }

    private fun copyLink(link: String) {
        val clip = ClipData.newPlainText("link", link)
        if (Build.VERSION.SDK_INT >= 33) { // PRIV-9: hides the preview, protects nothing
            clip.description.extras =
                PersistableBundle().apply { putBoolean(ClipDescription.EXTRA_IS_SENSITIVE, true) }
        }
        getSystemService(ClipboardManager::class.java).setPrimaryClip(clip)
    }
}
