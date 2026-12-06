package `in`.garware.bcatracker

import android.content.pm.ActivityInfo
import android.graphics.Color
import android.os.Build
import android.os.Bundle
import android.view.View
import android.webkit.CookieManager
import androidx.core.view.ViewCompat
import androidx.core.view.WindowCompat
import androidx.core.view.WindowInsetsCompat
import androidx.core.view.WindowInsetsControllerCompat

import com.facebook.react.ReactActivity
import com.facebook.react.ReactActivityDelegate
import com.facebook.react.defaults.DefaultNewArchitectureEntryPoint.fabricEnabled
import com.facebook.react.defaults.DefaultReactActivityDelegate

import expo.modules.ReactActivityDelegateWrapper

class MainActivity : ReactActivity() {
  @Volatile
  private var isImmersiveVideo: Boolean = false

  override fun onCreate(savedInstanceState: Bundle?) {
    // Set the theme to AppTheme BEFORE onCreate to support
    // coloring the background, status bar, and navigation bar.
    setTheme(R.style.AppTheme)
    super.onCreate(null)

    // Allow third-party cookies for embedded YouTube IFrame API playback
    try {
      CookieManager.getInstance().setAcceptCookie(true)
    } catch (_: Throwable) {
    }

    // API 35 Safe-Area Edge-to-Edge padding: never overlap status bar, notch, or nav bar
    val rootContent = findViewById<View>(android.R.id.content)
    rootContent?.setBackgroundColor(Color.parseColor("#F6F4EF"))
    if (rootContent != null) {
      ViewCompat.setOnApplyWindowInsetsListener(rootContent) { v, insets ->
        if (isImmersiveVideo) {
          v.setPadding(0, 0, 0, 0)
        } else {
          val bars = insets.getInsets(
            WindowInsetsCompat.Type.systemBars() or
              WindowInsetsCompat.Type.displayCutout() or
              WindowInsetsCompat.Type.ime()
          )
          // Keep bottom & horizontal cutout/IME safe; RN SafeAreaProvider handles header top inset
          v.setPadding(bars.left, 0, bars.right, bars.bottom)
        }
        insets
      }
      ViewCompat.requestApplyInsets(rootContent)
    }
  }

  /**
   * Switches screen orientation smoothly without recreating the Activity
   * (supported by full android:configChanges in AndroidManifest.xml).
   */
  fun setOrientationMode(mode: String) {
    runOnUiThread {
      requestedOrientation = when (mode.lowercase()) {
        "landscape" -> ActivityInfo.SCREEN_ORIENTATION_SENSOR_LANDSCAPE
        "portrait" -> ActivityInfo.SCREEN_ORIENTATION_PORTRAIT
        else -> ActivityInfo.SCREEN_ORIENTATION_UNSPECIFIED
      }
    }
  }

  /**
   * Toggles Android system bars for Maximized Focus Video Mode with transient swipe-to-reveal
   * and swaps the root canvas color cleanly between #111110 (cinema) and #F6F4EF (ACCI OS linen).
   */
  fun setImmersiveMode(enabled: Boolean) {
    isImmersiveVideo = enabled
    runOnUiThread {
      val rootContent = findViewById<View>(android.R.id.content)
      rootContent?.setBackgroundColor(
        Color.parseColor(if (enabled) "#111110" else "#F6F4EF")
      )
      val controller = WindowCompat.getInsetsController(window, window.decorView)
      controller.systemBarsBehavior =
        WindowInsetsControllerCompat.BEHAVIOR_SHOW_TRANSIENT_BARS_BY_SWIPE
      if (enabled) {
        controller.hide(WindowInsetsCompat.Type.systemBars())
      } else {
        controller.show(WindowInsetsCompat.Type.systemBars())
      }
      if (rootContent != null) {
        ViewCompat.requestApplyInsets(rootContent)
      }
    }
  }

  override fun getMainComponentName(): String = "main"

  override fun createReactActivityDelegate(): ReactActivityDelegate {
    return ReactActivityDelegateWrapper(
      this,
      BuildConfig.IS_NEW_ARCHITECTURE_ENABLED,
      object : DefaultReactActivityDelegate(
        this,
        mainComponentName,
        fabricEnabled
      ) {}
    )
  }

  override fun invokeDefaultOnBackPressed() {
    if (Build.VERSION.SDK_INT <= Build.VERSION_CODES.R) {
      if (!moveTaskToBack(false)) {
        super.invokeDefaultOnBackPressed()
      }
      return
    }
    super.invokeDefaultOnBackPressed()
  }
}
