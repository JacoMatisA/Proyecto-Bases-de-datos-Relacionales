"""Dataset semilla bilingüe (EN/ES) para PlayScope (15 videojuegos, reseñas y 20 benchmarks)."""

DESARROLLADORAS = [
    ("Nintendo EPD", "Japón"),
    ("FromSoftware", "Japón"),
    ("Team Cherry", "Australia"),
    ("Capcom", "Japón"),
    ("Bloober Team", "Polonia"),
    ("ConcernedApe", "Estados Unidos"),
    ("Supergiant Games", "Estados Unidos"),
    ("CD Projekt Red", "Polonia"),
    ("Maddy Makes Games", "Canadá"),
    ("Valve", "Estados Unidos"),
    ("Unknown Worlds", "Estados Unidos"),
    ("Mobius Digital", "Estados Unidos"),
    ("Frictional Games", "Suecia"),
]

PLATAFORMAS = [
    ("PC", "Valve / Microsoft"),
    ("PS5", "Sony"),
    ("Nintendo Switch", "Nintendo"),
    ("Xbox Series X|S", "Microsoft"),
]

MODOS_JUEGO = [
    ("Un jugador", False, "Experiencia narrativa o de exploración diseñada para una sola persona."),
    ("Cooperativo en línea", True, "Permite colaborar en línea con otros jugadores para completar objetivos."),
    ("Multijugador PvP", True, "Enfrentamiento competitivo en línea entre jugadores."),
    ("Cooperativo local", False, "Juego cooperativo en la misma consola o PC, con o sin pantalla dividida."),
]

GENEROS = [
    ("Aventura", "Exploración de mundos extensos, resolución de acertijos y descubrimiento."),
    ("RPG", "Progresión de personaje, estadísticas, narrativa ramificada y decisiones."),
    ("Acción", "Combate dinámico centrado en reflejos, precisión y dominio mecánico."),
    ("Terror", "Atmósfera opresiva, tensión psicológica y supervivencia ante amenazas."),
    ("Metroidvania", "Mapas interconectados no lineales desbloqueados con nuevas habilidades."),
    ("Simulación", "Gestión de recursos, granjas, ecosistemas o sistemas cotidianos."),
    ("Roguelike", "Partidas repetibles con salas procedurales y progresión permanente."),
    ("Plataformas", "Superación de obstáculos de precisión mediante saltos y movimiento."),
    ("Puzles", "Resolución lógica de acertijos físicos, espaciales o narrativos."),
    ("Supervivencia", "Recolección de recursos, gestión de oxígeno, salud y entorno hostil."),
]

USUARIOS = [
    ("Juan David", "juan.guerrero64039@ucaldas.edu.co", "Activo"),
    ("Jacobo Matis", "jacobo.matis62721@ucaldas.edu.co", "Activo"),
    ("Camila Ríos", "camila.rios@playscope.dev", "Activo"),
    ("Mateo Salazar", "mateo.salazar@playscope.dev", "Activo"),
    ("Sofía Morales", "sofia.morales@playscope.dev", "Activo"),
]

