plugins {
    // this is necessary to avoid the plugins to be loaded multiple times
    // in each subproject's classloader
    alias(libs.plugins.androidApplication) apply false
    alias(libs.plugins.androidLibrary) apply false
    alias(libs.plugins.androidMultiplatformLibrary) apply false
    alias(libs.plugins.composeMultiplatform) apply false
    alias(libs.plugins.composeCompiler) apply false
    alias(libs.plugins.kotlinMultiplatform) apply false
}
// QA-3: no logging call, no Firebase import outside its one file, no Performance plugin.
abstract class BannedCalls : DefaultTask() {
    @get:InputFiles
    @get:PathSensitive(PathSensitivity.RELATIVE)
    abstract val sources: ConfigurableFileCollection

    @TaskAction
    fun scan() {
        // shortcut: text scan, misses calls through aliases; move to detekt ForbiddenMethodCall
        // once a stable detekt supports Kotlin 2.4
        val logging = Regex(
            """android\.util\.Log\b|\bLog\.(v|d|i|w|e|wtf)\(|\bprintln\(|\bprint\(|printStackTrace\(|System\.(out|err)\b|\be?print(ln)?!|\bdbg!"""
        )
        val firebase = Regex("""^import com\.google\.firebase""") // FIRE-9
        val perfPlugin = Regex("""com\.google\.firebase\.firebase-perf|com\.google\.firebase:perf-plugin""") // FIRE-3
        val hits = sources.files.flatMap { f ->
            val banned = when {
                f.extension in setOf("kts", "toml") -> listOf(perfPlugin)
                f.name == "FirebaseReports.kt" -> listOf(logging)
                else -> listOf(logging, firebase)
            }
            f.readLines().mapIndexedNotNull { i, line ->
                if (banned.any { it.containsMatchIn(line) }) "${f.path}:${i + 1}" else null
            }
        }
        check(hits.isEmpty()) { "Banned calls, imports or plugins:\n" + hits.joinToString("\n") }
    }
}

tasks.register<BannedCalls>("checkBannedCalls") {
    sources.from(fileTree(rootDir) {
        include("*/src/**/*.kt", "rust/**/*.rs", "**/*.gradle.kts", "gradle/libs.versions.toml")
        exclude("**/build/**", "**/target/**", "*/src/*Test/**", "*/src/test/**", "*/src/androidTest/**")
    })
}
