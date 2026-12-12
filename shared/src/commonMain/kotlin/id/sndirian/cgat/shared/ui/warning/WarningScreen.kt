package id.sndirian.cgat.shared.ui.warning

import androidx.compose.animation.AnimatedContent
import androidx.compose.animation.SizeTransform
import androidx.compose.animation.animateColorAsState
import androidx.compose.animation.core.Animatable
import androidx.compose.animation.core.tween
import androidx.compose.animation.fadeIn
import androidx.compose.animation.fadeOut
import androidx.compose.animation.slideInVertically
import androidx.compose.animation.slideOutVertically
import androidx.compose.animation.togetherWith
import androidx.compose.foundation.Canvas
import androidx.compose.foundation.Image
import androidx.compose.foundation.background
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.width
import androidx.compose.material3.Icon
import androidx.compose.material3.LocalContentColor
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Scaffold
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableIntStateOf
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.Path
import androidx.compose.ui.graphics.PathMeasure
import androidx.compose.ui.graphics.SolidColor
import androidx.compose.ui.graphics.StrokeCap
import androidx.compose.ui.graphics.StrokeJoin
import androidx.compose.ui.graphics.drawscope.Stroke
import androidx.compose.ui.graphics.vector.ImageVector
import androidx.compose.ui.graphics.vector.addPathNodes
import androidx.compose.ui.platform.LocalDensity
import androidx.compose.ui.platform.LocalLayoutDirection
import androidx.compose.ui.semantics.LiveRegionMode
import androidx.compose.ui.semantics.clearAndSetSemantics
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.heading
import androidx.compose.ui.semantics.liveRegion
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.tooling.preview.Preview
import androidx.compose.ui.unit.dp
import androidx.lifecycle.viewmodel.compose.viewModel
import cgat.shared.generated.resources.Res
import cgat.shared.generated.resources.action_dont_open
import cgat.shared.generated.resources.severity_caution
import cgat.shared.generated.resources.warning_cant_check_advice
import cgat.shared.generated.resources.warning_cant_check_body
import cgat.shared.generated.resources.warning_cant_check_title
import cgat.shared.generated.resources.warning_copy_link
import cgat.shared.generated.resources.warning_link_copied
import id.sndirian.cgat.shared.ui.components.FilledActionButton
import id.sndirian.cgat.shared.ui.components.OutlinedActionButton
import id.sndirian.cgat.shared.ui.components.VerdictLayout
import id.sndirian.cgat.shared.ui.components.verdictContent
import id.sndirian.cgat.shared.ui.theme.CgatTheme
import id.sndirian.cgat.shared.ui.theme.LocalReduceMotion
import id.sndirian.cgat.shared.ui.theme.Motion
import id.sndirian.cgat.shared.ui.theme.Palang
import kotlinx.coroutines.delay
import org.jetbrains.compose.resources.stringResource

/** Owns the ViewModel (ARCH-9). [link] is read once; after a rotation the ViewModel's copy is used. */
@Composable
fun WarningRoute(link: String?, copyLink: (String) -> Unit, onClose: () -> Unit) {
    val held = viewModel { WarningViewModel(link) }.link
    WarningScreen(onCopyLink = held?.let { { copyLink(it) } }, onClose = onClose)
}

/**
 * The "can't check" warning (SEC-20). It shows no address: only an address the engine returned may be drawn (UI-18).
 * [onCopyLink] is null when there is no link to copy. There is no "Open anyway" of any kind (SEC-3).
 */
