# Hostingafspraken: Ubuntu, poort 8063 en bestaande Nginx Proxy Manager

**Datum**: 2026-11-29

- De gebruiker heeft Nginx Proxy Manager al draaien. **Voeg geen nginx-,
  Nginx Proxy Manager-, certificaat- of tweede proxyservice toe aan de stack.**
- Hostpoort voor Typgeit wordt standaard **8063**. Een interne containerpoort
  mag afwijken als alle configuratie, controles en handleidingen dat consequent
  uitleggen. Geen stiekeme terugval op hostpoort 8000.
- Behoud de Linux-container, SQLite-volume en configuratie buiten de broncode.
  Compose-interpolatie voor poort/bind/netwerk en runtime-appinstellingen
  moeten daadwerkelijk uit hun bedoelde bestanden worden gelezen.
- Bied veilige aansluiting voor een proxy op dezelfde host, een container
  op dezelfde Docker-host en een proxy op een andere host. Geef geen
  `127.0.0.1`-advies dat binnen een NPM-container naar NPM zelf verwijst.
- Een gedeeld Docker-netwerk mag worden ondersteund met een optionele
  override, zonder een bestaande proxy te wijzigen of te vervangen.
- Loopback als veilig standaard bindadres is toegestaan, mits de setup de
  noodzakelijke LAN-/Docker-aansluiting expliciet laat kiezen en configureert.
  Geen verzoek om poort 8063 op de router publiek door te sturen.
- De bestaande NPM beheert publieke 80/443 en het certificaat. Documenteer
  Proxy Host: domein, HTTP naar Typgeit, juiste host/poort, certificaat en
  Force SSL. Geen dubbele TLS tussen NPM en lokale app nodig als gekozen
  intern netwerk vertrouwd is.
- Domeincontrole, vertrouwde HTTPS-herkomst, veilige cookies en verwerking
  van `X-Forwarded-Proto` moeten correct samenwerken. Vertrouw headers alleen
  achter een afgeschermde proxyroute; voorkom omleidingslussen.
- Informatie live gecontroleerd op 2026-11-29:
  - https://nginxproxymanager.com/guide/
  - https://raw.githubusercontent.com/NginxProxyManager/nginx-proxy-manager/develop/docker/rootfs/etc/nginx/conf.d/include/proxy.conf
  NPM stuurt Host en X-Forwarded-Proto door; geef geen onnodige duplicaatheaders
  op die met de bestaande configuratie kunnen conflicteren.
- Bewaar e-mailcredentials alleen op de server. Ziggo via STARTTLS/587 blijft
  configureerbaar. Echte aflevering wordt pas met expliciete testmail gecontroleerd.
- Sluit configuratieback-ups (`typgeit.env.bak-*` en tijdelijke bestanden)
  eveneens uit van git en buildcontext. Controleer publiceerbare bestanden
  vóór commit/push; repository `sharkzor/typgeit` is publiek.
- Controleer waar mogelijk lokaal een echte containerbuild, start, herstart,
  behoud van gegevens en proxyheaders. Bij een blokkade geen succesvolle
  deployment verzinnen; onderscheid echte checks van documentatie.
- De gebruiker vraagt push naar de repository, niet dat de assistent nu DNS,
  het thuisnetwerk of de bestaande NPM wijzigt.

## Voor publieke deelname door kinderen

Technisch bereikbaar is niet hetzelfde als juridisch of didactisch vrijgegeven.
De beheerder moet vóór daadwerkelijke deelname privacyinformatie, verantwoordelijke/
contactgegevens, grondslag/toestemming waar nodig, bewaartermijnen en een passend
validatieplan regelen. Geen verzonnen beheerdergegevens of verklaring dat
e-mailverificatie ouderlijke toestemming bewijst. De app behoudt een eerlijke
vermelding van haar onbeproefde didactische status.
