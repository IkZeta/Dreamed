extends Control
## Plano astral: entre un sueño y el siguiente aparecen dos de los tres personajes
## (Svinho, Stolk y Silly) y cada uno ofrece una mejora para el arma de Kroker.
## Astral plane: between one dream and the next, two of the three characters
## (Svinho, Stolk and Silly) appear and each offers an upgrade for Kroker's weapon.

const RUN_SCENE := "res://scenes/run.tscn"

var _offer: Array[String] = []
var _buttons: Array[Button] = []
var _figures: Array[Control] = []
var _chosen := false
var _content: Control
## Con dos armas, para cuál es el don de cada personaje / With two weapons, which one each giver's gift goes to
var _target := {}
## Pantalla de charla con el personaje elegido / Talk screen with the chosen character
var _talk_text: RichTextLabel
var _talk_prompt: Label
var _talk_t := -1.0
var _leaving := false
var _talk_giver := ""
var _talk_buttons: HBoxContainer
var _tip_button: Button
var _hearts: FriendHearts
var _first_talk := false
## Trato que ofrece Magnus, si sale / Deal Magnus offers, if he shows up
var _deal := {}
## Mejora dúo que se ofrece, si sale / Duo upgrade on offer, if there is one
var _duo := ""


func _ready() -> void:
	theme = UITheme.build()
	Audio.play_music("music_astral", 1.5)
	_offer = GameState.pick_offer()
	if "duo" in _offer:
		_duo = GameState.duo_ready()
	# Quedan conocidos para el menú de personajes / They count as met for the characters menu
	for g in _offer:
		Progress.stats["met_" + g] = 1
	Progress.save_progress()
	_build()
	# Sale del destello blanco del final del sueño / Fades out of the end-of-dream flash
	var flash := ColorRect.new()
	flash.color = Color("f7f2ff") if not Settings.reduce_flashes else Color("3a3570")
	flash.mouse_filter = MOUSE_FILTER_IGNORE
	add_child(flash)
	flash.set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	var tw := create_tween()
	tw.tween_property(flash, "modulate:a", 0.0, 0.9).set_trans(Tween.TRANS_SINE)
	tw.tween_callback(flash.queue_free)
	# Cada personaje se presenta con su propio tema / Each character introduces itself with its own motif
	for i in _offer.size():
		var motif: String = "giver_" + (GameState.DUOS[_duo]["a"] if _offer[i] == "duo" else _offer[i])
		get_tree().create_timer(0.5 + i * 1.1).timeout.connect(Audio.play.bind(motif, -8.0))
	if not _buttons.is_empty():
		_buttons[0].grab_focus()


func _build() -> void:
	var sky := PixelView.wrap(AstralSky.new(), 2)
	add_child(sky)
	sky.set_anchors_and_offsets_preset(PRESET_FULL_RECT)

	var margin := MarginContainer.new()
	_content = margin
	add_child(margin)
	margin.set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	var three := _offer.size() >= 3
	for side in ["left", "right"]:
		margin.add_theme_constant_override("margin_" + side, 60 if three else 120)
	margin.add_theme_constant_override("margin_top", 22)
	margin.add_theme_constant_override("margin_bottom", 34)

	var root := VBoxContainer.new()
	root.add_theme_constant_override("separation", 6)
	margin.add_child(root)
	# Si aun con las figuras pequeñas no cabe (mejoras con mucho texto, pantallas bajas), todo se
	# escala para entrar entero / If it still doesn't fit with small figures (wordy upgrades, short
	# screens), everything scales down to fit whole
	root.minimum_size_changed.connect(_queue_fit)
	if not get_viewport().size_changed.is_connected(_queue_fit):
		get_viewport().size_changed.connect(_queue_fit)
	_queue_fit()

	var title := UITheme.label("ASTRAL_TITLE", 54, UITheme.BONE, "display")
	title.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	root.add_child(title)
	var sub := UITheme.label("ASTRAL_SUBTITLE", 22, UITheme.ASH, "italic")
	sub.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	root.add_child(sub)

	root.add_child(Flourish.new())

	# Dos filas: las figuras arriba (se quedan con el sitio que sobre) y las tarjetas abajo, todas de
	# la misma altura y con el botón alineado al fondo
	# Two rows: the figures on top (they take whatever room is left) and the cards below, all the
	# same height with the button lined up at the bottom
	var figs := HBoxContainer.new()
	figs.size_flags_vertical = SIZE_EXPAND_FILL
	figs.alignment = BoxContainer.ALIGNMENT_CENTER
	figs.add_theme_constant_override("separation", 40)
	root.add_child(figs)
	var cards := HBoxContainer.new()
	cards.alignment = BoxContainer.ALIGNMENT_CENTER
	cards.add_theme_constant_override("separation", 40)
	root.add_child(cards)

	var weapon := GameState.selected_character
	for i in _offer.size():
		var pair := _offer_column(_offer[i], weapon)
		var fig_px: Control = pair[0]
		var card: AstralCard = pair[1]
		fig_px.custom_minimum_size.x = 540
		card.custom_minimum_size.x = 540
		figs.add_child(fig_px)
		cards.add_child(card)
		_dress_card(card)
		# Con tres personajes no queda sitio para Kroker en medio / With three characters there's no room for Kroker in the middle
		if i == 0 and not three:
			# Kroker flota en medio, esperando / Kroker floats in the middle, waiting
			var k := FloatingKroker.new()
			k.outfit = weapon
			var k_px := PixelView.wrap(k, 3)
			k_px.custom_minimum_size = Vector2(260, 0)
			figs.add_child(k_px)
			var gap := Control.new()
			gap.custom_minimum_size = Vector2(260, 0)
			cards.add_child(gap)


## Remata una tarjeta: el botón al fondo (para que todos queden a la misma altura) y teñido del
## color del personaje / Finishes a card: the button at the bottom (so they all line up) and tinted
## in the character's colour
func _dress_card(card: AstralCard) -> void:
	var v := card.get_child(0) as VBoxContainer
	var b := v.get_child(v.get_child_count() - 1) as Button
	var spacer := Control.new()
	spacer.size_flags_vertical = SIZE_EXPAND_FILL
	v.add_child(spacer)
	v.move_child(spacer, v.get_child_count() - 2)
	var a := card.aura
	var normal := UITheme.box(Color(a.darkened(0.55), 0.55), Color(a, 0.45), 1, 12, 14)
	var hot := UITheme.glow_box(Color(a.darkened(0.35), 0.75), Color(a.lerp(Color.WHITE, 0.3), 0.95), Color(a, 0.35), 16, 12, 14)
	b.add_theme_stylebox_override("normal", normal)
	b.add_theme_stylebox_override("hover", hot)
	b.add_theme_stylebox_override("focus", hot)
	b.add_theme_stylebox_override("pressed", hot)
	b.add_theme_color_override("font_color", a.lerp(UITheme.BONE, 0.55))
	# Sobre los colores claros (Doc, Luna, el dúo) el texto blanco no se lee: entonces va oscuro
	# On light colours (Doc, Luna, the duo) white text can't be read: then it goes dark
	var lit := Color(UITheme.VOID, 1.0) if a.get_luminance() > 0.62 else Color.WHITE
	b.add_theme_color_override("font_focus_color", lit)
	b.add_theme_color_override("font_hover_color", lit)
	b.add_theme_color_override("font_pressed_color", lit)


