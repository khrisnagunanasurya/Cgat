package id.sndirian.cgat.shared.ui.warning

import androidx.lifecycle.ViewModel

/** Holds the link while the warning is open (PRIV-1). No UiState yet: nothing on the screen changes. */
class WarningViewModel(val link: String?) : ViewModel()