JUEGOS = [
    {
        "titulo": "The Legend of Zelda: Breath of the Wild",
        "desarrolladora": "Nintendo EPD",
        "clasificacion_edad": "E10+",
        "horas_historia": 50.0,
        "horas_extras": 98.0,
        "horas_100": 189.0,
        "descripcion": "Aventura de mundo abierto en el reino en ruinas de Hyrule con libertad total de exploración, física emergente y santuarios de ingenio.",
        "idioma": "en",
        "fuente": "IGDB / RAWG",
        "contenido_texto": (
            "Step into a world of discovery, exploration, and adventure in The Legend of Zelda: Breath of the Wild. "
            "After a hundred-year slumber, Link awakens in a ruined Hyrule plagued by Calamity Ganon without his memories. "
            "Players can climb almost any cliff, glide across vast green valleys, and tackle the four Divine Beasts in any order. "
            "The open-world physics engine allows creative combat using fire, wind, electricity, and metallic objects. "
            "Weapons degrade over time, encouraging constant improvisation and scavenging across shrines and enemy camps. "
            "Cooking ingredients over campfires grants temperature resistance and stamina recovery needed to survive snowy peaks and volcanic regions."
        ),
        "imagen": ("assets/imagenes/zelda_botw.jpg", "Portada luminosa con bosque verde extenso y sol dorado sobre un paisaje natural de fantasía.", "Portada"),
        "generos": [("Aventura", True, 1, 1.00), ("Acción", False, 2, 0.80)],
        "plataformas": [("Nintendo Switch", 14.4, "2017-03-03", 59.99)],
        "modos": [("Un jugador", 1, False, False)],
        "personajes": [("Link", "Caballero hyliano que despierta tras cien años para salvar Hyrule.", "Protagonista", True)],
    },
    {
        "titulo": "Elden Ring",
        "desarrolladora": "FromSoftware",
        "clasificacion_edad": "M",
        "horas_historia": 59.0,
        "horas_extras": 100.0,
        "horas_100": 134.0,
        "descripcion": "RPG de acción y fantasía oscura en las Tierras Intermedias con combate exigente, jefes colosales y exploración abierta.",
        "idioma": "en",
        "fuente": "RAWG / Steam Web API",
        "contenido_texto": (
            "Elden Ring is a dark fantasy action RPG set in the Lands Between, co-created by Hidetaka Miyazaki and George R. R. Martin. "
            "Players take on the role of a Tarnished called by grace to mend the shattered Elden Ring and become Elden Lord. "
            "The seamless open world connects castles, underground rivers, and catacombs traversed on foot or aboard the spectral steed Torrent. "
            "Combat rewards careful stamina management, weapon arts known as Ashes of War, parrying, and spirit summons against colossal bosses. "
            "Cooperative summoning and competitive invasions integrate online multiplayer directly into the atmospheric progression."
        ),
        "imagen": ("assets/imagenes/elden_ring.jpg", "Carátula oscura con anillos dorados entrelazados brillando sobre un fondo sombrío de fantasía oscura.", "Portada"),
        "generos": [("RPG", True, 1, 1.00), ("Acción", False, 2, 0.90), ("Aventura", False, 3, 0.75)],
        "plataformas": [
            ("PC", 60.0, "2022-02-25", 59.99),
            ("PS5", 45.5, "2022-02-25", 59.99),
            ("Xbox Series X|S", 49.0, "2022-02-25", 59.99),
        ],
        "modos": [("Un jugador", 1, False, False), ("Cooperativo en línea", 3, False, False), ("Multijugador PvP", 4, False, False)],
        "personajes": [("Malenia", "Semidiosa invicta afectada por la Putrefacción Escarlata en el Árbol Hierático.", "Jefe", False)],
    },
    {
        "titulo": "Hollow Knight",
        "desarrolladora": "Team Cherry",
        "clasificacion_edad": "E10+",
        "horas_historia": 27.0,
        "horas_extras": 41.5,
        "horas_100": 64.0,
        "descripcion": "Metroidvania 2D dibujado a mano ambientado en el reino subterráneo en ruinas de Hallownest con combate preciso y atmósfera melancólica.",
        "idioma": "es",
        "fuente": "Steam Web API",
        "contenido_texto": (
            "Hollow Knight es una aventura clásica de acción y exploración en 2D ambientada en el vasto reino subterráneo de Hallownest. "
            "El jugador encarna a un silencioso caballero insecto que desciende por cavernas antiguas, ciudades olvidadas y páramos fúngicos infestados por una plaga luminosa. "
            "El sistema de combate se basa en ataques precisos con el aguijón, hechizos alimentados por alma y amuletos personalizables que modifican radicalmente el estilo de juego. "
            "La banda sonora melancólica de piano y cuerdas compuesta por Christopher Larkin refuerza el misterio y la soledad de cada bioma interconectado. "
            "Aunque recuerda a los juegos clásicos de exploración como Zelda por su sentido del descubrimiento, exige gran dominio en jefes opcionales y plataformas."
        ),
        "imagen": ("assets/imagenes/hollow_knight.jpg", "Arte azul nocturno con una luna pálida iluminando picos oscuros de una caverna subterránea.", "Portada"),
        "generos": [("Metroidvania", True, 1, 1.00), ("Aventura", False, 2, 0.85), ("Acción", False, 3, 0.80)],
        "plataformas": [
            ("PC", 9.0, "2017-02-24", 14.99),
            ("Nintendo Switch", 5.3, "2018-06-12", 14.99),
            ("PS5", 7.8, "2018-09-25", 14.99),
        ],
        "modos": [("Un jugador", 1, False, False)],
        "personajes": [("El Caballero", "Recipiente silencioso que explora Hallownest armado con un aguijón.", "Protagonista", True)],
    },
    {
        "titulo": "Resident Evil 2 Remake",
        "desarrolladora": "Capcom",
        "clasificacion_edad": "M",
        "horas_historia": 8.5,
        "horas_extras": 15.0,
        "horas_100": 35.0,
        "descripcion": "Survival horror intenso en la comisaría infestada de Raccoon City con gestión estricta de munición y persecución implacable.",
        "idioma": "es",
        "fuente": "Steam Web API",
        "contenido_texto": (
            "Resident Evil 2 Remake reimagina el clásico de terror y supervivencia durante el brote zombi de Raccoon City en septiembre de 1998. "
            "Leon S. Kennedy y Claire Redfield quedan atrapados en una comisaría laberíntica donde deben resolver acertijos de llaves y gestionar cada bala y hierba curativa. "
            "La campaña principal dura menos de diez horas, manteniendo una tensión constante gracias a los pasillos oscuros, los Lickers ciegos y la persecución incansable de Mr. X. "
            "El motor RE Engine ofrece iluminación fotorrealista y un rendimiento sobresaliente en PC incluso en tarjetas gráficas de gama media."
        ),
        "imagen": ("assets/imagenes/re2_remake.jpg", "Composición oscura de terror con marco rojo carmesí y un punto rojo intenso sobre fondo negro.", "Portada"),
        "generos": [("Terror", True, 1, 1.00), ("Acción", False, 2, 0.75), ("Supervivencia", False, 3, 0.85)],
        "plataformas": [
            ("PC", 26.0, "2019-01-25", 19.99),
            ("PS5", 24.5, "2022-06-13", 24.99),
            ("Xbox Series X|S", 25.0, "2022-06-13", 24.99),
        ],
        "modos": [("Un jugador", 1, False, False)],
        "personajes": [("Leon S. Kennedy", "Oficial novato de policía en su primer día durante el brote de Raccoon City.", "Protagonista", True)],
    },
    {
        "titulo": "Silent Hill 2",
        "desarrolladora": "Bloober Team",
        "clasificacion_edad": "M",
        "horas_historia": 16.0,
        "horas_extras": 19.5,
        "horas_100": 32.0,
        "descripcion": "Terror psicológico envuelto en niebla donde James Sunderland busca a su esposa fallecida en un pueblo que refleja su culpa.",
        "idioma": "en",
        "fuente": "IGDB / Steam Web API",
        "contenido_texto": (
            "Silent Hill 2 is a landmark psychological horror experience centered on James Sunderland, who travels to the fog-shrouded town of Silent Hill after receiving a letter from his late wife Mary. "
            "Unlike action-heavy horror titles, the game emphasizes oppressive atmosphere, unsettling sound design, and symbolic creatures such as Pyramid Head. "
            "Players explore abandoned apartments, Brookhaven Hospital, and the Historical Society while solving cryptic environmental puzzles. "
            "Multiple endings react subtly to how James treats his health, his companions, and personal mementos throughout the story."
        ),
        "imagen": ("assets/imagenes/silent_hill_2.jpg", "Pasillo grisáceo envuelto en niebla densa y monocromática con atmósfera de terror psicológico.", "Portada"),
        "generos": [("Terror", True, 1, 1.00), ("Aventura", False, 2, 0.70), ("Puzles", False, 3, 0.65)],
        "plataformas": [
            ("PC", 50.0, "2024-10-08", 69.99),
            ("PS5", 50.5, "2024-10-08", 69.99),
        ],
        "modos": [("Un jugador", 1, False, False)],
        "personajes": [("James Sunderland", "Viudo atormentado que viaja a Silent Hill tras recibir una carta imposible.", "Protagonista", True)],
    },
    {
        "titulo": "Stardew Valley",
        "desarrolladora": "ConcernedApe",
        "clasificacion_edad": "E10+",
        "horas_historia": 53.0,
        "horas_extras": 95.0,
        "horas_100": 165.0,
        "descripcion": "Simulador de granja y vida rural en Pueblo Pelícano con agricultura, minería, relaciones vecinales y cooperativo.",
        "idioma": "es",
        "fuente": "Steam Web API",
        "contenido_texto": (
            "Stardew Valley invita al jugador a abandonar el estrés corporativo para heredar la vieja granja de su abuelo en Pueblo Pelícano. "
            "Puedes cultivar cosechas estacionales, criar animales, pescar en ríos y explorar minas llenas de minerales y monstruos. "
            "El juego incluye un sistema profundo de relaciones sociales con festivales, amistades y matrimonios junto a decenas de aldeanos con historias propias. "
            "Permite partidas cooperativas tanto en línea como en pantalla dividida local, con requisitos técnicos mínimos y menos de un gigabyte de espacio."
        ),
        "imagen": ("assets/imagenes/stardew_valley.jpg", "Granja rural soleada con granero rojo, pradera verde brillante y cielo azul despejado.", "Portada"),
        "generos": [("Simulación", True, 1, 1.00), ("RPG", False, 2, 0.75)],
        "plataformas": [
            ("PC", 0.5, "2016-02-26", 14.99),
            ("Nintendo Switch", 1.6, "2017-10-05", 14.99),
            ("PS5", 1.5, "2016-12-13", 14.99),
        ],
        "modos": [
            ("Un jugador", 1, False, False),
            ("Cooperativo en línea", 4, False, False),
            ("Cooperativo local", 4, True, False),
        ],
        "personajes": [("Abigail", "Habitante de Pueblo Pelícano aficionada a la aventura, la espada y los videojuegos.", "Secundario", False)],
    },
    {
        "titulo": "Hades",
        "desarrolladora": "Supergiant Games",
        "clasificacion_edad": "T",
        "horas_historia": 22.5,
        "horas_extras": 48.0,
        "horas_100": 95.0,
        "descripcion": "Roguelike de acción trepidante ambientado en el inframundo griego con bendiciones de los dioses olímpicos y narrativa reactiva.",
        "idioma": "en",
        "fuente": "RAWG / Steam Web API",
        "contenido_texto": (
            "Hades is a fast-paced roguelike dungeon crawler where you play as Zagreus, the immortal Prince of the Underworld attempting to escape his father's realm. "
            "Each escape attempt combines six distinct Infernal Arms with hundreds of Olympian Boons from Zeus, Athena, Poseidon, and Artemis to create explosive synergies. "
            "Death is woven directly into the narrative: returning to the House of Hades unlocks thousands of voiced dialogues, character arcs, and permanent upgrades. "
            "Its crisp isometric combat and electrifying rock soundtrack make it highly replayable on both PC and portable consoles."
        ),
        "imagen": ("assets/imagenes/hades.jpg", "Llamas anaranjadas intensas elevándose contra un fondo rojo oscuro del inframundo mitológico.", "Portada"),
        "generos": [("Roguelike", True, 1, 1.00), ("Acción", False, 2, 0.95), ("RPG", False, 3, 0.70)],
        "plataformas": [
            ("PC", 15.0, "2020-09-17", 24.99),
            ("Nintendo Switch", 11.4, "2020-09-17", 24.99),
            ("PS5", 11.2, "2021-08-13", 24.99),
        ],
        "modos": [("Un jugador", 1, False, False)],
        "personajes": [("Zagreus", "Príncipe del Inframundo decidido a escapar hacia la superficie del Olimpo.", "Protagonista", True)],
    },
    {
        "titulo": "The Witcher 3: Wild Hunt",
        "desarrolladora": "CD Projekt Red",
        "clasificacion_edad": "M",
        "horas_historia": 51.5,
        "horas_extras": 103.0,
        "horas_100": 173.0,
        "descripcion": "RPG narrativo de fantasía oscura en mundo abierto protagonizado por el brujo cazador de monstruos Geralt de Rivia.",
        "idioma": "es",
        "fuente": "Steam Web API / IGDB",
        "contenido_texto": (
            "The Witcher 3: Wild Hunt es un RPG de mundo abierto centrado en Geralt de Rivia, un brujo mercenario que busca a su hija adoptiva Ciri mientras la Cacería Salvaje arrasa el Continente. "
            "El juego destaca por misiones secundarias moralmente ambiguas donde cada decisión altera el destino de reinos enteros como Velen, Novigrado y las islas Skellige. "
            "El combate combina espadas de acero y plata, señales mágicas, aceites alquímicos y pociones preparadas tras investigar el bestiario de cada criatura. "
            "Su ambientación medieval eslava y su extensa banda sonora folclórica lo consolidan como referente del rol narrativo."
        ),
        "imagen": ("assets/imagenes/witcher_3.jpg", "Espada medieval plateada vertical con empuñadura roja sobre fondo gris metálico oscuro.", "Portada"),
        "generos": [("RPG", True, 1, 1.00), ("Aventura", False, 2, 0.90), ("Acción", False, 3, 0.80)],
        "plataformas": [
            ("PC", 50.0, "2015-05-19", 29.99),
            ("PS5", 52.0, "2022-12-14", 39.99),
            ("Nintendo Switch", 31.5, "2019-10-15", 39.99),
        ],
        "modos": [("Un jugador", 1, False, False)],
        "personajes": [("Geralt de Rivia", "Brujo mutado de la Escuela del Lobo experto en cazar monstruos.", "Protagonista", True)],
    },
    {
        "titulo": "Cyberpunk 2077",
        "desarrolladora": "CD Projekt Red",
        "clasificacion_edad": "M",
        "horas_historia": 26.0,
        "horas_extras": 62.0,
        "horas_100": 105.0,
        "descripcion": "RPG de acción en primera persona ambientado en la metrópoli futurista de Night City repleta de implantes cibernéticos y megacorporaciones.",
        "idioma": "en",
        "fuente": "RAWG / Steam Web API",
        "contenido_texto": (
            "Cyberpunk 2077 is an open-world action RPG set in Night City, a neon-drenched megalopolis obsessed with power, cybernetic body modification, and corporate control. "
            "Playing as the mercenary V, you become entangled with a malfunctioning biochip carrying the digital engram of rockstar rebel Johnny Silverhand. "
            "Players customize builds around netrunning quickhacks, katana reflexes, stealth, or heavy firepower across dense vertical districts. "
            "Following major post-launch patches and the 2.0 overhaul, police systems, skill trees, and vehicle combat were completely rebuilt."
        ),
        "imagen": ("assets/imagenes/cyberpunk_2077.jpg", "Rascacielos futuristas iluminados con neón cian y ventanas amarillas en una ciudad nocturna cyberpunk.", "Portada"),
        "generos": [("RPG", True, 1, 1.00), ("Acción", False, 2, 0.90)],
        "plataformas": [
            ("PC", 70.0, "2020-12-10", 29.99),
            ("PS5", 64.0, "2022-02-15", 49.99),
            ("Xbox Series X|S", 66.0, "2022-02-15", 49.99),
        ],
        "modos": [("Un jugador", 1, False, False)],
        "personajes": [("Johnny Silverhand", "Rebelde cibernético y músico cuya conciencia digital habita el biochip de V.", "Coprotagonista", False)],
    },
    {
        "titulo": "Celeste",
        "desarrolladora": "Maddy Makes Games",
        "clasificacion_edad": "E10+",
        "horas_historia": 8.0,
        "horas_extras": 13.0,
        "horas_100": 38.0,
        "descripcion": "Juego de plataformas de precisión sobre escalar una montaña nevada mientras la protagonista enfrenta su ansiedad interior.",
        "idioma": "es",
        "fuente": "Steam Web API",
        "contenido_texto": (
            "Celeste es un desafiante juego de plataformas 2D en el que Madeline intenta escalar la cima de la montaña Celeste mientras afronta sus miedos y episodios de ansiedad. "
            "Con controles sencillos de salto, escalada y un impulso aéreo direccional, cada pantalla actúa como un rompecabezas de precisión con reaparición instantánea. "
            "Su historia emotiva y su banda sonora sintetizada de Lena Raine acompañan una curva de dificultad justa, complementada con un modo de asistencia accesible para cualquier jugador."
        ),
        "imagen": ("assets/imagenes/celeste.jpg", "Montaña alta con cumbre blanca nevada bajo un cielo nocturno violeta y azul.", "Portada"),
        "generos": [("Plataformas", True, 1, 1.00), ("Aventura", False, 2, 0.65)],
        "plataformas": [
            ("PC", 1.2, "2018-01-25", 19.99),
            ("Nintendo Switch", 1.5, "2018-01-25", 19.99),
        ],
        "modos": [("Un jugador", 1, False, False)],
        "personajes": [("Madeline", "Joven determinada que escala la montaña Celeste para superar su ansiedad.", "Protagonista", True)],
    },
    {
        "titulo": "Portal 2",
        "desarrolladora": "Valve",
        "clasificacion_edad": "E10+",
        "horas_historia": 8.5,
        "horas_extras": 13.5,
        "horas_100": 22.0,
        "descripcion": "Aventura de puzles en primera persona con física de portales espaciales, humor ácido y campaña cooperativa dedicada.",
        "idioma": "en",
        "fuente": "Steam Web API / IGDB",
        "contenido_texto": (
            "Portal 2 expands the acclaimed first-person puzzle formula inside the decaying Aperture Science Enrichment Center. "
            "Armed with the Handheld Portal Device, Chell manipulates momentum, propulsion gels, excursion funnels, and light bridges to outsmart the sarcastic AI GLaDOS and Wheatley. "
            "Alongside a sharply written solo campaign under nine hours, Portal 2 features an independent two-player cooperative campaign with cross-platform play and split-screen support."
        ),
        "imagen": ("assets/imagenes/portal_2.jpg", "Dos óvalos luminosos azul y naranja flotando sobre un fondo limpio de laboratorio blanco.", "Portada"),
        "generos": [("Puzles", True, 1, 1.00), ("Aventura", False, 2, 0.75)],
        "plataformas": [
            ("PC", 8.0, "2011-04-19", 9.99),
            ("Nintendo Switch", 7.5, "2022-06-28", 19.99),
        ],
        "modos": [
            ("Un jugador", 1, False, False),
            ("Cooperativo en línea", 2, False, True),
            ("Cooperativo local", 2, True, False),
        ],
        "personajes": [("GLaDOS", "Inteligencia artificial sarcástica que gobierna las cámaras de pruebas de Aperture Science.", "Antagonista", False)],
    },
    {
        "titulo": "Subnautica",
        "desarrolladora": "Unknown Worlds",
        "clasificacion_edad": "E10+",
        "horas_historia": 30.0,
        "horas_extras": 45.0,
        "horas_100": 62.0,
        "descripcion": "Supervivencia y exploración submarina en un planeta oceánico alienígena con biomas abisales y construcción de bases.",
        "idioma": "en",
        "fuente": "RAWG / Steam Web API",
        "contenido_texto": (
            "Subnautica drops players onto the alien ocean planet 4546B after the crash of the starship Aurora. "
            "Survival requires gathering minerals, managing oxygen and water, fabricating submersibles like the Seamoth and Cyclops, and building pressurized underwater habitats. "
            "As players descend from sunlit coral reefs into pitch-black volcanic caverns inhabited by massive Leviathans, the game blends serene exploration with intense thalassophobia."
        ),
        "imagen": ("assets/imagenes/subnautica.jpg", "Océano azul profundo submarino con burbujas ascendentes y un sumergible amarillo explorando.", "Portada"),
        "generos": [("Supervivencia", True, 1, 1.00), ("Aventura", False, 2, 0.85), ("Terror", False, 3, 0.55)],
        "plataformas": [
            ("PC", 20.0, "2018-01-23", 29.99),
            ("PS5", 14.0, "2021-05-14", 29.99),
            ("Nintendo Switch", 5.5, "2021-05-14", 29.99),
        ],
        "modos": [("Un jugador", 1, False, False)],
        "personajes": [("Ryley Robinson", "Único superviviente humano del accidente de la nave Aurora en el planeta 4546B.", "Protagonista", True)],
    },
    {
        "titulo": "Bloodborne",
        "desarrolladora": "FromSoftware",
        "clasificacion_edad": "M",
        "horas_historia": 33.5,
        "horas_extras": 50.0,
        "horas_100": 75.0,
        "descripcion": "RPG de acción gótico y horror cósmico en la ciudad maldita de Yharnam con combate agresivo y armas transformables.",
        "idioma": "es",
        "fuente": "IGDB",
        "contenido_texto": (
            "Bloodborne traslada la fórmula exigente de FromSoftware a la ciudad victoriana de Yharnam, azotada por una plaga que convierte a sus habitantes en bestias. "
            "A diferencia de otros juegos de rol defensivos, Bloodborne premia la agresividad mediante armas transformables, disparos de aturdimiento y el sistema de recuperación de salud al contraatacar. "
            "Conforme avanza la noche de la cacería, el horror gótico evoluciona hacia un terror cósmico lovecraftiano inolvidable, acompañado por una partitura orquestal coral imponente."
        ),
        "imagen": ("assets/imagenes/bloodborne.jpg", "Luna llena pálida sobre torres góticas afiladas en una noche oscura y púrpura.", "Portada"),
        "generos": [("RPG", True, 1, 1.00), ("Acción", False, 2, 0.95), ("Terror", False, 3, 0.75)],
        "plataformas": [("PS5", 36.5, "2015-03-24", 19.99)],
        "modos": [("Un jugador", 1, False, False), ("Cooperativo en línea", 3, False, False), ("Multijugador PvP", 5, False, False)],
        "personajes": [("El Cazador", "Forastero sometido al Sueño del Cazador para purgar la plaga de Yharnam.", "Protagonista", True)],
    },
    {
        "titulo": "Outer Wilds",
        "desarrolladora": "Mobius Digital",
        "clasificacion_edad": "E10+",
        "horas_historia": 17.0,
        "horas_extras": 22.0,
        "horas_100": 27.0,
        "descripcion": "Misterio espacial de exploración libre en un sistema solar atrapado en un bucle temporal de 22 minutos antes de una supernova.",
        "idioma": "en",
        "fuente": "RAWG / Steam Web API",
        "contenido_texto": (
            "Outer Wilds is an open-world mystery about a solar system trapped in an endless 22-minute time loop ending in a supernova. "
            "As a rookie astronaut of Outer Wilds Ventures, you pilot a wooden spaceship to investigate ancient Nomai ruins across dynamic planets that crumble, flood, or shift over time. "
            "There are no skill upgrades or combat stats: progression is purely knowledge-based, rewarding curiosity and deduction just like classic adventure exploration."
        ),
        "imagen": ("assets/imagenes/outer_wilds.jpg", "Cielo estrellado nocturno en el espacio con un pequeño planeta verde y una fogata naranja encendida.", "Portada"),
        "generos": [("Aventura", True, 1, 1.00), ("Puzles", False, 2, 0.90)],
        "plataformas": [
            ("PC", 8.0, "2019-05-28", 24.99),
            ("PS5", 9.5, "2022-09-15", 24.99),
            ("Nintendo Switch", 6.2, "2023-12-07", 24.99),
        ],
        "modos": [("Un jugador", 1, False, False)],
        "personajes": [("El Astronauta", "Explorador espacial recién graduado que descifra el bucle temporal de los Nomai.", "Protagonista", True)],
    },
    {
        "titulo": "Amnesia: The Dark Descent",
        "desarrolladora": "Frictional Games",
        "clasificacion_edad": "M",
        "horas_historia": 8.0,
        "horas_extras": 9.5,
        "horas_100": 12.0,
        "descripcion": "Terror de supervivencia en primera persona sin armas dentro del castillo Brennenburg gestionando luz y cordura.",
        "idioma": "es",
        "fuente": "Steam Web API",
        "contenido_texto": (
            "Amnesia: The Dark Descent es un referente del terror en primera persona ambientado en 1839 dentro del sombrío castillo prusiano de Brennenburg. "
            "Daniel despierta sin recuerdos y descubre una nota escrita por sí mismo donde se ordena descender a las cámaras internas para asesinar al barón Alexander. "
            "Sin posibilidad de combatir a las criaturas que acechan en las sombras, el jugador debe esconderse, interactuar físicamente con puertas y objetos y proteger su cordura usando un farol de aceite limitado. "
            "Su historia compacta de menos de nueve horas mantiene una sensación de vulnerabilidad constante."
        ),
        "imagen": ("assets/imagenes/amnesia_tdd.jpg", "Luz cálida y tenue de un farol dorado brillando en el centro de una oscuridad total.", "Portada"),
        "generos": [("Terror", True, 1, 1.00), ("Supervivencia", False, 2, 0.85), ("Puzles", False, 3, 0.65)],
        "plataformas": [
            ("PC", 3.0, "2010-09-08", 19.99),
            ("Nintendo Switch", 4.1, "2019-09-12", 29.99),
        ],
        "modos": [("Un jugador", 1, False, False)],
        "personajes": [("Daniel", "Joven británico aquejado de amnesia que intenta sobrevivir a los horrores de Brennenburg.", "Protagonista", True)],
    },
]

