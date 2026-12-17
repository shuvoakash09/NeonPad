package com.neonpad.gamepad

/**
 * KOF 2002 HSDM presets. Sequences are written "facing right":  R = forward, L = back.
 * Syntax:  <directions> + <buttons>      e.g.  "D DR R DR D DL L + AC"
 * Directions : U D L R UL UR DL DR  (also F B DF DB UF UB N, or arrows)
 * Motions    : QCF QCB HCF HCB DP RDP     Repeat: "HCB x2"
 * Buttons    : A B C D  (C = X bit, D = Y bit)
 *
 * NOTE: The character -> command assignments below are best effort. Check the in-game command list
 * and use the "Custom sequence" option (Settings > HSDM preset) to fix any character.
 */
object MacroLibrary {

    class Preset(val key: String, val seq: String)

    const val CUSTOM = "CUSTOM"
    const val DEFAULT_KEY = "K9999"
    const val CUSTOM_EXAMPLE = "D DR R DR D DL L + AC"

    private const val G1 = "D DR R DR D DL L + AC"       // Iori / Terry / Ryo / Robert / Takuma / Yamazaki
    private const val G2 = "D DR R D DR R + AC"          // Kyo / K' / Whip / Vanessa / Seth
    private const val G3 = "D DL L DL D DR R + BD"       // Leona / Mai / Athena / Yuri / King / Kula

    val PRESETS: List<Preset> = buildList {
        add(Preset("K9999", "L + ABCD"))                 // 7UP: Back + ABCD
        for (n in listOf("Iori", "Terry", "Ryo", "Robert", "Takuma", "Yamazaki")) add(Preset(n, G1))
        for (n in listOf("Kyo", "K'", "Whip", "Vanessa", "Seth")) add(Preset(n, G2))
        for (n in listOf("Leona", "Mai", "Athena", "Yuri", "King", "Kula")) add(Preset(n, G3))
        add(Preset("Rugal", "HCB x2 + BD"))
        add(Preset("Clark", "HCB x2 + AC"))
        add(Preset("Ralf", "HCB x2 + BD"))
        add(Preset("Daimon", "HCB x2 + AC"))
        add(Preset("Yashiro", "HCB x2 + ABCD"))
        add(Preset("Shermie", "HCB x2 + BD"))
        add(Preset("Chris", "HCB x2 + AC"))
        add(Preset("Billy", "HCB x2 + BD"))
        add(Preset("Angel", "HCB + BCD"))
        // Special sequences (best effort - verify in the in-game command list)
        add(Preset("Choi", "D DL L D DL L + BD"))
        add(Preset("Chang", "D DR R DR D DL L + BD"))
        add(Preset("Chin", "D DL L DL D DR R + AC"))
        add(Preset("Kensou", "D DR R D DR R + BD"))
        add(Preset("Ramon", "D DL L D DL L + AC"))
        add(Preset("Maxima", "D DL L DL D DR R + AC"))
        // Generic helpers
        add(Preset("Generic QCFx2 AC", "QCF x2 + AC"))
        add(Preset("Generic QCBx2 BD", "QCB x2 + BD"))
        add(Preset("Generic HCFx2 AC", "HCF x2 + AC"))
    }

    fun find(key: String): Preset? = PRESETS.firstOrNull { it.key == key }

    fun sequenceFor(key: String, custom: String): String =
        if (key == CUSTOM) custom else (find(key)?.seq ?: PRESETS[0].seq)

    fun stepsFor(key: String, custom: String): List<GamepadEngine.MacroStep>? = parse(sequenceFor(key, custom))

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
