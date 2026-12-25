<div align="center">

# PhoneQuiet

**Tú pagaste el celular. Apágale los anuncios.**

Sin root. Sin instalar apps. Un comando para deshacer.

[English](README.md) · [Marcas compatibles](#marcas-compatibles) · [¿Es seguro?](#es-seguro)

![PhoneQuiet encuentra y apaga apps con anuncios en un celular simulado](assets/demo.gif)

<sub>Grabado con el celular simulado que usan las pruebas.</sub>

</div>

Muchos celulares Android traen apps que muestran anuncios, instalan juegos patrocinados o rastrean cómo los usas.
PhoneQuiet encuentra las que hay en *tu* celular, te explica cada una y las apaga.

> [!WARNING]
> **Versión inicial (0.1).** Pasa sus pruebas automáticas en un celular simulado, pero aún no se ha confirmado en modelos reales.
> Respalda lo importante, empieza con `scan` y, por favor, [envía un reporte de tu celular](../../issues/new/choose).

## Cómo se usa

Necesitas [Python 3.9 o superior](https://www.python.org/downloads/) y [Platform-Tools de Google](https://developer.android.com/tools/releases/platform-tools), descomprimido dentro de esta carpeta.

1. En el celular, abre **Ajustes > Acerca del teléfono** y toca 7 veces **Número de compilación** (en Xiaomi, **Versión de MIUI/OS**).
2. En **Opciones de desarrollador**, activa **Depuración USB**. Conecta el cable y acepta el aviso.
3. En la computadora:

```bash
python phonequiet.py scan     # solo mira, no cambia nada
python phonequiet.py clean    # apaga anuncios, instaladores y rastreadores
python phonequiet.py undo     # vuelve a encender todo
```

En Windows puedes hacer doble clic en `run-windows.bat`: muestra el plan y pregunta antes de tocar algo.

| Además | Qué hace |
|---|---|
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
- **Desactiva, no borra.** Tus datos siguen en el celular.
- **Guarda un respaldo antes de cada cambio**, así que `undo` funciona aunque se suelte el cable a la mitad.
- **No envía nada a ningún lado.** El código es un solo archivo legible, sin dependencias.

Aun así, cada celular es distinto. Cambiar apps del sistema es bajo tu propio riesgo.

## Qué no hace

No bloquea anuncios dentro de YouTube, páginas web o apps que tú instalaste. Para las webs y muchas apps ayuda el ajuste **DNS privado** de Android con un proveedor que bloquee publicidad.

## Agradecimientos

Cada entrada se contrastó con la lista comunitaria de [Universal Android Debloater Next Generation](https://github.com/Universal-Debloater-Alliance/universal-android-debloater-next-generation), la herramienta ideal si quieres control total sobre cada paquete.

Licencia MIT. Sin relación con ninguna marca de celulares.
