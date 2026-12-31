# Changelog

## 1.12.37.dev - 2026-12-31
- `Notificaciones / propagación`: se añadieron avisos para interfaces con evaluación de banda, con un umbral de W3 a W5 (por defecto W5). Se puede enviar otro aviso tras al menos 30 minutos de evaluación continua W2.
- `Mapa / estaciones y objetos`: el botón de mensaje indica la capacidad de mensajería mediante el color y sigue disponible cuando no está confirmada. El propietario del objeto, obtenido de la trama, aparece en la ventana emergente y en los detalles.

## 1.12.36.dev - 2026-12-31
- `Condiciones de banda / gráficos`: el selector del historial también controla la nube de tramas. Se eliminaron los textos y se simplificó la leyenda; las líneas muestran umbrales actuales y las tramas dependen de la retención.

## 1.12.35.dev - 2026-12-31
- `Condiciones de banda / gráfico`: los puntos por estación se sustituyeron por una nube temporal de tramas RF recibidas. Se conservan las líneas de umbral, se identifican posiciones históricas y distancias desconocidas, y se eliminó la lista desplegable.

## 1.12.34.dev - 2026-12-31
- `Condiciones de banda / gráficos`: el historial de propagación muestra siete días por defecto. Un nuevo gráfico muestra la distribución de distancias, la referencia P90 y los umbrales de distancia, con una lista de estaciones que distingue posiciones directas de las demás.

## 1.12.33.dev - 2026-12-31
- `Condiciones de banda / actualización`: con recepción directa por RF se mantiene una evaluación básica incluso sin una nueva posición; la interfaz indica datos limitados y W3–W5 siguen requiriendo posiciones confirmadas.

## 1.12.32.dev - 2026-12-31
- `Condiciones de banda`: se estabilizaron los umbrales de distancia mediante el historial de recepción directa y un suavizado diario. Se excluye la posición 0,0 y W3–W5 requieren estaciones confirmadas que se escuchan rara vez. Se conserva el historial y las nuevas posiciones directas se registran automáticamente tras actualizar.


## 1.12.31.dev - 2026-12-31
- `Consola SSH`: se añadió una consola de texto de solo lectura para root. Muestra el estado de los servicios, mensajes recientes, estaciones y tramas recibidas sin modificar datos. El instalador y el actualizador la instalan como `/opt/aprsbox/aprsboxcli`.

## 1.12.30.dev - 2026-12-01
- `Mapa / estaciones`: al pulsar un marcador se abre una ventana de información al estilo de APRSBoxlite con datos de la estación, estado de recepción y acciones para mensajes y detalles. Se mantienen la agrupación y la separación de marcadores superpuestos.

## 1.12.29.dev - 2026-10-17
- `Web / IPv6`: la interfaz HTTP y HTTPS escucha en IPv4 e IPv6 cuando IPv6 está disponible; en caso contrario, sigue usando IPv4. El cambio se aplica a instalaciones systemd/OpenRC y al contenedor Docker.
- `HTTPS / redirección`: el servicio del puerto 80 acepta conexiones IPv4 e IPv6 y conserva correctamente las direcciones IPv6 entre corchetes en la cabecera `Location`.

## 1.12.28.dev - 2026-10-15
- `Notificaciones / Telegram`: se añadió la casilla `Usar solo IPv4` para cada transporte. Está desactivada por defecto; al activarla, las pruebas y notificaciones usan IPv4 para evitar tiempos de espera por conexiones HTTPS defectuosas mediante IPv6. Se mantiene la verificación de certificados TLS.
- `Notificaciones / diagnóstico`: los errores de conexión muestran ahora la causa DNS/TLS o el límite de tiempo en lugar de solo `Request failed`; las URL y los tokens del bot se ocultan en los detalles del error.
- `Configuración`: la opción IPv4 se guarda en la base de datos y en las copias de configuración; la migración de bases existentes y la importación de copias antiguas conservan la selección de protocolo predeterminada.

## 1.12.27.dev - 2026-10-11
- `APRS-IS / reconexión`: el cliente se recupera tras un error de ejecución inesperado y un límite de tiempo al enviar el inicio de sesión evita que un socket bloqueado impida nuevos intentos.

## 1.12.26.dev - 2026-09-16
- `Estaciones / última actividad`: el tiempo relativo de actividad usa ahora el idioma activo de la interfaz, incluso tras la actualización automática de la tabla; la interfaz en inglés muestra valores como `Just now` y `12 minutes ago` en lugar de texto en polaco.

## 1.12.25.dev - 2026-09-15
- `Packet Routing / APRS-IS → RF`: al guardar, activar, eliminar o reordenar un flujo, ahora se recarga inmediatamente la instantánea de enrutamiento en el proceso separado `aprsbox-core`. Los cambios de indicativos y radio surten efecto sin reiniciar los servicios, en lugar de seguir usando una configuración vacía obsoleta.

## 1.12.24.dev - 2026-09-14
- `Condiciones de banda`: la referencia incluye todas las horas anteriores y W4–W5 requieren recepción directa confirmada, evitando que tramas aisladas o tráfico repetido por digipeaters eleven la evaluación.

## 1.12.23.dev - 2026-09-06
- `Objetos`: se añadió una lista compacta con carpetas desplegables, activación/desactivación rápida y un campo de grupo con autocompletado.
- `Boletines`: se añadieron carpetas equivalentes y un campo `Carpeta` independiente; el `Grupo APRS` del protocolo conserva su significado actual.

## 1.12.21.dev - 2026-09-05
- `Panel / carga estimada del canal APRS RF`: se añadió un gráfico independiente de tiempo de transmisión AX.25 estimado por interfaz RF. Usa el mismo rango temporal, buckets y zoom que los gráficos de actividad, muestra los estados diagnósticos `normal` (<20%), `busy` (20–<40%) y `congested` (≥40%), y deja claro que el resultado es una estimación del tráfico APRS decodificado, no una medición DCD ni de utilización física del canal.
- `Interfaces / tasa de bits RF`: las interfaces KISS serie y TCP usan la tasa de bits fija del módem RF de `1200 bit/s`, independiente de la velocidad UART. El tiempo de transmisión usa la longitud AX.25 raw cuando está disponible, incluye FCS, flags y una aproximación determinista de bit stuffing HDLC, y excluye el framing KISS y TXDELAY/preámbulo desconocidos. La tasa no se muestra intencionadamente en el formulario de interfaz; el historial incompleto se muestra como datos no disponibles, no como un cero falso.
- `Estadísticas / rendimiento`: el tiempo de transmisión se calcula únicamente en el agregador existente de buckets cerrados; las rutas RX, DigiFlow, RF TX y APRS-IS no cambian. No se ejecuta un backfill automático del historial de tráfico.

## 1.12.20.dev - 2026-09-04
- `Mapa / etiquetas de estaciones`: con zoom `10` o inferior, el mapa oculta los indicativos junto a los marcadores de estación, manteniendo los iconos APRS y los detalles al pasar el cursor. El umbral es un ajuste global editable mediante un campo compacto en Ajustes globales; el valor predeterminado es `10`.
- `Mapa / recorridos de estaciones`: los recorridos visibles simultáneamente reciben ahora colores distintos y de alto contraste de una paleta que evita los tonos predominantes de carreteras, agua y vegetación de los mapas habituales. Un recorrido conserva su color durante las actualizaciones.

## 1.12.19.dev - 2026-09-04
- `Panel / estado de la instalación`: el recuadro Rendimiento de APRSBox evalúa ahora la instalación en ejecución, no solo las últimas transmisiones DIGI. Funciona incluso con interfaces de radio inactivas y usa el tiempo de respuesta P95 de APRSBox de los últimos cinco minutos, la presión actual de las colas y los desbordamientos o tramas descartadas recientes. Los umbrales están ajustados para equipos pequeños: 46 ms obtiene 4/5 y 132–191 ms obtiene 3/5.
- `Instalador y actualizador`: `uvloop` y `httptools` son aceleradores opcionales que se instalan solo desde wheels ya compilados. La falta de un wheel compatible ya no bloquea la instalación ni la actualización; Uvicorn usa entonces `asyncio` y `h11` estándar sin compilar desde código fuente. Cuando faltan herramientas básicas del sistema, el actualizador las instala con `apt-get update` y `apt-get install`, o `apk add`, sin realizar una actualización completa del sistema.

## 1.12.17.dev - 2026-09-02
- `Packet Routing / RF TX / rendimiento`: el worker DIGI RF utiliza ahora el snapshot existente de la configuración de módems en lugar de leer SQLite para cada trama. Tras un envío correcto, el historial de tráfico se guarda de forma asíncrona fuera del camino crítico de TX, manteniendo la persistencia durante el cierre controlado y la gestión de errores. El mensaje de encolado de trama de DigiFlow pasa a `DEBUG` y el mantenimiento se ejecuta cada 5 minutos en vez de cada 30 segundos, reduciendo la contención de SQLite en CPU menos potentes.

## 1.12.15.dev - 2026-09-01
- `Versión estable`: los cambios de rendimiento de RX, DigiFlow y radar del ciclo de desarrollo actual se han trasladado al canal estable.
- `RX / rendimiento`: las operaciones pesadas de persistencia y proyección se separaron del camino realtime de DigiFlow y se trasladaron a una cola limitada y ordenada de efectos secundarios, con cierre controlado y métricas de latencia, desbordamiento y tiempos por etapa.
- `Radar / rendimiento`: el radar procesa ahora una única trama de posición ya analizada en un worker dedicado, en vez de reconstruir la lista completa de estaciones y volver a analizar el historial TNC2. Se conservan las reglas exact/wildcard, el cálculo de distancia, el estado de bloqueo de repeticiones y las notificaciones; también se añadieron métricas de la cola limitada y tiempos detallados por etapa.
- `Docker / multiarch`: `uvloop` y `httptools` siguen activados para las imágenes Linux `amd64` y `arm64`, pero son opcionales en el antiguo `arm/v7`; allí Uvicorn usa `asyncio` y `h11` estándar sin compilar esos paquetes desde código fuente. También se actualizaron las acciones de QEMU y Docker Build & Push.

## 1.12.13.dev - 2026-09-01
- `Packet Routing / diagnóstico`: las métricas de DigiFlow se separan por fuente e interfaz, cubren fases del worker y lag del event loop, y el routing usa configuración, rutas e identidades en caché en vez de lecturas SQLite por trama.
- `APRS-IS / uvloop`: los bytes pendientes tras un `drain()` correcto ya no se consideran un error de TX; se mantienen los controles de transporte cerrado y de errores reales de escritura/drain. Gracias a SQ5BUJ por los comentarios.
- `Instalador y actualizador`: `/opt/aprsbox/venv` instala `uvloop` y `httptools` desde `requirements.txt` y comprueba sus imports; tras un backup correcto, el actualizador conserva por defecto las cuatro copias más recientes de la base de datos.
- `Packet Routing / latencia`: se añadieron agregados ligeros en RAM para tiempos y profundidad de colas. El DIGI RF normal ya no usa `outbound_jobs` persistente y funciona con colas efímeras y un worker por interfaz, por lo que el TX gap o un TNC lento no bloquean otros TNC.
- `APRS-IS / TX`: el routing entrega las tramas sin bloqueo a una cola RAM limitada; un worker separado conserva la lógica existente de socket, `drain()` y reconexión. El desbordamiento descarta inmediatamente la trama con aviso y contador.
- `DigiFlow / trace`: el diagnóstico de cada paso se guarda fuera del camino realtime en lotes de hasta 50 eventos o cada 75 ms, usando una sola transacción. La limpieza del historial también se retiró del procesamiento de cada trama.

## 1.12.11 - 2026-08-31
- `Versión estable`: se mejoraron el rendimiento y la gestión de reglas de Packet Routing, se perfeccionaron la interfaz de Ajustes y las paletas de color, y las tramas DIGI y APRS-IS vencidas ahora se descartan en lugar de enviarse tras un retraso. El registro conserva la edad y el límite de una trama descartada para facilitar el diagnóstico de sobrecarga del backend o TNC.

## 1.12.10.dev - 2026-08-31
- `Packet Routing / protección contra tramas antiguas`: la cola de repetición DIGI conserva la hora de recepción original y descarta automáticamente antes de TX RF las tramas con más de 5 segundos; el viscous delay configurado es la única ampliación de ese límite. El mismo límite de `5 s + viscous delay` se aplica al uplink APRS-IS, incluida la comprobación final inmediatamente antes de escribir por TCP. Un trabajo descartado registra un `WARNING` y un motivo en la cola con la edad de la trama, el límite y la hora de recepción, facilitando el diagnóstico de retrasos del backend o TNC sobrecargados.

## 1.12.9.dev - 2026-08-30
- `Packet Routing / rendimiento`: el editor de reglas y las API del historial comparten ahora una sola conexión SQLite, evitan escrituras de mantenimiento de alertas durante las lecturas y ya no cargan dos veces la configuración del mapa ni el historial inicial al abrir la página.

## 1.12.8.dev - 2026-08-28
- `GUI / paletas de colores`: se añadieron 29 paletas variadas con versiones clara y oscura, incluidos conjuntos pastel, de terreno, retro y técnicos. La selección utiliza ahora una cuadrícula compacta y desplazable de muestras sin cambiar la forma de guardar el ajuste.
- `Ajustes / diseño`: una columna compacta a la derecha de Ajustes globales agrupa ahora Actualización de la aplicación, Identificación del dispositivo APRS y Copia de seguridad de la configuración. Se eliminaron del panel de identificación los datos repetidos sobre la disponibilidad y la hora de actualización de la caché local, y el aviso abreviado sobre el canal inestable se trasladó junto al selector.

## 1.12.7.dev - 2026-08-28
- `Objetos e ítems / lista`: se eliminaron los artefactos en forma de punto mostrados junto a los símbolos y los iconos de estado. Las celdas estrechas de iconos ahora usan un relleno ajustado y ya no aplican los puntos suspensivos destinados a recortar texto; el recorte de encabezados y otros valores largos permanece sin cambios.

## 1.12.6.dev - 2026-08-28
- `Condiciones de banda / estabilidad de la evaluación`: la referencia específica de cada hora se incorpora ahora de forma gradual solo después de reunir entre 7 y 14 muestras equivalentes, en lugar de sustituir todo el historial tras apenas tres horas. Se endurecieron los requisitos de W4 y, cuando la confianza del modelo es baja, el nivel máximo comunicado queda limitado a W2, W3 o W4, evitando falsas indicaciones de apertura fuerte con una referencia aún inmadura.

