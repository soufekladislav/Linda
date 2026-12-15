# Fresh Typography / UX v1.1.0

Referenční zdroj: Fresh Chat `static/account.css`. Poppins 400/500/600/700/800, system-ui fallback. Základ 14 px, line-height 1.55, h1 clamp(23px,3vw,30px), h2 16 px, h3 15 px, navigace/tlačítka/label 13 px. Metadata 12 px (záměrně větší než minimum 10–11 px v Chatu, kvůli čitelnosti pracovních aplikací). Mobilní textové vstupy 16 px. Nadpis a hodnota integrace nesmí být zeslabeny obecným pravidlem pro metadata. Text musí být čitelný při 100% a 200% zoomu, ovládací prvky přístupné klávesnicí, bez ořezu textů na šířce 375 px. Dlouhé hodnoty zalamovat, tabulky/kanban případně posouvat.

`typography.css` obsahuje základní tokeny a adaptér stávajících selektorů Karla. Nepřenášet celý starý app.css do jiných aplikací. Nové komponenty mají používat tokeny; zachovat vlastní workflow a rozložení aplikace. Případná přejímka na reálném desktopu a mobilu je nutná.

## Navigace a pracovní prostor
- Desktop: postranní menu je vysoké jako viewport (100dvh, fallback 100vh), ne jako dokument. Při scrollování obsahu zůstává na místě. Hlavní pracovní odkazy jsou ve vlastním scrollovatelném bloku.
- Správa je u spodního okraje menu. Odkaz na instalaci PWA (je-li podporována), podmíněný odkaz Superadmin a profil/odhlášení. Profil/jméno uživatele vede na nastavení účtu, samostatná duplicitní položka Nastavení účtu není potřeba. Superadmin se zobrazuje pouze příslušné roli; server ověřuje oprávnění.
- Na mobilu se stejná hierarchie používá v otevíratelném draweru; respektovat safe area, zavření, klávesnici, scroll a dosažitelnost odhlášení i při nízké výšce/zoomu. Nezakrývat mobilní navigaci, chat nebo formulář.
- Zpětná vazba není pracovní položka menu: samostatný dostupný zákaznický spouštěč a dialog na přihlášených obrazovkách; seznam pouze v Superadminu, správu vykonává Karel (viz Fresh Feedback v1.1).
- Referenční adaptér: Ema `static/ema-menu-ux-v11.css`; `menu.css` obsahuje přenositelné rozložení se samostatnými bloky, host zachová své navigační a mobilní workflow.
- Přejímka: dlouhá stránka, krátký viewport a 200% zoom, 375px mobil, dlouhé jméno, běžný uživatel a superadmin, konflikt s chatem/PWA, ovládání klávesnicí. Neoznačovat za nasazené bez kontroly aplikace.