var _fit_queued := false


func _queue_fit() -> void:
	if _fit_queued:
		return
	_fit_queued = true
	_fit_content.call_deferred()


## Escala el contenido para que quepa entero en la pantalla (nunca lo agranda)
## Scales the content so it fits whole on screen (never enlarges it)
func _fit_content() -> void:
	_fit_queued = false
	if not is_instance_valid(_content) or not is_inside_tree():
		return
	var vp := get_viewport_rect().size
	var need := _content.get_combined_minimum_size()
	var k := 1.0
	if need.x > 0.0 and need.y > 0.0:
		k = clampf(minf(vp.x / need.x, vp.y / need.y), 0.6, 1.0)
	_content.set_anchors_preset(PRESET_TOP_LEFT)
	_content.scale = Vector2(k, k)
	_content.position = Vector2.ZERO
	_content.size = vp / k


func _offer_column(giver: String, weapon: String) -> Array:

	var fig := GiverFigure.new()
	fig.who = giver
	fig.duo = _duo
	var fig_px := PixelView.wrap(fig, 3)
	# La figura se queda con lo que sobre: con textos largos encoge (se dibuja a escala) antes de que
	# la tarjeta se salga por abajo / The figure takes whatever is left: with long texts it shrinks
	# (it's drawn to scale) before the card spills off the bottom
	fig_px.custom_minimum_size = Vector2(0, 150)
	fig_px.size_flags_vertical = SIZE_EXPAND_FILL
	_figures.append(fig)

	var card := AstralCard.new()
	card.aura = GiverFigure.tint(giver)
	card.add_theme_stylebox_override("panel", UITheme.glow_box(Color(UITheme.VOID, 0.82), Color(UITheme.LINE, 0.45), Color(card.aura, 0.18), 22, 18, 28))
	card.size_flags_vertical = SIZE_FILL
	fig.card = card
	var v := VBoxContainer.new()
	v.add_theme_constant_override("separation", 6)
	card.add_child(v)

	if giver == "duo":
		_duo_card(v, fig)
		return [fig_px, card]
	# Si el nombre es largo, el papel baja a la línea siguiente / If the name is long, the role drops to the next line
	var name_row := HFlowContainer.new()
	name_row.add_theme_constant_override("h_separation", 12)
	var giver_name := UITheme.label("GIVER_%s_NAME" % giver.to_upper(), 40, UITheme.BONE, "display")
	giver_name.size_flags_horizontal = SIZE_EXPAND_FILL
	name_row.add_child(giver_name)
	name_row.add_child(UITheme.label("GIVER_%s_ROLE" % giver.to_upper(), 14, GiverFigure.NEUTRAL, "caps"))
	v.add_child(name_row)
	var line := UITheme.label("GIVER_%s_LINE" % giver.to_upper(), 20, UITheme.ASH, "italic")
	line.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	v.add_child(line)
	# Amistad con este personaje / Friendship with this character
	v.add_child(FriendHearts.new(Progress.friend_level(giver), GiverFigure.NEUTRAL, 14.0))
	v.add_child(UITheme.rule(Color(UITheme.LINE, 0.5)))
	if giver == "magnus":
		_deal_card(v, fig)
		return [fig_px, card]

	# Con dos armas, pestañas para elegir a cuál va el don / With two weapons, tabs to pick which one gets the gift
	var weapons := GameState.weapons()
	_target[giver] = weapon
	for w in weapons:
		if GameState.level(giver, w) < GameState.max_level(giver, w):
			_target[giver] = w
			break
	var up_row := HBoxContainer.new()
	var up_name := UITheme.label("", 26, UITheme.GOLD)
	up_name.size_flags_horizontal = SIZE_EXPAND_FILL
	up_name.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	up_name.custom_minimum_size.x = 1
	up_row.add_child(up_name)
	var lvl_label := UITheme.label("", 14, UITheme.ASH, "caps")
	lvl_label.auto_translate_mode = AUTO_TRANSLATE_MODE_DISABLED
	up_row.add_child(lvl_label)
	var desc := Keywords.label("", 19, Color(UITheme.BONE, 0.85), "light")
	desc.custom_minimum_size.y = 84
	# Si al cogerla se completa un combo, se avisa / If taking it completes a combo, say so
	var combo := Keywords.label("", 17, Color("ff9ad0"), "caps")
	var refresh := func() -> void:
		var w: String = _target[giver]
		var done := GameState.combos_completed_by(giver, w)
		combo.visible = not done.is_empty()
		if not done.is_empty():
			var names := PackedStringArray()
			for id in done:
				names.append(tr("COMBO_%s_NAME" % id.to_upper()))
			Keywords.set_text(combo, "» " + tr("COMBO_HINT").format({"names": ", ".join(names)}))
		var lvl := GameState.level(giver, w)
		var legend := lvl + 1 >= GameState.LEGEND_LEVEL
		up_name.text = tr(GameState.upgrade_key(giver, w, "NAME"))
		lvl_label.text = tr("UP_LEGEND") if legend else tr("UP_LEVEL") % (lvl + 1)
		lvl_label.add_theme_color_override("font_color", UITheme.GOLD if legend else UITheme.ASH)
		up_name.add_theme_color_override("font_color", Color("ffd36a") if legend else UITheme.GOLD)
		Keywords.set_text(desc, UpgradeText.upgrade_desc(giver, w, lvl + 1))
	if weapons.size() > 1:
		var tabs := HBoxContainer.new()
		tabs.add_theme_constant_override("separation", 8)
		var group := ButtonGroup.new()
		for w in weapons:
			var t := Button.new()
			t.toggle_mode = true
			t.button_group = group
			t.auto_translate_mode = AUTO_TRANSLATE_MODE_DISABLED
			var lvl_w := GameState.level(giver, w)
			# En dos líneas (arma y nivel) y sin ensanchar la tarjeta: con nombres largos como
			# «Botas Propulsoras» las tres tarjetas se salían de la pantalla
			# On two lines (weapon and level) without widening the card: with long names such as
			# "Botas Propulsoras" the three cards spilled off the screen
			t.text = "%s\n%s" % [tr("WEAPON_SHORT_" + w.to_upper()), tr("UP_LEVEL") % lvl_w if lvl_w > 0 else tr("ASTRAL_NEW")]
			t.size_flags_horizontal = SIZE_EXPAND_FILL
			t.size_flags_stretch_ratio = 1.0
			t.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
			t.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
			t.custom_minimum_size = Vector2(1, 56)
			t.disabled = lvl_w >= GameState.max_level(giver, w)
			t.button_pressed = w == _target[giver]
			t.toggled.connect(func(on: bool) -> void:
				if on:
					_target[giver] = w
					refresh.call())
			t.mouse_entered.connect(t.grab_focus)
			tabs.add_child(t)
		v.add_child(tabs)
	v.add_child(up_row)
	v.add_child(desc)
	v.add_child(combo)
	refresh.call()
	if giver == "stolk":
		v.add_child(UITheme.label(tr("UP_STOLK_COST") % int(GameState.STOLK_HP_COST), 16, UITheme.EMBER, "caps"))

	var b := Button.new()
	b.text = "ASTRAL_ACCEPT"
	b.custom_minimum_size = Vector2(0, 60)
	b.pressed.connect(_choose.bind(giver))
	Keywords.on_focus(b, desc)
	b.mouse_entered.connect(b.grab_focus)
	b.focus_entered.connect(func() -> void: fig.highlight = true)
	b.focus_exited.connect(func() -> void: fig.highlight = false)
	v.add_child(b)
	_buttons.append(b)
	return [fig_px, card]