## 1.12.4 - 2026-08-28
- `Versión estable`: esta versión se centra en un uplink APRS-IS estricto y resistente a ráfagas, y en una recuperación más fiable de las conexiones KISS TCP nativas tras silencio RX. Con mala conectividad, APRSBox descarta deliberadamente las tramas antiguas en lugar de liberarlas posteriormente en ráfagas.
- `APRS-IS / actualidad estricta`: la transmisión APRS-IS ahora falla de forma cerrada ante congestión o mala conectividad. Las tramas con más de 5 segundos se descartan justo antes de escribir en el transporte y la cola compartida de routing queda limitada a 256 tramas.
- `APRS-IS / anti-ráfagas TCP`: las conexiones TCP en Linux usan `TCP_USER_TIMEOUT` de 3 segundos y keepalive agresivo. Un búfer de transporte ocupado aborta inmediatamente la conexión en vez de liberar posteriormente una ráfaga de tramas antiguas.
- `Interfaces / silencio RX`: el ajuste existente `RX Silence Reconnect Timeout (s)` ahora también cubre conexiones KISS TCP nativas. El timeout se mide desde cualquier byte recibido; al superarlo se cierra el socket y el bucle existente vuelve a conectarlo. `0` continúa desactivando el watchdog. La conexión TCP local del broker serie no inicia un segundo watchdog, por lo que el puerto serie conserva un único mecanismo compartido sobre el puerto físico.
- `Interfaces / GUI`: el mismo campo de timeout RX está disponible para SERIALL y TCP sin cambios de configuración ni de base de datos.
- `Pruebas`: se añadieron regresiones para tramas APRS-IS antiguas, la cola limitada, el aborto del transporte y el timeout de silencio KISS TCP reiniciado por cualquier byte recibido.

## 1.12 - 2026-08-27
- `Versión estable`: se mejoraron el mapa y los recorridos de estaciones con la separación de marcadores superpuestos y la actualización inmediata de la última trama. Se rediseñaron la evaluación y el diagnóstico de las condiciones de banda, se separaron los grupos RF y APRS-IS, se simplificó la gestión de interfaces y ayuda, y se aclaró la transmisión APRS-IS de mejor esfuerzo sin búfer ni reintentos de tramas.
- `Backend / rendimiento`: se eliminaron las consultas N+1 y las operaciones de E/S por registro, se agruparon las lecturas de ajustes y listas, se redujo la apertura de conexiones SQLite y se añadieron índices verificados mediante planes de consulta.

## 1.11.10.dev - 2026-08-26
- `Mapa / última trama`: el widget usa ahora el mismo flujo de tráfico en vivo que el scroller, por lo que muestra inmediatamente su entrada más reciente en vez de esperar a la actualización periódica de la lista de estaciones; los datos de QSY, distancia y comentario se completan desde el registro actual de la estación.
- `Condiciones de banda / datos de servicio`: se añadió bajo los datos del modelo un panel de diagnóstico que muestra la base de referencia aprendida, la mediana y el alcance P90 de las estaciones fijas, los umbrales automáticos de distancia y los contadores de estaciones, recepciones lejanas confirmadas, áreas geográficas y tramas RF de la muestra utilizada por la evaluación visible.

## 1.11.8.dev - 2026-08-26
- `APRS-IS / transmisión`: el uplink aplica ahora un contrato explícito de mejor esfuerzo, sin almacenar tramas en búfer ni reintentarlas. Un paquete solo se escribe mediante el transporte activo en ese momento; la ausencia de conexión, un transporte en cierre, un error de escritura o un timeout provoca un descarte inmediato, mientras que la reconexión solo procesa tramas nuevas y nunca reproduce las anteriores. El registro de routing distingue ahora `sent` de `drop` en lugar de describir una escritura directa como encolada.

## 1.11.7.dev - 2026-08-26
- `GUI / ayuda`: las ventanas de ayuda no son modales, permanecen abiertas al editar formularios y pueden arrastrarse por la pantalla.

## 1.11.6.dev - 2026-08-25
- `Condiciones de banda / modelo de alcance`: se rediseñó la evaluación W0–W5 para que cada receptor aprenda su alcance normal a partir de una distancia representativa por estación fija. Las recepciones lejanas excepcionales se filtran mediante mediana y MAD, y los umbrales de estaciones lejanas y muy lejanas se obtienen automáticamente de la huella RF local en lugar de observaciones aisladas.
- `Condiciones de banda / fiabilidad`: las tramas third-party ya no se consideran observaciones RF físicas, confirmar una estación distante exige ahora recibirla en al menos tres segmentos temporales y W3–W5 requieren indicios más claros y repetibles. También se hicieron más coherentes la base de referencia, la maduración de la confianza y los parámetros de ajuste del modelo.

## 1.11.5.dev - 2026-08-24
- `Mensajes / grupos`: los grupos de destino anteriores se dividieron en `Grupos RF` y `Grupos APRS-IS`; en el primer uso, la lista APRS-IS hereda los grupos RF y después puede configurarse de forma independiente. Los grupos APRS-IS se combinan automáticamente con los grupos de alarma habilitados en el filtro `g/...` de la conexión APRS-IS.
- `Mapa / fuentes y recorridos`: los iconos de estación usan ahora la última trama de posición cronológica de las fuentes visibles, de modo que cada marcador permanece al final de su recorrido correspondiente tanto con todas las fuentes activadas como tras seleccionar una sola interfaz. Un único punto visible sigue posicionando el icono sin dibujar una polilínea artificial, y las observaciones repetidas en la misma posición conservan la fuente y la marca de tiempo más recientes.

## 1.11.3.dev - 2026-08-21
- `Interfaces / acciones rápidas`: se añadió a la lista de interfaces un botón contextual para activar o desactivar, equivalente a la acción de las reglas de enrutamiento; el cambio de estado ya no requiere abrir el editor, actualiza únicamente el estado de actividad de la interfaz y utiliza el modal de progreso compartido con un mensaje de resultado localizado y gestión de errores.

## 1.11.2.dev - 2026-08-20
- `Mapa / separación de marcadores`: se incorporó localmente `OverlappingMarkerSpiderfier` y se añadió la separación opcional de marcadores individuales superpuestos con zoom alto, conservando los iconos APRS y los tooltips. En escritorio, pasar el ratón separa el grupo, un clic siempre abre los detalles de la estación elegida y salir del área ampliada del grupo lo vuelve a cerrar tras un breve retardo; en dispositivos táctiles se mantiene el flujo seguro de primer toque para separar y segundo toque para abrir detalles. El umbral se calcula respecto a `map.getMaxZoom()`, `Leaflet.markercluster` entrega los marcadores en el mismo zoom y la geometría considera el tamaño del conjunto de iconos.
- `Ajustes / mapa`: los Ajustes globales incluyen ahora un interruptor para separar marcadores, el número de niveles antes del zoom máximo (valor predeterminado `2`) y la distancia de superposición en píxeles (valor predeterminado `20`); los valores se validan, se guardan mediante los ajustes de la aplicación y se incluyen en las copias de configuración v2.

## 1.11 - 2026-08-20
- `Versión estable`: se integraron los cambios de `1.10.7.dev–1.10.16.dev`, entre ellos un mapa y una lista de estaciones mucho más rápidos gracias a la proyección persistente del estado, un Panel rediseñado con una evaluación más clara de la preparación de la estación, compatibilidad HTTPS completa para systemd y OpenRC, actualizaciones más seguras y diálogos, ayuda e iconos de GUI uniformes. Se amplió la compatibilidad de los mensajes APRS, las conversaciones se reorganizaron en una lista compacta con selección y eliminación múltiple, y la agrupación opcional de estaciones superpuestas en el mapa permanece desactivada de forma predeterminada.

## 1.10.16.dev - 2026-08-20
- `Mensajes APRS / lista de conversaciones`: la lista se rediseñó como registros compactos de una sola línea con columnas fijas para selección, indicativo, estado de recepción, estado de lectura y eliminación; el tiempo transcurrido desde la última trama pasó al tooltip de la fila y los indicadores usan ahora un conjunto uniforme de iconos Material Design.
- `Mensajes APRS / eliminación múltiple`: se añadieron casillas por conversación y una casilla común de tres estados en la cabecera de la lista, alineada sobre la columna de selección; la acción para eliminar lo seleccionado se sitúa sobre la columna de papeleras y borra las conversaciones elegidas junto con sus mensajes tras una única confirmación.
- `Mapa / agrupación de estaciones`: la agrupación de símbolos superpuestos en iconos azules con contador es ahora opcional; un nuevo interruptor global de Ajustes está desactivado de forma predeterminada, por lo que el mapa normalmente muestra iconos APRS individuales.

## 1.10.15.dev - 2026-08-16
- `Ajustes / HTTPS`: se añadió un panel para administrar `aprsbox.crt`, `aprsbox.key` y la cadena de CA opcional en `/opt/aprsbox/data/ssl`; la interfaz verifica el par certificado/clave, muestra el estado de los archivos, permite subirlos y eliminarlos de forma segura y descargar la cadena de CA. La generación de PKI local y la descarga de la CA raíz siguen desactivadas por ahora.
- `HTTPS / ejecución`: el selector guarda el estado HTTPS y reinicia los servicios; el modo HTTP escucha en el puerto `8000`, mientras que el modo HTTPS desactiva ese listener, inicia Uvicorn con TLS en `443` y ejecuta un servicio separado que redirige el puerto `80` a HTTPS con el estado `308`.
- `Instalador / actualizador`: se añadió compatibilidad con el redirector y las unidades Uvicorn para systemd y OpenRC, sustituyendo Gunicorn como ejecutor de web y core; también se corrigieron la migración de unidades, la entrega explícita del estado HTTPS, `CAP_NET_BIND_SERVICE` y las actualizaciones posteriores iniciadas desde la GUI.
- `HTTPS / fiabilidad y ayuda`: el reinicio final se ejecuta fuera del cgroup del servicio web y registra su finalización, las transiciones HTTP/HTTPS esperan la recuperación de los servicios y limpian estados de tareas antiguos, y el directorio SSL se corrige a `aprsbox:aprsbox` con modo `0750`; la ayuda localizada explica mDNS, SAN para nombres DNS y certificados emitidos para direcciones IP.

## 1.10.14.dev - 2026-08-16
- `GUI / alarmas`: la opción `Alarmas` de la barra lateral se oculta cuando `Activar alarmas APRS` está deshabilitado.

## 1.10.12.dev - 2026-08-15
- `Ajustes / diálogos`: los cuadros nativos del navegador `confirm` y `prompt` se sustituyeron por el modal compartido de APRSBox para la actualización de la aplicación, la importación de configuración, el mantenimiento de la base de datos, el reinicio de servicios y las operaciones del host; las confirmaciones `REBOOT` y `POWER OFF` exigen escribir la frase exacta, y la acción de cierre del modal de progreso solo aparece al finalizar la operación.
- `Ajustes / fuentes de mapas`: guardar y editar una fuente, cambiar el orden, seleccionar la fuente predeterminada, eliminar y limpiar la caché usan ahora el mismo modal asíncrono con indicador de progreso, mensaje de resultado localizado y gestión de errores que las demás acciones del sistema; la validación del formulario se conserva antes del envío.

