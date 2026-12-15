# Dreamed

*Un roguelite de supervivencia en pixel art sobre un niño que sueña dentro de un sueño dentro de un sueño.*
*A pixel-art survival roguelite about a boy dreaming inside a dream inside a dream.* — [English summary below](#english-summary)

![Menú principal](docs/screenshots/menu.jpg)

Kroker es un niño con gafas y pelo negro que se queda dormido... y cada oleada es un sueño dentro del anterior, cada vez más raro y abstracto. Se juega como **Brotato**: el arma ataca sola y tú solo te mueves y esquivas. Entre sueño y sueño mejoras al estilo de **Hades**: en el plano astral aparecen dos personajes (tres desde el nivel 3 de Kroker) y cada uno te ofrece un don distinto.

- **Motor:** Godot 4.7, probado en **Godot 4.7.2**.
- **Idiomas:** español, inglés, portugués, francés, catalán y chino simplificado, que se cambian en Ajustes. La primera vez el juego arranca en el idioma del sistema si está disponible. Las traducciones viven en `tools/i18n/<idioma>.json` y `tools/i18n_build.py` las valida (marcadores, etiquetas) y genera `scripts/autoload/lang/i18n_<idioma>.gd`; lo que falte cae al inglés. El chino usa una fuente pixel de apoyo (`tools/make_font_zh.py`) que hay que regenerar si cambia `zh.json`. Glosario de términos en `tools/i18n/GLOSSARY.md`.
- **Controles:** teclado, ratón y mando. Los textos de controles cambian solos según uses teclado o mando.
- **Arte y sonido:** todo hecho con código, desde los sprites y la fuente hasta la música y los efectos (ver [Herramientas](#herramientas)).

---

## Cómo jugar

1. Abre `project.godot` con Godot 4.7.2 y pulsa **F5**.
2. En el menú principal, pulsa **Jugar**: llegas al **plano astral**. Ve al armario, acércate a un pijama para ver su carta y pulsa **F** para ponértelo (cada uno trae un arma distinta). Luego ve a la fuente del centro y pulsa **F** para empezar a soñar.
3. Sobrevive a cada sueño hasta que se acabe el tiempo. Tu arma ataca sola.
4. Recoge los **trozos de estrella** que sueltan los enemigos para subir de nivel. Las mejoras de nivel se eligen al acabar el sueño, para no cortar la pelea.
5. Al acabar cada sueño, en el **plano astral**, elige uno de los dos dones que te ofrecen.
6. La partida se guarda al empezar cada sueño. Si sales, **Continuar** en el menú principal te devuelve al principio de ese sueño.

### Controles

| Acción | Teclado | Mando |
|---|---|---|
| Moverse (también por los menús) | WASD o flechas | Stick izquierdo o cruceta |
| Modo especial (almohada de Svinho) | E | Y |
| Aceptar / avanzar diálogos | Intro, Espacio o clic | A |
| Volver | Esc | B |
| Pausa (con resumen de estadísticas y mejoras; si no cabe, se desplaza con la rueda o el stick derecho) | Esc | Start |
| Ver más en una ficha que no cabe | Rueda del ratón | Stick derecho |
| Saltar el despertar o la llegada a un sueño | Intro o F | A |
| Contador de rendimiento | F3 | (en *Ajustes → Pantalla*) |

El mando vibra al recibir golpes; se puede desactivar en *Ajustes → Accesibilidad*.

---

## Los pijamas

Siempre es Kroker, pero vestido distinto, y cada pijama trae su arma. Se empieza con cuatro y los demás se desbloquean jugando. Están en el armario del plano astral: al acercarte a un soporte sale la carta de ese pijama, con su ficha de valoraciones y todas sus bonificaciones de serie (si no caben, la ficha se desplaza: con la rueda o, con mando, sola y con el stick derecho). Los bloqueados se ven en silueta, con cómo se consiguen.

![El armario del plano astral: la tiendecita de pijamas](docs/screenshots/seleccion.jpg)

| Pijama | Arma | Cómo ataca | De serie | Cómo se desbloquea |
|---|---|---|---|---|
| **El Bateador** | Bate | Golpe cuerpo a cuerpo al enemigo más cercano | +20 % de daño y 3 de regeneración | Desde el principio |
| **El Guardián** | Escudo-almohada | Poco daño, pero empuja mucho en cono | +4 de defensa, +5 de vida máxima, 2 de regeneración y algo más lento | Desde el principio |
| **El Cuentacuentos** | Libro | Hace caer de 1 a 3 rayos del cielo; cada uno golpea a un enemigo. Su golpe fuerte (cada 5) empuja hacia el agujero más cercano (a menos de 240) y un rayito violeta lo señala | −2 de vida máxima, −10 de suerte y 6 % de robo de salud | Desde el principio |
| **El Barrepesadillas** | Aspiradora | Atrae al enemigo al que apunta mientras lo daña. Si está a media vida o menos y lo arrastras por un agujero, se cae | +20 % de velocidad, +3 de vida máxima y 5 % de robo de salud | Desde el principio |
| **El Pistolero** | Pistola de dedos | Rayos láser con un efecto al azar: normal, atraviesa, empuja, crítico x1,75, rebota... o sale hacia atrás. La suerte hace más probables los buenos | +10 de suerte y 5 % de robo de salud | Llegar al Acto 2 |
| **El Abrazaosos** | Oso de peluche | Le arranca pelusa al osito y se la pega al enemigo: cada pelusa lo frena, los que se tocan se quedan pegados y una bola de 5 se aplasta | +6 de vida máxima y 3 de regeneración | Llegar al Acto 3 |
| **El Crack** | Pelota | La chuta al enemigo más cercano (poco alcance); rebota de uno a otro y vuelve. Mientras está en el aire no puede chutar otra | +15 % de daño, +20 % de velocidad, +4 de vida máxima, +6 de parry, −2 de defensa y −10 de suerte. Empieza con la mejora de Svinho a nivel 3 | Amistad 4 con Svinho |
| **El Ingeniero** | Portátil | Pone torretas que disparan solas y no desaparecen (ver abajo); las 2 primeras de cada sueño las monta deprisa | +5 de vida máxima, +5 de suerte y −15 % de velocidad de ataque | Amistad 4 con Silly |
| **El del 47** | Botas steampunk | Patadas propulsadas por los motores de las botas, en combo (ver abajo). Kroker las maneja con un mando pequeño en la mano | +10 % de velocidad, +1 de defensa y 2 de regeneración | Amistad 4 con Doc |
| **El del bosque** | Collar de druida | Cuerpo a cuerpo. Cada 8 s el espíritu del collar cambia de forma: oso, pantera o buitre (ver abajo). Pijama verde de hojas | +1 de vida máxima, 2 de regeneración y +5 de suerte | Llegar a nivel 20 en una partida (en WoW, el druida aprende la forma felina al 20) |
| **El Malabarista** | Yoyó | Alcance medio. Lo lanza al enemigo más cercano y vuelve por la cuerda; a la ida y a la vuelta roza a los que se cruza (45 % del daño). Cuando ha dado 2 golpes, el siguiente (anillo rosa lleno) se engancha y, al recoger, arrastra al enemigo hacia Kroker con tanta fuerza que le pasa de largo: perfecto para tirarlo por el agujero que tiene detrás (si hay uno en esa dirección, apunta a él; si el enemigo está pegado a Kroker, lo voltea hacia el agujero más cercano). A los jefes solo les hace daño. Pijama rosa de lunares | Algo más rápido, +2 de vida máxima, +10 de alcance y +5 de suerte | Tirar 5 enemigos seguidos por los agujeros |

Cada pijama tiene un **post-it** con los actos que has superado con él (Actos I, II y III; estrella en normal, luna en pesadilla), al estilo de *The Binding of Isaac*. Superar un acto en pesadilla también marca el normal. Todo lo que tiene tiempo de recarga muestra un anillo de carga en la propia arma, como la stamina de *Zelda*.

### Las torretas del Portátil

- Como mucho hay **3 torretas de disparo** (más con Silly). Salen de tarde en tarde y, una vez puestas, se quedan; si una se queda muy lejos en el pasillo infinito, Kroker la recoloca.
- **Suben de nivel con el Ataque de Kroker**, también las que ya están puestas: nivel 2 con un 10 % (queman), 3 con un 25 % (empujan) y 4 con un 45 % (hacen sangrar). Cada nivel tiene un modelo más futurista; la de nivel 4 flota.
- Algunas mejoras traen **torretas especiales**, una de cada, que aparecen solas al empezar el sueño en sitios al azar y separadas (cerca de ellas no se pueden poner torretas de disparo):
  - **Doc:** torreta curativa que te dispara balas curativas si te falta vida.
  - **Stolk:** muñeco de boxeo que atrae a los enemigos cercanos y les da puñetazos con mucho empuje.
  - **Mr. Ad:** torreta dorada que apunta al enemigo con menos vida y remata a los que tienen menos del 15 %; cada remate da Realidad Fragmentada.
  - **El Pinche:** fogón que atrae enemigos y, si se juntan muchos a su lado, explota; al rato vuelve a aparecer.

### Las botas steampunk

- **Combo de tres golpes:** patada con la derecha, patada con la izquierda y un **giro** de 360° con la pierna estirada: es cuerpo a cuerpo como las patadas, hace poco daño pero **empuja mucho** a los que tiene al lado y **devuelve los proyectiles** que le llegan (vuelven dorados y dañan a los enemigos). Si pasa un rato sin atacar, el combo vuelve a empezar.
- **Dash:** pulsa **espacio** (R1 / RB en el mando). Kroker sale disparado hacia donde se mueve (o hacia donde mira si está quieto) con los motores a tope, no le pueden dar mientras dura ni un momento después (parpadea) y, si arrolla a un enemigo, le hace mucho daño y lo empuja lejos (sirve para tirarlos por los agujeros). Tiene su propio anillo de recarga.
- **Mejoras:** Svinho (Chilena: el pateado sale volando contra otros), Stolk (+daño), Silly (el dash se recarga antes y congela), Doc (vida máxima a cambio de patadas más lentas), Mr. Ad (+velocidad por cada 10 de Realidad Fragmentada) y el Pinche (las patadas queman).

### El collar de druida

- **Kroker se convierte en el animal:** con el collar como arma principal, Kroker desaparece y **es** el oso, la pantera o el buitre, a su tamaño y con animaciones propias (andar, respirar, zarpazo, rugido de pie, salto estirado, aleteo y picotazo). Los tres llevan sus gafas redondas, su mechón negro y el collar al cuello. Al andar, el oso da pasos cruzados levantando las zarpas y balanceándose, cabecea a contratiempo y olfatea cuando está quieto; la pantera estira y encoge la espalda en cada zancada, con la cola siguiéndola con retraso y la cabeza fija en la presa; el buitre aletea más rápido y se inclina hacia delante al moverse, y quieto planea a ratos con las alas abiertas mirando a los lados. Al darse la vuelta se estrechan un instante, como si giraran. La segunda arma flota encima del lomo con un brillo verde. Kroker empieza cada sueño siendo él y se transforma nada más empezar la oleada; cada transformación tiene su pequeña animación (la forma de antes se encoge entre hojas y un destello y sale la nueva). La rapiña la hace un buitre fantasma. Si el collar es la segunda arma, Kroker sigue siendo humano y el animal le acompaña como espíritu.
- **Formas:** cada 8 s la forma cambia (con un remolino de hojas y una barra de carga del color de la forma; un segundo anillo marca la habilidad de la forma). Empieza en una al azar. Cada forma tiene su rol:
  - **Oso (tanque):** zarpazos en abanico que empujan muchísimo, +2 de defensa y algo más lento. Al aparecer **ruge**: aturde un momento y aparta a los de alrededor. Su **pelaje** (anillo de pelo a los pies) para un golpe entero y se recarga en 8 s, y cada vez que le dan el oso devuelve el zarpazo alrededor (**represalia**, más fuerte contra quien le ha pegado).
  - **Pantera (pícara):** arañazos rápidos con un 20 % de crítico y +25 % de velocidad. Al aparecer, Kroker entra 1,5 s en **sigilo** (se vuelve una sombra): los enemigos que no son jefes le pierden la pista, husmean sin rumbo y ni le tocan ni disparan; se rompe si le dan. El primer zarpazo es una **emboscada** (×3 y sangrado), y cada baja prepara otra (como mucho una vez cada 5 s). Si no hay nadie a mano, la pantera lanza una **zarpa de sombra** contra uno que esté hasta a 280 px (sin moverte del sitio). Cada arañazo se ve como un **zarpazo de tres garras** curvas que cruzan al enemigo en diagonal (más grandes si es crítico), y la zarpa de sombra deja una estela con **huellas** hasta la presa.
  - **Buitre (vuelo):** baja **en picado** sobre el enemigo de al lado con menos vida, le raja con las garras (y suelta unas plumas que caen meciéndose) y **remata** a los que bajan del 12 % (no a los jefes), curando un poco. Kroker **levita**: pasa por encima de muebles y escombros, los charcos no le frenan y los sismos y los cristales del suelo no le hacen daño. Cada 10 s hace **rapiña**: agarra a un enemigo ligero (no élite ni jefe) cerca de un agujero y lo suelta encima.
- **Mejoras:** Svinho (Manada: el golpe salta a otros), Stolk (+daño en todas las formas), Silly (al cambiar de forma congela a los de alrededor), Doc (vida máxima a cambio de daño), Mr. Ad (+ataque por cada 10 de Realidad Fragmentada) y el Pinche (los golpes hacen sangrar).

![Kroker convertido en pantera con el collar de druida](docs/screenshots/druida.jpg)
- En la habitación, el collar espera en la alfombrita del conejo.

---

## Los sueños

### Acto 1: la habitación (sueños 1–5)

![La habitación](docs/screenshots/habitacion.jpg)

Kroker se despierta, se pone las gafas y va a por su arma: el bate en la pared, la almohada y el osito de la cama, el libro del escritorio, la aspiradora de la esquina y, cuando ya son suyas, las botas steampunk bajo la ventana, el portátil abierto encima del escritorio y el balón en el haz de luna. La pistola de dedos no hay que buscarla: la levanta junto a la cara, hace girar el dedo como un revólver, hace clic y sopla el humo. En cada sueño la habitación se corrompe un poco más: salen grietas, trozos de pared flotando y **agujeros** en el suelo y en la pared. Si empujas un enemigo a un agujero, cae y muere aunque le quede vida.

Arriba en el centro hay un **cronómetro con el tiempo total de la partida**; solo cuenta mientras juegas (no en las mejoras, la tienda ni la pausa).

| Sueño | Enemigo nuevo |
|---|---|
| 1 | **Foox**: zorro fantasma, lento y frágil |
| 2 | **Matón**: enorme, mucha vida y golpes fuertes |
| 3 | **Tirachinas**: marca la trayectoria antes de disparar |
| 4 | **Esqueleto**: se desmonta y, si no rompes sus huesos, se vuelve a levantar |
| 5 | **Jefe: la habitación despierta**. Primero la cama, que salta y provoca un sismo; luego la estantería, que lanza libros; y por último el baúl, que huye y suelta enemigos |

### Acto 2: el salón (sueños 6–10)

![El salón](docs/screenshots/salon.jpg)

Tras vencer al jefe, el sueño se hunde un poco más y Kroker cae en el salón de casa: chimenea de piedra, sillón de la abuela, una tele antigua con nieve y un sofá que tapa a quien pasa por detrás. Como la habitación del Acto 1, el salón se ve con un poco de zoom para que ocupe casi toda la pantalla.

| Sueño | Novedad |
|---|---|
| 6 | **Nidos y mosquitos**: el nido no se mueve, pero suelta mosquitos mientras no lo rompas. Los mosquitos son diminutos y frágiles, pero muy rápidos y salen a montones |
| 7 | **Chapuzas**: un topo ingeniero steampunk (gafas de latón, delantal de cuero, llave inglesa y mochila de vapor) que corre al agujero más cercano, lo tapa con tablones y monta encima una **torreta de vapor** que te dispara pernos con aviso. Mientras la torreta aguante, por ese agujero no cae nadie; al romperla, los tablones se hunden. Él no pega, huye y a los 7 s va a montar otra (máx. 2 suyas y 3 en total). No se le puede tirar por los agujeros: hay que matarlo a golpes. Como mucho 2 a la vez; desde el sueño 8 sale de vez en cuando en todos los actos |
| 8 | **Cyberpunk** (raro, como mucho 2 a la vez): se lanza a base de dashes que marca antes en el suelo y, si se te queda cerca, te **hackea**: te baja una estadística al azar hasta que lo derrotas |
| 9 | **Tic-Tac**, un despertador con patas: corre hacia ti a saltitos haciendo tic-tac, cada vez más deprisa. No muerde, pero si le dejas sonar (se le acaba la cuerda o te toca) despierta a todos: los enemigos van un 30 % más rápido 5 s. Si lo rompes antes, nada. Si lo tiras por un agujero, suena desde abajo, amortiguado, y adormece a todos (van a la mitad 3 s). Desde aquí sale de vez en cuando en todos los actos |
| 10 | **Jefe: El Chef**, un Kroker adulto cocinero que sale de la tele |

**El Chef** tiene tres ataques, todos avisados antes:

- **Cuchillos** en abanico: si te da uno, sangras durante un rato.
- **Sartenazo** de cerca: si te da, te quedas clavado medio segundo.
- **Platos** lanzados en arco a puntos marcados: al romperse dejan trozos en el suelo que hacen daño al pisarlos.

Con menos de la mitad de vida se enfada: ataca más a menudo y lanza más cosas.

El resto del salón:

- **Gato Siniestro** (*Sinister Cat*): un gato pequeñito y cabezón (la mitad de alto que Kroker), de pelo ciruela casi negro con rayas turquesa, ojos verde lima de rendija, una sonrisa enorme de oreja a oreja y la cola enroscada en forma de interrogación. Siempre está tumbado en el aire, panza abajo y estirado a lo largo, con la barbilla apoyada en las patas delanteras cruzadas, subiendo y bajando despacio como en una hamaca. Flota junto a la fuente del plano astral desde el principio y es el **consejero**: cada vez que hablas con él te da un consejo. Primero, los que aún no te ha contado, en orden de tutorial (la fuente, moverse, los agujeros, el golpe fuerte, los niveles, los dones, las palabras resaltadas, el museo, el álbum, el tatami...), y solo cuando ya tienen sentido (la pesadilla, la fiebre, la segunda arma o los dúos esperan a que los desbloquees). Cuando tiene algo nuevo que contar le sale un «!» encima. Después de cada partida, antes del consejo, comenta cómo te fue. De vez en cuando se desvanece y solo quedan flotando los ojos y la sonrisa. Durante los sueños, cuando hay un consejo de la primera vez, **se asoma por la esquina de abajo a la izquierda** de la pantalla (primero la sonrisa, luego el resto) y te lo cuenta en un **bocadillo pegado al borde**, escrito letra a letra mientras mueve la sonrisa, sin meterse en medio del combate. Si Kroker o algún bicho pasan por detrás, el bocadillo se vuelve casi transparente; con un clic se despide antes; y si llegan varios consejos seguidos los dice en fila (unos puntitos avisan de que hay más), en vez de pisarse. Fuera de los sueños, el consejo sale en un cartel con su cara. No tiene amistad ni propinas: aconseja a todos por igual.

  ![El Gato Siniestro dando un consejo en pleno sueño](docs/screenshots/gato.jpg)

- **Kioskera Charo** (*Karen* en inglés, *Cleide* en portugués, *Josiane* en francés, *Xaro* en catalán, *王阿姨* en chino): la primera vez que llegas, te da la bienvenida y te explica dónde estás. De vez en cuando abre su kiosco para venderte cosas a cambio de **Realidad Fragmentada**. Una vez la conoces, también aparece tras el sueño 3 del Acto 1.
- **Realidad Fragmentada:** la moneda de Charo. Sale de lo que más guerra da y de lo que se cae y no vuelve... Una vez conoces a Charo, también se gana en el Acto 1 de las partidas siguientes. Tirar enemigos por los agujeros solo la da a veces (casi nunca durante un jefe).
- **El kiosco** tiene 35 artículos y mejora con cada acto: en el Acto 1 vende cosas flojas y baratas (4–6 ◆); desde el Acto 2 todo es bastante más caro: en el 2 cosas medias (10–17 ◆), en el 3 cosas buenas (23–36 ◆), como la tarta de cumpleaños (+5 de vida máxima), el pack de pilas (dos niveles) o el periódico del domingo (dos mejoras suben de nivel), y en el 4, la Metrópolis (sueños 17 y 19), lo mejor y lo más caro (35–54 ◆): bebida energética, gato de la suerte, botiquín, cómic de SuperK y enciclopedia. Cambiar el mostrador cuesta 1 ◆ en el Acto 1, 3 en el 2, 5 en el 3 y 7 en el 4 (y 1 más cada vez). Se puede pagar por **cambiar el mostrador**; los artículos ya comprados se quedan.
- **Cachivaches** (`trinkets.gd`): 14 artículos que no suben estadísticas, sino que hacen algo propio; si compras varios del mismo, el efecto se acumula, aunque cada copia extra suma menos (el patito y el despertador solo se compran una vez).
  - Acto 1: **patito de goma** (para el primer golpe de cada sueño; solo se compra uno), **petardos** (cuando te dan, estallan: 3 de daño y empujan lejos), **hucha de cerdito** (9 ◆; al acabar cada sueño, 1 ◆ por cada 8 ahorrados, hasta 4 en total; con dos huchas, por cada 6; con tres, por cada 5).
  - Acto 2: **globos de agua** (cada 5 s cae uno sobre el enemigo más cercano: 4 de daño y ralentiza), **silbato de árbitro** (cada enemigo que cae por un agujero te cura 2), **brújula de sueños** (15 ◆; tu golpe fuerte empuja hacia el agujero libre más cercano, a menos de 220, +80 por cada brújula más; al libro le suma 100; una aguja dorada lo señala), **muñeco vudú** (quien te hace daño recibe el triple; los jefes, solo el mismo daño), **imán de nevera** (los trozos de estrella vienen desde el doble de lejos).
  - Acto 3: **caja de cerillas** (20 % de que quien derrotas queme a los de al lado, salvo si ya ardía: así no hay cadenas), **despertador** (con poca vida suena y congela 2,5 s a los de alrededor, una vez por sueño; solo se compra uno), **piñata** (los élites siempre sueltan un objeto y 2 ◆ más). También la **pala de playa** (26 ◆): cada 16–20 s cava un agujero pasajero como los de los Bostezos junto a un enemigo, por el lado contrario a Kroker (antes con más palas; durante el evento Bostezos no cambia nada).
  - Acto 4: **bola de nieve** (al subir de nivel congela 2 s toda la pantalla) y **caja de música** (cada 14 s, una nana duerme 3 s a los de alrededor y reciben un 50 % más de daño).
- **En la pausa** se ve lo que has comprado en el kiosco, con cuántos de cada (por ejemplo, *Pila del despertador x2*).
- **La chimenea:** en algunos sueños está encendida. Ponte delante y pulsa la **F** (A en el mando) para echar una de tus mejoras al fuego: pierde un nivel, pero ganas Realidad Fragmentada, más cuanto más nivel tenga (16, 24 o 32; 40 si es legendaria).

![El kiosco de Charo](docs/screenshots/kiosco.jpg)

### Segunda arma

Al vencer a El Chef eliges una **segunda arma**, siempre del otro tipo: si tu pijama lleva un arma cuerpo a cuerpo (bate, almohada, oso, botas o collar de druida), eliges una a distancia (libro, aspiradora, pistola de dedos, pelota, portátil o yoyó), y al revés. Solo salen las que ya tengas desbloqueadas. Kroker lleva la segunda arma en la mano libre, ataca sola y tiene **sus propias mejoras**. En el plano astral, cada don tiene una pestaña por arma para decidir a cuál va.

### Acto 3: el pasillo del colegio (sueños 11–15)

![El pasillo del colegio](docs/screenshots/pasillo.jpg)

Un pasillo **infinito** hacia los lados, al estilo de la biblioteca de *Vampire Survivors*: la cámara sigue a Kroker entre taquillas, puertas de clase, baños, fuentes y vitrinas, todo con luz de anochecer. El suelo está encerado: refleja la pared, cada vez más tenue, y los fluorescentes dejan charcos de luz. Las puertas se rompen y sirven de boquete para tirar enemigos. Por rendimiento, el pasillo solo se vuelve a dibujar cuando cambia algo (trozo, agujeros, quemaduras, puertas); lo que se mueve (estrellas, copos, luz de las grietas, chispas) va en una capa aparte a 20 por segundo, y grietas y estrellas se dibujan por lotes.

| Sueño | Novedad |
|---|---|
| 11 | **Marionetas**: cada una sale con un brazo distinto: cuchilla (te hace sangrar), barra eléctrica (te paraliza) o arcabuz (bala potente, la marioneta sale despedida hacia atrás) |
| 7+ | **Atrapasueños** (raro, como mucho 2; desde el Acto 2 en todos): una araña hecha de un atrapasueños de mimbre con plumas por patas. Huye de Kroker y teje telarañas en el suelo (3 como mucho, duran 26 s). Las telarañas **atrapan los trozos de estrella** que caen dentro: no se pueden coger y suben despacio hasta la araña, que se los come y crece (se ven girando dentro del aro). Si la matas, suelta todo lo comido y la mitad más; si la tiras por un agujero, se lo lleva. Las telarañas frenan a todos y el enemigo que entra lanzado por un golpe fuerte se queda pegado 1 s. **En la ciudad** teje de farola al bordillo de enfrente: telarañas largas que cruzan la calle. Si entra un enemigo con **pelusa del oso**, la telaraña se vuelve **pegajosa** del todo (mechones de pelusa) y pega 1 s a cualquier enemigo que la pise, vaya lanzado o no. Un **Bostezo** que se abre cerca **se la traga** entera (¡Glup!) y suelta los trozos que tenía |
| 12 | **Examen suspenso**: un folio volador con un cero enorme en rojo. Se esconde detrás de los demás enemigos y te lanza borrones de tinta; si te da, llevas un **cero** encima de la cabeza (con un hilo de tinta hasta él) y recibes un 25 % más de daño hasta que le pegues o lo tires por un agujero. Tiene poca vida y huye |
| 13 | **Gólem de papel higiénico**: lento, con mucha vida y poca defensa. Si te pega, te deja **mal olor**: una de tus dos armas deja de atacar un rato |
| 14 | Kiosco de Charo |
| 15 | **Jefe: el Ovni** |

**El Ovni** pasa por el pasillo dando tumbos y lo destroza: quema las paredes, dispara láseres, abre agujeros en el suelo con su rayo y deja caer enemigos. Mientras vuela no se le puede dar; cada cierto tiempo se estrella justo donde está Kroker (con aviso en el suelo) y ahí sí, pero en el suelo suelta anillos de láseres con un hueco para esquivar. A media vida se enfada: más láseres, dos rayos a la vez y más enemigos. Al vencerlo (o aguantarlo) se acaba el Acto 3 y el sueño sigue en la Metrópolis.

### Acto 4 (el final): la Metrópolis (sueños 16–20)

Una **ciudad grande y abierta** que se recorre en todas direcciones, al estilo de las ciudades centrales de los juegos de Pokémon: avenidas en cruz, una gran plaza con fuente, la torre de los sueños al norte, tiendas, casas y bloques de pisos, un parque con estanque, un jardín con parterres al sur y un bosque alrededor (plano de 44 × 30 baldosas, `tools/make_city_map.py`). La cámara sigue a Kroker en las dos direcciones y, si pasa por detrás de un edificio, el edificio se vuelve transparente. Los enemigos rodean los edificios para llegar hasta ti.

Cada sueño la ciudad tiene una **estética distinta**, sin repetir en la partida: **synthwave** (neón rosa y cian, palmeras de neón), **steampunk** (ladrillo, latón, engranajes y adoquines), **de queso** (una ciudad de merienda: casas de emmental, cheddar y queso azul, calles de chocolate y árboles de uvas), **Aero** (cristal brillante, burbujas y verde), **solarpunk** (estuco cálido con balcones de madera y jardines verticales, baldosas de barro, plaza de trencadís y adoquín ecológico con hierba), **dieselpunk** (art déco oscuro y dorado) o **brutalista** (hormigón gris). Arriba a la derecha sale cuál toca.

Todo está cuidado al detalle, en pixel art visto desde arriba: las casas tienen **tejado a dos aguas** con tejas, cumbrera y chimenea; los bloques y tiendas, **azoteas con pretil**, gravilla y cosas encima (aires acondicionados con el ventilador girando, depósitos de agua, casetas, placas solares, claraboyas, un **helipuerto** en los bloques grandes) y además el detalle de cada estética (vallas de neón, chimeneas con humo, agujeros de queso, cúpulas de cristal, huertos, bloques de hormigón...). Las fachadas llevan cornisa, zócalo, escalón y felpudo; las tiendas, cartel luminoso; la torre, una antena con baliza y un cartel de estrellas. Delante de los edificios hay jardineras, papeleras y máquinas expendedoras. La plaza tiene una **fuente redonda de dos platos** con chorros y ondas, el parque un **estanque** con orilla de piedras, nenúfares y juncos, y el suelo grietas, charcos, hojas y sumideros. Por encima, cada ciudad tiene su **ambiente**: cuadraditos de neón, humo y chispas, migas de queso, burbujas, pétalos, ascuas o lluvia. Es tenue a propósito, y el suelo va un pelín más apagado que los personajes, para que en una ciudad tan cargada se vea siempre quién te ataca. Por rendimiento, las fachadas animadas (neón, brillos) se redibujan 12 veces por segundo, cada edificio en su turno. El suelo se dibuja con cuatro baldosas de margen y solo se rehace cuando la cámara se acerca a ese borde; además se dibuja **agrupado por tipo** (primero las baldosas de cada textura, luego los rectángulos, las líneas, los polígonos y las luces), así el renderizador lo junta en pocas llamadas. Las ondas de la lluvia y los chorros de la fuente usan una textura de aro y otra de gota en vez de polígonos, y la fuente y las alcantarillas que no se ven no se dibujan. En total, el acto 4 pasó de 670–1035 a 400–750 llamadas de dibujo por fotograma. Además, **cada edificio se «hornea»** la primera vez que se ve: graba lo que dibuja en cinco instantes, lo que sale igual en todos (y no queda encima de nada animado) se pinta una sola vez en una imagen a la misma densidad de píxeles con la que se ve, y en cada fotograma solo se dibuja esa imagen y lo que se mueve (neón, focos, engranajes, humo...). Los edificios pasaron de 100–270 llamadas a unas 5–45; al estallar en el último sueño se vuelven a hornear. Las partículas del ambiente (vapor, burbujas, pétalos) usan texturas y van juntas en una llamada por tipo.

**Calles y estilo propio de cada ciudad.** Los brazos de las avenidas son **calzadas de verdad**: bordillo, doble línea en medio, carriles, pasos de cebra y **coches aparcados** (con la forma de cada ciudad, y estorban). La steampunk tiene adoquines y **raíles de tranvía**; la solarpunk, una **mediana con césped** y carril bici; la synthwave y la aero, líneas que brillan; la noir, asfalto mojado con reflejos. Cada ciudad construye a su manera:
- **Synthwave:** tubos de neón que laten en cornisas, esquinas y cumbreras, azoteas con rejilla de neón y casas convertidas en tiendas.
- **Steampunk:** tuberías de cobre con llaves por las fachadas, azoteas de chapa de cobre con pátina y buhardillas encendidas.
- **Queso:** fondue dorada chorreando de los tejados y tejados de cera roja de gouda con su etiqueta.
- **Aero:** casas cápsula de tejado redondo, lucernarios de cristal y un brillo que recorre las fachadas.
- **Solarpunk:** cubiertas verdes con césped y caminito, hiedra colgando y placas solares en los tejados.
- **Dieselpunk:** buhardillas y focos que barren el cielo desde los bloques.
- **Brutalista:** sin tejados a dos aguas, solo bloques de hormigón con voladizos y manchas de lluvia.

Los bloques de pisos son más altos, los **rascacielos que se caen** tienen vestíbulo, cara lateral en sombra y un remate de cada ciudad (pirámide de neón, cúpula con reloj, cuña de queso, cúpula de cristal con hoja, jardín con molino, aguja art déco o bloques de hormigón), los árboles ya no salen en filas perfectas y, en las ciudades de noche, las farolas y los escaparates **iluminan el suelo**.

Cada ciudad tiene además sus **propias azoteas**: parabólicas y pirámides holográficas de neón (synthwave), calderas con manómetro y engranajes girando (steampunk), cuñas de queso y latas de galletas (queso), burbujas de cristal con plantas y molinillos blancos (Aero), huertos y aerogeneradores (solarpunk), focos que barren el cielo y torres de radio (dieselpunk) y bloques y tiros de ventilación con franjas amarillas (brutalista). La ciudad de queso es una ciudad de merienda: fachadas de tres quesos (emmental con agujeros, cheddar naranja con toldos de picnic y queso azul con vetas), ventanas redondeadas con cortinas rojas y tomatitos en el alféizar, tejados de cera roja, aceras de pan de molde, plaza de galleta salada, calles de tableta de chocolate con pasos de cebra de chocolate blanco, césped de lechuga con tomatitos y aceitunas, parras de uvas sobre palitos de pan, farolas de palito de pan con una aceituna encendida y fondue en la fuente y el estanque; la Aero, muros cortina de cristal azul con brillos; la brutalista, hormigón con marcas de encofrado, ventanas hundidas con plantas, paneles de balcón de colores, musgo al pie, alguna pintada, plaza de losas de hormigón lavado con franja podotáctil y rejillas, y césped con dientes de león; la solarpunk, estuco cálido con ventanas en arco de madera y cristal turquesa, balcones de listones con macetas de barro y plantas que cuelgan, un jardín vertical, aceras de barro cocido con juntas de musgo, plaza de trencadís, calles de adoquín ecológico con hierba y prados con margaritas; la Aero, además, baldosas de cristal con degradado, reflejo y burbujas. La dieselpunk es art déco: pilastras con remate dorado, ventanas altas con luz cálida, abanicos dorados, estandartes rojos y zócalo de piedra crema; calles de acero remachado con óxido, plaza de terrazo con abanicos, azoteas con agujas escalonadas, depósitos remachados, focos que barren el cielo y un mástil de amarre de zepelines, y de vez en cuando cruza la ciudad la sombra de un zepelín.

- **Derrumbes:** por las calles hay rascacielos estrechos en pie desde el principio del sueño (10, o 16 en el último). Con el tiempo se van deshaciendo: se agrietan, se les revientan ventanas, se inclinan hacia donde caerán, sueltan cascotes y tiemblan cuando están a punto. De vez en cuando se cae uno de los que están cerca de Kroker (el más deshecho): primero se marca su sombra en el suelo; luego cae, hace mucho daño a lo que pille debajo (a ti también) y sus **escombros cortan el paso** casi medio minuto. Del rascacielos queda el muñón roto, que sigue estorbando.
- **Fuente y estanque:** su choque sigue su forma redonda (antes eran cuadrados y había muros invisibles en las esquinas).
- **Alcantarillas:** cada sueño hay más abiertas; sirven de agujero para tirar enemigos.

| Sueño | Novedad |
|---|---|
| 16 | **Unidad Especial**: una furgo blindada que vuela. Llega con la sirena, da vueltas alrededor de Kroker y suelta **policías** por una cuerda hasta que la derribas; al caer, revienta y daña a los de alrededor. Los policías tienen poca vida, disparan ráfagas de tres con su fusil de asalto y **cada bala hace sangrar**. Como mucho apuntan tres a la vez, solo los que se ven en pantalla y solo si tienen línea de tiro: **los edificios y los escombros paran las balas** (de cualquier enemigo de la ciudad, y también los proyectiles de Kroker: el láser se estrella, el balón, el yoyó y la almohada vuelven, y las armas solo eligen objetivos que se ven), y el aviso rojo se corta donde chocará la bala. Su uniforme cambia con la estética de la ciudad: visera de neón (synthwave), casco de bobby con gafas de latón y bigote (steampunk), casco de cera roja de quesito (queso), escafandra de burbuja (Aero), sombrero de guardabosques con hoja (solarpunk), gorra de plato, gabardina y brazalete (dieselpunk), máscara de gas (brutalista) o sombrero y gabardina (noir). Van por piezas: andan moviendo las piernas, el fusil apunta de verdad hacia Kroker y retrocede con cada bala |
| 17 | **Antidisturbios**: salen de las alcantarillas abiertas. No te persiguen ni atacan: se quedan detrás y ponen **escudos** a los demás (dos cada vez, cinco como mucho). Un enemigo con escudo apenas recibe daño ni empujones, y el escudo solo desaparece cuando cae el antidisturbios que lo puso. Kiosco de Charo |
| 16-20 | **Agujeros de colores**: en cada sueño de la ciudad, dos de las alcantarillas abiertas brillan de un color, con su símbolo flotando encima. Tirar a un enemigo por la **dorada** suelta 3 trozos de estrella; por la **verde**, cura 1; por la **violeta**, da 1 de Realidad Fragmentada; y por la **roja**, recarga las armas. Así importa a qué agujero apuntas, no solo cuál está más cerca |
| 19 | Kiosco de Charo |
| 20 | **El último sueño**: noir retrofuturista y jefe final, **Evil Ad** (ver abajo). Si lo derrotas o aguantas, Kroker se despierta de verdad y se acaba la partida |

#### Sueño 20: noir retrofuturista y Evil Ad

El último sueño siempre tiene la misma estética: **noir retrofuturista**. Todo se ve en blanco y negro con mucho contraste, grano de película, rayas de proyector y viñeta; **solo el rojo conserva su color** (los rótulos de neón, la cinta del sombrero de Kroker... y Evil Ad). Rascacielos art déco con ojos de buey, ventanales con persianas venecianas y rótulos de neón rojos verticales, calles de asfalto mojado, plaza de terrazo a rombos, árboles pelados, farolas de globo, lluvia fuerte, relámpagos, focos que barren el cielo y la sombra de un zepelín. Kroker lleva un sombrero de detective.

- **Cinemática:** el sueño empieza con franjas de cine. Kroker, apoyado en la pared de un edificio, piensa en su viaje como un detective de cine negro, en recuadros de papel que salen letra a letra (la F pasa al siguiente, Esc lo salta). Al acabar, los edificios de alrededor **estallan** uno tras otro (se quedan ardiendo, con las ventanas reventadas y humo) y caen un par de rascacielos. La cámara se aleja hasta ver toda la ciudad, y las **vallas publicitarias** (la ciudad está llena: «BUY NOW», «OBEY», «DON'T WAKE UP», «SALE -99%», la sonrisa de Evil Ad...) y las **pantallas** de las fachadas se arrancan, suben al cielo y giran en un remolino cada vez más apretado hasta que se juntan y **forman a Evil Ad**. La cámara vuelve, Evil Ad se planta delante de Kroker y hablan (él en una pantalla roja, Kroker en papel): Evil Ad era la suscripción premium de Mr. Ad y todos los sueños estaban patrocinados por él. «Esta noche cancelo la suscripción.» «¡NO CAMBIES DE CANAL!», y empieza la pelea.
- **Evil Ad:** la versión retorcida y delirante de Mr. Ad. Una tele gigante rajada con ojos de «$» que giran y una sonrisa enorme, cuerpo de chapa roja oxidada con anuncios que pasan a toda velocidad por la barriga, cables que se mueven como tentáculos con megáfonos y teles pequeñas dando vueltas a su alrededor. Flota por encima de la ciudad (no le paran los edificios) y va cambiando de "programa":
  - **Teletienda:** se mueve alrededor de Kroker rociando abanicos de monedas rojas.
  - **Pop-ups:** suelta ventanas de anuncio («SALE!», «BUY!»...) que van a por Kroker y **estallan** a los 5 segundos si no las rompes antes.
  - **Zapping:** carga los ojos (con aviso) y barre la calle con un rayo de interferencias.
  - **Corte publicitario:** «Volvemos después de la publicidad...»: se mete en la estática (no se le puede dar), aparece un aviso en el suelo donde está Kroker y cae encima con una onda y un anillo de monedas.
  - **Patrocinado:** llama a policías y otros enemigos de la ciudad.
  - **Un mensaje de nuestros patrocinadores:** te llena la pantalla de pop-ups chillones que parpadean y se mueven («¡HAS GANADO!», «¿SEGURO QUE QUIERES DESPERTAR?»...) y no dejan ver. Cada uno se cierra con un **QTE**: la tecla **1-4** o uno de los **cuatro botones de la cara del mando** (el dibujo enseña cuál se enciende, con las letras de Xbox o Nintendo o las formas de PlayStation, según el mando). Con ratón también se cierran pulsando su X. Si pulsas el que no es, tiemblan todos. Los que sigan abiertos a los 9 segundos estallan y hacen un poco de daño. Mientras tanto, él sigue tirando monedas despacio.
  - **Delirio** (a media vida): «¡¡SUPER-MEGA-OFERTAAA!!». Más rápido, espirales de monedas, dos rayos a la vez, el doble de pop-ups, más teles a su alrededor y la imagen entera se descuadra a ratos (interferencias de color).
- Tiene tiempo límite, como los otros jefes: si aguantas, también despiertas. Derrotarlo da el logro **Fin de la emisión**. Su estatua aparece en el museo del plano astral.
- Música propia: jazz lento de madrugada para la cinemática y un jingle de anuncio retorcido para la pelea.

### Jefes con tiempo límite

Los jefes tienen cuenta atrás: 2:30 los muebles del Acto 1, 2:00 El Chef y 2:30 el Ovni. Si aguantas hasta el final, el jefe se retira y pasas igualmente. Si lo derrotas antes, te llevas **un nivel de regalo**.

- **La habitación despierta:** los muebles van uno detrás de otro y se mueven todo el rato. El baúl huye a ratos y luego se para, cansado y sudando: es el momento de pegarle.
- Todos los jefes son un 25 % más duros (atacan más a menudo y pegan más) en las dos dificultades.

### Eventos

Desde el sueño 2, más de la mitad de los sueños (55 %) traen un evento al azar, nunca el mismo que en el sueño anterior:

- **Apagón:** solo ves alrededor de Kroker y, si la chimenea está encendida, alrededor del fuego.
- **Suelo inclinado:** todo resbala hacia un lado y luego hacia otro.
- **Lluvia de estrellas:** caen estrellas del cielo sin parar. Antes de caer se marca en el suelo dónde van a dar; hacen daño a los enemigos de alrededor y a Kroker si no se aparta (algunas caen cerca de él).
- **Suelo helado:** una capa de escarcha; Kroker resbala y le cuesta arrancar, frenar y girar.
- **Fiebre de estrellas:** los enemigos salen más a menudo y van más rápido, pero cada uno suelta un trozo de estrella más.
- **Sonámbulos:** los enemigos van medio dormidos, muy lentos y con zetas en la cabeza, pero salen muchos más.
- **Bostezos:** el sueño bosteza y cada pocos segundos se abre un agujero pasajero junto a un enemigo, por el lado contrario a Kroker (como mucho 2 a la vez). Se abre como una boca, dura 5 s y se cierra solo. Al abrirse aspira un poco (1 s): acerca a los enemigos de alrededor, sin dañarlos, y se ven motas de polvo entrando; mientras está bien abierto, todo lo que empujes dentro cae.
- **El monstruo de debajo de la cama** (desde el sueño 3, solo si hay agujeros): algo vive dentro de un agujero. Se le ven los ojos y los dedos en el borde, y cada pocos segundos avisa con un aro y saca el brazo: si agarra a un enemigo se lo come, y si agarra a Kroker le da un tirón y un arañazo. Si le das de comer tirando tú 3 enemigos a su agujero, se harta: eructa trozos de estrella y se duerme el resto del sueño. Cambia de agujero cada 2 zarpazos.

**Estampida de ovejas** (desde el Acto 2, aparte del evento; en un 35 % de los sueños sin jefe): las ovejas que Kroker contaba para dormirse cruzan la pantalla en manada por donde está él. Primero retumba y se levanta polvo con flechas en el lado por el que llegan; luego pasan a toda prisa. No hacen daño: solo empujan, a Kroker y a los enemigos, que, si hay un agujero cerca, se caen. Ellas saltan los agujeros.

![Estampida de ovejas en el salón, con Tic-Tac al lado de Kroker en pijama de yoyó](docs/screenshots/estampida.jpg)

**Timbre del colegio** (Acto 3, aparte del evento): suena en todos los sueños del pasillo, la primera vez a los 6-12 s y luego otra vez cada 14-22 s después de cada recreo. Mientras dura el recreo sale un montón de enemigos de las puertas: aparecen enseguida y salen corriendo hacia el pasillo en abanico durante un segundo, de lado y alejándose de Kroker, así que no se amontonan en la puerta ni se le echan encima.

Además, muy de vez en cuando aparece un **Foox dorado**: no hace daño y huye. Si lo pillas antes de que se esfume, te llueven estrellas.

![Apagón con la chimenea encendida](docs/screenshots/apagon.jpg)

### Élites

Son enemigos demoníacos, con cuernos, un contorno que late, ascuas que suben y el triple de vida. El color del contorno dice qué hacen:

- **Naranja:** al morir se parten en dos Foox.
- **Azul:** dejan charcos que te frenan.
- **Morado:** van mucho más rápido.

---

## Cómo mejora Kroker

### Plano astral

Entre un sueño y otro aparecen dos de estos personajes (tres desde el nivel 3 de Kroker). Cada uno da un tipo de mejora que cambia según tu arma y que sube hasta el nivel 3. Al elegir, te quedas a solas con él y te habla. Las palabras que hay que explicar (sangrado, suerte, parry...) salen resaltadas: pasa el ratón por encima y sale una tarjeta que las explica. Con teclado, la tarjeta sale al pararte un momento en una carta; con mando, **mantén L2/LT** y se abre la primera palabra de lo que tienes seleccionado, **L1/LB y R1/RB** pasan de una a otra, y al soltar L2 se cierra. Al entrar en una pantalla no se abre ninguna sola.

| Personaje | Quién es | Tipo de mejora |
|---|---|---|
| **Svinho** | Futbolista brasileño | Rebotes: golpes que encadenan enemigos y una almohada que se lanza |
| **Stolk** | El matón del colegio | Mucho más poder a cambio de vida máxima (5 por nivel). Con cualquier arma, además: **Abusón** (+15/25/40 % de daño a los enemigos indefensos: aturdidos, congelados, glitcheados, frenados, flotando, bailando, pegados o volando por un golpe fuerte), **Revancha** (el que le hace daño a Kroker queda fichado 8 s con una vena de enfado encima; las armas de Stolk van a por él primero con +30/50/75 % de daño y lo empujan un 60 % más) y, desde el nivel 2, el golpe fuerte llega un golpe antes |
| **Silly** | Una hacker | Glitches: congelar, ralentizar o dejar vulnerables a los enemigos |
| **Doc** | Un doctor | Más vida máxima a cambio de empeorar otra estadística. Con cualquier arma, además: **Tiritas** (lo que Kroker se cura con la vida llena se guarda en tiritas que se ven pegadas en él y paran 1 de daño cada una, hasta 2/3/5 sumando las dos armas) y **Segunda opinión** (una vez por sueño, si un golpe le deja por debajo del 30 % de vida, Doc le cura 4/6/9) |
| **Mr. Ad** | Un humanoide cubierto de anuncios de chocolatinas y comida basura | Más Realidad Fragmentada y una estadística que sube cuanta más tengas ahorrada. Se desbloquea al llegar por primera vez al Acto 2 (con un logro) y desde entonces puede salir desde el principio |
| **El Pinche** | El aprendiz de El Chef, con gorro de papel, cuchillo y soplete | Sangrado (daño residual fuerte) o quemadura (daño residual flojo, pero el enemigo hace menos daño y recibe más), según el arma. Se desbloquea al llegar por primera vez al Acto 3 |
| **Magnus** | Un magnate de los negocios detrás de su escritorio | **Inversiones**: le pagas Realidad Fragmentada y te sube varias estadísticas al momento, con un objetivo para el siguiente sueño (derrotar enemigos, tirarlos por agujeros, derrotar élites o no recibir muchos golpes). Si lo cumples, te las quedas y te devuelve más dinero; si no, te las quita y se queda el dinero. Se desbloquea al superar el Acto 3 |
| **SuperK** | El superhéroe de los cómics de Kroker (traje morado, capa naranja, antifaz y una K dorada) | **Te ayuda en persona**: según el arma, baja volando y le da un puñetazo enorme al enemigo más fuerte (bate, botas), aparece y para un golpe que te iban a dar (almohada, oso), cruza la pantalla despacio arrasando una fila con unos láseres gordos que retumban, echa hacia atrás a los enemigos y deja un surco de suelo quemado con brasas durante 7 s, donde quien pisa coge quemadura (libro, pistola, portátil) o agarra a un enemigo y lo tira por el agujero más cercano, o lo estampa contra los demás (aspiradora, pelota). Se desbloquea al derrotar a la habitación despierta en pesadilla tumbando los tres muebles (aguantar hasta el final no vale) |
| **Lil Key** | Cantante de dembow de barrio, con chándal, cadenas, gorra del revés y gafas de sol | **Música**: con las armas cuerpo a cuerpo aparece a tu lado y los enemigos de alrededor se ponen a bailar sin hacer daño; con las de distancia se pone a cantar lejos de ti, los enemigos van hacia él y les hace daño poco a poco. Se desbloquea al encontrar sus gafas de sol en una taquilla abierta del colegio (sale de vez en cuando en el Acto 3): Kroker las lleva el resto de la partida y, desde entonces, se las vuelve a poner cada vez que Lil Key sale en un sueño |
| **D. Lyps** | Director de cine de pelo blanco hacia arriba, camisa abotonada hasta el cuello, café negro y megáfono; habla despacio y en clave | **Cine**: con el bate, las botas y la aspiradora, cada cierto tiempo aparece con su megáfono, grita «¡Acción!» y varios enemigos cercanos se ponen a actuar de tu parte un rato (pegan a los demás; las armas no les apuntan; los jefes, nidos, furgonetas y antidisturbios no aceptan papeles); con el escudo, el oso y la pelota te da una **toma 2** (una vez por partida, al caer vuelves con parte de la vida e invulnerable un momento); con el libro, el dedo y el portátil recorta el montaje y los sueños duran menos (los jefes no). Se desbloquea al llegar al sueño 20 |
| **Luna** | Astronauta con traje espacial retro acolchado (crema con hombreras y rodilleras lavanda, articulaciones de acordeón, botas lunares de suela coral), caja de mandos en el pecho, mochila de soporte vital con dos botellas de refresco por propulsores y casco de pecera con antena de estrella; dentro, el pelo azul noche le flota en dos moños. Flota, saluda y lleva un cable de seguridad en espiral; habla por una radio que solo pita y acaba cada frase con «cambio» | **Gravedad**: con el bate, el escudo, el oso, las botas, el collar de druida y la aspiradora, **Órbita**: cada golpe tiene una probabilidad de dejar al enemigo flotando un par de segundos (no ataca, sale volando el doble de lejos y, al bajar, cae donde esté, también en un agujero: «¡Aterrizaje!»); con el libro, el dedo, la pelota, el portátil y el yoyó, **Pozo gravitatorio**: cada pocos segundos abre un mini agujero negro junto al grupo de enemigos más grande que los atrae; si hay un agujero libre cerca, se abre encima y se traga a los que llegan al centro con menos de la mitad de vida. Con cualquiera, Kroker nota la gravedad baja: un poco más rápido, pero patina más. Se desbloquea tirando 150 enemigos por los agujeros, sumando partidas |

**Stolk y Doc, rivales:** se compensan demasiado bien (Doc devuelve la vida máxima que quita Stolk), así que si ya llevas mejoras de uno y todavía ninguna del otro, el otro sale bastante menos en el plano astral (peso ×0,3: de un 20 % de ofertas a un 6 %). Si ya llevas a los dos, salen normal.

![Magnus en el plano astral](docs/screenshots/magnus.jpg)

![Plano astral](docs/screenshots/plano-astral.jpg)

### Visitas entre personajes

Cuando un personaje llega a **amistad 3**, a veces deja su isla y va a ver a otro: al entrar en el plano astral suele haber una visita (con muchos amigos, a veces dos). El visitante se planta al lado del anfitrión, con bocadillos que se turnan encima de los dos, y su isla se queda vacía. Si te acercas, con la F (o A) **escuchas la charla**: cuatro frases que se van turnando, con la cara de quien habla en el recuadro. Hay nueve: Svinho visita a Stolk, Stolk a SuperK, Doc al Pinche, el Pinche a Charo, Charo a Doc, Magnus a Silly, SuperK a Lil Key, Lil Key a Svinho y D. Lyps a Mr. Ad.

### Mejoras dúo

Hay once mejoras dúo, una por arma; cada personaje sale en dos o tres parejas distintas, y cada dúo va con un arma concreta. Solo cuenta el **arma principal** (la segunda, la que se consigue al final del Acto 2, no). Una mejora dúo se desbloquea para siempre al tener **amistad 3 con los dos** personajes, y sale en el plano astral (casi seguro, ocupando un hueco) cuando, en esa partida, las mejoras de los dos con esa arma están **al máximo** (nivel 3). Magnus no da mejoras de arma: para él cuenta haber ganado 2 tratos en la partida. En el menú de personajes se ve con quién hace dúo cada uno.

| Dúo | Arma | Mejora |
|---|---|---|
| Svinho y Silly | Botas | **Regate binario**: lo que lanzas con patadas y dash rebota en 1 enemigo más; todo lo que toca el rebote se congela 1 s y recibe +50 % de daño un rato |
| Stolk y Doc | Bate | **Receta de matón**: las mejoras de Stolk no cuestan vida máxima, la de Doc no baja el daño y cada enemigo que tumbas con el bate te cura 1 |
| SuperK y Lil Key | Escudo | **Concierto benéfico**: SuperK para golpes con +10 % de probabilidad y, cada vez que para uno, Lil Key pone a bailar a los de alrededor 4 s |
| Mr. Ad y D. Lyps | Portátil | **Pausa publicitaria**: cada 20 s, D. Lyps rueda un anuncio de Mr. Ad en una tele gigante; los enemigos a la vista se paran a mirarlo 3 s y reciben +50 % de daño, y ganas 1 de Realidad Fragmentada por cada 4 que miran (hasta 5) |
| Mr. Ad y El Pinche | Collar de druida | **Cadena alimentaria**: el buitre remata a los que sangran con un 15 % más de vida, y cada remate tiene un 35 % de soltar 1 de Realidad Fragmentada |
| El Pinche y Magnus | Libro | **Franquicia**: los enemigos que mueren quemados tienen un 30 % de soltar 1 de Realidad Fragmentada y pasan el fuego a los 2 de al lado |
| Svinho y SuperK | Pelota | **Chilena de héroe**: cada 6 toques de la pelota, SuperK baja volando y remata de chilena al enemigo más fuerte (40 de daño) |
| Svinho y Lil Key | Yoyó | **Freestyle**: cada tirón del yoyó arrastra también a los 2 enemigos de al lado, que se quedan bailando 2 s |
| Svinho y Luna | Bate | **Gol en órbita**: si golpeas a un enemigo que flota, sale disparado como un balón y rebota en 3 enemigos más con el 60 % del daño |
| Silly y D. Lyps | Aspiradora | **Doble digital**: lo que aspiras 1,5 s seguidos sale escaneado como un doble que actúa para ti 6 s (hasta 3 a la vez; los jefes no) |
| Stolk y Magnus | Dedo | **Cobro con intereses**: críticos mucho más frecuentes y con +50 % de daño; cada crítico tiene un 15 % de cobrar 1 de Realidad Fragmentada |
| Doc y Lil Key | Oso de peluche | **Musicoterapia**: cuando Lil Key pone a bailar, cada enemigo que baila te cura 0,3 por segundo (hasta 1,5) y se le pega pelusa |

### Mejoras legendarias

Si un personaje **no tiene mejora dúo con tu arma** (o es la segunda arma, que nunca tiene dúo), con **amistad 5** puede ofrecerte un **nivel 4 legendario** de su mejora cuando ya la tienes al 3. Los números siguen la subida de los niveles anteriores, una vez y media más grande: lo que se cuenta (rebotes, enemigos...) sube al menos 1, las recargas bajan como mucho un 30 % y las pegas de Doc no empeoran.

### Combos

Hay mejoras que se ayudan entre sí, y el juego te lo enseña: en la tarjeta del plano astral aparece «Completa un combo» si al cogerla se forma uno, al completarlo sale un aviso, y en la pausa y en el diario se listan los que tienes. No dan nada extra; es que juntas funcionan mejor. Son: Equilibrio clínico (Doc + Stolk), Capital riesgo (Mr. Ad + Magnus), Público en fila (canto de Lil Key + rebotes de Svinho a distancia), Todos en fila (canto de Lil Key + láser de SuperK), Bola de pelusa (Silly + Svinho en el oso), Succión crítica (Silly + Stolk en la aspiradora), Matón con doble (Stolk + Toma 2 de D. Lyps), Dedos de la suerte (dedo + 20 de suerte), Muro de almohada (escudo + 12 de parry), Directo al hoyo (lanzamiento de SuperK + Svinho) y Barbacoa del barrio (fogón del Pinche + canto de Lil Key).

**Estallido de píxeles** (Silly + Svinho, con cualquier arma) sí tiene efecto propio y se puede sacar en la primera partida: los enemigos glitcheados por Silly (o pegados por la pelusa del oso, o con el eco del libro) estallan al morir y los píxeles rebotan contra los de alrededor, haciéndoles 6 de daño y glitcheándolos también, en cadena (como mucho unos pocos estallidos por segundo). Además, **mientras la partida no tenga ningún combo**, si un personaje del plano astral completaría uno, sale seguro entre los que te ofrecen, para que se descubran pronto.

### Amistad

La amistad con cada personaje se guarda entre partidas y llega hasta el nivel 5.
- **Primera vez:** la primera vez que coges un don de alguien, se presenta con una frase única y todavía no admite propina.
- **Propina:** desde la segunda vez, en la charla puedes darle propina con Realidad Fragmentada (10 ◆ para el nivel 1, 13 para el 2, 16, 19 y 22). Solo una por personaje y partida. Al dársela te da las gracias; lo nuevo que tenga que contarte lo dirá la próxima vez que lo veas.
- **Mejores dones:** cada nivel de amistad mejora sus dones un 6 % (hasta un 30 %); en los de Doc, lo que empeora pesa menos y las recargas bajan.
- **Conversaciones:** cada personaje te cuenta algo distinto en cada nivel de amistad.
- **Charo:** en el kiosco también se le puede dar propina, una por partida. Su amistad no baja precios: da cambios gratis del mostrador (1 desde amistad 1 y 2 desde amistad 4), ofertas a mitad de precio (desde amistad 2) y más huecos (4 con amistad 3 y 5 con amistad 5). También cambia lo que te dice al saludarte.
- **Magnus:** con más amistad, sus tratos devuelven más dinero.
- **Pijamas nuevos:** la amistad 4 con Svinho desbloquea la pelota; con Silly, el portátil, y con Doc, las botas steampunk.
- **Dónde verla:** la amistad sale con corazones en el menú Personajes, en las cartas del plano astral y en el kiosco.

### Niveles

Los enemigos sueltan **trozos de estrella**; cuanto más duro es el enemigo, más sueltan. Al subir de nivel sale un aviso («¡Nivel 3!») y el nivel del HUD marca cuántas mejoras tienes pendientes (+1, +2...). Al acabar el sueño eliges, por cada nivel, 1 de 3 mejoras de estadística, cada una con su rareza: común, poco común, rara, épica o legendaria. Con mando, izquierda y derecha pasan de carta en carta y desde *Cambiar* se vuelve a la del centro.

**Animación de movimiento:** Kroker se inclina hacia delante al andar, levanta la pierna que adelanta, se aplasta un poco al apoyar cada pie, la cabeza rebota con un pelín de retraso y levanta polvillo a cada pisada (más con el oso; nada si levita). Todos los enemigos que andan se inclinan hacia donde van (y hacia atrás si los empujan), rebotan a cada paso y se estrechan un instante al darse la vuelta.

Las estadísticas son ataque, defensa, velocidad, velocidad de ataque, alcance, recuperación de salud, robo de salud, suerte y parry. La aspiradora no tiene cadencia: hace daño a mordiscos (12 por segundo al más cercano; a los demás del cono, un 30 % menos cada uno, como poco una cuarta parte), uno cada 0,5 s, y la velocidad de ataque los acerca solo la mitad de lo que sube (+20 % = un 10 % más seguidos; como mucho, uno cada 0,25 s).

- **Defensa, recuperación y robo de salud rinden menos cuanto más tienes**, para que juntarlas no te haga inmortal:
  - La defensa resta daño a cada golpe, pero nunca más de la mitad; por encima de 6, cada punto vale la mitad.
  - La recuperación por encima de 1,5 rinde el 40 %, y el robo de salud por encima del 8 %, la mitad (y cura como mucho una vez por segundo).
  - Entre recuperación y robo de salud no se cura más de 0,5 de vida por segundo, con un pequeño colchón de 3. Los objetos, el batido y las curas de los personajes no cuentan para ese tope.
- La **suerte** hace más probables las rarezas altas, los consumibles y que vuelvan los personajes que ya te dieron un don. Puedes cambiar las tres opciones a cambio de 2 de suerte.
- El **parry** es una probabilidad de esquivar un golpe: Kroker chasquea los dedos y el que le iba a pegar, y hasta 3 enemigos de alrededor, caen fulminados (a los jefes solo les hace daño). Nunca pasa del 20 % (30 % con el Guardián). Se nota: el juego se congela un instante, suena un chasquido con brillo y un golpe grave, la pantalla da un fogonazo suave y tiembla, de Kroker sale una estrella de rayos con una onda que se abre y un rayo dorado va hasta cada enemigo que cae.

### Consumibles

A veces un enemigo suelta un objeto, y la suerte hace que pase más a menudo:

- **Vaso de leche:** cura.
- **Almohada:** para el siguiente golpe.
- **Despertador:** congela a todos los enemigos.

### Agujeros y golpe fuerte

Tirar enemigos por los agujeros los elimina aunque tengan vida (a los jefes no). Todas las armas pueden hacerlo:

- **Golpe fuerte:** cada pocos golpes, uno lanza al enemigo lejos y deja que caiga aunque llegue despacio; la masa cuenta menos, así que también vale con los matones. Unos puntitos bajo los pies de Kroker cuentan cuánto falta (dorados: el siguiente es fuerte). Bate, peluche, mando, botas y collar de druida: cada 3 golpes; pistola de dedos, portátil y libro: cada 5. La almohada empuja ya de por sí y la aspiradora tira a los que tiene por debajo del 35 % de vida. El yoyó no tiene golpe fuerte: su tirón (cada 3 lanzamientos) hace lo mismo hacia el otro lado, arrastrando al enemigo más allá de Kroker.
- **Tutorial integrado:** la primera vez que hay un agujero (Sueño 2), y si nunca has tirado a nadie, salen unos Foox entre Kroker y el agujero, y el agujero brilla con un anillo, una flecha y el cartel *¡Empújalos al agujero!* hasta la primera caída (o 25 s). Sin pausas ni ventanas.
- **Caídas en cadena:** si tiras a otro por un agujero antes de 3 s, la cadena sube y suelta tantos trozos de estrella extra como la cadena (hasta 5). Solo da experiencia, no daño.
- **Caen al sueño de abajo:** lo que tiras por un agujero no desaparece, porque es un sueño dentro de otro. Al rato cae del cielo sobre el grupo de enemigos más apretado (una sombra que crece avisa dónde) y los aplasta con un 35 % de su vida (entre 5 y 30 de daño) y un buen empujón. Los jefes no caen.

### La vida y los estados

La vida no se rellena entre sueños: solo recuperas un 5 % de la vida máxima. Debajo de la vida, un indicador muestra los estados alterados que tienes en cada momento (sangrado, paralizado, mal olor, hackeado...). La hitbox de Kroker es solo el cuerpo: la cabeza no cuenta. Con menos de un 30 % de vida se oye su corazón (más deprisa cuanto menos queda) y los bordes de la pantalla laten en rojo a la vez.

---

## Más

- **Menú principal:** se ve la versión del juego y hay un botón **Borrar partida** (hay que pulsarlo tres veces) que borra todo el progreso y la partida a medias; los ajustes se quedan. El icono del juego es la cara de Mr. Ad.
- **Créditos:** desde el menú principal, y solos la primera vez que despiertas del sueño 20. Suben despacio sobre el cielo del sueño, con su propia música (la nana del menú hecha caja de música, y en la segunda mitad una kalimba que tararea la contramelodía), con Kroker, el reparto (solo los personajes que ya conoces, con su medallón) y las pesadillas que has visto. Mantener cualquier tecla los acelera; Esc los cierra.
- **Golpes que se notan:** al tirar a alguien por un agujero, el juego se para un instante, la pantalla tiembla (más cuanto más pesa) y suena un glissando de kalimba que cae, con un «plof» lejano. Los enemigos grandes y los élite también paran un instante al morir. Como mucho una micro-pausa cada 0,4 s.
- **Transiciones:** al cambiar de escena (menú, plano astral, sueños) la pantalla se tapa con el color con el que llega quien cambia (la luz cálida del menú, el fogonazo blanco del final del sueño o el azul noche de los fundidos), la escena nueva se carga en segundo plano (empieza a cargarse ya al pulsar, mientras dura la animación) y se destapa con un fundido cuando ya se ha dibujado. Nunca se ve la pantalla gris de fondo; si la carga se alarga, giran unas estrellitas en el centro. Al pulsar Jugar o Seguir soñando, la luz nace donde cae Kroker y se abre hasta llenar la pantalla.
- **Efectos visuales:** los números de daño saltan y caen en arco con contorno (los golpes gordos salen grandes y dorados). Los efectos se dibujan en una capa a media resolución (`FXLayer`), con el mismo tamaño de píxel que los sprites, para que todo parezca del mismo pixel art; los números van aparte para que se lean. Los ataques tienen forma propia: los **tajos** (bate, almohada, botas, peluche, zarpa del oso) son medias lunas que barren de un lado a otro, alternando el lado como en un combo, con contorno de tinta y filo blanco; el oso deja además sus tres garras; los **rayos** del libro llevan ramitas y estallan donde caen; los **enlaces** entre enemigos (rebotes, yoyó) son haces que se afinan con un nudo de luz en cada punta; y la pistola de dedos dispara un «piu» con cabeza brillante, cola y fogonazo. Cada golpe suelta chispas del color del arma; cada muerte, un confeti de estrellitas de cuatro puntas del color del enemigo con un destello y una onda. Al caer por un agujero se abre un remolino morado. Al subir de nivel se levanta una columna de luz dorada, y al recoger trozos de estrella saltan brillitos (y dejan estela al volar hacia Kroker). Al recibir daño, matar élites, encadenar caídas, subir de nivel o acabar el sueño, la pantalla late con un fogonazo de color desde los bordes y una pizca de aberración cromática, y en los golpes fuertes hay un golpecito de zoom. Al acabar el sueño, una onda sale de Kroker y todos los enemigos estallan en confeti. Al ganar a un jefe estallan fuegos artificiales de confeti por la pantalla. Si Kroker corre mucho o hace el acelerón de las botas, deja líneas de velocidad. Todos los textos de la partida llevan contorno de tinta para leerse sobre cualquier escenario (las cifras, con la fuente gorda del reloj). Todo se suaviza con *Reducir destellos* y *Temblor de pantalla*.
- **Racha:** cada muerte (también las caídas) sin dejar pasar más de 2,2 s sube la racha del HUD (×N, con una barrita que se vacía y un color por tramo: hueso, oro, coral, rosa y arcoíris a partir de 100). A los 10, 25, 50, 100 y 200 sale un rótulo (*¡En racha!*, *¡Pesadilla para ellos!*, *¡Imparable!*, *¡Sueño lúcido!*, *¡¿Esto es un sueño?!*) con un estallido de confeti y unas campanas. Es solo visual: no cambia el equilibrio. Se guarda la mejor racha.
- **Sonidos de jugo:** suaves, cortos y afinados para que animen sin cansar. Cada muerte es una burbuja que estalla, un pelín más aguda cuanto más larga es la racha (hasta una quinta). El golpe fuerte suena a cojín enorme; el agujero se traga a la gente con un remolino de aire; subir de nivel es un arpa que sube; los hitos de racha, tres campanas; acabar una racha larga, dos notas bajitas; y el final del sueño, un barrido con un acorde de campanas. Ningún sonido se repite más de una vez cada 0,06 s (la burbuja, cada 0,1 s), y los efectos pasan por un compresor suave, con un limitador en el máster, para que una ristra de muertes o caídas no se amontone en un golpe estridente.
- **Sonidos propios:** el Gólem se deshace como papel, la Marioneta suelta maderitas, el Tirachinas pierde la goma, el Cyberpunk se apaga chisporroteando, la torreta del Chapuzas dispara vapor y su llave suena contra la madera. Los mosquitos zumban al pasar junto a Kroker, los Foox dan gañidos fantasma, los matones y el Gólem pisan fuerte, Tic-Tac hace tic-tac cada vez más deprisa y antes de una estampida suena una nana de caja de música contando ovejas. Kroker pisa suave (más grave con el oso, nada con el buitre) y, si se queda quieto un rato en mitad de un sueño, bosteza.
- **Sin caos sonoro:** cada sonido que se repite mucho (golpes, pasos, ráfagas, tic-tacs) tiene su separación mínima; si ya suenan muchos a la vez, los flojos se callan y el resto baja un poco; y lo que hacen los enemigos suena según lo lejos que estén de la cámara (fuera de pantalla, apenas o nada), algo que se nota sobre todo en la ciudad abierta.
- **Animaciones de los enemigos:** brotan del suelo al aparecer (salen aplastados y se estiran con un remolino de bruma), se aplastan, rebotan y **destellan en blanco** al recibir un golpe (un parpadeo en los golpes flojos, blanco del todo en los fuertes y en el que los mata; también Kroker), se deshacen hacia arriba al morir y, si salen lanzados por un golpe fuerte, dejan estelas de viento que dicen hacia dónde vuelan. Cada uno anda a su manera: la mayoría a pasos, con un saltito, estirándose en el aire, aplastándose al pisar y balanceándose de un pie al otro; los grandes (matones, Gólem, antidisturbios) pisan fuerte, despegando poco y aplastando más; y los que flotan (Foox, mosquitos, exámenes, la furgo) van con un vaivén suave. El destello es la silueta blanca del sprite dibujada encima (`Sprites.white_tex`, generada la primera vez que hace falta), sin shaders, para que funcione igual en todos los equipos.
- **Ritmo:** las frases que ya has leído (plano astral, Charo, el hub) salen casi de golpe. El diario cuenta cuánto tiempo has pasado peleando y cuánto entre pelea y pelea.
- **Música:** los cambios de canción son fundidos de potencia constante, sin bache, y la música de cada acto sigue por donde iba al volver del plano astral (las de jefe empiezan siempre por el principio). En pausa y al subir de nivel suena apagada, como bajo el agua. Y cuanto más hondo en el acto, más se deforma: el segundo sueño de cada acto lleva un coro leve, el tercero un phaser lento y el cuarto se tambalea del todo (el jefe y el plano astral suenan limpios).
- **Fiebre (pactos opcionales):** se desbloquea al superar el Acto 1, en la ventana de la fuente. Son 8 pactos que ponen el sueño más difícil y suben la temperatura de Kroker (36,6 °C + 0,4 por grado): *Multitud* (+30 % de enemigos, +2°), *Prisas* (enemigos un 18 % más rápidos, +1°), *Mala leche* (pegan un 30 % más, +2°), *Cristal* (-25 % de vida máxima, +1°), *Sequía* (la regeneración y el robo de salud curan la mitad, +2°), *Titanes* (jefes con +35 % de vida, +2°), *Kiosco cerrado* (+1°) y *Una sola mano* (sin segunda arma, +2°). Cada grado da un 8 % más de trozos de estrella y un 5 % de probabilidad de Realidad extra. Se recuerdan entre partidas y se guarda la fiebre más alta con la que superas un acto con cada pijama. Logros: superar un acto con 5° o más, y el Acto 4 con 8° o más.
- **Sueño del día:** también en la fuente. Cada día, la fecha decide el pijama, 2 o 3 pactos y la semilla de cada sueño (los mismos eventos y oleadas al repetirlo). Se guarda el mejor sueño alcanzado ese día; llegar al Sueño 10 da un logro.
- **Pantalla de resultados:** al acabar, junto al diario, el daño de cada arma en barras y los récords (sueño más hondo, enemigos, nivel y mejor caída en cadena), marcados con *¡Nuevo!* si los has batido; en el sueño del día y con fiebre, también lo dice.
- **Comentarios de la última partida:** la primera vez que hablas con cada personaje del plano astral después de una partida, te comenta qué tal fue: si la terminaste, si tiraste a muchos por los agujeros, si despertaste muy pronto o muy hondo, o quién te tumbó. Cada uno con su voz.
- **Dificultad Pesadilla:** se desbloquea al superar el Acto 1. Los enemigos tienen más vida y más daño, y salen más élites. En el jefe, los tres muebles atacan a la vez, aunque más despacio.
- **Plano astral (lobby):** es adonde lleva **Jugar** y adonde vuelves al acabar cada partida, al estilo de Hades. Es un archipiélago de islas flotantes de piedra astral unidas por puentes de piedras que flotan. En el centro está el cruce de los sueños, con una fuente de estrellas. Al principio está casi vacío: la isla de cada personaje aparece cuando Kroker lo conoce en el plano astral (desbloquearlo no basta). A su alrededor aparece una isla por cada personaje que Kroker ya conoce, con un trozo de su mundo encima (césped, gimnasio, cocina, despacho...) y él haciendo lo suyo: Svinho, de espaldas, chuta a portería en su medio campo (la red se hincha cuando entra el balón), Stolk levanta la barra por encima de la cabeza en el gimnasio, Silly rueda en su silla de un monitor a otro con los cascos puestos, Doc pasa la lupa por un pie gigante en su clínica podológica, Mr. Ad salta hiperactivo de una tele a otra del escaparate con la cara en primer plano, el Pinche (con el soplete tirado en el suelo, todavía encendido) corre de un fuego a otro de su cocina echándoles espuma con el extintor, Charo teje en su sillón, Magnus trabaja en su despacho, SuperK despega de su helipuerto en una azotea y da una vuelta a la isla, Lil Key da un concierto en su escenario con altavoces y focos, y D. Lyps espera en su plató, entre telones rojos sobre un suelo en zigzag, con la cámara, los focos y la claqueta, levantando el megáfono de vez en cuando, y Luna flota en su base lunar: regolito con cráteres, rayos de polvo y huellas de botas; un cohete de cartón con morro de gorro de cumpleaños sobre su plataforma, que cada pocos segundos hace la cuenta atrás, echa humo y casi despega; una cúpula de balón de playa con papel de plata y panel solar de caja de bombones; bandera, telescopio, antena-colador, un rover de juguete dando vueltas al cráter, piedrecitas flotando y la Tierra con la casa de Kroker encima. Allí hay poca gravedad: Kroker anda dando saltos lentos y levanta polvo. Y hay **práctica de agujeros**: un marciano hinchable de tres ojos que Kroker empuja al chocar con él; sale flotando a saltitos lentos, rebota en el borde y en las cosas y, si cae en un cráter, se hunde girando y Luna lo cuenta por radio («¡Impacto confirmado! Van 3, cambio»); a los dos segundos sale disparado de vuelta a su sitio. Varias islas tienen además decorado vivo (scripts/ui/hub/hub_decor.gd): en la consulta de Doc, un biombo, un monitor que pita con el pulso, una báscula, una maqueta de pie que gira, huellas pintadas hasta la camilla y la sala de espera con su turnomático; en el gimnasio de Stolk, esterillas, mancuernero, pesas rusas, fuente de agua y una pizarra que suma una rayita con cada levantada; en la azotea de SuperK, charcos, un tendedero con capas ondeando, tumbona, jardineras, una mancuerna de «1T» y palomas que revolotean cuando él despega; en el escaparate de Mr. Ad, alfombra roja, pegatinas de oferta, folletos que se arrastran, un muñeco hinchable bailando, globos, un carrito y una pirámide de cajas; en la guarida de Silly, cables con pulsos de datos, un puf con patito de goma, cajas de pizza y latas, un corcho con hilo rojo, un holograma de cubo que gira y un robot aspirador; en el escenario de Lil Key, una pista de luces al ritmo, mesa de DJ, máquina de humo y fans de cartón con barritas de luz; y en el rincón de Charo, mesita con tetera humeante, un canario que canta, un aparador con fotos y radio, y un ovillo que se escapa rodando de la cesta. Las islas vecinas también están unidas entre sí por pasillos, así que no hace falta volver siempre al centro. Al acercarte puedes hablar con ellos con la **F** (o A en el mando): lore y lo que te cuentan según la amistad. El recuadro de diálogo va al estilo de Celeste: marco con adornos en las esquinas del color del que habla, el texto sale letra a letra con un clic suave (la F lo completa y luego cierra) y a la derecha aparece su cara de cerca en un marco cuadrado, sobre rayos de su color, moviendo la cabeza mientras habla. También tiene:
  - **la fuente de estrellas**, en el centro: con la **F** se abre la ventana de empezar a soñar (con la dificultad y el Modo Dios);
  - **el armario**, una pequeña tienda de pijamas: un armario abierto con un resplandor suave, una alfombra de pasillo hasta él y los maniquíes a los lados en dos filas al tresbolillo que caben dentro de la isla, cada uno con su foco y sus zapatillas a juego. Los que aún no tienes salen como una silueta oscura con una etiqueta «?», y el que llevas puesto deja la percha vacía con chispitas. A los costados hay un biombo con el pijama que llevas colgado por encima, un espejo de cuerpo entero que te refleja con tu pijama al acercarte, un cesto de ropa y un perchero con un gorro de dormir. Al acercarte a un maniquí sale la carta del pijama y con la **F** te lo pones;
  - **el tatami**, detrás del armario, con un **muñeco de pruebas** para probar el arma, como el esqueleto de Hades: con la **F** entras a entrenar. No se rompe nunca, no hace daño, se tambalea con los golpes y enseña el daño por segundo. Los empujones lo arrastran por el tatami y, si lo sacas por el borde, cae al vacío; al segundo vuelve a su sitio. Con **Esc** → *Volver al plano astral* sales;
  - **el museo**, que sustituye al bestiario: una galería de mármol en rombos con un pasillo de alfombra granate y cordones de terciopelo desde la entrada; las pesadillas a los dos lados del pasillo y los jefes en pedestales grandes sobre la tarima del fondo, entre dos columnas. Una estatua por cada enemigo que has visto, con su ficha al mirarla; los que aún no has visto están tapados con una sábana y una etiqueta con «?». Bajo el cartel de la entrada, «Museo de las pesadillas», hay un caballete con el cartel de la exposición; a los lados, bancos de terciopelo, y junto a las columnas, macetas con plantas de sueño. Sobre cada jefe cae un haz de luz suave.
- **Desbloquear todo:** botón del menú principal (hay que pulsarlo dos veces) que desbloquea logros, pijamas, personajes, bestiario y la dificultad pesadilla.
- **Museo:** las estatuas son de piedra tallada de verdad: cada una se pinta una vez, quieta y a triple tamaño, en su propia textura, y al reducirla se esculpe: el relieve sale de la forma (luz arriba a la izquierda, sombra en los huecos y abajo), el color del enemigo solo deja el detalle (ojos, bocas, pliegues), todo pasa a cinco tonos de piedra gris lila con contorno oscuro, y sin auras ni sombras. Los jefes tienen un hueco más grande y Evil Ad se apoya en su pedestal. El élite y el Foox dorado no tienen estatua (son variantes); la Marioneta sale sin hilos, la furgoneta posada y sin luces, y el Gólem sin sus tiras de papel y cada ficha está escrita con la voz de Kroker.
- **Logros:** hay 43 (entre ellos, romper 15 torretas del Chapuzas, tirar a 10 enemigos por los Bostezos, los tres de las formas del druida (25 rapiñas, 40 emboscadas y 30 golpes parados con el pelaje), vencer a El Chef, comprar en el kiosco, sacrificar en la chimenea, ahorrar 100 de Realidad Fragmentada y desbloquear la pelota, el portátil, las botas, el collar de druida, el yoyó, a Magnus, a SuperK, a Lil Key, a D. Lyps y a Luna, conseguir una mejora dúo y una legendaria). Algunos pegan un dibujo infantil nuevo en la pared de la habitación.
- **Accesibilidad:**
  - intensidad de la sacudida de pantalla (a 0 también quita las micro-pausas);
  - avisos para daltónicos;
  - números de daño;
  - vibración.
- **Al morir**, Kroker se despierta de golpe en su cama. **Al ganar**, duerme tranquilo y ves el resumen de la partida.

![El cruce de los sueños, en el plano astral](docs/screenshots/lobby.jpg)

![El tatami, con el muñeco de pruebas](docs/screenshots/tatami.jpg)

![El museo, con las estatuas de los enemigos](docs/screenshots/bestiario.jpg)

### Diario del sueño

Al despertar, ganes o pierdas, sale una hoja del diario de Kroker (papel de libreta con margen rojo y estrellitas a boli): cuántos sueños soñó, cuánto duró, a cuántos tumbó, tiró por agujeros y cuántos golpes recibió, **qué le despertó** (el enemigo o el ataque que le dio el último golpe, o el sangrado), las mejoras, dúos y combos que llevaba, y una frase del personaje que más le ayudó.

### Álbum de pegatinas

Cada combo que descubres, cada mejora dúo y cada mejora legendaria que consigues por primera vez se pega en el **álbum de pegatinas del diario**: el diario de fin de partida dice cuáles son nuevas, y el álbum está en un atril junto a la **fuente** del plano astral. Hay 31 pegatinas (11 combos con los colores de quienes lo forman, 10 dúos con las caras de la pareja y 10 leyendas, medallas doradas con la cara del personaje). Las que faltan salen en gris con una pista.

### Maestría de los pijamas

Cada pijama tiene tres objetivos que se cumplen jugando con él como arma principal: llegar al sueño 10, tirar muchos enemigos por agujeros y uno propio de su estilo (caídas con el golpe fuerte para el bate y el libro, parrys para el escudo y la pelota, críticos para el dedo, nivel de torreta para el portátil...). Cada objetivo cumplido desbloquea un color nuevo de ese pijama, que se cambia en el armario del plano astral. La ficha del pijama enseña los objetivos y cuáles llevas. No cuentan el entrenamiento ni el modo Dios.

### Páginas perdidas del diario

Muy de vez en cuando (desde el sueño 2, como mucho 2 por partida) aparece en un sueño una hoja arrugada flotando. Al pasar por encima, Kroker la recoge. Son 10 y salen en orden: cada una cuenta algo de su vida despierto que explica de dónde sale alguien del sueño. Se guardan en el álbum, en la sección *Páginas*, y con todas cambian un poco el monólogo del sueño 20 y el diario final.

### Accesibilidad y consejos

En Ajustes → Accesibilidad: fuerza del temblor de pantalla (a 0 quita también las micro-pausas), modo daltónico (avisos en amarillo y, además, un símbolo sobre cada élite: flechas para el que se divide, gota para el de los charcos y rayo para el rápido), números de daño, vibración, **reducir destellos** (los fogonazos de pantalla, los glitches del sueño 20 y los fundidos a blanco se suavizan), **texto grande** (un 25 % más, en las pantallas que se abran después) y **consejos la primera vez**: un cartelito corto del Gato Siniestro, con su cara, la primera vez que pasa algo (si en partidas anteriores ya te había pasado, no sale) (al empezar, el primer trozo de estrella, el primer agujero, el primer élite, el primer sangrado, la primera Realidad Fragmentada y el primer jefe).

### Modo Dios (para probar)

Se activa con el botón **Modo Dios** de la ventana de la fuente del plano astral. Permite empezar en cualquier sueño (1–15), elegir una segunda arma y poner las mejoras de cada arma y las estadísticas que quieras. Desde el sueño 11, si no eliges segunda arma, se pone una de prueba. Las partidas en Modo Dios no se guardan. Si empiezas en el Acto 2, traes 30 ◆ para probar el kiosco.

Teclas durante la partida:

| Tecla | Efecto |
|---|---|
| **F** (Select en el mando) | Activa o desactiva la invulnerabilidad |
| **N** | Acaba el sueño, o el mueble, si estás en el jefe |
| **K** | Borra los enemigos |
| **L** | Sube de nivel |

### Demo

Hay tres exportaciones de demo (Windows, Linux y macOS) en `export_presets.cfg`. La demo se activa con la etiqueta de característica `demo` (o, para probarla en el editor, con *Ajustes del proyecto → dreamed/demo*). En la demo:

- no sale ninguna opción de depuración: ni el botón del Modo Dios en el panel de empezar a soñar, ni sus teclas (F, N, K, L y Select en el mando), ni su indicador en el HUD;
- de las herramientas de prueba solo quedan, abajo a la izquierda del menú principal, **«Desbloquear todo»** y **«Borrar partida»**;
- junto a la versión pone «DEMO»;
- el guardado va en archivos aparte (`*_demo.cfg`), para no mezclarse con el de las pruebas.

**Cómo exportar la demo desde Godot:**

1. Si es la primera vez: *Editor → Gestionar plantillas de exportación → Descargar e instalar* (las de la 4.7.2).
2. *Proyecto → Exportar…* y elige **Demo (Windows)**, **Demo (Linux)** o **Demo (macOS)**. Ya llevan la etiqueta `demo`, el icono de Mr. Ad, el nombre «Dreamed Demo», la versión y los filtros para dejar fuera `tools/`, `docs/` y `build/`.
3. *Exportar proyecto…* y **desmarca «Exportar con depuración»**, para que use la plantilla de publicación sin consola ni depurador.
4. Sale en `build/demo/`: `Dreamed_Demo.exe` (Windows, con el .pck dentro), `Dreamed_Demo.x86_64` (Linux) y `Dreamed_Demo_macOS.zip` (macOS universal, firmado ad hoc: la primera vez hay que abrirlo con clic derecho → *Abrir*).

Desde la terminal es lo mismo: `godot --headless --export-release "Demo (Windows)"`.

---

## Estructura del proyecto

```
scenes/                 escenas principales (menú, partida, plano astral, ajustes)
scripts/autoload/       I18n (textos ES/EN), Settings, GameState (reglas), Progress (guardado y logros), Audio
scripts/rules/          reglas sacadas de GameState: kiosk_rules (kiosco y chimenea) y magnus_deals (tratos de Magnus)
scripts/data/           datos para equilibrar: run_data (oleadas, pijamas, subidas de nivel), upgrade_data (mejoras, dúos, combos), shop_data (kiosco, tratos de Magnus); upgrade_text (textos de mejoras, dúos y pijamas con sus números) y fever_daily (pactos de la fuente y sueño del día)
scripts/game/           la partida: run.gd (bucle de la partida) con run_spawner.gd (oleadas: qué enemigos salen, dónde y cómo), run_bosses.gd (jefes), run_events.gd (sucesos, timbre, taquilla, edificios que caen), run_kiosk.gd (Charo) y run_cinematics.gd (llegadas y despertares); salas, Kroker, enemigos, armas, HUD, efectos
scripts/game/city/      piezas de la Metrópolis: edificios, carteles, decorados, ambiente, enjambre de anuncios, city_props (lo que se levanta sobre el suelo y las farolas de las telarañas) y city_live (estanque, fuente y alcantarillas animados)
scripts/ui/             menús, logros, subida de nivel, plano astral, Charo y su kiosco, chimenea, tarjetas de palabras clave
scripts/ui/hub/         el hub: el mundo de islas, el retrato y el marco del diálogo
scripts/visual/         dibujo de los sprites (Sprites, SpriteRects), Kroker, personajes y PixelView
assets/sprites/         sprites en pixel art (generados)
assets/audio/           música (.ogg) y efectos (.wav) (generados)
assets/fonts/           Dreampix, la fuente propia (generada)
assets/shaders/         contorno de los élites y oscuridad del apagón
tools/                  generadores de sprites, sonido y fuente
docs/screenshots/       capturas de este README
```

**Para cambiar el equilibrio del juego**, casi todo está a la vista en un solo sitio:

- **Oleadas:** `RunData.WAVES` en `scripts/data/run_data.gd` (duración, enemigos, chimenea, kiosco). GameState las reexpone con el mismo nombre.
- **Estadísticas base:** `GameState.BASE_STATS` y `GameState.BASE_LEVEL_STATS`.
- **Mejoras por nivel:** `UpgradeData.UPGRADE_VALUES` en `scripts/data/upgrade_data.gd`.
- **Golpe fuerte y caídas en cadena:** `GameState.HEAVY_EVERY`, `HEAVY_KNOCK` y `FALL_CHAIN_*`.
- **Subidas de nivel y rarezas:** `GameState.STAT_STEPS` y `GameState.RARITY_WEIGHT`.
- **Kiosco y moneda:** `ShopData.WARES` (en `scripts/data/shop_data.gd`) (nivel y precio de cada artículo), `GameState.WARE_TIER_WEIGHT` y `GameState.REALITY_*`.
- **Dureza de los jefes:** `GameState.BOSS_POWER` (un solo multiplicador para todos).
- **Tratos de Magnus:** `ShopData.INVEST_SIZES` y `ShopData.INVEST_GOALS`.
- **Tope del parry:** `GameState.PARRY_MAX`.
- **Daño, alcance y recarga de cada arma:** las constantes al principio de `scripts/game/weapon_*.gd`.
- **Textos:** `scripts/autoload/i18n.gd`, con cada clave en `es` y `en`.

## Herramientas

- **tools/ui_icons.py** (lo llama make_sprites.py): iconos de interfaz en pixel art con el mismo sombreado duro del resto del juego. Estadísticas (`icon_<stat>`, cartas de subir de nivel y pausa), estados alterados (`status_<id>`), artículos del kiosco (`ware_<id>`), piezas pequeñas del mundo (altavoz de Lil Key, claqueta de los actores, teles del anuncio, símbolos de élite), armas en grande para la pantalla de la segunda arma (`wicon_<arma>`) y Kroker con el doble de resolución (`hk_*`, en el plano astral, para que tenga el mismo detalle que los personajes; la cara se pinta con píxeles de 2).

Todo el arte y el sonido se generan con los scripts de `tools/`:

| Script | Qué genera | Necesita |
|---|---|---|
| `make_sprites.py` | Dibuja cada pieza en SVG, la rasteriza con Chromium y la reduce a pixel art (paleta corta y contorno de 1 píxel). Crea `assets/sprites/*.png` y `scripts/visual/sprite_rects.gd` | Python 3, Pillow, Playwright con Chromium |
| `make_hub.py` | El terreno del plano astral píxel a píxel: islas de piedra astral con losas irregulares, canto, panza de roca con cristales y el suelo de cada personaje. Crea `assets/sprites/hub_isle_*.png` y `scripts/visual/hub_layout.gd` (posiciones y zonas por las que se anda). Los muebles del plano astral están en `hub_props.py` y los dibuja `make_sprites.py` | Python 3, numpy, Pillow |
| `make_audio.py` | Música y efectos con síntesis por modelado físico, siempre suaves | Python 3, numpy, scipy, ffmpeg (para .ogg) |
| `audio_themes.py` | Lo usa `make_audio.py`: instrumentos extra (piano eléctrico FM, onda cuadrada, acordeón, metales, silbido, glockenspiel, batería, 808...), el tema de cada personaje, sus leitmotivs y la versión mejorada de la música y los efectos principales | lo mismo |
| `orchestra.py` | Lo usa `make_audio.py`: temas escritos nota a nota para instrumentos sampleados (cuarto y jefe del acto 1), mezcla con toque retro y bucles sin clic | `pip install tinysoundfont pedalboard` + `tools/GeneralUser-GS.sf2` |
| `resample_themes.py` | Lo usa `make_audio.py`: vuelve a tocar con el banco las notas de los demás temas, los leitmotivs y las 7 versiones de la ciudad | lo mismo |
| `sfx_polish.py` | Lo usa `make_audio.py`: acabado de los efectos más frecuentes (EQ, compresión suave, sala, toque retro) | `pip install pedalboard` |
| `make_font.py` | La fuente pixel art Dreampix en formato BMFont | Python 3, Pillow |

```bash
python3 tools/make_sprites.py                     # todos los sprites
python3 tools/make_sprites.py npc_charo nest_body # solo esos
python3 tools/make_sprites.py hub               # solo los muebles del plano astral
python3 tools/make_hub.py                         # islas del plano astral
python3 tools/make_audio.py fire reality          # solo esos sonidos
python3 tools/make_font.py
godot --headless --path . --import                # que Godot importe lo nuevo
```

En los `.wav` nuevos hay que poner `compress/mode=0` en su `.import`, y en los que hacen bucle, también `edit/loop_mode=2`. En los `.ogg` de música, `loop=true`.

### Ambiente

Debajo de la música, cada escenario tiene un fondo de ambiente en bucle, muy bajo (`tools/ambience.py`): grillos tras la ventana y el tic-tac del despertador en el cuarto (Acto 1), el péndulo del reloj de pared, crujidos de madera y viento en la chimenea en el salón (Acto 2), el zumbido de los fluorescentes, el murmullo de clases lejanas y alguna taquilla en el pasillo (Acto 3), tráfico, viento y coches que pasan en la metrópolis (Acto 4) y lluvia con un trueno lejano en el sueño 20. Se para con el resto de bucles al acabar el sueño.

Los golpes tienen tres tomas y los batazos dos: el juego elige una al azar, sin repetir la anterior, para que una pelea larga no suene siempre igual.

### Música

Cada lugar y cada personaje tiene su tema (todos en bucle y suaves). Todos suenan al mismo volumen percibido (−15,5 LUFS): `make_audio.py` lo mide y lo iguala al generar cada tema.

**La música manda.** La música suena a −4 dB y los efectos van por debajo: el compresor del bus de efectos lleva −5 dB de ganancia, los efectos bajan un poco en los medios (−3 dB a 1 kHz, −2 dB a 3,2 kHz) para dejar sitio a las melodías, la música lleva algo de brillo (+2,5 dB a 3,2 kHz, +1,5 dB a 10 kHz) porque con instrumentos de verdad es más oscura, y cuando se amontonan muchos efectos en un tercio de segundo bajan hasta 8 dB.

**Instrumentos sampleados con toque retro.** Toda la música se toca con instrumentos de verdad. El tema del cuarto (acto 1) y el de los muebles están escritos a mano en `tools/orchestra.py` (el del jefe, con una subida y un pico épico). El resto usa `tools/resample_themes.py`, que ejecuta el generador sintetizado de cada tema, apunta cada nota que toca y la vuelve a tocar con el banco: las notas son exactamente las mismas, cada voz se iguala al volumen que tenía para conservar la mezcla y cada tema tiene su reparto (guitarra de nailon para Svinho, acordeón para Charo y el Pinche, contrabajo y escobillas para el jazz, trompeta con sordina para Magnus, caja de música, flauta dulce y xilófono en el cole...). En los temas de jazz (noir, Magnus, D. Lyps), las escobillas, que eran ruido sintetizado y hacían un «pfff» en cada tiempo, son ahora las escobillas de verdad de la batería, suaves y de fondo. Los bajos se cuidan aparte: si quedan demasiado graves suben una octava a su registro natural, ninguno suena por encima del 85 % de la voz más fuerte del tema y la mezcla quita el retumbe de debajo de 40 Hz (el noir tenía el 66 % de su energía por debajo de 80 Hz y saturaba). Los leitmotivs (lo que suena al hablar con cada personaje y al elegir su mejora) pasan por el mismo proceso con el reparto de su tema y al mismo volumen que tenían, así empastan con la música de su isla. Lo que no son notas (silbato, caja registradora, agujas de punto, el bajo saturado de Stolk, el 808 de Lil Key, el theremín de Luna, los pulsos de 8 bits de Silly) y las notas desafinadas a propósito se quedan sintetizados. **Los temas cortos se alargan con forma**: si un tema dura menos de 45 s, con sus mismas notas se monta una forma de 3 o 4 vueltas (entrada ligera sin batería ni melodía, tema completo, variación con la melodía en otro instrumento y clímax con la melodía doblada por cuerdas), y la vuelta es gradual en los dos sentidos: al final del clímax la batería y la melodía bajan hasta casi nada, y la entrada mantiene la melodía muy suave y mete la batería creciendo en su último cuarto. Además, si un tema empieza bastante más fuerte o más flojo de lo que acaba, dos rampas suaves de 4 s a cada lado del empalme igualan el volumen (`orchestra.level_seam`): ningún tema tiene un escalón de más de 1,7 dB al volver a empezar. Así la cocina, el salón, el noir o Evil Ad pasan de 14-17 s a casi un minuto, y la ciudad o el colegio, a casi dos. **Los cuatro jefes** (los muebles, el Chef, el Ovni y Evil Ad) tienen una forma épica propia de 32 compases escrita en `tools/orchestra.py`, con sus mismas notas y su carácter (la cocina con prisa, con sonidos de cocina sintetizados, salpicados a ritmo y distintos cada vez: el «tsssh» de la carne en la plancha (toques cortos y presiones largas), el afilado de cuchillos al cerrar cada frase, cacerolas, cucharones y tapas afinados con los acordes de vez en cuando y una tapa que tiembla sobre la olla; la ciencia ficción con su theremín, que sigue sintetizado, y el jingle retorcido de Evil Ad, que como jefe final va sobre una base amenazante: pedal de órgano, contrabajos con un ostinato de semitono, taikos, coro grave, una kalimba que se desafina como un anuncio que se rompe y, en los picos, órgano a pleno, campanas tubulares que tocan a muerto, gong y la melodía en metales graves): pulso, subida con redobles, pico con platillos, coro, trompetas, trombones y trémolo, un respiro, segunda vuelta con la melodía una octava arriba en otro instrumento, subida más larga, pico final más grande y un redoble que cae en el golpe de platillo del principio. Los bucles no llevan fundido de entrada (antes hacía un pequeño clic en cada vuelta, también en los ambientes) y los últimos 60 ms se funden con lo que sonaba justo antes del principio; el filtro de graves también se aplica como si ya estuviera sonando en bucle, porque si arrancaba de cero dejaba un salto en el empalme. Las notas siguen escritas en código y suenan con el banco libre **GeneralUser GS** (S. Christian Collins, uso comercial permitido) mediante TinySoundFont. La mezcla se hace con Pedalboard y lleva un toque de consola de 16 bits: 26 kHz, 12 bits, un eco corto como el de la SNES y la melodía doblada muy bajito con una onda cuadrada. Las **sintonías** (subir de nivel, superar un sueño o un acto, victoria, derrota, racha, maestría, tratos de Magnus, páginas del diario, ovejas, entrar al plano astral) suenan con sus mismas notas en instrumentos de verdad, a juego con la música y al mismo volumen que tenían; los barridos de aire siguen sintetizados. Todos los demás efectos pasan por `tools/sfx_polish.py` (el fuego y la aspiradora, que suenan en bucle, se pulen como si ya estuvieran sonando en bucle para que el empalme siga limpio): sin el «pinchazo» de 3-4 kHz que cansa, algo más de cuerpo, compresión suave, el mismo toque retro y una sala pequeña común; quedan al mismo volumen. `make_audio.py` lo hace todo solo al final si están instalados `tinysoundfont` y `pedalboard` y el banco en `tools/GeneralUser-GS.sf2` (no va en el repositorio: se descarga de github.com/mrbumpy409/GeneralUser-GS). El banco sale en los créditos y en `LICENSES.txt`.

| Tema | Dónde suena | Cómo suena |
|---|---|---|
| Menú | Menú principal | Nana de arpa y kalimba, con una segunda parte con cuerdas y caja de música |
| Cuarto | Acto 1 | Lenta y un poco rara: arpa, marimba, celesta, cuerdas lentas, coro lejano, glockenspiel y escobillas (instrumentos sampleados, toque retro) |
| Salón | Acto 2 | Vals de caja de música con el tic-tac del reloj |
| Colegio | Acto 3 | Xilófono, flauta dulce de clase de música, palmas y el timbre... con acordes que se tuercen |
| Metrópolis | Acto 4 | Paseo alegre por la ciudad con bajo que camina, batería suave y metales. **Cada estética tiene su versión** con las mismas notas: synthwave (sintes, bajo de sinte y caja de ritmos 808), steampunk (órgano, tuba, clavecín, xilófono de relojería y calíope), queso (fiesta alpina: acordeón, tuba, dulcémele, armónica y trompas), aero (piano FM, vibráfono, bajo sin trastes y flauta de pan), solarpunk (guitarra de nailon, marimba y flauta), dieselpunk (big band de los 40: piano, trompeta con sordina, saxo y batería de jazz) y brutalista (órgano, contrabajo, piano, pizzicato y trombón). Al pasar de un sueño a otro se funde de una a otra |
| Noir / Evil Ad | Sueño 20 | Jazz de madrugada / jingle de anuncio retorcido |
| Jefes | Muebles, El Chef, El Ovni | Timbales, pizzicato, trompas y arpa, con una subida y un pico épico de coro, platillos, trompetas y trémolo (sampleados) / cocina con prisa / ciencia ficción de los 50 con theremin |
| Plano astral | Cruce de los sueños, museo, vestidor | Acordes que flotan, kalimba lejana y coro muy suave |
| **Svinho** | Su isla | Bossa nova con guitarra de nailon, surdo, silbido; en la segunda vuelta, murmullo de estadio y el silbato del árbitro |
| **Stolk** | Su isla | Medio tiempo pesado y chulesco, bajo saturado, metales a golpes y el clonc de una pesa |
| **Silly** | Su isla | Chiptune de hacker: arpegios de 8 bits, su teclado hace de charles y glitches al final de las frases |
| **Doc** | Su isla | Consulta tranquila: piano eléctrico, un latido de bombo, el pitido del monitor afinado y caja de música |
| **Mr. Ad** | Su isla | Jingle de anuncio de juguetes con ukelele y glockenspiel... con notas que se desafinan y la tele que chisporrotea |
| **Pinche** | Su isla | Tarantela de cocina con acordeón, pandereta, cazos, cuchillo picando y la sartén chisporroteando |
| **Charo** | Su isla | Vals de abuela con acordeón, guitarra, caja de música y las agujas de punto |
| **Magnus** | Su isla | Jazz de despacho con swing, trompeta con sordina y caja registradora |
| **SuperK** | Su isla | Fanfarria de héroe: cuerdas, timbales, redobles y metales que suben |
| **Lil Key** | Su isla | Dembow con 808, sinte con eco y un «¡eh!» de coro |
| **D. Lyps** | Su isla | Jazz lento y raro en Re menor: pad oscuro, contrabajo, escobillas, vibráfono con trémolo y guitarra eléctrica con eco |
| **Luna** | Su isla | Vals espacial en Fa mayor a 3/4: pad de cuerdas que flota, arpegios de glockenspiel como burbujas, piano eléctrico, pitidos de radio y la melodía silbada por un theremín |

En el plano astral, la música cambia con un fundido al entrar en la isla de cada personaje. Lo que suena al hablar con ellos es el arranque de su tema (su leitmotiv); también suena, claro y con la música bajada un momento, al elegir su mejora tras cada sueño, y el de Charo cuando te da la bienvenida la primera vez y cada vez que abre el kiosco. SuperK, Lil Key, D. Lyps y Mr. Ad también hacen sonar el suyo cuando aparecen en un sueño a ayudarte, pero **por debajo de la música**: suena bajito, la música apenas baja 2,5 dB y el mismo personaje no lo repite hasta pasados 25 s (y nunca dos personajes con menos de 6 s), para que el tema del escenario siga siendo el protagonista. Los sonidos de los botones son toques de kalimba graves, cortos y apagados.

### Revisión antes de subir cambios

`tools/check.sh [ruta/al/godot]` carga todos los scripts y lanza la **prueba de humo** (`tools/smoke_test.gd`), que recorre lo que el bot de equilibrio no toca: menú principal, logros, créditos, las cuatro pestañas de ajustes, el plano astral con cada isla, charla, pijama y panel, el modo Dios, el entrenamiento y unos segundos de partida con cada pijama en un sueño distinto (los cuatro actos, los jefes y el final), abriendo en cada una la pausa, los ajustes, una subida de nivel, el kiosco, el fin del sueño con su mejora o la muerte. No comprueba que se vea bien: solo que el motor no registre ningún error. Tarda unos dos minutos, usa una carpeta de guardado aparte y sale con error si algo falla (dice en qué paso).

### Contador de rendimiento

En *Ajustes → Pantalla → Mostrar rendimiento* (o con **F3**) sale abajo a la derecha un contador con los fotogramas por segundo, lo que tarda el fotograma medio y el peor del último medio segundo, las órdenes de dibujo, los nodos y, en partida, los enemigos y efectos vivos, más una gráfica con una barrita por fotograma (verde hasta 18 ms, amarillo hasta 34, rojo por encima). El dato del peor fotograma es el que delata los tirones.

### Ritmo de una primera partida

`tools/pace_test.gd` (autoload temporal, como el bot) juega con un guardado vacío sin moverse y pulsando aceptar en cuanto puede, y escribe cuánto dura cada tramo: llegada, combate, salida, elecciones y plano de las mejoras. En los seis primeros sueños sale un 84 % de combate y unos 7 segundos entre un sueño y el siguiente.

### Bot de equilibrio

`tools/balance_bot.gd` juega partidas enteras con cada pijama, acelerado y sin ventana, y guarda un informe con cómo acaba cada sueño: vida, nivel, Realidad Fragmentada y dónde muere. No es un jugador experto, así que sirve para **comparar** pijamas y cambios, no para medir la dificultad exacta.

1. Añade `B="*res://tools/balance_bot.gd"` en `[autoload]` de `project.godot` (sin subirlo).
2. Ejecuta:

```bash
godot --headless --path . --audio-driver Dummy -- --bot-runs=2   # 2 partidas por pijama
```

El informe queda en `user://balance_report.json`. Otras opciones: `--bot-weapons=bat,book` (qué pijamas), `--bot-diff=nightmare`, `--bot-speed=12` (aceleración), `--bot-immortal` (no muere: cuenta las muertes y sigue hasta el Sueño 20, para medir los 20 sueños enteros), `--bot-max-depth=5` (la partida acaba al superar ese sueño, para comparar solo un acto con muchas muestras) y `--bot-unlocked` (todo desbloqueado). Para lanzar dos a la vez sin pisarse el guardado, usa un `XDG_DATA_HOME` distinto en cada uno.

### Exportar

`export_presets.cfg` trae las demos (Windows, Linux y macOS) y el juego completo para Windows (`Dreamed (Windows)`, en `build/full/Dreamed.exe`), con el icono de Mr. Ad, la versión y el nombre en las propiedades del ejecutable. En Windows el guardado está en `%APPDATA%\Godot\app_userdata\Dreamed`.

**Licencias.** `tools/make_licenses.gd` (`godot --headless --script tools/make_licenses.gd`) genera `LICENSES.txt` con los avisos que hay que distribuir: la licencia MIT de Godot y la de todos sus componentes de terceros, tal como los da la versión del motor que lo ejecuta, y la SIL OFL 1.1 de Noto Sans CJK (de donde salen los glifos chinos). Hay que volver a generarlo al cambiar de versión de Godot. El archivo va dentro del juego (`include_filter` de los presets) y el plugin `addons/licenses_export` lo copia junto al ejecutable al exportar, para que vaya en el depot de Steam. Al exportar también quita del juego la carga automática `MCPRuntime` del plugin **Godot MCP** (`addons/godot_mcp`, para que Claude trabaje en el editor): solo sirve en el editor y en el juego exportado fallaría o se conectaría a un servidor local. `project.godot` no se toca. Los créditos enseñan un resumen en la sección *Licencias*.


Los filtros de exportación dejan fuera `tools/`, `docs/` y los plugins que solo sirven en el editor (`addons/godot_mcp`, `addons/licenses_export`); el resto de `addons/` (por ejemplo GodotSteam) sí entra en el juego.

### Steam

La integración con Steam es opcional y el juego funciona igual sin ella. Para activarla:

1. **Instalar GodotSteam:** en el editor, pestaña Asset Store, buscar *GodotSteam GDExtension 4.4+* e instalarlo (queda en `addons/godotsteam`). No hace falta activar nada en Plugins, ni las opciones de inicio automático de GodotSteam: el juego abre Steam por su cuenta.
2. **Poner el App ID:** en `project.godot`, `dreamed/steam_app_id` (sección `[dreamed]`). Con 0, Steam no se usa. Para probar sin App ID propio se puede usar 480 (el juego de ejemplo de Valve), con Steam abierto.
3. **Dar de alta los logros en Steamworks:** `python3 tools/steam_achievements.py` genera `docs/steam_achievements.csv` con los 43 logros: nombre de API (`ACH_` + el id en mayúsculas, p. ej. `ACH_FIRST_DREAM`), nombre y descripción en los seis idiomas.

`SteamHook` (autoload) abre Steam al arrancar, pasa cada logro a Steam en cuanto se consigue y, al empezar, también los que ya estaban conseguidos de antes.

**Guardado en la nube:** no necesita código. En Steamworks, *Steam Cloud* → *Auto-Cloud*, con la ruta raíz `WinAppDataRoaming` y la subcarpeta `Godot/app_userdata/Dreamed`, patrón `*.cfg` (ahí están `progress.cfg`, `settings.cfg` y `run.cfg`). En Linux la raíz es `LinuxXdgDataHome` con la misma subcarpeta.
---

## English summary

**Dreamed** is a Brotato-style survival roguelite with Hades-style upgrades, made in Godot 4.7 (tested on 4.7.2), fully playable in **English, Spanish, Portuguese, French, Catalan and Simplified Chinese**.

- **Kroker:** a boy with glasses who falls asleep. Every wave is a dream inside the previous one, each stranger than the last.
- **Eight pajamas, eight auto-attacking weapons:** bat, pillow shield, storybook (lightning from the sky) and vacuum from the start; a finger gun (Act 2) and a teddy bear (Act 3) unlocked by playing; a bouncing football (friendship 4 with Svinho) and a laptop that places permanent turrets which level up with your attack (friendship 4 with Silly). The character select shows them in pages of four, each card with a full stat sheet.
- **Act 1, the bedroom:** Foox, thugs, slingshots and skeletons, then the living furniture: a bed, a bookshelf and a toy chest that runs away and gets tired.
- **Act 2, the living room:** mosquito nests, hacking Cyberpunks, a fireplace where you can sacrifice upgrades, *Karen the kiosk lady*, who trades in **Fragmented Reality**, and **The Chef**, a grown-up Kroker who climbs out of the TV.
- **Act 3, the endless school hallway at dusk:** puppets with random weapons, toilet-paper golems whose stench disables one of your weapons, a school-bell event, and **the UFO**, which wrecks the hallway, crashes down on you and fires rings of lasers.
- **Second weapon:** after The Chef you pick a second weapon of the other kind (melee or ranged), with its own upgrades.
- **Upgrades:** on the astral plane, Svinho, Stolk, Silly, Doc, Mr. Ad, the Kitchen Boy and **Magnus** (a magnate who lets you invest: pay for several stat boosts and keep them, with interest, if you meet his goal) each offer a different kind of upgrade. Star shards level Kroker up with stat boosts from common to legendary, including **parry**: a chance to dodge a hit and finger-snap the attacker and nearby enemies away.
- **Karen's kiosk** sells better and pricier items each act; friendship with her gives free restocks, half-price offers and more slots.
- **Fever and daily dream:** optional pacts (more enemies, faster or harder-hitting enemies, less health, no kiosk, one weapon...) raise Kroker's temperature and the star-shard reward; a daily dream with a date-based pajama, pacts and seed.
- **Holes for every weapon:** each pajama has a heavy hit; the book's heavy bolt shoves enemies towards the nearest hole (or an open Yawn), and the Botcher boards holes up under a steam turret until you break it.
- **Feel:** throwing an enemy down a hole freezes the game for an instant, shakes the screen and plays a falling kalimba glissando; big enemies get a hit stop too, and most enemies have their own death sound. A "Yawns" dream event opens short-lived holes next to enemies.
- **Credits:** from the main menu, and on their own the first time you wake from dream 20, listing the cast you have met and the nightmares you have seen.
- **Extras:** Nightmare difficulty, a bestiary, 37 achievements, hover cards that explain keywords and status effects, accessibility options, full gamepad support (the UI adapts to keyboard or gamepad), a God mode for testing and demo builds for Windows, Linux and macOS.
- **Running it:** open `project.godot` and press **F5**. All sprites, sounds and the font are generated by the scripts in `tools/`.

### Retoques visuales recientes
- Kroker acompaña cada ataque con el cuerpo (embestida con armas cuerpo a cuerpo, retroceso con las de distancia).
- Los avisos de golpe en área (gólem, marionetas) usan el mismo color y forma que los de disparo: zona que se carga y aro que crece.
- Cada acto tiene su luz: tinte y viñeta suaves (añil, ámbar, verde frío, violeta).
- La aspiradora, las torretas del portátil, la pelota y el yoyó tienen efectos más legibles: cono de succión vivo, haces afilados, estelas y cuerda con contorno.
- Al empezar un sueño cayendo del cielo, Kroker cae recto de plancha, se estampa de bruces, se incorpora a cuatro patas y gatea antes de levantarse.
- El atril del álbum de pegatinas del plano astral es un sprite de pixel art nuevo, con brillos y estrellitas.
- El plano de las mejoras tiene islas flotantes con cristales y runas, haces de luz, atenuación de los dones no elegidos y tarjetas iguales con la misma luz lavanda para todos (con un color por personaje parecía que unos dones eran mejores que otros); solo el dúo va en dorado.
- En todos los menús se puede aceptar también con F (además de Espacio, Intro y el botón A).
