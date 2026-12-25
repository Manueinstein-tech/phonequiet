# Contributing

The most useful contribution is a **phone report**: open an issue with your model and what `scan` printed.
Puedes escribir en español, inglés o portugués.

## Adding an app to `packages.json`

1. It must show ads, install sponsored apps, track usage, or be clearly optional.
2. Turn it off on a real phone, restart, and check calls, SMS, camera, keyboard, lock screen and updates.
3. Run `undo` and confirm it comes back.
4. Say the model, Android version and where the evidence comes from in the pull request.
5. For `optional` apps, fill in `lose` in `en`, `es` and `pt`: what the owner stops having.

Never add launchers, keyboards, dialers, the system UI, security or find-my-phone apps.

Run the tests with `python -m unittest discover -s tests`. No phone or dependencies needed.