## 1.10.11.dev - 2026-08-15
- `GUI / ayuda`: el modal compartido por todos los documentos de ayuda tiene ahora una barra de desplazamiento fina y visible, adaptada al tema activo; el desplazamiento permanece dentro del diálogo y no se propaga a la página situada detrás.
- `APRS / selección de símbolos`: las listas de símbolos de `Mi estación`, `Objetos / Elementos` y el filtro de iconos de `Packet Flow` muestran ahora, junto al icono y el código, la descripción oficial del índice de símbolos de aprs.fi; la descripción y la vista previa siguen la tabla primaria `/` o alternativa `\` seleccionada.
- `APRS / iconos modernos`: se corrigieron los símbolos dañados `/!` (comisaría de policía), `\!` (emergencia), `/q` y `\q` (variantes de cuadrícula), sustituyendo los archivos incorrectos —incluidos los que contenían una hoja completa— por las celdas adecuadas de las hojas de iconos originales.

## 1.10.10.dev - 2026-08-14
- `Packet Routing / guardado`: activar y desactivar reglas, así como guardar desde el editor, utiliza ahora el diálogo estándar de APRSBox con indicador de progreso, mensaje de resultado y gestión de errores sin recargar la página; tras guardar correctamente, el usuario vuelve a la lista correspondiente o a la regla editada.
- `GUI / ayuda`: todos los botones de ayuda usan ahora un icono ampliado un 50 % con un acento azul uniforme en el icono, el borde y el fondo, lo que permite reconocer inmediatamente los controles de ayuda en todas las vistas y paletas de colores.
- `Mapa / cuadrícula QTH`: se redujo el tamaño de las etiquetas de localizadores de cuatro caracteres en el nivel de zoom `6` para evitar que dominen o se solapen en la vista densa de la cuadrícula.

## 1.10.9.dev - 2026-08-14
- `Mensajes APRS / compatibilidad`: los mensajes entrantes, las confirmaciones `ack` y los rechazos `rej` admiten ahora identificadores alfanuméricos de 1 a 5 caracteres; un mensaje numerado retransmitido por el mismo remitente no se duplica aunque cambie su asignación de conversación, pero sigue recibiendo una nueva confirmación.

## 1.10.8.dev - 2026-08-14
- `Panel / preparación de la estación`: la evaluación ahora se basa en la conexión APRS-IS, el flujo `Local TX → APRS-IS`, una baliza definida y las rutas completas `RF → APRS-IS`, `APRS-IS → RF` y `RF → RF` para las interfaces activas; los estados usan iconos y la disponibilidad de interfaces activas se muestra en verde cuando está completa, amarillo oscuro cuando es parcial y rojo cuando es cero.
- `Panel / diseño`: se movió Preparación de la estación a la zona destacada junto al gráfico, se eliminaron la tarjeta de eventos importantes recientes y el resumen duplicado de interfaces/actividad RF, y el contenido restante se ajustó a la ventana actual; también se eliminó el contador global engañoso que omitía las interfaces desactivadas.
- `Panel / ayuda de configuración`: se sustituyó el enlace de configuración de la tarjeta por el icono de ayuda estándar integrado en la propia tarjeta y se añadió una guía accesible en cuatro idiomas con la secuencia `Interfaces → Mi estación → Packet Routing`, incluida la diferencia entre el flujo propio `Local TX → APRS-IS` y el uplink de tramas recibidas por RF. La actualización automática se pausa mientras la ayuda está abierta y vuelve a contar 30 segundos completos al cerrarla.
- `Ajustes / comprobación de versión`: `Comprobar versión` obtiene ahora el archivo `VERSION` de GitHub directamente mediante HTTPS, por lo que también funciona en la imagen Docker, donde no está instalado el programa `git`; para otras fuentes se conserva el mecanismo Git anterior como alternativa. La comparación ya no propone «actualizar» una compilación de desarrollo más reciente a una versión estable anterior.

## 1.10.7.dev - 2026-08-14
- `Mapa / backend de estaciones`: se añadió la proyección persistente `map_station_state`, actualizada al recibir o transmitir tramas APRS y reconstruible desde el historial; los endpoints del mapa ya no reconstruyen el estado volviendo a analizar `traffic_frames` (el TTFB medido de `stations-lite` bajó de unos `3,4 s` a unos `63 ms`).
- `Estaciones / actualización`: el mapa y la lista de estaciones leen la proyección preparada, mientras que el sondeo por revisión obtiene solo los registros modificados y las eliminaciones; el resumen RF tampoco recorre ya el historial.
- `Panel / rendimiento`: las estaciones escuchadas recientemente y el gráfico inicial reutilizan las proyecciones existentes, los KPI de tráfico se calculan con una sola consulta y las estaciones escuchadas no se vuelven a analizar desde `traffic_frames` cuando está disponible el búfer horario.

## 1.10.6 - 2026-08-13
- `Versión estable`: se integraron los cambios de las versiones `1.10.2.dev–1.10.5.dev`, que incluyen la copia de configuración v2 más segura, acciones y diálogos de GUI unificados, mejoras de desplazamiento y usabilidad, actualización automática de APRS Device Identification, la cuadrícula Maidenhead/QTH adaptada al tema y con precisión variable, la corrección de la repetición mundial del mapa y el diálogo estándar de confirmación de actualización de la aplicación.

## 1.10.5.dev - 2026-08-13
- `Ajustes / actualización de la aplicación`: se sustituyó la confirmación nativa del navegador mostrada antes de actualizar por el diálogo estándar de APRSBox usado en las demás acciones y en ambos temas de color; permite cancelar, usar Escape, pulsar el fondo y restaurar correctamente el foco.

## 1.10.4.dev - 2026-08-13
- `Mapa / localizador QTH Maidenhead`: se añadió una capa opcional de cuadrícula de localizadores con un interruptor de visibilidad persistente; el detalle cambia con el zoom desde campos de 2 caracteres, pasando por localizadores de 4 y 6 caracteres, hasta cuadrados extendidos de 8 caracteres.
- `Mapa / cuadrícula QTH / legibilidad`: las etiquetas se centran dentro de los límites reales de cada celda en la proyección Web Mercator, ajustan dinámicamente su tamaño y usan colores, contornos y líneas de cuadrícula específicos y contrastados para los temas claro y oscuro.
- `Mapa / repetición del mundo`: las vistas guardadas y las órdenes de centrado normalizan la longitud al intervalo `-180…180°`, mientras que `worldCopyJump` evita permanecer en una copia adyacente del mundo sin marcadores, recorridos ni círculos de cobertura.

## 1.10.3.dev - 2026-08-09
- `GUI / acciones y diálogos`: se unificaron el guardado, el envío y la eliminación en Interfaces, Mi estación, WX, Notificaciones, Objetos y Boletines mediante confirmaciones, diálogos con indicador de progreso y mensajes de resultado comunes.
- `Notificaciones / Packet Routing`: los formularios conservan la posición del bloque editado; el editor de flujos mantiene las acciones en la columna de pasos actuales, ajusta el área de trabajo a su contenido y desplaza de forma independiente el catálogo de filtros y reglas.
- `GUI / desplazamiento y mapa`: se añadieron barras de desplazamiento discretas y adaptadas al tema en el catálogo de routing, las conversaciones, el Monitor de tráfico y el scroller del mapa; al pulsar una estación del scroller, el mapa se centra en ella.
- `APRS Device Identification`: al abrir Ajustes, la base de datos se actualiza silenciosamente en segundo plano si nunca se actualizó o si la última actualización correcta tiene más de 30 días; los fallos aplican una espera de 24 horas antes de reintentar.
- `Ajustes / ergonomía`: las acciones, la edición de fuentes de mapa y las recargas posteriores al guardado conservan el panel activo y la posición de desplazamiento en vez de volver al inicio de la página.

## 1.10.2.dev - 2026-08-08
- `Copia de configuración v2`: se amplió el alcance de la exportación y se añadió una importación segura que conserva las referencias de ejecución; los archivos v1 no son compatibles.

## 1.10 - 2026-08-06
- `Versión estable`: se integraron los cambios de las versiones `1.9.1.dev–1.9.8.dev`, que incluyen alertas APRS y meteorológicas, un nuevo Dashboard, mejoras en las condiciones de banda, APRS-IS y GUI reorganizados, ayuda ampliada, filtros de estaciones y una gestión más segura de las actualizaciones y tareas del sistema.

## 1.9.8.dev - 2026-08-05
- `Ajustes / tareas del sistema`: la actualización de la aplicación, el reinicio de servicios, el reinicio del host y el apagado del host pasan explícitamente a sus scripts el identificador de la tarea y la ruta de la base de datos a través del límite de privilegios, manteniendo el estado y el progreso en el mismo registro incluso cuando se usa `sudo`.
- `Ajustes / recuperación de tareas`: la supervisión del estado detecta tareas huérfanas de actualización o reinicio que permanecen bloqueadas durante el arranque después de que su proceso se haya detenido; las marca como fallidas y recomienda comprobar la versión instalada antes de volver a intentarlo.

## 1.9.7.dev - 2026-08-04
- `Estaciones / filtros`: se añadió una barra compacta de tarjetas en una sola fila, con iconos y tooltips, incluido el filtro `Escuchadas directamente` para estaciones recibidas por RF sin un salto de repetidor consumido.
- `Ajustes / actualización de la aplicación`: el modal muestra ahora la fase real y el porcentaje de progreso, mantiene el seguimiento durante el reinicio del servicio web y solo finaliza con un estado terminal del proceso, no cuando el endpoint de salud vuelve a responder.

## 1.9.6.dev - 2026-08-01
- `Ajustes / Ayuda`: se añadió ayuda Markdown específica para 8 paneles en EN/DE/PL/ES/TLH y se simplificó la interfaz eliminando descripciones repetidas.
- `Ayuda / renderer`: se añadió la apertura segura de enlaces externos desde los documentos de ayuda.
- `Alertas / ayuda`: se añadieron guías enlazadas y basadas en fuentes para CAWF y NWS-WARN en EN/DE/PL/ES/TLH, con formato de tramas, fragmentación, UGC, mapa, ciclo de vida, umbrales y límites de confianza.

## 1.9.5.dev - 2026-07-31
- `Condiciones de banda / GUI y runtime`: la pestaña se oculta y la recopilación y el procesamiento de datos se desactivan cuando ninguna interfaz RF activa tiene habilitada la evaluación de banda; las demás estadísticas de radio siguen funcionando sin cambios.
- `Alertas / formatos`: se añadieron la recepción y el procesamiento de alertas meteorológicas en los formatos `CAWF` y `NWS-WARN`.
- `Alertas / Polonia / áreas administrativas`: se añadieron los límites de los distritos polacos (`powiat`) y el mapeo de identificadores de áreas de aviso para que las alertas puedan mostrar sus zonas correspondientes en el mapa.
- `Mapa / rendimiento / carga inicial`: las áreas de alerta se cargan por separado después de los datos principales del mapa, mientras que los iconos y los indicativos de las estaciones aparecen progresivamente en lotes priorizados; así los mosaicos no permanecen mucho tiempo sin marcadores y el mapa conserva su capacidad de respuesta.

## 1.9.4.dev - 2026-07-29
- `GUI / textos`: se revisaron todas las pantallas principales y se eliminaron descripciones de sección redundantes, instrucciones repetidas y ayudas obvias; se conservaron los estados, requisitos de formato, validación y advertencias de seguridad de RF o administración.
- `Dashboard / estación`: se eliminaron de la tarjeta principal de la estación la descripción de recepción y la fecha de la última actividad RF, y se redujeron su altura y espaciado.

## 1.9.3.dev - 2026-07-29
- `Interfaces / APRS-IS`: se eliminó la entrada de navegación separada `Ajustes iGATE`; servidor, puerto, login, passcode, filtro y diagnóstico de conexión están ahora directamente en el formulario de la interfaz `APRS-IS (RX/TX)`, mientras que la URL antigua redirige a esa interfaz.
- `Interfaces / formulario`: el editor usa ahora una sección común estable y paneles dedicados para SERIALL, TCP, OpenWebRX MQTT y APRS-IS, evitando que los campos cambien inesperadamente de columna u orden al cambiar el tipo de conexión.
- `Interfaces / APRS-IS / GUI`: la conexión APRS-IS se describe ahora correctamente como RX/TX; el interruptor `Activar conexión APRS-IS` controla todo el transporte compartido y la columna TX muestra el flow activo `TX APRS-IS` en lugar de un bloqueo TNC engañoso.
- `Interfaces / APRS-IS / runtime`: desactivar la conexión detiene ahora tanto la recepción como la transmisión APRS-IS; también se ocultan correctamente los campos exclusivos de TNC físicos.
- `Packet Routing / APRS-IS`: el origen y el destino APRS-IS solo están disponibles después de definir una interfaz APRSIS, y la validación backend bloquea guardar o volver a activar esos flows tras eliminar la interfaz.
- `Packet Routing / Interfaces / GUI`: se simplificaron los formularios eliminando descripciones y etiquetas repetidas ya cubiertas por la ayuda completa; se mantienen los mensajes de seguridad, la validación y los valores dinámicos de configuración.
- `Ayuda / I18N`: la ayuda TNC y las traducciones PL/EN/ES/DE documentan ahora la transmisión `Receiver RF → TX APRS-IS` y `Local TX → TX APRS-IS` por la misma conexión.

## 1.9.2.dev - 2026-07-29
- `GUI / menú`: se reorganizaron el orden y las secciones del menú lateral y se simplificó la barra de usuario con iconos compactos y alineados.
- `GUI / baliza`: se añadió un botón de envío rápido con confirmación centrada y un bloqueo de reenvío de 10 segundos indicado mediante el icono atenuado.

## 1.9.1.dev - 2026-07-29
- `Alarmas de emergencia APRS`: se añadió una pestaña que consolida las tramas por indicativo de origen completo, conserva el historial y los contadores, permite silenciar temporalmente o de forma indefinida y elimina alarmas sin borrar las tramas del Monitor de tráfico.
- `Alarmas / GUI`: se añadieron un modal global, marcadores y enlaces en el Monitor de tráfico, lista y detalles de alarmas, contador de navegación y reapertura del modal para nuevas tramas no silenciadas; la ayuda explica el permiso de reproducción automática necesario para el sonido inmediato.
- `Dashboard`: se rediseñó la pantalla principal con KPI más claros según el rango seleccionado, un gráfico de actividad RF y resúmenes compactos de configuración, servicios y runtime.
- `Condiciones de banda / mapa`: el historial de propagación ofrece rangos de `24h / 7d / 30d / 365d` y un punto para la hora actual; también se corrigieron la última vista del mapa y el ajuste global del relleno de cobertura.

## 1.9.0 - 2026-07-26
- `Stable release`: se fusionó en `main` un gran paquete de cambios de `1.8.45.dev–1.8.57.dev`, que incluye APRS-IS/iGate, mensajes, condiciones de banda, Monitor de tráfico, mapa, GUI, rendimiento y el instalador de Alpine.

## 1.8.57.dev - 2026-07-25
- `Condiciones de banda / interfaces`: la evaluación de propagación ahora es opcional para cada interfaz y está desactivada de forma predeterminada; las bandas supervisadas disponibles son `2 m` y `70 cm`, sin selección manual de estaciones de referencia.
- `Condiciones de banda / modelo W0–W5`: se añadió el aprendizaje automático del alcance y la audibilidad habituales de las estaciones fijas por separado para cada interfaz. La primera evaluación aparece después de 24 horas y la detección de aperturas considera la cantidad de estaciones, el alcance típico, las distancias, las estaciones lejanas y las nuevas áreas geográficas escuchadas.
- `Condiciones de banda / confianza e historial`: se añadió un índice de confianza conservador que aumenta con la cantidad de datos y queda limitado al 30% tras el primer día, al 55% tras una semana y al 90% tras 30 días; la vista también incluye un indicador W0–W5 sencillo con una leyenda clara de la escala, un gráfico horario de los últimos 365 días y un bloque discreto separado con los datos recopilados, la etapa de aprendizaje y el progreso hacia las evaluaciones inicial y madura.
- `Condiciones de banda / rendimiento`: el análisis se trasladó de la ruta crítica de recepción al agregador compartido de cinco minutos; cada trama se analiza una sola vez y las observaciones detalladas y el historial tienen una retención limitada.

## 1.8.56.dev - 2026-07-24
- `Mensajes / APRS-IS`: se corrigieron los ACK y las respuestas automáticas dirigidas a la estación local; vuelven mediante `Local TX → APRS-IS`, sin transmisión RF.
- `Monitor de tráfico / colores`: se añadió el resaltado de filas según el origen y la dirección de las tramas, una leyenda modal y una alerta amarilla para `APRS-IS → RF` con la etiqueta `IS → RF`.
- `APRS-IS → RF`: se añadió el borrado conjunto del indicativo y el radio para restaurar el modo solo mensajes.

## 1.8.55.dev - 2026-07-23
- `iGate / mensajes`: la regla obligatoria de entrega usa automáticamente todos los TNC activos con TX permitido; los mensajes aptos y la posición asociada del remitente omiten la regla de indicativo y radio, mientras que los campos vacíos activan el modo solo mensajes.
- `Routing / registros`: los pasos que no se aplican a un paquete o que fueron omitidos se muestran como `omitido` en lugar de `aprobado`.

## 1.8.54.dev - 2026-07-23
- `APRS-IS / routing`: se añadió APRS-IS como interfaz y el routing seguro `APRS-IS → RF`.
- `iGate / mensajes`: se añadió el enrutamiento bidireccional de mensajes APRS con control de alcance local y `qAR`/`qAO` correctos.

## 1.8.53.dev - 2026-07-14
- `Mensajes / conversaciones de grupo`: se añadieron hilos para los grupos de destino configurados explícitamente, con identificación del remitente; los demás grupos se ignoran y los mensajes de grupo se transmiten una sola vez, sin número, ACK ni reintentos.
- `Mensajes / configuración / GUI`: se añadieron la ruta predeterminada, la recepción para cualquier SSID del indicativo local y una lista de grupos validada (`ALL`, `QST`, `CQ` en el primer uso); el panel se simplificó y se amplió la ayuda multilingüe.

## 1.8.52.dev - 2026-07-08
- `GUI / layout / consistencia`: se normalizaron margenes, espaciados y bordes de panel entre pantallas; `Map`, `Traffic Monitor`, `Statistics`, `My Station` y los formularios de settings siguen ahora un estilo comun, y el sidebar plegable quedo mas pulido.

## 1.8.50.dev - 2026-07-05
- `Ayuda / GUI / I18N`: se añadieron archivos locales completos de ayuda Markdown en `PL/EN/ES/DE` para `iGate settings`, `Notifications`, `Messages`, `WX`, `My Station` y `TNC`, se conectaron con el icono contextual de ayuda y se unifico su posicion en los encabezados de pagina.

## 1.8.49.dev - 2026-06-29
- `Rendimiento / runtime / SQLite`: se aligeraron las rutas calientes para hardware modesto: radar ahora comprueba `radar_enabled` antes del calculo costoso, la limpieza de `traffic_frames` salio del hot path RX y paso al mantenimiento por lotes, se añadieron caches cortos para snapshots de traffic/stations, indices SQLite para consultas hot-path de outbound/messages, el scheduler WX mueve el refresh bloqueante a un hilo y la pagina `Messages` ya no consulta `unread-status` por duplicado.
- `Map / primera carga / render`: la primera entrada al mapa usa ahora un payload ligero de marcadores (`stations-lite`), mientras que los detalles de estacion y `mobile_tracks` se cargan aparte despues del primer render; el frontend actualiza marcadores, cobertura PHG y tracks de forma incremental en lugar de un redraw completo, acortando la espera por los puntos visibles y eliminando el parpadeo de overlays.

## 1.8.48.dev - 2026-06-25
- `Traffic Monitor / filtros`: en respuesta al GitHub `issue #53` (`Traffic monitor - filters`), la barra principal ahora ofrece filtros frontend-only para `RX`, `TX` y tramas `TX` de clientes remotos, un filtro de texto tipo grep y `Clear filters`; todos los filtros se aplican en vivo tambien sobre las siguientes actualizaciones SSE, sin cambios en backend.

