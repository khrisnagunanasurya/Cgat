package id.sndirian.cgat.shared.ui.components

import androidx.compose.animation.core.animateFloatAsState
import androidx.compose.animation.core.tween
import androidx.compose.foundation.BorderStroke
import androidx.compose.foundation.interaction.InteractionSource
import androidx.compose.foundation.interaction.MutableInteractionSource
import androidx.compose.foundation.interaction.collectIsPressedAsState
import androidx.compose.foundation.layout.RowScope
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.heightIn
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.Button
import androidx.compose.material3.ButtonDefaults
import androidx.compose.material3.OutlinedButton
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.State
import androidx.compose.runtime.getValue
import androidx.compose.runtime.remember
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.graphicsLayer
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.unit.dp
import id.sndirian.cgat.shared.ui.theme.LocalReduceMotion
import id.sndirian.cgat.shared.ui.theme.Motion
import id.sndirian.cgat.shared.ui.theme.Palang

private val ActionShape = RoundedCornerShape(16.dp)

/** M8: a pressed button settles at 0.97 in 100 ms and returns in 160 ms. With animations removed it stays still. */
@Composable
private fun pressScale(source: InteractionSource): State<Float> {
    val pressed by source.collectIsPressedAsState()
    return animateFloatAsState(
        targetValue = if (pressed && !LocalReduceMotion.current) 0.97f else 1f,
        animationSpec = tween(if (pressed) 100 else 160, easing = Motion.EaseOut),
        label = "press",
    )
}

/** The action Cgat recommends: full width, at least 56dp, the strongest element on a verdict screen. */
@Composable
fun FilledActionButton(
    text: String,
    onClick: () -> Unit,
    modifier: Modifier = Modifier,
    container: Color = Palang.Ink,
    content: Color = Color.White,
) {
    val source = remember { MutableInteractionSource() }
    val scale by pressScale(source)
    Button(
        onClick = onClick,
        modifier = modifier
            .fillMaxWidth()
            .heightIn(min = 56.dp) // min, not fixed: the label wraps at large font sizes (UI-15)
            .graphicsLayer { scaleX = scale; scaleY = scale },
        shape = ActionShape,
        colors = ButtonDefaults.buttonColors(containerColor = container, contentColor = content),
        interactionSource = source,
    ) {
        Text(text, textAlign = TextAlign.Center)
    }
}

/** The second action, outlined on white. [container] and [border] change only for a confirmed state ("Link disalin"). */
@Composable
fun OutlinedActionButton(
    onClick: () -> Unit,
    modifier: Modifier = Modifier,
    container: Color = Color.White,
    border: Color = Palang.Outline,
    content: @Composable RowScope.() -> Unit,
) {
    val source = remember { MutableInteractionSource() }
    val scale by pressScale(source)
    OutlinedButton(
        onClick = onClick,
        modifier = modifier
            .fillMaxWidth()
            .heightIn(min = 56.dp)
            .graphicsLayer { scaleX = scale; scaleY = scale },
        shape = ActionShape,
        colors = ButtonDefaults.outlinedButtonColors(containerColor = container, contentColor = Palang.Ink),
        border = BorderStroke(1.5.dp, border),
        interactionSource = source,
        content = content,
    )
}