## Magnus no da mejora: propone un trato / Magnus gives no upgrade: he proposes a deal
func _deal_card(v: VBoxContainer, fig: GiverFigure) -> void:
	_deal = MagnusDeals.roll_deal()
	var up_row := HBoxContainer.new()
	var title := UITheme.label("INVEST_TITLE", 26, UITheme.GOLD)
	title.size_flags_horizontal = SIZE_EXPAND_FILL
	up_row.add_child(title)
	v.add_child(up_row)
	# Las mejoras que da, una por línea / The boosts it gives, one per line
	var boosts := Keywords.label("", 18, UITheme.BONE, "caps")
	Keywords.set_text(boosts, MagnusDeals.deal_boosts_text(_deal, "\n"))
	v.add_child(boosts)
	var desc := Keywords.label("", 19, Color(UITheme.BONE, 0.85), "light")
	desc.custom_minimum_size.y = 84
	Keywords.set_text(desc, tr("INVEST_DESC").format({
		"cost": _deal["cost"], "payout": _deal["payout"], "goal": MagnusDeals.deal_goal_text(_deal),
		"n": _deal["boosts"].size()}))
	v.add_child(desc)
	var b := Button.new()
	b.text = tr("INVEST_ACCEPT").format({"cost": _deal["cost"]})
	b.auto_translate_mode = AUTO_TRANSLATE_MODE_DISABLED
	b.custom_minimum_size = Vector2(0, 60)
	b.pressed.connect(_choose.bind("magnus"))
	Keywords.on_focus(b, desc)
	b.mouse_entered.connect(b.grab_focus)
	b.focus_entered.connect(func() -> void: fig.highlight = true)
	b.focus_exited.connect(func() -> void: fig.highlight = false)
	v.add_child(b)
	_buttons.append(b)


## Mejora dúo: los dos personajes juntos y su mejora compartida / Duo upgrade: both characters together and their shared upgrade
func _duo_card(v: VBoxContainer, fig: GiverFigure) -> void:
	var d: Dictionary = GameState.DUOS[_duo]
	var name_row := HFlowContainer.new()
	name_row.add_theme_constant_override("h_separation", 12)
	var names := UITheme.label("%s & %s" % [tr("GIVER_%s_NAME" % String(d["a"]).to_upper()), tr("GIVER_%s_NAME" % String(d["b"]).to_upper())], 36, UITheme.BONE, "display")
	names.auto_translate_mode = AUTO_TRANSLATE_MODE_DISABLED
	names.size_flags_horizontal = SIZE_EXPAND_FILL
	name_row.add_child(names)
	name_row.add_child(UITheme.label("DUO_ROLE", 14, GiverFigure.AURA["duo"], "caps"))
	v.add_child(name_row)
	var line := UITheme.label("DUO_%s_LINE" % _duo.to_upper(), 20, UITheme.ASH, "italic")
	line.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	v.add_child(line)
	v.add_child(UITheme.rule(Color(UITheme.LINE, 0.5)))
	var up_row := HBoxContainer.new()
	var up_name := UITheme.label("DUO_%s_NAME" % _duo.to_upper(), 26, UITheme.GOLD)
	up_name.size_flags_horizontal = SIZE_EXPAND_FILL
	up_row.add_child(up_name)
	var tag := UITheme.label("DUO_TAG", 14, GiverFigure.AURA["duo"], "caps")
	up_row.add_child(tag)
	v.add_child(up_row)
	var desc := Keywords.label("", 19, Color(UITheme.BONE, 0.85), "light")
	desc.custom_minimum_size.y = 84
	Keywords.set_text(desc, UpgradeText.duo_desc(_duo))
	v.add_child(desc)
	var b := Button.new()
	b.text = "ASTRAL_ACCEPT"
	b.custom_minimum_size = Vector2(0, 60)
	b.pressed.connect(_choose.bind("duo"))
	Keywords.on_focus(b, desc)
	b.mouse_entered.connect(b.grab_focus)
	b.focus_entered.connect(func() -> void: fig.highlight = true)
	b.focus_exited.connect(func() -> void: fig.highlight = false)
	v.add_child(b)
	_buttons.append(b)


func _choose(giver: String) -> void:
	if _chosen:
		return
	_chosen = true
	if giver == "magnus":
		MagnusDeals.sign_deal(_deal)
	elif giver == "duo":
		GameState.add_duo(_duo)
	else:
		GameState.add_upgrade(giver, _target.get(giver, ""))
	GameState.check_combos()
	GameState.dream_depth += 1
	# Suena su leitmotiv, claro: la música baja un momento para dejarle sitio (en el dúo, los dos)
	# Their leitmotif plays, clearly: the music dips for a moment to make room for it (for a duo, both)
	if giver == "duo":
		Audio.leitmotif(GameState.DUOS[_duo]["a"])
		get_tree().create_timer(1.3).timeout.connect(Audio.play.bind("giver_" + GameState.DUOS[_duo]["b"], 1.0))
	else:
		Audio.leitmotif(giver)
	get_tree().create_timer(1.6).timeout.connect(Audio.play.bind("astral", -10.0))
	for b in _buttons:
		b.disabled = true
	# Se van los demás y queda solo el elegido, que te habla
	# The others fade away and only the chosen one is left, talking to you
	var tw := create_tween()
	tw.tween_property(_content, "modulate:a", 0.0, 0.45).set_trans(Tween.TRANS_SINE)
	tw.tween_callback(_talk_scene.bind(giver))


