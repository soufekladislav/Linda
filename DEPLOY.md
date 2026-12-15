# Linda – bezpečná aktualizace existující produkce

Repozitář je zdrojový kód, nikoli záloha produkčního webu. Balíček neobsahuje skutečná provozní data, hesla, relace ani databázi.

## Aktualizace (FTP / správce souborů)

1. Před nasazením zálohuj databázi a produkční konfiguraci mimo GitHub.
2. Rozbal čistý produkční ZIP. Zkopíruj jeho obsah **přes existující instalaci**, sluč složky app, assets, templates, scripts a přepiš dodané soubory.
3. **Nikdy nepoužívej zrcadlení s mazáním cílových souborů** (např. rsync --delete nebo volbu FTP odstranit soubory, které nejsou ve zdroji). Neodstraňuj celý adresář aplikace. Zachovej storage/, tmp/, .env, .htaccess, virtualenv a MySQL. Produkční .htaccess obsahuje konfiguraci Passenger vytvořenou hostingem.
4. Pokud se změnily závislosti, nainstaluj requirements.txt ve stávajícím virtualenv. Pokud konkrétní release vyžaduje migraci, proveď ji dle jeho poznámek; SQL migrace jsou ve zdrojovém repozitáři, nejsou automaticky prováděny.
5. Restartuj Python aplikaci přes cPanel / Passenger a ověř přihlášení, stávající média a projekty a /healthz.

Pro již nasazenou verzi 0.4.9.0 je toto pouze údržba balení, žádná databázová migrace ani přenos existujících dat. Staré lokální kopie souborů odstraněných z GitHubu (např. .bak a .old) nepatří do budoucích deployů.

## Nová instalace
Tento ZIP není úplný instalační nebo zálohovací balík. Hosting a databázi nakonfiguruj samostatně dle dokumentace ve zdrojovém repozitáři. Před spuštěním vytvoř zapisovatelné storage/uploads, storage/logs a tmp a nastav produkční .env mimo verzování; neukládej veřejně dostupná provozní data.

## Sestavení
V čistém checkoutu GitHubu spusť `python scripts/build_deploy.py`. Výstup dist/linda-production-<verze>.zip obsahuje pouze app, assets, templates, provozní scripts a nezbytné vstupní soubory. Kontrola pracuje s verzovanými cestami, takže lokálně existující ignorované soubory se do balíku nedostanou. Pokud se v Git objeví provozní soubor, kontrola selže. Automatický balíček je v GitHub Actions → Linda production package. 
