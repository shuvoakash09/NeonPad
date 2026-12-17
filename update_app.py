#!/usr/bin/env python3
"""
NeonPad update_app.py  -  glass UI upgrade

Run from the project root (the folder that contains ./app):

    python3 update_app.py            # or: python3 update_app.py path/to/NeonPad

What it does
  * Clean main screen: only a tiny Bluetooth LED + glass gear icon in the top-right corner.
  * Arcade Fighting mode: sliding joystick, A B C D, AB BC CD, DM / SDM / HSDM super buttons.
  * BACK / COIN / START are normal draggable, resizable, recolourable canvas buttons
    (BACK sends HID button bit 12 = Android BUTTON_MODE: back / pause / menu).
  * iPhone-style frosted glass Settings modal (mode, player codenames + custom macro,
    5 procedural background themes, Edit Layout, vibration, reset layout, Exit App).
  * Compact floating glass Edit bar (size, 8 neon swatches, show/hide, done).
  * iOS frosted-glass rendering of every canvas control + new vector adaptive launcher icon.

Safety
  * Every file that is replaced is first copied to ./.neonpad_backup/<timestamp>/.
  * AndroidManifest.xml only gets android:roundIcon added; build.gradle / workflow are untouched.
  * Keep-screen-on stays intact (theme windowKeepScreenOn + window flag + view.keepScreenOn).
  * After writing, the script validates all XML and Kotlin braces and checks for stale references;
    if anything is wrong it restores the backup automatically.
"""
import datetime
import os
import re
import shutil
import sys
import xml.dom.minidom

ROOT = sys.argv[1] if len(sys.argv) > 1 else "."
MAIN = os.path.join(ROOT, "app", "src", "main")
KT_DIR = os.path.join(MAIN, "java", "com", "neonpad", "gamepad")
RES_DIR = os.path.join(MAIN, "res")
MANIFEST = os.path.join(MAIN, "AndroidManifest.xml")
THEMES = os.path.join(RES_DIR, "values", "themes.xml")

KOTLIN = {}
RESOURCES = {}
KOTLIN['LayoutModel.kt'] = r'''package com.neonpad.gamepad

import org.json.JSONArray
import org.json.JSONObject

enum class Mode { STANDARD, KOF }
enum class Kind { DPAD, JOY, BUTTON, MACRO, FLIP }
enum class Role { DIR, FACE, SHOULDER, SYSTEM, MACRO }

/** HID button bits (bit N of the 16-bit button field). */
object Btn {
    const val A = 1 shl 0
    const val B = 1 shl 1
    const val C = 1 shl 2          // spare
    const val X = 1 shl 3
    const val Y = 1 shl 4
    const val Z = 1 shl 5          // spare
    const val L1 = 1 shl 6
    const val R1 = 1 shl 7
    const val L2 = 1 shl 8
    const val R2 = 1 shl 9
    const val SELECT = 1 shl 10
    const val START = 1 shl 11
    const val BACK = 1 shl 12      // Back / Pause / Menu (Android BUTTON_MODE)
    const val L3 = 1 shl 13
    const val R3 = 1 shl 14
    const val SPARE15 = 1 shl 15

    val NAMES = arrayOf("A", "B", "C", "X", "Y", "Z", "L1", "R1", "L2", "R2", "SEL", "START", "BACK", "L3", "R3", "B15")
}

/** Direction bitmask helpers. */
object Dir {
    const val UP = 1
    const val DOWN = 2
    const val LEFT = 4
    const val RIGHT = 8

    fun mirror(d: Int): Int {
        var r = d and (LEFT or RIGHT).inv()
        if ((d and LEFT) != 0) r = r or RIGHT
        if ((d and RIGHT) != 0) r = r or LEFT
        return r
    }

    /** HID hat value: 0 = neutral, 1=N 2=NE 3=E 4=SE 5=S 6=SW 7=W 8=NW */
    fun hat(d: Int): Int = when (d) {
        UP -> 1
        UP or RIGHT -> 2
        RIGHT -> 3
        DOWN or RIGHT -> 4
        DOWN -> 5
        DOWN or LEFT -> 6
        LEFT -> 7
        UP or LEFT -> 8
        else -> 0
    }
}

/**
 * Static definition of a control. x/y are normalized (0..1) centre positions inside the safe area,
 * size is the control height as a fraction of the safe-area height.
 * For Kind.MACRO the [mask] field holds the macro tier: 0 = DM, 1 = SDM, 2 = HSDM.
 */
class ControlDef(
    val id: String,
    val label: String,
    val kind: Kind,
    val role: Role,
    val mask: Int,
    val size: Float,
    val aspect: Float,
    val x: Float,
    val y: Float,
    val faceIdx: Int = -1,
    val visible: Boolean = true,
    val color: Int = -1
)

object Controls {

    private fun sys(id: String, label: String, mask: Int, x: Float) =
        ControlDef(id, label, Kind.BUTTON, Role.SYSTEM, mask, 0.085f, 2.3f, x, 0.09f)

    private fun back() = sys("back", "BACK", Btn.BACK, 0.40f)
    private fun coin() = sys("coin", "COIN", Btn.SELECT, 0.50f)
    private fun start() = sys("start", "START", Btn.START, 0.60f)

    val STANDARD: List<ControlDef> = listOf(
        ControlDef("dpad", "D-PAD", Kind.DPAD, Role.DIR, 0, 0.52f, 1f, 0.14f, 0.66f),
        ControlDef("a", "A", Kind.BUTTON, Role.FACE, Btn.A, 0.17f, 1f, 0.86f, 0.77f, faceIdx = 0),
        ControlDef("b", "B", Kind.BUTTON, Role.FACE, Btn.B, 0.17f, 1f, 0.922f, 0.64f, faceIdx = 1),
        ControlDef("x", "X", Kind.BUTTON, Role.FACE, Btn.X, 0.17f, 1f, 0.798f, 0.64f, faceIdx = 2),
        ControlDef("y", "Y", Kind.BUTTON, Role.FACE, Btn.Y, 0.17f, 1f, 0.86f, 0.51f, faceIdx = 3),
        ControlDef("l2", "L2", Kind.BUTTON, Role.SHOULDER, Btn.L2, 0.12f, 1.7f, 0.065f, 0.24f),
        ControlDef("l1", "L1", Kind.BUTTON, Role.SHOULDER, Btn.L1, 0.12f, 1.7f, 0.185f, 0.24f),
        ControlDef("r1", "R1", Kind.BUTTON, Role.SHOULDER, Btn.R1, 0.12f, 1.7f, 0.815f, 0.24f),
        ControlDef("r2", "R2", Kind.BUTTON, Role.SHOULDER, Btn.R2, 0.12f, 1.7f, 0.935f, 0.24f),
        ControlDef("l3", "L3", Kind.BUTTON, Role.SHOULDER, Btn.L3, 0.13f, 1f, 0.30f, 0.80f, visible = false),
        ControlDef("r3", "R3", Kind.BUTTON, Role.SHOULDER, Btn.R3, 0.13f, 1f, 0.70f, 0.80f, visible = false),
        back(),
        coin(),
        start()
    )

    val KOF: List<ControlDef> = listOf(
        ControlDef("joy", "JOYSTICK", Kind.JOY, Role.DIR, 0, 0.58f, 1f, 0.17f, 0.64f),
        ControlDef("ka", "A", Kind.BUTTON, Role.FACE, Btn.A, 0.21f, 1f, 0.58f, 0.78f, faceIdx = 0),
        ControlDef("kb", "B", Kind.BUTTON, Role.FACE, Btn.B, 0.21f, 1f, 0.69f, 0.72f, faceIdx = 1),
        ControlDef("kc", "C", Kind.BUTTON, Role.FACE, Btn.X, 0.21f, 1f, 0.80f, 0.66f, faceIdx = 2),
        ControlDef("kd", "D", Kind.BUTTON, Role.FACE, Btn.Y, 0.21f, 1f, 0.91f, 0.60f, faceIdx = 3),
        ControlDef("kab", "AB", Kind.BUTTON, Role.FACE, Btn.A or Btn.B, 0.12f, 1f, 0.635f, 0.58f),
        ControlDef("kbc", "BC", Kind.BUTTON, Role.FACE, Btn.B or Btn.X, 0.12f, 1f, 0.745f, 0.52f),
        ControlDef("kcd", "CD", Kind.BUTTON, Role.FACE, Btn.X or Btn.Y, 0.12f, 1f, 0.855f, 0.46f),
        ControlDef("dm", "DM", Kind.MACRO, Role.MACRO, 0, 0.17f, 1f, 0.42f, 0.76f, color = 0),
        ControlDef("sdm", "SDM", Kind.MACRO, Role.MACRO, 1, 0.17f, 1f, 0.42f, 0.56f, color = 1),
        ControlDef("hsdm", "HSDM", Kind.MACRO, Role.MACRO, 2, 0.17f, 1f, 0.42f, 0.36f, color = 6),
        ControlDef("flip", "FLIP", Kind.FLIP, Role.MACRO, 0, 0.11f, 1f, 0.48f, 0.92f, visible = false),
        back(),
        coin(),
        start()
    )

    fun defs(m: Mode): List<ControlDef> = if (m == Mode.STANDARD) STANDARD else KOF

    fun defaults(m: Mode): MutableList<ControlSpec> = defs(m).map { ControlSpec.default(it) }.toMutableList()
}

/** User-editable, persisted state of one control. */
class ControlSpec(
    val id: String,
    var x: Float,
    var y: Float,
    var scale: Float = 1f,
    var color: Int = -1,          // -1 = theme colour, 0..7 = swatch index
    var visible: Boolean = true,
    var turbo: Boolean = false,
    var alpha: Float = 1f
) {
    fun toJson(): JSONObject = JSONObject()
        .put("id", id)
        .put("x", x.toDouble())
        .put("y", y.toDouble())
        .put("s", scale.toDouble())
        .put("c", color)
        .put("v", visible)
        .put("t", turbo)
        .put("a", alpha.toDouble())

    companion object {
        fun default(d: ControlDef) = ControlSpec(d.id, d.x, d.y, 1f, d.color, d.visible, false, 1f)

        fun fromJson(o: JSONObject, d: ControlDef): ControlSpec {
            val c = o.optInt("c", d.color)
            return ControlSpec(
                d.id,
                o.optDouble("x", d.x.toDouble()).toFloat().coerceIn(0f, 1f),
                o.optDouble("y", d.y.toDouble()).toFloat().coerceIn(0f, 1f),
                o.optDouble("s", 1.0).toFloat().coerceIn(0.4f, 2.5f),
                if (c in 0..7) c else -1,
                o.optBoolean("v", d.visible),
                o.optBoolean("t", false),
                o.optDouble("a", 1.0).toFloat().coerceIn(0.15f, 1f)
            )
        }
    }
}

/** A complete layout profile (both modes + global values + background theme). */
class Profile(
    var standard: MutableList<ControlSpec> = Controls.defaults(Mode.STANDARD),
    var kof: MutableList<ControlSpec> = Controls.defaults(Mode.KOF),
    var theme: Int = 0,
    var haptic: Int = 60,
    var deadzone: Float = 0.08f,
    var sensitivity: Float = 1f,
    var neon: Float = 1f
) {
    fun specs(m: Mode): MutableList<ControlSpec> = if (m == Mode.STANDARD) standard else kof

    fun resetGlobals() {
        haptic = 60
        deadzone = 0.08f
        sensitivity = 1f
        neon = 1f
    }

    fun toJson(): JSONObject {
        val std = JSONArray()
        for (s in standard) std.put(s.toJson())
        val k = JSONArray()
        for (s in kof) k.put(s.toJson())
        return JSONObject()
            .put("app", "NeonPad")
            .put("version", VERSION)
            .put("theme", theme)
            .put("haptic", haptic)
            .put("deadzone", deadzone.toDouble())
            .put("sensitivity", sensitivity.toDouble())
            .put("neon", neon.toDouble())
            .put("standard", std)
            .put("kof", k)
    }

    companion object {
        const val VERSION = 2

        private fun merge(arr: JSONArray?, mode: Mode): MutableList<ControlSpec> {
            val byId = HashMap<String, JSONObject>()
            if (arr != null) {
                for (i in 0 until arr.length()) {
                    val j = arr.optJSONObject(i) ?: continue
                    byId[j.optString("id")] = j
                }
            }
            return Controls.defs(mode).map { d ->
                val j = byId[d.id]
                if (j != null) ControlSpec.fromJson(j, d) else ControlSpec.default(d)
            }.toMutableList()
        }

        /** Throws IllegalArgumentException when the JSON is not a NeonPad layout. */
        fun fromJson(o: JSONObject): Profile {
            if (!o.has("standard") && !o.has("kof")) throw IllegalArgumentException("Not a NeonPad layout")
            val ver = o.optInt("version", 1)
            // Layouts saved by version 1 used a different control set: start those from the new defaults.
            val std = if (ver >= 2) merge(o.optJSONArray("standard"), Mode.STANDARD) else Controls.defaults(Mode.STANDARD)
            val kof = if (ver >= 2) merge(o.optJSONArray("kof"), Mode.KOF) else Controls.defaults(Mode.KOF)
            return Profile(
                std,
                kof,
                if (ver >= 2) o.optInt("theme", 0).coerceIn(0, 4) else 0,
                o.optInt("haptic", 60).coerceIn(0, 100),
                o.optDouble("deadzone", 0.08).toFloat().coerceIn(0f, 0.4f),
                o.optDouble("sensitivity", 1.0).toFloat().coerceIn(0.5f, 2f),
                o.optDouble("neon", 1.0).toFloat().coerceIn(0.3f, 1f)
            )
        }
    }
}
'''

KOTLIN['NeonTheme.kt'] = r'''package com.neonpad.gamepad

object Neon {
    const val CYAN = 0xFF00F0FF.toInt()
    const val MAGENTA = 0xFFFF2BD6.toInt()
    const val RED = 0xFFFF2A2A.toInt()
    const val YELLOW = 0xFFFFE600.toInt()
    const val GREEN = 0xFF22FF55.toInt()
    const val BLUE = 0xFF2D6BFF.toInt()
    const val GOLD = 0xFFFFA800.toInt()
    const val WHITE = 0xFFFFFFFF.toInt()
    const val SOFT_WHITE = 0xFFDDEEFF.toInt()
    const val STEEL = 0xFF9AA5B1.toInt()

    /** The 8 per-key swatches (index stored in the layout). */
    val SWATCHES = intArrayOf(CYAN, MAGENTA, RED, YELLOW, GREEN, BLUE, GOLD, WHITE)
    val SWATCH_NAMES = arrayOf("Cyan", "Magenta", "Red", "Yellow", "Green", "Blue", "Gold", "White")

    /** Procedural canvas background themes. */
    val THEME_NAMES = arrayOf("Cyber Grid", "Carbon Kevlar", "Synthwave Neon", "Arcade Steel", "AMOLED Stealth")

    private val ARCADE_KEYS = intArrayOf(RED, YELLOW, GREEN, BLUE) // A, B, C, D

    /** Accent used for fixed UI (settings icon, highlights). */
    fun themePrimary(theme: Int): Int = when (theme) {
        1 -> SOFT_WHITE
        2 -> MAGENTA
        3 -> BLUE
        4 -> GREEN
        else -> CYAN
    }

    fun themePreview(theme: Int): Int = themePrimary(theme)

    /** Default colour of a control for the given background theme. */
    fun themeColor(theme: Int, def: ControlDef): Int = when (theme) {
        1 -> when (def.role) {
            Role.FACE -> if (def.faceIdx in 0..3) ARCADE_KEYS[def.faceIdx] else SOFT_WHITE
            Role.MACRO -> GOLD
            else -> SOFT_WHITE
        }
        2 -> when (def.role) {
            Role.DIR, Role.SHOULDER -> MAGENTA
            Role.FACE -> GOLD
            else -> CYAN
        }
        3 -> when (def.role) {
            Role.DIR, Role.SHOULDER -> BLUE
            Role.FACE -> RED
            Role.MACRO -> GOLD
            else -> SOFT_WHITE
        }
        4 -> when (def.role) {
            Role.MACRO -> GREEN
            Role.SYSTEM -> STEEL
            else -> SOFT_WHITE
        }
        else -> when (def.role) {
            Role.FACE -> MAGENTA
            Role.MACRO -> YELLOW
            else -> CYAN
        }
    }
}
'''

