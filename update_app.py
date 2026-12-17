
        val mEdit = EditText(this).apply { hint = "D DF R D DF R A"; setHintTextColor(0xFF8A96A8.toInt()); setTextColor(Color.WHITE); textSize = 13f; setPadding(dp(10), dp(8), dp(10), dp(8)); background = bg(0x22000000, 0x44FFFFFF, 8f) }
        val ssRow = LinearLayout(this).apply { orientation = LinearLayout.HORIZONTAL }
        fun refCustom() {
            val sp = MoveCatalog.getGame(gameId) ?: return
            val f = team[activeSlot]; if (f.isEmpty()) return
            mEdit.setText(getMacro(gameId, f, customSlot)); ssRow.removeAllViews()
            sp.supers.forEachIndexed { idx, l -> if (l != null) { val ch = chip("$f $l") { customSlot = idx; refCustom() }; styleChip(ch, customSlot == idx); ssRow.addView(ch) } }
        }
        cBtn.setOnClickListener { cPanel.visibility = if (cPanel.visibility == View.VISIBLE) View.GONE else View.VISIBLE; if (cPanel.visibility == View.VISIBLE) refCustom() }
        cPanel.addView(ssRow); cPanel.addView(mEdit, LinearLayout.LayoutParams(-1, -2).apply { topMargin = dp(6) })
        cPanel.addView(TextView(this).apply { text = "Syntax: U D L R DF DB UF UB A B C D AB BC CD ABC WAIT"; setTextColor(0xFF90A4AE.toInt()); textSize = 11f; setPadding(0, dp(4), 0, dp(4)) })
        val tkSc = HorizontalScrollView(this); val tkRow = LinearLayout(this).apply { orientation = LinearLayout.HORIZONTAL }
        for (tk in listOf("D","DF","R","DB","L","U","A","B","C","D","AB","BC","CD","AC","BD","WAIT")) tkRow.addView(chip(tk) { val cur = mEdit.text.toString().trim(); mEdit.setText(if (cur.isEmpty()) tk else "$cur $tk"); mEdit.setSelection(mEdit.text.length) })
        tkSc.addView(tkRow); cPanel.addView(tkSc)
        val br = LinearLayout(this).apply { orientation = LinearLayout.HORIZONTAL }
        br.addView(actionBtn("Clear", 0xFF90A4AE.toInt()) { mEdit.setText("") })
        br.addView(actionBtn("Test", 0xFF00E676.toInt()) { val q = mEdit.text.toString(); if (q.isNotBlank()) macro.play(q, canvas.facingLeft) })
        br.addView(actionBtn("Save", 0xFF7AD7FF.toInt()) { if (gameId.isNotEmpty() && team[activeSlot].isNotEmpty()) { prefs.edit().putString("cm_${gameId}_${team[activeSlot]}_$customSlot", mEdit.text.toString().trim()).apply(); syncFighter() } })
        cPanel.addView(br, LinearLayout.LayoutParams(-1, -2).apply { topMargin = dp(6) })

        fun refSlots() { slChips.forEachIndexed { i, v -> v.text = "Slot ${i + 1}: ${team[i].ifEmpty { "-" }}"; styleChip(v, editTeamSlot == i) } }
        fun refRoster(q: String) {
            rsRow.removeAllViews()
            val uq = q.trim().uppercase()
            val spec = MoveCatalog.getGame(gameId)
            if (uq.isEmpty() || spec == null) { rsSc.visibility = View.GONE; return }
            val hits = spec.roster.filter { it.contains(uq) }
            rsSc.visibility = if (hits.isEmpty()) View.GONE else View.VISIBLE
            for (code in hits) {
                val ch = chip(code) {
                    team[editTeamSlot] = code; activeSlot = editTeamSlot
                    prefs.edit().putString("team_${gameId}_$editTeamSlot", code).apply()
                    syncFighter(); refSlots(); if (cPanel.visibility == View.VISIBLE) refCustom()
                }
                styleChip(ch, team[editTeamSlot] == code); rsRow.addView(ch)
            }
        }
        for (i in 0..2) {
            val sc = chip("Slot ${i + 1}") { editTeamSlot = i; activeSlot = i; syncFighter(); refSlots(); refRoster(search.text.toString()); if (cPanel.visibility == View.VISIBLE) refCustom() }
            slChips.add(sc); slRow.addView(sc)
        }
        for (g in MoveCatalog.games) {
            val gc = chip(g.chip) {
                gameId = g.id
                teamBox.visibility = View.VISIBLE
                for (i in 0..2) { val s = prefs.getString("team_${g.id}_$i", null); team[i] = if (s != null && g.roster.contains(s)) s else g.roster.getOrElse(i % g.roster.size) { g.roster[0] } }
                activeSlot = 0; editTeamSlot = 0
                gChips.forEach { (id, v) -> styleChip(v, id == gameId) }; syncFighter(); refSlots(); refRoster(search.text.toString()); if (cPanel.visibility == View.VISIBLE) refCustom()
            }
            gChips[g.id] = gc; styleChip(gc, g.id == gameId); gr.addView(gc)
        }
        search.addTextChangedListener(object : TextWatcher {
            override fun beforeTextChanged(s: CharSequence?, st: Int, c: Int, a: Int) = Unit
            override fun onTextChanged(s: CharSequence?, st: Int, b: Int, c: Int) = Unit
            override fun afterTextChanged(s: Editable?) = refRoster(s?.toString() ?: "")
        })
        refSlots(); refRoster("")
    }

    private fun showEditBar() {
        hideEditBar()
        val bar = LinearLayout(this).apply { orientation = LinearLayout.HORIZONTAL; gravity = Gravity.CENTER_VERTICAL; setPadding(dp(12), dp(8), dp(12), dp(8)); background = bg(0xD9161822.toInt(), 0x44FFFFFF, 22f) }
        bar.addView(TextView(this).apply {
            text = "⊞"; textSize = 18f; setPadding(dp(8), dp(4), dp(8), dp(4))
            setTextColor(if (canvas.gridEnabled) canvas.theme.acc else 0xFF8A96A8.toInt())
            setOnClickListener { canvas.gridEnabled = !canvas.gridEnabled; setTextColor(if (canvas.gridEnabled) canvas.theme.acc else 0xFF8A96A8.toInt()) }
        })
        val sTxt = TextView(this).apply { text = "100%"; setTextColor(Color.WHITE); textSize = 11f; setPadding(dp(4), 0, dp(6), 0) }
        val sSk = SeekBar(this).apply {
            max = 130; progress = 50
            setOnSeekBarChangeListener(object : SeekBar.OnSeekBarChangeListener {
                override fun onProgressChanged(sb: SeekBar?, p: Int, u: Boolean) { if (!skipSeek) { val pct = p + 50; sTxt.text = "$pct%"; canvas.updateSelectedScale(pct / 100f) } }
                override fun onStartTrackingTouch(sb: SeekBar?) = Unit; override fun onStopTrackingTouch(sb: SeekBar?) = Unit
            })
        }
        editSizeSeek = sSk; editSizeTxt = sTxt
        bar.addView(TextView(this).apply { text = "Size"; setTextColor(0xFFB0BEC5.toInt()); textSize = 11f })
        bar.addView(sSk, LinearLayout.LayoutParams(dp(90), -2)); bar.addView(sTxt)

        val aTxt = TextView(this).apply { text = "92%"; setTextColor(Color.WHITE); textSize = 11f; setPadding(dp(4), 0, dp(6), 0) }
        val aSk = SeekBar(this).apply {
            max = 80; progress = 72
            setOnSeekBarChangeListener(object : SeekBar.OnSeekBarChangeListener {
                override fun onProgressChanged(sb: SeekBar?, p: Int, u: Boolean) { if (!skipSeek) { val pct = p + 20; aTxt.text = "$pct%"; canvas.updateSelectedAlpha(pct / 100f) } }
                override fun onStartTrackingTouch(sb: SeekBar?) = Unit; override fun onStopTrackingTouch(sb: SeekBar?) = Unit
            })
        }
        editAlphaSeek = aSk; editAlphaTxt = aTxt
        bar.addView(TextView(this).apply { text = "Alpha"; setTextColor(0xFFB0BEC5.toInt()); textSize = 11f })
        bar.addView(aSk, LinearLayout.LayoutParams(dp(80), -2)); bar.addView(aTxt)

        val hBtn = TextView(this).apply {
            text = "Hide"; setTextColor(Color.WHITE); textSize = 12f; typeface = Typeface.DEFAULT_BOLD
            setPadding(dp(10), dp(6), dp(10), dp(6)); background = bg(0x28FFFFFF, 0x44FFFFFF, 10f)
            setOnClickListener { text = if (canvas.toggleSelectedVisibility()) "Hide" else "Show" }
        }
        editHideBtn = hBtn; bar.addView(hBtn, LinearLayout.LayoutParams(-2, -2).apply { rightMargin = dp(4) })
        bar.addView(iconBtn("↺", 0xFFFFB300.toInt()) { canvas.resetCurrentLayoutDefaults() })
        bar.addView(iconBtn("✕", 0xFFFF3B30.toInt()) { canvas.cancelEditChanges(); hideEditBar() })
        bar.addView(iconBtn("✓", 0xFF00E676.toInt()) { canvas.saveEditChanges(); hideEditBar() })

        root.addView(bar, FrameLayout.LayoutParams(-2, -2).apply { gravity = Gravity.TOP or Gravity.CENTER_HORIZONTAL; topMargin = dp(12) })
        editBar = bar; canvas.getSelectedControl()?.let { onEditSelectionChanged(it) }
    }

    private fun hideEditBar() { editBar?.let { root.removeView(it) }; editBar = null }
    private fun closeModal() {
        hid?.cancelDiscovery()
        unregisterBtReceiver()
        btModalNearbyCol = null; btModalPairedCol = null
        modal?.let { root.removeView(it) }; modal = null
    }
    private fun backdrop() = FrameLayout(this).apply { setBackgroundColor(0x77000000); isClickable = true; setOnClickListener { closeModal() } }
    private fun glassCard(wDp: Int): FrameLayout {
        val mw = (resources.displayMetrics.widthPixels * .90f).toInt(); val mh = (resources.displayMetrics.heightPixels * .88f).toInt()
        return FrameLayout(this).apply {
            background = bg(0xD9161822.toInt(), 0x33FFFFFF, 24f); setPadding(dp(18), dp(10), dp(18), dp(16)); isClickable = true
            alpha = 0f; translationY = dp(24).toFloat(); animate().alpha(1f).translationY(0f).setDuration(180L).start()
            layoutParams = FrameLayout.LayoutParams(minOf(dp(wDp), mw), -2).apply { gravity = Gravity.CENTER; topMargin = dp(12); bottomMargin = dp(12) }
            addOnLayoutChangeListener { v, _, top, _, bottom, _, _, _, _ -> if (bottom - top > mh) v.layoutParams = (v.layoutParams as FrameLayout.LayoutParams).apply { height = mh } }
        }
    }
    private fun grabber() = View(this).apply { background = bg(0x55FFFFFF, 0, 4f); layoutParams = LinearLayout.LayoutParams(dp(42), dp(4)).apply { gravity = Gravity.CENTER_HORIZONTAL; bottomMargin = dp(8) } }
    private fun title(t: String, sp: Float) = TextView(this).apply { text = t; setTextColor(Color.WHITE); textSize = sp; typeface = Typeface.DEFAULT_BOLD; setPadding(0, dp(8), 0, dp(4)) }
    private fun chip(l: String, oc: () -> Unit) = TextView(this).apply { text = l; textSize = 12f; typeface = Typeface.DEFAULT_BOLD; setPadding(dp(12), dp(7), dp(12), dp(7)); setOnClickListener { oc() }; layoutParams = LinearLayout.LayoutParams(-2, -2).apply { rightMargin = dp(6) } }
    private fun styleChip(v: TextView, sel: Boolean) { if (sel) { v.setTextColor(0xFF0A0D14.toInt()); v.background = bg(canvas.theme.acc, canvas.theme.acc, 14f) } else { v.setTextColor(0xFFE0E6F0.toInt()); v.background = bg(0x22FFFFFF, 0x33FFFFFF, 14f) } }
    private fun actionBtn(l: String, col: Int, oc: () -> Unit) = TextView(this).apply { text = l; setTextColor(col); textSize = 13f; typeface = Typeface.DEFAULT_BOLD; gravity = Gravity.CENTER; setPadding(dp(12), dp(9), dp(12), dp(9)); background = bg(0x22FFFFFF, col, 12f); setOnClickListener { oc() }; layoutParams = LinearLayout.LayoutParams(-2, -2).apply { rightMargin = dp(6) } }
    private fun iconBtn(s: String, col: Int, oc: () -> Unit) = TextView(this).apply { text = s; setTextColor(col); textSize = 16f; typeface = Typeface.DEFAULT_BOLD; gravity = Gravity.CENTER; setPadding(dp(10), dp(4), dp(10), dp(4)); background = bg(0x22FFFFFF, 0x44FFFFFF, 10f); setOnClickListener { oc() }; layoutParams = LinearLayout.LayoutParams(-2, -2).apply { leftMargin = dp(4) } }
    private fun slider(lbl: String, min: Int, max: Int, cur: Int, onChange: (Int) -> Unit): LinearLayout {
        val box = LinearLayout(this).apply { orientation = LinearLayout.VERTICAL; setPadding(0, dp(6), 0, dp(2)) }
        val tv = TextView(this).apply { text = "$lbl: $cur%"; setTextColor(0xFFE0E6F0.toInt()); textSize = 12f }
        val sb = SeekBar(this).apply {
            this.max = max - min; progress = (cur - min).coerceIn(0, max - min)
            setOnSeekBarChangeListener(object : SeekBar.OnSeekBarChangeListener {
                override fun onProgressChanged(s: SeekBar?, p: Int, u: Boolean) { val v = p + min; tv.text = "$lbl: $v%"; onChange(v) }
                override fun onStartTrackingTouch(s: SeekBar?) = Unit; override fun onStopTrackingTouch(s: SeekBar?) = Unit
            })
        }
        box.addView(tv); box.addView(sb); return box
    }
    private fun bg(fill: Int, strk: Int, rDp: Float) = GradientDrawable().apply { setColor(fill); cornerRadius = dp(rDp).toFloat(); if (strk != 0) setStroke(dp(1), strk) }
    private fun dp(v: Int) = (v * resources.displayMetrics.density).toInt()
}
'''

if __name__ == "__main__":
    clean_old()
    write("res/values/strings.xml", STRINGS)
    write("res/drawable/ic_launcher_background.xml", IC_BG)
    write("res/drawable/ic_launcher_foreground.xml", IC_FG)
    write("res/drawable/ic_bt_notif.xml", IC_NOTIF)
    write("res/mipmap-anydpi-v26/ic_launcher.xml", IC_ANY)
    write("res/mipmap-anydpi-v26/ic_launcher_round.xml", IC_ANY)
    write("java/com/neonpad/gamepad/BluetoothHidService.kt", BT_SERVICE_KT)
    write("java/com/neonpad/gamepad/MacroEngine.kt", MACRO_KT)
    write("java/com/neonpad/gamepad/GamepadCanvasView.kt", CANVAS_KT)
    write("java/com/neonpad/gamepad/MainActivity.kt", MAIN_KT)
    print("TV GAMEPAD update_app.py applied successfully.")
