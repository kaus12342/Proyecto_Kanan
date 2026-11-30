/* Configuración compartida entre la página y el service worker.
   Al publicar cambios de interfaz, sube VERSION para invalidar las cachés
   viejas en los dispositivos (por ejemplo "v1" → "v2"). */
const KANAN_VERSION = "v3";

self.KANAN_CONFIG = Object.freeze({
  version: `kanan-${KANAN_VERSION}`,
  shellCache: `kanan-shell-${KANAN_VERSION}`,
  pagesCache: `kanan-pages-${KANAN_VERSION}`,
});