KOTLIN['MacroLibrary.kt'] = r'''package com.neonpad.gamepad

/**
 * Three-tier fighting-game macros per player codename: DM (tier 0), SDM (tier 1), HSDM (tier 2).
 * Sequences are written "facing right":  R = forward, L = back.
 * Syntax:  <directions> + <buttons>      e.g.  "D DR R DR D DL L + AC"
 * Directions : U D L R UL UR DL DR  (also F B DF DB UF UB N, or arrows)
 * Motions    : QCF QCB HCF HCB DP RDP     Repeat: "HCB x2"
 * Buttons    : A B C D  (C = X bit, D = Y bit)
 *
 * The command lists are best effort: use "+ Create / Edit Custom Macro" in Settings to override any tier.
 */
object MacroLibrary {

    class Player(val code: String, val dm: String, val sdm: String, val hsdm: String) {
        fun seq(tier: Int): String = when (tier) {
            0 -> dm
            1 -> sdm
            else -> hsdm
        }
    }

    const val CUSTOM = "CUSTOM"
    const val DEFAULT_CODE = "K-99"
    const val CUSTOM_EXAMPLE = "D DR R DR D DL L + AC"
    val TIER_NAMES = arrayOf("DM", "SDM", "HSDM")

    private const val G1 = "D DR R DR D DL L + AC"
    private const val G2 = "D DR R D DR R + AC"
    private const val G3 = "D DL L DL D DR R + BD"

    val PLAYERS: List<Player> = listOf(
        Player("K-99", "QCF + AC", "QCB x2 + AC", "L + ABCD"),
        Player("IOR", "QCB + AC", "QCB x2 + BD", G1),
        Player("KYO", "QCF + AC", "QCF x2 + BD", G2),
        Player("RUG", "HCB + AC", "HCB + BD", "HCB x2 + BD"),
        Player("TER", "QCB + AC", "QCB x2 + BD", G1),
        Player("MAI", "QCF + BD", "QCB x2 + AC", G3),
        Player("ATH", "QCF + BD", "QCB x2 + AC", G3),
        Player("KIM", "QCF + AC", "DP + BD", "QCF x2 + AC"),
        Player("BEN", "QCF + AC", "QCF x2 + AC", "D DR R DR D DL L + BD"),
        Player("DAI", "HCB + AC", "HCB + BD", "HCB x2 + AC"),
        Player("RYO", "QCB + AC", "QCB x2 + BD", G1),
        Player("ROB", "QCB + AC", "QCB x2 + BD", G1),
        Player("YUR", "QCF + BD", "QCB x2 + AC", G3),
        Player("LEO", "QCF + BD", "QCB x2 + AC", G3),
        Player("RAL", "HCB + AC", "HCB + BD", "HCB x2 + BD"),
        Player("CLK", "HCB + AC", "HCB + BD", "HCB x2 + AC"),
        Player("CHR", "HCB + AC", "HCB + BD", "HCB x2 + AC"),
        Player("SHR", "HCB + AC", "HCB + BD", "HCB x2 + BD"),
        Player("YSH", "HCB + AC", "HCB + BD", "HCB x2 + ABCD"),
        Player("VAN", "QCF + AC", "QCF x2 + BD", G2),
        Player("RAM", "QCB + BD", "QCF x2 + BD", "D DL L D DL L + AC"),
        Player("ANG", "QCB + AC", "QCB x2 + BD", "HCB + BCD"),
        Player("KUL", "QCF + BD", "QCB x2 + AC", G3),
        Player("WHP", "QCF + AC", "QCF x2 + BD", G2),
        Player("MAX", "QCF + BD", "HCB + AC", "D DL L DL D DR R + AC"),
        Player("GEE", "QCB + AC", "HCB + BD", "D DR R D DR R + BD"),
        Player("KRA", "QCF + BD", "HCB + BD", "HCB x2 + ABCD"),
        Player("MRB", "QCF + AC", "QCF x2 + BD", "HCB x2 + AC"),
        Player("RYU", "QCF + AC", "QCF x2 + AC", "QCF x2 + ABCD"),
        Player("KEN", "DP + AC", "QCF x2 + AC", "QCF x2 + BD"),
        Player("AKU", "QCF + BD", "QCF x2 + BD", "D DR R D DR R + ABCD")
    )

    fun find(code: String): Player? = PLAYERS.firstOrNull { it.code == code }

    /** custom = the three user sequences (DM, SDM, HSDM) used when code == CUSTOM. */
    fun sequenceFor(code: String, tier: Int, custom: Array<String>): String =
        if (code == CUSTOM) custom.getOrElse(tier) { "" } else (find(code) ?: PLAYERS[0]).seq(tier)

    fun stepsFor(code: String, tier: Int, custom: Array<String>): List<GamepadEngine.MacroStep>? {
        val s = sequenceFor(code, tier, custom)
        if (s.isBlank()) return null
        return parse(s)
    }

    private val ARROWS = mapOf(
        "U" to "\u2191", "D" to "\u2193", "L" to "\u2190", "R" to "\u2192",
        "UL" to "\u2196", "UR" to "\u2197", "DL" to "\u2199", "DR" to "\u2198"
    )

    /** Human readable version of a sequence (letters -> arrows). */
    fun pretty(seq: String): String =
        seq.trim().split(' ').filter { it.isNotEmpty() }.joinToString(" ") { ARROWS[it.uppercase()] ?: it }

    private fun expand(tok: String): List<Int>? = when (tok) {
        "N" -> listOf(0)
        "U", "UP" -> listOf(Dir.UP)
        "D", "DOWN" -> listOf(Dir.DOWN)
        "L", "B" -> listOf(Dir.LEFT)
        "R", "F" -> listOf(Dir.RIGHT)
        "UL", "UB" -> listOf(Dir.UP or Dir.LEFT)
        "UR", "UF" -> listOf(Dir.UP or Dir.RIGHT)
        "DL", "DB" -> listOf(Dir.DOWN or Dir.LEFT)
        "DR", "DF" -> listOf(Dir.DOWN or Dir.RIGHT)
        "QCF" -> listOf(Dir.DOWN, Dir.DOWN or Dir.RIGHT, Dir.RIGHT)
        "QCB" -> listOf(Dir.DOWN, Dir.DOWN or Dir.LEFT, Dir.LEFT)
        "HCF" -> listOf(Dir.LEFT, Dir.DOWN or Dir.LEFT, Dir.DOWN, Dir.DOWN or Dir.RIGHT, Dir.RIGHT)
        "HCB" -> listOf(Dir.RIGHT, Dir.DOWN or Dir.RIGHT, Dir.DOWN, Dir.DOWN or Dir.LEFT, Dir.LEFT)
        "DP" -> listOf(Dir.RIGHT, Dir.DOWN, Dir.DOWN or Dir.RIGHT)
        "RDP" -> listOf(Dir.LEFT, Dir.DOWN, Dir.DOWN or Dir.LEFT)
        else -> null
    }

    /**
     * Converts a sequence to timed steps: every directional step lasts ~25ms, the last direction is held
     * together with the buttons for ~40ms. Returns null when the text is invalid.
     */
    fun parse(input: String): List<GamepadEngine.MacroStep>? {
        val sb = StringBuilder()
        for (ch in input.uppercase()) {
            when (ch) {
                '\u2191' -> sb.append(" U ")
                '\u2193' -> sb.append(" D ")
                '\u2190' -> sb.append(" L ")
                '\u2192' -> sb.append(" R ")
                '\u2196' -> sb.append(" UL ")
                '\u2197' -> sb.append(" UR ")
                '\u2199' -> sb.append(" DL ")
                '\u2198' -> sb.append(" DR ")
                '\u00D7' -> sb.append('X')
                else -> sb.append(ch)
            }
        }
        val parts = sb.toString().split("+")
        if (parts.size > 2) return null
        val btnPart = if (parts.size == 2) parts[1] else ""

        val dirs = ArrayList<Int>()
        var lastExp: List<Int> = emptyList()
        val repeat = Regex("^X(\\d+)$")
        for (tok in parts[0].split(' ', ',', '\t', '-', '>').filter { it.isNotEmpty() }) {
            val m = repeat.find(tok)
            if (m != null) {
                val n = m.groupValues[1].toIntOrNull() ?: return null
                if (n < 1 || n > 4 || lastExp.isEmpty()) return null
                for (i in 1 until n) dirs.addAll(lastExp)
                continue
            }
            val exp = expand(tok) ?: return null
            dirs.addAll(exp)
            lastExp = exp
        }

        var mask = 0
        for (ch in btnPart) {
            when (ch) {
                'A' -> mask = mask or Btn.A
                'B' -> mask = mask or Btn.B
                'C' -> mask = mask or Btn.X
                'D' -> mask = mask or Btn.Y
                ' ', ',' -> {}
                else -> return null
            }
        }
        if (dirs.isEmpty() && mask == 0) return null
        if (dirs.size > 24) return null

        val steps = ArrayList<GamepadEngine.MacroStep>()
        if (dirs.isEmpty()) {
            steps.add(GamepadEngine.MacroStep(0, mask, GamepadEngine.MACRO_FINAL_HOLD_MS))
        } else {
            for (i in 0 until dirs.size - 1) steps.add(GamepadEngine.MacroStep(dirs[i], 0, GamepadEngine.MACRO_STEP_MS))
            steps.add(GamepadEngine.MacroStep(dirs[dirs.size - 1], mask, GamepadEngine.MACRO_FINAL_HOLD_MS))
        }
        return steps
    }
}
'''

KOTLIN['Prefs.kt'] = r'''package com.neonpad.gamepad

import android.content.Context
import org.json.JSONObject

class Prefs(ctx: Context) {
    private val app = ctx.applicationContext
    private val sp = app.getSharedPreferences("neonpad", Context.MODE_PRIVATE)
    private val named = app.getSharedPreferences("neonpad_profiles", Context.MODE_PRIVATE)

    var mode: Mode
        get() = if (sp.getString("mode", "KOF") == "KOF") Mode.KOF else Mode.STANDARD
        set(v) { sp.edit().putString("mode", v.name).apply() }

    var autoConnect: Boolean
        get() = sp.getBoolean("auto_connect", true)
        set(v) { sp.edit().putBoolean("auto_connect", v).apply() }

    var facingLeft: Boolean
        get() = sp.getBoolean("facing_left", false)
        set(v) { sp.edit().putBoolean("facing_left", v).apply() }

    /** Selected player codename (or MacroLibrary.CUSTOM). */
    var player: String
        get() = sp.getString("player", MacroLibrary.DEFAULT_CODE) ?: MacroLibrary.DEFAULT_CODE
        set(v) { sp.edit().putString("player", v).apply() }

    fun customSeq(tier: Int): String = sp.getString("custom_seq_$tier", "") ?: ""

    fun setCustomSeq(tier: Int, v: String) {
        sp.edit().putString("custom_seq_$tier", v).apply()
    }

    fun customSeqs(): Array<String> = arrayOf(customSeq(0), customSeq(1), customSeq(2))

    var lastHost: String?
        get() = sp.getString("last_host", null)
        set(v) { sp.edit().putString("last_host", v).apply() }

    var origBtName: String?
        get() = sp.getString("orig_bt_name", null)
        set(v) { sp.edit().putString("orig_bt_name", v).apply() }

    // ---- current profile -------------------------------------------------
    fun loadProfile(): Profile {
        val s = sp.getString("profile2", null) ?: return Profile()
        return try {
            Profile.fromJson(JSONObject(s))
        } catch (e: Exception) {
            Profile()
        }
    }

    fun saveProfile(p: Profile) {
        sp.edit().putString("profile2", p.toJson().toString()).apply()
    }

    // ---- named local profiles --------------------------------------------
    fun profileNames(): List<String> = named.all.keys.sorted()

    fun saveNamed(name: String, p: Profile) {
        named.edit().putString(name, p.toJson().toString()).apply()
    }

    fun loadNamed(name: String): Profile? {
        val s = named.getString(name, null) ?: return null
        return try {
            Profile.fromJson(JSONObject(s))
        } catch (e: Exception) {
            null
        }
    }

    fun deleteNamed(name: String) {
        named.edit().remove(name).apply()
    }
}
'''