@Composable
fun WarningScreen(onCopyLink: (() -> Unit)?, onClose: () -> Unit) {
    Scaffold(containerColor = Palang.Paper) { insets ->
        val direction = LocalLayoutDirection.current
        Column(Modifier.fillMaxSize()) {
            // The header colour runs up under the status bar; the header itself scrolls with the text (UI-15).
            Spacer(Modifier.fillMaxWidth().height(insets.calculateTopPadding()).background(Palang.SusContainer))
            VerdictLayout(
                insets = insets,
                dividerColor = MaterialTheme.colorScheme.outlineVariant,
                modifier = Modifier.weight(1f),
                body = {
                    Column(
                        modifier = Modifier
                            .fillMaxWidth()
                            .background(Palang.SusContainer)
                            .verdictContent(insets, direction)
                            .padding(vertical = 24.dp),
                        verticalArrangement = Arrangement.spacedBy(12.dp),
                    ) {
                        Row(
                            verticalAlignment = Alignment.CenterVertically,
                            horizontalArrangement = Arrangement.spacedBy(8.dp),
                        ) {
                            Image(CautionGlyph, contentDescription = null, modifier = Modifier.size(28.dp))
                            Text(
                                text = stringResource(Res.string.severity_caution),
                                style = MaterialTheme.typography.labelMedium,
                                color = Palang.Sus,
                            )
                        }
                        Row(horizontalArrangement = Arrangement.spacedBy(12.dp)) {
                            Image(CantReadGlyph, contentDescription = null, modifier = Modifier.padding(top = 4.dp).size(32.dp))
                            Text(
                                text = stringResource(Res.string.warning_cant_check_title),
                                modifier = Modifier.semantics { heading() },
                                style = MaterialTheme.typography.headlineLarge,
                            )
                        }
                        Text(
                            text = stringResource(Res.string.warning_cant_check_body),
                            style = MaterialTheme.typography.bodyLarge,
                            color = Palang.OnSusContainer,
                        )
                    }
                    if (onCopyLink != null) {
                        Text(
                            text = stringResource(Res.string.warning_cant_check_advice),
                            modifier = Modifier.verdictContent(insets, direction).padding(vertical = 24.dp),
                            style = MaterialTheme.typography.titleSmall,
                        )
                    }
                },
                actions = {
                    FilledActionButton(text = stringResource(Res.string.action_dont_open), onClick = onClose)
                    if (onCopyLink != null) CopyLinkButton(onCopyLink)
                },
            )
        }
    }
}

/**
 * "Salin link" reads "Link disalin" for 2 seconds after each tap, instead of a toast. The motion spec's morph:
 * the old label leaves upward as the new one rises in, the button turns rimba green and the tick draws itself.
 */
@Composable
private fun CopyLinkButton(onCopyLink: () -> Unit) {
    var taps by remember { mutableIntStateOf(0) }
    var copied by rememberSaveable { mutableStateOf(false) } // a rotation inside the 2 seconds keeps the label
    LaunchedEffect(taps, copied) { // a new tap restarts the 2 seconds
        if (copied) {
            delay(2000)
            copied = false
        }
    }
    val tint = tween<Color>(200, easing = Motion.EaseOut)
    val done = MaterialTheme.colorScheme.primaryContainer
    val container by animateColorAsState(if (copied) done else Color.White, tint, label = "copyContainer")
    val border by animateColorAsState(if (copied) done else Palang.Outline, tint, label = "copyBorder")
    val label = stringResource(if (copied) Res.string.warning_link_copied else Res.string.warning_copy_link)
    // With animations removed the labels only cross-fade (and Android then runs that at zero length).
    val shift = if (LocalReduceMotion.current) 0 else with(LocalDensity.current) { 12.dp.roundToPx() }
    OutlinedActionButton(
        onClick = { onCopyLink(); copied = true; taps++ },
        container = container,
        border = border,
    ) {
        AnimatedContent(
            targetState = copied,
            // One node that keeps its place, so TalkBack reads the new label once (polite) instead of two texts.
            modifier = Modifier.clearAndSetSemantics { contentDescription = label; liveRegion = LiveRegionMode.Polite },
            transitionSpec = {
                val rise = if (targetState) shift else -shift // to "copied": up and in; back: down and in
                (fadeIn(tween(150, easing = Motion.EaseOut)) + slideInVertically(tween(200, easing = Motion.EaseOut)) { rise }) togetherWith
                    (fadeOut(tween(150, easing = Motion.EaseOut)) + slideOutVertically(tween(200, easing = Motion.EaseOut)) { -rise }) using
                    SizeTransform(clip = false)
            },
            contentAlignment = Alignment.Center,
            label = "copyLabel",
        ) { isCopied ->
            Row(verticalAlignment = Alignment.CenterVertically) {
                if (isCopied) DrawnTick() else Icon(CopyIcon, contentDescription = null, modifier = Modifier.size(24.dp))
                Spacer(Modifier.width(8.dp))
                Text(stringResource(if (isCopied) Res.string.warning_link_copied else Res.string.warning_copy_link))
            }
        }
    }
}

