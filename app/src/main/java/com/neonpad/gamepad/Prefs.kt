package com.neonpad.gamepad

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