KOTLIN['GamepadView.kt'] = r'''package com.neonpad.gamepad

import android.content.Context
import android.graphics.Bitmap
import android.graphics.BitmapShader
import android.graphics.Canvas
import android.graphics.Color
import android.graphics.CornerPathEffect
import android.graphics.LinearGradient
import android.graphics.Paint
import android.graphics.Path
import android.graphics.RadialGradient
import android.graphics.RectF
import android.graphics.Shader
import android.graphics.Typeface
import android.view.MotionEvent
import android.view.View
import kotlin.math.abs
import kotlin.math.hypot
import kotlin.math.max

/**
 * One custom view draws and handles every control (cheap on RAM, no allocations while drawing).
 * Visual style: iOS frosted glass (translucent multi-stop fill, top specular highlight, neon glow on touch).
 * Touch: true multi-touch, historical samples are replayed so fast diagonal slides are never skipped.
 */
class GamepadView(context: Context) : View(context) {

    interface Host {
        fun onLedTap()
        fun onSettingsTap()
        fun onMacroPress(tier: Int)
        fun onFlipPress()
        fun onSelectionChanged(def: ControlDef?, spec: ControlSpec?)
        fun onLayoutEdited()
    }

    private class Ctl(val def: ControlDef, val spec: ControlSpec, val slot: Int) {
        var cx = 0f
        var cy = 0f
        var w = 0f
        var h = 0f
        var pointer = -1
        var pressed = false
        var dir = 0
        var kx = 0f
        var ky = 0f
        val path = Path()
        var effect: CornerPathEffect? = null
        var body: Shader? = null
        var gloss: Shader? = null
        var knob: Shader? = null
        val glossRect = RectF()
    }

    // ------------------------------------------------------------------ public state

    var host: Host? = null
    var haptics: Haptics? = null

    var profile: Profile = Profile()
        set(value) {
            field = value
            selectedId = null
            rebuild()
            buildBackground()
            host?.onSelectionChanged(null, null)
        }

    var mode: Mode = Mode.STANDARD
        set(value) {
            field = value
            selectedId = null
            rebuild()
            host?.onSelectionChanged(null, null)
        }

    var editMode: Boolean = false
        set(value) {
            if (field != value) {
                cancelAll()
                field = value
                selectedId = null
                host?.onSelectionChanged(null, null)
                invalidate()
            }
        }

    var facingLeft: Boolean = false
        set(value) {
            field = value
            for (c in ctls) if (c.def.kind == Kind.JOY && c.pointer != -1) pushDir(c)
            invalidate()
        }

    var inputTester: Boolean = false
        set(value) {
            field = value
            GamepadEngine.listener = if (value) invalidator else null
            invalidate()
        }

    /** Codename of the selected player, shown under DM / SDM / HSDM. */
    var playerLabel: String = "K-99"
        set(value) {
            field = value
            invalidate()
        }

    private var ledOn = false

    fun setStatus(connected: Boolean) {
        ledOn = connected
        invalidate()
    }

    /** Call after the background theme (or colours) changed. */
    fun applyTheme() {
        buildBackground()
        for (c in ctls) shade(c)
        buildFixed()
        invalidate()
    }

    // ------------------------------------------------------------------ internals

    private val invalidator: () -> Unit = { postInvalidateOnAnimation() }
    private val dens = resources.displayMetrics.density

    private var ctls: Array<Ctl> = emptyArray()
    private val ptrCtl = arrayOfNulls<Ctl>(32)
    private val slideActive = BooleanArray(32)
    private val fixedDown = IntArray(32)
    private var selectedId: String? = null

    private var dragCtl: Ctl? = null
    private var dragPointer = -1
    private var dragDX = 0f
    private var dragDY = 0f

    private var insL = 0
    private var insT = 0
    private var insR = 0
    private var insB = 0
    private var sl = 0f
    private var st = 0f
    private var sw = 1f
    private var sh = 1f

    private val gearRect = RectF()
    private val ledRect = RectF()
    private var gearBody: Shader? = null
    private var gearGloss: Shader? = null
    private var bgBitmap: Bitmap? = null

    private val bgPaint = Paint()
    private val fill = Paint(Paint.ANTI_ALIAS_FLAG).apply { style = Paint.Style.FILL }
    private val hi = Paint(Paint.ANTI_ALIAS_FLAG).apply { style = Paint.Style.FILL }
    private val stroke = Paint(Paint.ANTI_ALIAS_FLAG).apply {
        style = Paint.Style.STROKE
        strokeCap = Paint.Cap.ROUND
        strokeJoin = Paint.Join.ROUND
    }
    private val txt = Paint(Paint.ANTI_ALIAS_FLAG).apply {
        textAlign = Paint.Align.CENTER
        typeface = Typeface.create(Typeface.DEFAULT, Typeface.BOLD)
    }
    private val rect = RectF()
    private val tmp = Path()

    init {
        keepScreenOn = true
    }

    // ------------------------------------------------------------------ build / layout

    private fun rebuild() {
        cancelAll()
        val defs = Controls.defs(mode)
        val specs = profile.specs(mode)
        ctls = Array(defs.size) { i ->
            val d = defs[i]
            Ctl(d, specs.first { it.id == d.id }, i)
        }
        relayout()
        invalidate()
    }

    fun setSafeInsets(l: Int, t: Int, r: Int, b: Int) {
        insL = l
        insT = t
        insR = r
        insB = b
        relayout()
        invalidate()
    }

    override fun onSizeChanged(w: Int, h: Int, oldw: Int, oldh: Int) {
        super.onSizeChanged(w, h, oldw, oldh)
        relayout()
        buildBackground()
    }

    private fun relayout() {
        sl = insL.toFloat()
        st = insT.toFloat()
        sw = max(1f, (width - insL - insR).toFloat())
        sh = max(1f, (height - insT - insB).toFloat())
        for (c in ctls) place(c)
        val m = 12f * dens
        val gs = 34f * dens
        val top = st + m * 0.6f
        gearRect.set(sl + sw - m - gs, top, sl + sw - m, top + gs)
        val ls = 10f * dens
        val gy = gearRect.centerY()
        ledRect.set(gearRect.left - 14f * dens - ls, gy - ls / 2f, gearRect.left - 14f * dens, gy + ls / 2f)
        buildFixed()
    }

    private fun place(c: Ctl) {
        val base = sh * c.def.size * c.spec.scale
        c.h = base
        c.w = base * c.def.aspect
        c.cx = sl + c.spec.x * sw
        c.cy = st + c.spec.y * sh
        if (c.def.kind == Kind.DPAD) buildCross(c)
        shade(c)
    }

    private fun buildCross(c: Ctl) {
        val l = c.w / 2f
        val t = l * 0.34f
        val x = c.cx
        val y = c.cy
        val p = c.path
        p.reset()
        p.moveTo(x - t, y - l)
        p.lineTo(x + t, y - l)
        p.lineTo(x + t, y - t)
        p.lineTo(x + l, y - t)
        p.lineTo(x + l, y + t)
        p.lineTo(x + t, y + t)
        p.lineTo(x + t, y + l)
        p.lineTo(x - t, y + l)
        p.lineTo(x - t, y + t)
        p.lineTo(x - l, y + t)
        p.lineTo(x - l, y - t)
        p.lineTo(x - t, y - t)
        p.close()
        c.effect = CornerPathEffect(l * 0.12f)
    }

    /** Builds the cached glass shaders of one control (position / colour dependent). */
    private fun shade(c: Ctl) {
        val base = colorFor(c)
        val top = c.cy - c.h / 2f
        val bot = c.cy + c.h / 2f
        c.body = LinearGradient(
            0f, top, 0f, bot,
            intArrayOf(argb(Color.WHITE, 0.22f), argb(base, 0.10f), argb(base, 0.24f)),
            floatArrayOf(0f, 0.55f, 1f), Shader.TileMode.CLAMP
        )
        val r = c.h / 2f
        if (c.def.kind == Kind.DPAD) {
            c.glossRect.set(c.cx - c.w / 2f, c.cy - c.w / 2f, c.cx + c.w / 2f, c.cy - c.w * 0.08f)
        } else if (c.def.aspect == 1f) {
            c.glossRect.set(c.cx - r * 0.76f, c.cy - r * 0.93f, c.cx + r * 0.76f, c.cy - r * 0.12f)
        } else {
            c.glossRect.set(c.cx - c.w / 2f + c.h * 0.14f, top + c.h * 0.07f, c.cx + c.w / 2f - c.h * 0.14f, c.cy - c.h * 0.02f)
        }
        c.gloss = LinearGradient(0f, c.glossRect.top, 0f, c.glossRect.bottom, 0x55FFFFFF, 0x00FFFFFF, Shader.TileMode.CLAMP)
        if (c.def.kind == Kind.JOY) {
            val kr = r * 0.30f
            c.knob = RadialGradient(
                -kr * 0.3f, -kr * 0.35f, kr * 1.25f,
                intArrayOf(0xA0FFFFFF.toInt(), argb(base, 0.40f), argb(base, 0.14f)),
                floatArrayOf(0f, 0.55f, 1f), Shader.TileMode.CLAMP
            )
        }
    }

    private fun buildFixed() {
        val g = gearRect
        gearBody = LinearGradient(
            0f, g.top, 0f, g.bottom,
            intArrayOf(0x40FFFFFF, 0x14FFFFFF, 0x26FFFFFF), floatArrayOf(0f, 0.55f, 1f), Shader.TileMode.CLAMP
        )
        gearGloss = LinearGradient(0f, g.top, 0f, g.centerY(), 0x55FFFFFF, 0x00FFFFFF, Shader.TileMode.CLAMP)
    }

    // ------------------------------------------------------------------ selection API (edit bar)

    private fun selectedCtl(): Ctl? {
        val id = selectedId ?: return null
        for (c in ctls) if (c.def.id == id) return c
        return null
    }

    fun select(id: String?) {
        selectedId = id
        val c = selectedCtl()
        host?.onSelectionChanged(c?.def, c?.spec)
        invalidate()
    }

    fun selectedSpec(): ControlSpec? = selectedCtl()?.spec

    fun refreshSelected() {
        selectedCtl()?.let { place(it) }
        invalidate()
    }

    // ------------------------------------------------------------------ colours / drawing helpers

    private fun colorFor(c: Ctl): Int {
        val i = c.spec.color
        return if (i in 0..7) Neon.SWATCHES[i] else Neon.themeColor(profile.theme, c.def)
    }

    private fun argb(color: Int, a: Float): Int =
        (color and 0x00FFFFFF) or ((a.coerceIn(0f, 1f) * 255f).toInt() shl 24)

    private fun lighten(color: Int): Int {
        val r = (color shr 16) and 0xFF
        val g = (color shr 8) and 0xFF
        val b = color and 0xFF
        val nr = r + ((255 - r) * 0.45f).toInt()
        val ng = g + ((255 - g) * 0.45f).toInt()
        val nb = b + ((255 - b) * 0.45f).toInt()
        return (0xFF shl 24) or (nr shl 16) or (ng shl 8) or nb
    }

    private fun glowCircle(cv: Canvas, x: Float, y: Float, r: Float, color: Int, a: Float, w: Float) {
        stroke.pathEffect = null
        stroke.color = argb(color, a * 0.10f)
        stroke.strokeWidth = w * 5f
        cv.drawCircle(x, y, r, stroke)
        stroke.color = argb(color, a * 0.22f)
        stroke.strokeWidth = w * 2.6f
        cv.drawCircle(x, y, r, stroke)
        stroke.color = argb(color, a)
        stroke.strokeWidth = w
        cv.drawCircle(x, y, r, stroke)
    }

    private fun glowRect(cv: Canvas, r: RectF, rad: Float, color: Int, a: Float, w: Float) {
        stroke.pathEffect = null
        stroke.color = argb(color, a * 0.10f)
        stroke.strokeWidth = w * 5f
        cv.drawRoundRect(r, rad, rad, stroke)
        stroke.color = argb(color, a * 0.22f)
        stroke.strokeWidth = w * 2.6f
        cv.drawRoundRect(r, rad, rad, stroke)
        stroke.color = argb(color, a)
        stroke.strokeWidth = w
        cv.drawRoundRect(r, rad, rad, stroke)
    }

    private fun glowPath(cv: Canvas, p: Path, color: Int, a: Float, w: Float, fx: CornerPathEffect?) {
        stroke.pathEffect = fx
        stroke.color = argb(color, a * 0.10f)
        stroke.strokeWidth = w * 5f
        cv.drawPath(p, stroke)
        stroke.color = argb(color, a * 0.22f)
        stroke.strokeWidth = w * 2.6f
        cv.drawPath(p, stroke)
        stroke.color = argb(color, a)
        stroke.strokeWidth = w
        cv.drawPath(p, stroke)
        stroke.pathEffect = null
    }

    private fun drawLabel(cv: Canvas, text: String, x: Float, y: Float, size: Float, color: Int) {
        txt.textSize = size
        txt.color = color
        txt.textAlign = Paint.Align.CENTER
        cv.drawText(text, x, y - (txt.ascent() + txt.descent()) / 2f, txt)
    }

    private fun tri(cv: Canvas, x: Float, y: Float, vx: Float, vy: Float, s: Float) {
        val px = -vy
        val py = vx
        tmp.reset()
        tmp.moveTo(x + vx * s, y + vy * s)
        tmp.lineTo(x - vx * s * 0.6f + px * s * 0.9f, y - vy * s * 0.6f + py * s * 0.9f)
        tmp.lineTo(x - vx * s * 0.6f - px * s * 0.9f, y - vy * s * 0.6f - py * s * 0.9f)
        tmp.close()
        cv.drawPath(tmp, fill)
    }

    // ------------------------------------------------------------------ procedural backgrounds

    private fun buildBackground() {
        bgBitmap?.recycle()
        bgBitmap = null
        val w = width
        val h = height
        if (w <= 0 || h <= 0 || profile.theme == 4) return
        val bm = try {
            Bitmap.createBitmap(w, h, Bitmap.Config.RGB_565)
        } catch (t: Throwable) {
            return
        }
        try {
            val c = Canvas(bm)
            when (profile.theme) {
                0 -> bgGrid(c, w.toFloat(), h.toFloat())
                1 -> bgKevlar(c, w.toFloat(), h.toFloat())
                2 -> bgSynth(c, w.toFloat(), h.toFloat())
                else -> bgSteel(c, w.toFloat(), h.toFloat())
            }
            bgBitmap = bm
        } catch (t: Throwable) {
            bm.recycle()
        }
    }

    private fun bgGrid(c: Canvas, w: Float, h: Float) {
        val p = Paint(Paint.ANTI_ALIAS_FLAG)
        p.shader = LinearGradient(0f, 0f, 0f, h, 0xFF02040A.toInt(), 0xFF0B1226.toInt(), Shader.TileMode.CLAMP)
        c.drawRect(0f, 0f, w, h, p)
        p.shader = null
        p.style = Paint.Style.STROKE
        p.strokeWidth = max(1f, dens * 0.8f)
        val step = 34f * dens
        var i = 0
        var x = 0f
        while (x <= w) {
            p.color = if (i % 4 == 0) 0x3300F0FF else 0x1500F0FF
            c.drawLine(x, 0f, x, h, p)
            x += step
            i++
        }
        i = 0
        var y = 0f
        while (y <= h) {
            p.color = if (i % 4 == 0) 0x3300F0FF else 0x1500F0FF
            c.drawLine(0f, y, w, y, p)
            y += step
            i++
        }
        p.style = Paint.Style.FILL
        p.shader = RadialGradient(w / 2f, h * 1.05f, h * 0.95f, 0x40FF2BD6, 0x00FF2BD6, Shader.TileMode.CLAMP)
        c.drawRect(0f, 0f, w, h, p)
    }

    private fun bgKevlar(c: Canvas, w: Float, h: Float) {
        val t = max(4, (3f * dens).toInt()) * 2
        val tile = Bitmap.createBitmap(t, t, Bitmap.Config.RGB_565)
        val tc = Canvas(tile)
        val b = t / 2f
        val tp = Paint(Paint.ANTI_ALIAS_FLAG)
        tp.color = 0xFF0B0C0F.toInt()
        tc.drawRect(0f, 0f, t.toFloat(), t.toFloat(), tp)
        val light = intArrayOf(0xFF23262D.toInt(), 0xFF0F1013.toInt())
        val dark = intArrayOf(0xFF0F1013.toInt(), 0xFF1A1C21.toInt())
        for (k in 0 until 4) {
            val bx = (k % 2) * b
            val by = (k / 2) * b
            val diag = (k % 2) == (k / 2)
            val cols = if (diag) light else dark
            tp.shader = LinearGradient(0f, by, 0f, by + b, cols[0], cols[1], Shader.TileMode.CLAMP)
            tc.drawRect(bx, by, bx + b, by + b, tp)
        }
        tp.shader = null
        val p = Paint()
        p.shader = BitmapShader(tile, Shader.TileMode.REPEAT, Shader.TileMode.REPEAT)
        c.drawRect(0f, 0f, w, h, p)
        tile.recycle()
        val v = Paint(Paint.ANTI_ALIAS_FLAG)
        v.shader = RadialGradient(
            w / 2f, h / 2f, max(w, h) * 0.75f, 0x00000000, 0xB0000000.toInt(), Shader.TileMode.CLAMP
        )
        c.drawRect(0f, 0f, w, h, v)
    }

    private fun bgSynth(c: Canvas, w: Float, h: Float) {
        val hz = h * 0.58f
        val p = Paint(Paint.ANTI_ALIAS_FLAG)
        p.shader = LinearGradient(
            0f, 0f, 0f, hz,
            intArrayOf(0xFF07000F.toInt(), 0xFF240A45.toInt(), 0xFF8A1E8F.toInt()),
            floatArrayOf(0f, 0.65f, 1f), Shader.TileMode.CLAMP
        )
        c.drawRect(0f, 0f, w, hz, p)
        p.shader = LinearGradient(0f, hz, 0f, h, 0xFF14002A.toInt(), 0xFF05000A.toInt(), Shader.TileMode.CLAMP)
        c.drawRect(0f, hz, w, h, p)

        // sun with scan-line cuts
        val sr = h * 0.26f
        val scy = hz - sr * 0.35f
        c.save()
        c.clipRect(0f, 0f, w, hz)
        p.shader = LinearGradient(0f, scy - sr, 0f, scy + sr, 0xFFFFC400.toInt(), 0xFFFF2BD6.toInt(), Shader.TileMode.CLAMP)
        c.drawCircle(w / 2f, scy, sr, p)
        p.shader = null
        p.color = 0xFF2A0A4A.toInt()
        for (k in 1..4) {
            val yy = scy + k * sr * 0.17f
            c.drawRect(w / 2f - sr, yy, w / 2f + sr, yy + k * dens * 1.3f, p)
        }
        c.restore()

        // horizon glow
        p.shader = LinearGradient(
            0f, hz - h * 0.05f, 0f, hz + h * 0.03f,
            intArrayOf(0x00FF2BD6, 0x66FF2BD6, 0x00FF2BD6), floatArrayOf(0f, 0.6f, 1f), Shader.TileMode.CLAMP
        )
        c.drawRect(0f, hz - h * 0.05f, w, hz + h * 0.03f, p)
        p.shader = null

        // perspective grid
        c.save()
        c.clipRect(0f, hz, w, h)
        p.style = Paint.Style.STROKE
        p.strokeWidth = max(1f, dens * 1.1f)
        p.color = 0x99FF2BD6.toInt()
        for (k in 1..10) {
            val f = k / 10f
            val y = hz + (h - hz) * f * f
            c.drawLine(0f, y, w, y, p)
        }
        for (i in -12..12) {
            c.drawLine(w / 2f + i * w * 0.012f, hz, w / 2f + i * w * 0.14f, h, p)
        }
        c.restore()
    }

    private fun bgSteel(c: Canvas, w: Float, h: Float) {
        val p = Paint(Paint.ANTI_ALIAS_FLAG)
        p.shader = LinearGradient(
            0f, 0f, 0f, h,
            intArrayOf(0xFF2B3039.toInt(), 0xFF14181E.toInt(), 0xFF1D222A.toInt()),
            floatArrayOf(0f, 0.55f, 1f), Shader.TileMode.CLAMP
        )
        c.drawRect(0f, 0f, w, h, p)
        p.shader = null
        p.style = Paint.Style.STROKE
        p.strokeWidth = 1f
        val rnd = java.util.Random(7)
        var y = 0f
        while (y < h) {
            p.color = if (rnd.nextInt(3) == 0) 0x18FFFFFF else 0x12000000
            c.drawLine(0f, y, w, y, p)
            y += 2f
        }
        p.style = Paint.Style.FILL
        val m = 18f * dens
        val rs = 5f * dens
        for (k in 0 until 4) {
            val x = if (k % 2 == 0) m else w - m
            val yy = if (k < 2) m else h - m
            p.shader = RadialGradient(x - rs * 0.3f, yy - rs * 0.3f, rs * 1.3f, 0xFFC9CED6.toInt(), 0xFF3A4048.toInt(), Shader.TileMode.CLAMP)
            c.drawCircle(x, yy, rs, p)
            p.shader = null
            p.style = Paint.Style.STROKE
            p.strokeWidth = max(1f, dens)
            p.color = 0xAA1A1D22.toInt()
            c.drawLine(x - rs * 0.6f, yy + rs * 0.3f, x + rs * 0.6f, yy - rs * 0.3f, p)
            p.style = Paint.Style.FILL
        }
        p.shader = RadialGradient(w / 2f, h / 2f, max(w, h) * 0.8f, 0x00000000, 0x99000000.toInt(), Shader.TileMode.CLAMP)
        c.drawRect(0f, 0f, w, h, p)
    }

    // ------------------------------------------------------------------ drawing

    override fun onDraw(canvas: Canvas) {
        val bg = bgBitmap
        if (bg != null) canvas.drawBitmap(bg, 0f, 0f, bgPaint) else canvas.drawColor(Color.BLACK)
        for (c in ctls) {
            if (!c.spec.visible && !editMode) continue
            drawControl(canvas, c)
        }
        drawFixed(canvas)
        if (inputTester) drawTester(canvas)
    }

    private fun drawControl(cv: Canvas, c: Ctl) {
        val ghost = !c.spec.visible
        val base = colorFor(c)
        val a = if (ghost) 0.30f else (c.spec.alpha * profile.neon).coerceIn(0.08f, 1f)
        when (c.def.kind) {
            Kind.DPAD -> drawDpad(cv, c, base, a)
            Kind.JOY -> drawJoy(cv, c, base, a)
            Kind.FLIP -> drawFlip(cv, c, base, a)
            else -> drawKey(cv, c, base, a)
        }
        if (editMode && c.def.id == selectedId) {
            stroke.pathEffect = null
            stroke.color = Color.WHITE
            stroke.strokeWidth = 1.5f * dens
            val pad = 8f * dens
            rect.set(c.cx - c.w / 2f - pad, c.cy - c.h / 2f - pad, c.cx + c.w / 2f + pad, c.cy + c.h / 2f + pad)
            cv.drawRoundRect(rect, pad, pad, stroke)
        }
    }

    private fun strokeShape(cv: Canvas, circle: Boolean, c: Ctl) {
        val r = c.h / 2f
        if (circle) cv.drawCircle(c.cx, c.cy, r, stroke) else cv.drawRoundRect(rect, r, r, stroke)
    }

    /** Frosted glass body shared by round keys, pills, macro and flip buttons. */
    private fun drawGlassBody(cv: Canvas, c: Ctl, base: Int, a: Float) {
        val circle = c.def.aspect == 1f
        val r = c.h / 2f
        rect.set(c.cx - c.w / 2f, c.cy - c.h / 2f, c.cx + c.w / 2f, c.cy + c.h / 2f)

        fill.shader = c.body
        fill.alpha = (a * 255f).toInt()
        if (circle) cv.drawCircle(c.cx, c.cy, r, fill) else cv.drawRoundRect(rect, r, r, fill)
        fill.shader = null

        if (c.pressed) {
            fill.color = argb(base, 0.38f * a)
            if (circle) cv.drawCircle(c.cx, c.cy, r, fill) else cv.drawRoundRect(rect, r, r, fill)
        }

        hi.shader = c.gloss
        hi.alpha = (a * 255f).toInt()
        if (circle) cv.drawOval(c.glossRect, hi) else cv.drawRoundRect(c.glossRect, c.h * 0.35f, c.h * 0.35f, hi)

        stroke.pathEffect = null
        if (c.pressed) {
            if (circle) glowCircle(cv, c.cx, c.cy, r, base, 1f, 2.2f * dens) else glowRect(cv, rect, r, base, 1f, 2.2f * dens)
        } else {
            stroke.strokeWidth = 5f * dens
            stroke.color = argb(base, 0.07f * a)
            strokeShape(cv, circle, c)
            stroke.strokeWidth = 1.3f * dens
            stroke.color = argb(base, 0.60f * a)
            strokeShape(cv, circle, c)
        }

        val inset = 1.8f * dens
        stroke.strokeWidth = dens
        stroke.color = argb(Color.WHITE, 0.28f * a)
        if (circle) {
            cv.drawCircle(c.cx, c.cy, r - inset, stroke)
        } else {
            rect.inset(inset, inset)
            cv.drawRoundRect(rect, r - inset, r - inset, stroke)
        }
    }

    private fun drawKey(cv: Canvas, c: Ctl, base: Int, a: Float) {
        drawGlassBody(cv, c, base, a)
        val circle = c.def.aspect == 1f
        val textColor = if (c.pressed) Color.WHITE else argb(lighten(base), max(a, 0.85f))
        if (c.def.kind == Kind.MACRO) {
            val len = c.def.label.length
            val size = if (len <= 2) c.h * 0.30f else if (len == 3) c.h * 0.26f else c.h * 0.22f
            drawLabel(cv, c.def.label, c.cx, c.cy - c.h * 0.07f, size, textColor)
            val sub = playerLabel
            val ss = if (sub.length > 4) c.h * 0.11f else c.h * 0.14f
            drawLabel(cv, sub, c.cx, c.cy + c.h * 0.24f, ss, argb(Color.WHITE, 0.60f * max(a, 0.6f)))
        } else {
            val len = c.def.label.length
            val size = if (!circle) c.h * 0.38f else if (len <= 1) c.h * 0.46f else if (len == 2) c.h * 0.36f else c.h * 0.28f
            drawLabel(cv, c.def.label, c.cx, c.cy, size, textColor)
        }
        if (c.spec.turbo && c.def.kind == Kind.BUTTON) {
            drawLabel(cv, "T", c.cx + c.w * 0.32f, c.cy - c.h * 0.30f, c.h * 0.20f, Color.WHITE)
        }
    }

    private fun drawFlip(cv: Canvas, c: Ctl, base: Int, a: Float) {
        drawGlassBody(cv, c, base, a)
        val ax = c.w * 0.24f
        val dy = c.h * 0.13f
        val hd = c.w * 0.09f
        stroke.pathEffect = null
        stroke.strokeWidth = 2f * dens
        val lb = lighten(base)
        stroke.color = argb(lb, if (!facingLeft) 1f else 0.40f * a)
        cv.drawLine(c.cx - ax, c.cy - dy, c.cx + ax, c.cy - dy, stroke)
        cv.drawLine(c.cx + ax, c.cy - dy, c.cx + ax - hd, c.cy - dy - hd, stroke)
        cv.drawLine(c.cx + ax, c.cy - dy, c.cx + ax - hd, c.cy - dy + hd, stroke)
        stroke.color = argb(lb, if (facingLeft) 1f else 0.40f * a)
        cv.drawLine(c.cx + ax, c.cy + dy, c.cx - ax, c.cy + dy, stroke)
        cv.drawLine(c.cx - ax, c.cy + dy, c.cx - ax + hd, c.cy + dy - hd, stroke)
        cv.drawLine(c.cx - ax, c.cy + dy, c.cx - ax + hd, c.cy + dy + hd, stroke)
    }

    private fun drawDpad(cv: Canvas, c: Ctl, base: Int, a: Float) {
        fill.shader = c.body
        fill.alpha = (a * 255f).toInt()
        fill.pathEffect = c.effect
        cv.drawPath(c.path, fill)
        fill.pathEffect = null
        fill.shader = null

        cv.save()
        cv.clipPath(c.path)
        hi.shader = c.gloss
        hi.alpha = (a * 255f).toInt()
        cv.drawRect(c.glossRect, hi)
        cv.restore()

        val active = c.dir != 0
        if (active) {
            glowPath(cv, c.path, base, 1f, 2.2f * dens, c.effect)
        } else {
            stroke.pathEffect = c.effect
            stroke.strokeWidth = 5f * dens
            stroke.color = argb(base, 0.07f * a)
            cv.drawPath(c.path, stroke)
            stroke.strokeWidth = 1.3f * dens
            stroke.color = argb(base, 0.60f * a)
            cv.drawPath(c.path, stroke)
            stroke.pathEffect = null
        }
        val l = c.w / 2f
        val d = l * 0.68f
        val s = l * 0.16f
        val lb = lighten(base)
        for (i in 0 until 4) {
            val on = (c.dir and DIR4[i]) != 0
            fill.color = argb(lb, if (on) 1f else 0.40f * a)
            tri(cv, c.cx + DX4[i] * d, c.cy + DY4[i] * d, DX4[i], DY4[i], s)
        }
        fill.color = argb(Color.WHITE, 0.22f * a)
        cv.drawCircle(c.cx, c.cy, l * 0.09f, fill)
    }

    private fun drawJoy(cv: Canvas, c: Ctl, base: Int, a: Float) {
        val r = c.w / 2f
        fill.shader = c.body
        fill.alpha = (a * 255f).toInt()
        cv.drawCircle(c.cx, c.cy, r, fill)
        fill.shader = null
        hi.shader = c.gloss
        hi.alpha = (a * 255f).toInt()
        cv.drawOval(c.glossRect, hi)

        val touched = c.pointer != -1
        if (touched) {
            glowCircle(cv, c.cx, c.cy, r, base, 1f, 2.4f * dens)
        } else {
            stroke.pathEffect = null
            stroke.strokeWidth = 6f * dens
            stroke.color = argb(base, 0.07f * a)
            cv.drawCircle(c.cx, c.cy, r, stroke)
            stroke.strokeWidth = 1.4f * dens
            stroke.color = argb(base, 0.60f * a)
            cv.drawCircle(c.cx, c.cy, r, stroke)
        }
        stroke.pathEffect = null
        stroke.strokeWidth = dens
        stroke.color = argb(Color.WHITE, 0.24f * a)
        cv.drawCircle(c.cx, c.cy, r - 2f * dens, stroke)
        stroke.color = argb(base, 0.30f * a)
        cv.drawCircle(c.cx, c.cy, r * 0.62f, stroke)
        val dz = (profile.deadzone / max(0.5f, profile.sensitivity)) * r
        stroke.color = argb(Color.WHITE, 0.14f * a)
        cv.drawCircle(c.cx, c.cy, max(dz, 3f * dens), stroke)

        val lb = lighten(base)
        for (i in 0 until 8) {
            val on = c.dir == JBIT[i]
            fill.color = argb(lb, if (on) 1f else 0.40f * a)
            cv.drawCircle(c.cx + JX[i] * r * 0.82f, c.cy + JY[i] * r * 0.82f, r * (if (on) 0.06f else 0.035f), fill)
        }

        // glass knob (drawn in local coordinates around the finger position)
        val kr = r * 0.30f
        cv.save()
        cv.translate(c.cx + c.kx, c.cy + c.ky)
        fill.shader = c.knob
        fill.alpha = (max(a, 0.5f) * 255f).toInt()
        cv.drawCircle(0f, 0f, kr, fill)
        fill.shader = null
        if (touched) {
            glowCircle(cv, 0f, 0f, kr, base, 1f, 2f * dens)
        } else {
            stroke.strokeWidth = 1.3f * dens
            stroke.color = argb(base, 0.60f * a)
            cv.drawCircle(0f, 0f, kr, stroke)
        }
        stroke.strokeWidth = dens
        stroke.color = argb(Color.WHITE, 0.30f * a)
        cv.drawCircle(0f, 0f, kr - 1.6f * dens, stroke)
        rect.set(-kr * 0.55f, -kr * 0.92f, kr * 0.55f, -kr * 0.28f)
        fill.color = 0x55FFFFFF
        cv.drawOval(rect, fill)
        cv.restore()
    }

    private fun drawFixed(cv: Canvas) {
        val col = Neon.themePrimary(profile.theme)

        // glass settings chip with a gear icon
        val gx = gearRect.centerX()
        val gy = gearRect.centerY()
        val gr = gearRect.width() / 2f
        fill.shader = gearBody
        fill.alpha = 255
        cv.drawCircle(gx, gy, gr, fill)
        fill.shader = null
        hi.shader = gearGloss
        hi.alpha = 255
        rect.set(gx - gr * 0.76f, gy - gr * 0.93f, gx + gr * 0.76f, gy - gr * 0.12f)
        cv.drawOval(rect, hi)
        stroke.pathEffect = null
        stroke.strokeWidth = dens
        stroke.color = 0x4DFFFFFF
        cv.drawCircle(gx, gy, gr - dens * 0.5f, stroke)
        stroke.color = argb(col, 0.55f)
        stroke.strokeWidth = dens * 0.8f
        cv.drawCircle(gx, gy, gr - dens * 2.2f, stroke)
        stroke.color = 0xEEFFFFFF.toInt()
        stroke.strokeWidth = 1.8f * dens
        cv.drawCircle(gx, gy, gr * 0.30f, stroke)
        stroke.strokeWidth = 3.2f * dens
        for (i in 0 until 8) {
            cv.drawLine(
                gx + JX[i] * gr * 0.44f, gy + JY[i] * gr * 0.44f,
                gx + JX[i] * gr * 0.60f, gy + JY[i] * gr * 0.60f, stroke
            )
        }

        // tiny Bluetooth status LED
        val lc = if (ledOn) 0xFF00FF66.toInt() else 0xFFFF2255.toInt()
        val lx = ledRect.centerX()
        val ly = ledRect.centerY()
        val lr = ledRect.width() / 2f
        fill.color = lc
        cv.drawCircle(lx, ly, lr, fill)
        glowCircle(cv, lx, ly, lr, lc, 0.9f, 0.8f * dens)
    }

    private fun drawTester(cv: Canvas) {
        val rep = GamepadEngine.currentReport()
        val b = (rep[0].toInt() and 0xFF) or ((rep[1].toInt() and 0xFF) shl 8)
        val hat = (rep[2].toInt() and 0x0F).coerceIn(0, 8)
        val sb = StringBuilder()
        for (i in 0 until 16) if ((b and (1 shl i)) != 0) sb.append(Btn.NAMES[i]).append(' ')
        val l1 = "BTN: " + (if (sb.isEmpty()) "-" else sb.toString())
        val l2 = "HAT: " + HAT_NAMES[hat] + "    X: " + rep[3] + "    Y: " + rep[4]
        val l3 = "LINK: " + HidStatus.shortText()
        val ts = 12f * dens
        val pw = sw * 0.36f
        val ph = ts * 5.2f
        val x = sl + sw / 2f
        val y = st + sh * 0.30f
        rect.set(x - pw / 2f, y - ph / 2f, x + pw / 2f, y + ph / 2f)
        fill.shader = null
        fill.color = 0xD9161822.toInt()
        cv.drawRoundRect(rect, 14f * dens, 14f * dens, fill)
        stroke.pathEffect = null
        stroke.color = 0x33FFFFFF
        stroke.strokeWidth = dens
        cv.drawRoundRect(rect, 14f * dens, 14f * dens, stroke)
        drawLabel(cv, "INPUT TESTER", x, rect.top + ts * 0.9f, ts * 0.9f, 0xFF00F0FF.toInt())
        drawLabel(cv, l1, x, rect.top + ts * 2.2f, ts, Color.WHITE)
        drawLabel(cv, l2, x, rect.top + ts * 3.4f, ts, Color.WHITE)
        drawLabel(cv, l3, x, rect.top + ts * 4.5f, ts * 0.9f, 0xFFB8B8B8.toInt())
    }

    // ------------------------------------------------------------------ touch

    override fun onTouchEvent(e: MotionEvent): Boolean {
        when (e.actionMasked) {
            MotionEvent.ACTION_DOWN, MotionEvent.ACTION_POINTER_DOWN -> {
                val i = e.actionIndex
                onDown(e.getPointerId(i), e.getX(i), e.getY(i))
            }
            MotionEvent.ACTION_MOVE -> {
                val pc = e.pointerCount
                val hs = e.historySize
                for (h in 0 until hs) {
                    for (p in 0 until pc) onMove(e.getPointerId(p), e.getHistoricalX(p, h), e.getHistoricalY(p, h))
                }
                for (p in 0 until pc) onMove(e.getPointerId(p), e.getX(p), e.getY(p))
            }
            MotionEvent.ACTION_UP, MotionEvent.ACTION_POINTER_UP -> {
                val i = e.actionIndex
                onUp(e.getPointerId(i), e.getX(i), e.getY(i))
            }
            MotionEvent.ACTION_CANCEL -> cancelAll()
        }
        return true
    }

    private fun inRect(r: RectF, x: Float, y: Float, pad: Float): Boolean =
        x >= r.left - pad && x <= r.right + pad && y >= r.top - pad && y <= r.bottom + pad

    private fun hitFixed(x: Float, y: Float): Int {
        if (inRect(gearRect, x, y, 8f * dens)) return FIX_GEAR
        if (inRect(ledRect, x, y, 10f * dens)) return FIX_LED
        return 0
    }

    private fun fire(f: Int) {
        when (f) {
            FIX_LED -> host?.onLedTap()
            FIX_GEAR -> host?.onSettingsTap()
        }
    }

    private fun hitCtl(x: Float, y: Float, limit: Float, slideOnly: Boolean, includeHidden: Boolean): Ctl? {
        var best: Ctl? = null
        var bestScore = limit
        for (c in ctls) {
            if (!c.spec.visible && !includeHidden) continue
            if (slideOnly && !(c.def.kind == Kind.BUTTON && c.def.role == Role.FACE)) continue
            val dx = abs(x - c.cx)
            val dy = abs(y - c.cy)
            var sc = if (c.def.aspect == 1f) hypot(dx, dy) / (c.w / 2f) else max(dx / (c.w / 2f), dy / (c.h / 2f))
            if (!c.spec.visible) sc += 0.25f
            if (sc < bestScore) {
                best = c
                bestScore = sc
            }
        }
        return best
    }

    private fun onDown(id: Int, x: Float, y: Float) {
        if (id < 0 || id >= 32) return
        val f = hitFixed(x, y)
        if (f != 0) {
            fixedDown[id] = f
            return
        }
        if (editMode) {
            editDown(id, x, y)
            return
        }
        val c = hitCtl(x, y, 1.18f, false, false) ?: return
        if (c.pointer != -1) return
        bind(id, c, x, y)
    }

    private fun bind(id: Int, c: Ctl, x: Float, y: Float) {
        c.pointer = id
        ptrCtl[id] = c
        when (c.def.kind) {
            Kind.DPAD, Kind.JOY -> {
                c.dir = 0
                haptics?.tick()
                updateDir(c, x, y, true)
            }
            Kind.BUTTON -> {
                if (c.def.role == Role.FACE) slideActive[id] = true
                press(c)
            }
            Kind.MACRO -> {
                c.pressed = true
                haptics?.tick()
                host?.onMacroPress(c.def.mask)
            }
            Kind.FLIP -> {
                c.pressed = true
                haptics?.tick()
                host?.onFlipPress()
            }
        }
        invalidate()
    }

    private fun press(c: Ctl) {
        c.pressed = true
        GamepadEngine.setButtons(c.slot, c.def.mask, c.spec.turbo)
        haptics?.tick()
    }

    private fun release(c: Ctl) {
        c.pressed = false
        GamepadEngine.setButtons(c.slot, 0, false)
    }

    private fun onMove(id: Int, x: Float, y: Float) {
        if (id < 0 || id >= 32) return
        if (fixedDown[id] != 0) return
        if (editMode) {
            editMove(id, x, y)
            return
        }
        val c = ptrCtl[id]
        if (c == null) {
            if (slideActive[id]) slideTo(id, null, x, y)
            return
        }
        when (c.def.kind) {
            Kind.DPAD, Kind.JOY -> updateDir(c, x, y, false)
            Kind.BUTTON -> if (c.def.role == Role.FACE) slideTo(id, c, x, y)
            else -> {}
        }
    }

    /** Finger-sliding across face buttons: release the old key and press the new one instantly. */
    private fun slideTo(id: Int, cur: Ctl?, x: Float, y: Float) {
        val n = hitCtl(x, y, 1.05f, true, false)
        if (n === cur) return
        if (cur != null) {
            release(cur)
            cur.pointer = -1
            ptrCtl[id] = null
        }
        if (n != null && n.pointer == -1) {
            n.pointer = id
            ptrCtl[id] = n
            press(n)
        }
        invalidate()
    }

    private fun onUp(id: Int, x: Float, y: Float) {
        if (id < 0 || id >= 32) return
        val f = fixedDown[id]
        if (f != 0) {
            fixedDown[id] = 0
            if (hitFixed(x, y) == f) fire(f)
            return
        }
        if (editMode) {
            editUp(id)
            return
        }
        slideActive[id] = false
        val c = ptrCtl[id] ?: return
        ptrCtl[id] = null
        c.pointer = -1
        when (c.def.kind) {
            Kind.DPAD, Kind.JOY -> {
                c.dir = 0
                c.kx = 0f
                c.ky = 0f
                GamepadEngine.setDirection(c.slot, 0, c.def.kind == Kind.JOY)
            }
            Kind.BUTTON -> release(c)
            Kind.MACRO, Kind.FLIP -> c.pressed = false
        }
        invalidate()
    }

    private fun cancelAll() {
        for (c in ctls) {
            c.pointer = -1
            c.pressed = false
            c.dir = 0
            c.kx = 0f
            c.ky = 0f
        }
        ptrCtl.fill(null)
        slideActive.fill(false)
        fixedDown.fill(0)
        dragPointer = -1
        dragCtl = null
        GamepadEngine.releaseAll()
        invalidate()
    }

    override fun onDetachedFromWindow() {
        GamepadEngine.listener = null
        GamepadEngine.releaseAll()
        bgBitmap?.recycle()
        bgBitmap = null
        super.onDetachedFromWindow()
    }

    override fun onAttachedToWindow() {
        super.onAttachedToWindow()
        if (bgBitmap == null) buildBackground()
    }

    // ------------------------------------------------------------------ direction logic

    private fun computeDir(dx: Float, dy: Float, r: Float, prev: Int): Int {
        val m = hypot(dx, dy) / r * profile.sensitivity
        if (m < profile.deadzone) return 0
        val ax = abs(dx)
        val ay = abs(dy)
        val hOn = (prev and (Dir.LEFT or Dir.RIGHT)) != 0
        val vOn = (prev and (Dir.UP or Dir.DOWN)) != 0
        val rh = if (hOn) 0.32f else 0.42f
        val rv = if (vOn) 0.32f else 0.42f
        var d = 0
        if (ax > ay * rh) d = d or (if (dx > 0f) Dir.RIGHT else Dir.LEFT)
        if (ay > ax * rv) d = d or (if (dy > 0f) Dir.DOWN else Dir.UP)
        return d
    }

    private fun updateDir(c: Ctl, x: Float, y: Float, initial: Boolean) {
        val dx = x - c.cx
        val dy = y - c.cy
        val r = c.w / 2f
        val d = computeDir(dx, dy, r, c.dir)
        val len = hypot(dx, dy)
        val maxK = r * 0.62f
        if (len > maxK && len > 0f) {
            c.kx = dx * maxK / len
            c.ky = dy * maxK / len
        } else {
            c.kx = dx
            c.ky = dy
        }
        if (d != c.dir || initial) {
            val changed = d != c.dir
            c.dir = d
            pushDir(c)
            if (changed && d != 0) haptics?.tick()
        }
        invalidate()
    }

    private fun pushDir(c: Ctl) {
        val joy = c.def.kind == Kind.JOY
        val out = if (joy && facingLeft) Dir.mirror(c.dir) else c.dir
        GamepadEngine.setDirection(c.slot, out, joy)
    }

    // ------------------------------------------------------------------ edit mode

    private fun editDown(id: Int, x: Float, y: Float) {
        if (dragPointer != -1) return
        val c = hitCtl(x, y, 1.1f, false, true)
        if (c == null) {
            select(null)
            return
        }
        dragPointer = id
        dragCtl = c
        dragDX = x - c.cx
        dragDY = y - c.cy
        select(c.def.id)
    }

    private fun editMove(id: Int, x: Float, y: Float) {
        if (id != dragPointer) return
        val c = dragCtl ?: return
        c.spec.x = ((x - dragDX - sl) / sw).coerceIn(0f, 1f)
        c.spec.y = ((y - dragDY - st) / sh).coerceIn(0f, 1f)
        place(c)
        invalidate()
    }

    private fun editUp(id: Int) {
        if (id != dragPointer) return
        dragPointer = -1
        dragCtl = null
        host?.onLayoutEdited()
    }

    companion object {
        private const val FIX_LED = 2
        private const val FIX_GEAR = 3

        private val DIR4 = intArrayOf(Dir.UP, Dir.DOWN, Dir.LEFT, Dir.RIGHT)
        private val DX4 = floatArrayOf(0f, 0f, -1f, 1f)
        private val DY4 = floatArrayOf(-1f, 1f, 0f, 0f)

        // 8-way: U, UR, R, DR, D, DL, L, UL
        private const val K = 0.70710678f
        private val JX = floatArrayOf(0f, K, 1f, K, 0f, -K, -1f, -K)
        private val JY = floatArrayOf(-1f, -K, 0f, K, 1f, K, 0f, -K)
        private val JBIT = intArrayOf(
            Dir.UP, Dir.UP or Dir.RIGHT, Dir.RIGHT, Dir.DOWN or Dir.RIGHT,
            Dir.DOWN, Dir.DOWN or Dir.LEFT, Dir.LEFT, Dir.UP or Dir.LEFT
        )

        private val HAT_NAMES = arrayOf("-", "UP", "UP-RIGHT", "RIGHT", "DOWN-RIGHT", "DOWN", "DOWN-LEFT", "LEFT", "UP-LEFT")
    }
}
'''

