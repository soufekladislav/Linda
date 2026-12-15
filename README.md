# Linda 0.4.9.0 — znalost webu a průvodce projektem

> **Společná architektura Fresh Crackers (9. 12. 2026):** [FRESH-ARCHITECTURE.md](FRESH-ARCHITECTURE.md) – cílový standard a role tohoto projektu; má přednost před historickými návrhy architektury. Starší dokumentace zůstává evidencí dosavadního stavu.


- Fresh Key/AI Engine účet se může automaticky připravit z Lindy; není placený a nevyžaduje kredity.
- V Propojení je vždy tlačítko **Spravovat propojení** do centrálního AI Enginu.
- Oprávnění jsou sjednocena na Vlastník / Správce / Editor / Čtenář.
- Klient / Agentura / Člen týmu jsou samostatný vztah, ne oprávnění.
- Jen Vlastník a Správce mohou odesílat projekt do Fresh Key a potvrzovat propojení. Čtenář je read-only.
- Staré role member/client/agency se kompatibilně chovají jako Editor.

Produkční `.env` při upgradu zachovej.

- Lokální projekt se do Fresh Key neposílá automaticky při otevření ani při vytvoření. Odeslání je vždy výslovná akce Vlastníka/Správce.

- Vizuální standard: `assets/library/fresh-typography/v1/` je kopie kanonického balíčku Karla; lokální adaptér `assets/css/fresh-typography-linda.css`. Viz [přejímka 0.4.8.9](docs/upgrade-0.4.8.9-fresh-identity.md).

- [Přejímka 0.4.9.0 / Issue #6](docs/upgrade-0.4.9.0-web-knowledge.md)