# Reseñas reales/realistas de comunidad (para vectorizar en embeddings_resenas)
RESENAS = [
    ("Juan David", "Elden Ring", 5, "Obra maestra de exploración y jefes exigentes. En PC tuvo algunos tirones de rendimiento al principio, pero tras los parches la experiencia y la banda sonora épica son inolvidables.", 112.5),
    ("Jacobo Matis", "Hollow Knight", 5, "La banda sonora melancólica de piano y violín en Ciudad de Lágrimas es de lo mejor de la década. La dificultad de los jefes opcionales es altísima pero siempre justa y gratificante.", 68.0),
    ("Camila Ríos", "Cyberpunk 2077", 4, "En su lanzamiento estaba lleno de bugs y mala optimización en PC, pero después de la actualización 2.0 corre fluido, la historia con Johnny Silverhand es emotiva y Night City se ve espectacular.", 74.0),
    ("Mateo Salazar", "Resident Evil 2 Remake", 5, "Excelente optimización en PC incluso con tarjetas viejas. Es corto, se termina en unas 8 horas, pero la tensión cuando te persigue Mr. X no te deja respirar.", 22.0),
    ("Sofía Morales", "Celeste", 5, "Historia profundamente emotiva sobre la ansiedad y la superación personal. La música sintetizada acompaña perfecto cada salto difícil y nunca se siente injusto.", 31.0),
    ("Juan David", "The Witcher 3: Wild Hunt", 5, "Las misiones secundarias tienen mejor guion que la campaña principal de otros RPG. La música folclórica eslava y el peso de las decisiones morales lo hacen imprescindible en PC.", 140.0),
    ("Jacobo Matis", "Portal 2", 5, "El humor de GLaDOS es brillante y la campaña cooperativa con crossplay y pantalla dividida es perfecta para jugar con un amigo en una tarde.", 18.5),
    ("Camila Ríos", "Stardew Valley", 5, "Relajante, adictivo y funciona en cualquier computador con menos de 1 GB de disco. Ideal para jugar en cooperativo local con pantalla dividida.", 195.0),
    ("Mateo Salazar", "Amnesia: The Dark Descent", 5, "Me hizo pasar verdadero pánico sin necesidad de armas. Una historia de terror psicológica corta de 8 horas con diseño sonoro escalofriante.", 9.5),
    ("Sofía Morales", "Outer Wilds", 5, "El mejor juego de exploración y descubrimiento desde Zelda. Su banda sonora acústica alrededor de la fogata y el misterio del bucle temporal me hicieron llorar al final.", 25.0),
    ("Juan David", "Hades", 5, "Combate rapidísimo, cero bugs y una curva de dificultad adictiva donde morir siempre avanza la historia con diálogos geniales.", 56.0),
    ("Jacobo Matis", "Silent Hill 2", 4, "Atmósfera opresiva magistral y diseño de sonido perturbador, aunque en PC exige bastante tarjeta gráfica y tiene pequeños bajones de fotogramas en zonas con niebla densa.", 19.0),
    ("Camila Ríos", "Subnautica", 5, "Increíble sensación de maravilla y terror marino al bajar a las profundidades abisales. Funciona muy bien en PC y construir bases submarinas es súper entretenido.", 48.0),
    ("Mateo Salazar", "Bloodborne", 5, "El combate agresivo y la música coral gótica son insuperables. Lástima que siga limitado a consolas PlayStation y no exista versión oficial para PC.", 82.0),
    ("Sofía Morales", "The Legend of Zelda: Breath of the Wild", 5, "Libertad absoluta para explorar, escalar montañas y resolver santuarios con física creativa. Un estándar de oro para cualquier aventura de mundo abierto.", 135.0),
]