KOTLIN['GlassSettings.kt'] = r'''package com.neonpad.gamepad

import android.content.Context
import android.graphics.Color
import android.graphics.RenderEffect
import android.graphics.Shader
import android.graphics.drawable.GradientDrawable
import android.os.Build
import android.view.Gravity
import android.view.View
import android.view.animation.OvershootInterpolator
import android.widget.FrameLayout
import android.widget.LinearLayout
import android.widget.ScrollView
import android.widget.TextView
import kotlin.math.min

/**
 * iPhone-style frosted glass settings modal: 24dp corners, translucent #D9161822 surface,
 * 1dp #33FFFFFF hairline, grabber pill and a spring scale + fade animation.
 */
class GlassSettings(private val ctx: Context, private val host: Host) : FrameLayout(ctx) {

    interface Host {
        fun mode(): Mode
        fun player(): String
        fun theme(): Int
        fun haptic(): Int
        fun autoConnect(): Boolean
        fun inputTester(): Boolean
        fun sequencesText(): String
        fun setMode(m: Mode)
        fun setPlayer(code: String)
        fun editCustom()
        fun setTheme(i: Int)
        fun startEdit()
        fun setHaptic(v: Int)
        fun hapticTest()
        fun resetLayout()
        fun setAutoConnect(b: Boolean)
        fun setInputTester(b: Boolean)
        fun resetHid()
        fun exitApp()
    }

    /** View that gets a real blur while the modal is open (Android 12+). */
    var blurTarget: View? = null

    private val accent = Neon.CYAN
    private val card = LinearLayout(ctx)
    private val scroll = ScrollView(ctx)
    private val col = LinearLayout(ctx)

    private val modeChips = ArrayList<TextView>()
    private val playerChips = ArrayList<TextView>()
    private val themeChips = ArrayList<TextView>()
    private val statusLabel = Ui.label(ctx, "", 11f, MUTED)
    private val seqLabel = Ui.label(ctx, "", 11.5f, 0xCCFFFFFF.toInt())
    private val customChip: TextView
    private val hapticSlider = Slider(ctx, "Vibration", 0f, 100f, accent, {
        if (it < 1f) "Off" else "${it.toInt()}%"
    }, { host.setHaptic(it.toInt()) }, { host.hapticTest() })
    private val autoRow = SwitchRow(ctx, "Auto-Connect on Startup", accent) { host.setAutoConnect(it) }
    private val testerRow = SwitchRow(ctx, "Input Tester", accent) { host.setInputTester(it) }

    init {
        setBackgroundColor(0x99000000.toInt())
        isClickable = true
        setOnClickListener { hide() }
        visibility = View.GONE

        card.orientation = LinearLayout.VERTICAL
        card.background = glass(0xD9161822.toInt(), 0x33FFFFFF, 24f)
        card.isClickable = true
        addView(card, FrameLayout.LayoutParams(Ui.dp(ctx, 480f), Ui.dp(ctx, 300f), Gravity.CENTER))

        // grabber pill
        val grab = View(ctx)
        grab.background = glass(0x55FFFFFF, 0x00000000, 3f)
        val glp = LinearLayout.LayoutParams(Ui.dp(ctx, 40f), Ui.dp(ctx, 5f))
        glp.gravity = Gravity.CENTER_HORIZONTAL
        glp.topMargin = Ui.dp(ctx, 9f)
        glp.bottomMargin = Ui.dp(ctx, 2f)
        card.addView(grab, glp)

        // title row
        val head = LinearLayout(ctx)
        head.orientation = LinearLayout.HORIZONTAL
        head.gravity = Gravity.CENTER_VERTICAL
        head.setPadding(Ui.dp(ctx, 20f), Ui.dp(ctx, 4f), Ui.dp(ctx, 16f), Ui.dp(ctx, 4f))
        head.addView(Ui.label(ctx, "Settings", 19f, Color.WHITE, true), LinearLayout.LayoutParams(0, Ui.WRAP, 1f))
        val done = chip("Done", 13f) { hide() }
        styleChip(done, true, accent)
        head.addView(done, LinearLayout.LayoutParams(Ui.WRAP, Ui.WRAP))
        card.addView(head, LinearLayout.LayoutParams(Ui.MATCH, Ui.WRAP))

        scroll.isVerticalScrollBarEnabled = false
        card.addView(scroll, LinearLayout.LayoutParams(Ui.MATCH, 0, 1f))
        col.orientation = LinearLayout.VERTICAL
        col.setPadding(Ui.dp(ctx, 20f), 0, Ui.dp(ctx, 20f), Ui.dp(ctx, 20f))
        scroll.addView(col, FrameLayout.LayoutParams(Ui.MATCH, Ui.WRAP))

        col.addView(statusLabel)

        // 1) Controller mode
        col.addView(section("CONTROLLER MODE"))
        val modeRow = LinearLayout(ctx)
        modeRow.orientation = LinearLayout.HORIZONTAL
        val modeNames = arrayOf("Arcade Fighting", "Standard Gamepad")
        val modes = arrayOf(Mode.KOF, Mode.STANDARD)
        for (i in 0 until 2) {
            val m = modes[i]
            val c = chip(modeNames[i], 13f) {
                host.setMode(m)
                refresh()
            }
            modeChips.add(c)
            modeRow.addView(c, cellParams(1f))
        }
        col.addView(modeRow)

        // 2) Player + custom macro
        col.addView(section("SELECT PLAYER  (loads DM / SDM / HSDM)"))
        val players = MacroLibrary.PLAYERS
        val perRow = 5
        var idx = 0
        while (idx < players.size) {
            val row = LinearLayout(ctx)
            row.orientation = LinearLayout.HORIZONTAL
            for (k in 0 until perRow) {
                if (idx < players.size) {
                    val code = players[idx].code
                    val c = chip(code, 12f) {
                        host.setPlayer(code)
                        refresh()
                    }
                    playerChips.add(c)
                    row.addView(c, cellParams(1f))
                } else {
                    row.addView(View(ctx), LinearLayout.LayoutParams(0, 1, 1f))
                }
                idx++
            }
            col.addView(row)
        }
        customChip = chip("+ Create / Edit Custom Macro", 13f) { host.editCustom() }
        val clp = LinearLayout.LayoutParams(Ui.MATCH, Ui.WRAP)
        clp.topMargin = Ui.dp(ctx, 6f)
        col.addView(customChip, clp)
        seqLabel.setPadding(Ui.dp(ctx, 2f), Ui.dp(ctx, 8f), 0, 0)
        col.addView(seqLabel)

        // 3) Background theme
        col.addView(section("BACKGROUND THEME"))
        var ti = 0
        while (ti < Neon.THEME_NAMES.size) {
            val row = LinearLayout(ctx)
            row.orientation = LinearLayout.HORIZONTAL
            for (k in 0 until 3) {
                if (ti < Neon.THEME_NAMES.size) {
                    val t = ti
                    val c = chip(Neon.THEME_NAMES[t], 12f) {
                        host.setTheme(t)
                        refresh()
                    }
                    themeChips.add(c)
                    row.addView(c, cellParams(1f))
                } else {
                    row.addView(View(ctx), LinearLayout.LayoutParams(0, 1, 1f))
                }
                ti++
            }
            col.addView(row)
        }

        // 4) Edit layout
        col.addView(section("LAYOUT"))
        val edit = chip("Edit Layout", 14f) { host.startEdit() }
        styleChip(edit, false, accent)
        col.addView(edit, LinearLayout.LayoutParams(Ui.MATCH, Ui.WRAP))

        // 5) Vibration, reset
        col.addView(section("FEEDBACK"))
        col.addView(hapticSlider.view)
        val reset = chip("Reset Layout", 14f) { host.resetLayout() }
        reset.setTextColor(Neon.GOLD)
        reset.background = glass(0x1AFFA800, 0x66FFA800, 12f)
        val rlp = LinearLayout.LayoutParams(Ui.MATCH, Ui.WRAP)
        rlp.topMargin = Ui.dp(ctx, 12f)
        col.addView(reset, rlp)

        // connection tools
        col.addView(section("BLUETOOTH & TOOLS"))
        col.addView(autoRow.view)
        col.addView(testerRow.view)
        val hid = chip("Reset Bluetooth HID", 13f) { host.resetHid() }
        val hlp = LinearLayout.LayoutParams(Ui.MATCH, Ui.WRAP)
        hlp.topMargin = Ui.dp(ctx, 8f)
        col.addView(hid, hlp)

        // Exit
        val exit = chip("Exit App", 15f) { host.exitApp() }
        exit.setTextColor(Color.WHITE)
        exit.background = glass(0xE6FF2A2A.toInt(), 0x55FFFFFF, 14f)
        val elp = LinearLayout.LayoutParams(Ui.MATCH, Ui.WRAP)
        elp.topMargin = Ui.dp(ctx, 22f)
        col.addView(exit, elp)
    }

    // ------------------------------------------------------------------ helpers

    private fun glass(fill: Int, stroke: Int, radiusDp: Float): GradientDrawable =
        Ui.box(ctx, fill, stroke, radiusDp, 1f)

    private fun section(text: String): TextView {
        val t = Ui.label(ctx, text, 10.5f, MUTED, true)
        t.letterSpacing = 0.06f
        t.setPadding(Ui.dp(ctx, 2f), Ui.dp(ctx, 18f), 0, Ui.dp(ctx, 6f))
        return t
    }

    private fun cellParams(weight: Float): LinearLayout.LayoutParams {
        val lp = LinearLayout.LayoutParams(0, Ui.WRAP, weight)
        lp.setMargins(Ui.dp(ctx, 3f), Ui.dp(ctx, 3f), Ui.dp(ctx, 3f), Ui.dp(ctx, 3f))
        return lp
    }

    private fun chip(text: String, sp: Float, onClick: () -> Unit): TextView {
        val t = Ui.label(ctx, text, sp, 0xF2FFFFFF.toInt(), true)
        t.gravity = Gravity.CENTER
        t.maxLines = 1
        t.setPadding(Ui.dp(ctx, 8f), Ui.dp(ctx, 10f), Ui.dp(ctx, 8f), Ui.dp(ctx, 10f))
        t.background = glass(0x1AFFFFFF, 0x33FFFFFF, 12f)
        t.isClickable = true
        t.setOnClickListener { onClick() }
        return t
    }

    private fun argb(color: Int, a: Float): Int =
        (color and 0x00FFFFFF) or ((a.coerceIn(0f, 1f) * 255f).toInt() shl 24)

    private fun styleChip(t: TextView, on: Boolean, color: Int) {
        if (on) {
            t.setTextColor(Color.BLACK)
            t.background = glass(argb(color, 0.92f), 0x00000000, 12f)
        } else {
            t.setTextColor(0xF2FFFFFF.toInt())
            t.background = glass(0x1AFFFFFF, 0x33FFFFFF, 12f)
        }
    }

    fun applyInsets(l: Int, t: Int, r: Int, b: Int) {
        setPadding(l, t, r, b)
        fitCard()
    }

    override fun onSizeChanged(w: Int, h: Int, oldw: Int, oldh: Int) {
        super.onSizeChanged(w, h, oldw, oldh)
        post { fitCard() }
    }

    private fun fitCard() {
        val aw = width - paddingLeft - paddingRight
        val ah = height - paddingTop - paddingBottom
        if (aw <= 0 || ah <= 0) return
        val lp = card.layoutParams as? FrameLayout.LayoutParams ?: return
        val nw = min(Ui.dp(ctx, 520f), (aw * 0.90f).toInt())
        val nh = (ah * 0.92f).toInt()
        if (lp.width != nw || lp.height != nh) {
            lp.width = nw
            lp.height = nh
            card.layoutParams = lp
        }
    }

    /** Re-reads every control from the host. */
    fun refresh() {
        val modes = arrayOf(Mode.KOF, Mode.STANDARD)
        for (i in modeChips.indices) styleChip(modeChips[i], host.mode() == modes[i], accent)
        val cur = host.player()
        for (i in playerChips.indices) styleChip(playerChips[i], MacroLibrary.PLAYERS[i].code == cur, Neon.GOLD)
        styleChip(customChip, cur == MacroLibrary.CUSTOM, Neon.GOLD)
        for (i in themeChips.indices) styleChip(themeChips[i], host.theme() == i, Neon.themePreview(i))
        seqLabel.text = host.sequencesText()
        statusLabel.text = "Bluetooth: " + HidStatus.message
        hapticSlider.set(host.haptic().toFloat())
        autoRow.set(host.autoConnect())
        testerRow.set(host.inputTester())
    }

    // ------------------------------------------------------------------ show / hide (spring animation)

    fun show() {
        refresh()
        fitCard()
        animate().cancel()
        card.animate().cancel()
        visibility = View.VISIBLE
        alpha = 0f
        card.alpha = 0f
        card.scaleX = 0.88f
        card.scaleY = 0.88f
        card.translationY = Ui.dp(ctx, 16f).toFloat()
        animate().alpha(1f).setDuration(200).start()
        card.animate().alpha(1f).scaleX(1f).scaleY(1f).translationY(0f)
            .setDuration(380).setInterpolator(OvershootInterpolator(1.15f)).start()
        blur(true)
    }

    fun hide() {
        if (visibility != View.VISIBLE) return
        blur(false)
        card.animate().cancel()
        card.animate().alpha(0f).scaleX(0.94f).scaleY(0.94f).setDuration(170).start()
        animate().cancel()
        animate().alpha(0f).setDuration(190).withEndAction {
            visibility = View.GONE
            alpha = 1f
        }.start()
    }

    val isOpen: Boolean get() = visibility == View.VISIBLE

    private fun blur(on: Boolean) {
        if (Build.VERSION.SDK_INT < 31) return
        try {
            blurTarget?.setRenderEffect(
                if (on) RenderEffect.createBlurEffect(18f, 18f, Shader.TileMode.CLAMP) else null
            )
        } catch (e: Throwable) {
            // blur is cosmetic only
        }
    }

    companion object {
        private const val MUTED = 0x99FFFFFF.toInt()
    }
}
'''

