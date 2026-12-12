package id.sndirian.cgat.shared.ui.blocked

import androidx.compose.animation.core.Animatable
import androidx.compose.animation.core.AnimationVector1D
import androidx.compose.animation.core.LinearEasing
import androidx.compose.animation.core.tween
import androidx.compose.foundation.Canvas
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Scaffold
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.rememberUpdatedState
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.runtime.setValue
import androidx.compose.runtime.snapshotFlow
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.geometry.CornerRadius
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.geometry.Size
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.StrokeCap
import androidx.compose.ui.graphics.drawscope.Stroke
import androidx.compose.ui.graphics.drawscope.rotate
import androidx.compose.ui.graphics.graphicsLayer
import androidx.compose.ui.graphics.lerp
import androidx.compose.ui.platform.LocalLayoutDirection
import androidx.compose.ui.semantics.heading
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.tooling.preview.Preview
import androidx.compose.ui.unit.dp
import cgat.shared.generated.resources.Res
import cgat.shared.generated.resources.action_close
import cgat.shared.generated.resources.blocked_broken_xn_body
import cgat.shared.generated.resources.blocked_dont_forward
import cgat.shared.generated.resources.blocked_title
import cgat.shared.generated.resources.checked_on_phone
import cgat.shared.generated.resources.severity_danger
import id.sndirian.cgat.shared.ui.components.FilledActionButton
import id.sndirian.cgat.shared.ui.components.VerdictLayout
import id.sndirian.cgat.shared.ui.components.verdictContent
import id.sndirian.cgat.shared.ui.theme.CgatTheme
import id.sndirian.cgat.shared.ui.theme.LocalReduceMotion
import id.sndirian.cgat.shared.ui.theme.Motion
import id.sndirian.cgat.shared.ui.theme.Palang
import kotlinx.coroutines.delay
import kotlinx.coroutines.flow.first
import kotlinx.coroutines.launch
import kotlinx.coroutines.withTimeoutOrNull
import org.jetbrains.compose.resources.stringResource

/**
 * The block screen for a host with a broken `xn--` label (TEST-3), the redesign's "Alamat rusak" variant.
 * Nothing on it opens or copies the link (SEC-3). Everything is tappable at frame 1: the parts rise in by the
 * motion spec's stagger, the title on the first frame, and the whole entry is over in 320 ms.
 * [onSignSettled] runs once when the sign lands; the host plays the reject haptic there.
 * [signCanPlay] turns true when the window has finished appearing; the sign waits for it, at most a second.
 * shortcut: no address yet, since only an address the engine returned may be drawn (UI-18);
 * both forms come with the engine's reply format (RUST-3).
 */
@Composable
fun BlockedScreen(onClose: () -> Unit, onSignSettled: () -> Unit = {}, signCanPlay: () -> Boolean = { true }) {
    val entry = rememberEntryClock()
    Scaffold(containerColor = Palang.Block, contentColor = Color.White) { insets ->
        VerdictLayout(
            insets = insets,
            dividerColor = Palang.BlockMuted.copy(alpha = 0.4f),
            modifier = Modifier.padding(top = insets.calculateTopPadding()),
            body = {
                Column(
                    modifier = Modifier.verdictContent(insets, LocalLayoutDirection.current).padding(vertical = 24.dp),
                    verticalArrangement = Arrangement.spacedBy(24.dp),
                ) {
                    Column(verticalArrangement = Arrangement.spacedBy(12.dp)) {
                        // The sign and the title arrive together, so the warning reads at once.
                        Row(
                            modifier = Modifier.entry(entry, 0),
                            verticalAlignment = Alignment.CenterVertically,
                            horizontalArrangement = Arrangement.spacedBy(12.dp),
                        ) {
                            PalangSign(signCanPlay, onSignSettled)
                            Text(
                                text = stringResource(Res.string.severity_danger),
                                style = MaterialTheme.typography.labelMedium,
                                color = Palang.BlockMuted,
                            )
                        }
                        Text(
                            text = stringResource(Res.string.blocked_title),
                            modifier = Modifier.entry(entry, 0).semantics { heading() },
                            style = MaterialTheme.typography.headlineLarge,
                        )
                        Text(
                            text = stringResource(Res.string.blocked_broken_xn_body),
                            modifier = Modifier.entry(entry, 1),
                            style = MaterialTheme.typography.bodyLarge,
                            color = Palang.BlockMuted,
                        )
                    }
                    Text(
                        text = stringResource(Res.string.blocked_dont_forward),
                        modifier = Modifier.entry(entry, 2),
                        style = MaterialTheme.typography.titleSmall,
                    )
                }
            },
            actions = {
                FilledActionButton(
                    text = stringResource(Res.string.action_close),
                    onClick = onClose,
                    modifier = Modifier.entry(entry, 3),
                    container = Color.White,
                    content = Palang.Block,
                )
                Row(
                    modifier = Modifier.fillMaxWidth().entry(entry, 3),
                    horizontalArrangement = Arrangement.spacedBy(6.dp, Alignment.CenterHorizontally),
                    verticalAlignment = Alignment.CenterVertically,
                ) {
                    LogoMark(Palang.BlockMuted, Modifier.size(18.dp, 16.dp))
                    Text(
                        text = stringResource(Res.string.checked_on_phone),
                        style = MaterialTheme.typography.bodySmall,
                        color = Palang.BlockMuted,
                    )
                }
            },
        )
    }
}

