# Research: Tempo en sterren

- **Besluit**: tempo-eis op alle 116 routestappen zonder nieuwe toetsen (mix, herhaal,
  toepassing), geen bypass. Eigenaarskeuzes: `tempo_scope=practice`,
  `tempo_gate=required`.
- **Waarom `new_keys` leeg**: positie, stijl of titel zijn geen betrouwbare
  aanduiding; `new_keys` is de inhoudelijke definitie van een introductie.
- **Ladder**: 5/8/10/12/15/20 gestandaardiseerde WPM, voorlopig; zie
  [evidence.md](evidence.md). Geen leeftijdsnorm geclaimd.
- **Ongerond vergelijken**: `correct*12000 >= goal*active_ms` in gehele getallen;
  4,99 WPM haalt 5 niet. Weergave rondt naar beneden af op een tiende.
- **Versiebeleid**: `goal_version` 2 voor nieuwe pogingen; versie 0/1 blijven lezen
  zonder resetten. Lage v1-pogingen zonder keuze zijn nooit "eerder vrijgegeven".
- **Beste sterren**: maximum van sterren per echte poging, niet van aparte
  maxima voor juist/fout. Eén query, geen N+1.
- **Alternatief verworpen**: CSS `order` voor de actievolgorde (leesvolgorde en
  toetsenbord wijken dan af); daarom wordt de DOM verplaatst.