KOTLIN['EditBar.kt'] = r'''package com.neonpad.gamepad

import android.content.Context
import android.graphics.Color
import android.graphics.drawable.GradientDrawable
import android.view.Gravity
import android.view.View
import android.widget.FrameLayout
import android.widget.HorizontalScrollView
import android.widget.LinearLayout

/**
 * Compact floating iOS-glass bar for Edit Layout: Size slider, Neon colour swatches, Show/Hide toggle, Done.
 * It always docks to the half of the screen opposite to the selected control so it never covers it.
 */
class EditBar(private val ctx: Context, private val gv: GamepadView, private val host: Host) : FrameLayout(ctx) {

    interface Host {
        fun onEditChanged()
        fun onEditDone()
    }

    private val accent = Neon.CYAN
    private val nameLabel = Ui.label(ctx, "Tap a control", 12f, Color.WHITE, true)
    private val sizeSlider = Slider(ctx, "Size", 0.5f, 2.0f, accent, { String.format("%.2fx", it) }, {
        gv.selectedSpec()?.let { s -> s.scale = it }
        gv.refreshSelected()
    }, { host.onEditChanged() })
    private val showRow = SwitchRow(ctx, "Show", accent) {
        gv.selectedSpec()?.visible = it
        gv.refreshSelected()
        host.onEditChanged()
    }
    private val swatches = ArrayList<View>()
    private var curColor = -2
    private var hasSelection = false
    private var insL = 0
    private var insT = 0
    private var insR = 0
    private var insB = 0

    init {
        background = Ui.box(ctx, 0xD9161822.toInt(), 0x33FFFFFF, 22f, 1f)
        val hs = HorizontalScrollView(ctx)
        hs.isHorizontalScrollBarEnabled = false
        val row = LinearLayout(ctx)
        row.orientation = LinearLayout.HORIZONTAL
        row.gravity = Gravity.CENTER_VERTICAL
        row.setPadding(Ui.dp(ctx, 14f), Ui.dp(ctx, 8f), Ui.dp(ctx, 10f), Ui.dp(ctx, 8f))

        row.addView(nameLabel, LinearLayout.LayoutParams(Ui.dp(ctx, 78f), Ui.WRAP))
        row.addView(sizeSlider.view, LinearLayout.LayoutParams(Ui.dp(ctx, 150f), Ui.WRAP))

        val sp = View(ctx)
        row.addView(sp, LinearLayout.LayoutParams(Ui.dp(ctx, 12f), 1))

        for (i in Neon.SWATCHES.indices) {
            val v = View(ctx)
            val lp = LinearLayout.LayoutParams(Ui.dp(ctx, 24f), Ui.dp(ctx, 24f))
            lp.setMargins(Ui.dp(ctx, 3f), 0, Ui.dp(ctx, 3f), 0)
            v.setOnClickListener { pickColor(i) }
            swatches.add(v)
            row.addView(v, lp)
        }

        val sp2 = View(ctx)
        row.addView(sp2, LinearLayout.LayoutParams(Ui.dp(ctx, 10f), 1))
        row.addView(showRow.view, LinearLayout.LayoutParams(Ui.dp(ctx, 96f), Ui.WRAP))

        val done = Ui.label(ctx, "Done", 13f, Color.BLACK, true)
        done.gravity = Gravity.CENTER
        done.setPadding(Ui.dp(ctx, 16f), Ui.dp(ctx, 9f), Ui.dp(ctx, 16f), Ui.dp(ctx, 9f))
        done.background = Ui.box(ctx, Neon.GREEN, 0x00000000, 14f, 0f)
        done.isClickable = true
        done.setOnClickListener { host.onEditDone() }
        val dlp = LinearLayout.LayoutParams(Ui.WRAP, Ui.WRAP)
        dlp.leftMargin = Ui.dp(ctx, 8f)
        row.addView(done, dlp)

        hs.addView(row, FrameLayout.LayoutParams(Ui.WRAP, Ui.WRAP))
        addView(hs, FrameLayout.LayoutParams(Ui.WRAP, Ui.WRAP))
        bind(null, null)
    }

    private fun pickColor(i: Int) {
        val s = gv.selectedSpec() ?: return
        s.color = i
        curColor = i
        paintSwatches()
        gv.refreshSelected()
        host.onEditChanged()
    }

    private fun paintSwatches() {
        for (i in swatches.indices) {
            val g = GradientDrawable()
            g.shape = GradientDrawable.OVAL
            g.setColor(Neon.SWATCHES[i])
            val sel = hasSelection && curColor == i
            g.setStroke(Ui.dp(ctx, if (sel) 3f else 1f), if (sel) Color.WHITE else 0x55FFFFFF)
            swatches[i].background = g
            swatches[i].alpha = if (hasSelection) 1f else 0.35f
        }
    }

    /** Called when the selected control changes (null = nothing selected). */
    fun bind(def: ControlDef?, spec: ControlSpec?) {
        hasSelection = def != null && spec != null
        if (def == null || spec == null) {
            nameLabel.text = "Tap a control"
            curColor = -2
            sizeSlider.view.alpha = 0.35f
            showRow.view.alpha = 0.35f
        } else {
            nameLabel.text = def.label
            curColor = spec.color
            sizeSlider.set(spec.scale)
            showRow.set(spec.visible)
            sizeSlider.view.alpha = 1f
            showRow.view.alpha = 1f
        }
        paintSwatches()
    }

    fun applyInsets(l: Int, t: Int, r: Int, b: Int) {
        insL = l
        insT = t
        insR = r
        insB = b
        dock(lastY)
    }

    private var lastY = 1f

    /** Docks to the bottom when the selected control is in the upper half, otherwise to the top. */
    fun dock(yNorm: Float) {
        lastY = yNorm
        val lp = layoutParams as? FrameLayout.LayoutParams ?: return
        val g = Gravity.CENTER_HORIZONTAL or (if (yNorm < 0.5f) Gravity.BOTTOM else Gravity.TOP)
        lp.gravity = g
        lp.setMargins(insL + Ui.dp(ctx, 8f), insT + Ui.dp(ctx, 8f), insR + Ui.dp(ctx, 8f), insB + Ui.dp(ctx, 8f))
        layoutParams = lp
    }

    fun show() {
        visibility = View.VISIBLE
    }

    fun hide() {
        visibility = View.GONE
    }
}
'''

