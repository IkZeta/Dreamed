extends SceneTree
## Genera LICENSES.txt con los avisos de licencia que hay que distribuir con el juego: Godot
## Engine (MIT) y todos sus componentes de terceros, tal como vienen en esta versión del motor,
## más la fuente Noto Sans CJK (SIL OFL 1.1) de la que salen los glifos chinos. El archivo va
## dentro del juego y el plugin addons/licenses_export lo copia junto al ejecutable al exportar.
## Builds LICENSES.txt with the license notices that must ship with the game: Godot Engine (MIT)
## and all its third-party components, exactly as this engine version reports them, plus the
## Noto Sans CJK font (SIL OFL 1.1) the Chinese glyphs come from. The file goes inside the game,
## and the addons/licenses_export plugin copies it next to the executable on export.
## godot --headless --script tools/make_licenses.gd

const NOTO_COPYRIGHT := "Copyright 2014-2021 Adobe (http://www.adobe.com/), with Reserved Font Name 'Source'.\nNoto is a trademark of Google Inc."

const OFL := """SIL OPEN FONT LICENSE
Version 1.1 - 26 February 2007

PREAMBLE
The goals of the Open Font License (OFL) are to stimulate worldwide
development of collaborative font projects, to support the font creation
efforts of academic and linguistic communities, and to provide a free and
open framework in which fonts may be shared and improved in partnership
with others.

The OFL allows the licensed fonts to be used, studied, modified and
redistributed freely as long as they are not sold by themselves. The
fonts, including any derivative works, can be bundled, embedded,
redistributed and/or sold with any software provided that any reserved
names are not used by derivative works. The fonts and derivatives,
however, cannot be released under any other type of license. The
requirement for fonts to remain under this license does not apply
to any document created using the fonts or their derivatives.

DEFINITIONS
"Font Software" refers to the set of files released by the Copyright
Holder(s) under this license and clearly marked as such. This may
include source files, build scripts and documentation.

"Reserved Font Name" refers to any names specified as such after the
copyright statement(s).

"Original Version" refers to the collection of Font Software components as
distributed by the Copyright Holder(s).

"Modified Version" refers to any derivative made by adding to, deleting,
or substituting -- in part or in whole -- any of the components of the
Original Version, by changing formats or by porting the Font Software to a
new environment.

"Author" refers to any designer, engineer, programmer, technical
writer or other person who contributed to the Font Software.

PERMISSION & CONDITIONS
Permission is hereby granted, free of charge, to any person obtaining
a copy of the Font Software, to use, study, copy, merge, embed, modify,
redistribute, and sell modified and unmodified copies of the Font
Software, subject to the following conditions:

1) Neither the Font Software nor any of its individual components,
in Original or Modified Versions, may be sold by itself.

2) Original or Modified Versions of the Font Software may be bundled,
redistributed and/or sold with any software, provided that each copy
contains the above copyright notice and this license. These can be
included either as stand-alone text files, human-readable headers or
in the appropriate machine-readable metadata fields within text or
binary files as long as those fields can be easily viewed by the user.

3) No Modified Version of the Font Software may use the Reserved Font
Name(s) unless explicit written permission is granted by the corresponding
Copyright Holder. This restriction only applies to the primary font name as
presented to the users.

4) The name(s) of the Copyright Holder(s) and the Author(s) of the Font
Software shall not be used to promote, endorse or advertise any
Modified Version, except to acknowledge the contribution(s) of the
Copyright Holder(s) and the Author(s) or with their explicit written
permission.

5) The Font Software, modified or unmodified, in part or in whole,
must be distributed entirely under this license, and must not be
distributed under any other license. The requirement for fonts to
remain under this license does not apply to any document created
using the Font Software.

TERMINATION
This license becomes null and void if any of the above conditions are
not met.

DISCLAIMER
THE FONT SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND,
EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO ANY WARRANTIES OF
MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT
OF COPYRIGHT, PATENT, TRADEMARK, OR OTHER RIGHT. IN NO EVENT SHALL THE
COPYRIGHT HOLDER BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER LIABILITY,
INCLUDING ANY GENERAL, SPECIAL, INDIRECT, INCIDENTAL, OR CONSEQUENTIAL
DAMAGES, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING
FROM, OUT OF THE USE OR INABILITY TO USE THE FONT SOFTWARE OR FROM
OTHER DEALINGS IN THE FONT SOFTWARE."""