## Pantalla de charla: el personaje grande a un lado y lo que dice al otro. Lo que cuenta depende
## de la amistad, y se le puede dar propina con Realidad Fragmentada para subirla.
## Talk screen: the character large on one side and what they say on the other. What they tell
## you depends on friendship, which you can raise by tipping them Fragmented Reality.
func _talk_scene(giver: String) -> void:
	_content.visible = false
	var aura: Color = GiverFigure.AURA[giver]
	var talk := Control.new()
	talk.mouse_filter = MOUSE_FILTER_IGNORE
	add_child(talk)
	talk.set_anchors_and_offsets_preset(PRESET_FULL_RECT)

	var fig := GiverFigure.new()
	fig.who = giver
	fig.duo = _duo
	fig.highlight = true
	var fig_px := PixelView.wrap(fig, 4)
	talk.add_child(fig_px)
	fig_px.position = Vector2(140, 110)
	fig_px.size = Vector2(640, 860)

	var col := VBoxContainer.new()
	col.add_theme_constant_override("separation", 14)
	talk.add_child(col)
	col.position = Vector2(860, 250)
	col.size = Vector2(920, 560)
	var is_duo := giver == "duo"
	var name_l: Label
	if is_duo:
		var d: Dictionary = GameState.DUOS[_duo]
		name_l = UITheme.label("%s & %s" % [tr("GIVER_%s_NAME" % String(d["a"]).to_upper()), tr("GIVER_%s_NAME" % String(d["b"]).to_upper())], 64, aura, "display")
		name_l.auto_translate_mode = AUTO_TRANSLATE_MODE_DISABLED
	else:
		name_l = UITheme.label("GIVER_%s_NAME" % giver.to_upper(), 84, aura, "display")
	col.add_child(name_l)
	col.add_child(UITheme.label("DUO_ROLE" if is_duo else "GIVER_%s_ROLE" % giver.to_upper(), 24, UITheme.ASH, "caps"))
	col.add_child(UITheme.rule(Color(aura, 0.5)))
	var weapon: String = _target.get(giver, GameState.selected_character)
	var gift_text: String
	if giver == "magnus":
		gift_text = tr("INVEST_SIGNED").format({"goal": MagnusDeals.deal_goal_text(_deal)})
	elif is_duo:
		gift_text = tr("DUO_GIFT").format({"up": tr("DUO_%s_NAME" % _duo.to_upper())})
	else:
		gift_text = tr("ASTRAL_GIFT").format({"up": tr(GameState.upgrade_key(giver, weapon, "NAME")), "lvl": GameState.level(giver, weapon)})
		# Con dos armas se dice para cuál es / With two weapons, say which one it's for
		if GameState.weapons().size() > 1:
			gift_text += " · " + tr("WEAPON_SHORT_" + weapon.to_upper())
	var gift := UITheme.label(gift_text, 24, UITheme.GOLD, "caps")
	gift.auto_translate_mode = AUTO_TRANSLATE_MODE_DISABLED
	col.add_child(gift)

	var box := PanelContainer.new()
	box.add_theme_stylebox_override("panel", UITheme.glow_box(Color(UITheme.VOID, 0.92), Color(aura, 0.8), Color(aura, 0.16), 18, 14, 28))
	box.custom_minimum_size = Vector2(920, 240)
	col.add_child(box)
	var v := VBoxContainer.new()
	box.add_child(v)
	_talk_text = RichTextLabel.new()
	_talk_text.bbcode_enabled = true
	_talk_text.fit_content = true
	_talk_text.scroll_active = false
	_talk_text.size_flags_vertical = SIZE_EXPAND_FILL
	_talk_text.auto_translate_mode = AUTO_TRANSLATE_MODE_DISABLED
	_talk_text.add_theme_font_override("normal_font", UITheme.font("italic"))
	_talk_text.add_theme_font_size_override("normal_font_size", UITheme.pixel_size(36))
	_talk_text.add_theme_color_override("default_color", UITheme.BONE)
	_talk_text.add_theme_constant_override("line_separation", 8)
	_talk_text.mouse_filter = MOUSE_FILTER_IGNORE
	_talk_giver = giver
	# Primera vez: presentación y sin propina. Luego, lo que toque según la amistad.
	# First time: introduction and no tip. After that, whatever friendship calls for.
	_first_talk = false if is_duo else Progress.first_talk(giver)
	if is_duo:
		_set_talk(tr("DUO_%s_TALK" % _duo.to_upper()))
	elif _first_talk:
		_set_talk(tr("TALK_%s_INTRO" % giver.to_upper()))
		Progress.mark_talked(giver)
	else:
		_set_talk(tr("TALK_%s_%d" % [giver.to_upper(), Progress.friend_level(giver)]))
	_talk_text.visible_ratio = 0.0
	v.add_child(_talk_text)
	_talk_prompt = UITheme.label("DIALOGUE_NEXT", 14, Color(UITheme.ASH, 0.8), "caps")
	_talk_prompt.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	_talk_prompt.modulate.a = 0.0
	v.add_child(_talk_prompt)

	# Amistad y propina / Friendship and tip
	var friend_row := HBoxContainer.new()
	friend_row.add_theme_constant_override("separation", 14)
	col.add_child(friend_row)
	var fl := UITheme.label("FRIENDSHIP", 18, UITheme.ASH, "caps")
	fl.size_flags_vertical = SIZE_SHRINK_CENTER
	friend_row.add_child(fl)
	_hearts = FriendHearts.new(Progress.friend_level(giver), aura, 22.0)
	friend_row.add_child(_hearts)
	friend_row.visible = not is_duo
	_talk_buttons = HBoxContainer.new()
	_talk_buttons.add_theme_constant_override("separation", 20)
	_talk_buttons.modulate.a = 0.0
	col.add_child(_talk_buttons)
	_tip_button = Button.new()
	_tip_button.custom_minimum_size = Vector2(450, 60)
	_tip_button.auto_translate_mode = AUTO_TRANSLATE_MODE_DISABLED
	_tip_button.pressed.connect(_tip)
	_tip_button.mouse_entered.connect(_tip_button.grab_focus)
	_tip_button.visible = GameState.reality_on() and not _first_talk and not is_duo
	_talk_buttons.add_child(_tip_button)
	var go := Button.new()
	go.text = "TALK_CONTINUE"
	go.custom_minimum_size = Vector2(300, 60)
	go.pressed.connect(func() -> void: if not _leaving: _leave())
	go.mouse_entered.connect(go.grab_focus)
	_talk_buttons.add_child(go)
	_refresh_tip()

	talk.modulate.a = 0.0
	create_tween().tween_property(talk, "modulate:a", 1.0, 0.4)
	_talk_t = 0.0


var _talk_speed := 1.0


func _process(delta: float) -> void:
	# Con uno enfocado, los demás se apagan un poco / With one focused, the others dim a little
	var any := false
	for f in _figures:
		if is_instance_valid(f) and (f as GiverFigure).highlight:
			any = true
	for f in _figures:
		if is_instance_valid(f):
			(f as GiverFigure).dim = any and not (f as GiverFigure).highlight
	if _talk_t < 0.0 or _leaving:
		return
	_talk_t += delta
	var total := maxi(1, _talk_text.get_total_character_count())
	var before := _talk_text.visible_ratio
	_talk_text.visible_ratio = minf(1.0, _talk_t * CharoDialogue.CPS * _talk_speed / total)
	if _talk_text.visible_ratio < 1.0 and int(_talk_t * 12.0) != int((_talk_t - delta) * 12.0) and before < 1.0:
		Audio.play("ui_hover", -22.0, 0.15)
	_talk_prompt.modulate.a = 0.0
	# Al acabar de hablar aparecen los botones / When they finish talking the buttons appear
	if _talk_text.visible_ratio >= 1.0 and _talk_buttons.modulate.a < 1.0:
		if _talk_buttons.modulate.a == 0.0:
			var first: Button = _tip_button if _tip_button.visible and not _tip_button.disabled else _talk_buttons.get_child(1)
			first.grab_focus()
		_talk_buttons.modulate.a = minf(1.0, _talk_buttons.modulate.a + delta * 4.0)