## 1.8.47.dev - 2026-06-25
- `GUI / sidebar / scrolling`: en respuesta al GitHub `issue #54` (`Menu panel independent scrolling`), el sidebar en desktop ahora se desplaza de forma independiente del contenido principal y mantiene oculto su scrollbar.

## 1.8.46.dev - 2026-06-23
- `Settings / Global settings / Traffic frames`: se añadio una configuracion global de retencion del historial de trafico (`1h` a `6h` en pasos de `30 min`, mas `12h` y `24h`, valor por defecto `1h`) que controla la limpieza de `traffic_frames`; la visibilidad en el mapa de estaciones, objetos y tracks ahora sigue directamente esa ventana de retencion de datos.
- `Messages / TX / multi-TNC`: se corrigio el manejo de errores outbound para `Transmit on all active interfaces`; un fallo de un solo TNC ya no marca todo el mensaje como `failed` mientras la misma ronda TX siga en curso en otras interfaces o una de ellas ya haya transmitido correctamente.
- `Messages / retry`: un mensaje ahora pasa a `failed` solo cuando toda la ronda de envio para el mismo `scheduled_at` termina sin ningun job `sent`, restaurando el flujo normal de retry/ACK para los casos multi-TNC de `fail + success`.

## 1.8.45.dev - 2026-06-22
- `My Station / Beacon`: el indicativo de la estacion en el formulario beacon se limito a un maximo de 6 caracteres ASCII imprimibles, tambien con validacion en backend.
- `My Station / Beacon`: los campos `callsign` y `Beacon Path` ahora se normalizan a mayusculas tanto en el formulario como al guardar.
- `My Station / Location`: se bloqueo la edicion manual de `latitude` y `longitude`; las coordenadas ahora se establecen solo mediante el boton `Get location`.
- `Settings / Global settings`: el boton `Save Global Settings` se movio al final del bloque y `Coverage fill opacity` ahora usa `10%` por defecto, salvo que el usuario ya haya guardado un valor propio.
- `Settings / Global settings / I18N`: se añadieron las traducciones que faltaban para el campo `Icon set`, su lista de opciones y el texto de ayuda bajo el selector.

## 1.8.44 - 2026-06-22

### Stable release
- Promocion estable de las funciones de la rama `dev` a `main`.

### Included development snapshots
- cambios desde `1.8.25.dev` hasta `1.8.43.dev`

### Cambios principales
- `Map / UX / diagnostics`: se rehizo la vista de mapa y la capa de monitorizacion situacional con mejor layout de viewport, scroller `Latest packet` / ultimo digi, filtros de visibilidad por TNC, limpieza de tooltips y renderizado APRS mas pulido.
- `Routing / TX / APRS-IS`: se añadieron la fuente logica `Local TX`, el modo neutro `Internal TX`, guards duros para el uplink APRS-IS y las tramas generadas localmente, y pacing por TNC para las colas TX.
- `DIGI / flow engine`: se amplio `Path rule and DIGI guard`, se activo `Rate limit filter`, se forzo un orden seguro de pasos RF y los cambios de nombre de TNC ahora se propagan a las referencias de los flows.
- `Objects / Bulletins / content`: se añadieron envios de objetos programados y recurrentes, `Valid until` con precision de minuto, generacion del timestamp del objeto en el TX real, `Send now` manual, ocultacion de objetos `killed` y ayuda local en Markdown para `Objects` y `Bulletins`.
- `Integrations / RX / parser`: se añadió `OpenWebRX MQTT (RX only)` con soporte `APRS/SONDE/ADSB`, deduplicacion local, diagnostica ampliada y mejoras en la decodificacion y presentacion de Mic-E.
- `Maintenance / GUI / I18N`: se añadieron espanol y changelogs multilingues (`PL/EN/ES/DE`), guards de Docker mode para acciones del host, diagnostica SQLite runtime con reset seguro, notificaciones Telegram/webhook, el nuevo logo del sidebar y archivos de ayuda locales.

## 1.8.43.dev - 2026-06-21
- `Traffic Monitor / KISS RX`: las tramas de datos KISS vacías (`0x00` sin payload) procedentes de TNC TCP/IP ahora se ignoran, por lo que Traffic Monitor deja de mostrar el ruido `AX.25 decode failed (payload too short (0B))` entre paquetes válidos.
- `Changelog / I18N`: se añadió un archivo de changelog en alemán y la selección de contenido `DE` según el idioma actual de la GUI.

## 1.8.42.dev - 2026-06-21
- `GUI / sidebar / branding`: se sustituyó el branding anterior del sidebar (icono + `APRSBox` + `Native APRS console`) por el nuevo logo de APRSBox renderizado como inline SVG.
- `GUI / sidebar / logo`: los colores del logo se conectaron al sistema existente de temas y paletas mediante variables CSS, por lo que el branding cambia automáticamente cuando el usuario cambia el tema de la GUI.
- `GUI / sidebar / layout`: el logo se mantiene responsivo dentro del ancho actual del sidebar, sin ensanchar el sidebar ni desordenar el layout del menú.

## 1.8.41.dev - 2026-06-20
- `Help / Objects / Bulletins`: se añadieron archivos locales de ayuda Markdown para las pestañas `Objects` y `Bulletins / Announcements` en variantes `PL/EN/ES`, junto con navegación básica entre documentos e integración con los formularios de la GUI.

## 1.8.40.dev.mice - 2026-06-17
- `Mic-E / Station Details`: se ampliaron los diagnósticos Mic-E dentro de los detalles de la estación, sin una sección separada ni etiquetas vacías; también se corrigió la prioridad de `message capable` para que el byte de tipo bruto tenga prioridad sobre los metadatos del dispositivo.

## 1.8.39.dev - 2026-06-15
- `Mapa / iconos modern`: se centró el overlay en los iconos y se añadió una sombra más visible.

## 1.8.38.dev - 2026-06-14
- `DIGI / Rate limit filter`: se activó el bloque existente `Rate limit filter` para flujos con `TX = tnc radio`; el filtro guarda la última trama permitida por instancia, descarta las siguientes hasta que expire el límite configurado de 5-60 s y registra el bloqueo junto con el límite activo.
- `DIGI / Rate limit filter`: se añadió una máscara de indicativo de origen con soporte para el comodín `*`; el límite ahora se aplica a los indicativos que coinciden y `*` cubre todas las fuentes.
- `DIGI / Path rule`: en los flujos RF se mantiene el orden forzado, de modo que `Rate limit filter` siempre queda justo antes de `Path rule and DIGI guard`.

## 1.8.37.dev - 2026-06-11
- `Objects / timestamp`: los objetos temporales ahora calculan el timestamp APRS solo en el momento de la transmisión real de la trama (`DDHHMMz`), mientras que los objetos permanentes siguen usando el fijo `111111z`.
- `DIGI / Path rule`: la descripción del campo `Paths (TRACE / traced)` ahora incluye las rutas de ejemplo `WIDE1-1`, `WIDE2-1` y `WIDE2-2`, y para los flujos con `TX = tnc radio` se fuerza estrictamente el orden: `Duplicate Filter (viscous-delay)` siempre primero y `Path rule and DIGI guard` siempre último.
- `Map / scroller / objects`: se corrigió la visualización de objetos en el scroller derecho del mapa para que use el `display_callsign` correcto.

## 1.8.36.dev - 2026-06-11
- `Outbound/TX queue`: se corrigió el pacing de tramas locales para que las tramas retrasadas se transmitan finalmente en lugar de volver a reprogramarse indefinidamente.
- `DIGI / rename TNC`: al cambiar el nombre de un TNC, ahora se propaga a las referencias source/target de los flows DIGI y a la configuración de los pasos RF, manteniendo el routing apuntando al mismo interfaz.

## 1.8.35.dev - 2026-06-11
- `Outbound/TX queue`: se añadió un pacing por TNC para las tramas generadas localmente por APRSBox, de modo que objects, bulletins, beacons, WX, status y TX manual se espacien antes de la transmisión física en vez de salir seguidas.

## 1.8.34.dev - 2026-06-09
- `Objects / inbound-outbound`: los objetos `killed` ya no aparecen en la lista/mapa visibles, mientras que las tramas outbound siguen usando `_` para los killed object.
- `Objects / manual TX`: se añadió un botón `Send now` en la edición del objeto para forzar el envío manual del objeto.
- `GUI / icons`: se añadió un selector global del conjunto de iconos APRS (`legacy` / `modern`) y se conectó el directorio local de símbolos PNG para toda la GUI.

## 1.8.33.dev - 2026-06-05
- `Mapa / lista de estaciones`: se corrigió la mezcla de iconos y colores en el scroller derecho del mapa al eliminar la búsqueda por base callsign; ahora las entradas usan el `display_callsign` exacto.

## 1.8.32.dev - 2026-06-03
- `Notificaciones / Telegram / webhooks`: se implementaron notificaciones de Telegram mediante webhooks para mensajes y radar de estaciones.

## 1.8.30.dev - 2026-06-01

### Cambios principales
- `My Station / TX target`: se añadió una nueva opción `Internal TX` como modo neutro sin transmisor RF físico.
- `Changelog / I18N`: se añadió soporte de archivos de changelog multilingües (`PL/EN/ES`) con selección automática del contenido según el idioma actual de la GUI.
- `UX / disponibilidad`: la opción `Internal TX` aparece siempre en la lista de interfaces de transmisión, independientemente de la configuración de flujos.
- `UX / mensajes`: en `My Station` se añadió un mensaje contextual para `Internal TX` con flujo activo `Local TX -> APRS-IS` (las tramas pueden reenviarse a APRS-IS).
- `UX / mensajes`: en `My Station` se añadió un mensaje contextual para `Internal TX` sin flujo activo (`Internal TX` funciona localmente como un `black hole`).
- `Outbound/runtime`: para `Internal TX`, los trabajos se marcan como `internal_tx_only`; no ejecutan transporte RF/TCP/serial, pero sí generan la trama y la pasan al pipeline `Local TX` (el routing decide el destino final, por ejemplo APRS-IS).
- `Logs y vista`: las entradas de `Station TX Log` para este modo muestran `Internal TX` en lugar de `Unknown interface`.
- `Tests`: se añadieron regresiones para `Internal TX` sin flujo APRS-IS activo, encolado sin `interface_id` y ruta runtime sin intentos de transporte RF.

### Notas
- Las entradas antiguas siguen en polaco. Se incluyen abajo hasta completar la traducción total.

## 1.8.31.dev - 2026-06-02
- `Objects / Items`: se añadió el envío programado y recurrente de objetos (`issue #31`, SQ2FRG).
- `I18N`: se añadieron traducciones al polaco.

## 1.8.26.dev - 26.05.2026

### Najważniejsze zmiany
- `Map / layout`: usunięto stałe wyliczanie wysokości mapy (`clamp(...100vh...)`) i przełączono kartę mapy na układ flex-fill, żeby mapa wypełniała dostępne miejsce do dołu viewportu bez dokładania drugiego scrolla strony (desktop).
- `Map / kontenery`: dodano łańcuch `min-height: 0` dla `content -> map-panel -> panel-body -> map-page -> map-stage`, przy zachowaniu naturalnej wysokości toolbara oraz `height: 100%` dla elementu Leaflet względem wrappera.
- `Map / resize`: dodano obserwację rozmiaru kontenera mapy (`ResizeObserver`) i zdławione wywołanie `map.invalidateSize()`, bez zmian logiki APRS, warstw, tooltipów i SSE.
- `Map / scroller`: dodano widżet pod `Latest packet` (układ `ikonka | znak | ostatni digi`) z aktualizacją na żywo z tego samego strumienia ruchu (`/api/traffic/stream`) oraz przełącznikiem `show/hide` na toolbarze mapy.
- `Map / scroller / APRS`: kolumna `digi` pokazuje ostatni rzeczywisty digi, który powtórzył ramkę (z pominięciem aliasów typu `WIDE*/TRACE*` i `q*`) z obsługą monitorów oznaczających `*` tylko na ostatnim hopie; zachowano pełny znak digi z SSID (normalizacja tylko `-0`).
- `Map / scroller / oznaczenia`: przy znaku stacji dodano znaczniki `*` (direct RF), `#` (third-party iGate->RF), `@` (powtórzone przez lokalną stację); własne ramki lokalnej stacji są widoczne także dla `TX`.
- `Map / scroller / kolor`: kolor znaku stacji skaluje się wg odległości i bieżącej skali mapy (`czerwony -> żółty -> zielony`), a dla stacji bez pozycji używany jest kolor czarny.
- `Map / viewport`: domknięto desktopowy layout mapy do wysokości viewportu (bez wyciekania mapy pod dolną krawędź strony) oraz ukryto wizualny pasek scrolla sidebara na zakładce Map.

