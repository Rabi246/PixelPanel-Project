# Contributing

Read the [hardware guide](docs/hardware.md) before changing display pins or wiring. Keep only one owner of a physical panel. Use mock mode for web work and run the [software checks](docs/verification.md) before submitting a change.

For a hardware report, provide Pi/OS/Python/driver versions, panel model and scan type, Address E selection, supply voltage/current rating, and a redacted error log. State whether the issue occurs in a foreground run or a systemd service. Do not include filled `.env` files, Spotify caches, account details, network identifiers, or private filesystem paths.

Preserve upstream attribution and distinguish software-tested changes from measurements on real hardware. New panel layouts need explicit mapping and power notes. Original source contributions use the project's MIT license; photos use their separately stated terms.
