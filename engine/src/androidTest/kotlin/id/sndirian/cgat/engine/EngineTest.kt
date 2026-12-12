package id.sndirian.cgat.engine

import androidx.test.ext.junit.runners.AndroidJUnit4
import org.junit.Assert.assertEquals
import org.junit.Test
import org.junit.runner.RunWith

/** Loads the packaged library and crosses JNI. The numbers are cgat-core's ErrorCode. */
@RunWith(AndroidJUnit4::class)
class EngineTest {
    private val cap = 8 * 1024

    @Test
    fun anEmptyLinkIsRefused() = assertEquals(-1, Engine.check(""))

    @Test
    fun aLinkOverTheCapIsRefused() = assertEquals(-2, Engine.check("a".repeat(cap + 1)))

    @Test
    fun theCapCountsBytesNotChars() = assertEquals(-2, Engine.check("é".repeat(cap / 2 + 1)))

    @Test
    fun aLoneSurrogateIsRefused() = assertEquals(-3, Engine.check("https://bank.co.id\uD800@evil.example/"))

    @Test
    fun aLinkAtTheCapCrossesJni() =
        assertEquals(-4, Engine.check("https://contoh.id/".padEnd(cap, 'a')))

    @Test
    fun aReadableLinkHasNoVerdictYet() = assertEquals(-4, Engine.check("https://contoh.id/halaman"))

    @Test
    fun textThatIsNotALinkIsRefused() = assertEquals(-7, Engine.check("bukan link"))

    @Test
    fun aSchemeOtherThanHttpIsRefused() = assertEquals(-8, Engine.check("javascript:alert(1)"))

    @Test
    fun aBrokenXnHostIsBlocked() = assertEquals(Engine.BROKEN_XN, Engine.check("https://xn--a.example.com/"))
}