func _input(event: InputEvent) -> void:
	if _talk_t < 0.3 or _leaving:
		return
	var press: bool = event.is_action_pressed("ui_accept") \
		or (event is InputEventMouseButton and event.pressed and event.button_index == MOUSE_BUTTON_LEFT)
	if not press:
		return
	# Con el texto entero, mandan los botones / With the full text shown, the buttons are in charge
	if _talk_text.visible_ratio >= 1.0:
		return
	get_viewport().set_input_as_handled()
	_talk_t = 1000.0
	_talk_text.visible_ratio = 1.0


## Pone lo que dice el personaje; los textos largos (como el binario de Silly) van con letra más pequeña para que quepan
## Sets what the character says; long texts (like Silly's binary) use a smaller font so they fit
func _set_talk(text: String) -> void:
	_talk_text.text = text
	_talk_speed = Progress.REPEAT_SPEED if Progress.line_seen(text) else 1.0
	var n := text.length()
	var px := 36 if n <= 150 else (28 if n <= 230 else 20)
	_talk_text.add_theme_font_size_override("normal_font_size", UITheme.pixel_size(px))


func _refresh_tip() -> void:
	var g := _talk_giver
	if not Progress.can_tip(g):
		_tip_button.text = tr("TIP_MAX")
		_tip_button.disabled = true
	elif GameState.tipped.has(g):
		_tip_button.text = tr("TIP_DONE")
		_tip_button.disabled = true
	elif GameState.reality < Progress.tip_cost(g):
		_tip_button.text = tr("TIP_SHORT").format({"n": Progress.tip_cost(g) - GameState.reality})
		_tip_button.disabled = true
	else:
		_tip_button.text = tr("TIP_BUTTON").format({"cost": Progress.tip_cost(g)})
		_tip_button.disabled = false


## Propina (una por personaje y partida): sube la amistad y te da las gracias. Lo nuevo que
## tenga que contarte lo dirá la próxima vez que lo veas.
## Tip (one per character per run): raises friendship and they thank you. Whatever new thing
## they have to tell you, they'll say it the next time you meet.
func _tip() -> void:
	var g := _talk_giver
	if _first_talk or GameState.tipped.has(g) or _leaving or not Progress.can_tip(g) or GameState.reality < Progress.tip_cost(g):
		return
	GameState.add_reality(-Progress.tip_cost(g))
	Progress.add_friend(g)
	GameState.tipped[g] = true
	_hearts.set_level(Progress.friend_level(g))
	Audio.play("reality", -2.0)
	Audio.play("giver_" + g, -3.0)
	_set_talk(tr("TALK_%s_THANKS" % g.to_upper()))
	_talk_text.visible_ratio = 0.0
	_talk_t = 0.0
	_talk_buttons.modulate.a = 0.0
	_refresh_tip()


## Destello y al siguiente sueño / Flash, then on to the next dream
func _leave() -> void:
	_leaving = true
	Audio.play("astral", -4.0)
	var flash := ColorRect.new()
	flash.color = Color("f7f2ff") if not Settings.reduce_flashes else Color("3a3570")
	flash.modulate.a = 0.0
	flash.mouse_filter = MOUSE_FILTER_IGNORE
	add_child(flash)
	flash.set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	var tw := create_tween()
	SceneFade.preload_scene(RUN_SCENE)
	tw.tween_property(flash, "modulate:a", 1.0, 0.45)
	tw.tween_callback(GameState.change_scene.bind(RUN_SCENE, flash.color))


# --- Piezas visuales / Visual pieces ------------------------------------------

