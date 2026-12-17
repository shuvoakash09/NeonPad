package com.neonpad.gamepad

import android.content.Context
import android.os.Build
import android.os.VibrationEffect
import android.os.Vibrator
import android.os.VibratorManager

/** Customizable haptics (0 = off .. 100 = strong). Falls back gracefully without amplitude control. */
class Haptics(ctx: Context) {

    private val vib: Vibrator? = try {
        if (Build.VERSION.SDK_INT >= 31) {
            (ctx.getSystemService(Context.VIBRATOR_MANAGER_SERVICE) as? VibratorManager)?.defaultVibrator
        } else {
            @Suppress("DEPRECATION")
            ctx.getSystemService(Context.VIBRATOR_SERVICE) as? Vibrator
        }
    } catch (e: Throwable) {
        null
    }

    private val hasAmplitude: Boolean = try {
        vib?.hasAmplitudeControl() == true
    } catch (e: Throwable) {
        false
    }

    private var effect: VibrationEffect? = null

    fun setIntensity(percent: Int) {
        val p = percent.coerceIn(0, 100)
        effect = if (p <= 0 || vib == null || !vib.hasVibrator()) {
            null
        } else try {
            if (hasAmplitude) {
                val ms = 8L + p / 10            // 8..18 ms
                val amp = (p * 255 / 100).coerceIn(1, 255)
                VibrationEffect.createOneShot(ms, amp)
            } else {
                // No amplitude control: scale the duration instead (6..31 ms)
                val ms = 6L + p / 4
                VibrationEffect.createOneShot(ms, VibrationEffect.DEFAULT_AMPLITUDE)
            }
        } catch (e: Throwable) {
            null
        }
    }

    fun tick() {
        val e = effect ?: return
        try {
            vib?.vibrate(e)
        } catch (t: Throwable) {
            // ignore
        }
    }
}
