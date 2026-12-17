package com.neonpad.gamepad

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

    /** The 8 per-key swatches (index stored in the layout). */
    val SWATCHES = intArrayOf(CYAN, MAGENTA, RED, YELLOW, GREEN, BLUE, GOLD, WHITE)
    val SWATCH_NAMES = arrayOf("Cyan", "Magenta", "Red", "Yellow", "Green", "Blue", "Gold", "White")

    val THEME_NAMES = arrayOf("Cyber Neon", "Neo Geo Classic", "Emerald Matrix", "Crimson Fire")

    private val NEO_KEYS = intArrayOf(RED, YELLOW, GREEN, BLUE) // A, B, C, D

    /** Accent used for fixed UI (BACK, gear, panels). */
    fun themePrimary(theme: Int): Int = when (theme) {
        1 -> SOFT_WHITE
        2 -> GREEN
        3 -> RED
        else -> CYAN
    }

    /** Preview colour for the theme chips in Settings. */
    fun themePreview(theme: Int): Int = when (theme) {
        1 -> YELLOW
        2 -> GREEN
        3 -> RED
        else -> CYAN
    }

    fun themeColor(theme: Int, def: ControlDef): Int = when (theme) {
        1 -> when (def.role) {
            Role.FACE -> if (def.faceIdx in 0..3) NEO_KEYS[def.faceIdx] else SOFT_WHITE
            Role.MACRO -> GOLD
            else -> SOFT_WHITE
        }
        2 -> when (def.role) {
            Role.DIR, Role.SHOULDER, Role.MACRO -> GREEN
            else -> WHITE
        }
        3 -> when (def.role) {
            Role.DIR, Role.SHOULDER -> RED
            else -> GOLD
        }
        else -> when (def.role) {
            Role.FACE -> MAGENTA
            Role.MACRO -> YELLOW
            else -> CYAN
        }
    }
}