## Personaje sobre una roca flotante / A character standing on a floating rock
class GiverFigure extends Control:
	const AURA := {"svinho": Color("9be38a"), "stolk": Color("ff8f9e"), "silly": Color("5ff2ff"), "doc": Color("ffe3a3"), "ad": Color("ffb04a"), "pinche": Color("ff9a3a"), "magnus": Color("4fd39a"), "superk": Color("b48cff"), "lilkey": Color("ff6a8a"), "lynx": Color("e0303a"), "luna": Color("c9d4ff"), "duo": Color("f6d993")}
	## Todas las cartas y figuras usan la misma luz: con un color por personaje parecía que unos dones
	## eran mejores que otros (como la rareza de las mejoras de nivel). Solo el dúo lleva su dorado.
	## Every card and figure uses the same light: with a colour per character some gifts looked
	## better than others (like level-up rarity). Only the duo keeps its gold.
	const NEUTRAL := Color("cdc6ff")
	const STONE := Color("4a4592")
	const STONE_L := Color("5f59ae")
	const STRATA := [Color("39347a"), Color("2c2864"), Color("201c4e")]
	var who := "svinho"
	var duo := ""
	var highlight := false
	## Otro personaje está enfocado: este se apaga un poco / Another character is focused: this one dims a little
	var dim := false
	var card: AstralCard
	var _t := 0.0
	var _glow := 0.0
	var _dim := 0.0
	## Perfil de la roca de abajo (fijo por personaje) / Profile of the rock underneath (fixed per character)
	var _jag: Array[float] = []

	static func tint(id: String) -> Color:
		return AURA["duo"] if id == "duo" else NEUTRAL

	func _ready() -> void:
		mouse_filter = MOUSE_FILTER_IGNORE
		_t = randf() * 5.0
		var rng := RandomNumberGenerator.new()
		rng.seed = hash(who)
		for i in 13:
			_jag.append(rng.randf_range(0.75, 1.15))

	func _process(delta: float) -> void:
		_t += delta
		_glow = move_toward(_glow, 1.0 if highlight else 0.0, delta * 3.0)
		_dim = move_toward(_dim, 1.0 if dim else 0.0, delta * 3.0)
		modulate = Color.WHITE.lerp(Color(0.62, 0.6, 0.75), _dim)
		if card:
			card.focus = _glow
		queue_redraw()

	func _draw() -> void:
		# Con margen arriba para el vaivén y el acercamiento: así no se corta el pelo de nadie
		# With room at the top for the bob and the step closer: so nobody's hair gets cut off
		# Todo cabe en 388 de alto: 26 arriba para el vaivén y el acercamiento, 288 del personaje y
		# la isla bajo los pies / Everything fits in 388 high: 26 on top for the bob and the step
		# closer, 288 for the character and the isle under the feet
		var s := minf(size.x / 200.0, size.y / 388.0)
		var float_y := sin(_t * 1.1) * 6.0 * s - 5.0 * s * _glow
		var origin := Vector2(size.x / 2.0 - 100.0 * s, size.y - 362.0 * s + float_y)
		var aura: Color = tint(who)
		var soft := DreamBackground.soft_texture()
		var c := origin + Vector2(100, 170) * s
		var rock_c := origin + Vector2(100, 296) * s
		# Haz de luz de su color desde arriba, más vivo al enfocarlo
		# A beam of their colour from above, brighter when focused
		var beam_a := 0.05 + 0.12 * _glow
		var top_w := 40.0 * s
		var bot_w := 96.0 * s
		draw_polygon(PackedVector2Array([Vector2(rock_c.x - top_w, 0), Vector2(rock_c.x + top_w, 0), rock_c + Vector2(bot_w, 0), rock_c - Vector2(bot_w, 0)]),
			PackedColorArray([Color(aura, 0.0), Color(aura, 0.0), Color(aura, beam_a), Color(aura, beam_a)]))
		draw_texture_rect(soft, Rect2(c - Vector2(150, 190) * s, Vector2(300, 380) * s), false, Color(aura, 0.1 + 0.16 * _glow))
		_draw_isle(rock_c, s, aura)
		# Motas que suben desde la isla / Motes rising from the isle
		for i in 9:
			var k := fposmod(_t * (0.18 + 0.03 * (i % 3)) + i * 0.111, 1.0)
			var px := rock_c + Vector2((float(i) / 8.0 - 0.5) * 150.0 + sin(_t + i) * 6.0, -k * 230.0) * s
			var sz := maxf(1.0, 2.0 * s)
			draw_rect(Rect2(px.round(), Vector2(sz, sz)), Color(aura.lerp(Color.WHITE, 0.4), sin(k * PI) * (0.35 + 0.4 * _glow)))
		if who == "duo" and duo != "":
			# Los dos juntos, un poco más pequeños, sobre la misma roca / Both together, a bit smaller, on the same rock
			var d: Dictionary = GameState.DUOS[duo]
			var k := s * 0.78
			for i in 2:
				var o := rock_c + Vector2((-46.0 if i == 0 else 46.0) * s, -2.0 * s) - Vector2(100, 288) * k
				var bob := sin(_t * 1.1 + i * 1.7) * 3.0 * s
				var g: String = d["a"] if i == 0 else d["b"]
				draw_texture_rect(soft, Rect2(o + Vector2(-20, 40) * k, Vector2(240, 300) * k), false, Color(NEUTRAL, 0.12 + 0.12 * _glow))
				NpcArt.draw(self, Transform2D(0.0, Vector2(k * (-1.0 if i == 1 else 1.0), k), 0.0, o + Vector2(200.0 * k if i == 1 else 0.0, bob)), g, _t)
			return
		# Al enfocarlo se acerca un poco / When focused, they step a little closer
		var zs := s * (1.0 + 0.05 * _glow)
		var zo := origin + Vector2(100.0 * (s - zs), 288.0 * (s - zs))
		# Luna ya flota sola (y lleva antena): se dibuja un poco más abajo para que no se corte el casco
		# Luna already floats on her own (and has an antenna): drawn a bit lower so the helmet isn't cut off
		var drop := Vector2(0, 20.0 * s) if who == "luna" else Vector2.ZERO
		NpcArt.draw(self, Transform2D(0.0, Vector2(zs, zs), 0.0, zo + drop), who, _t)

	## Isla flotante: piedra con anillo de runas, estratos de roca, cristales colgando y motas que
	## gotean, todo en el color del personaje / Floating isle: stone with a ring of runes, rock
	## strata, hanging crystals and dripping motes, all in the character's colour
	func _draw_isle(rc: Vector2, s: float, aura: Color) -> void:
		const RX := 92.0
		const RY := 18.0
		var n := _jag.size()
		# Estratos: cada capa más estrecha y más honda / Strata: each layer narrower and deeper
		for layer in 3:
			var depth: float = [12.0, 26.0, 40.0][layer]
			var width: float = [1.0, 0.78, 0.5][layer]
			var pts := PackedVector2Array()
			for i in n:
				var u := float(i) / (n - 1)
				var x := (u * 2.0 - 1.0) * RX * width
				var yb := sin(u * PI) * depth * _jag[i] + (RY * 0.6 if layer == 0 else 0.0)
				pts.append(rc + Vector2(x, yb) * s)
			pts.append(rc + Vector2(RX * width, -2.0) * s)
			pts.append(rc + Vector2(-RX * width, -2.0) * s)
			draw_colored_polygon(pts, STRATA[layer])
		# Cristales colgando / Hanging crystals
		for i in 3:
			var x: float = [-34.0, 6.0, 40.0][i]
			var ln: float = [16.0, 26.0, 13.0][i]
			var y0 := 18.0 + (5.0 if i == 1 else 0.0)
			var sway := sin(_t * 1.3 + i) * 1.5
			var tip := rc + Vector2(x + sway, y0 + ln) * s
			var l := rc + Vector2(x - 7.0, y0) * s
			var r := rc + Vector2(x + 7.0, y0) * s
			draw_colored_polygon(PackedVector2Array([l, r, tip]), Color(aura.darkened(0.25), 0.9))
			draw_colored_polygon(PackedVector2Array([l, rc + Vector2(x, y0) * s, tip]), Color(aura.lerp(Color.WHITE, 0.3), 0.9))
			draw_texture_rect(DreamBackground.soft_texture(), Rect2(tip - Vector2(10, 10) * s, Vector2(20, 20) * s), false, Color(aura, 0.25 + 0.2 * _glow))
			# Una gota de luz que cae de la punta / A drop of light falling from the tip
			var k := fposmod(_t * 0.5 + i * 0.37, 1.0)
			var drip := tip + Vector2(0, k * 14.0) * s
			var dsz := maxf(1.0, 2.0 * s)
			draw_rect(Rect2(drip.round(), Vector2(dsz, dsz)), Color(aura, (1.0 - k) * 0.7))
		# Superficie: piedra, losa central más clara y anillo de runas / Surface: stone, lighter central slab and ring of runes
		var top := PackedVector2Array()
		var inner := PackedVector2Array()
		for i in 28:
			var a := TAU * i / 28.0
			top.append(rc + Vector2(cos(a) * RX, sin(a) * RY) * s)
			inner.append(rc + Vector2(cos(a) * RX * 0.72, sin(a) * RY * 0.62 - 1.0) * s)
		draw_colored_polygon(top, STONE)
		draw_colored_polygon(inner, STONE_L)
		draw_polyline(inner + PackedVector2Array([inner[0]]), Color(aura, 0.25 + 0.3 * _glow), maxf(1.0, s))
		draw_polyline(top + PackedVector2Array([top[0]]), Color(aura, 0.55 + 0.3 * _glow), maxf(1.0, 1.4 * s))
		# Runas que se encienden por turnos alrededor del borde / Runes lighting up in turn around the rim
		for i in 8:
			var a := TAU * i / 8.0 + 0.2
			var at := rc + Vector2(cos(a) * RX * 0.86, sin(a) * RY * 0.8) * s
			var on := 0.35 + 0.65 * maxf(0.0, sin(_t * 2.0 - i * 0.8))
			var rsz := maxf(2.0, 3.0 * s)
			draw_rect(Rect2((at - Vector2(rsz, rsz) * 0.5).round(), Vector2(rsz, rsz)), Color(aura.lerp(Color.WHITE, 0.3), on * (0.5 + 0.5 * _glow)))
		# Brillo bajo los pies / Glow under the feet
		draw_texture_rect(DreamBackground.soft_texture(), Rect2(rc - Vector2(60, 12) * s, Vector2(120, 24) * s), false, Color(aura, 0.18 + 0.2 * _glow))