## 1.8.25.dev - 24.05.2026

### Najważniejsze zmiany
- `Docker mode / detekcja`: dodano centralną flagę `is_container_mode` opartą o `APRSBOX_CONTAINER=1`.
- `Settings -> Application update`: w trybie Docker ukryto akcję `Update application` i pozostawiono `Check version` wyłącznie jako operację informacyjną (bez sugerowania aktualizacji przez GUI).
- `Settings -> Danger zone`: w trybie Docker sekcję akcji systemowych zastąpiono komunikatem o wyłączeniu akcji hosta oraz instrukcją użycia komend Docker.
- `Backend/API / hard guard`: endpointy `POST /settings/update-application`, `POST /settings/restart-services`, `POST /settings/reboot-host` i `POST /settings/poweroff-host` odmawiają działania w Docker mode (`HTTP 409`, kontrolowany JSON, bez 500/tracebacków).
- `System scripts`: w Docker mode nie są uruchamiane skrypty `update.sh`, `restart-services.sh`, `reboot-host.sh`, `poweroff-host.sh`.
- `Settings -> Configuration backup`: backup/restore konfiguracji pozostają aktywne w Docker mode; komunikat po imporcie wskazuje restart/recreate kontenera komendami Docker.
- `Docker docs`: doprecyzowano `README` — aktualizacja kontenera przez pull nowego obrazu i recreate kontenera z tymi samymi wolumenami.
- `Testy`: rozszerzono testy regresyjne `Settings` o guardy Docker mode (UI + router) oraz asercję braku uruchamiania skryptów systemowych.

## 1.8.24 - 24.05.2026

### Stable release
- Migracja wydania z gałęzi `dev` do `main`.

### Included development snapshots
- zmiany od `1.8.21.dev` do `1.8.23.dev`

### Najważniejsze zmiany
- `I18N / języki GUI`: dodano pełne wsparcie języka hiszpańskiego (`es`) i rejestrację w `SUPPORTED_LANGUAGES`.
- `Mapa / tooltip stacji`: uproszczono tooltip (usunięto `Destination` i `Packet type`), dodano sekcję zdekodowanych danych w formie badge'y oraz poprawiono czytelność odstępami.
- `Mapa / filtry interfejsów`: dodano filtrowanie widoku mapy per interfejs TNC (`show/hide`) dla markerów stacji, pokrycia PHG i śladów oraz przeniesiono przełączniki do górnej belki mapy.
- `API mapy`: rozszerzono payload `/api/map/stations` o `stations[*].interface_id`, `mobile_tracks[*].points[*].interface_id` i listę `interfaces` dla filtrowania frontend.

## 1.8.23.dev - 24.05.2026

### Najważniejsze zmiany
- `Mapa / filtry interfejsów`: dodano filtrowanie widoku mapy per interfejs TNC (`show/hide`) dla markerów stacji, pokrycia PHG i śladów.
- `Mapa / toolbar`: przełączniki interfejsów przeniesiono do górnej belki z ikonami mapy (bez osobnego wiersza pod paskiem narzędzi).
- `API mapy`: payload `/api/map/stations` rozszerzono o `stations[*].interface_id`, `mobile_tracks[*].points[*].interface_id` oraz listę `interfaces` używaną przez filtr frontend.

## 1.8.22.dev - 23.05.2026

