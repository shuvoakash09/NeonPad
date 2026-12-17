package com.neonpad.gamepad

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
