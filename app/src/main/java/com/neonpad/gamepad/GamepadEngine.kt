package com.neonpad.gamepad

import android.os.Handler
import android.os.HandlerThread
import android.os.Process
import android.os.SystemClock

/**
 * Collects every input source (buttons, hat, analog, macro, turbo, hotkey pulses) and packs them into
 * ONE 5-byte HID report. Reports are queued in order and sent from a dedicated high-priority thread.
 */
object GamepadEngine {

    interface Sink {
        fun send(report: ByteArray): Boolean
    }

    class MacroStep(val dir: Int, val buttons: Int, val ms: Long)

    private const val SLOTS = 40
    private const val TURBO_HALF_MS = 40L
    private const val MIN_HOLD_MS = 16L
    const val MACRO_STEP_MS = 25L
    const val MACRO_FINAL_HOLD_MS = 40L
    const val PULSE_MS = 40L

    @Volatile
    var sink: Sink? = null

    @Volatile
    var listener: (() -> Unit)? = null

    @Volatile
    private var last = ByteArray(5)

    private val lock = Any()
    private val srcButtons = IntArray(SLOTS)
    private val srcTurbo = IntArray(SLOTS)
    private val srcDir = IntArray(SLOTS)
    private val srcHybrid = BooleanArray(SLOTS)

    private var pulseMask = 0
    private var macroActive = false
    private var macroDir = 0
    private var macroButtons = 0
    private var macroSuppress = 0
    private var turboPhase = true
    private var turboRunning = false

    private val thread = HandlerThread("NeonPad-HID", Process.THREAD_PRIORITY_URGENT_DISPLAY).also { it.start() }
    private val handler = Handler(thread.looper)

    // Only touched on the HID thread
    private var lastButtons = 0
    private val pressTime = LongArray(16)

    fun currentReport(): ByteArray = last

    // ------------------------------------------------------------------ inputs

    fun setButtons(slot: Int, mask: Int, turbo: Boolean) {
        if (slot < 0 || slot >= SLOTS) return
        var startTurbo = false
        synchronized(lock) {
            if (turbo) {
                srcTurbo[slot] = mask
                srcButtons[slot] = 0
                if (mask != 0 && !turboRunning) {
                    turboRunning = true
                    turboPhase = true
                    startTurbo = true
                }
            } else {
                srcButtons[slot] = mask
                srcTurbo[slot] = 0
            }
            postLocked()
        }
        if (startTurbo) handler.postDelayed(turboTick, TURBO_HALF_MS)
    }

    /** dir = Dir bitmask. hybrid=true also drives the left analog stick (arcade joystick). */
    fun setDirection(slot: Int, dir: Int, hybrid: Boolean) {
        if (slot < 0 || slot >= SLOTS) return
        synchronized(lock) {
            srcDir[slot] = dir
            srcHybrid[slot] = hybrid
            postLocked()
        }
    }

    fun releaseAll() {
        synchronized(lock) {
            srcButtons.fill(0)
            srcTurbo.fill(0)
            srcDir.fill(0)
            srcHybrid.fill(false)
            pulseMask = 0
            postLocked()
        }
    }

    fun resend() {
        synchronized(lock) { postLocked() }
    }

    /** Presses the given bits for at least PULSE_MS, then releases (emulator hotkeys). */
    fun pulse(mask: Int, ms: Long = PULSE_MS) {
        synchronized(lock) {
            pulseMask = pulseMask or mask
            postLocked()
        }
        handler.postDelayed({
            synchronized(lock) {
                pulseMask = pulseMask and mask.inv()
                postLocked()
            }
        }, maxOf(ms, PULSE_MS))
    }

    // ------------------------------------------------------------------ macros

    val isMacroRunning: Boolean get() = synchronized(lock) { macroActive }

    /**
     * Runs a directional macro. Manual joystick input is ignored while it runs (anti-collision) and the
     * direction is reset to neutral when it finishes. Returns false if another macro is still running.
     */
    fun runMacro(steps: List<MacroStep>, mirror: Boolean): Boolean {
        if (steps.isEmpty()) return false
        synchronized(lock) {
            if (macroActive) return false
            macroActive = true
            macroDir = 0
            macroButtons = 0
            var m = 0
            for (s in steps) m = m or s.buttons
            macroSuppress = m
        }
        handler.post { macroStep(steps, 0, mirror) }
        return true
    }

