package id.sndirian.cgat.router

import android.content.Intent
import kotlin.test.Test
import kotlin.test.assertEquals
import kotlin.test.assertIs
import kotlin.test.assertNull
import kotlin.test.fail

class RouteDecisionTest {
    private val link = "https://example.com/a"

    @Test
    fun aLinkGoesToTheVerdictScreenWithTheEnginesCode() {
        val route = assertIs<Route.Verdict>(routeFor(Intent.ACTION_VIEW, link) { -4 })
        assertEquals(-4, route.code)
        assertEquals(link, route.link)
    }

    @Test
    fun anEngineFailureEndsAsCantCheckAndKeepsTheLink() {
        val route = assertIs<Route.Verdict>(routeFor(Intent.ACTION_VIEW, link) { throw UnsatisfiedLinkError() })
        assertEquals(CANT_CHECK, route.code)
        assertEquals(link, route.link)
    }

    @Test
    fun aViewIntentWithNoLinkOpensHome() {
        assertIs<Route.Home>(routeFor(Intent.ACTION_VIEW, null) { fail("nothing to check") })
    }

    @Test
    fun anotherActionIsNeverChecked() {
        val route = assertIs<Route.Verdict>(routeFor(Intent.ACTION_SEND, link) { fail("not a link tap") })
        assertEquals(CANT_CHECK, route.code)
        assertNull(route.link)
    }
}