KOTLIN['MainActivity.kt'] = r'''package com.neonpad.gamepad

import android.Manifest
import android.app.Activity
import android.app.AlertDialog
import android.bluetooth.BluetoothAdapter
import android.content.Context
import android.content.Intent
import android.content.pm.PackageManager
import android.graphics.Color
import android.net.Uri
import android.os.Build
import android.os.Bundle
import android.os.Handler
import android.os.Looper
import android.provider.Settings
import android.text.InputType
import android.view.Gravity
import android.view.View
import android.view.Window
import android.view.WindowManager
import android.widget.EditText
import android.widget.FrameLayout
import android.widget.LinearLayout
import android.widget.ScrollView
import android.widget.Toast
import androidx.core.content.ContextCompat
import androidx.core.view.ViewCompat
import androidx.core.view.WindowCompat
import androidx.core.view.WindowInsetsCompat
import androidx.core.view.WindowInsetsControllerCompat

class MainActivity : Activity() {

    private lateinit var prefs: Prefs
    private lateinit var haptics: Haptics
    private lateinit var gamepad: GamepadView
    private lateinit var editBar: EditBar
    private lateinit var settings: GlassSettings
    private lateinit var root: FrameLayout

    private val ui = Handler(Looper.getMainLooper())
    private var permissionsAsked = false

    private val profile: Profile get() = gamepad.profile

    companion object {
        private const val REQ_PERMS = 10
        private const val REQ_DISCOVERABLE = 11
        private const val REQ_ENABLE_BT = 12
        const val PAIR_HELP = "Open Bluetooth settings on your Android TV and select 'NeonPad' to connect"
    }

    // ------------------------------------------------------------------ lifecycle

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        prefs = Prefs(this)
        haptics = Haptics(this)

        val lp = window.attributes
        lp.layoutInDisplayCutoutMode = WindowManager.LayoutParams.LAYOUT_IN_DISPLAY_CUTOUT_MODE_SHORT_EDGES
        window.attributes = lp
        WindowCompat.setDecorFitsSystemWindows(window, false)
        window.addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON)

        gamepad = GamepadView(this)
        gamepad.haptics = haptics
        gamepad.profile = prefs.loadProfile()
        gamepad.mode = prefs.mode
        gamepad.facingLeft = prefs.facingLeft
        haptics.setIntensity(profile.haptic)
        applyPlayerLabel()

        root = FrameLayout(this)
        root.keepScreenOn = true
        root.setBackgroundColor(Color.BLACK)
        root.addView(gamepad, FrameLayout.LayoutParams(Ui.MATCH, Ui.MATCH))

        editBar = EditBar(this, gamepad, editHost)
        editBar.visibility = View.GONE
        root.addView(editBar, FrameLayout.LayoutParams(Ui.WRAP, Ui.WRAP, Gravity.BOTTOM or Gravity.CENTER_HORIZONTAL))

        settings = GlassSettings(this, settingsHost)
        settings.blurTarget = gamepad
        root.addView(settings, FrameLayout.LayoutParams(Ui.MATCH, Ui.MATCH))

        gamepad.host = gamepadHost
        setContentView(root)

        ViewCompat.setOnApplyWindowInsetsListener(root) { _, insets ->
            val i = insets.getInsets(WindowInsetsCompat.Type.systemBars() or WindowInsetsCompat.Type.displayCutout())
            gamepad.setSafeInsets(i.left, i.top, i.right, i.bottom)
            editBar.applyInsets(i.left, i.top, i.right, i.bottom)
            settings.applyInsets(i.left, i.top, i.right, i.bottom)
            insets
        }

        HidStatus.listener = { ui.post { onHidStatus() } }
        onHidStatus()
        hideSystemBars()
        ensurePermissionsAndStart()
    }

    override fun onResume() {
        super.onResume()
        hideSystemBars()
        onHidStatus()
    }

    override fun onPause() {
        gamepad.editMode = false
        editBar.hide()
        prefs.saveProfile(profile)
        super.onPause()
    }

    override fun onDestroy() {
        HidStatus.listener = null
        GamepadEngine.listener = null
        super.onDestroy()
    }

    override fun onWindowFocusChanged(hasFocus: Boolean) {
        super.onWindowFocusChanged(hasFocus)
        if (hasFocus) hideSystemBars()
    }

    @Deprecated("Deprecated in Java")
    override fun onBackPressed() {
        when {
            settings.isOpen -> settings.hide()
            gamepad.editMode -> enterEdit(false)
            else -> confirmExit()
        }
    }

    // ------------------------------------------------------------------ immersive / window

    private fun hideBars(w: Window) {
        val c = WindowCompat.getInsetsController(w, w.decorView)
        c.systemBarsBehavior = WindowInsetsControllerCompat.BEHAVIOR_SHOW_TRANSIENT_BARS_BY_SWIPE
        c.hide(WindowInsetsCompat.Type.systemBars())
    }

    private fun hideSystemBars() = hideBars(window)

    /** Shows an AlertDialog without letting the system bars flash back in. */
    private fun showDlg(b: AlertDialog.Builder): AlertDialog {
        val d = b.create()
        d.window?.setFlags(WindowManager.LayoutParams.FLAG_NOT_FOCUSABLE, WindowManager.LayoutParams.FLAG_NOT_FOCUSABLE)
        d.window?.setSoftInputMode(WindowManager.LayoutParams.SOFT_INPUT_STATE_VISIBLE or WindowManager.LayoutParams.SOFT_INPUT_ADJUST_RESIZE)
        d.show()
        d.window?.let {
            hideBars(it)
            it.clearFlags(WindowManager.LayoutParams.FLAG_NOT_FOCUSABLE)
        }
        return d
    }

    private fun builder(): AlertDialog.Builder = AlertDialog.Builder(this, R.style.NeonDialog)

    private fun toast(s: String) = Toast.makeText(this, s, Toast.LENGTH_SHORT).show()

    // ------------------------------------------------------------------ permissions & service

    private fun btPermissions(): List<String> =
        if (Build.VERSION.SDK_INT >= 31) listOf(
            Manifest.permission.BLUETOOTH_CONNECT,
            Manifest.permission.BLUETOOTH_ADVERTISE,
            Manifest.permission.BLUETOOTH_SCAN
        ) else emptyList()

    private fun allPermissions(): List<String> =
        if (Build.VERSION.SDK_INT >= 33) btPermissions() + Manifest.permission.POST_NOTIFICATIONS else btPermissions()

    private fun granted(p: String) = checkSelfPermission(p) == PackageManager.PERMISSION_GRANTED

    private fun hasConnect() = Build.VERSION.SDK_INT < 31 || granted(Manifest.permission.BLUETOOTH_CONNECT)

    private fun ensurePermissionsAndStart() {
        val missing = allPermissions().filter { !granted(it) }
        if (missing.isEmpty()) {
            startHidService()
            return
        }
        permissionsAsked = true
        try {
            requestPermissions(missing.toTypedArray(), REQ_PERMS)
        } catch (e: Throwable) {
            HidStatus.set(HidState.NO_PERMISSION, "Could not request permissions")
        }
    }

    override fun onRequestPermissionsResult(requestCode: Int, permissions: Array<out String>, grantResults: IntArray) {
        super.onRequestPermissionsResult(requestCode, permissions, grantResults)
        if (requestCode != REQ_PERMS) return
        if (hasConnect()) {
            startHidService()
        } else {
            HidStatus.set(HidState.NO_PERMISSION, "Bluetooth permission denied - tap the LED to grant it")
            val blocked = btPermissions().any { !granted(it) && !shouldShowRequestPermissionRationale(it) }
            if (blocked) showSettingsDialog()
        }
    }

    private fun showSettingsDialog() {
        showDlg(
            builder().setTitle("Bluetooth permission needed")
                .setMessage("NeonPad needs the Nearby devices (Bluetooth) permission to act as a gamepad. Enable it in the app settings.")
                .setPositiveButton("Open settings") { _, _ ->
                    try {
                        startActivity(Intent(Settings.ACTION_APPLICATION_DETAILS_SETTINGS, Uri.parse("package:$packageName")))
                    } catch (e: Throwable) {
                        toast("Open Android Settings > Apps > NeonPad > Permissions")
                    }
                }
                .setNegativeButton("Not now", null)
        )
    }

    private fun startHidService() {
        try {
            ContextCompat.startForegroundService(this, Intent(this, BluetoothHidService::class.java))
        } catch (e: Throwable) {
            HidStatus.set(HidState.ERROR, "Could not start service: ${e.message}")
        }
    }

    private fun onHidStatus() {
        gamepad.setStatus(HidStatus.isConnected)
        if (settings.isOpen) settings.refresh()
    }

    // ------------------------------------------------------------------ LED: pairing helper / reconnect

    private fun onLed() {
        if (!hasConnect()) {
            val blocked = permissionsAsked && btPermissions().any { !granted(it) && !shouldShowRequestPermissionRationale(it) }
            if (blocked) showSettingsDialog() else ensurePermissionsAndStart()
            return
        }
        when (HidStatus.state) {
            HidState.STOPPED, HidState.ERROR, HidState.NO_PERMISSION -> {
                toast("Starting Bluetooth HID...")
                val s = BluetoothHidService.instance
                if (s != null) s.resetHid() else startHidService()
                return
            }
            HidState.UNSUPPORTED -> {
                showDlg(
                    builder().setTitle("Bluetooth HID not available")
                        .setMessage(HidStatus.message + "\n\nSome Android Go / custom firmwares disable the Bluetooth HID Device profile. NeonPad cannot work on those devices.")
                        .setPositiveButton("OK", null)
                        .setNeutralButton("Retry") { _, _ ->
                            val s = BluetoothHidService.instance
                            if (s != null) s.resetHid() else startHidService()
                        }
                )
                return
            }
            HidState.BT_OFF -> {
                try {
                    startActivityForResult(Intent(BluetoothAdapter.ACTION_REQUEST_ENABLE), REQ_ENABLE_BT)
                } catch (e: Throwable) {
                    toast("Please turn Bluetooth on")
                }
                return
            }
            HidState.CONNECTED -> {
                showDlg(
                    builder().setTitle("Connected")
                        .setMessage("Connected to ${HidStatus.deviceName ?: "your TV"}.")
                        .setPositiveButton("OK", null)
                        .setNegativeButton("Disconnect") { _, _ -> BluetoothHidService.instance?.disconnectHost() }
                )
                return
            }
            else -> {}
        }
        // READY / STARTING / CONNECTING: one-tap reconnect + make discoverable + helper
        BluetoothHidService.instance?.reconnectLastHost()
        requestDiscoverable()
    }

    private fun requestDiscoverable() {
        try {
            val i = Intent(BluetoothAdapter.ACTION_REQUEST_DISCOVERABLE)
            i.putExtra(BluetoothAdapter.EXTRA_DISCOVERABLE_DURATION, 120)
            startActivityForResult(i, REQ_DISCOVERABLE)
            Toast.makeText(this, PAIR_HELP, Toast.LENGTH_LONG).show()
        } catch (e: Throwable) {
            showPairHelper()
        }
    }

    @Deprecated("Deprecated in Java")
    override fun onActivityResult(requestCode: Int, resultCode: Int, data: Intent?) {
        super.onActivityResult(requestCode, resultCode, data)
        if (requestCode == REQ_DISCOVERABLE) showPairHelper()
        if (requestCode == REQ_ENABLE_BT) hideSystemBars()
    }

    private fun showPairHelper() {
        showDlg(
            builder().setTitle("Pair with your TV")
                .setMessage(PAIR_HELP)
                .setPositiveButton("Got it", null)
                .setNeutralButton("Phone Bluetooth settings") { _, _ ->
                    try {
                        startActivity(Intent(Settings.ACTION_BLUETOOTH_SETTINGS))
                    } catch (e: Throwable) {
                        toast("Could not open Bluetooth settings")
                    }
                }
        )
    }

    private fun confirmExit() {
        showDlg(
            builder().setTitle("Exit NeonPad?")
                .setMessage("The Bluetooth gamepad connection will be closed.")
                .setPositiveButton("Exit") { _, _ ->
                    stopService(Intent(this, BluetoothHidService::class.java))
                    finishAndRemoveTask()
                }
                .setNegativeButton("Stay", null)
        )
    }

    // ------------------------------------------------------------------ macros (DM / SDM / HSDM)

    private fun applyPlayerLabel() {
        gamepad.playerLabel = if (prefs.player == MacroLibrary.CUSTOM) "CUSTOM" else prefs.player
    }

    private fun runMacro(tier: Int) {
        val steps = MacroLibrary.stepsFor(prefs.player, tier, prefs.customSeqs())
        if (steps == null) {
            toast(MacroLibrary.TIER_NAMES[tier] + " is not set - open Settings > Select Player")
            return
        }
        GamepadEngine.runMacro(steps, gamepad.facingLeft)
    }

    private fun sequencesText(): String {
        val code = prefs.player
        val custom = prefs.customSeqs()
        val sb = StringBuilder()
        for (t in 0 until 3) {
            val s = MacroLibrary.sequenceFor(code, t, custom)
            sb.append(MacroLibrary.TIER_NAMES[t]).append("    ")
            sb.append(if (s.isBlank()) "(not set)" else MacroLibrary.pretty(s))
            if (t < 2) sb.append('\n')
        }
        return sb.toString()
    }

    private fun styledEdit(hint: String, text: String): EditText {
        val et = EditText(this)
        et.setHintTextColor(0xFF777777.toInt())
        et.hint = hint
        et.setText(text)
        et.setTextColor(Color.WHITE)
        et.textSize = 13f
        et.inputType = InputType.TYPE_CLASS_TEXT or InputType.TYPE_TEXT_FLAG_CAP_CHARACTERS
        et.setSingleLine()
        return et
    }

    private fun customMacroDialog() {
        val box = LinearLayout(this)
        box.orientation = LinearLayout.VERTICAL
        box.setPadding(Ui.dp(this, 20f), Ui.dp(this, 4f), Ui.dp(this, 20f), Ui.dp(this, 4f))
        val ets = Array(3) { i -> styledEdit("e.g. " + MacroLibrary.CUSTOM_EXAMPLE, prefs.customSeq(i)) }
        for (i in 0 until 3) {
            box.addView(Ui.label(this, MacroLibrary.TIER_NAMES[i], 12f, Ui.GRAY, true))
            box.addView(ets[i])
        }
        val sv = ScrollView(this)
        sv.addView(box)
        showDlg(
            builder().setTitle("Custom macro")
                .setMessage(
                    "Write it facing right. Directions: U D L R UL UR DL DR (or arrows), motions QCF QCB HCF HCB DP, " +
                        "repeat with x2. Buttons after '+': A B C D. Leave a tier empty to disable it."
                )
                .setView(sv)
                .setPositiveButton("Save") { _, _ ->
                    var ok = true
                    for (i in 0 until 3) {
                        val s = ets[i].text.toString().trim()
                        if (s.isNotEmpty() && MacroLibrary.parse(s) == null) {
                            toast("Invalid " + MacroLibrary.TIER_NAMES[i] + " sequence")
                            ok = false
                        }
                    }
                    if (ok) {
                        for (i in 0 until 3) prefs.setCustomSeq(i, ets[i].text.toString().trim())
                        prefs.player = MacroLibrary.CUSTOM
                        applyPlayerLabel()
                        settings.refresh()
                        toast("Custom macro saved")
                    }
                }
                .setNegativeButton("Cancel", null)
        )
    }

    // ------------------------------------------------------------------ edit mode

    private fun enterEdit(on: Boolean) {
        if (on) {
            settings.hide()
            gamepad.editMode = true
            editBar.bind(null, null)
            editBar.dock(1f)
            editBar.show()
        } else {
            gamepad.editMode = false
            editBar.hide()
            prefs.saveProfile(profile)
        }
    }

    private fun resetLayoutDialog() {
        showDlg(
            builder().setTitle("Reset layout?")
                .setMessage("Resets the positions, sizes and colours of the current controller mode.")
                .setPositiveButton("Reset") { _, _ ->
                    val p = profile
                    if (gamepad.mode == Mode.STANDARD) p.standard = Controls.defaults(Mode.STANDARD)
                    else p.kof = Controls.defaults(Mode.KOF)
                    p.resetGlobals()
                    gamepad.profile = p
                    haptics.setIntensity(p.haptic)
                    prefs.saveProfile(p)
                    settings.refresh()
                    toast("Layout reset")
                }
                .setNegativeButton("Cancel", null)
        )
    }

    // ------------------------------------------------------------------ hosts

    private val gamepadHost = object : GamepadView.Host {
        override fun onLedTap() = onLed()

        override fun onSettingsTap() {
            if (gamepad.editMode) enterEdit(false)
            if (settings.isOpen) settings.hide() else settings.show()
        }

        override fun onMacroPress(tier: Int) = runMacro(tier)

        override fun onFlipPress() {
            prefs.facingLeft = !prefs.facingLeft
            gamepad.facingLeft = prefs.facingLeft
        }

        override fun onSelectionChanged(def: ControlDef?, spec: ControlSpec?) {
            editBar.bind(def, spec)
            if (gamepad.editMode) editBar.dock(spec?.y ?: 1f)
        }

        override fun onLayoutEdited() {
            prefs.saveProfile(profile)
            if (gamepad.editMode) editBar.dock(gamepad.selectedSpec()?.y ?: 1f)
        }
    }

    private val editHost = object : EditBar.Host {
        override fun onEditChanged() {
            prefs.saveProfile(profile)
        }

        override fun onEditDone() {
            enterEdit(false)
        }
    }

    private val settingsHost = object : GlassSettings.Host {
        override fun mode(): Mode = gamepad.mode
        override fun player(): String = prefs.player
        override fun theme(): Int = profile.theme
        override fun haptic(): Int = profile.haptic
        override fun autoConnect(): Boolean = prefs.autoConnect
        override fun inputTester(): Boolean = gamepad.inputTester
        override fun sequencesText(): String = this@MainActivity.sequencesText()

        override fun setMode(m: Mode) {
            prefs.mode = m
            gamepad.mode = m
            GamepadEngine.releaseAll()
        }

        override fun setPlayer(code: String) {
            prefs.player = code
            applyPlayerLabel()
        }

        override fun editCustom() = customMacroDialog()

        override fun setTheme(i: Int) {
            profile.theme = i
            gamepad.applyTheme()
            prefs.saveProfile(profile)
        }

        override fun startEdit() = enterEdit(true)

        override fun setHaptic(v: Int) {
            profile.haptic = v
            haptics.setIntensity(v)
        }

        override fun hapticTest() {
            haptics.setIntensity(profile.haptic)
            haptics.tick()
            prefs.saveProfile(profile)
        }

        override fun resetLayout() = resetLayoutDialog()

        override fun setAutoConnect(b: Boolean) {
            prefs.autoConnect = b
        }

        override fun setInputTester(b: Boolean) {
            gamepad.inputTester = b
        }

        override fun resetHid() {
            val s = BluetoothHidService.instance
            if (s != null) {
                s.resetHid()
                toast("Resetting Bluetooth HID...")
            } else {
                startHidService()
                toast("Starting Bluetooth HID...")
            }
        }

        override fun exitApp() = confirmExit()
    }
}
'''

