# Kanán · Auxilio comunitario sin conexión

PWA ligera de emergencias comunitarias hecha con **Django 4.2 + SQLite**.
Funciona sin internet después de la primera carga: guías de primeros auxilios,
contingencias por lluvia e inundación, directorio local, refugios y un botón SOS
con confirmación.

Este documento reúne **todo el contexto del proyecto**: qué se construyó, por
qué, cómo está organizado, cómo se administra el contenido, cómo funciona el
modo offline, cómo se prueba y cómo se despliega.

---

## Índice

1. [Resumen y contexto](#1-resumen-y-contexto)
2. [Funciones para la comunidad](#2-funciones-para-la-comunidad)
3. [Stack y decisiones técnicas](#3-stack-y-decisiones-técnicas)
4. [Instalación y arranque](#4-instalación-y-arranque)
5. [Estructura del proyecto](#5-estructura-del-proyecto)
6. [Modelo de datos](#6-modelo-de-datos)
7. [Rutas y endpoints](#7-rutas-y-endpoints)
8. [Panel de administración](#8-panel-de-administración)
9. [Cómo llega el contenido al usuario](#9-cómo-llega-el-contenido-al-usuario)
10. [Arquitectura offline](#10-arquitectura-offline)
11. [Diseño y decisiones de interfaz](#11-diseño-y-decisiones-de-interfaz)
12. [Contenido inicial](#12-contenido-inicial)
13. [Pruebas](#13-pruebas)
14. [Despliegue en producción](#14-despliegue-en-producción)
15. [Mantenimiento y recetas](#15-mantenimiento-y-recetas)
16. [Solución de problemas](#16-solución-de-problemas)
17. [Limitaciones y responsabilidad](#17-limitaciones-y-responsabilidad)
18. [Registro de esta implementación](#18-registro-de-esta-implementación)
19. [Próximos pasos posibles](#19-próximos-pasos-posibles)

---

## 1. Resumen y contexto

El punto de partida fue un diseño exportado de Stitch
(`stitch_auxiliocom_pwa_de_emergencias.zip`) con cinco pantallas y un
`DESIGN.md`. La carpeta original se conserva en
`stitch_auxiliocom_pwa_de_emergencias/` como referencia visual; la app no
depende de esos archivos.

El objetivo era una aplicación para comunidades con internet frágil o nulo:

- Que cargue rápido y gaste pocos datos.
- Que una vez descargada siga funcionando en modo avión.
- Que las llamadas de emergencia estén a un toque.
- Que el contenido lo pueda editar personal no técnico desde un panel.
- Que no dependa de CDN, Tailwind, Google Fonts ni servicios externos.

La marca elegida es **Kanán** (“cuidar” en maya), con el subtítulo
“Auxilio comunitario”. El nombre aparece en el diseño original y se mantuvo.

> **Estado actual:** funcional y probado. Servidor de desarrollo en
> `http://127.0.0.1:8000/`, 28 pruebas automáticas pasando y Lighthouse con
> 100 en accesibilidad, buenas prácticas y SEO.

---

## 2. Funciones para la comunidad

### Inicio y SOS (`/`)

- Botón SOS con **pulsación sostenida de 2 segundos** para llamar a la línea
  principal (911 por defecto).
- Un toque normal abre un diálogo de confirmación accesible.
- Accesos directos a Protección Civil y Centro de Salud.
- Buscador en vivo que funciona sin red usando un índice local.
- Módulos por categoría: fauna ponzoñosa, clima y desastres, primeros auxilios,
  preparación.
- Guía destacada con un “sí” y un “no” de alto impacto.
- Barra de estado del respaldo local y progreso de descarga.
- Banner de alerta comunitaria editable.

### Guías (`/guias/`)

- Listado completo con búsqueda y filtros por categoría sin recargar.
- Tarjetas con título, subtítulo, resumen, riesgo y número de pasos.
- Filtrado en el cliente cuando ya se cargó la página; el servidor también
  filtra con `?q=` y `?categoria=` como respaldo.

### Detalle de guía (`/guias/<slug>/`)

- Pasos numerados con iconos y texto que acepta `**negritas**`.
- Checklist por paso guardado en `localStorage`; se conserva al cerrar la app.
- Barra de progreso y botón para reiniciar.
- Aviso crítico antes de empezar.
- Señales de alarma y sección “Lo que nunca debes hacer”.
- Antídoto/tratamiento con contacto directo.
- Fases para contingencias: **antes / durante / después** (pestañas).
- Botón de llamada al final con el número de la guía o el 911.
- Guías relacionadas.
- Enlace “Abrir en la app” desde el admin para revisar la vista publicada.

### Directorio (`/directorio/`)

- Contactos con teléfono, horario, distancia y etiqueta.
- Botón `tel:` por contacto; la llamada usa red celular de voz, no datos.
- Buscador local de contactos.
- Refugios con elevación, distancia, notas y estado abierto/cerrado.
- Recordatorio de que los números deben verificarse antes de difundir la app.

### Centro offline (`/offline/`)

- Porcentaje y lista de páginas guardadas.
- Botón **Descargar contenido** / **Actualizar contenido**.
- Progreso de descarga y última sincronización.
- Estado del service worker y versión de caché.
- Espacio usado y botón para pedir almacenamiento persistente.
- Botón para borrar la caché.
- Instalación como app (PWA).
- Simulador visual de modo avión para demos.
- Explicación de cómo se guarda el contenido.

### Página sin conexión (`/sin-conexion/`)

Se muestra cuando se navega a una página que no estaba descargada y no hay red.
Ofrece volver al inicio, ver guías o abrir el directorio.

---

## 3. Stack y decisiones técnicas

| Pieza | Elección | Motivo |
| --- | --- | --- |
| Backend | Django 4.2 | El entorno tiene Python 3.9; Django 5 exige 3.10+. |
| Base de datos | SQLite | Cero administración, suficiente para contenido de una comunidad. |
| Frontend | HTML server-rendered + CSS propio | Liviano, cacheable y legible sin JavaScript. |
| Estilos | `static/core/css/app.css` | Sin Tailwind ni CDN; un solo archivo. |
| Iconos | SVG inline desde `core_tags.py` | Sin fuente de iconos externa; viajan dentro del HTML. |
| Tipografía | Fuentes del sistema | Sin Google Fonts ni descargas adicionales. |
| Offline | Service worker + Cache API | Guarda el shell, las páginas y el índice de búsqueda. |
| Producción | WhiteNoise | Sirve estáticos comprimidos sin Nginx obligatorio. |
| Iconos PWA | Pillow (`scripts/make_icons.py`) | Genera PNG 192/512/maskable/apple sin archivos binarios a mano. |

Decisiones relevantes:

- **Sin CDN.** Todo se sirve desde el mismo origen para que el service worker
  pueda cachearlo y para que la app no dependa de terceros caídos.
- **Contenido en el servidor.** Las páginas se renderizan en Django; el service
  worker guarda el HTML tal cual. Así el modo offline no requiere una API
  compleja.
- **Búsqueda local.** El índice se genera en `/api/search-index/` y se guarda en
  caché y `localStorage`.
- **Checklists locales.** No hay cuentas de usuario para la comunidad; el
  progreso vive en el dispositivo.
- **Estado honesto.** No se afirma tener “red mesh” ni funciones que no existen.
  El indicador muestra páginas realmente guardadas.
- **Números de ejemplo.** El contenido inicial usa `555-xxxx`; deben
  reemplazarse desde el admin antes de distribuir la app.

---

## 4. Instalación y arranque

### Requisitos

- Python 3.9 o superior.
- `pip`.
- Navegador moderno (Chrome, Edge, Safari, Firefox).

### Desarrollo

```bash
python3 -m pip install -r requirements.txt
python3 manage.py migrate
python3 manage.py seed_content
python3 manage.py createsuperuser
python3 manage.py runserver
```

Abrir <http://127.0.0.1:8000/>.

Para probar desde un teléfono en la misma red:

```bash
python3 manage.py runserver 0.0.0.0:8000
```

> **Service workers solo funcionan en `https://` o `localhost`.** Por IP local en
> HTTP la app se ve, pero no se registra el service worker y no habrá modo
> offline real. La propia interfaz muestra “Requiere HTTPS o localhost”.

### Dependencias

`requirements.txt`:

```text
Django>=4.2,<5.0
whitenoise>=6.6,<7.0
Pillow>=10.0
```

### Variables de entorno

| Variable | Default | Uso |
| --- | --- | --- |
| `DJANGO_DEBUG` | `1` | `0` en producción. |
| `DJANGO_SECRET_KEY` | llave insegura de desarrollo | Cambiar en producción. |
| `DJANGO_ALLOWED_HOSTS` | `*` con DEBUG, vacío sin DEBUG | Hosts separados por coma. |
| `DJANGO_CSRF_TRUSTED_ORIGINS` | vacío | Orígenes del admin detrás de proxy. |
| `DJANGO_SECURE_COOKIES` | `1` con DEBUG=0 | Poner `0` solo en redes internas sin HTTPS. |

---

## 5. Estructura del proyecto

```text
.
├── config/
│   ├── settings.py          Ajustes Django, WhiteNoise, idioma, estáticos.
│   ├── urls.py              Admin + rutas de core + handler 404.
│   ├── asgi.py / wsgi.py    Puntos de entrada.
│
├── core/
│   ├── models.py            Categorías, guías, pasos, fases, avisos, síntomas,
│   │                        contactos, refugios, líneas y alertas.
│   ├── admin.py             Panel con secciones por categoría, filtros,
│   │                        inlines, vista previa y selectores de icono.
│   ├── views.py             Páginas, APIs, service worker y manifiesto.
│   ├── urls.py              Rutas de la app.
│   ├── apps.py              Nombre visible “Contenido de Kanán”.
│   ├── templatetags/
│   │   └── core_tags.py     Iconos SVG inline, negritas, dígitos para tel:.
│   ├── management/commands/
│   │   └── seed_content.py  Contenido inicial idempotente.
│   ├── migrations/          0001 inicial, 0002 proxies, 0003 opciones,
│   │                        0004 etiquetas de tipo.
│   └── tests.py             28 pruebas de páginas, APIs, admin y estáticos.
│
├── templates/
│   ├── base.html            Shell: head, header, alerta, footer, diálogo, toast.
│   ├── partials/
│   │   ├── bottom_nav.html  Navegación inferior.
│   │   └── guide_card.html  Tarjeta reutilizable de guía.
│   └── core/
│       ├── dashboard.html
│       ├── guide_list.html
│       ├── guide_detail.html
│       ├── directory.html
│       ├── offline.html
│       ├── offline_fallback.html
│       └── 404.html
│
├── static/core/
│   ├── css/app.css          Sistema visual completo.
│   ├── fonts/               Montserrat variable (woff2) + licencia OFL.
│   ├── js/config.js         Versión y nombres de caché compartidos.
│   ├── js/app.js            SOS, búsqueda, filtros, checklists, descarga,
│   │                        instalación, estado de red y simulador offline.
│   ├── js/sw.js             Service worker.
│   ├── manifest.webmanifest Manifiesto PWA.
│   └── img/                 logo-mark.svg, favicon SVG e iconos 192, 512,
│                            maskable y apple-touch.
│
├── scripts/make_icons.py    Regenera los iconos desde logo-mark.svg
│                            (Pillow + ImageMagick).
├── stitch_auxiliocom_pwa_de_emergencias/
│                            Diseño original de Stitch (referencia).
├── db.sqlite3               Base local (no se versiona).
├── requirements.txt
├── .gitignore
├── manage.py
└── README.md                Este documento.
```

### Archivos clave

| Archivo | Qué hace |
| --- | --- |
| `core/models.py` | Fuente de verdad del contenido. |
| `core/admin.py` | Experiencia de edición para el equipo. |
| `core/views.py` | Contexto de cada pantalla y endpoints de datos. |
| `templates/core/guide_detail.html` | Pasos, checklist, fases y llamadas. |
| `static/core/js/app.js` | Toda la interacción del cliente. |
| `static/core/js/sw.js` | Estrategia offline. |
| `static/core/css/app.css` | Diseño responsive y accesible. |
| `core/management/commands/seed_content.py` | Contenido demostrativo. |

---

## 6. Modelo de datos

### Category (categoría)

Agrupa las guías en el inicio y en los filtros.

| Campo | Tipo | Para qué |
| --- | --- | --- |
| `name` | texto 60 | Nombre visible: “Fauna ponzoñosa”. |
| `slug` | slug único | Identificador para `/guias/?categoria=fauna`. |
| `icon` | texto 40 | Icono SVG inline. |
| `accent` | elección | Color: red, blue, green, amber, slate. |
| `description` | texto 160 | Frase corta en la tarjeta del módulo. |
| `order` | entero | Orden en el inicio. |

### Guide (guía)

Es el contenido principal. Cada guía pertenece a una categoría.

| Campo | Tipo | Para qué |
| --- | --- | --- |
| `category` | FK Category | Categoría a la que pertenece. |
| `title` | texto 100 | Título visible y usado en búsqueda. |
| `slug` | slug único | URL `/guias/<slug>/`. |
| `subtitle` | texto 120 | Segunda línea: “Centruroides”. |
| `summary` | texto 260 | Resumen de la tarjeta y del buscador. |
| `kind` | elección | Atención inmediata, contingencia o preparación. |
| `risk` | elección | Crítico, urgente, precaución o información. |
| `icon` | texto 40 | Icono de la tarjeta y del detalle. |
| `keywords` | texto 260 | Palabras separadas por comas para buscar. |
| `critical_note` | texto | Aviso destacado antes de los pasos. |
| `antidote_title` | texto 140 | Tratamiento específico (opcional). |
| `antidote_note` | texto | Explicación del tratamiento. |
| `antidote_stock` | texto 100 | Estado del suministro. |
| `antidote_contact` | FK DirectoryContact | Dónde conseguirlo. |
| `call_label` | texto 100 | Texto del botón de llamada. |
| `call_number` | texto 40 | Número propio de la guía. |
| `is_featured` | booleano | Aparece como guía de alto impacto. |
| `order` | entero | Orden en listados. |
| `created_at` / `updated_at` | fecha | Automáticos y de solo lectura. |

### GuidePhase (fase)

Solo para contingencias. Permite agrupar los pasos en antes/durante/después.

| Campo | Para qué |
| --- | --- |
| `guide` | Guía a la que pertenece. |
| `slug` | `antes`, `durante`, `despues`. |
| `label` | “Antes”, “Durante”, “Después”. |
| `short_label` | “Resguardo”, “Activo”, “Evaluación”. |
| `order` | Orden de las pestañas. |

### GuideStep (paso)

| Campo | Para qué |
| --- | --- |
| `guide` | Guía contenedora. |
| `phase` | Fase opcional. |
| `order` | Número del paso. |
| `kicker` | Etiqueta superior: “PRESIÓN DIRECTA”. |
| `title` | Título del paso. |
| `body` | Instrucciones; acepta `**negritas**`. |
| `icon` | Icono del paso. |
| `confirm_label` | Texto del checklist; si está vacío, el paso no tiene casilla. |
| `is_critical` | Resalta el paso en rojo. |

### GuideWarning (advertencia)

Texto corto de “lo que nunca debes hacer”. Se muestran como lista con un
icono de equis.

### GuideSymptom (señal de alarma)

Texto corto de signos que obligan a llamar al 911.

### DirectoryContact (contacto)

| Campo | Para qué |
| --- | --- |
| `name`, `role`, `description` | Identidad y explicación. |
| `phone` | Número visible y usado en `tel:`. |
| `tag` | Etiqueta: “URGENCIAS 24/7”. |
| `accent`, `icon` | Apariencia. |
| `address`, `distance`, `hours` | Ubicación y horario. |
| `available_24h` | Muestra “24 h”. |
| `order` | Orden en el directorio. |

### EmergencyLine (línea de emergencia)

| Campo | Para qué |
| --- | --- |
| `label`, `number`, `description` | Nombre y número. |
| `is_primary` | Alimenta el botón SOS. |
| `order` | Orden de aparición. |

### Shelter (refugio)

| Campo | Para qué |
| --- | --- |
| `name`, `address` | Identidad y ubicación. |
| `elevation`, `distance` | Datos útiles en inundación. |
| `notes`, `phone` | Indicaciones y contacto. |
| `is_open` | Estado visible y conteo del inicio. |
| `order` | Orden. |

### Alert (alerta comunitaria)

| Campo | Para qué |
| --- | --- |
| `title`, `message` | Texto del banner superior. |
| `level` | info, warning o critical. |
| `link_label`, `link_url` | Enlace opcional. |
| `is_active` | Solo una se muestra; se puede desactivar. |

### Vistas proxy del admin

`FaunaPonzonosaGuide`, `ClimaDesastresGuide`, `PrimerosAuxiliosGuide` y
`PreparacionGuide` son **modelos proxy**: no crean tablas ni duplican datos.
Solo le dan al admin una sección con filtro fijo por categoría. Comparten la
misma tabla `core_guide`.

---

## 7. Rutas y endpoints

| Método | Ruta | Nombre | Función |
| --- | --- | --- | --- |
| GET | `/` | `core:dashboard` | Inicio, SOS, buscador y módulos. |
| GET | `/guias/` | `core:guide_list` | Listado con `?q=` y `?categoria=`. |
| GET | `/guias/<slug>/` | `core:guide_detail` | Detalle; acepta `?fase=`. |
| GET | `/directorio/` | `core:directory` | Contactos, refugios y líneas. |
| GET | `/offline/` | `core:offline` | Centro de descarga y estado. |
| GET | `/sin-conexion/` | `core:offline_fallback` | Página de respaldo sin red. |
| GET | `/api/search-index/` | `core:search_index` | Índice JSON para búsqueda local. |
| GET | `/api/offline-manifest/` | `core:offline_manifest` | Lista de URLs a descargar. |
| GET | `/sw.js` | `core:service_worker` | Service worker con scope raíz. |
| GET | `/manifest.webmanifest` | `core:web_manifest` | Manifiesto PWA. |
| GET | `/admin/` | Django admin | Panel de contenido. |

El service worker se sirve desde Django (no desde `/static/`) para poder
enviar `Service-Worker-Allowed: /` y controlar todo el sitio.

---

## 8. Panel de administración

### Entrar

```bash
python3 manage.py createsuperuser
python3 manage.py runserver
```

Abrir <http://127.0.0.1:8000/admin/> e iniciar sesión. El enlace “Administrar
contenido” también aparece en el pie de la app cuando la sesión es de staff.

> **Usuario de demostración local.** La base `db.sqlite3` de este entorno trae
> `demo_admin` con la contraseña `Demo-Kanan-2026` para revisar el panel sin
> crear nada. Es solo para desarrollo: **cámbiala o bórrala antes de publicar**
> con `python3 manage.py changepassword demo_admin` o
> `python3 manage.py shell -c "from django.contrib.auth import get_user_model; get_user_model().objects.filter(username='demo_admin').delete()"`.

### Secciones

El panel agrupa el contenido en **Contenido de Kanán**:

| Sección | Qué administra |
| --- | --- |
| **Fauna ponzoñosa** | Solo guías de alacrán, víbora, abeja, etc. |
| **Clima y desastres** | Solo guías de inundación y contingencias. |
| **Primeros auxilios** | Solo guías de hemorragia, RCP, atragantamiento. |
| **Preparación** | Solo guías de mochila 72 h y preparación. |
| **Todas las guías** | Todas, con filtro de categoría. |
| **Categorías** | Crear/editar categorías y ver cuántas guías tienen. |
| **Contactos del directorio** | Teléfonos y fichas del directorio. |
| **Líneas de emergencia** | La línea principal del SOS y las secundarias. |
| **Refugios** | Puntos de reunión y su estado. |
| **Alertas comunitarias** | Banner superior de la app. |

Cada sección de categoría tiene su propio botón **Agregar**, su buscador y sus
filtros por **nivel de riesgo**, **tipo** y **destacada en el inicio**, además
de navegación por fecha de actualización.

### Crear una guía desde una categoría

1. Entrar a, por ejemplo, **Fauna ponzoñosa**.
2. Pulsar **Agregar guía de fauna ponzoñosa**.
3. Llenar **1. Identidad de la guía**:
   - **Título**: lo que verá la persona (“Picadura de alacrán”).
   - **Identificador**: se genera del título; define la URL.
   - **Subtítulo**: apoyo corto (“Centruroides”).
   - **Tipo**: atención inmediata, contingencia o preparación.
   - **Nivel de riesgo**: crítico, urgente, precaución o información.
   - **Icono**: selector con nombres en español.
   - **Resumen**: una frase clara; aparece en la tarjeta y el buscador.
   - **Palabras clave**: separadas por comas; alimentan la búsqueda.
   - **Destacada en el inicio**: para la guía de alto impacto.
   - **Orden**: posición en los listados.
4. Llenar **2. Aviso y llamada**:
   - **Aviso inicial**: recuadro antes de los pasos; acepta `**negritas**`.
   - **Texto del botón de llamada** y **Número de emergencia**: si se dejan
     vacíos se usa la línea principal (911).
5. Opcional: **3. Antídoto o tratamiento específico**.
6. Agregar **pasos** en el inline **Pasos de la guía**:
   - `Orden`, `Fase` (solo contingencias), `Etiqueta`, `Título`, `Icono`,
     `Instrucciones`, `Texto para confirmar` y `Paso crítico`.
   - Si `Texto para confirmar` está vacío, el paso no tendrá casilla.
7. Agregar **fases** solo si es una contingencia (antes/durante/después).
8. Agregar **lo que no se debe hacer** y **señales de alarma**.
9. Pulsar **Guardar**.
10. En **4. Cómo se ve en la app**, usar **Abrir en la app ↗** para revisar la
    guía publicada.

> **La categoría no se muestra en estas secciones**: se asigna automáticamente
> según la sección desde la que se creó. Para mover una guía de categoría, usar
> **Todas las guías**.

> **No hay borrador/publicación diferida.** Al guardar, el contenido queda
> visible para la comunidad en la siguiente carga o descarga.

### Filtros disponibles

- **Nivel de riesgo**: crítico, urgente, precaución, información.
- **Tipo**: atención inmediata, contingencia, preparación.
- **Destacada en el inicio**: sí/no.
- **Fecha de actualización**: jerarquía por año/mes/día.
- **Buscador**: título, resumen, palabras clave, identificador y categoría.
- **Acciones masivas**: eliminar seleccionadas (con confirmación).

### Contactos, refugios y líneas

- **Contactos**: nombre, función, etiqueta, teléfono, descripción, dirección,
  distancia, horario, disponibilidad 24 h, color, icono y orden. Aparecen en
  `/directorio/` con botón de llamada.
- **Líneas de emergencia**: la marcada como **principal** alimenta el SOS del
  inicio y el botón final de las guías sin número propio.
- **Refugios**: nombre, dirección, elevación, distancia, notas, teléfono,
  estado abierto/cerrado y orden. Los abiertos se cuentan en el inicio.
- **Alertas**: una alerta activa se muestra como banner en todas las páginas.
  Desactivarla cuando pase la contingencia.

### Permisos

- El superusuario puede todo.
- Para un editor sin acceso total: crear un usuario en **Usuarios**, marcar
  **Es staff** y asignarle permisos sobre los modelos de `core`. Sin “Es
  staff” no puede entrar al admin.
- El admin solo es accesible con sesión; la app pública es de lectura.

---

## 9. Cómo llega el contenido al usuario

```text
Admin (SQLite)
   │
   ├── views.py arma el contexto (categorías, guías, pasos, contactos…)
   │
   ├── templates renderizan HTML en el servidor
   │
   ├── app.js mejora la experiencia (búsqueda, filtros, checklist, SOS)
   │
   └── sw.js guarda HTML/estáticos y sirve sin red
```

- El **título** aparece en la tarjeta, el detalle, el `<title>` y la búsqueda.
- El **resumen** aparece en la tarjeta y en el índice de búsqueda.
- Las **palabras clave** alimentan el buscador sin mostrarse.
- El **riesgo** define la etiqueta y el color del aviso.
- El **icono** se dibuja inline; si el nombre no existe, se usa un escudo.
- Los **pasos con `confirm_label`** forman el checklist y el total de pasos.
- Las **fases** solo se muestran si la guía tiene fases registradas.
- El **aviso inicial** y el **antídoto** solo aparecen si tienen contenido.
- Los **contactos** se enlazan con `tel:` usando solo dígitos y `+`.
- La **línea principal** se usa en el SOS y como número por defecto.
- Los **refugios abiertos** se cuentan en el inicio y se listan en directorio.

---

## 10. Arquitectura offline

### Cachés

Los nombres se derivan de `KANAN_VERSION` en `static/core/js/config.js`:

```js
const KANAN_VERSION = "v1";
// kanan-shell-v1  → interfaz, CSS, JS, iconos y páginas base
// kanan-pages-v1  → páginas y APIs descargadas por la app
```

Al subir `KANAN_VERSION` (`v2`, `v3`…), el service worker crea cachés nuevas y
borra las viejas en `activate`.

### Service worker (`/sw.js`)

- **Install**: precarga 14 recursos del shell:
  `/`, `/guias/`, `/directorio/`, `/offline/`, `/sin-conexion/`,
  `/manifest.webmanifest`, CSS, `config.js`, `app.js`, favicon y los 4 iconos.
  Cada recurso se guarda individualmente para que un fallo no rompa la
  instalación.
- **Activate**: elimina cachés `kanan-*` que no sean las actuales y toma control
  con `clients.claim()`.
- **Navegaciones**: *stale-while-revalidate*. Sirve la página guardada al
  instante y la actualiza en segundo plano. Usa `ignoreSearch` para que
  `/guias/?q=rcp` reutilice `/guias/`.
- **Estáticos**: *cache-first*; si falta, descarga y guarda.
- **API**: *stale-while-revalidate* en `kanan-pages-v1`; si no hay red devuelve
  un JSON vacío controlado.
- **Sin red y sin página**: devuelve `/sin-conexion/`.
- **Exclusiones**: `/admin/` y `/sw.js` nunca se cachean.

### Descarga del contenido

`app.js`:

1. Pide `/api/offline-manifest/` (5 páginas base + 8 guías + índice = 14 URLs).
2. Descarga cada URL y la guarda en `kanan-pages-v1`.
3. Actualiza el porcentaje y la lista de “Contenido guardado”.

La descarga se puede lanzar:

- Manualmente con **Descargar contenido**.
- Automáticamente una vez al día, 4 segundos después de cargar, si hay red y no
  está activado “Ahorro de datos” ni una conexión 2G/slow-2G.

### Búsqueda sin red

- `/api/search-index/` devuelve un JSON con título, resumen, palabras clave y
  URL de cada guía.
- Se guarda en caché y en `localStorage` (`kanan:searchIndex`).
- El buscador del inicio filtra localmente y muestra hasta 6 resultados.
- Si el índice no está, cae al `localStorage` y luego a una lista vacía.

### Claves de almacenamiento

| Clave | Dónde | Contenido |
| --- | --- | --- |
| `kanan:checklist:<slug>` | localStorage | IDs de pasos marcados. |
| `kanan:manifest` | localStorage | Último manifiesto offline. |
| `kanan:searchIndex` | localStorage | Índice de búsqueda con fecha. |
| `kanan:lastSync` | localStorage | Última descarga completa. |
| `kanan:autoWarm` | localStorage | Última descarga automática. |
| `kanan:swCheck` | localStorage | Última comprobación del SW. |
| `kanan:demo` | sessionStorage | Simulador de modo avión. |

### Instalación

El manifiesto declara `standalone`, `start_url: /`, colores `#0b0f17` y atajos
a inicio, guías y directorio. En Android/Chrome aparece “Instalar aplicación”;
en iPhone se usa **Compartir → Añadir a pantalla de inicio** (la app muestra
esas instrucciones si no hay `beforeinstallprompt`).

### Requisito de HTTPS

El service worker **no se registra en HTTP salvo en `localhost`**. Para probar
en un teléfono real se necesita HTTPS. Opciones: desplegar en un host con TLS,
usar un túnel HTTPS o un certificado local de confianza.

---

## 11. Diseño y decisiones de interfaz

- **Mobile-first** con ancho máximo de contenido y navegación inferior fija.
- **Tema claro “Organic Balance & Vitality”** (rediseño Stitch, nov 2026):
  lienzo crema `#f6f3ee`, superficies blancas, oliva `#3e4b28` para
  información/acción segura y terracota `#bd6b4d` para emergencia. Los
  nombres históricos de las variables (`--red`, `--blue`, `--green`,
  `--amber`) se conservan para no tocar el HTML; sólo cambian sus valores.
- **Capa de tema aislada**: la paleta nueva vive en un bloque `:root` al final
  de `app.css`, de modo que el resto de la hoja sigue siendo el sistema
  funcional original y se puede revertir borrando ese bloque.
- **Tipografía propia, sin CDN**: **Montserrat** (la familia del logotipo)
  viaja como woff2 variable en `static/core/fonts/` con licencia OFL. Se sirve
  desde el propio proyecto, así que funciona sin conexión y no hay peticiones
  a Google Fonts.
- **Identidad Kanán**: el logotipo (mano, hojas y cruz) vive en
  `static/core/img/logo-mark.svg` y se usa en cabecera, pie, favicon e iconos
  PWA. La cabecera combina la marca con el wordmark en Montserrat 800.
- **Sin emojis**: los chips de situaciones frecuentes usan los iconos SVG
  inline del proyecto (insecto, alerta, olas, gota, pulso). Se retiraron
  también la telemetría “0 ms” y la etiqueta “RAM cache” para evitar adornos
  que parecían generados por IA.
- **Iconos PWA regenerados** desde el logotipo vectorial con
  `scripts/make_icons.py` (Pillow + ImageMagick).
- **Iconos SVG inline**: 38 iconos de trazo, sin sprite externo.
- **Botones grandes** para uso con una mano y en tensión.
- **SOS con pulsación sostenida** para evitar llamadas accidentales, más
  diálogo de confirmación.
- **Checklist persistente** para no perder el progreso al cerrar.
- **Fases con pestañas** para contingencias.
- **Accesibilidad**:
  - Enlace “Saltar al contenido”.
  - `aria-live` en resultados y avisos.
  - Diálogo nativo `<dialog>` con alternativa `confirm()`.
  - Foco visible, etiquetas `sr-only` y contraste revisado.
  - Soporte de `prefers-reduced-motion`.
  - Lighthouse: 100 en accesibilidad, buenas prácticas y SEO.
- **Estados honestos**: “SIN RESPALDO”, “RESPALDO PARCIAL”, “OFFLINE ACTIVO”,
  “SIN RED” y versión de caché real.
- **Sin promesas falsas**: no se menciona una “red mesh” inexistente; se explica
  que las llamadas usan la red celular de voz.
- **Tres pantallas rediseñadas** a partir del export de Stitch:
  - Inicio con tarjeta SOS terracota, buscador con chips de situaciones
    frecuentes, bento 2 × 2 de módulos y tarjeta de respaldo local con
    porcentaje real de páginas cacheadas.
  - Búsqueda con botón de regreso circular, telemetría “0 ms latencia
    offline”, filtros por categoría y tarjetas de resultado etiquetadas por
    urgencia.
  - Guía paso a paso con migaja, banner crítico, pestañas de fase, progreso
    persistente, tarjetas 01–04, señales de alarma, “lo que nunca debes
    hacer” y antídoto.
- **Referencias del rediseño**: las capturas y el `code.html` originales se
  conservan en `stitch_auxiliocom_pwa_de_emergencias/` para comparar.

---

## 12. Contenido inicial

`python3 manage.py seed_content` crea, sin sobrescribir lo existente:

### Categorías

1. Fauna ponzoñosa (rojo, icono insecto).
2. Clima y desastres (azul, olas).
3. Primeros auxilios (rojo, pulso).
4. Preparación (verde, mochila).

### Guías (8)

| Guía | Categoría | Riesgo |
| --- | --- | --- |
| Picadura de alacrán | Fauna ponzoñosa | Crítico |
| Mordedura de víbora | Fauna ponzoñosa | Crítico |
| Picadura de abeja o avispa | Fauna ponzoñosa | Urgente |
| Hemorragia severa | Primeros auxilios | Crítico |
| RCP en adulto | Primeros auxilios | Crítico |
| Atragantamiento | Primeros auxilios | Urgente |
| Inundación repentina (fases antes/durante/después) | Clima y desastres | Crítico |
| Mochila de emergencia 72 h | Preparación | Información |

### Otros datos

- 8 contactos del directorio.
- 3 refugios abiertos.
- 3 líneas de emergencia (911 como principal).
- 1 alerta activa de temporada de lluvias.

> Los teléfonos `555-xxxx`, los nombres de refugios y la zona “Comunidad
> Centro-Sur” son **ejemplos**. Reemplázalos por datos verificados antes de
> difundir la app.

`seed_content` es idempotente y no destructivo: si ya editaste una guía, volver
a ejecutarlo no borra tus cambios.

---

## 13. Pruebas

```bash
python3 manage.py test
```

**28 pruebas** que cubren:

- Render de inicio, guías, detalle, directorio, offline y página sin conexión.
- Búsqueda del servidor (`?q=`) y filtro por categoría (`?categoria=`).
- Fases de contingencia y selección con `?fase=`.
- Checklist presente y guía sin señales de alarma.
- 404 personalizado con `DEBUG=False`.
- APIs: forma y conteo del índice de búsqueda y manifiesto offline.
- Service worker servido con `Service-Worker-Allowed: /`.
- Manifiesto PWA válido y presencia de todos los estáticos críticos.
- Admin: secciones por categoría, filtros por riesgo, categoría oculta,
  asignación automática de categoría al crear, selector de iconos, enlace de
  vista previa, guardado completo desde una sección y etiquetas en español
  para los 46 iconos.
- Ausencia de CDNs/fuentes externas en el HTML.

Comprobaciones manuales realizadas:

- Instalación del service worker y precarga de los 14 recursos del shell.
- Descarga completa (14/14) desde el centro offline.
- Recarga con el servidor apagado: inicio, guías, CSS, JS, búsqueda y checklist.
- Navegación a una página no descargada sin red: aparece `/sin-conexion/`.
- Registro y activación del SW en modo producción con `DEBUG=0`.
- Lighthouse 100/100/100 (accesibilidad, buenas prácticas, SEO).

---

## 14. Despliegue en producción

### Pasos

```bash
python3 -m pip install -r requirements.txt

export DJANGO_DEBUG=0
export DJANGO_SECRET_KEY="una-llave-larga-y-aleatoria"
export DJANGO_ALLOWED_HOSTS="kanan.tudominio.org"
export DJANGO_CSRF_TRUSTED_ORIGINS="https://kanan.tudominio.org"

python3 manage.py migrate
python3 manage.py seed_content
python3 manage.py collectstatic --noinput
python3 manage.py createsuperuser
```

Servir con Gunicorn/uWSGI detrás de Nginx o Caddy, con **HTTPS obligatorio**.
WhiteNoise ya está configurado:

```bash
gunicorn config.wsgi:application --bind 0.0.0.0:8000
```

### Puntos importantes

- **Reiniciar el proceso después de `collectstatic`.** WhiteNoise indexa los
  estáticos al arrancar; si se cambia un archivo estático sin reiniciar, puede
  servir una versión truncada o vieja.
- **Subir `KANAN_VERSION`** en `static/core/js/config.js` cuando cambien CSS, JS
  o HTML base. Eso invalida las cachés de los dispositivos.
- Los cambios de **contenido** (guías, teléfonos, alertas) no requieren subir la
  versión: el usuario pulsa “Actualizar contenido” o espera la descarga
  automática.
- Si hay proxy inverso, enviar `X-Forwarded-Proto: https` para que Django
  reconozca HTTPS.
- WhiteNoise usa `WHITENOISE_MAX_AGE = 3600` porque los nombres de archivo no
  llevan hash; no conviene cachear un año.

### Checklist de lanzamiento

- [ ] Números de emergencia reales y verificados.
- [ ] Refugios reales y estado actualizado.
- [ ] Textos revisados por personal de salud o Protección Civil.
- [ ] `DJANGO_DEBUG=0` y `DJANGO_SECRET_KEY` propia.
- [ ] `DJANGO_ALLOWED_HOSTS` con el dominio real.
- [ ] HTTPS activo y service worker registrado.
- [ ] Prueba de modo avión en un teléfono real.
- [ ] Superusuario creado y contraseña guardada de forma segura.
- [ ] Usuario `demo_admin` eliminado o con contraseña nueva.
- [ ] Respaldo de `db.sqlite3`.

---

## 15. Mantenimiento y recetas

### Cambiar un teléfono

**Directorio** → abrir contacto → editar `phone` → guardar. Si es la línea
principal del SOS: **Líneas de emergencia** → editar la marcada como principal.

### Agregar una guía a una categoría existente

Entrar a la sección de la categoría → **Agregar** → llenar identidad, aviso,
pasos y listas → **Guardar** → **Abrir en la app** para revisar.

### Agregar una categoría nueva

**Categorías** → **Agregar**. La nueva categoría aparece en el inicio, en los
filtros y en el desplegable de **Todas las guías**. No tendrá una sección propia
en el admin salvo que se agregue un modelo proxy en `core/models.py` y su admin
(en el código). Mientras tanto, sus guías se administran desde **Todas las
guías**.

### Cambiar la alerta superior

**Alertas comunitarias** → editar la activa o crear una nueva → marcar
`is_active`. Solo se muestra la primera activa.

### Cambiar la guía destacada

En **Todas las guías** o en la sección de la categoría, marcar **Destacada en
el inicio**. Si hay varias, se muestra la primera según el orden.

### Reemplazar iconos de la PWA

```bash
python3 scripts/make_icons.py
```

Regenera `static/core/img/icon-192.png`, `icon-512.png`,
`icon-maskable-512.png`, `apple-touch-icon.png` y `favicon.svg`.

### Respaldo y restauración

```bash
# Respaldo
cp db.sqlite3 respaldo-kanan-$(date +%Y%m%d).sqlite3

# Exportar a JSON (opcional)
python3 manage.py dumpdata core --indent 2 > contenido-kanan.json

# Restaurar contenido
python3 manage.py loaddata contenido-kanan.json
```

### Limpiar cachés de un dispositivo

En la app: **Offline → Borrar caché**. En escritorio: DevTools → Application →
Storage → Clear site data. En iPhone: eliminar la app de la pantalla de inicio
y volver a instalarla.

---

## 16. Solución de problemas

| Síntoma | Causa probable | Solución |
| --- | --- | --- |
| “Requiere HTTPS o localhost” | Se abrió por IP en HTTP | Usar HTTPS o `localhost`. |
| El porcentaje no sube | Sin red, ahorro de datos o 2G | Conectar a wifi y pulsar “Descargar contenido”. |
| Cambié CSS/JS y no se ve | Caché del service worker | Subir `KANAN_VERSION` y recargar. |
| El admin no abre | Falta superusuario o sesión | `createsuperuser` e iniciar sesión en `/admin/`. |
| Error 404 en `/static/...` | Falta `collectstatic` en producción | Ejecutar `collectstatic` y reiniciar el proceso. |
| Estáticos truncados tras editar | WhiteNoise indexó antes del cambio | Reiniciar el servidor. |
| La guía nueva no aparece en búsqueda local | Índice viejo en el dispositivo | “Actualizar contenido” o recargar con red. |
| El modo offline no funciona en el teléfono | HTTP por IP | HTTPS obligatorio para service workers. |
| El botón SOS no llama | El navegador bloquea `tel:` sin gesto | Tocar el botón y confirmar en el diálogo. |
| No se ve la alerta | Está desactivada o hay otra activa | Revisar **Alertas comunitarias**. |

---

## 17. Limitaciones y responsabilidad

- El contenido es **educativo** y no sustituye la valoración de personal de
  salud. Ante una emergencia real, llama al 911.
- La app **no envía alertas push**, no geolocaliza personas y no sustituye a
  Protección Civil.
- “Sin conexión” significa que las páginas descargadas se leen sin red; las
  llamadas dependen siempre de la cobertura celular.
- El progreso de los checklists es local: no se sincroniza entre dispositivos.
- No hay cuentas para la comunidad ni panel de usuarios finales.
- El panel es el admin de Django; está pensado para personal capacitado.
- Los datos iniciales son ejemplos. La responsabilidad de validar números,
  refugios y protocolos es de quien despliega la app.
- No se ha declarado una licencia; el contenido y los datos deben revisarse
  antes de publicarse.

---

## 18. Registro de esta implementación

1. Se revisó el export de Stitch: cinco pantallas, capturas y `DESIGN.md`.
2. Se creó el proyecto Django `config` y la app `core`.
3. Se modeló todo el contenido (categorías, guías, pasos, fases, avisos,
   síntomas, contactos, refugios, líneas y alertas).
4. Se implementaron las vistas server-rendered y las APIs de búsqueda y
   manifiesto offline.
5. Se escribió el sistema visual completo en CSS propio, sin CDN.
6. Se implementó `app.js`: SOS, búsqueda en vivo, filtros, checklists, descarga,
   instalación, estado de red y simulador offline.
7. Se escribió el service worker con precarga, estrategias por tipo de recurso y
   página de respaldo.
8. Se generaron los iconos PWA con Pillow y el manifiesto.
9. Se sembró el contenido inicial con `seed_content`.
10. Se construyó el panel de administración con secciones por categoría,
    filtros, inlines, selectores de icono y vista previa.
11. Se añadieron 28 pruebas automatizadas.
12. Se verificó el modo offline real, el modo producción con WhiteNoise y
    Lighthouse.
13. Se documentó todo en este README.
14. **Rediseño nov 2026**: se importó el sistema “Organic Balance & Vitality”
    del export de Stitch y se aplicó como capa de tema en `app.css` (paleta
    crema/oliva/terracota, radios 16–28 px, tipografía con caída al sistema).
15. Se reescribieron las tres pantallas principales (`dashboard.html`,
    `guide_list.html`, `guide_detail.html`) y el parcial `guide_card.html`
    conservando todos los IDs y hooks que usa `app.js` (SOS, búsqueda en vivo,
    filtros, progreso, fases y descarga offline).
16. Se añadió `category_meta` en `core_tags.py` para el microcopy del bento y
    se actualizó la tarjeta de respaldo con el estado real de la caché.
17. Se ajustaron `base.html` y `bottom_nav.html` al tema claro (theme-color,
    franja de sincronización, iconografía) y se subió `KANAN_VERSION` a `v2`
    para invalidar cachés anteriores.
18. Se verificaron las tres vistas en viewport móvil (390 px) y se ejecutaron
    las 28 pruebas: todas pasan.
19. **Identidad Kanán (nov 2026)**: se reconstruyó el logotipo como SVG
    (`logo-mark.svg`), se incorporó Montserrat variable con su licencia OFL y
    se regeneraron favicon, iconos 192/512, maskable y apple-touch desde la
    marca vectorial con `scripts/make_icons.py`.
20. Se retiraron los emojis de los chips y el glifo “✕” de las advertencias;
    ahora usan los iconos SVG del proyecto. También se quitaron la telemetría
    “0 ms” y “RAM cache” para simplificar la interfaz.
21. Se subió `KANAN_VERSION` a `v3` y se añadieron la fuente y el logotipo a
    la precarga del service worker.

---

## 19. Próximos pasos posibles

- Reemplazar todos los datos de ejemplo por los de la comunidad.
- Revisar los protocolos médicos con personal de salud.
- Añadir un estado de “borrador/publicado” si se necesita preparar contenido
  sin mostrarlo.
- Añadir más categorías con su propia sección de admin.
- Incluir fotos o diagramas en los pasos (hoy son texto e iconos).
- Añadir un mapa offline de refugios y rutas de evacuación.
- Exportar el kit completo a PDF para imprimir.
- Sincronizar contenido entre varias comunidades con un servidor central.
- Traducir la interfaz a lenguas locales.
# Proyecto_Kanan
# Proyecto_Kanan
