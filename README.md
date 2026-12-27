# Dreamed

*Un roguelite de supervivencia en pixel art sobre un niño que sueña dentro de un sueño dentro de un sueño.*
*A pixel-art survival roguelite about a boy dreaming inside a dream inside a dream.* — [English summary below](#english-summary)

![Menú principal](docs/screenshots/menu.jpg)

Kroker es un niño con gafas y pelo negro que se queda dormido... y cada oleada es un sueño dentro del anterior, cada vez más raro. Se juega como **Brotato**: las armas atacan solas y tú te mueves y esquivas. Entre sueño y sueño mejoras al estilo de **Hades**: en el plano astral te esperan personajes que te ofrecen dones, y todo pasa en un plano astral que se va llenando a medida que los conoces.

- **20 sueños en 4 actos:** la habitación, el salón, el pasillo del colegio y la Metrópolis, con un jefe al final de cada acto.
- **11 pijamas**, cada uno con su arma; tras el segundo jefe, una **segunda arma** del otro tipo.
- **10 personajes** que dan dones, más Charo (el kiosco) y el Gato Siniestro (consejos).
- **Motor:** Godot 4.7 (probado en **4.7.2**).
- **Idiomas:** español, inglés, portugués, francés, catalán y chino simplificado.
- **Controles:** teclado, ratón y mando; los textos de los controles cambian solos según lo que uses.
- **Arte y sonido hechos con código:** sprites, fuente, música y efectos salen de los scripts de `tools/` (ver [Arte y sonido](#arte-y-sonido)).

---

## Índice

- **El juego:** [Cómo jugar](#cómo-jugar) · [Pijamas](#los-pijamas) · [Sueños](#los-sueños) · [Cómo mejora Kroker](#cómo-mejora-kroker) · [Plano astral](#el-plano-astral) · [Modos y progreso](#modos-y-progreso) · [Música y sonido](#música-y-sonido) · [Accesibilidad](#accesibilidad)
- **Desarrollo:** [Estructura](#estructura-del-proyecto) · [Equilibrio](#dónde-se-equilibra) · [Arte y sonido](#arte-y-sonido) · [Idiomas](#idiomas) · [Pruebas](#pruebas-y-herramientas-de-prueba) · [Rendimiento](#rendimiento) · [Exportar](#exportar) · [Steam](#steam)

---

## Cómo jugar

1. Abre `project.godot` con Godot 4.7.2 y pulsa **F5**.
2. **Jugar** te lleva al **plano astral**. En el armario, acércate a un pijama y pulsa **F** para ponértelo. Luego ve a la fuente de estrellas del centro y pulsa **F** para empezar a soñar.
3. Sobrevive a cada sueño hasta que se acabe el tiempo. Las armas atacan solas.
4. Recoge los **trozos de estrella** que sueltan los enemigos para subir de nivel. Las mejoras de nivel se eligen al acabar el sueño, para no cortar la pelea.
5. Al acabar cada sueño eliges un **don** entre los que te ofrecen los personajes.
6. La partida se guarda al empezar cada sueño: **Continuar** te devuelve al principio de ese sueño.

### Controles

| Acción | Teclado | Mando |
|---|---|---|
| Moverse (también por los menús) | WASD o flechas | Stick izquierdo o cruceta |
| Aceptar, hablar, interactuar | F, Intro, Espacio o clic | A |
| Volver | Esc | B |
| Pausa (con resumen de estadísticas y mejoras) | Esc | Start |
| Dash (botas steampunk) | Espacio | R1 / RB |
| Modo especial (almohada lanzada de Svinho) | E | Y |
| Desplazar una ficha que no cabe | Rueda del ratón | Stick derecho |
| Ver las tarjetas de palabras clave | Pasar el ratón por encima | Mantener L2 / LT; L1 y R1 cambian de una a otra |
| Cerrar pop-ups de Evil Ad (QTE) | 1–4 o clic en su X | Botones A, B, X, Y |
| Contador de rendimiento | F3 | (en *Ajustes → Pantalla*) |

El mando vibra al recibir golpes; se desactiva en *Ajustes → Accesibilidad*.

---

## Los pijamas

Siempre es Kroker, pero vestido distinto, y cada pijama trae su arma. Se empieza con cuatro y los demás se desbloquean jugando. Están en el **armario** del plano astral: al acercarte a un maniquí sale su carta, con la ficha de valoraciones, las bonificaciones de serie, con quién hace dúo y sus objetivos de maestría. Los bloqueados salen en silueta, con cómo se consiguen.

![El armario del plano astral](docs/screenshots/seleccion.jpg)

| Pijama | Arma | Cómo ataca | De serie | Se desbloquea |
|---|---|---|---|---|
| **El Bateador** | Bate | Golpe cuerpo a cuerpo al más cercano | +20 % de daño, 3 de regeneración | Desde el principio |
| **El Guardián** | Escudo-almohada | Poco daño, pero empuja mucho en cono | +4 de defensa, +5 de vida, 2 de regeneración, algo más lento | Desde el principio |
| **El Cuentacuentos** | Libro | De 1 a 3 rayos del cielo, cada uno a un enemigo. Su golpe fuerte empuja hacia el agujero más cercano | −2 de vida, −10 de suerte, 6 % de robo de salud | Desde el principio |
| **El Barrepesadillas** | Aspiradora | Atrae y daña al enemigo al que apunta; si está a media vida o menos y lo arrastras por un agujero, se cae | +20 % de velocidad, +3 de vida, 5 % de robo de salud | Desde el principio |
| **El Pistolero** | Pistola de dedos | Láseres con un efecto al azar (normal, atraviesa, empuja, crítico, rebota o sale hacia atrás); la suerte favorece los buenos | +10 de suerte, 5 % de robo de salud | Llegar al Acto 2 |
| **El Abrazaosos** | Oso de peluche | Pega pelusa al enemigo: lo frena, los que se tocan se quedan pegados y una bola de 5 se aplasta | +6 de vida, 3 de regeneración | Llegar al Acto 3 |
| **El Crack** | Pelota | La chuta al más cercano; rebota de uno a otro y vuelve | +15 % de daño, +20 % de velocidad, +4 de vida, +6 de parry, −2 de defensa, −10 de suerte; empieza con la mejora de Svinho a nivel 3 | Amistad 4 con Svinho |
| **El Ingeniero** | Portátil | Pone torretas que disparan solas y se quedan | +5 de vida, +5 de suerte, −15 % de velocidad de ataque | Amistad 4 con Silly |
| **El del 47** | Botas steampunk | Combo de patadas propulsadas y un dash | +10 % de velocidad, +1 de defensa, 2 de regeneración | Amistad 4 con Doc |
| **El del bosque** | Collar de druida | Kroker se convierte en oso, pantera o buitre (cambia cada 8 s) | +1 de vida, 2 de regeneración, +5 de suerte | Llegar a nivel 20 en una partida |
| **El Malabarista** | Yoyó | Lo lanza y vuelve por la cuerda, rozando a los que cruza; cada pocos lanzamientos engancha a uno y lo arrastra más allá de Kroker | Algo más rápido, +2 de vida, +10 de alcance, +5 de suerte | Tirar 5 enemigos seguidos por agujeros |

Cada pijama tiene un **post-it** con los actos superados con él (estrella en normal, luna en pesadilla; superar uno en pesadilla también marca el normal). Todo lo que tiene recarga muestra un anillo de carga en la propia arma, como la stamina de *Zelda*.

### Armas con reglas propias

- **Portátil:** como mucho 3 torretas de disparo (más con Silly). Suben de nivel con el ataque de Kroker, también las ya puestas: nivel 2 queman, 3 empujan y 4 hacen sangrar (y flotan). Algunas mejoras traen torretas especiales: curativa (Doc), muñeco de boxeo que atrae y golpea (Stolk), torreta dorada que remata a los de menos del 15 % y da Realidad Fragmentada (Mr. Ad) y fogón que atrae enemigos y explota (el Pinche).
- **Botas steampunk:** combo de patada derecha, patada izquierda y **giro** de 360° que empuja mucho y **devuelve proyectiles** (vuelven dorados y dañan a los enemigos). El **dash** hace a Kroker invulnerable un momento y arrolla a los enemigos, ideal para tirarlos por agujeros.
- **Collar de druida:** con el collar como arma principal, Kroker **es** el animal.
  - **Oso (tanque):** zarpazos en abanico que empujan muchísimo y +2 de defensa. Al aparecer ruge y aturde. Su pelaje para un golpe entero y devuelve el zarpazo a quien le pega.
  - **Pantera (pícara):** arañazos rápidos con un 20 % de crítico y +25 % de velocidad. Al aparecer entra en **sigilo** 1,5 s; el primer zarpazo es una **emboscada** (×3 y sangrado).
  - **Buitre (vuelo):** baja en picado sobre el enemigo con menos vida y **remata** a los que bajan del 12 %. Kroker levita sobre muebles, escombros, charcos y sismos. Cada 10 s hace **rapiña**: agarra a un enemigo ligero y lo suelta encima de un agujero.
  - Si el collar es la segunda arma, el animal acompaña a Kroker como espíritu.
- **Yoyó:** a los jefes solo les hace daño; al resto, cada 3 lanzamientos los engancha y los arrastra hacia el agujero que hay detrás de Kroker.

![Kroker convertido en pantera con el collar de druida](docs/screenshots/druida.jpg)

### Segunda arma

Al vencer a El Chef (final del Acto 2) eliges una **segunda arma del otro tipo**: si tu pijama es cuerpo a cuerpo (bate, almohada, oso, botas, collar), una a distancia (libro, aspiradora, pistola, pelota, portátil, yoyó), y al revés. Solo salen las que tengas desbloqueadas. Tiene sus propias mejoras: cada don del plano astral tiene una pestaña por arma.

---

## Los sueños

Cada sueño dura un tiempo y se supera aguantando. Arriba en el centro hay un cronómetro con el tiempo total de la partida (solo cuenta mientras juegas). La vida no se rellena entre sueños: solo recuperas un 5 %.

### Acto 1: la habitación (sueños 1–5)

![La habitación](docs/screenshots/habitacion.jpg)

Kroker se despierta, se pone las gafas y va a por su arma. En cada sueño la habitación se corrompe un poco más: grietas, trozos de pared flotando y **agujeros** en el suelo y en la pared.

| Sueño | Novedad |
|---|---|
| 1 | **Foox**: zorro fantasma, lento y frágil |
| 2 | **Matón**: enorme, mucha vida y golpes fuertes |
| 3 | **Tirachinas**: marca la trayectoria antes de disparar |
| 4 | **Esqueleto**: se desmonta y, si no rompes sus huesos, se vuelve a levantar |
| 5 | **Jefe: la habitación despierta.** Los muebles van de uno en uno y no paran de moverse: la cama salta y provoca un sismo, la estantería lanza libros y el baúl huye, suelta enemigos y, cuando se cansa, se para sudando: es el momento de pegarle. En pesadilla atacan los tres a la vez |

### Acto 2: el salón (sueños 6–10)

![El salón](docs/screenshots/salon.jpg)

El sueño se hunde y Kroker cae en el salón de casa: chimenea de piedra, sillón de la abuela, una tele antigua con nieve y un sofá que tapa a quien pasa por detrás.

| Sueño | Novedad |
|---|---|
| 6 | **Nidos y mosquitos**: el nido no se mueve, pero suelta mosquitos diminutos, rápidos y a montones hasta que lo rompes |
| 7 | **Chapuzas**: un topo ingeniero que tapa el agujero más cercano con tablones y monta encima una torreta de vapor. Mientras la torreta aguante, por ese agujero no cae nadie. No se le puede tirar: hay que matarlo a golpes. Desde el sueño 8 sale de vez en cuando en todos los actos |
| 8 | **Cyberpunk** (raro): se lanza a base de dashes marcados en el suelo y, si se te queda cerca, te **hackea**: te baja una estadística hasta que lo derrotas |
| 9 | **Tic-Tac**, un despertador con patas: si le dejas sonar, los enemigos van un 30 % más rápido 5 s. Tirado por un agujero, suena amortiguado y los adormece. Desde aquí sale en todos los actos |
| 10 | **Jefe: El Chef**, un Kroker adulto cocinero que sale de la tele. Lanza cuchillos en abanico (sangrado), da sartenazos de cerca (te quedas clavado) y tira platos que dejan trozos en el suelo. A media vida se enfada |

En el salón también están:

- **Kioskera Charo:** te da la bienvenida la primera vez y de vez en cuando abre su kiosco. Una vez la conoces, aparece también tras el sueño 3.
- **Realidad Fragmentada (◆):** la moneda de Charo. Sale de los élites, los jefes y, a veces, de lo que tiras por los agujeros.
- **El kiosco:** 35 artículos, mejores y más caros en cada acto (4–6 ◆ en el Acto 1, hasta 35–54 ◆ en el 4). Cambiar el mostrador cuesta 1 ◆ en el Acto 1, 3 en el 2, 5 en el 3 y 7 en el 4 (y 1 más cada vez). Entre los artículos hay **cachivaches** con efectos propios (patito de goma, petardos, hucha, globos de agua, silbato de árbitro, brújula de sueños, muñeco vudú, imán, cerillas, despertador, piñata, pala de playa, bola de nieve y caja de música).
- **La chimenea:** si está encendida, ponte delante y pulsa **F** para echar una mejora al fuego: pierde un nivel y ganas Realidad Fragmentada (16, 24 o 32; 40 si es legendaria).

![El kiosco de Charo](docs/screenshots/kiosco.jpg)

### Acto 3: el pasillo del colegio (sueños 11–15)

![El pasillo del colegio](docs/screenshots/pasillo.jpg)

Un pasillo **infinito** hacia los lados, al estilo de la biblioteca de *Vampire Survivors*: taquillas, puertas de clase, baños, fuentes y vitrinas a la luz del anochecer, con el suelo encerado reflejándolo todo. Las puertas rotas sirven de boquete para tirar enemigos. El **timbre** suena cada poco: durante el recreo salen montones de enemigos de las puertas.

| Sueño | Novedad |
|---|---|
| 11 | **Marionetas**: cada una con un brazo distinto: cuchilla (sangrado), barra eléctrica (parálisis) o arcabuz (bala potente) |
| 12 | **Examen suspenso**: un folio con un cero rojo que te lanza borrones; si te da, llevas un **cero** encima y recibes un 25 % más de daño hasta que le pegues |
| 13 | **Gólem de papel higiénico**: lento y con mucha vida. Si te pega, te deja **mal olor**: una de tus armas deja de atacar un rato |
| 14 | Kiosco de Charo |
| 15 | **Jefe: el Ovni.** Pasa dando tumbos, quema las paredes, dispara láseres y abre agujeros con su rayo. Solo se le puede dar cuando se estrella donde estás (con aviso), y entonces suelta anillos de láser con un hueco para esquivar |

Desde el sueño 7 puede salir el **Atrapasueños**, una araña de mimbre que teje telarañas que frenan a todos y atrapan los trozos de estrella. En el colegio también puede aparecer una **taquilla abierta** con unas gafas de sol (ver Lil Key).

### Acto 4: la Metrópolis (sueños 16–20)

![La plaza de la Metrópolis en versión solarpunk](docs/screenshots/ciudad.jpg)

Una **ciudad abierta** que se recorre en todas direcciones: avenidas en cruz, plaza con fuente, la torre de los sueños, tiendas, casas, bloques, un parque con estanque y un bosque alrededor. Si Kroker pasa por detrás de un edificio, el edificio se vuelve transparente. Los edificios y escombros **paran los proyectiles**, los de los enemigos y los de Kroker (las armas solo apuntan a lo que ven).

Cada sueño la ciudad tiene una **estética distinta**, sin repetir: **synthwave** (neón), **steampunk** (ladrillo, latón y engranajes, con tranvía), **de queso** (una ciudad de merienda con calles de chocolate), **Aero** (cristal, burbujas y verde), **solarpunk** (estuco, madera y jardines), **dieselpunk** (art déco oscuro y dorado, con zepelines) y **brutalista** (hormigón). Cada una tiene sus calles, tejados, azoteas, coches aparcados, policías y música propios.

- **Derrumbes:** los rascacielos se van agrietando e inclinando; cuando uno cae (su sombra avisa antes), hace mucho daño debajo y sus escombros cortan el paso un rato.
- **Alcantarillas:** cada sueño hay más abiertas y sirven de agujero. Dos brillan de un color: tirar a alguien por la **dorada** da 3 trozos de estrella, por la **verde** cura 1, por la **violeta** da 1 ◆ y por la **roja** recarga las armas.

| Sueño | Novedad |
|---|---|
| 16 | **Unidad Especial**: una furgo blindada voladora que suelta **policías** hasta que la derribas. Disparan ráfagas que hacen sangrar, pero solo si tienen línea de tiro |
| 17 | **Antidisturbios**: salen de las alcantarillas y ponen **escudos** a los demás; el escudo cae cuando cae el antidisturbios. Kiosco de Charo |
| 19 | Kiosco de Charo |
| 20 | **El último sueño**, noir retrofuturista, y el jefe final, **Evil Ad** |

#### Sueño 20: Evil Ad

![Evil Ad sobre la ciudad noir](docs/screenshots/evil-ad.jpg)

El último sueño siempre es **noir retrofuturista**: blanco y negro con grano de película, lluvia y solo el rojo en color. Empieza con una cinemática: Kroker piensa en su viaje como un detective de cine negro, los edificios estallan, las vallas y pantallas de la ciudad se arrancan y se juntan en el cielo y forman a **Evil Ad**, la suscripción premium de Mr. Ad, que patrocinaba todos los sueños.

Evil Ad flota sobre la ciudad y va cambiando de "programa":

- **Teletienda:** abanicos de monedas.
- **Pop-ups:** ventanas de anuncio que te persiguen y estallan.
- **Zapping:** carga los ojos y barre la calle con un rayo.
- **Corte publicitario:** se mete en la estática y cae encima de Kroker.
- **Patrocinado:** llama a policías y enemigos.
- **Un mensaje de nuestros patrocinadores:** pop-ups que tapan la pantalla y se cierran con un QTE.
- **Delirio** (a media vida): todo más rápido, el doble de pop-ups y la imagen descuadrada.

Si lo derrotas o aguantas, Kroker se despierta de verdad y se acaba la partida.

#### Los finales

Al vencer a Evil Ad, el final depende de cómo hayas jugado (`Endings.pick()`, en `scripts/endings/`):

- **Solo:** ninguna amistad al máximo. Un primer plano, de medio torso para arriba, sigue a Kroker, que anda cabizbajo mientras el mundo y su edad se funden a su alrededor: su cuarto, la ducha, el colegio, la pista, la ciudad, la oficina, su cumpleaños, el parque... Al final solo queda niebla, el suelo se acaba y, por primera vez, la cámara se aleja: era su velatorio, y no ha venido nadie. Dura unos dos minutos y cuarenta segundos, con una sola melodía que crece de principio a fin, y se puede saltar pulsando dos veces.

  El arte lo pinta `tools/ending_art.py` (Kroker de perfil por piezas) con `tools/ending_sets.py` (decorados por capas); el esqueleto que anda es `scripts/endings/life_rig.gd`.
- **Una sola amistad al máximo:** cada amigo tiene el suyo, de algo menos de dos minutos. Kroker empieza el día feliz a su lado y acaba pareciéndosele demasiado. Todos se cierran con una frase suya.
  - **Stolk, «Mala vida»:** pintadas, un escaparate roto, la ficha policial y los años en una celda. Al alejarse la cámara se ve la de al lado: Stolk está sentado contra el mismo muro, y ninguno de los dos lo sabe.
  - **Mr. Ad, «Siga viendo»:** baja la persiana a los que le llaman desde la calle. El mismo pasillo de su casa, cada vez más oscuro y lleno de paquetes, hasta un sillón ante un muro de pantallas que se apagan una a una.
  - **Lil Key, «El último bis»:** el barrio, el estudio, el gran concierto y las fiestas que no acaban. En el espejo del camerino todavía sale el chaval de la gorra. Termina cantando para una sala vacía.
  - **Svinho, «A un palmo de la línea»:** de la plaza al estadio, hasta la entrada que le rompe la rodilla. Acaba cuidando el césped, y su último chut se para justo antes de la línea.
  - **SuperK, «El héroe de todos»:** reparte sopa, saca a un crío de un incendio, la plaza le aplaude... y cena solo. En las demás ventanas del edificio hay familias.
  - **El pinche, «Mañana, a las siete»:** un bizcocho de niño, y luego la misma tabla, el mismo cuchillo y el autobús de noche, cada vez más viejo, en una fila sin fin de cocineros idénticos.
- **Cualquier otro caso:** el despertar tranquilo de siempre.

  Todos comparten motor, `scripts/endings/life_stage.gd` (escenas y edades que se funden, cámara, gente, música), y cada uno es un guion aparte (`*_stage.gd`). Los trajes y los amigos de perfil están en `tools/ending_cast.py`, sus decorados en `tools/ending_places.py` y los temas en `tools/orchestra.py`.

**Movimiento.** `LifeRig` da inercia a cada figura con `key`: los huesos persiguen su postura como muelles (cabeza, brazos y pelo llegan un poco después que el cuerpo), los giros pasan por el perfil estrecho y `_key()` recorre los puntos sin frenar en cada uno. Lo que se lanza sale de la mano (`_let_go`) y llega a la del otro (`_hand`). `stiff` tensa los gestos secos y `laugh` sacude los hombros. El brazo es un tubo continuo y la mano cambia de postura (`relax`, `fist`, `open`); `reach_at` / `reach2_at` llevan cada mano a un punto exacto de la escena, `crouch` dobla las rodillas, `mouth` abre la boca (`sing`, `ooh`, `laugh`) y `carry` deja llevar a alguien en brazos. Los amigos y la gente se pintan en `tools/ending_faces.py`, con mandíbula y expresiones; en el final «Solo» (`faceless`) la gente sigue siendo siluetas.

### Jefes

Los jefes tienen **tiempo límite**: 2:30 los muebles, 2:00 El Chef, 2:30 el Ovni y 3:30 Evil Ad. Si aguantas, el jefe se retira y pasas; si lo derrotas antes, te llevas **un nivel de regalo**. Todos son un 25 % más duros en las dos dificultades.

### Eventos

Desde el sueño 2, más de la mitad de los sueños traen un evento al azar (nunca el mismo dos veces seguidas):

- **Apagón:** solo ves alrededor de Kroker (y de la chimenea, si está encendida).
- **Suelo inclinado:** todo resbala hacia un lado y luego hacia otro.
- **Lluvia de estrellas:** caen estrellas, con aviso, que dañan a enemigos y a Kroker.
- **Suelo helado:** Kroker resbala.
- **Fiebre de estrellas:** más enemigos y más rápidos, pero sueltan más trozos.
- **Sonámbulos:** enemigos muy lentos, pero muchos más.
- **Bostezos:** se abren agujeros pasajeros junto a los enemigos.
- **El monstruo de debajo de la cama** (desde el sueño 3): algo vive en un agujero y saca el brazo para comerse enemigos... o arañar a Kroker. Dale de comer 3 enemigos y se duerme.

Además, aparte del evento: **estampidas de ovejas** que empujan a todos (desde el Acto 2), el **timbre del colegio** (Acto 3), el **Foox dorado** (si lo pillas, llueven estrellas) y, muy de vez en cuando, una **página perdida del diario** flotando.

![Apagón con la chimenea encendida](docs/screenshots/apagon.jpg)

### Élites

Enemigos demoníacos con cuernos, contorno que late y el triple de vida. El color dice qué hacen: **naranja**, se parten en dos Foox al morir; **azul**, dejan charcos que frenan; **morado**, van mucho más rápido.

---

## Cómo mejora Kroker

### Dones del plano astral

Al acabar cada sueño aparecen dos personajes (tres desde el nivel 3 de Kroker). Cada uno da un tipo de mejora que cambia según el arma y sube hasta el nivel 3. Al elegir, te quedas a solas con él y te habla. Las palabras que hay que explicar (sangrado, suerte, parry...) salen resaltadas y tienen su tarjeta.

| Personaje | Quién es | Mejoras | Se desbloquea |
|---|---|---|---|
| **Svinho** | Futbolista brasileño | Rebotes: golpes que encadenan enemigos y una almohada que se lanza | Desde el principio |
| **Stolk** | El matón del colegio | Mucho más poder a cambio de vida máxima. Con cualquier arma, **Abusón** (más daño a los indefensos) y **Revancha** (persigue a quien te pega) | Desde el principio |
| **Silly** | Una hacker | Glitches: congelar, ralentizar o dejar vulnerables a los enemigos | Desde el principio |
| **Doc** | Un médico | Más vida máxima a cambio de otra estadística. Con cualquier arma, **Tiritas** (escudos con la cura sobrante) y **Segunda opinión** (cura de emergencia) | Desde el principio |
| **Mr. Ad** | Un humanoide cubierto de anuncios de chocolatinas | Más Realidad Fragmentada y una estadística que sube cuanta más tengas ahorrada | Llegar al Acto 2 |
| **El Pinche** | El aprendiz de El Chef | Sangrado o quemadura, según el arma | Llegar al Acto 3 |
| **Magnus** | Un magnate tras su escritorio | **Inversiones**: le pagas ◆, te sube estadísticas y te pone un objetivo; si lo cumples te las quedas y te devuelve más, si no, lo pierdes todo | Superar el Acto 3 |
| **SuperK** | El superhéroe de los cómics de Kroker | Te ayuda en persona: puñetazo al más fuerte, para golpes, **láser** que arrasa una fila y deja el suelo ardiendo, o lanza enemigos a los agujeros | Derrotar a la habitación despierta en pesadilla tumbando los tres muebles |
| **Lil Key** | Cantante de dembow de barrio | Música: pone a bailar a los enemigos o los atrae con su canto | Encontrar sus gafas de sol en una taquilla del colegio |
| **D. Lyps** | Director de cine que habla en clave | Cine: enemigos que actúan de tu parte, una **toma 2** si caes o sueños más cortos | Llegar al sueño 20 |
| **Luna** | Astronauta que habla por una radio que solo pita | Gravedad: enemigos que flotan y caen donde estén, o pozos gravitatorios que los tragan | Tirar 150 enemigos por agujeros, sumando partidas |

Stolk y Doc se compensan demasiado bien, así que si llevas a uno y no al otro, el otro sale bastante menos.

![El plano de los dones](docs/screenshots/plano-astral.jpg)

### Mejoras dúo

Hay **12 mejoras dúo**, cada una de dos personajes y con un arma concreta (solo cuenta el arma principal). Se desbloquean para siempre con **amistad 3 con los dos**, y salen en el plano astral cuando en esa partida tienes las mejoras de los dos con esa arma **al máximo** (para Magnus cuenta haber ganado 2 tratos).

| Dúo | Arma | Mejora |
|---|---|---|
| Svinho y Silly | Botas | **Regate binario**: lo que lanzas rebota en uno más y congela |
| Stolk y Doc | Bate | **Receta de matón**: Stolk no cuesta vida, Doc no baja el daño y cada baja cura 1 |
| SuperK y Lil Key | Escudo | **Concierto benéfico**: SuperK para más golpes y cada parada pone a bailar a los de alrededor |
| Mr. Ad y D. Lyps | Portátil | **Pausa publicitaria**: un anuncio gigante que paraliza a los enemigos y da ◆ |
| Mr. Ad y El Pinche | Collar de druida | **Cadena alimentaria**: el buitre remata antes a los que sangran y suelta ◆ |
| El Pinche y Magnus | Libro | **Franquicia**: los quemados sueltan ◆ y pasan el fuego |
| Svinho y SuperK | Pelota | **Chilena de héroe**: cada 6 toques, SuperK remata de chilena |
| Svinho y Lil Key | Yoyó | **Freestyle**: cada tirón arrastra a dos más, que se quedan bailando |
| Svinho y Luna | Bate | **Gol en órbita**: los que flotan salen disparados como un balón |
| Silly y D. Lyps | Aspiradora | **Doble digital**: lo que aspiras sale escaneado como un doble que lucha por ti |
| Stolk y Magnus | Pistola de dedos | **Cobro con intereses**: críticos más frecuentes y fuertes que cobran ◆ |
| Doc y Lil Key | Oso de peluche | **Musicoterapia**: cada enemigo que baila te cura |

### Legendarias y combos

- **Mejoras legendarias:** si un personaje no tiene dúo con tu arma (o es la segunda arma), con **amistad 5** puede ofrecerte un **nivel 4 legendario** de su mejora cuando ya la tienes al 3.
- **Combos:** 12 parejas de mejoras que funcionan especialmente bien juntas. El plano astral avisa con «Completa un combo» y la pausa y el diario los listan. Uno, **Estallido de píxeles** (Silly + Svinho), tiene efecto propio: los enemigos glitcheados estallan al morir en cadena. Mientras la partida no tenga ningún combo, si un personaje completaría uno, sale seguro entre los que te ofrecen.

### Amistad

La amistad con cada personaje se guarda entre partidas y llega al nivel 5.

- **Propina:** desde la segunda vez que coges un don de alguien puedes darle propina con ◆ (una por personaje y partida).
- **Dones mejores:** cada nivel mejora sus dones un 6 % (hasta un 30 %).
- **Conversaciones:** cada nivel trae algo nuevo que contar.
- **Desbloqueos:** amistad 4 con Svinho, Silly y Doc desbloquea la pelota, el portátil y las botas.
- **Charo:** su amistad da cambios gratis del mostrador, ofertas a mitad de precio y más huecos.
- **Magnus:** con más amistad sus tratos devuelven más.

### Niveles y estadísticas

Los enemigos sueltan **trozos de estrella**, más cuanto más duros son. Al acabar el sueño eliges, por cada nivel subido, 1 de 3 mejoras de estadística de rareza común, poco común, rara, épica o legendaria. Con 2 de suerte puedes cambiar las tres opciones.

Las estadísticas son ataque, defensa, velocidad, velocidad de ataque, alcance, recuperación de salud, robo de salud, suerte y parry.

- **Defensa, recuperación y robo de salud rinden menos cuanto más tienes:** la defensa nunca quita más de la mitad del golpe y entre recuperación y robo no se cura más de 0,5 de vida por segundo.
- **Suerte:** rarezas más altas, más consumibles y más probabilidad de que vuelva un personaje que ya te dio un don.
- **Parry:** probabilidad de esquivar un golpe; Kroker chasquea los dedos y el atacante y hasta 3 de alrededor caen fulminados (a los jefes solo les hace daño). Nunca pasa del 20 % (30 % con el Guardián).

**Consumibles:** a veces cae un **vaso de leche** (cura), una **almohada** (para el siguiente golpe) o un **despertador** (congela a todos).

### Agujeros

Tirar a un enemigo por un agujero lo elimina aunque le quede vida (a los jefes no), y todas las armas pueden hacerlo:

- **Golpe fuerte:** cada pocos golpes, uno lanza lejos al enemigo. Unos puntitos bajo Kroker cuentan cuánto falta (dorados: el siguiente es fuerte). Bate, peluche, pelota, botas y collar: cada 3; pistola, portátil y libro: cada 5. La almohada ya empuja de por sí, la aspiradora tira a los que tienen poca vida y el yoyó usa su tirón.
- **Caídas en cadena:** tirar a otro antes de 3 s sube la cadena y da trozos de estrella extra (hasta 5).
- **Caen al sueño de abajo:** lo que tiras cae del cielo un rato después sobre el grupo más apretado de enemigos y los aplasta.
- **Tutorial:** la primera vez que hay un agujero, unos Foox se ponen entre Kroker y el agujero, que brilla con el cartel *¡Empújalos al agujero!*.

### Vida y estados

Bajo la vida se ven los estados alterados (sangrado, quemado, paralizado, mal olor, hackeado...). La hitbox de Kroker es solo el cuerpo, no la cabeza. Con menos de un 30 % de vida se oye su corazón y los bordes de la pantalla laten en rojo.

---

## El plano astral

Es adonde lleva **Jugar** y adonde vuelves al acabar cada partida, al estilo de Hades: un archipiélago de islas flotantes unidas por puentes de piedras. Al principio está casi vacío; la isla de cada personaje aparece cuando Kroker lo conoce, con un trozo de su mundo y él haciendo lo suyo (Svinho chuta a portería, Stolk levanta pesas, Silly rueda entre monitores, Doc examina un pie gigante, Charo teje, Luna vigila su base lunar...). Al acercarte hablas con ellos con la **F**: lore y conversaciones según la amistad.

![El cruce de los sueños](docs/screenshots/lobby.jpg)

- **La fuente de estrellas**, en el centro: abre la ventana para empezar a soñar (dificultad, fiebre, sueño del día y Modo Dios). Junto a ella flota el **Gato Siniestro**, el consejero, que te da consejos en orden de tutorial y comenta tu última partida; durante los sueños se asoma por una esquina cuando hay algo nuevo que contar.
- **El armario:** la tienda de pijamas, con un maniquí por pijama, un espejo que te refleja y los colores de maestría.
- **El tatami:** un muñeco de pruebas para probar el arma, con el daño por segundo.
- **El museo:** una estatua de piedra por cada enemigo que has visto, con su ficha escrita con la voz de Kroker. Los que no has visto están tapados con una sábana.
- **El álbum de pegatinas**, en un atril junto a la fuente.
- **Visitas:** con amistad 3, a veces un personaje va a ver a otro y puedes escuchar su charla.
- **Práctica de agujeros:** en la isla de Luna hay un marciano hinchable para practicar empujones a los cráteres.

![El tatami](docs/screenshots/tatami.jpg)

![El museo](docs/screenshots/bestiario.jpg)

![Magnus en su despacho](docs/screenshots/magnus.jpg)

---

## Modos y progreso

- **Dificultad Pesadilla:** se desbloquea al superar el Acto 1. Enemigos con más vida y daño, más élites, y los tres muebles del primer jefe a la vez.
- **Fiebre:** se desbloquea al superar el Acto 1. Hay 8 pactos opcionales que ponen el sueño más difícil y suben la temperatura de Kroker: *Multitud*, *Prisas*, *Mala leche*, *Cristal*, *Sequía*, *Titanes*, *Kiosco cerrado* y *Una sola mano*. Cada grado da un 8 % más de trozos de estrella. Se guarda la fiebre más alta con la que superas un acto con cada pijama.
- **Sueño del día:** la fecha decide el pijama, los pactos y la semilla de cada sueño. Se guarda el mejor sueño alcanzado ese día.
- **Logros:** 43; algunos pegan un dibujo infantil nuevo en la pared de la habitación.
- **Álbum de pegatinas:** 34 pegatinas (12 combos, 12 dúos y 10 legendarias). Las que faltan salen en gris con una pista. Tiene además la sección **Páginas**: 10 páginas perdidas del diario que cuentan la vida de Kroker despierto y cambian un poco el final.
- **Maestría de los pijamas:** cada pijama tiene tres objetivos (llegar al sueño 10, tirar muchos enemigos y uno propio de su estilo). Cada uno desbloquea un color nuevo del pijama.
- **Diario del sueño:** al despertar, una hoja del diario de Kroker con cuántos sueños soñó, a cuántos tumbó, qué le despertó, las mejoras que llevaba, cuánto tiempo pasó peleando y una frase del personaje que más le ayudó. La pantalla de resultados añade el daño de cada arma y los récords.
- **Racha:** cada baja sin dejar pasar más de 2,2 s sube la racha del HUD, con rótulos a los 10, 25, 50, 100 y 200. Es solo visual.
- **Créditos:** desde el menú principal, y solos la primera vez que despiertas del sueño 20, con el reparto que ya conoces.
- **Menú principal:** muestra la versión del juego y tiene **Borrar partida** (hay que pulsarlo tres veces) y **Desbloquear todo** (dos veces).

---

## Música y sonido

Toda la música está escrita en código y suena con instrumentos sampleados (el banco libre **GeneralUser GS**) con un toque retro de consola de 16 bits. Va siempre por delante de los efectos, que son suaves y no se amontonan.

| Tema | Dónde suena | Cómo suena |
|---|---|---|
| Menú | Menú principal | Nana de arpa y kalimba, con cuerdas y caja de música |
| Plano astral | El archipiélago | Acordes que flotan, kalimba lejana y coro muy suave |
| Cuarto | Acto 1 | Lenta y un poco rara: arpa, marimba, celesta, cuerdas, coro lejano y escobillas |
| Salón | Acto 2 | Vals de caja de música con el tic-tac del reloj |
| Colegio | Acto 3 | Xilófono, flauta dulce de clase de música, palmas y el timbre |
| Metrópolis | Acto 4 | Paseo con bajo que camina, en **una versión por estética**: synthwave, steampunk, queso (fiesta alpina), Aero, solarpunk, dieselpunk (big band) y brutalista |
| Noir | Sueño 20 | Jazz de madrugada con contrabajo, piano y escobillas |
| La habitación despierta | Jefe del Acto 1 | Timbales, pizzicato y trompas |
| El Chef | Jefe del Acto 2 | Cocina con prisa, con sonidos de plancha, cuchillos y cacerolas a ritmo |
| El Ovni | Jefe del Acto 3 | Ciencia ficción de los 50 con theremín |
| Evil Ad | Jefe final | Su jingle de anuncio retorcido sobre órgano, taikos, coro y campanas |
| Créditos | Créditos | La nana del menú hecha caja de música |
| Un tema por personaje | Su isla | Bossa nova (Svinho), medio tiempo chulesco (Stolk), chiptune (Silly), consulta tranquila (Doc), jingle de juguetes (Mr. Ad), tarantela (Pinche), vals de abuela (Charo), jazz de despacho (Magnus), fanfarria (SuperK), dembow (Lil Key), jazz raro (D. Lyps) y vals espacial (Luna) |

- **Los jefes** tienen una forma épica de 32 compases: pulso, subida con redobles, pico con coro, platillos y metales, un respiro, segunda vuelta, pico final y un redoble que cae en el golpe del principio.
- **Los bucles** están pensados para que la vuelta al principio sea gradual, sin cortes.
- **En el plano astral** la música cambia al entrar en cada isla, y cada personaje tiene su **leitmotiv** al hablar con él y al elegir su don. Cuando SuperK, Lil Key, D. Lyps o Mr. Ad aparecen en un sueño a ayudarte, el suyo suena por debajo de la música.
- **Ambiente:** debajo de la música, cada escenario tiene su fondo (grillos y tic-tac en el cuarto, reloj y chimenea en el salón, fluorescentes en el colegio, tráfico en la ciudad, lluvia en el sueño 20).
- **La música se deforma** cuanto más hondo en el acto (coro, phaser, tambaleo) y suena apagada en la pausa.

---

## Accesibilidad

En *Ajustes → Accesibilidad*, por apartados:

**Visión**

- **Texto grande.**
- **Alto contraste:** apaga el escenario y pone un aro claro a los pies de Kroker y uno de aviso a los de cada enemigo.
- **Modo daltónico:** avisos en amarillo y un símbolo sobre cada élite.
- **Filtro de color:** corrige toda la pantalla para protanopia, deuteranopia o tritanopia.
- **Reducir destellos:** fogonazos, glitches y fundidos a blanco suavizados.
- **Temblor de pantalla:** su fuerza; a 0 quita también las micro-pausas.
- **Números de daño.**

**Sonido y vibración**

- **Sonido en mono.**
- **Vibración del mando.**

**Ayudas al jugar**

- **Velocidad de los sueños:** del 50 al 100 %.
- **Daño que recibe Kroker:** del 25 al 100 %.
- **Moverse manteniendo el clic:** Kroker va hacia el puntero, para jugar con una mano.
- **Los anuncios de Evil Ad se cierran solos:** sin tener que pulsar el botón que piden.
- **Consejos la primera vez:** el Gato Siniestro te explica lo nuevo la primera vez que pasa.

---
---

# Desarrollo

## Estructura del proyecto

```
scenes/             escenas principales (menú, partida, plano astral, ajustes)
scripts/autoload/   I18n (textos), Settings, GameState (reglas), Progress (guardado y logros),
                    Audio, SceneFade (transiciones), PerfOverlay (contador F3) y SteamHook
scripts/data/       datos para equilibrar: run_data (oleadas, pijamas, subidas de nivel),
                    upgrade_data (mejoras, dúos, combos), shop_data (kiosco, tratos de Magnus),
                    upgrade_text, fever_daily (pactos y sueño del día), mastery, cat_advice
scripts/rules/      reglas sacadas de GameState: kiosk_rules y magnus_deals
scripts/game/       la partida: run.gd con run_spawner, run_bosses, run_events, run_kiosk y
                    run_cinematics; salas, Kroker, enemigos, armas, ayudantes, HUD y efectos
scripts/game/city/  piezas de la Metrópolis (edificios, carteles, decorados, ambiente...)
scripts/ui/         menús, logros, subida de nivel, plano de los dones, kiosco, álbum, tarjetas
scripts/ui/hub/     el plano astral: islas, decorado vivo, retrato y diálogo
scripts/visual/     dibujo de sprites (Sprites, SpriteRects), Kroker, personajes y PixelView
assets/             sprites, audio, fuentes y shaders (generados por tools/)
addons/             licenses_export (exportación) y godot_mcp (solo para el editor)
tools/              generadores de arte, sonido, fuente e idiomas, y herramientas de prueba
docs/               capturas de este README y la lista de logros para Steam
```

## Dónde se equilibra

Casi todo está a la vista en un solo sitio:

| Qué | Dónde |
|---|---|
| Oleadas (duración, enemigos, chimenea, kiosco) | `RunData.WAVES` en `scripts/data/run_data.gd` |
| Pijamas y sus bonificaciones | `RunData.CHARACTERS` y `RunData.WEAPON_BONUS` |
| Estadísticas base y subidas de nivel | `GameState.BASE_STATS`, `RunData.BASE_LEVEL_STATS`, `RunData.STAT_STEPS` y `GameState.RARITY_WEIGHT` |
| Mejoras de los personajes por nivel | `UpgradeData.UPGRADE_VALUES` |
| Dúos y combos | `UpgradeData.DUOS`, `DUO_VALUES` y `COMBOS` |
| Kiosco y Realidad Fragmentada | `ShopData.WARES` y `GameState.REALITY_*` |
| Tratos de Magnus | `ShopData.INVEST_SIZES` y `INVEST_GOALS` |
| Dureza de los jefes | `GameState.BOSS_POWER` |
| Golpe fuerte y caídas en cadena | `GameState.HEAVY_EVERY`, `HEAVY_KNOCK` y `FALL_CHAIN_*` |
| Topes de defensa, curación y parry | `GameState.*_SOFT_CAP`, `SUSTAIN_*` y `PARRY_MAX` |
| Pactos de la fiebre | `GameState.PACTS` |
| Daño, alcance y recarga de cada arma | Las constantes al principio de `scripts/game/weapon_*.gd` |

## Arte y sonido

Todo se genera con los scripts de `tools/`; los resultados están en `assets/` y en el repositorio, así que no hace falta regenerarlos para jugar.

| Script | Qué genera | Necesita |
|---|---|---|
| `make_sprites.py` | Dibuja cada pieza en SVG, la rasteriza con Chromium y la reduce a pixel art. Crea `assets/sprites/*.png` y `scripts/visual/sprite_rects.gd`. Usa `ui_icons.py`, `hub_props.py` y `city.py` | Python 3, Pillow, Playwright con Chromium |
| `make_hub.py` | Las islas del plano astral y `scripts/visual/hub_layout.gd` | Python 3, numpy, Pillow |
| `make_city_map.py` | El plano de la Metrópolis (44 × 30 baldosas) | Python 3 |
| `make_font.py` / `make_font_zh.py` | La fuente pixel Dreampix y su apoyo para el chino | Python 3, Pillow |
| `make_audio.py` | Toda la música y los efectos (ver abajo) | Python 3, numpy, scipy, ffmpeg |
| `audio_themes.py` | Instrumentos sintetizados, temas de personajes, leitmotivs y efectos principales | lo mismo |
| `orchestra.py` | Temas escritos nota a nota (cuarto y los cuatro jefes), la mezcla retro y los bucles sin corte | `pip install tinysoundfont pedalboard` |
| `resample_themes.py` | Vuelve a tocar con instrumentos sampleados las notas de los demás temas, los leitmotivs, las sintonías y las versiones de la ciudad | lo mismo |
| `sfx_polish.py` | Acabado de los efectos: EQ, compresión suave, sala y toque retro | `pip install pedalboard` |
| `ambience.py` | Los fondos de ambiente en bucle | lo mismo que `make_audio.py` |

```bash
python3 tools/make_sprites.py                     # todos los sprites
python3 tools/make_sprites.py npc_charo nest_body # solo esos
python3 tools/make_hub.py                         # islas del plano astral
python3 tools/make_audio.py                       # toda la música y los efectos
python3 tools/make_audio.py fire reality          # solo esos sonidos
godot --headless --path . --import                # que Godot importe lo nuevo
```

En los `.wav` nuevos hay que poner `compress/mode=0` en su `.import` (y `edit/loop_mode=2` si hacen bucle); en los `.ogg` de música, `loop=true`.

### Cómo se hace la música

- **Notas en código, instrumentos de verdad.** `audio_themes.py` y `make_audio.py` escriben cada tema. `resample_themes.py` ejecuta esos generadores, apunta cada nota que tocan y la vuelve a tocar con el banco **GeneralUser GS** (S. Christian Collins, uso comercial permitido) mediante TinySoundFont. Cada voz se iguala al volumen que tenía, los bajos se suben de octava si quedan demasiado graves y se limitan para que no retumben. Lo que no son notas (silbatos, caja registradora, el 808, el theremín...) sigue sintetizado. El banco (`tools/GeneralUser-GS.sf2`, ~32 MB) no va en el repositorio: se descarga de github.com/mrbumpy409/GeneralUser-GS.
- **Forma.** Los temas de menos de 45 s se alargan con sus mismas notas: entrada ligera, tema completo, variación con otro instrumento y clímax, con transiciones graduales. Los jefes y el cuarto están escritos a mano en `orchestra.py`.
- **Mezcla retro.** Pedalboard: 26 kHz, 12 bits, eco corto tipo SNES, la melodía doblada muy bajito con onda cuadrada, compresión suave y −15,5 LUFS para todos los temas.
- **Bucles.** Se renderizan dos vueltas y se queda la segunda, con un fundido final hacia lo que suena justo antes del principio. El filtro de graves se aplica como si ya estuvieran en bucle, y si el principio y el final suenan muy distintos se igualan con rampas suaves.
- **Efectos.** Las sintonías se tocan con instrumentos del banco; el resto pasa por `sfx_polish.py`. Los golpes tienen varias tomas que se alternan.
- **Mezcla en el juego.** La música va a −4 dB; el bus de efectos lleva −5 dB de ganancia y deja hueco en los medios para las melodías; la música lleva algo de brillo. Cada sonido repetido tiene separación mínima, y lo que hacen los enemigos suena según su distancia a la cámara.

Si faltan `tinysoundfont`, `pedalboard` o el banco, `make_audio.py` deja la versión sintetizada.

## Idiomas

Los textos viven en `scripts/autoload/i18n.gd` (español e inglés) y `tools/i18n/<idioma>.json` (portugués, francés, catalán y chino). `tools/i18n_dump.gd` vuelca las claves a `tools/i18n/source.json`, y `tools/i18n_build.py` valida las traducciones (marcadores y etiquetas) y genera `scripts/autoload/lang/i18n_<idioma>.gd`; lo que falte cae al inglés. Si cambia `zh.json`, hay que regenerar la fuente china con `tools/make_font_zh.py` e importar. Glosario en `tools/i18n/GLOSSARY.md`. La primera vez, el juego arranca en el idioma del sistema si está disponible.

## Pruebas y herramientas de prueba

- **Revisión antes de subir cambios:** `tools/check.sh [ruta/al/godot]` carga todos los scripts y lanza la prueba de humo (`tools/smoke_test.gd`), que recorre menús, plano astral, entrenamiento y unos segundos de partida con cada pijama en los cuatro actos y los jefes, abriendo la pausa, los ajustes, una subida de nivel, el kiosco y el final del sueño. Sale con error si el motor registra alguno. Tarda unos dos minutos y usa un guardado aparte.
- **Bot de equilibrio:** `tools/balance_bot.gd` juega partidas enteras con cada pijama, acelerado y sin ventana, y guarda un informe (vida, nivel, ◆ y dónde muere). Sirve para comparar pijamas y cambios. Se añade como autoload temporal (`B="*res://tools/balance_bot.gd"`, sin subirlo) y se lanza con `godot --headless --path . --audio-driver Dummy -- --bot-runs=2`. Opciones: `--bot-weapons=bat,book`, `--bot-diff=nightmare`, `--bot-speed=12`, `--bot-immortal`, `--bot-max-depth=5` y `--bot-unlocked`.
- **Ritmo:** `tools/pace_test.gd` mide cuánto de una primera partida es combate y cuánto menús.
- **Modo Dios:** botón en la ventana de la fuente. Empezar en cualquier sueño (1–20), elegir segunda arma, mejoras y estadísticas. No se guarda. Teclas: **F** (Select) invulnerable, **N** acaba el sueño o el mueble, **K** borra enemigos y **L** sube de nivel.
- **Godot MCP:** `addons/godot_mcp` permite a Claude trabajar en el editor; solo funciona en el editor y se quita del juego al exportar.

## Rendimiento

- **Contador:** *Ajustes → Pantalla → Mostrar rendimiento* (o **F3**). Fotogramas por segundo, fotograma medio y peor del último medio segundo (el que delata los tirones), órdenes de dibujo, nodos, enemigos y efectos, con una gráfica por fotograma.
- **Colegio:** el pasillo solo se redibuja cuando cambia algo; lo que se mueve va en una capa aparte.
- **Ciudad:**
  - El suelo se dibuja con margen, agrupado por tipo (texturas, rectángulos, líneas, polígonos y luces) y solo se rehace al acercarse al borde.
  - Cada edificio se «hornea» la primera vez que se ve: lo que no cambia se pinta una vez en una imagen y en cada fotograma solo se dibuja lo animado. Pasan de 100–270 llamadas de dibujo a 5–45.
  - Las partículas del ambiente y las ondas de lluvia van en una llamada por tipo.
- **Efectos:** se dibujan en una capa a media resolución (`FXLayer`); los destellos de golpe usan siluetas blancas en vez de shaders, para que funcionen en cualquier equipo.

## Exportar

`export_presets.cfg` trae:

| Preset | Sale en |
|---|---|
| **Dreamed (Windows)**, el juego completo | `build/full/Dreamed.exe` |
| **Demo (Windows)** | `../Demo/Dreamed_DemoFinalWIN.exe` |
| **Demo (Linux)** | `../Demo/Dreamed_DemoFinalLinux.x86_64` |
| **Demo (macOS)** | `../Demo/Dreamed_DemoFinal_macOS.zip` |

Todos llevan el icono de Mr. Ad, la versión y el nombre en las propiedades del ejecutable. La primera vez: *Editor → Gestionar plantillas de exportación → Descargar e instalar* (las de la 4.7.2). Para publicar, desmarca «Exportar con depuración». Desde la terminal: `godot --headless --export-release "Demo (Windows)"`.

- **Demo:** se activa con la etiqueta `demo` (o *Ajustes del proyecto → dreamed/demo* para probarla en el editor). Quita el Modo Dios y sus teclas, deja solo «Desbloquear todo» y «Borrar partida» en el menú, pone «DEMO» junto a la versión y guarda en archivos aparte (`*_demo.cfg`).
- **Filtros:** dejan fuera `tools/`, `docs/` y los plugins de editor (`addons/godot_mcp`, `addons/licenses_export`); el resto de `addons/` (GodotSteam) sí entra.
- **Licencias:** `godot --headless --script tools/make_licenses.gd` genera `LICENSES.txt` (Godot y sus componentes, Noto Sans CJK y GeneralUser GS). Hay que regenerarlo al cambiar de versión de Godot. Va dentro del juego y el plugin `addons/licenses_export` lo copia junto al ejecutable. Los créditos muestran un resumen.
- **Guardado:** en Windows, `%APPDATA%\Godot\app_userdata\Dreamed` (`progress.cfg`, `settings.cfg` y `run.cfg`).

## Steam

La integración es opcional; sin ella el juego funciona igual.

1. **Instalar GodotSteam:** en el editor, pestaña Asset Store, *GodotSteam GDExtension 4.4+* (queda en `addons/godotsteam`). No hace falta activar nada más.
2. **App ID:** en `project.godot`, `dreamed/steam_app_id`. Con 0 no se usa Steam; para probar sin App ID propio vale 480 con Steam abierto.
3. **Logros en Steamworks:** `python3 tools/steam_achievements.py` genera `docs/steam_achievements.csv` con los 43 logros (nombre de API `ACH_` + id en mayúsculas, nombre y descripción en los seis idiomas).

`SteamHook` (autoload) abre Steam al arrancar y le pasa cada logro al conseguirlo, también los que ya tenías.

**Guardado en la nube:** sin código. En Steamworks, *Steam Cloud → Auto-Cloud*, raíz `WinAppDataRoaming`, subcarpeta `Godot/app_userdata/Dreamed`, patrón `*.cfg`. En Linux, raíz `LinuxXdgDataHome` con la misma subcarpeta.

---

## English summary

**Dreamed** is a Brotato-style survival roguelite with Hades-style upgrades, made in Godot 4.7 (tested on 4.7.2) and fully playable in **English, Spanish, Portuguese, French, Catalan and Simplified Chinese**, with keyboard, mouse or gamepad.

- **The story:** Kroker, a boy with glasses, falls asleep. Every wave is a dream inside the previous one, each stranger than the last, across **20 dreams in 4 acts**: his bedroom, the living room, an endless school hallway at dusk and a Metropolis whose look changes every dream (synthwave, steampunk, cheese, Aero, solarpunk, dieselpunk, brutalist).
- **Bosses:** the living furniture, **The Chef** (a grown-up Kroker who climbs out of the TV), **the UFO** and, in a noir retro-futuristic final dream, **Evil Ad**, the premium subscription of the advertising mascot Mr. Ad. Bosses have a time limit; beating them early gives a bonus level.
- **11 pajamas, 11 auto-attacking weapons:** bat, pillow shield, storybook, vacuum, finger gun, teddy bear, football, laptop turrets, steampunk boots, a druid collar that turns Kroker into a bear, panther or vulture, and a yo-yo. After the second boss you pick a second weapon of the other kind, with its own upgrades.
- **Holes:** push enemies into holes to kill them outright; every weapon has a heavy hit or a way to do it, chains give bonus star shards, and fallen enemies drop from the sky onto the dream below.
- **Upgrades:** after each dream, characters on the astral plane offer gifts: Svinho (bounces), Stolk (power for max health), Silly (glitches), Doc (max health for a trade-off), Mr. Ad (money), the Kitchen Boy (bleed and burn), Magnus (investments), SuperK (a superhero who helps in person), Lil Key (dembow that makes enemies dance), D. Lyps (cinema) and Luna (gravity). Friendship carries over between runs and unlocks **12 duo upgrades**, **legendary level 4s** and new pajamas. Star shards level Kroker up with stat boosts from common to legendary, including **parry**.
- **The astral plane hub:** floating islands that appear as you meet each character, a wardrobe of pajamas, a training mat, a museum of enemy statues and a sticker album. Karen the kiosk lady sells items for **Fragmented Reality**, and the Sinister Cat gives advice.
- **Modes and progress:** Nightmare difficulty, Fever pacts, a daily dream, 43 achievements, 34 stickers, pajama mastery colours and 10 lost diary pages.
- **Sound:** all music is written in code and played on sampled instruments with a 16-bit console touch, with a theme for every place, boss, city style and character.
- **Running it:** open `project.godot` and press **F5**. All sprites, sounds and the font are generated by the scripts in `tools/`.