## Tarjeta de un don: filete de luz del color del personaje arriba, con un rombo en medio, y un
## borde que se enciende al enfocarla / A gift card: a light trim in the character's colour at the
## top, with a diamond in the middle, and a border that lights up when focused
class AstralCard extends PanelContainer:
	var aura := Color.WHITE
	var focus := 0.0:
		set(v):
			if is_equal_approx(v, focus):
				return
			focus = v
			var sb := get_theme_stylebox("panel") as StyleBoxFlat
			if sb:
				sb.border_color = Color(UITheme.LINE, 0.45).lerp(Color(aura, 0.85), focus)
				sb.shadow_color = Color(aura, 0.18 + 0.2 * focus)
			queue_redraw()

	func _draw() -> void:
		var w := size.x
		var h := size.y
		var inset := 26.0
		var soft := DreamBackground.soft_texture()
		# Cabecera teñida del color del personaje que se desvanece hacia abajo
		# A header tinted in the character's colour, fading downwards
		var hh := minf(150.0, h * 0.4)
		draw_polygon(PackedVector2Array([Vector2(8, 6), Vector2(w - 8, 6), Vector2(w - 8, hh), Vector2(8, hh)]),
			PackedColorArray([Color(aura, 0.14 + 0.06 * focus), Color(aura, 0.14 + 0.06 * focus), Color(aura, 0.0), Color(aura, 0.0)]))
		# Emblema grande y tenue en la esquina de abajo: una estrella de cuatro puntas
		# A large faint emblem in the bottom corner: a four-pointed star
		var em := Vector2(w - 70.0, h - 90.0)
		draw_texture_rect(soft, Rect2(em - Vector2(80, 80), Vector2(160, 160)), false, Color(aura, 0.06 + 0.05 * focus))
		var er := 46.0
		draw_colored_polygon(PackedVector2Array([em + Vector2(0, -er), em + Vector2(er * 0.22, -er * 0.22), em + Vector2(er, 0), em + Vector2(er * 0.22, er * 0.22),
			em + Vector2(0, er), em + Vector2(-er * 0.22, er * 0.22), em + Vector2(-er, 0), em + Vector2(-er * 0.22, -er * 0.22)]), Color(aura, 0.05 + 0.04 * focus))
		# Polvo de estrellas fijo / Fixed stardust
		for i in 14:
			var px := Vector2(fposmod(i * 137.0, w - 40.0) + 20.0, fposmod(i * 89.0 + 40.0, h - 40.0) + 20.0).round()
			draw_rect(Rect2(px, Vector2(2, 2)), Color(aura.lerp(Color.WHITE, 0.5), 0.08 + 0.05 * float(i % 3)))
		# Esquinas en escuadra / Corner brackets
		var col := Color(aura, 0.55 + 0.4 * focus)
		var L := 20.0
		var m := 9.0
		for corner: Vector2 in [Vector2(0, 0), Vector2(1, 0), Vector2(0, 1), Vector2(1, 1)]:
			var at := Vector2(m + (w - 2.0 * m) * corner.x, m + (h - 2.0 * m) * corner.y)
			var sx := 1.0 if corner.x == 0.0 else -1.0
			var sy := 1.0 if corner.y == 0.0 else -1.0
			if corner.y == 0.0:
				continue   # arriba ya va el filete / the top has the trim
			draw_rect(Rect2(at + Vector2(0.0 if sx > 0 else -L, -2.0 if sy < 0 else 0.0), Vector2(L, 2)), col)
			draw_rect(Rect2(at + Vector2(0.0 if sx > 0 else -2.0, 0.0 if sy > 0 else -L), Vector2(2, L)), col)
		# Filete de arriba con rombo / Top trim with a diamond
		draw_rect(Rect2(inset, 0, w * 0.5 - inset - 12.0, 3), col)
		draw_rect(Rect2(w * 0.5 + 12.0, 0, w * 0.5 - inset - 12.0, 3), col)
		var c := Vector2(w * 0.5, 1.5)
		var r := 8.0 + 1.5 * focus
		draw_texture_rect(soft, Rect2(c - Vector2(22, 22), Vector2(44, 44)), false, Color(aura, 0.25 + 0.3 * focus))
		draw_colored_polygon(PackedVector2Array([c + Vector2(0, -r), c + Vector2(r, 0), c + Vector2(0, r), c + Vector2(-r, 0)]), Color(aura.lerp(Color.WHITE, 0.25), 0.85 + 0.15 * focus))
		draw_colored_polygon(PackedVector2Array([c + Vector2(0, -3), c + Vector2(3, 0), c + Vector2(0, 3), c + Vector2(-3, 0)]), Color(UITheme.VOID, 0.8))


## Adorno bajo el subtítulo: líneas que se afinan, rombos y una estrella en medio
## Ornament under the subtitle: tapering lines, diamonds and a star in the middle
class Flourish extends Control:
	var _t := 0.0

	func _ready() -> void:
		custom_minimum_size = Vector2(0, 22)
		mouse_filter = MOUSE_FILTER_IGNORE

	func _process(delta: float) -> void:
		_t += delta
		queue_redraw()

	func _draw() -> void:
		var c := Vector2(size.x * 0.5, size.y * 0.5)
		var gold := UITheme.GOLD
		for side: float in [-1.0, 1.0]:
			for i in 3:
				var x0 := 22.0 + i * 70.0
				draw_rect(Rect2(c.x + side * x0 - (66.0 if side < 0 else 0.0), c.y - 1, 66, 2), Color(gold, 0.5 - i * 0.15))
			var d := c + Vector2(side * 18.0, 0)
			draw_colored_polygon(PackedVector2Array([d + Vector2(0, -4), d + Vector2(4, 0), d + Vector2(0, 4), d + Vector2(-4, 0)]), Color(gold, 0.7))
		var tw := 0.8 + 0.2 * sin(_t * 2.0)
		DreamBackground.draw_star(self, c, 6.0 * tw, Color(gold, 0.95))


## Kroker flotando en el centro, con su arma / Kroker floating in the middle, with his weapon
class FloatingKroker extends Control:
	var outfit := "bat"
	var _t := 0.0

	func _ready() -> void:
		mouse_filter = MOUSE_FILTER_IGNORE

	func _process(delta: float) -> void:
		_t += delta
		queue_redraw()

	func _draw() -> void:
		var s := minf(size.x / 200.0, size.y / 380.0) * 1.1
		var y := size.y * 0.42 + sin(_t * 1.3) * 10.0
		var origin := Vector2(size.x / 2.0 - 100.0 * s, y - 150.0 * s)
		for i in 3:
			var a := _t * 0.8 + i * TAU / 3.0
			DreamBackground.draw_star(self, Vector2(size.x / 2.0, y) + Vector2(cos(a) * 90.0, sin(a) * 30.0), 2.5, Color(UITheme.GOLD, 0.8))
		KrokerArt.draw(self, Transform2D(0.0, Vector2(s, s), 0.0, origin), outfit, _t, {"lean": sin(_t * 0.9) * 0.05, "hires": true})


