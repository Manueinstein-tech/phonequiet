<div align="center">

# PhoneQuiet

**Descubre qué app te mostró ese anuncio. Y apaga las que ya venían en tu celular.**

Sin root. Sin instalar nada en el celular. Un clic para deshacer.

**[Página web](https://manueinstein-tech.github.io/phonequiet/)** · [English](README.md) · [Marcas compatibles](#marcas-compatibles) · [¿Es seguro?](#es-seguro)

![Cómo usar PhoneQuiet: activar la depuración USB, conectar el celular, ver qué app mostró un anuncio y a qué hora, abrirla para desinstalarla y apagar las apps publicitarias de fábrica](assets/como-usar.gif)

<sub>La ventana real con datos de ejemplo. El celular es un dibujo.</sub>

</div>

Muchos celulares Android traen apps que muestran anuncios, instalan juegos patrocinados o rastrean cómo los usas.
Otras empiezan a mostrar anuncios a pantalla completa y nunca dicen quiénes son.
PhoneQuiet lee el historial que Android ya guarda, te dice qué apps son y apaga las que venían de fábrica.

> [!WARNING]
> **Versión inicial (0.3).** En un Redmi Note 14 con Android 15 encontró apps que habían abierto anuncios, mostró la hora de uno reciente, quitó una app de fábrica y la restauró. No se ha probado en otros modelos.
> Respalda lo importante, empieza con una sola app y, por favor, [envía un reporte de tu celular](../../issues/new/choose).

## Cómo se usa

**Windows:** descarga `PhoneQuiet.exe` desde [Releases](../../releases) y ábrelo. La primera vez te ofrece descargar la herramienta adb de Google.
El archivo no está firmado, así que Windows puede mostrar una advertencia. Puedes comparar su SHA-256 o usar el código fuente.

**macOS, Linux o desde el código:** con [Python 3.11 o superior](https://www.python.org/downloads/), ejecuta `python gui.py`.

### Prepara el celular

1. En el celular, abre **Ajustes > Acerca del teléfono** y toca 7 veces **Número de compilación** (en Xiaomi, **Versión de OS**).
2. En **Opciones de desarrollador**, activa **Depuración USB**. Conecta el cable y acepta el aviso.
3. Al terminar, desactiva la depuración USB.

### ¿Prefieres la terminal?

![Los mismos pasos en una terminal, con un celular simulado](assets/demo.gif)

```bash
python phonequiet.py who      # ¿qué apps te mostraron anuncios? no cambia nada
python phonequiet.py scan     # apps publicitarias de fábrica; no cambia nada
python phonequiet.py clean    # apaga anuncios, instaladores y rastreadores
python phonequiet.py undo     # vuelve a encender todo
```

| Además | Qué hace |
|---|---|
| `who --open PAQUETE` | Abre la ficha de esa app en el celular para que la desinstales |
| `clean --optional` | También apaga el navegador de la marca, su app de video y similares |
| `clean --only PAQUETE` | Apaga solo las que indiques |
| `clean --strong` | Si una app se resiste, la quita para tu usuario. `undo` la reinstala |
| `check` | Te avisa si una actualización trajo algo de vuelta |
| `--lang en\|es\|pt` | Cambia el idioma |

### Con un agente de IA

Abre esta carpeta en Claude Code, Codex u otro agente y dile: *"Usa SKILL.md para limpiar mi celular."*

## Marcas compatibles

Xiaomi, Redmi, POCO · Samsung · Motorola · OPPO, realme, OnePlus · Tecno, Infinix, itel · Vivo · Huawei

En cualquier marca busca también instaladores de operadoras y los servicios ocultos de Facebook. La lista completa está en [`packages.json`](packages.json).

## ¿Es seguro?

- **Solo toca una lista corta y revisada.** Se salta tu pantalla de inicio, teclado, teléfono y demás apps predeterminadas.
- **Desactiva las apps en vez de borrarlas.** Los Xiaomi recientes lo impiden; en ese caso PhoneQuiet pregunta si quieres quitar la app solo para tu usuario. La original sigue en el sistema y deshacer la reinstala.
- **Guarda un respaldo antes de cada cambio**, así que `undo` funciona aunque se suelte el cable a la mitad.
- **No envía nada a ningún lado.** Solo se conecta a internet si le pides descargar adb de Google. El código no tiene dependencias.

Aun así, cada celular es distinto. Cambiar apps del sistema es bajo tu propio riesgo.

## Qué puede ver `who` y qué no

Reconoce las pantallas de las principales redes de anuncios en las últimas 24 horas y las apps que las abrieron antes.
Si una apareció mientras usabas otra cosa, te lo dice. No ve anuncios flotantes, de páginas web ni banners pequeños.
Mostrar anuncios no prueba que una app sea maliciosa: muchas apps gratuitas lo hacen abiertamente.

El historial muestra qué apps usas y cuándo. PhoneQuiet lo lee y muestra el resultado; no lo guarda ni lo envía.

## Qué no hace

No bloquea anuncios dentro de YouTube, páginas web o apps que tú instalaste. Para las webs y muchas apps ayuda el ajuste **DNS privado** de Android con un proveedor que bloquee publicidad.

## Agradecimientos

Cada entrada se contrastó con la lista comunitaria de [Universal Android Debloater Next Generation](https://github.com/Universal-Debloater-Alliance/universal-android-debloater-next-generation), la herramienta ideal si quieres control total sobre cada paquete.

Licencia MIT. Sin relación con ninguna marca de celulares.
