package `in`.garware.bcatracker

import com.facebook.react.ReactPackage
import com.facebook.react.bridge.NativeModule
import com.facebook.react.bridge.ReactApplicationContext
import com.facebook.react.bridge.ReactContextBaseJavaModule
import com.facebook.react.bridge.ReactMethod
import com.facebook.react.uimanager.ViewManager

/**
 * Native Android bridge exposed to React Native JS as `NativeModules.AxisAndroidBridge`
 * for uninterrupted video orientation switching and immersive full-screen focus mode.
 */
class AxisAndroidBridgeModule(
  reactContext: ReactApplicationContext
) : ReactContextBaseJavaModule(reactContext) {

  override fun getName(): String = "AxisAndroidBridge"

  @ReactMethod
  fun setOrientation(mode: String) {
    val act = currentActivity as? MainActivity ?: return
    act.setOrientationMode(mode)
  }

  @ReactMethod
  fun setImmersive(enabled: Boolean) {
    val act = currentActivity as? MainActivity ?: return
    act.setImmersiveMode(enabled)
  }
}

class AxisAndroidBridgePackage : ReactPackage {
  override fun createNativeModules(reactContext: ReactApplicationContext): List<NativeModule> =
    listOf(AxisAndroidBridgeModule(reactContext))

  override fun createViewManagers(
    reactContext: ReactApplicationContext
  ): List<ViewManager<*, *>> = emptyList()
}