RESOURCES['drawable/ic_launcher_background.xml'] = r'''<?xml version="1.0" encoding="utf-8"?>
<vector xmlns:android="http://schemas.android.com/apk/res/android"
    xmlns:aapt="http://schemas.android.com/aapt"
    android:width="108dp"
    android:height="108dp"
    android:viewportWidth="108"
    android:viewportHeight="108">

    <path android:pathData="M0,0h108v108h-108z">
        <aapt:attr name="android:fillColor">
            <gradient
                android:type="radial"
                android:centerX="54"
                android:centerY="54"
                android:gradientRadius="80">
                <item android:offset="0" android:color="#FF1B2147" />
                <item android:offset="0.6" android:color="#FF0A0D1F" />
                <item android:offset="1" android:color="#FF000000" />
            </gradient>
        </aapt:attr>
    </path>

    <path
        android:fillColor="#00000000"
        android:strokeColor="#1A00F0FF"
        android:strokeWidth="0.6"
        android:pathData="M0,27H108 M0,54H108 M0,81H108 M27,0V108 M54,0V108 M81,0V108" />

    <path android:pathData="M54,54m-34,0a34,34 0,1 1,68 0a34,34 0,1 1,-68 0">
        <aapt:attr name="android:fillColor">
            <gradient
                android:type="radial"
                android:centerX="54"
                android:centerY="54"
                android:gradientRadius="34">
                <item android:offset="0" android:color="#3300F0FF" />
                <item android:offset="1" android:color="#00FF2BD6" />
            </gradient>
        </aapt:attr>
    </path>
</vector>
'''

