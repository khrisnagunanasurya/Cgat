import org.jetbrains.kotlin.gradle.dsl.JvmTarget

plugins {
    alias(libs.plugins.androidApplication)
    alias(libs.plugins.composeCompiler)
}

kotlin {
    compilerOptions {
        jvmTarget = JvmTarget.JVM_11
        allWarningsAsErrors = true // BUILD-11
        extraWarnings = true
    }
}

dependencies {
    implementation(project(":shared"))
    implementation(project(":engine"))

    implementation(libs.androidx.activity.compose)

    testImplementation(libs.kotlin.testJunit)
    androidTestImplementation(libs.androidx.testExt.junit)
    androidTestImplementation(libs.androidx.testRunner)
}

android {
    namespace = "id.sndirian.cgat"
    compileSdk = libs.versions.android.compileSdk.get().toInt()
    ndkVersion = libs.versions.android.ndk.get() // lets AGP strip the native libraries

    defaultConfig {
        applicationId = "id.sndirian.cgat"
        minSdk = libs.versions.android.minSdk.get().toInt()
        targetSdk = libs.versions.android.targetSdk.get().toInt()
        versionCode = 1
        versionName = "1.0"
        testInstrumentationRunner = "androidx.test.runner.AndroidJUnitRunner"
        ndk { abiFilters += listOf("arm64-v8a", "armeabi-v7a") } // RUST-10
    }
    androidResources {
        localeFilters += listOf("en", "in") // PERF-19
    }
    packaging {
        resources {
            excludes += "/META-INF/{AL2.0,LGPL2.1}"
        }
    }
    buildTypes {
        debug {
            ndk { abiFilters += "x86_64" } // emulators
        }
        release {
            isMinifyEnabled = true // PERF-11
            isShrinkResources = true
            proguardFiles(
                getDefaultProguardFile("proguard-android-optimize.txt"),
                "proguard-rules.pro"
            )
        }
    }
    compileOptions {
        sourceCompatibility = JavaVersion.VERSION_11
        targetCompatibility = JavaVersion.VERSION_11
    }
    buildFeatures {
        compose = true
    }
    lint { // QA-1
        abortOnError = true
        warningsAsErrors = true
        checkDependencies = true
        lintConfig = file("lint.xml")
    }
}
// QA-4: fails when a denied library reaches the release classpath. Firebase gets an allowlist when it lands.
abstract class DeniedDependencies : DefaultTask() {
    @get:Input
    abstract val modules: SetProperty<String> // "group:name" of every resolved module

    @TaskAction
    fun verify() {
        val denied = listOf(
            "com.squareup.leakcanary", "com.squareup.okhttp3:logging-interceptor", "com.google.firebase",
            "com.google.android.gms:play-services-measurement", "com.google.android.gms:play-services-ads",
            "com.android.installreferrer", "com.facebook", "io.sentry", "com.bugsnag", "com.appsflyer",
            "com.adjust.sdk",
        )
        val bad = modules.get().filter { m -> denied.any(m::startsWith) }.sorted()
        check(bad.isEmpty()) { "Denied dependencies on the release runtime classpath:\n" + bad.joinToString("\n") }
    }
}

tasks.register<DeniedDependencies>("checkDeniedDependencies") {
    modules.set(configurations.named("releaseRuntimeClasspath").map { c ->
        c.incoming.resolutionResult.allComponents
            .mapNotNull { it.moduleVersion?.let { v -> "${v.group}:${v.name}" } }.toSet()
    })
}

// QA-5: the one manifest gate. Libraries add permissions and components at merge time.
abstract class CheckManifest : DefaultTask() {
    @get:InputFile
    @get:PathSensitive(PathSensitivity.NONE)
    abstract val manifest: RegularFileProperty

    @get:InputFiles
    @get:PathSensitive(PathSensitivity.NAME_ONLY)
    abstract val allowlists: ConfigurableFileCollection

    @TaskAction
    fun check() {
        val android = "http://schemas.android.com/apk/res/android"
        val doc = javax.xml.parsers.DocumentBuilderFactory.newInstance().apply { isNamespaceAware = true }
            .newDocumentBuilder().parse(manifest.get().asFile)
        fun all(tag: String) =
            doc.getElementsByTagName(tag).let { n -> (0 until n.length).map { n.item(it) as org.w3c.dom.Element } }
        fun org.w3c.dom.Element.attr(name: String) = getAttributeNS(android, name)
        val components = listOf("activity", "activity-alias", "service", "receiver", "provider").flatMap(::all)
        val found = mapOf(
            "permissions" to listOf("uses-permission", "uses-permission-sdk-23").flatMap(::all),
            "providers" to all("provider"),
            "exported" to components.filter { it.attr("exported") == "true" },
        )
        val problems = found.mapNotNull { (list, elements) ->
            val inManifest = elements.map { it.attr("name") }.sorted()
            val allowed = allowlists.files.single { it.name == "$list.allowlist" }.readLines().filter(String::isNotBlank)
            if (inManifest == allowed.sorted()) null else "$list.allowlist has $allowed, the manifest has $inManifest"
        } + (components + all("application")).filter { it.attr("process").isNotEmpty() }
            .map { "android:process on ${it.tagName} ${it.attr("name")}" } +
            all("application").filter { it.attr("debuggable") == "true" }.map { "the application is debuggable" }
        check(problems.isEmpty()) { "Merged release manifest:\n" + problems.joinToString("\n") }
    }
}

androidComponents.onVariants(androidComponents.selector().withBuildType("release")) { variant ->
    tasks.register<CheckManifest>("checkManifest") {
        manifest.set(variant.artifacts.get(com.android.build.api.artifact.SingleArtifact.MERGED_MANIFEST))
        allowlists.from("permissions.allowlist", "providers.allowlist", "exported.allowlist")
    }
}
