import org.jetbrains.kotlin.gradle.dsl.JvmTarget

plugins {
    alias(libs.plugins.androidLibrary)
}

kotlin {
    compilerOptions {
        jvmTarget = JvmTarget.JVM_11
        allWarningsAsErrors = true // BUILD-11
        extraWarnings = true
    }
}

android {
    namespace = "id.sndirian.cgat.engine"
    compileSdk = libs.versions.android.compileSdk.get().toInt()
    ndkVersion = libs.versions.android.ndk.get() // RUST-10

    defaultConfig {
        minSdk = libs.versions.android.minSdk.get().toInt()
        testInstrumentationRunner = "androidx.test.runner.AndroidJUnitRunner"
    }
    compileOptions {
        sourceCompatibility = JavaVersion.VERSION_11
        targetCompatibility = JavaVersion.VERSION_11
    }
}

dependencies {
    androidTestImplementation(libs.androidx.testExt.junit)
    androidTestImplementation(libs.androidx.testRunner)
}

// cargo builds the native library, not AGP (RUST-9). One release build serves every variant.
abstract class CargoNdk : Exec() {
    @get:OutputDirectory
    abstract val jniLibs: DirectoryProperty
}

val rustDir = rootProject.layout.projectDirectory.dir("rust")
val cargoNdk = tasks.register<CargoNdk>("cargoNdk") {
    workingDir = rustDir.asFile
    inputs.files(fileTree(rustDir) { exclude("target/**") })
    // The pinned NDK, so a newer one in the SDK folder is never picked up.
    environment("ANDROID_NDK_HOME", androidComponents.sdkComponents.ndkDirectory.get().asFile.path)
    environment("CARGO_NDK_PLATFORM", libs.versions.android.minSdk.get())
    commandLine("cargo", "ndk", "-t", "arm64-v8a", "-t", "armeabi-v7a", "-t", "x86_64")
    argumentProviders.add {
        listOf("-o", jniLibs.get().asFile.path, "build", "--release", "--locked", "-p", "cgat-ffi")
    }
}
androidComponents.onVariants { variant ->
    // AGP picks the folder and makes packaging wait for the task.
    variant.sources.jniLibs?.addGeneratedSourceDirectory(cargoNdk, CargoNdk::jniLibs)
}