    private fun macroStep(steps: List<MacroStep>, index: Int, mirror: Boolean) {
        if (index >= steps.size) {
            finishMacro()
            return
        }
        val s = steps[index]
        synchronized(lock) {
            macroDir = if (mirror) Dir.mirror(s.dir) else s.dir
            macroButtons = s.buttons
            postLocked()
        }
        handler.postDelayed({ macroStep(steps, index + 1, mirror) }, s.ms)
    }

    private fun finishMacro() {
        synchronized(lock) {
            // 1) explicit neutral packet
            macroDir = 0
            macroButtons = 0
            postLocked()
            // 2) hand control back to the live touch state
            macroActive = false
            macroSuppress = 0
            postLocked()
        }
    }

    // ------------------------------------------------------------------ turbo

    private val turboTick = object : Runnable {
        override fun run() {
            var keepGoing = false
            synchronized(lock) {
                for (i in 0 until SLOTS) if (srcTurbo[i] != 0) keepGoing = true
                if (keepGoing) {
                    turboPhase = !turboPhase
                } else {
                    turboRunning = false
                    turboPhase = true
                }
                postLocked()
            }
            if (keepGoing) handler.postDelayed(this, TURBO_HALF_MS)
        }
    }

    // ------------------------------------------------------------------ report building

    private fun cleanDir(d: Int): Int {
        var r = d
        if ((r and (Dir.UP or Dir.DOWN)) == (Dir.UP or Dir.DOWN)) r = r and (Dir.UP or Dir.DOWN).inv()
        if ((r and (Dir.LEFT or Dir.RIGHT)) == (Dir.LEFT or Dir.RIGHT)) r = r and (Dir.LEFT or Dir.RIGHT).inv()
        return r
    }

    private fun buildLocked(): ByteArray {
        var btn = 0
        var dir = 0
        var hybrid = false
        for (i in 0 until SLOTS) {
            btn = btn or srcButtons[i]
            if (turboPhase) btn = btn or srcTurbo[i]
            dir = dir or srcDir[i]
            if (srcHybrid[i]) hybrid = true
        }
        if (macroActive) {
            btn = (btn and macroSuppress.inv()) or macroButtons
            dir = macroDir
            hybrid = true
        }
        btn = btn or pulseMask
        dir = cleanDir(dir)
        var x = 0
        var y = 0
        if (hybrid) {
            if ((dir and Dir.RIGHT) != 0) x = 127 else if ((dir and Dir.LEFT) != 0) x = -127
            if ((dir and Dir.DOWN) != 0) y = 127 else if ((dir and Dir.UP) != 0) y = -127
        }
        return byteArrayOf(
            (btn and 0xFF).toByte(),
            ((btn shr 8) and 0xFF).toByte(),
            Dir.hat(dir).toByte(),
            x.toByte(),
            y.toByte()
        )
    }

    /** Must be called while holding [lock] so reports are enqueued in the same order they are built. */
    private fun postLocked() {
        val r = buildLocked()
        last = r
        handler.post { dispatch(r) }
        listener?.invoke()
    }

    private fun dispatch(rep: ByteArray) {
        val b = (rep[0].toInt() and 0xFF) or ((rep[1].toInt() and 0xFF) shl 8)
        val released = lastButtons and b.inv()
        if (released != 0) {
            // Guarantee every press lasts at least one frame so emulators never miss a tap
            val now = SystemClock.uptimeMillis()
            var wait = 0L
            for (i in 0 until 16) {
                if ((released and (1 shl i)) != 0) wait = maxOf(wait, MIN_HOLD_MS - (now - pressTime[i]))
            }
            if (wait > 0L) SystemClock.sleep(wait)
        }
        val pressed = b and lastButtons.inv()
        if (pressed != 0) {
            val now = SystemClock.uptimeMillis()
            for (i in 0 until 16) if ((pressed and (1 shl i)) != 0) pressTime[i] = now
        }
        lastButtons = b
        try {
            sink?.send(rep)
        } catch (e: Throwable) {
            // never crash the HID thread
        }
    }
}
