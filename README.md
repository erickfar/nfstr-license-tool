# NFSTR License Tool

**Español** · [English](README.en.md) · [Deutsch](README.de.md) · [Français](README.fr.md) · [Polski](README.pl.md) · [Русский](README.ru.md)

**Restaurador de licencia para Need for Speed: The Run (PC).**

Cuando el juego se cierra solo a los pocos segundos de arrancar —o se queda en negro tras la
pantalla de carga— la causa habitual es que la **licencia DRM local ya no coincide con tu
hardware**. Este programa elimina esa licencia caducada (con copia de seguridad verificada)
para que la EA app emita una nueva la próxima vez que inicies el juego.

> Este proyecto **no incluye ni distribuye el juego**. Necesitas tu propia copia.
> No contiene parches de ejecutables ni material con derechos de autor.


Así se ve la ventana:

![Interfaz](assets/screenshot.png)

---

## El problema

*Need for Speed: The Run* usa el sistema de protección **EA Access3**. La licencia se guarda en:

```
C:\ProgramData\Electronic Arts\EA Services\License\71156.dlf
```

Ese archivo está firmado y atado a una *huella de máquina*. Si cambias la placa, la GPU, el disco
del sistema, o reinstalas/actualizas Windows, la huella deja de coincidir. El juego lo detecta,
registra `Mismatched machine hash in license` y se cierra sin mostrar ningún error al usuario.

La solución es que la EA app vuelva a emitirla: basta con retirar la licencia caducada.

## Qué hace la herramienta

1. Localiza la instalación del juego (registro de EA app/Origin o ruta por defecto).
2. Comprueba el estado de la licencia y si la EA app está en marcha.
3. Hace una **copia de seguridad de toda la carpeta de licencias** y la verifica con SHA-256.
4. Elimina únicamente `71156.dlf`.
5. Limpia la caché temporal del DRM.
6. Te deja el registro de todo lo que ha tocado, paso a paso.

## Qué NO hace

- No modifica el ejecutable del juego.
- No toca tus partidas ni tus tiempos.
- No descarga nada, no envía datos, no requiere cuenta.
- No reinstala ni repara archivos del juego.

---

## Requisitos

| | |
|---|---|
| Sistema | Windows 10 / 11 (64 bits) |
| Juego | Copia instalada y con sesión iniciada en la EA app |
| Permisos | **Administrador** (escribe en `ProgramData`) |

## Uso

### Con Python (código fuente)

```bat
python run_tool.py
```

Comprobación rápida sin abrir la ventana:

```bat
python run_tool.py --check
```

### Con el ejecutable

Descarga el `NFSTR-License-Tool.exe` de la sección *Releases*, ejecútalo y acepta el aviso de
administrador.

### Pasos

1. Abre la herramienta **como administrador**.
2. Pulsa **Comprobar estado** para ver qué detecta.
3. Pulsa **Reparar licencia** y confirma.
4. Abre la EA app y lanza el juego. La primera vez tardará unos segundos más mientras se
   descarga la nueva licencia.

Si el juego vuelve a fallar en el futuro por el mismo motivo, repite el proceso.

## Idiomas

Español · English · Deutsch · Français · Polski · Русский

El idioma se detecta del sistema y se puede cambiar en la ventana; la elección se recuerda.

## Compilar el ejecutable

```bat
pip install pyinstaller pillow
python build_exe.py
```

Genera `release/NFSTR-License-Tool/` (carpeta con el ejecutable y sus dependencias)
y, con `--zip`, `release/NFSTR-License-Tool_portable.zip` para el Release.

## Estructura

```
NFSTR-License-Tool/
├─ run_tool.py               # lanzador y modo --check
├─ nfstr_license/
│  ├─ app.py                 # interfaz tkinter
│  ├─ theme.py               # paleta NFS The Run
│  ├─ i18n.py                # capa de traducción
│  ├─ locales/               # en, de, fr, pl, ru
│  ├─ license_fix.py         # lógica de licencia
│  ├─ winapi.py              # registro, rutas, EA app
│  └─ donation.py            # enlace de donación
├─ assets/                   # icono + generador
├─ docs/                     # nota técnica
└─ build_exe.py
```

## Donaciones

La herramienta es **gratuita y sin funciones de pago**. El botón *Donar* solo abre el enlace de
PayPal si tú quieres; no aparece ninguna ventana emergente, ni recordatorios, ni bloqueos.
Las donaciones nunca desbloquean nada.

## Aviso legal

Proyecto no oficial, sin relación con Electronic Arts. *Need for Speed*, *The Run* y *Autolog*
son marcas de Electronic Arts Inc. Se distribuye tal cual, sin garantía. Úsalo con tu propia
copia del juego.

## Licencia

MIT — ver [LICENSE](LICENSE).