func _init() -> void:
	var rule := "=".repeat(78)
	var out := PackedStringArray()
	out.append("DREAMED - THIRD-PARTY LICENSES / LICENCIAS DE TERCEROS")
	out.append(rule)
	out.append("Dreamed (c) IkZeta. All rights reserved. / Todos los derechos reservados.")
	out.append("")
	out.append("This game uses the following software and assets. Their notices follow.")
	out.append("Este juego usa el software y los recursos siguientes. Sus avisos van a continuación.")
	out.append("")

	# --- Godot Engine ---
	var v: Dictionary = Engine.get_version_info()
	out.append(rule)
	out.append("GODOT ENGINE %s" % v.get("string", ""))
	out.append("https://godotengine.org")
	out.append(rule)
	out.append("")
	out.append("This game uses Godot Engine, available under the following license:")
	out.append("")
	out.append(Engine.get_license_text().strip_edges())
	out.append("")

	# --- Componentes de terceros de Godot / Godot's third-party components ---
	out.append(rule)
	out.append("GODOT ENGINE THIRD-PARTY COMPONENTS")
	out.append(rule)
	out.append("")
	var used := {}
	for comp: Dictionary in Engine.get_copyright_info():
		out.append("- %s" % comp["name"])
		for part: Dictionary in comp["parts"]:
			for c: String in part["copyright"]:
				out.append("  (c) %s" % c)
			out.append("  License: %s" % part["license"])
			for lic: String in String(part["license"]).replace("(", " ").replace(")", " ").replace(" or ", " ").replace(" and ", " ").split(" ", false):
				used[lic] = true
		out.append("")

	# --- Textos de las licencias / License texts ---
	var info: Dictionary = Engine.get_license_info()
	var names: Array = used.keys()
	names.sort()
	for n: String in names:
		if not info.has(n):
			continue
		out.append(rule)
		out.append("LICENSE: %s" % n)
		out.append(rule)
		out.append("")
		out.append(String(info[n]).strip_edges())
		out.append("")

	# --- Noto Sans CJK ---
	out.append(rule)
	out.append("NOTO SANS CJK SC (Chinese glyphs / glifos chinos)")
	out.append("https://github.com/notofonts/noto-cjk")
	out.append(rule)
	out.append("")
	out.append("The game's Chinese font (Dreampix ZH) contains glyphs rasterised from Noto Sans CJK SC.")
	out.append("La fuente china del juego (Dreampix ZH) contiene glifos rasterizados de Noto Sans CJK SC.")
	out.append("")
	out.append(NOTO_COPYRIGHT)
	out.append("")
	out.append("This Font Software is licensed under the SIL Open Font License, Version 1.1.")
	out.append("")
	out.append(OFL)
	out.append("")

	# --- GeneralUser GS ---
	out.append(rule)
	out.append("GENERALUSER GS v2.0.3 (sound bank / banco de sonidos)")
	out.append("https://www.schristiancollins.com/generaluser.php")
	out.append(rule)
	out.append("")
	out.append("Some of the music is played with GeneralUser GS by S. Christian Collins.")
	out.append("Parte de la música está interpretada con GeneralUser GS, de S. Christian Collins.")
	out.append("")
	out.append("You may use GeneralUser GS without restriction for your own music creation, private or")
	out.append("commercial. GeneralUser GS inherits the usage rights of the samples contained within, all of")
	out.append("which allow full use in music production, including the ability to make profit from musical")
	out.append("recordings created with GeneralUser GS. (License v2.0)")
	out.append("")

	var f := FileAccess.open("res://LICENSES.txt", FileAccess.WRITE)
	f.store_string("\n".join(out))
	f.close()
	print("LICENSES.txt: %d licencias / licenses, %d líneas / lines" % [names.size(), out.size()])
	quit()
