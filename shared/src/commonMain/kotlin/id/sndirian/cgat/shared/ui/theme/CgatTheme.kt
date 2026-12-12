package id.sndirian.cgat.shared.ui.theme

import androidx.compose.animation.core.CubicBezierEasing
import androidx.compose.animation.core.SpringSpec
import androidx.compose.animation.core.spring
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Typography
import androidx.compose.material3.lightColorScheme
import androidx.compose.runtime.Composable
import androidx.compose.runtime.CompositionLocalProvider
import androidx.compose.runtime.staticCompositionLocalOf
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.TextStyle
import androidx.compose.ui.text.font.FontFamily
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.LineHeightStyle
import androidx.compose.ui.unit.sp
import cgat.shared.generated.resources.Res
import cgat.shared.generated.resources.plus_jakarta_sans
import org.jetbrains.compose.resources.Font

/** The "Palang" colours from the redesign canvas. Light only: dark mode is an open owner decision (doc 09). */
object Palang {
    val Paper = Color(0xFFF8F6F1)
    val Ink = Color(0xFF14211E)
    val Ink2 = Color(0xFF4A5753)
    val Rimba = Color(0xFF0F3D35)
    val GoldOnRimba = Color(0xFFE8A33D)
    val Sus = Color(0xFF9C4C06)
    val SusContainer = Color(0xFFFBEACB)
    val OnSusContainer = Color(0xFF5A2C03)
    val Block = Color(0xFF8C1D16)
    val BlockMuted = Color(0xFFF7D5D0)
    val Outline = Color(0xFF7B8783)
}

/** Motion tokens from the motion plan: the CSS cubic-beziers in Compose form. */
object Motion {
    val EaseOut = CubicBezierEasing(0.23f, 1f, 0.32f, 1f)
    val EaseInOut = CubicBezierEasing(0.77f, 0f, 0.175f, 1f)
    val Settle: SpringSpec<Float> = spring(dampingRatio = 1f, stiffness = 400f) // no overshoot
}

private val PalangScheme = lightColorScheme(
    primary = Palang.Rimba,
    onPrimary = Color.White,
    primaryContainer = Color(0xFFD5E8E0),
    onPrimaryContainer = Color(0xFF0A2B25),
    background = Palang.Paper,
    onBackground = Palang.Ink,
    surface = Palang.Paper,
    onSurface = Palang.Ink,
    onSurfaceVariant = Palang.Ink2,
    surfaceContainerLowest = Color.White,
    surfaceContainerLow = Color(0xFFF2EFE8),
    surfaceContainer = Color(0xFFECE8DF),
    surfaceContainerHigh = Color(0xFFE4E0D6),
    error = Color(0xFFB3261E),
    onError = Color.White,
    errorContainer = Color(0xFFFBE2DE),
    onErrorContainer = Color(0xFF6B140E),
    outline = Palang.Outline,
    outlineVariant = Color(0xFFE4E0D6),
)

/** UI-9: one variable font file serves all three weights. Font() is composable, so this is too. */
@Composable
private fun cgatTypography(): Typography {
    val jakarta = FontFamily(
        Font(Res.font.plus_jakarta_sans, FontWeight.Normal),
        Font(Res.font.plus_jakarta_sans, FontWeight.SemiBold),
        Font(Res.font.plus_jakarta_sans, FontWeight.Bold),
    )
    fun style(size: Int, line: Int, weight: FontWeight, tracking: Float = 0f) = TextStyle(
        fontFamily = jakarta,
        fontWeight = weight,
        fontSize = size.sp,
        lineHeight = line.sp,
        letterSpacing = tracking.sp,
        // Material's own setting: keep the whole line box, as the canvas spaces it, instead of trimming the leading
        lineHeightStyle = LineHeightStyle(LineHeightStyle.Alignment.Center, LineHeightStyle.Trim.None),
    )
    return Typography(
        headlineLarge = style(32, 40, FontWeight.Bold, -0.25f),
        headlineMedium = style(28, 36, FontWeight.Bold, -0.2f),
        headlineSmall = style(24, 32, FontWeight.SemiBold),
        titleLarge = style(20, 28, FontWeight.SemiBold),
        titleMedium = style(18, 26, FontWeight.SemiBold),
        titleSmall = style(16, 24, FontWeight.SemiBold),
        bodyLarge = style(17, 26, FontWeight.Normal),
        bodyMedium = style(15, 22, FontWeight.Normal),
        bodySmall = style(14, 20, FontWeight.Normal),
        labelLarge = style(16, 24, FontWeight.SemiBold),
        labelMedium = style(14, 20, FontWeight.SemiBold, 0.1f),
    )
}

/**
 * True when Android's "Remove animations" is on. The host activity reads the setting and passes it in (ARCH-4):
 * movement then lands on its end state, while colour changes and haptics stay.
 */
val LocalReduceMotion = staticCompositionLocalOf { false }

/** Fixed colours, never dynamic colour (UI-10). */
@Composable
fun CgatTheme(reduceMotion: Boolean = false, content: @Composable () -> Unit) {
    CompositionLocalProvider(LocalReduceMotion provides reduceMotion) {
        MaterialTheme(colorScheme = PalangScheme, typography = cgatTypography(), content = content)
    }
}