## Cielo del plano astral: violeta y turquesa, cintas de nebulosa y fragmentos flotando
## Astral sky: violet and teal, nebula ribbons and floating shards
class AstralSky extends Control:
	var _t := 0.0
	var _shards: Array[Dictionary] = []
	var _stars: Array[Dictionary] = []
	var _isles: Array[Dictionary] = []

	func _ready() -> void:
		mouse_filter = MOUSE_FILTER_IGNORE
		var rng := RandomNumberGenerator.new()
		rng.seed = 33
		for i in 22:
			_shards.append({"p": Vector2(rng.randf(), rng.randf()), "s": rng.randf_range(6, 22), "r": rng.randf() * TAU,
				"v": rng.randf_range(-0.5, 0.5), "c": [Color("9be38a"), Color("ff8f9e"), Color("5ff2ff"), Color("f6d993")][i % 4]})
		# Islas lejanas, a la deriva / Distant isles, adrift
		for i in 7:
			_isles.append({"p": Vector2(rng.randf_range(0.02, 0.98), rng.randf_range(0.08, 0.4)), "s": rng.randf_range(0.35, 0.7),
				"ph": rng.randf() * TAU, "c": [Color("9be38a"), Color("ff8f9e"), Color("5ff2ff"), Color("f6d993"), Color("b48cff")][i % 5]})
		for i in 260:
			_stars.append({"p": Vector2(rng.randf(), rng.randf()), "r": rng.randf_range(0.5, 2.0), "ph": rng.randf() * TAU})

	func _process(delta: float) -> void:
		_t += delta
		queue_redraw()

	func _draw() -> void:
		var w := size.x
		var h := size.y
		var top := Color("120c3a")
		var bot := Color("0d3a52")
		draw_polygon(PackedVector2Array([Vector2.ZERO, Vector2(w, 0), Vector2(w, h), Vector2(0, h)]), PackedColorArray([top, top, bot, bot]))
		var soft := DreamBackground.soft_texture()
		# Cintas de nebulosa girando despacio / Slowly turning nebula ribbons
		for i in 3:
			draw_set_transform(Vector2(w * 0.5, h * 0.55), _t * 0.03 * (1 + i) + i * 1.3, Vector2.ONE)
			draw_texture_rect(soft, Rect2(-w * 0.7, -h * 0.08, w * 1.4, h * 0.16), false, Color([Color("8a5bd6"), Color("3fc1c9"), Color("e8a6d8")][i], 0.16))
		draw_set_transform(Vector2.ZERO)
		# Luna lejana con halo, en creciente / A distant crescent moon with a halo
		var moon := Vector2(w * 0.93, h * 0.09)
		var mr := h * 0.035
		draw_texture_rect(soft, Rect2(moon - Vector2(mr, mr) * 3.2, Vector2(mr, mr) * 6.4), false, Color("b8a8ff", 0.12))
		draw_circle(moon, mr, Color("e6defc", 0.6))
		draw_circle(moon + Vector2(mr * 0.32, -mr * 0.12), mr * 0.92, Color("2a1f63", 0.9))
		draw_circle(moon + Vector2(-mr * 0.55, mr * 0.2), mr * 0.12, Color("c8bdf0", 0.6))
		# Círculo astral girando muy despacio tras el título / An astral circle turning very slowly behind the title
		var ring_c := Vector2(w * 0.5, h * 0.1)
		var rx := w * 0.24
		var ry := h * 0.085
		var gold := Color(UITheme.GOLD, 0.08)
		for k in 2:
			var pts := PackedVector2Array()
			for i in 49:
				var a := TAU * i / 48.0
				pts.append(ring_c + Vector2(cos(a) * rx, sin(a) * ry) * (1.0 - 0.08 * k))
			draw_polyline(pts, gold, 1.0)
		for i in 24:
			var a := TAU * i / 24.0 + _t * 0.05
			var p0 := ring_c + Vector2(cos(a) * rx, sin(a) * ry)
			var p1 := ring_c + Vector2(cos(a) * rx, sin(a) * ry) * 0.92
			draw_line(p0, p1, Color(UITheme.GOLD, 0.14 if i % 6 == 0 else 0.07), 1.0)
		# Islas lejanas: siluetas oscuras con un filo de su color / Distant isles: dark silhouettes with a rim of colour
		for isle in _isles:
			var ip: Vector2 = isle["p"]
			var k: float = isle["s"]
			var at := Vector2(fposmod(ip.x * w + _t * 3.0 * k, w + 120.0) - 60.0, ip.y * h + sin(_t * 0.5 + float(isle["ph"])) * 4.0)
			var irx := 26.0 * k
			var iry := 5.0 * k
			var itop := PackedVector2Array()
			for i in 14:
				var a := TAU * i / 14.0
				itop.append(at + Vector2(cos(a) * irx, sin(a) * iry))
			draw_colored_polygon(PackedVector2Array([at + Vector2(-irx, 0), at + Vector2(-irx * 0.4, iry * 3.0), at + Vector2(0, iry * 4.4), at + Vector2(irx * 0.5, iry * 2.6), at + Vector2(irx, 0)]), Color("17123f", 0.55))
			draw_colored_polygon(itop, Color("2a2466", 0.6))
			draw_polyline(itop + PackedVector2Array([itop[0]]), Color(isle["c"], 0.2), 1.0)
			draw_texture_rect(soft, Rect2(at - Vector2(irx, iry * 4.0), Vector2(irx * 2.0, iry * 4.0)), false, Color(isle["c"], 0.08))
		for st in _stars:
			var p: Vector2 = st["p"]
			var r: float = st["r"]
			var at := Vector2(p.x * w, p.y * h).round()
			draw_rect(Rect2(at, Vector2(1, 1) * maxf(1.0, round(r))), Color(UITheme.BONE, 0.4 + 0.4 * sin(_t * 1.5 + float(st["ph"]))))
		# Fragmentos de sueño flotando / Floating dream shards
		for sh in _shards:
			var p: Vector2 = sh["p"]
			var pos := Vector2(p.x * w, fposmod(p.y * h - _t * 12.0, h + 40.0) - 20.0)
			var r := float(sh["r"]) + _t * float(sh["v"])
			var sz := float(sh["s"])
			var pts := PackedVector2Array([pos + Vector2.from_angle(r) * sz, pos + Vector2.from_angle(r + 2.2) * sz * 0.6, pos + Vector2.from_angle(r + 3.6) * sz * 0.8])
			draw_colored_polygon(pts, Color(sh["c"], 0.35))
			draw_polyline(pts + PackedVector2Array([pts[0]]), Color(sh["c"], 0.6), 1.0, true)