FAVORITOS = [
    ("Juan David", "Elden Ring", "Completar todos los jefes opcionales en NG+"),
    ("Juan David", "The Witcher 3: Wild Hunt", "Rejugar expansiones en máxima dificultad"),
    ("Jacobo Matis", "Hollow Knight", "Intentar el Panteón de Hallownest"),
    ("Jacobo Matis", "Portal 2", "Repetir campaña cooperativa"),
    ("Camila Ríos", "Stardew Valley", "Granja cooperativa de fin de semana"),
    ("Mateo Salazar", "Resident Evil 2 Remake", "Sacar rango S+ en modo Hardcore"),
    ("Sofía Morales", "Outer Wilds", "Mejor final en un juego indie"),
]

RECOMENDACIONES = [
    ("Juan David", "Bloodborne", 0.945, "Alta afinidad por combate exigente de FromSoftware y fantasía oscura."),
    ("Jacobo Matis", "Outer Wilds", 0.910, "Afinidad por exploración no lineal y atmósfera melancólica similar a Hollow Knight."),
    ("Mateo Salazar", "Silent Hill 2", 0.895, "Preferencia demostrada por historias de terror psicológico y supervivencia."),
    ("Sofía Morales", "Hollow Knight", 0.920, "Gusto por música emotiva y exploración libre tipo Zelda y Outer Wilds."),
]