/** The tick draws itself in 250 ms, 100 ms after the label starts moving; drawn whole with animations removed. */
@Composable
private fun DrawnTick() {
    val color = LocalContentColor.current
    val drawn = remember { Animatable(0f) }
    val reduce = LocalReduceMotion.current
    LaunchedEffect(Unit) {
        if (reduce) drawn.snapTo(1f) else drawn.animateTo(1f, tween(250, delayMillis = 100, easing = Motion.EaseOut))
    }
    Canvas(Modifier.size(24.dp)) {
        val u = size.width / 24f
        val tick = Path().apply { moveTo(5f * u, 12.5f * u); lineTo(9.5f * u, 17f * u); lineTo(19f * u, 7.5f * u) }
        val part = Path()
        PathMeasure().apply { setPath(tick, false); getSegment(0f, length * drawn.value, part, true) }
        drawPath(part, color, style = Stroke(2.6f * u, cap = StrokeCap.Round, join = StrokeJoin.Round))
    }
}

// Glyphs from the redesign's glyph set, 24-unit viewBox, SVG path data as drawn on the canvas.
private fun glyph(paths: ImageVector.Builder.() -> Unit) =
    ImageVector.Builder(defaultWidth = 24.dp, defaultHeight = 24.dp, viewportWidth = 24f, viewportHeight = 24f)
        .apply(paths)
        .build()

private fun ImageVector.Builder.fill(d: String, color: Color) = addPath(addPathNodes(d), fill = SolidColor(color))

private fun ImageVector.Builder.stroke(d: String, color: Color, width: Float) = addPath(
    addPathNodes(d),
    stroke = SolidColor(color),
    strokeLineWidth = width,
    strokeLineCap = StrokeCap.Round,
    strokeLineJoin = StrokeJoin.Round,
)

private fun circle(cx: Float, cy: Float, r: Float) = "M${cx - r} ${cy}a$r $r 0 1 0 ${2 * r} 0a$r $r 0 1 0 ${-2 * r} 0"

// Hati-hati: a filled triangle with "!"
private val CautionGlyph = glyph {
    addPath(
        addPathNodes("M12 3.8L21 19.6H3Z"),
        fill = SolidColor(Palang.Sus),
        stroke = SolidColor(Palang.Sus),
        strokeLineWidth = 2.4f,
        strokeLineJoin = StrokeJoin.Round,
    )
    stroke("M12 9.6v4.4", Color.White, 2.2f)
    fill(circle(12f, 17f, 1.25f), Color.White)
}

// Could not check: a ring with "?"
private val CantReadGlyph = glyph {
    stroke(circle(12f, 12f, 9.5f), Palang.Sus, 2f)
    stroke("M9.6 9.4a2.5 2.5 0 1 1 3.6 2.3c-.8.4-1.2 1-1.2 1.8v.5", Palang.Sus, 2f)
    fill(circle(12f, 17f, 1.15f), Palang.Sus)
}

// Copy, tinted by Icon with the button's content colour
private val CopyIcon = glyph {
    stroke("M11 8h6a3 3 0 0 1 3 3v6a3 3 0 0 1-3 3h-6a3 3 0 0 1-3-3v-6a3 3 0 0 1 3-3z", Color.Black, 2f)
    stroke("M16 8V6a2 2 0 0 0-2-2H6a2 2 0 0 0-2 2v8a2 2 0 0 0 2 2h2", Color.Black, 2f)
}

@Preview
@Composable
private fun WarningScreenPreview() {
    CgatTheme { WarningScreen(onCopyLink = {}, onClose = {}) }
}

// UI-16: the largest font on a narrow phone
@Preview(fontScale = 2f, widthDp = 320)
@Composable
private fun WarningScreenLargeFontPreview() {
    CgatTheme { WarningScreen(onCopyLink = {}, onClose = {}) }
}

@Preview
@Composable
private fun WarningScreenNoLinkPreview() {
    CgatTheme { WarningScreen(onCopyLink = null, onClose = {}) }
}
