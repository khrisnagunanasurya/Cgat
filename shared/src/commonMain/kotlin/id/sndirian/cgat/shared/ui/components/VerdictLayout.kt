package id.sndirian.cgat.shared.ui.components

import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.BoxWithConstraints
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.ColumnScope
import androidx.compose.foundation.layout.PaddingValues
import androidx.compose.foundation.layout.calculateEndPadding
import androidx.compose.foundation.layout.calculateStartPadding
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.widthIn
import androidx.compose.foundation.layout.wrapContentWidth
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableIntStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.drawBehind
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.layout.onSizeChanged
import androidx.compose.ui.platform.LocalDensity
import androidx.compose.ui.platform.LocalLayoutDirection
import androidx.compose.ui.unit.LayoutDirection
import androidx.compose.ui.unit.dp

/**
 * UI-5: content at most 600dp wide and centred, clear of side bars and cutouts, with the 24dp screen margin.
 * A background drawn before this modifier stays full-bleed.
 */
fun Modifier.verdictContent(insets: PaddingValues, direction: LayoutDirection): Modifier = this
    .padding(start = insets.calculateStartPadding(direction), end = insets.calculateEndPadding(direction))
    .fillMaxWidth()
    .wrapContentWidth(Alignment.CenterHorizontally)
    .widthIn(max = 600.dp)
    .fillMaxWidth()
    .padding(horizontal = 24.dp)

/**
 * The frame of a verdict screen. The body scrolls and the actions stay pinned at the bottom, with a divider once
 * the body runs under them. When the actions would take more than half the window (split screen, landscape at a
 * large font), everything scrolls together instead, so the title is never squeezed out of view (UI-15).
 * [insets] are the Scaffold's; the body applies its own sides with [verdictContent].
 */
@Composable
fun VerdictLayout(
    insets: PaddingValues,
    dividerColor: Color,
    modifier: Modifier = Modifier,
    body: @Composable ColumnScope.() -> Unit,
    actions: @Composable ColumnScope.() -> Unit,
) {
    BoxWithConstraints(modifier.fillMaxSize()) {
        var actionsHeight by remember { mutableIntStateOf(0) }
        val pinned = with(LocalDensity.current) { actionsHeight.toDp() } <= maxHeight / 2
        val bodyScroll = rememberScrollState()
        val allScroll = rememberScrollState()
        // One tree in both modes, only the modifiers change, so nothing in the body loses its state.
        Column(if (pinned) Modifier.fillMaxSize() else Modifier.fillMaxSize().verticalScroll(allScroll)) {
            Column(if (pinned) Modifier.weight(1f).verticalScroll(bodyScroll) else Modifier, content = body)
            Column(
                modifier = Modifier
                    .onSizeChanged { actionsHeight = it.height }
                    .drawBehind {
                        if (pinned && bodyScroll.canScrollForward) {
                            drawLine(dividerColor, Offset.Zero, Offset(size.width, 0f), 1.dp.toPx())
                        }
                    }
                    .padding(bottom = insets.calculateBottomPadding())
                    .verdictContent(insets, LocalLayoutDirection.current)
                    .padding(top = 16.dp, bottom = 24.dp),
                verticalArrangement = Arrangement.spacedBy(12.dp),
                content = actions,
            )
        }
    }
}