# 20 preguntas de benchmark (cubre texto-texto, hibrida, resenas y texto-imagen)
# Cada item incluye target_titles para generar automáticamente relevancia_ground_truth
PREGUNTAS_BENCHMARK = [
    ("¿Qué juegos de exploración en mundo abierto ofrecen libertad creativa para escalar, planear y resolver santuarios como Zelda?", "The Legend of Zelda: Breath of the Wild destaca por su mundo abierto libre en Hyrule con física emergente, planeo y santuarios; títulos como Outer Wilds y Hollow Knight comparten ese foco en el descubrimiento.", "texto-texto", "es", ["The Legend of Zelda: Breath of the Wild", "Outer Wilds", "Hollow Knight"]),
    ("¿Qué RPG de fantasía oscura fue cocreado por Hidetaka Miyazaki y George R. R. Martin?", "Elden Ring es el RPG de acción y fantasía oscura en las Tierras Intermedias cocreado por Hidetaka Miyazaki y George R. R. Martin.", "texto-texto", "es", ["Elden Ring"]),
    ("¿Qué juego indie 2D transcurre en un reino subterráneo de insectos llamado Hallownest?", "Hollow Knight es un Metroidvania 2D ambientado en el reino subterráneo de Hallownest.", "texto-texto", "es", ["Hollow Knight"]),
    ("¿En qué juego quedas atrapado en un bucle temporal espacial de 22 minutos antes de una supernova?", "Outer Wilds presenta un sistema solar atrapado en un bucle temporal de 22 minutos que termina en una supernova.", "texto-texto", "es", ["Outer Wilds"]),
    ("¿Qué juego de terror psicológico se desarrolla en un pueblo cubierto de niebla con James Sunderland buscando a su esposa?", "Silent Hill 2 sigue a James Sunderland en un pueblo envuelto en niebla tras recibir una carta de su esposa fallecida Mary.", "texto-texto", "es", ["Silent Hill 2"]),
    ("¿Qué juego roguelike de mitología griega permite escapar del inframundo usando bendiciones de los dioses olímpicos?", "Hades es un roguelike de acción donde Zagreus intenta escapar del Inframundo con bendiciones de dioses como Zeus, Atenea y Poseidón.", "texto-texto", "es", ["Hades"]),
    ("¿Cuál juego trata sobre una joven que escala una montaña mientras enfrenta su ansiedad?", "Celeste narra el ascenso de Madeline a la montaña Celeste mientras enfrenta sus miedos y ansiedad.", "texto-texto", "es", ["Celeste"]),
    ("¿Qué juego de supervivencia submarina ocurre en el planeta oceánico 4546B tras estrellarse la nave Aurora?", "Subnautica transcurre en el planeta oceánico alienígena 4546B tras el accidente de la nave Aurora.", "texto-texto", "es", ["Subnautica"]),
    ("¿Qué título me recomiendan si busco una historia de terror que dure menos de 10 horas en campaña principal?", "Resident Evil 2 Remake (8.5 horas) y Amnesia: The Dark Descent (8.0 horas) son juegos de terror cuya historia principal dura menos de 10 horas.", "hibrida", "es", ["Resident Evil 2 Remake", "Amnesia: The Dark Descent"]),
    ("¿Qué juegos similares a Zelda o de exploración están disponibles para PC con precio menor o igual a 30 dólares?", "Hollow Knight ($14.99), Outer Wilds ($24.99) y The Witcher 3: Wild Hunt ($29.99) ofrecen exploración destacada en PC por 30 USD o menos.", "hibrida", "es", ["Hollow Knight", "Outer Wilds", "The Witcher 3: Wild Hunt"]),
    ("¿Qué juegos cooperativos con pantalla dividida local existen por menos de 20 dólares en PC?", "Stardew Valley ($14.99) y Portal 2 ($9.99) admiten cooperativo local con pantalla dividida en PC por menos de 20 dólares.", "hibrida", "es", ["Stardew Valley", "Portal 2"]),
    ("¿Qué juego de puzles en PC admite crossplay en modo cooperativo y cuesta menos de 15 dólares?", "Portal 2 está disponible en PC por $9.99 y admite cooperativo en línea con crossplay.", "hibrida", "es", ["Portal 2"]),
    ("¿Qué RPG de mundo abierto disponible en PC cuesta menos de 35 dólares y tiene historia de más de 50 horas?", "The Witcher 3: Wild Hunt cuesta $29.99 en PC y su historia principal dura alrededor de 51.5 horas.", "hibrida", "es", ["The Witcher 3: Wild Hunt"]),
    ("¿Qué juegos de terror sin armas ocurren en un castillo del siglo XIX y pesan menos de 5 GB en PC?", "Amnesia: The Dark Descent pesa solo 3.0 GB en PC y se desarrolla sin combate armado dentro del castillo Brennenburg.", "hibrida", "es", ["Amnesia: The Dark Descent"]),
    ("¿Qué dice la comunidad sobre el rendimiento, bugs y optimización en PC de Cyberpunk 2077?", "Las reseñas indican que Cyberpunk 2077 tuvo bugs y mala optimización en su lanzamiento, pero tras la actualización 2.0 corre fluido en PC.", "resenas", "es", ["Cyberpunk 2077"]),
    ("¿En qué juegos las reseñas de los usuarios destacan una banda sonora melancólica o emotiva?", "Los jugadores elogian la banda sonora melancólica de piano y violín en Hollow Knight, la música acústica emotiva de Outer Wilds y la música sintetizada de Celeste.", "resenas", "es", ["Hollow Knight", "Outer Wilds", "Celeste"]),
    ("¿Qué opinan los jugadores sobre la optimización en PC de Resident Evil 2 Remake frente a Silent Hill 2?", "La comunidad destaca la excelente optimización de Resident Evil 2 Remake incluso en GPU modestas, mientras reporta mayores exigencias y bajones con niebla en Silent Hill 2.", "resenas", "es", ["Resident Evil 2 Remake", "Silent Hill 2"]),
    ("¿Qué portada muestra una ciudad nocturna futurista con edificios de neón azul y amarillo?", "Cyberpunk 2077 tiene una portada de rascacielos futuristas iluminados con neón cian y amarillo.", "texto-imagen", "es", ["Cyberpunk 2077"]),
    ("¿Qué carátula muestra una granja soleada con un granero rojo y pasto verde?", "Stardew Valley presenta una portada rural soleada con granero rojo y pradera verde.", "texto-imagen", "es", ["Stardew Valley"]),
    ("¿Qué portada muestra una escena submarina azul con burbujas y un submarino amarillo?", "Subnautica muestra un océano azul profundo con burbujas y un sumergible amarillo.", "texto-imagen", "es", ["Subnautica"]),
]