private const val ENTRY_STEP = 40f
private const val ENTRY_PART = 200f
private const val ENTRY_END = 3 * ENTRY_STEP + ENTRY_PART // the last part, the buttons, lands at 320 ms

/** One clock for the whole entry, played once per screen; drawn final after a rotation or with animations removed. */
@Composable
private fun rememberEntryClock(): Animatable<Float, AnimationVector1D> {
    var played by rememberSaveable { mutableStateOf(false) }
    val reduce = LocalReduceMotion.current
    val clock = remember { Animatable(if (played || reduce) ENTRY_END else 0f) }
    LaunchedEffect(Unit) {
        if (played) return@LaunchedEffect
        played = true
        clock.animateTo(ENTRY_END, tween(ENTRY_END.toInt(), easing = LinearEasing))
    }
    return clock
}

/** Part [index] rises 8dp and fades in over 200 ms, starting index × 40 ms in. Read at draw time, so no recomposition. */
private fun Modifier.entry(clock: Animatable<Float, AnimationVector1D>, index: Int) = graphicsLayer {
    val p = Motion.EaseOut.transform(((clock.value - index * ENTRY_STEP) / ENTRY_PART).coerceIn(0f, 1f))
    alpha = p
    translationY = (1f - p) * 8.dp.toPx()
}

/**
 * "Palang turun": a white C with the gold bar beside its gap closes into a ring while the bar drops across it.
 * It plays once per screen. With animations removed, or after a rotation, it is drawn final.
 * UI-12: decorative for TalkBack, which reads the severity word and the title.
 */
@Composable
private fun PalangSign(canPlay: () -> Boolean, onSettled: () -> Unit) {
    var played by rememberSaveable { mutableStateOf(false) }
    val final = played || LocalReduceMotion.current
    val ring = remember { Animatable(if (final) 1f else 0f) }
    val bar = remember { Animatable(if (final) 1f else 0f) }
    val settled by rememberUpdatedState(onSettled)
    LaunchedEffect(Unit) {
        if (played) return@LaunchedEffect
        withTimeoutOrNull(1000) { snapshotFlow(canPlay).first { it } } // the second covers a signal that never comes
        played = true // set before moving, so a recreation mid-animation draws the sign final instead of replaying it
        if (!final) {
            launch { ring.animateTo(1f, tween(220, easing = Motion.EaseInOut)) }
            delay(60)
            bar.animateTo(1f, Motion.Settle)
        }
        settled() // the haptic stays under reduced motion: feedback, not movement
    }
    Canvas(Modifier.size(56.dp)) {
        val u = size.minDimension / 24f // drawn in the 24-unit box of the glyph set
        val stroke = 2.6f * u
        val r = 9f * u
        drawArc(
            color = Color.White,
            startAngle = 46f, // the gap is centred on the right, where the bar waits
            sweepAngle = 268f + 92f * ring.value,
            useCenter = false,
            topLeft = Offset(center.x - r, center.y - r),
            size = Size(2 * r, 2 * r),
            style = Stroke(stroke, cap = StrokeCap.Round),
        )
        val t = bar.value
        val x = center.x + 11.9f * u * (1f - t) // beside the gap at first, on the centre at the end
        val half = 7.5f * u * (0.84f + 0.16f * t)
        rotate(-45f * t, pivot = Offset(x, center.y)) {
            drawLine(
                color = lerp(Palang.GoldOnRimba, Color.White, t),
                start = Offset(x, center.y - half),
                end = Offset(x, center.y + half),
                strokeWidth = stroke,
                cap = StrokeCap.Round,
            )
        }
    }
}

/** The Cgat mark in one colour: a C with a bar beside its gap (viewBox 22 26 64 56 of the brand SVG). */
@Composable
private fun LogoMark(color: Color, modifier: Modifier) {
    Canvas(modifier) {
        val s = size.width / 64f
        val r = 20f * s
        val c = Offset((51f - 22f) * s, (54f - 26f) * s)
        drawArc(
            color = color,
            startAngle = 40f,
            sweepAngle = 280f,
            useCenter = false,
            topLeft = Offset(c.x - r, c.y - r),
            size = Size(2 * r, 2 * r),
            style = Stroke(9f * s, cap = StrokeCap.Round),
        )
        drawRoundRect(
            color = color,
            topLeft = Offset((74f - 22f) * s, (40f - 26f) * s),
            size = Size(7f * s, 28f * s),
            cornerRadius = CornerRadius(3.5f * s),
        )
    }
}

@Preview
@Composable
private fun BlockedScreenPreview() {
    CgatTheme { BlockedScreen(onClose = {}) }
}

// UI-16: the largest font on a narrow phone
@Preview(fontScale = 2f, widthDp = 320)
@Composable
private fun BlockedScreenLargeFontPreview() {
    CgatTheme { BlockedScreen(onClose = {}) }
}
