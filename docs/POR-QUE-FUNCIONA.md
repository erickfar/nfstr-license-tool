# Por qué funciona (nota técnica)

Documento breve para quien llegue al repositorio queriendo entender el fallo, no solo usarlo.

## El síntoma

*Need for Speed: The Run* (PC, 2011) arranca, puede mostrar el logo o la pantalla de carga, y
**se cierra solo a los pocos segundos** sin ningún error visible. En el Visor de eventos aparece
como un cierre normal (`exit code 0`), no como un crash.

## La causa

El juego usa **EA Access3**, el sistema de licencias de EA de esa época. Al instalar, la EA app
deja una licencia firmada en:

```
C:\ProgramData\Electronic Arts\EA Services\License\71156.dlf
```

Ese archivo contiene una **huella de máquina** (hash de hardware y del sistema). En cada arranque,
el componente de DRM del juego (`Core\EACore.dll` + `Core\EACoreServer.exe`) recalcula la huella
actual y la compara.

Si no coinciden, el cliente escribe en su log:

```
Mismatched machine hash in license
License Failure 10
```

y termina el proceso. La pantalla de "Conectando a los servidores de Autolog" que mucha gente
reporta es otra capa distinta (los servidores online cerraron en 2021); este arreglo **no** tiene
que ver con eso, aunque a veces se confunden porque ambos dejan el juego sin llegar al menú.

### Por qué deja de coincidir

La huella cambia al:

- cambiar placa base, CPU, GPU o el disco del sistema;
- reinstalar o actualizar a una versión mayor de Windows;
- cambiar el adaptador de red (algunos componentes entran en el hash).

EA permite históricamente un número limitado de cambios (~5) por licencia. Cuando el cliente
detecta el desajuste, en algunos casos pide una licencia nueva automáticamente; cuando el servidor
no la concede, el juego queda inutilizable hasta que se reemite.

## La solución

**Retirar la licencia caducada.** En el siguiente arranque, la EA app no encuentra licencia local y
pide una nueva, ya atada al hardware actual.

Esto es exactamente lo que hacen las herramientas de la comunidad y lo que indica la
documentación de soporte de EA para títulos antiguos. No se toca el ejecutable ni se parchea nada:
solo se borra un archivo de datos que la propia EA app puede regenerar.

```
Eliminar  C:\ProgramData\Electronic Arts\EA Services\License\71156.dlf
```

## Por qué la herramienta hace copia de seguridad

Porque ese archivo **no es recuperable** una vez borrado, y si la reemisión falla (por ejemplo por
haber agotado el límite de activaciones) necesitarás volver atrás o abrir un caso de soporte con la
licencia original en la mano.

La herramienta copia **toda** la carpeta `License` a `License_backup_<fecha>` y verifica cada copia
con SHA-256 antes de borrar nada. Si la verificación falla, aborta.

## Cuándo hay que ir a soporte de EA

Si tras ejecutar la herramienta el juego sigue igual, lo más probable es que el contador de
activaciones por hardware esté agotado y el servidor no emita una licencia nueva. Eso solo lo puede
resolver soporte, pidiendo un **reset de autorizaciones de equipo**. Habitualmente es gratuito y se
resuelve en pocos días.

Señales de que la reemisión no ocurrió: el archivo `71156.dlf` **no reaparece** en la carpeta de
licencias después de lanzar el juego.

---

## English summary

The game stores a signed, hardware-bound license at
`C:\ProgramData\Electronic Arts\EA Services\License\71156.dlf`. When Windows or the hardware
changes, the fingerprint no longer matches, the DRM logs `Mismatched machine hash in license` and
the process exits silently (exit code 0, no crash).

Removing that stale file makes the EA app request a fresh license for the current machine on the
next launch. The tool backs up the whole license folder and verifies it with SHA-256 before
deleting anything, because the file cannot be recovered.

If the license file does not reappear after launching the game, the account has probably hit the
hardware-change limit: that requires an EA support ticket to reset the machine authorizations.
