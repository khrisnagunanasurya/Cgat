package id.sndirian.cgat.main

import android.graphics.Color
import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.SystemBarStyle
import androidx.activity.compose.setContent
import androidx.activity.enableEdgeToEdge
import id.sndirian.cgat.shared.ui.home.HomeScreen
import id.sndirian.cgat.shared.ui.theme.CgatTheme

class MainActivity : ComponentActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        // Before setContent (UI-2). Dark bar icons in dark mode too: the screens are light only.
        val bars = SystemBarStyle.light(Color.TRANSPARENT, Color.TRANSPARENT)
        enableEdgeToEdge(bars, bars)
        super.onCreate(savedInstanceState)
        setContent { CgatTheme { HomeScreen() } }
    }
}