### Najważniejsze zmiany
- `Mapa / tooltip stacji`: usunięto z tooltipa pola `Destination` i `Packet type`.
- `Mapa / tooltip stacji`: dodano na końcu sekcję zdekodowanych danych w formie badge'y, analogicznie do kolumny `Data` w zakładce `Stacje`.
- `Mapa / tooltip stacji`: usunięto duplikację `Prędkość` i `Kurs` w części tekstowej tooltipa (pozostają wyłącznie w badge'ach danych).
- `UX`: dodano dodatkowy odstęp między podstawowymi polami tooltipa a sekcją zdekodowanych badge'y dla lepszej czytelności.

## 1.8.21.dev - 21.05.2026

### Najważniejsze zmiany
- `I18N / języki GUI`: dodano nową paczkę językową `es` (`Español`) i rejestrację języka w `SUPPORTED_LANGUAGES`, dzięki czemu hiszpański jest dostępny do wyboru w `Settings -> Global Settings`.
- `I18N / katalog tłumaczeń`: dodano pełny katalog `app/languages/es.json` (spójny kluczami z `en.json`) dla tłumaczeń interfejsu.
- `APRS/AX.25 terminology (ES)`: w tłumaczeniach hiszpańskich doprecyzowano słownictwo operatorskie (m.in. `baliza`, `trama`, `trayectoria`, `salto`, `indicativo`, `digipeater`/`digirrepetidor`, `APRS-IS`, `iGate`) dla lepszego odwzorowania realnych pojęć w pracy APRS.
- `Testy I18N`: rozszerzono testy o walidację zgodności kluczy katalogu `es` względem `en` oraz zaktualizowano asercję listy obsługiwanych języków.

## 1.8.20 - 21.05.2026

### Stable release
- Wydanie stabilne z linii `dev`.

### Included development snapshots
- zmiany od 1.8.1.dev do 1.8.19.dev

### Najważniejsze zmiany
- `OpenWebRX MQTT (RX only)`: dodano nowy interfejs RX z obsługą `APRS/SONDE/ADSB`, lokalną deduplikacją i rozszerzoną diagnostyką runtime.
- `Routing / APRS-IS`: dodano źródło `Local TX` z bezpiecznym routowaniem wyłącznie do `APRS-IS uplink` lub `Black Hole` oraz twardymi guardami strict-filter.
- `APRS parser`: rozszerzono obsługę pogodową o `Xxxx` (promieniowanie) oraz naprawiono dekodowanie Mic-E z ambiguity (`K/L/Z`) wraz z metadanymi niejednoznaczności pozycji.
- `Beacon / valid-until`: dodano tryb `Proportional Path` dla beaconu pozycji oraz rozszerzono `Ważne do (UTC)` dla obiektów/biuletynów o dokładność do minuty (`YYYY-MM-DD HH:MM`).
- `Traffic / Messages`: dodano lokalne filtry per interfejs TNC w `Traffic Monitor`, nowe zapytania `?APRSD` i `?DX` oraz guardy DIGI dla ramek `message/query`, `third-party` i już powtórzonych lokalnie.
- `Runtime / maintenance`: wzmocniono niezawodność warstwy `TNC SERIAL` (I/O, timeouty, init/close) oraz dodano diagnostykę konserwacji SQLite i bezpieczny reset danych runtime.

## 1.8.19.dev - 19.05.2026

### Najważniejsze zmiany
- `Objects / Bulletins`: pole `Ważne do (UTC)` obsługuje teraz datę i godzinę (`HH:MM`) w formularzu (`datetime-local`), zamiast samej daty.
- `Walidacja`: backend akceptuje formaty `YYYY-MM-DD` oraz `YYYY-MM-DD HH:MM` (także `YYYY-MM-DDTHH:MM` z formularza) i normalizuje zapis.
- `Wygaszanie`: schedulery i runtime wygaszają aktywność obiektu/biuletynu z dokładnością do minuty UTC; dla starych rekordów z samą datą zachowano kompatybilność (ważność do końca dnia UTC).
- `Testy`: zaktualizowano testy sekcji i flow outbound dla scenariuszy `valid_until_utc` z godziną.

## 1.8.18.dev - 17.05.2026

### Najważniejsze zmiany
- `Settings -> Database maintenance`: rozszerzono panel o diagnostykę kondycji SQLite (`DB/WAL/SHM size`, `page_count`, `freelist_count`, `quick_check`) oraz czytelną rekomendację, czy `VACUUM` jest potrzebny.
- `VACUUM / bezpieczeństwo`: rekomendacja `VACUUM` opiera się na odzyskiwalnej przestrzeni (próg rozmiaru + udział wolnych stron), a uruchomienie pozostaje blokowane, gdy jakikolwiek interfejs `TNC` jest aktywny.
- `Runtime maintenance`: dodano bezpieczną akcję `Reset runtime logs/data`, która czyści wyłącznie tabele operacyjne (logi/ramki/statystyki runtime) bez modyfikacji tabel konfiguracyjnych (`TNC`, `DIGI flows`, ustawienia stacji/WX, users itp.).
- `I18N (PL)`: uzupełniono tłumaczenia sekcji konserwacji bazy dla nowych etykiet, opisów, rekomendacji i komunikatów akcji, eliminując mieszanie języka polskiego i angielskiego w GUI.
- `Testy`: dodano/rozszerzono testy regresyjne dla snapshotu maintenance DB, bezpiecznego resetu runtime oraz nowych akcji/endpointów w `Settings`.

## 1.8.17.dev - 17.05.2026

### Najważniejsze zmiany
- `Routing / źródła`: dodano nowe logiczne źródło `Local TX`, które obejmuje wyłącznie ramki wygenerowane lokalnie przez APRSBox (beacon/status/WX/object/item/bulletin/message), bez mapowania na fizyczny `TNC TX`.
- `Routing / bezpieczeństwo`: dla `Local TX` dozwolone są tylko targety `APRS-IS uplink` i `Black Hole`; backend odrzuca konfiguracje `Local TX -> RF/TNC` i inne niedozwolone kombinacje.
- `APRS-IS strict filter`: dla `Local TX -> APRS-IS` utrzymano obowiązkowy strict filter (bez dublowania logiki), rozszerzony o twardy wymóg metadanych `origin=local_generated` + `local_generated=true` oraz blokadę ramek `third-party` i `q constructs`.
- `Outbound/runtime`: lokalnie generowane ramki otrzymują spójne metadane źródła (`local_generated`) i trafiają do istniejącego pipeline routingu, dzięki czemu uplink APRS-IS działa wyłącznie przez reguły flow (bez bocznego mechanizmu).
- `UI + I18N + testy`: edytor reguł pokazuje `Local TX` z opisem i zawęża listę targetów; dodano tłumaczenia `PL/EN` oraz testy walidacji i testy runtime dla scenariuszy `Local TX`.

## 1.8.16.dev - 17.05.2026

### Najważniejsze zmiany
- `APRS parser / Mic-E`: naprawiono dekodowanie `destination` z dozwolonym `ambiguity-space` (`K/L/Z`) zgodnie z regułami Mic-E, dzięki czemu poprawne ramki (np. `UQUQ1L`) nie są już odrzucane.
- `APRS parser / Mic-E`: dodano metadane pozycji przybliżonej (`position_ambiguity_digits`, `position_ambiguous`) oraz wyznaczanie współrzędnych jako reprezentacji pozycji nieprecyzyjnej zamiast fałszywej pełnej precyzji.
- `Stations/Map payload`: przekazano informacje o ambiguity do snapshotów stacji i payloadu mapy bez zmian w istniejącym renderowaniu warstw/markerów.
- `Testy`: dodano regresje dla poprawnej ramki Mic-E z ambiguity (`UQUQ1L`) oraz przypadek negatywny z niedozwolonym znakiem; utrzymano zielone testy parsera APRS i snapshot/map.

## 1.8.13.dev - 15.05.2026

### Najważniejsze zmiany
- `TNC SERIAL / close`: domyślnie wyłączono opuszczanie linii sterujących DTR/RTS przy zamknięciu portu (`drop_control_lines=False`), aby ograniczyć nieplanowane resety części urządzeń USB-serial.
- `TNC SERIAL / open`: dodano defensywne `O_CLOEXEC` (jeśli wspierane przez system) oraz doprecyzowano konfigurację portu do trybu raw `8N1` bez hardware/software flow control.
- `TNC SERIAL / flush`: zmieniono kolejność inicjalizacji portu: najpierw `tcsetattr`, potem opcjonalny `tcflush`, żeby czyścić bufory już po przełączeniu w docelowy tryb.
- `TNC SERIAL / IO`: `read_serial_chunk()` zwraca teraz `b""` po `InterruptedError` z `select`, a `write_serial_data()` używa jednego deadline dla całej operacji zapisu (z retry po `InterruptedError`), co stabilizuje timeouty pod obciążeniem.
- `Testy`: dodano testy niskopoziomowe modułu serial (`open/close/read/write`, `O_CLOEXEC`, `CRTSCTS`, semantyka timeoutów), bez wymogu fizycznego portu.

## 1.8.11.dev - 11.05.2026

### Najważniejsze zmiany
- `Messages / APRS queries`: dodano obsługę `?APRSD` z odpowiedzią `Directs= ...` (stacje słyszane bezpośrednio, bez zużytych hopów digi).
- `Messages / APRS queries`: dodano obsługę `?DX` z krótkim raportem `DX: D ... A ...` (najdalsza stacja direct oraz najdalsza stacja ogółem).
- `Messages / query list`: odpowiedź na `?APRS` została rozszerzona o nowe pozycje `?APRSD` i `?DX`.

## 1.8.10.dev - 11.05.2026

### Najważniejsze zmiany
- `Traffic Monitor / interfejsy`: dodano lokalny filtr widoczności ramek per interfejs TNC w GUI (`Pokaż/Ukryj` dla każdego aktywnego interfejsu), bez zmian w API i schemacie bazy.
- `Traffic Monitor / UX`: przełączniki filtrów interfejsów zmieniono na ikonowe (`eye` / `eye-off`) z zachowaniem `aria-label` i `title` dla dostępności.
- `Traffic Monitor / licznik`: licznik `entries` prezentuje teraz liczbę wpisów widocznych po aktywnych filtrach interfejsów.
- `Zakres zmian`: filtr działa wyłącznie po stronie frontend (stan sesyjny; po odświeżeniu strony wraca domyślny widok wszystkich interfejsów).

## 1.8.8.dev - 11.05.2026

### Najważniejsze zmiany
- `DIGI / Path rule`: obowiązkowy krok `Reguła ścieżki` rozszerzono o wbudowane guardy blokujące wejście ramki do kolejki DIGI/TX dla: `message/query` do lokalnych stacji (`My station`, `WX station`), ramek `third-party` (`}`) oraz ramek już powtórzonych przez lokalną stację (`CALL-SSID*` w path).
- `UI / nazewnictwo`: zmieniono nazwę kroku na `Reguła ścieżki i ochrona DIGI` (`Path rule and DIGI guard`) oraz dodano krótki opis i listę przypadków blokowanych przez guardy w edytorze reguł.
- `Diagnostyka`: dodano jednoznaczne kody przyczyny odrzucenia (`DIGI_GUARD_*`) w logu wykonania DIGI Flow.
- `Testy`: dodano regresyjne testy scenariuszy local `message/query`, `third-party`, `already repeated by local` oraz przypadków, które nie powinny być blokowane przez nowe guardy.

## 1.8.7.dev - 10.05.2026

### Najważniejsze zmiany
- `Nowy interfejs RX`: dodano typ `OpenWebRX MQTT (RX only)` z konfiguracją pełnym URL (`mqtt://`/`mqtts://`) i topiciem pobieranym ze ścieżki URL.
- `Bezpieczeństwo danych`: hasło w URL jest maskowane w UI i diagnostyce (`***`); pełny URL z hasłem nie trafia do logów/statusów błędów.
- `Runtime RX`: dodano odbiór ramek APRS z MQTT (JSON), akceptację `mode=APRS` (jeśli `mode` istnieje), odrzucanie invalid JSON z licznikiem oraz mapowanie do wspólnego pipeline TNC2.
- `OpenWebRX SONDE`: dodano obsługę `mode=SONDE` przez bezpieczne mapowanie do ramki `APRS Object` (źródło: lokalny `CALLSIGN-SSID` z `My Settings`), z zachowaniem danych telemetrycznych w komentarzu i symbolem balonu.
- `OpenWebRX ADSB`: dodano obsługę `mode=ADSB` przez bezpieczne mapowanie do ramki `APRS Object` (źródło: lokalny `CALLSIGN-SSID`), z ikoną samolotu i metadanymi lotu (`ICAO/flight/alt/speed/course/vspeed`) w komentarzu.
- `Deduplikacja wejściowa`: dla OpenWebRX MQTT dodano lokalne dedupe (okno 3 s) oraz licznik `duplicates_dropped` (`APRS`: `source+destination+path+raw+freq`, `SONDE/ADSB`: fingerprint telemetrii pozycyjnej/czasu).
- `Routing`: źródło `OpenWebRX MQTT` jest dostępne jako `source` w regułach DIGI, ale nie jest dostępne jako target TX (`tx_rf`); nie dodano auto-iGate, auto-DIGI ani TX przez MQTT.
- `Diagnostyka`: rozszerzono statusy/health runtime interfejsu o `connected`, `subscribed topic`, `broker host/port`, `last frame time`, `frames received`, `duplicates dropped`, `invalid JSON dropped`, `last error`.
- `Monitor ruchu / kolorowanie`: ujednolicono reguły kolorowania ramek tak, aby wszystkie ramki `TX` miały klasę koloru; `query (?)` i `telemetry` są traktowane jak kategoria wiadomości, a `object/item` jak kategoria pozycji/beacon.
- `Monitor ruchu / proxy`: ramki wysyłane przez udostępniony port TNC (`TX-PROXY`) mają własny kolor także wtedy, gdy źródłowy callsign jest lokalny.
- `Monitor ruchu / RX własne`: własne ramki odebrane (`RX`) zachowują ten sam podział kategorii co `TX`, z jaśniejszym wariantem kolorów.
- `Testy`: dodano testy regresyjne kolorowania dla `query`, `object` oraz `TX-PROXY`.

## 1.8.3.dev - 09.05.2026

### Najważniejsze zmiany
- `Beacon / Proportional Path`: dodano tryb `Proportional Path` w `My Settings -> Position Beacon`, aby promować prawidłową pracę RF (częste beacony lokalne, rzadsze szerokie ścieżki).
- `Beacon scheduler`: dla własnego beaconu pozycji dodano deterministyczny harmonogram efektywnej ścieżki (DIRECT / 1-hop / pełna), bez wysyłania kilku beaconów naraz w jednym ticku.
- `Health check konfiguracji`: dodano dynamiczną ocenę pary `Beacon co` + `Ścieżka beaconu` (`Zalecane`, `Do rozważenia`, `Niezalecane`) jako ostrzeżenie edukacyjne, bez twardej blokady zapisu.
- `UX bezpieczeństwa`: przy bardzo agresywnych ustawieniach dodano potwierdzenie przy zapisie konfiguracji; dla `Proportional Path` dodano tooltip z efektywnym harmonogramem zależnym od wybranej ścieżki.
- `Kompatybilność`: zachowano zgodność wsteczną istniejących konfiguracji interwału liczbowego (`fixed`), a nowy tryb działa jako rozszerzenie bez zmiany logiki DIGI/iGate/messages.

## 1.8.2.dev - 08.05.2026

### Najważniejsze zmiany
- `iGate RX-only / hot path`: przyspieszono tor `RF -> APRS-IS` przez wcześniejsze enqueue do runtime DIGI/APRS-IS (przed cięższymi efektami ubocznymi: DB/statystyki/band-condition/messages), aby ograniczyć opóźnienie względem innych iGate.
- `APRS-IS TX`: dodano krótki timeout `drain()` po stronie uplinku APRS-IS, żeby problemy sieciowe nie blokowały długo workera runtime.
- `Diagnostyka opóźnień`: dodano lekkie metryki czasu w logach debug (`rx_to_igate_enqueue_ms`, `igate_queue_wait_ms`, `rx_to_aprsis_write_ms`, `rx_to_db_commit_ms`) dla ramek RX.
- `Bezpieczeństwo routingu`: zachowano dotychczasową semantykę filtrów i guardów (`TCPIP/TCPXX`, `NOGATE/RFONLY`, third-party strict), bez zmian logiki DIGI RF TX i bez zmian formatu bazy.
- `Testy`: dodano test kolejności hot path (`enqueue` przed ciężkimi side-effectami) oraz test timeoutu `APRS-IS drain`; testy regresyjne modułów `traffic/aprsis/digi_flow_runtime` przechodzą.

## 1.8.1.dev - 08.05.2026

### Najważniejsze zmiany
- `APRS WX / parser`: dodano obsługę pola promieniowania `Xxxx` (nSv/h) zgodnie z `APRS-SPEC/weather-new.txt`; wartość nie trafia już do komentarza i jest prezentowana jako metryka `Promieniowanie` w szczegółach stacji.

## 1.8.0

### Stable release
- Wydanie stabilne z linii `dev`.

### Included development snapshots
- zmiany  od 1.7.37.dev do 1.7.47

## 1.7.47.dev - 07.05.2026

### Najważniejsze zmiany
- poprawki w statystykach, naprawa blednych wyliczeń TOP20 sprzet

## 1.7.47.dev - 06.05.2026

### Najważniejsze zmiany
- `Statystyki / zakresy`: utrzymano zakresy `1 godzina`, `1 dzień`, `7 dni`, `30 dni` (usunięto `rok` z selektora UI), z nawigacją okna `Wstecz/Dalej`.
- `Statystyki / agregacja`: dla `1 dzień` używany jest bucket `1h`, a dla dłuższych zakresów bucket `1d`; poprawiono wyliczanie granic bucketów dziennych (UTC), aby bieżący dzień był widoczny w widokach `7 dni` i `30 dni`.
- `Statystyki / TOP20 devices`: dodano numerację pozycji jako pierwszą kolumnę listy.
- `Statystyki / TOP20 devices`: poprawiono semantykę zliczania na `unikalne CALLSIGN-SSID per urządzenie` w wybranym oknie czasu (bez przypisywania stacji wyłącznie do jednego „dominującego” urządzenia), co eliminuje zaniżanie liczników dla urządzeń takich jak `TH-D75`.
- `Statystyki / TOP20 devices`: scalono duplikaty tego samego modelu wykryte przez różne identyfikatory (`TOCALL`/`Mic-E`) do jednej pozycji rankingu oraz ujednolicono `TOCALL APRS` jako `GENERIC APRS`, aby uniknąć równoległych pozycji `Unknown`/`Nieznany`.
- `Statystyki / TOP20 devices`: naprawiono podwójne zliczanie tej samej stacji w obrębie jednego modelu (np. kilka identyfikatorów `TH-D75` dla jednego `CALLSIGN-SSID`), więc licznik modelu odpowiada unikalnym stacjom.
- `Statystyki / TOP20 devices`: API zwraca teraz dodatkowe sumary (`unique_station_keys_total`, `unique_station_device_pairs_total`) do rozróżnienia „ile unikalnych stacji słyszano” vs „ile unikalnych wystąpień urządzeń (station-device) zliczono”.
- `Statystyki / TOP20 devices`: lista jest twardo ograniczona do 20 pozycji (nadmiar agregowany do `Inne`); tooltip pozycji zawiera `TOCALL`, `Identifier`, listę stacji dla wskazanego `TOCALL` oraz pełną listę stacji modelu, z której liczony jest ranking.
- `Statystyki / TOP20 users`: dodano nowy blok `TOP20 users` pod `TOP20 devices` (lista bez wykresu kołowego), z rankingiem `CALLSIGN-SSID` liczonym po liczbie ramek RX (`ramki (procent)`), numeracją pozycji i kolorowymi markerami.
- `Statystyki / API`: dodano endpoint `GET /api/statistics/users` z obsługą `range` i `shift`, spójny z istniejącym mechanizmem odświeżania danych statystyk.
- `I18N`: dodano/uzupełniono klucze tłumaczeń statystyk (`Back`, `Forward`, `aggregation`, `TOP20 users`) w `en/pl/tlh`.
- `Testy`: rozszerzono testy regresyjne `statistics` o API `users`, nawigację `shift` oraz poprawność agregacji i mapowania danych.

## 1.7.44.dev - 06.05.2026

### Najważniejsze zmiany
- `TNC (SERIAL/SERIALL)`: wewnętrznie zastąpiono direct-serial lokalnym brokerem `KISS SERIAL <-> KISS TCP (127.0.0.1)`, bez zmian w konfiguracji użytkownika.
- `Runtime/lifecycle`: dla każdego aktywnego TNC serial działa osobny broker z kontrolowanym start/stop/reconnect i pełnym zamykaniem uchwytów przy disable/shutdown.

## 1.7.40.dev - 05.05.2026

### Najważniejsze zmiany
- `Statystyki / layout`: przebudowano układ strony `Statistics` do kolumn `2/3 + 1/3` (główne wykresy czasowe po lewej, panel podsumowań po prawej) z zachowaniem responsywności i istniejącego stylu kart.
- `Statystyki / TOP20 devices`: dodano kartę donut `TOP20 devices` opartą o istniejący `Chart.js`, wraz z listą pozycji (`count`, `%`) i markerami kolorów zgodnymi z segmentami wykresu.
- `Statystyki / metryka`: TOP20 liczy udział domyślnie po unikalnych `CALLSIGN-SSID` (nie po liczbie ramek), z obsługą kategorii `Unknown`, `Mixed / Unknown` i `Other`.
- `Statystyki / TOCALL`: identyfikacja urządzeń używa istniejącego mechanizmu `aprs-deviceid`; nieznane `destination/TOCALL` są mapowane do `Unknown` zamiast surowych, mylących etykiet.
- `Statystyki / zakres czasu`: usunięto lokalny przełącznik `Window` z karty TOP20; wykres i lista korzystają z tego samego głównego `Range` oraz nawigacji `Back/Forward` co pozostałe wykresy statystyk.
- `Statystyki / bufor danych`: dodano bufor godzinowy `traffic_device_station_device_hourly` aktualizowany przy RX `TNC2`, aby TOP20 dla dłuższych zakresów nie zależał wyłącznie od retencji `traffic_frames`.
- `Statystyki / stabilność danych`: API TOP20 porównuje wariant z bufora i wariant z bieżących `traffic_frames` dla tego samego okna i wybiera bogatszy zbiór podczas dogrzewania bufora po wdrożeniu/restarcie.
- `Statystyki / tooltipy`: dodano `TOCALL` w tooltipie donuta oraz w hover tooltipie pozycji listy.
- `Statystyki / kolory`: poprawiono paletę donuta do ciągłego gradientu ciepłe->zimne bez resetu po 16. elemencie; segment `Other` ma stały szary kolor.
- `Testy`: zaktualizowano testy API/statystyk urządzeń do nowego modelu zakresów i bufora godzinowego oraz dodano asercje dla pola `tocall`.

## 1.7.39.dev - 05.05.2026

### Najważniejsze zmiany
- `Statystyki / routing`: dodano osobną stronę `Statystyki` w menu bocznym (`/statistics`) wraz z endpointem `GET /api/statistics/traffic` zwracającym gotowe buckety czasowe do wykresów.
- `Statystyki / wykresy`: dodano trzy karty wykresów (`Typy ramek APRS`, `Słyszane bezpośrednio vs wszystko`, `Akcje APRSBox`) oparte o istniejący `Chart.js` i bieżącą paletę kolorów `Traffic Log`.
- `Statystyki / semantyka`: usunięto serię `duplicate ignored`; seria `filtered_dropped` została opisana jako `Filtered / dropped to APRS-IS`, a kolor `gated to APRS-IS` przepięto na `--traffic-color-proxy-tx`.
- `Statystyki / zakresy`: uproszczono zakresy do `1 dzień`, `7 dni`, `30 dni`; dodano nawigację okna `Wstecz/Dalej` przesuwającą wykresy o pełny wybrany zakres.
- `Statystyki / agregacja`: ustawiono bucket `1h` dla `1 dzień` oraz `1d` dla zakresów dłuższych; naprawiono wyliczanie granic bucketa dziennego (UTC epoch flooring), aby bieżący dzień nie znikał z wykresów `7 dni`.
- `Statystyki / TOP users`: dodano tabelę `TOP20 users` pod `TOP20 devices` (bez wykresu kołowego), z rankingiem `CALLSIGN-SSID` wg liczby ramek i udziałem procentowym w całym zakresie.
- `I18N`: dodano/uzupełniono klucze tłumaczeń dla statystyk (`1 day`, `7 days`, `30 days`, `Back`, `Forward`, `aggregation`, `TOP20 users`) w `en/pl/tlh`.
- `Testy`: rozszerzono testy regresyjne API statystyk o bucketowanie `1h/1d`, nawigację `shift` i poprawność mapowania danych w zakresie dziennym.

## 1.7.38 - 05.05.2026

### Stable release
- Wydanie stabilne z linii `dev`.

### Included development snapshots
- zmiany  od 1.7.29.dev do 1.7.37.dev

## 1.7.37.dev - 05.05.2026

### Najważniejsze zmiany
- `TNC RX / KISS parser`: naprawiono parsowanie ramek rozdzielanych `FEND`, aby poprawnie obsługiwać `back-to-back FEND` i nie gubić poprawnych ramek danych.
- `Arduino TNC compatibility`: pseudo-ramki `C0 0D 0A C0` (CR/LF po ramce) są ignorowane jako `unsupported/non-data`, więc nie spamują już głównego `Traffic Log` wpisami `KISS command 0xD len=1`.
- `Diagnostyka`: dodano liczniki ignorowanych ramek KISS (`ignored_kiss_non_data`, `ignored_kiss_garbage`) oraz rate-limited debug hex dump do potwierdzania sekwencji śmieciowych bez zalewania logów. (tnx SP5QWJ)

## 1.7.36.dev - 04.05.2026

### Najważniejsze zmiany
- `Dashboard / Activity Charts`: dodano trwałe zapamiętywanie `Range` i zoomu wykresów w `localStorage` (zoom per zakres: `1h..365d`), z odtwarzaniem po odświeżeniu.
- `Dashboard / Chart visibility`: w trybie jasnym domyślna linia wykresu (`All frames` / `RX`) ma kolor czarny dla lepszej czytelności; kolory serii pozostają spójne z paletą `Traffic Log`.
- `Dashboard / Theme switch`: po zmianie motywu/palety kolory wykresów odświeżają się bez przeładowania strony.
- `Map / Topbar`: usunięto widoczną etykietę `Mask opacity` i skompaktowano topbar (mniejsze odstępy, padding i kontrolki), zachowując `aria-label` dla dostępności.

## 1.7.35.dev - 04.05.2026

### Najważniejsze zmiany
- `Radio activity aggregation`: dodano trwałą warstwę bucketów `5m` (`radio_activity_5m`) oraz tabelę stanu workera (`radio_activity_aggregator_state`) do historycznej analityki bez zmiany semantyki `traffic_frames`.
- `Radio activity worker`: dodano okresowy worker działający poza ścieżką RX/TX, który agreguje tylko zamknięte buckety UTC z `safety delay`, wspiera catch-up po restarcie i zapisuje `last_error` bez wywracania runtime.
- `Dashboard API`: dodano endpoint `GET /api/dashboard/radio-activity` oparty o `radio_activity_5m` z zakresami `1h/3h/6h/12h/24h/7d/30d/365d`.
- `Long-range charts`: dla zakresów powyżej `7d` dodano adaptacyjny downsampling (agregacja odczytu z limitem punktów), aby nie przeciążać wykresów i przeglądarki.
- `Dashboard UI`: wykresy aktywności zostały przepięte na nowy endpoint, dodano selector zakresu (domyślnie `24h`) oraz zoom myszą (`drag` do przybliżenia, `double click` do resetu).
- `Chart palette`: kolory datasetów wykresów są teraz oparte o tę samą paletę co `Traffic Log` (wspólne zmienne CSS), co ujednolica znaczenie kolorów między widokami.
- `Testy`: dodano testy agregatora i API (tworzenie tabel, bucketing UTC, upsert, pomijanie otwartego bucketu, zakresy i downsampling) oraz utrzymano zgodność istniejących testów dashboard/traffic.

## 1.7.32.dev - 04.05.2026

### Najważniejsze zmiany
- `Settings -> Global Settings`: dodano dwie niezależne opcje przezroczystości kół zasięgu: `Coverage fill opacity` i `Coverage outline opacity`.
- `Coverage opacity`: zakres `Coverage fill opacity` ograniczono do `0-20%` z gradacją co `1%`; `Coverage outline opacity` pozostawiono w dotychczasowym zakresie.
- `Map rendering`: przezroczystość wypełnienia i obwiedni PHG jest stosowana dynamicznie podczas renderu i zapisywana lokalnie (`localStorage`) per przeglądarka.

## 1.7.30.dev - 01.05.2026

### Najważniejsze zmiany
- `Settings -> Configuration backup`: uzupełniono brakujące klucze i18n, dzięki czemu nagłówek sekcji, etykiety akcji i komunikaty modala importu przechodzą przez tłumaczenia tak jak pozostałe elementy `Settings`.
- `Configuration backup import`: dodano tłumaczenia komunikatów walidacji/wyjątków backupu (`empty/size/json/format/version/table payload/FK`), aby błędy z endpointu importu były prezentowane spójnie w wybranym języku GUI.

## 1.7.29 - 01.05.2026

### Stable release
- Wydanie stabilne z linii `dev`.

### Included development snapshots
- 1.7.15.dev
- 1.7.16.dev
- 1.7.20.dev
- 1.7.21.dev
- 1.7.24.dev
- 1.7.26.dev
- 1.7.27.dev

### Najważniejsze zmiany
- `Settings -> Configuration backup`: dodano eksport/import snapshotu konfiguracji GUI (`JSON`) wraz z walidacją formatu/wersji, limitem rozmiaru i atomowym restore w transakcji.
- `Configuration backup restore`: import odtwarza wyłącznie dane konfiguracyjne, weryfikuje relacje (`foreign_key_check`) i obsługuje przenoszenie konfiguracji między instancjami.
- `Traffic Monitor SSE`: przebudowano strumień na wspólnego producera/broadcastera (mniejsze obciążenie CPU przy wielu klientach), z heartbeatem, limitem klientów i parametrami `ENV`.
- `TNC/Outbound (SERIALL/KISS)`: ustabilizowano ścieżkę TX/RX dla trybów multi-interface; usunięto ryzykowny bypass TX i doprecyzowano diagnostykę/logowanie runtime.
- `Beacon/WX schedulers`: dodano odzyskiwanie zaległych jobów `processing` po restarcie `core`, aby nie blokować kolejnych wysyłek.
- `TX scope`: dodano tryb `Transmit on all active interfaces` dla beaconów stacji i `WX` (GUI + runtime + walidacja + testy).
- `UI/Theming`: dodano paletę `Red Tactic`; `Map mask opacity` i style wiadomości `TX` korzystają z tokenów motywu zamiast sztywnych kolorów.
- `WX`: ujednolicono `WX TX Log` i zmieniono interwał odświeżania/wysyłki na listę minut zależną od `path` (z walidacją backendową).
- `Testy`: rozszerzono testy regresyjne dla backupu konfiguracji, SSE, TNC/outbound, schedulerów beacon/WX i nowych akcji w `Settings`.

## 1.7.27.dev - 01.05.2026

### Najważniejsze zmiany
- `Settings -> Configuration backup`: dodano nową sekcję do eksportu i importu snapshotu konfiguracji GUI.
- `Export konfiguracji`: dodano endpoint `GET /settings/config/export`, który generuje plik JSON z konfiguracją (`station`, `TNC`, `APRS-IS`, `WX`, `DIGI flows`, `objects/items/bulletins`, źródła map i wybrane ustawienia globalne).
- `Import konfiguracji`: dodano endpoint `POST /settings/config/import` z walidacją formatu/wersji backupu, limitem rozmiaru pliku (`5 MB`) i atomowym restore w transakcji SQLite.
- `Import konfiguracji`: naprawiono restore między instancjami z danymi runtime (zachowana spójność FK podczas podmiany tabel konfiguracyjnych).
- `Plik backupu`: nazwa eksportowanego pliku zawiera teraz `CALLSIGN-SSID` z `My Settings` (gdy SSID jest ustawione).
- `UX importu`: komunikaty błędów importu są prezentowane dłużej w modalu `Settings`, aby łatwiej odczytać szczegóły.
- `Integralność danych`: import odtwarza tylko tabele konfiguracyjne i whitelistę kluczy `app_settings`, a następnie wykonuje kontrolę relacji (`foreign_key_check`) przed zatwierdzeniem.
- `Testy`: dodano testy regresyjne backupu (`tests/test_config_backup.py`) oraz testy obecności nowych akcji w `Settings` (`tests/test_settings_maintenance.py`).

## 1.7.26.dev - 01.05.2026

### Najważniejsze zmiany
- `Traffic Monitor SSE`: zastąpiono pętlę per-klient jednym wspólnym producerem/broadcasterem snapshotów na proces.
- `SSE wydajność`: `get_traffic_snapshot()` wykonywane jest maksymalnie raz na tick (domyślnie `1s`) niezależnie od liczby klientów.
- `SSE payload`: zachowano kompatybilny format `data: <json>`; pełny event nie jest wysyłany, gdy payload się nie zmienił.
- `SSE heartbeat`: dodano lekki keepalive `: ping` (domyślnie co `25s`) dla stabilności połączeń za proxy.
- `SSE stabilność`: dodano limit klientów (`APRSBOX_TRAFFIC_STREAM_MAX_CLIENTS`, domyślnie `20`) z czytelnym logiem przy przekroczeniu.
- `SSE/NGINX`: endpoint zwraca nagłówki `text/event-stream`, `Cache-Control: no-cache`, `X-Accel-Buffering: no` oraz notatkę konfiguracyjną dot. `proxy_buffering/proxy_cache/proxy_read_timeout`.
- `Konfiguracja`: dodano parametry `APRSBOX_TRAFFIC_STREAM_TICK_SECONDS`, `APRSBOX_TRAFFIC_STREAM_HEARTBEAT_SECONDS`, `APRSBOX_TRAFFIC_STREAM_MAX_CLIENTS`.
- `Testy`: dodano testy jednostkowe broadcastera (fanout wielu klientów, brak emisji przy niezmienionym payloadzie, heartbeat, limit klientów, unsubscribe/cleanup).

## 1.7.24.dev - 01.05.2026

### Najważniejsze zmiany
- `TNC (SERIALL/KISS)`: usunięto ryzykowny bypass TX w trybie multi-interface; wysyłka serial przechodzi przez aktywny runtime monitora, co zapobiega kolizjom z pętlą RX.
- `Serial TX`: direct fallback przy aktywnym monitorze jest blokowany kontrolowanym błędem i czytelnym logiem (zamiast równoległego otwierania portu).
- `Serial port`: otwarcie używane przez direct TX nie czyści już bufora wejściowego (`flush_buffers=False`), aby TX nie kasował ramek RX.
- `Diagnostyka`: dodano logi start/stop readera RX, start/koniec TX z długością ramki oraz log błędu przetwarzania RX z wymuszonym reconnectem.
- `Testy`: rozszerzono testy regresyjne o KISS escape w TX, serializację równoległych TX, brak flush input buffer oraz scenariusz TX error -> reconnect -> dalszy RX.

## 1.7.21.dev - 30.04.2026

### Najważniejsze zmiany
- `WX TX Log`: ujednolicono widok z logiem TX stacji (status, błędy i podgląd ramki).
- `WX`: interwał odświeżania/wysyłki zmieniono na listę minut zależną od `path` (z walidacją po stronie backendu).

## 1.7.20.dev - 30.04.2026

### Najważniejsze zmiany
- Naprawiono problem, w którym po restarcie `core` beacony mogły przestać się planować z powodu zaległego joba `processing`.
- Dodano bezpieczne odblokowanie takiego joba przy starcie oraz log ostrzegawczy, że beacon nie został nadany.
- Zastosowano analogiczne zabezpieczenie dla `WX` (odzyskanie zaległego `processing` po restarcie i ostrzeżenie, że ramka nie została nadana).
- Uzupełniono diagnostykę `WX scheduler`, aby w logu było widać, który zaległy job blokuje kolejne enqueue.

## 1.7.16.dev - 28.04.2026

### Najważniejsze zmiany
- `My Settings` i `WX`: lista interfejsów nadajnika pokazuje tylko aktywne TNC i zawiera nową opcję `Transmit on all active interfaces`.
- Dodano tryb TX `single/all_active` dla konfiguracji stacji i WX (z migracją bazy: `station_settings.beacon_tx_scope`, `wx_config.beacon_tx_scope`).
- Outbound dla `beacon/status/object/message/WX` obsługuje `all_active` przez kolejkowanie osobnego joba na każdy aktywny interfejs.
- Schedulery `object` i `bulletin` uwzględniają nowy tryb targetu TX; dodano testy regresyjne dla trybu `all_active`.

## 1.7.15.dev - 27.04.2026

### Najważniejsze zmiany
- `Settings -> Global Settings`: dodano globalną paletę kolorów `Red Tactic` (obok istniejących motywów dzień/noc).
- `Messages`: styl bąbli wiadomości wychodzących (`TX`) został przepięty na tokeny motywu (bez sztywnego, lokalnie osadzonego zielonego RGBA).
- `Map` i `Station detail map`: sterowanie `Mask opacity` działa teraz przez nakładkę tintowaną kolorem aktywnego tematu/palety, zamiast globalnego przygaszania warstw kafli.

## 1.7.12 - 23.04.2026

### Stable release
- Wydanie stabilne z linii `dev`.

### Included development snapshots
- 1.7.1.dev
- 1.7.2.dev
- 1.7.4.dev
- 1.7.5.dev
- 1.7.7.dev
- 1.7.8.dev
- 1.7.11.dev

### Najważniejsze zmiany
- `WX / Domoticz`: poprawiono kompatybilność API, obsługę `base_url` (`z/bez /json.htm`), komunikaty błędów testu połączenia oraz stabilność testu/discovery/odczytu.
- `WX UI`: dopracowano przywracanie pozycji przewijania (`Edit`, `Save`, reload), uproszczono tabelę mapowania i ujednolicono szerokości kolumn `Required/Optional`.
- `Messages`: uszczelniono obsługę zapytań numerowanych i deduplikację `ACK`, utrzymując poprawne mapowanie numerów (`{1 -> ack1`).
- `TNC`: dodano `TX Min Gap` per interfejs oraz watchdog RX timeout dla `SERIALL` (z walidacją i wsparciem runtime).
- `My Settings`: dodano ręczny `Send status` wraz z endpointem i testami.
- `Map sources`: uproszczono widok listy źródeł i dopracowano kompaktowy układ tabel.
- Rozszerzono testy regresyjne dla obszarów `WX`, `Messages`, `TNC` i UI.

## 1.7.11.dev - 23.04.2026

### Najważniejsze zmiany
- `WX / Domoticz`: poprawiono kompatybilność API (`type=devices` dla testu połączenia, discovery i odczytu `rid`) oraz obsługę `base_url` z/bez końcówki `/json.htm`.
- `WX`: test połączenia zwraca teraz bardziej precyzyjny komunikat błędu z odpowiedzi źródła (zamiast wyłącznie ogólnego `Connection test failed.`).
- `WX`: dopracowano przywracanie pozycji przewijania dla `Edit source`, `Save source` i zwykłego reloadu strony (bez skoku na początek).
- `WX data mapping`: uproszczono widok tabeli (ukryto kolumny `Selector` i `Unit override` przy zachowaniu ich wartości w zapisie).
- `WX data mapping`: `Required parameters` i `Optional parameters` mają teraz identyczne szerokości kolumn dla spójnego, kompaktowego układu.
- Rozszerzono testy regresyjne `WX` o scenariusze integracji Domoticz (test połączenia, `base_url` z `/json.htm`, odczyt wartości).

## 1.7.8.dev - 20.04.2026

### Najważniejsze zmiany
- `Messages`: automatyczne `ACK` zachowuje teraz dokładny numer z odebranej ramki (`{1 -> ack1`, bez wymuszania `ack01`).
- Znormalizowany numer (`NN`) pozostaje używany wewnętrznie do deduplikacji i dopasowania historii wiadomości.
- Rozszerzono testy regresyjne dla przypadków jednocyfrowego numeru w `message/query` i generowania `ACK`.

## 1.7.7.dev - 20.04.2026

### Najważniejsze zmiany
- `TNC`: dodano per‑interfejs parametr `TX Min Gap (s)` (`0.2-1.2`, domyślnie `0.35`) w formularzu add/edit.
- Outbound respektuje `TX Min Gap` konkretnego TNC, co ogranicza kolizje ramek przy burstach (np. `ACK` vs `DIGI`).
- `Settings -> TNC`: usunięto pole `Notes`; dodano migrację i walidację `modems.tx_min_gap_seconds` oraz testy regresyjne.

## 1.7.5.dev - 19.04.2026

### Najważniejsze zmiany
- `Messages`: uszczelniono obsługę numerowanych zapytań APRS (w tym `?VER`) przy równoległym ruchu digi.
- Ograniczono lawinę `ack-duplicate` dla tej samej pary `sender + query_number` w krótkim oknie czasowym, aby nie przeciążać wspólnego kanału TX.
- Odpowiedź query (`query-version`) nie jest dublowana; pozostaje pojedyncza nawet przy wielu kopiach tej samej ramki po digi.
- Dodano test regresyjny dla burstu duplikatów query słyszanych przez różne zużyte hop-y (`*`) w path.

## 1.7.4.dev - 19.04.2026

### Najważniejsze zmiany
- `My Settings`: dodano ręczny przycisk `Send status` obok `Send beacon`.
- Dodano endpoint `POST /station/send-status` z analogicznym przepływem zapisu formularza i kolejkowania outbound (`status`).
- Uzupełniono tłumaczenia etykiety `Send status` (`en/pl/tlh`) oraz test szablonu `station`.
- `Settings -> Map sources`: usunięto kolumnę `Enabled` z listy źródeł.
- `Map sources`: dopracowano kompaktowy layout tabeli (szerokości kolumn, ikony akcji, spacing), żeby ograniczyć poziomy scroll.

## 1.7.2.dev - 19.04.2026

### Najważniejsze zmiany
- `TNC (SERIALL)`: dodano per‑interfejs ustawienie timeoutu watchdog RX (`0-600s`, krok `30s`).
- Wartość `0` wyłącza wymuszony reconnect po ciszy RX.
- Timeout jest stosowany przez runtime per TNC i respektowany po zmianie konfiguracji.

## 1.7.1.dev - 18.04.2026

### Najważniejsze zmiany
- `Messages`: opóźniony `ACK` (`ackNN`) może domknąć outbound oznaczony wcześniej jako `failed`.
- Po takim `ACK` status przechodzi na `acked`, ustawiany jest `acked_at`, a pola błędu są czyszczone.
- Dodano test regresyjny dla scenariusza późnego `ACK`.

## 1.7.0 - 18.04.2026

### Stable release
- Wydanie stabilne z linii `dev`.

### Included development snapshots
- 1.6.1.dev
- 1.6.2.dev
- 1.6.5.dev
- 1.6.6.dev

### Najważniejsze zmiany
- Dodano lokalny proxy/cache kafelków map (endpoint backendowy, przełącznik per źródło, statystyki i `Clear cache`).
- Rozszerzono parser APRS o pozycje `compressed` z `symbol overlay` oraz render overlayu w mapie i tabeli `Stations`.
- Wdrożono `Distance filter` w `DIGI Flow` (GUI + backend + runtime) wraz z walidacją i testami.

## 1.6.6.dev - 18.04.2026

### Najważniejsze zmiany
- Dodano `Distance filter` do `DIGI Flow` jako krok pipeline (1-3 strefy, logika OR).
- Wzmocniono walidację: poprawne zakresy `latitude/longitude`, `radius_km > 0`, pełne dane stref; filtr może wystąpić w flow tylko raz.
- Pakiety bez pozycji są traktowane jako `skipped/pass`.
- Dodano logi runtime i testy regresyjne; naprawiono `Add zone` w edytorze flow.

## 1.6.5.dev - 18.04.2026

### Najważniejsze zmiany
- Dodano pełną obsługę `symbol overlay` (`None`, `0-9`, `A-Z`) dla `Objects/Items` i `My Settings` (GUI, walidacja, zapis/odczyt, edycja, generowanie ramek).
- Overlay działa tylko dla tablicy `Alternate (\)`; dla `Primary (/)` jest automatycznie czyszczony.

## 1.6.2.dev - 17.04.2026

### Najważniejsze zmiany
- Parser APRS: obsługa `compressed` z overlayem (`0-9`, `A-Z`) oraz legacy `a-j -> 0-9`.
- Dodano defensyjną walidację `c/s/T` i doprecyzowano detekcję przypadków niejednoznacznych.
- Dodano render overlayu ikon APRS (mapa, szczegóły stacji, tabela `Stations`).
- Naprawiono odrzucanie legalnych ramek `compressed` z overlayem; dodano testy regresyjne.

## 1.6.1.dev - 17.04.2026

### Najważniejsze zmiany
- Dodano lokalny proxy/cache kafelków map z endpointem `GET /api/map/tiles/{source_id}/{z}/{x}/{y}`.
- `Settings -> Map sources`: przełącznik cache/proxy, statystyki per źródło i akcja `Clear cache`.
- Rozszerzono `map_sources` o pola cache oraz dodano migrację.
- Uporządkowano obsługę `root_path` dla widoków mapowych i pickerów.
- Wzmocniono bezpieczeństwo (upstream tylko z konfiguracji źródła) i wydajność statystyk (bez skanowania całego cache przy każdym renderze).
- Dodano testy regresyjne proxy/cache.

## 1.6.0 - 17.04.2026

### Stable release
- Wydanie stabilne z linii `dev`.

### Included development snapshots
- 1.5.1.dev
- 1.5.3.dev
- 1.5.4.dev
- 1.5.7.dev
- 1.5.8.dev

### Najważniejsze zmiany
- `Messages`: dopracowano obsługę `ACK/REJ` i ścieżek (`conversation path` / fallback `beacon_path`).
- Wzmocniono niezawodność runtime TNC (autorecovery, lepsza obsługa wyjątków, reconnect po błędach TX).
- `Stations`: dodano filtry, licznik stacji pogodowych i sortowanie.
- Dodano usprawnienia UX (m.in. przywracanie pozycji przewijania w `WX`) i rozszerzono testy regresyjne.

## 1.5.8.dev - 17.04.2026

### Najważniejsze zmiany
- Automatyczne `ACK` używa teraz ścieżki kontekstowo: ścieżka rozmowy, a gdy jej brak, fallback do `beacon_path`.
- `enqueue_ack_job` przyjmuje jawnie ścieżkę `ACK`.
- Naprawiono nadpisywanie ręcznie ustawionej ścieżki rozmowy przez ruch przychodzący i odpowiedzi automatyczne.
- Rozszerzono testy regresyjne dla wyboru ścieżki `ACK`.

## 1.5.7.dev - 17.04.2026

### Najważniejsze zmiany
- `Stations`: dodano kafelki filtrów (`All`, `Fixed`, `Mobile`, `Objects`, `Weather`) i licznik `Weather stations`.
- Dodano sortowanie tabeli (`Callsign`, `Last activity`, `Distance`) i domyślne sortowanie po najnowszej aktywności.
- Uporządkowano układ i responsywność panelu filtrów oraz zachowanie filtrów po odświeżeniu danych.
- Poprawiono klasyfikację stacji pogodowych w parserze APRS; dodano testy regresyjne UI/parsera.

## 1.5.4.dev - 16.04.2026

### Najważniejsze zmiany
- `WX`: automatyczne przywracanie pozycji przewijania po operacjach `POST`.
- `Messages`: doprecyzowano logowanie wadliwych ramek APRS (powód, `source`, fragment ramki).
- Wzmocniono odporność na błędy SQLite i defensywne logowanie, aby uniknąć `500` przy renderowaniu widoków.
- Naprawiono scenariusze z błędnym `source` powodujące wyjątki w runtime lub `Internal Server Error`.

## 1.5.3.dev - 16.04.2026

### Najważniejsze zmiany
- Dodano autorecovery runtime TNC po nieoczekiwanym zakończeniu tasku.
- Wzmocniono obsługę wyjątków i retry po `reconnect_delay`.
- Uporządkowano `stop/cleanup`, także po wcześniejszym wyjątku.
- Naprawiono przypadek błędu TX bez reconnectu; runtime zamyka teraz writer/FD, czyści bufory KISS i wymusza zdrowe odtworzenie połączenia.

## 1.5.1.dev - 16.04.2026

### Najważniejsze zmiany
- `Messages`: przychodzące APRS bez numeru (`{NN}`) są zapisywane i widoczne w rozmowach.
- Dla nienumerowanych wiadomości nie jest wysyłany `ACK` (zgodnie z protokołem).
- Dodano test regresyjny dla tego scenariusza.

## 1.5.0 - 16.04.2026

### Stable release
- Wydanie stabilne podsumowujące zmiany z gałęzi `dev`.

### Included development snapshots
- 1.4.70.DEV
- 1.4.71.DEV
- 1.4.72.DEV
- 1.4.73.DEV

### Najważniejsze zmiany
- Rozszerzono konfigurację map (`map_sources` w `Settings`, warstwa bazowa z DB).
- Dodano `Valid until (UTC)` dla obiektów i biuletynów z automatycznym wyłączaniem po wygaśnięciu.
- Wzmocniono niezawodność TNC serial (watchdog ciszy RX, `SERIAL/SERIALL`, fallback TX).
- Uporządkowano logowanie i czytelność GUI (`Logs`, dashboard `Gotowość stacji`, tytuły kart przeglądarki).

## 1.4.73.DEV - 16.04.2026

### Najważniejsze zmiany
- Dodano watchdog RX (150s ciszy) dla interfejsów serial TNC z wymuszonym reconnectem.
- Krytyczne zdarzenia TNC trafiają do głównego logu `system`.
- Rozszerzono kompatybilność typów modemu o `SERIAL` i `SERIALL` (runtime + GUI) oraz znormalizowano stare rekordy migracją.
- Usprawniono fallback TX i logowanie błędów wysyłki.
- Ujednolicono tytuły kart (`APRSBox: ZNAK-SSID`) i skompaktowano wybrane elementy dashboardu.

## 1.4.72.DEV - 15.04.2026

### Najważniejsze zmiany
- Dodano `Valid until (UTC)` dla `Objects` i `Bulletins/Announcements` (GUI + walidacja backendu + migracja `valid_until_utc`).
- Scheduler i runtime outbound respektują datę ważności i automatycznie wyłączają/pomijają rekordy po wygaśnięciu.
- Dodano sekcje `TX Log` dla obiektów i biuletynów.
- Główny widok `Logs` filtruje techniczne kategorie ruchu radiowego, pozostawiając log operacyjno-administracyjny.
- Uzupełniono tłumaczenia i testy regresyjne (log filtering).

## 1.4.71.DEV - 14.04.2026

### Najważniejsze zmiany
- `Settings`: dodano panel `Map sources` z modelem DB i operacjami CRUD + ustawianie domyślnego źródła i kolejności.
- Bazowa warstwa mapy jest pobierana z konfiguracji DB i używana spójnie w `Map`, `Station detail` i pickerach lokalizacji.
- Rozszerzono payload mapy o parametry zoom/subdomains.
- Uproszczono UI panelu `Map sources` i mechanikę kolejności źródeł.
- Zabezpieczono migrację do stanu z dokładnie jednym aktywnym źródłem domyślnym.

## 1.4.70.DEV - 14.04.2026

### Najważniejsze zmiany
- `Map`: dodano widget `Latest packet` z przełącznikiem `Show/Hide` i zapisem stanu w `localStorage`.
- Widget korzysta z istniejącego odświeżania mapy (bez dodatkowych requestów).
- Rozszerzono payload `/api/map/stations` o pola `QSY`.
- Ustabilizowano layout widgetu i dodano testy regresyjne (frontend + backend).

## 1.4.69 - 14.04.2026

### Stable release
- Wydanie stabilne zbierające wcześniejsze iteracje rozwojowe.

### Included development snapshots
- 1.4.67.DEV
- 1.4.68.DEV

### Najważniejsze zmiany
- Rozbudowano `Station Readiness` i ujednolicono statusy/badge.
- Dodano stronę `Changelog` i pozycję menu w sidebarze.
- Usprawniono konfigurację routingu pakietów (numeracja, kolejność, widok tabeli).
- Uzupełniono obsługę `REJ` w wiadomościach APRS.
- Poprawiono przekazywanie wybranego kanału aktualizacji do `update.sh` (`--git-branch`).

## 1.4.68.DEV - 14.04.2026

### Najważniejsze zmiany
- `Station Readiness`: dodano `WX callsign`, listę `Active interfaces` i sekcję `Enabled services` ze statusami.
- Dashboard i sidebar zostały skompaktowane; dodano przełączanie zegara `UTC/LT` z zapamiętaniem w `localStorage`.
- Uporządkowano etykiety i kolejność pozycji w checklistach statusowych.
- `Settings`: `Global Settings` i `Application update` w układzie 2-kolumnowym; `Danger zone` przeniesiono na dół.
- Zaktualizowano testy dashboardu i poprawiono przekazywanie kanału aktualizacji do `update.sh`.

## 1.4.67.DEV - 14.04.2026

### Najważniejsze zmiany
- `Packet Routing Flows`: dodano numerację reguł i zmianę kolejności (`góra/dół`) z zapisem do DB.
- Dodano pełną obsługę statusu `REJ` dla wiadomości APRS (`REJ` kończy proces wysyłki jak `ACK`).
- Dodano stronę `Changelog` i pozycję `Changelog` w sidebarze.
- Uproszczono widok tabeli routingu i poprawiono kilka zachowań UI (`Edit TNC`, `Global WX Configuration`).

## 1.4.66 - 12.04.2025

### Najważniejsze zmiany
- Dodano cardioide.
- Wprowadzono poprawki mapy.