RESOURCES['drawable/ic_launcher_foreground.xml'] = r'''<?xml version="1.0" encoding="utf-8"?>
<!-- NeonPad adaptive icon foreground: glowing glass gamepad with NEONPAD text, inside the 66dp safe zone -->
<vector xmlns:android="http://schemas.android.com/apk/res/android"
    xmlns:aapt="http://schemas.android.com/aapt"
    android:width="108dp"
    android:height="108dp"
    android:viewportWidth="108"
    android:viewportHeight="108">

    <group
        android:pivotX="54"
        android:pivotY="54"
        android:scaleX="0.92"
        android:scaleY="0.92">

        <!-- outer neon glow -->
        <path
            android:fillColor="#00000000"
            android:strokeColor="#2200F0FF"
            android:strokeWidth="5.5"
            android:strokeLineJoin="round"
            android:pathData="M34,36 L74,36 C82,36 86.5,41 87,49 C87.5,58 86.5,68 83,73 C80.5,76.5 75.5,76 73,72 L69.5,67.5 L38.5,67.5 L35,72 C32.5,76 27.5,76.5 25,73 C21.5,68 20.5,58 21,49 C21.5,41 26,36 34,36 Z" />
        <path
            android:fillColor="#00000000"
            android:strokeColor="#4400F0FF"
            android:strokeWidth="3.4"
            android:strokeLineJoin="round"
            android:pathData="M34,36 L74,36 C82,36 86.5,41 87,49 C87.5,58 86.5,68 83,73 C80.5,76.5 75.5,76 73,72 L69.5,67.5 L38.5,67.5 L35,72 C32.5,76 27.5,76.5 25,73 C21.5,68 20.5,58 21,49 C21.5,41 26,36 34,36 Z" />

        <!-- frosted glass body -->
        <path
            android:strokeColor="#FF00F0FF"
            android:strokeWidth="1.5"
            android:strokeLineJoin="round"
            android:pathData="M34,36 L74,36 C82,36 86.5,41 87,49 C87.5,58 86.5,68 83,73 C80.5,76.5 75.5,76 73,72 L69.5,67.5 L38.5,67.5 L35,72 C32.5,76 27.5,76.5 25,73 C21.5,68 20.5,58 21,49 C21.5,41 26,36 34,36 Z">
            <aapt:attr name="android:fillColor">
                <gradient
                    android:type="linear"
                    android:startX="54"
                    android:startY="36"
                    android:endX="54"
                    android:endY="76.5">
                    <item android:offset="0" android:color="#66FFFFFF" />
                    <item android:offset="0.5" android:color="#3330D5FF" />
                    <item android:offset="1" android:color="#4400F0FF" />
                </gradient>
            </aapt:attr>
        </path>

        <!-- top specular highlight -->
        <path android:pathData="M35,38.2 L73,38.2 C78,38.2 81,40.5 82,44 L26,44 C27,40.5 30,38.2 35,38.2 Z">
            <aapt:attr name="android:fillColor">
                <gradient
                    android:type="linear"
                    android:startX="54"
                    android:startY="38"
                    android:endX="54"
                    android:endY="44">
                    <item android:offset="0" android:color="#77FFFFFF" />
                    <item android:offset="1" android:color="#00FFFFFF" />
                </gradient>
            </aapt:attr>
        </path>

        <!-- shoulder buttons -->
        <path
            android:fillColor="#00000000"
            android:strokeColor="#FF2BD6"
            android:strokeWidth="2.6"
            android:strokeLineCap="round"
            android:pathData="M30,32.5 L42,32.5 M66,32.5 L78,32.5" />

        <!-- NEONPAD text: glow + bold white strokes -->
        <path
            android:fillColor="#00000000"
            android:strokeColor="#9900F0FF"
            android:strokeWidth="3.4"
            android:strokeLineCap="round"
            android:strokeLineJoin="round"
            android:pathData="M26.5,56.5 L26.5,47.0 L32.3,56.5 L32.3,47.0 M40.5,47.0 L34.7,47.0 L34.7,56.5 L40.5,56.5 M34.7,51.8 L39.3,51.8 M42.9,47.0 L48.7,47.0 L48.7,56.5 L42.9,56.5 Z M51.1,56.5 L51.1,47.0 L56.9,56.5 L56.9,47.0 M59.3,56.5 L59.3,47.0 L65.1,47.0 L65.1,51.8 L59.3,51.8 M67.5,56.5 L70.4,47.0 L73.3,56.5 M68.7,53.2 L72.1,53.2 M75.7,47.0 L75.7,56.5 L78.9,56.5 L81.5,53.6 L81.5,49.9 L78.9,47.0 Z" />
        <path
            android:fillColor="#00000000"
            android:strokeColor="#FFFFFFFF"
            android:strokeWidth="1.7"
            android:strokeLineCap="round"
            android:strokeLineJoin="round"
            android:pathData="M26.5,56.5 L26.5,47.0 L32.3,56.5 L32.3,47.0 M40.5,47.0 L34.7,47.0 L34.7,56.5 L40.5,56.5 M34.7,51.8 L39.3,51.8 M42.9,47.0 L48.7,47.0 L48.7,56.5 L42.9,56.5 Z M51.1,56.5 L51.1,47.0 L56.9,56.5 L56.9,47.0 M59.3,56.5 L59.3,47.0 L65.1,47.0 L65.1,51.8 L59.3,51.8 M67.5,56.5 L70.4,47.0 L73.3,56.5 M68.7,53.2 L72.1,53.2 M75.7,47.0 L75.7,56.5 L78.9,56.5 L81.5,53.6 L81.5,49.9 L78.9,47.0 Z" />
    </group>
</vector>
'''

RESOURCES['drawable/dialog_bg.xml'] = r'''<?xml version="1.0" encoding="utf-8"?>
<shape xmlns:android="http://schemas.android.com/apk/res/android" android:shape="rectangle">
    <solid android:color="#F2161822" />
    <stroke android:width="1dp" android:color="#33FFFFFF" />
    <corners android:radius="22dp" />
</shape>
'''

RESOURCES['mipmap-anydpi-v26/ic_launcher.xml'] = r'''<?xml version="1.0" encoding="utf-8"?>
<adaptive-icon xmlns:android="http://schemas.android.com/apk/res/android">
    <background android:drawable="@drawable/ic_launcher_background" />
    <foreground android:drawable="@drawable/ic_launcher_foreground" />
</adaptive-icon>
'''

RESOURCES['mipmap-anydpi-v26/ic_launcher_round.xml'] = r'''<?xml version="1.0" encoding="utf-8"?>
<adaptive-icon xmlns:android="http://schemas.android.com/apk/res/android">
    <background android:drawable="@drawable/ic_launcher_background" />
    <foreground android:drawable="@drawable/ic_launcher_foreground" />
</adaptive-icon>
'''


OBSOLETE = ["EditPanel.kt", "SettingsDrawer.kt"]          # replaced by GlassSettings.kt / EditBar.kt
KEEP_UNTOUCHED = ["BluetoothHidService.kt", "GamepadEngine.kt", "HidDescriptor.kt", "Haptics.kt", "Ui.kt"]


def die(msg):
    print("ERROR: " + msg)
    sys.exit(1)


def read(path):
    with open(path, "r", encoding="utf-8") as f:
        return f.read()


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)


def main():
    if not os.path.isdir(MAIN):
        die("%s not found. Run this script from the NeonPad project root (the folder containing ./app)." % MAIN)
    for name in KEEP_UNTOUCHED + ["Prefs.kt", "MainActivity.kt", "GamepadView.kt"]:
        if not os.path.isfile(os.path.join(KT_DIR, name)):
            die("Missing %s - this does not look like the NeonPad project." % name)
    if not os.path.isfile(MANIFEST):
        die("AndroidManifest.xml not found.")

    stamp = datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
    backup = os.path.join(ROOT, ".neonpad_backup", stamp)
    touched = []   # (absolute path, existed_before)

    def backup_file(path):
        existed = os.path.isfile(path)
        if existed:
            rel = os.path.relpath(path, ROOT)
            dst = os.path.join(backup, rel)
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            shutil.copy2(path, dst)
        touched.append((path, existed))

    def rollback():
        print("Rolling back from backup ...")
        for path, existed in touched:
            rel = os.path.relpath(path, ROOT)
            src = os.path.join(backup, rel)
            if existed and os.path.isfile(src):
                shutil.copy2(src, path)
            elif not existed and os.path.isfile(path):
                os.remove(path)

    # ---- 1) Kotlin sources -------------------------------------------------
    for name, text in KOTLIN.items():
        path = os.path.join(KT_DIR, name)
        backup_file(path)
        write(path, text)
        print("updated  ", os.path.relpath(path, ROOT))

    for name in OBSOLETE:
        path = os.path.join(KT_DIR, name)
        if os.path.isfile(path):
            backup_file(path)
            os.remove(path)
            print("removed  ", os.path.relpath(path, ROOT))

    # ---- 2) XML resources (icons, dialog background) ---------------------------
    for rel, text in RESOURCES.items():
        path = os.path.join(RES_DIR, *rel.split("/"))
        backup_file(path)
        write(path, text)
        print("updated  ", os.path.relpath(path, ROOT))

    # ---- 3) AndroidManifest.xml: add android:roundIcon only ---------------------
    backup_file(MANIFEST)
    manifest = read(MANIFEST)
    if "android:roundIcon" not in manifest and 'android:icon="@mipmap/ic_launcher"' in manifest:
        manifest = manifest.replace(
            'android:icon="@mipmap/ic_launcher"',
            'android:icon="@mipmap/ic_launcher"\n        android:roundIcon="@mipmap/ic_launcher_round"', 1)
        write(MANIFEST, manifest)
        print("patched  ", os.path.relpath(MANIFEST, ROOT), "(roundIcon)")
    else:
        print("kept     ", os.path.relpath(MANIFEST, ROOT))

    # ---- 4) keep-screen-on safety net in the theme --------------------------------
    if os.path.isfile(THEMES):
        backup_file(THEMES)
        themes = read(THEMES)
        if "windowKeepScreenOn" not in themes and "</style>" in themes:
            themes = themes.replace(
                "</style>", '    <item name="android:windowKeepScreenOn">true</item>\n    </style>', 1)
            write(THEMES, themes)
            print("patched  ", os.path.relpath(THEMES, ROOT), "(windowKeepScreenOn)")

    # ---- 5) validation -------------------------------------------------------------
    problems = []

    for path in [MANIFEST, THEMES] + [os.path.join(RES_DIR, *r.split("/")) for r in RESOURCES]:
        if os.path.isfile(path):
            try:
                xml.dom.minidom.parse(path)
            except Exception as e:
                problems.append("XML error in %s: %s" % (os.path.relpath(path, ROOT), e))

    all_kt = {}
    for fn in os.listdir(KT_DIR):
        if fn.endswith(".kt"):
            all_kt[fn] = read(os.path.join(KT_DIR, fn))

    token = re.compile(
        r"//[^\n]*|/\*.*?\*/|\"(?:\\.|[^\"\\\n])*\"|'(?:\\u[0-9a-fA-F]{4}|\\.|[^'\\\n])'", re.S)
    for fn, text in all_kt.items():
        code = token.sub("", text)
        for a, b in (("{", "}"), ("(", ")"), ("[", "]")):
            if code.count(a) != code.count(b):
                problems.append("Unbalanced %s%s in %s" % (a, b, fn))

    stale = [r"\bEditPanel\b", r"\bSettingsDrawer\b", r"Kind\.HSDM", r"\bhsdmKey\b", r"\.customMacro\b",
             r"\bhsdmLabel\b", r"\bonHsdm\w*", r"Btn\.HK_"]
    for fn, text in all_kt.items():
        code = token.sub("", text)
        for pat in stale:
            if re.search(pat, code):
                problems.append("Stale reference '%s' in %s" % (pat, fn))

    if "Prefs.kt" in all_kt and "BluetoothHidService.kt" in all_kt:
        used = set(re.findall(r"prefs\.(\w+)", all_kt["BluetoothHidService.kt"]))
        for u in sorted(used):
            if not re.search(r"\b(var|val|fun)\s+" + u + r"\b", all_kt["Prefs.kt"]):
                problems.append("Prefs is missing '%s' used by BluetoothHidService" % u)

    if os.path.isfile(THEMES) and "windowKeepScreenOn" not in read(THEMES):
        problems.append("windowKeepScreenOn missing from themes.xml")
    if "FLAG_KEEP_SCREEN_ON" not in all_kt.get("MainActivity.kt", ""):
        problems.append("FLAG_KEEP_SCREEN_ON missing from MainActivity.kt")

    if problems:
        print("\nValidation FAILED:")
        for p in problems:
            print("  - " + p)
        rollback()
        sys.exit(1)

    print("\nDone. Backup of the replaced files: " + os.path.relpath(backup, ROOT))
    print("Next: commit and push - the GitHub Action builds the new NeonPad.apk.")


if __name__ == "__main__":
    main()
