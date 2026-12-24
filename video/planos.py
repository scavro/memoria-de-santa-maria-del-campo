"""Escaleta de imagen de Memoria de Santa María del Campo.

Posición = (fracción del ancho, fracción del margen horizontal,
fracción del margen vertical). Fundido en segundos, centrado en el corte.
El plano de 1507 entra y sale por corte directo, respetando sus 200 imágenes.
"""
# Inicio, motivo, cámara inicial, cámara final, transición entrante, referencia.
PLANOS = [
(0, 'perfil', (.995,.3,.03), (.913,.16,.045), 0, 'Vista de la Asunción desde las afueras'),
(7.60, 'torre', (.748,.435,.51), (.84,.49,.005), .96, 'La torre actual, de abajo arriba'),
(15.96, 'tejados', (.94,.08,.23), (.87,.945,.48), .76, 'Casco de Santa María y campos'),
(22.84, 'casas', (.78,.935,.30), (.86,.34,.71), 0, 'Madera y piedra en una fachada de la villa'),
(26.92, 'covarrubias', (.995,.50,.995), (.879,.36,.881), .8, 'Serrano, Cartulario de Covarrubias, p. 111'),
(37.12, 'plazuela', (.87,.32,.50), (.746,.84,.82), .68, 'Una puerta de la villa actual'),
(44.24, 'calle', (.982,.38,.3), (.79,.53,.58), 0, 'Una calle en cuesta'),
(50.40, 'arcos', (.84,.24,.0), (.97,.54,.42), .72, 'La iglesia y sus arcos'),
(56, 'arco', (.935,.46,.12), (.813,.25,.34), .72, 'Puerta de la Vega'),
(63.04, 'senda', (.81,.16,.74), (.97,.35,.57), 0, 'Una calle a la sombra'),
(69.32, 'costana', (.96,.63,.03), (.83,.14,.12), .56, 'Puerta de la Costana'),
(76.36, 'campos', (.787,.1,.20), (.89,.6,.22), 0, 'Tierras de cereal en el horizonte'),
(83, 'vista1507', None, None, 0, 'Recreación interpretativa de la villa en 1507'),
(91, 'claustro', (.85,.6,.23), (.716,.38,.56), 0, 'Piedra y sombra en el claustro'),
(97, 'boveda', (.827,.78,.28), (.99,.4,.42), .92, 'Bóveda de la iglesia de la Asunción'),
(103.84, 'madera', (.807,.74,.62), (.901,.06,.32), .84, 'Talla de la sillería del coro'),
(112, 'cordon-fachada', (.997,.36,.90), (.923,.42,.71), .76, 'Casa del Cordón'),
(116.56, 'cordon', (.75,.035,.01), (.824,.23,.49), 0, 'Detalle del cordón tallado'),
(122.56, 'cordon-fachada', (.719,.53,.19), (.936,.49,.12), .84, 'Escudo y fachada'),
(129.96, 'luz', (.966,.83,.68), (.814,.3,.96), .92, 'Interior de la parroquia de Santa María del Campo'),
(138.24, 'patio', (.818,.18,.17), (.951,.39,.0), .72, 'El patio de la iglesia de Santa María del Campo'),
(144.32, 'portico', (.806,.5,.89), (.907,.4,.32), .44, 'Desde el pórtico'),
(151.44, 'ventanas', (.93,.23,.58), (.808,.52,.33), 0, 'Vanos de la torre actual'),
(157.84, 'relieve', (.844,.07,.63), (.871,.95,.18), 0, 'Relieves de la torre'),
(162.6, 'campanas', (.817,.18,.47), (.977,.6,.41), .52, 'Campanario'),
(168, 'vegalado', (.933,.45,.26), (.80,.1,.44), .88, 'El arco de la Vega y la muralla'),
(176.40, 'sal', (.986,.14,.112), (.902,.57,.204), .6, 'Censo de la Sal, tomo II, p. 132'),
(186.40, 'floridablanca', (.875,.62,.795), (.788,.58,.762), .76, 'Censo de Floridablanca, cuadro 3, columna 902'),
(196, 'madoz', (.994,.22,.854), (.911,.25,.914), .72, 'Diccionario de Madoz, tomo V, p. 367'),
(206, 'gaceta', (.866,.284,.598), (.70,.45,.682), .6, 'Gaceta de Madrid, 4 de junio de 1931, p. 1182'),
(213, 'memoria', (.866,.48,.32), (.83,.44,.30), 1.2, 'Nombres de tres víctimas de la represión en Estépar'),
(224.76, '1956', None, None, 1.08, 'Vuelo Americano, serie B, 1956–1957'),
(232, 'pnoa', None, None, 2.64, 'Ortofoto del PNOA, mismo encuadre'),
(238.60, 'pueblo', (.826,.84,.98), (.979,.54,.804), .72, 'La torre entre las casas'),
(246.84, 'puente', (.895,.39,.8), (.806,.73,.34), .56, 'Puente sobre el Arlanza en Escuderos'),
(250.16, 'escuderos', (.878,.153,.42), (.988,.36,.49), 0, 'Ermita de la Virgen de Escuderos'),
(254.32, 'noche', (.995,.26,.04), (.905,.11,.02), 1.04, 'La iglesia al anochecer'),
(262, 'creditos', (.884,.55,.09), (.962,.57,.16), 1.12, 'Créditos y licencia de la adaptación visual')
]
FONDOS = {'memoria':'arcos','creditos':'noche'}
DOCUMENTOS = {'sal','covarrubias','floridablanca','madoz','gaceta'}
# Rectángulos del subrayado translúcido, en coordenadas 0…1 de la página
# recortada. Los tiempos son de aparición, trazo completo y fin de lectura.
SUBRAYADOS = {
    'covarrubias':[(.223,.540,.755,.596,28,30.50,36.98),
                    (.246,.374,.690,.411,32.10,34.06,36.98)],
    'sal':[(.071,.379,.935,.430,177.30,179.91,186.31)],
    'floridablanca':[(.367,.515,.657,.553,187.33,189,195.87),
                      (.37,.585,.654,.617,189.40,190.81,195.87)],
    'madoz':[(.038,.482,.754,.516,197.44,199.03,205.83),
             (.45,.524,.939,.559,199.80,201.06,205.83),
             (.04,.565,.500,.600,201.12,202.18,205.83)],
    'gaceta':[(.377,.491,.771,.533,206.90,209,212.88)]
}
# Texto en imagen. Se emplean los mismos valores al preparar el guion accesible.
# Tipo, entrada, salida, cabecera o datación, líneas principales.
ROTULOS = [
 ('titulo',.36,7.36,'Burgos',('Memoria de','Santa María','del Campo')),
 ('pie',27.50,36.59,'Cartulario de Covarrubias',('Documento LXV   ·   Edición de 1907',)),
 ('pie',37.64,43.89,'El solar de Juan Martín',('«ante la puerta de don Pero»',)),
 ('pie',63.32,68.98,'1 de septiembre de 1335',('Carta del obispo de Burgos',)),
 ('pie',70.08,75.99,'1352',('Becerro de las Behetrías',)),
 ('aviso',83,91,'Recreación interpretativa · 1507',()),
 ('pie',97.24,103.60,'15 de septiembre de 1507',('Toledo, Córdoba y Granada',)),
 ('pie',112.28,116.33,'Santa María del Campo',('Casa del Cordón',)),
 ('pie',130.30,137.94,'20 de septiembre de 1507',('Carta de Cisneros al cabildo',)),
 ('pie',144.94,151.05,'16 de diciembre de 1527',('El contrato de la torre',)),
 ('pie',159.16,166.96,'1534',('Un tercer cuerpo cuadrado',)),
 ('lectura',168.50,176.02,'2 de octubre de 1610',('El duque de Lerma compra','la jurisdicción de la villa.')),
 ('lectura',176.76,185.98,'1631   ·   Censo de la Sal',('370 vecinos, 1.299 personas.','Para repartir la sal también se contaba el ganado.')),
 ('lectura',186.78,195.58,'1787   ·   Censo de Floridablanca',('De los 1.203 habitantes,','237 aún no habían cumplido siete años.')),
 ('lectura',196.35,205.65,'1846   ·   Diccionario de Madoz',('Dos escuelas de primeras letras.','Al año se asignaban 2.000 reales al maestro y 500 a la maestra.')),
 ('pie',206.44,212.61,'Gaceta de Madrid',('Decreto de 3 de junio de 1931',)),
 ('memoria',213.36,224.36,'Estépar   ·   7 de octubre de 1936',
    ('Perfecto Francés García','Elcónides de la Torre Valdivielso','Estanislao Lara Díez')),
 ('aviso',225.12,230.45,'Vuelo Americano · 1956–1957',()),
 ('aviso',233.46,238.28,'Ortofoto actual · PNOA',()),
 ('pie',233.29,238.35,'Población de derecho   ·   INE',('1960, 1.290 habitantes   ·   1970, 900',)),
 ('pie',247.44,253.90,'24 de septiembre',('Virgen de Escuderos',))
]
