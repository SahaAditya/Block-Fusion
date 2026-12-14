import javax.inject.Inject

plugins {
    id("com.android.application")
}

android {
    namespace = "com.sahaaditya.blockfusion"
    compileSdk = 37

    defaultConfig {
        applicationId = "com.sahaaditya.blockfusion"
        minSdk = 24
        targetSdk = 37
        versionCode = 1
        versionName = "1.0.0"
    }

    buildTypes {
        release {
            isMinifyEnabled = true
            isShrinkResources = true
            proguardFiles(getDefaultProguardFile("proguard-android-optimize.txt"), "proguard-rules.pro")
            // For local testing only: ./gradlew installRelease -PtestRelease signs with the debug key.
            // Real releases are signed via Build > Generate Signed App Bundle.
            if (project.hasProperty("testRelease")) signingConfig = signingConfigs.getByName("debug")
        }
    }

    compileOptions {
        sourceCompatibility = JavaVersion.VERSION_17
        targetCompatibility = JavaVersion.VERSION_17
    }
}

dependencies {
    implementation("androidx.activity:activity:1.10.1")
    implementation("androidx.core:core:1.16.0")
    implementation("androidx.webkit:webkit:1.14.0")
    implementation("com.google.android.gms:play-services-ads:23.6.0") // AdMob (interstitial + rewarded)
}

/*
 * The game itself lives at the repo root (index.html + icons/), shared with the
 * web/PWA version. This task copies it into the app's assets on every build,
 * so editing index.html and pressing Run is all it takes.
 */
abstract class CopyWebAssets @Inject constructor(private val fs: FileSystemOperations) : DefaultTask() {
    @get:InputFiles
    @get:PathSensitive(PathSensitivity.RELATIVE)
    abstract val webFiles: ConfigurableFileCollection

    @get:Internal
    abstract val webRoot: DirectoryProperty

    @get:OutputDirectory
    abstract val outputDir: DirectoryProperty

    @TaskAction
    fun copy() {
        fs.sync {
            from(webRoot) { include(WEB_FILES) }
            into(outputDir)
        }
    }

    companion object {
        val WEB_FILES = listOf("index.html", "privacy.html", "icons/**", "fonts/*.woff2")
    }
}

val copyWebAssets = tasks.register<CopyWebAssets>("copyWebAssets") {
    val root = rootProject.layout.projectDirectory
    webRoot.set(root)
    webFiles.from(root.asFileTree.matching { include(CopyWebAssets.WEB_FILES) })
}

androidComponents {
    onVariants { variant ->
        variant.sources.assets?.addGeneratedSourceDirectory(copyWebAssets, CopyWebAssets::outputDir)
    }
}
