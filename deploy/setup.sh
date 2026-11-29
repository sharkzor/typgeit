#!/usr/bin/env bash
# typgeit setup voor Ubuntu (of een andere Linux met Docker Engine + Compose plugin).
#
# Doet NIET: pakketten installeren, sudo gebruiken, een reverse proxy installeren of
# aanpassen, bestaande configuratie of geheimen zonder bevestiging overschrijven, of de
# database/het volume wissen. Wachtwoorden worden niet getoond en niet gelogd.
#
# Schrijft twee bestanden (beide in .gitignore):
#   deploy/typgeit.env   geheimen en app-instellingen (rechten 600)
#   deploy/compose.env   poort, bind-adres en optioneel proxy-netwerk (geen geheimen)
#
# Gebruik:
#   deploy/setup.sh                      interactief configureren en starten
#   deploy/setup.sh --check              prerequisites + configuratie controleren (geen start)
#   deploy/setup.sh --check --smtp-connect        ook SMTP-login testen (geen mail)
#   deploy/setup.sh --check --test-mail ADRES     ook één testmail sturen (opt-in)
#   deploy/setup.sh --config-only        alleen configuratiebestanden schrijven
#   deploy/setup.sh --reconfigure        bestaande configuratie opnieuw instellen (met back-up)
# Opties om vragen vooraf te beantwoorden (ook voor niet-interactief gebruik):
#   --url https://typgeit.example.nl   --bind 127.0.0.1|LAN-IP|0.0.0.0   --port 8063
#   --proxy-network NAAM   --from ADRES   --no-smtp   --allow-http   --non-interactive
#   --config PAD  --compose-env PAD
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
CONFIG="${TYPGEIT_ENV_FILE:-$ROOT/deploy/typgeit.env}"
COMPOSE_ENV="${TYPGEIT_COMPOSE_ENV:-$ROOT/deploy/compose.env}"
MODE="setup"
SMTP_CONNECT=0
TEST_MAIL=""
MIN_COMPOSE="2.30.0"
DEFAULT_PORT="${TYPGEIT_PORT:-8063}"
OPT_URL=""; OPT_BIND=""; OPT_PORT=""; OPT_NETWORK=""; OPT_FROM=""
NO_SMTP=0; ALLOW_HTTP=0; NONINTERACTIVE=0; RECONFIGURE=0
NEWLINE=$'\n'

die() { printf 'FOUT: %s\n' "$*" >&2; exit 1; }
info() { printf '%s\n' "$*"; }

need_arg() { [ "$#" -ge 2 ] && [ -n "$2" ] || die "$1 vraagt een waarde"; }

while [ "$#" -gt 0 ]; do
  case "$1" in
    --check) MODE="check" ;;
    --config-only) MODE="config-only" ;;
    --reconfigure) RECONFIGURE=1 ;;
    --config) need_arg "$@"; shift; CONFIG="$1" ;;
    --compose-env) need_arg "$@"; shift; COMPOSE_ENV="$1" ;;
    --url) need_arg "$@"; shift; OPT_URL="$1" ;;
    --bind) need_arg "$@"; shift; OPT_BIND="$1" ;;
    --port) need_arg "$@"; shift; OPT_PORT="$1" ;;
    --proxy-network) need_arg "$@"; shift; OPT_NETWORK="$1" ;;
    --from) need_arg "$@"; shift; OPT_FROM="$1" ;;
    --no-smtp) NO_SMTP=1 ;;
    --allow-http) ALLOW_HTTP=1 ;;
    --non-interactive) NONINTERACTIVE=1 ;;
    --smtp-connect) SMTP_CONNECT=1 ;;
    --test-mail) need_arg "$@"; shift; TEST_MAIL="$1" ;;
    -h|--help) sed -n '2,27p' "$0"; exit 0 ;;
    *) die "onbekende optie: $1 (zie --help)" ;;
  esac
  shift
done

version_ge() { [ "$(printf '%s\n%s\n' "$2" "$1" | sort -V | head -n1)" = "$2" ]; }

interactive() { [ "$NONINTERACTIVE" = 0 ] && [ -t 0 ]; }

check_prerequisites() {
  command -v docker >/dev/null 2>&1 || die "docker ontbreekt. Installeer Docker Engine volgens https://docs.docker.com/engine/install/ubuntu/ en voer dit script opnieuw uit."
  docker compose version >/dev/null 2>&1 || die "de 'docker compose' plugin ontbreekt (docker-compose-plugin)."
  local v
  v="$(docker compose version --short 2>/dev/null | sed 's/^v//')"
  version_ge "$v" "$MIN_COMPOSE" || die "Docker Compose $v is te oud; versie $MIN_COMPOSE of hoger is nodig (raw env_file)."
  docker info >/dev/null 2>&1 || die "de Docker-daemon is niet bereikbaar (draait hij, en heb je rechten voor de docker-groep?)."
  info "Prerequisites OK (Docker Compose $v)."
}

prompt() { # prompt VAR "vraag" "standaard"
  local __var="$1" __q="$2" __def="${3-}" __ans=""
  if interactive; then
    if [ -n "$__def" ]; then read -r -p "$__q [$__def]: " __ans || true; else read -r -p "$__q: " __ans || true; fi
  fi
  printf -v "$__var" '%s' "${__ans:-$__def}"
}

confirm() { # confirm "vraag" -> 0 bij ja; standaard nee; niet-interactief altijd nee
  local ans=""
  interactive || return 1
  read -r -p "$1 [j/N]: " ans || true
  case "$(printf %s "$ans" | tr '[:upper:]' '[:lower:]')" in j|ja|y|yes) return 0 ;; *) return 1 ;; esac
}

safe_value() { # geen regeleinden, NUL of leidende/volgende spaties in env-waarden
  case "$1" in *"$NEWLINE"*|*$'\r'*) die "waarde bevat een regeleinde, dat wordt niet ondersteund";; esac
}

valid_port() { [[ "$1" =~ ^[0-9]{1,5}$ ]] && [ "$((10#$1))" -ge 1 ] && [ "$((10#$1))" -le 65535 ]; }

valid_bind() {
  local ip="$1" part
  [[ "$ip" =~ ^[0-9]{1,3}(\.[0-9]{1,3}){3}$ ]] || return 1
  local IFS=.
  for part in $ip; do [ "$((10#$part))" -le 255 ] || return 1; done
}

valid_network() { [[ "$1" =~ ^[A-Za-z0-9][A-Za-z0-9_.-]{0,63}$ ]]; }

valid_email() { [[ "$1" =~ ^[^[:space:]@,\<\>]+@[^[:space:]@,\<\>]+\.[^[:space:]@,\<\>]+$ ]]; }

get_var() { # get_var BESTAND SLEUTEL: leest een waarde zonder het bestand uit te voeren
  [ -f "$1" ] || return 0
  grep -E "^$2=" "$1" | tail -n 1 | cut -d= -f2- || true
}

generate_secret() {
  if command -v python3 >/dev/null 2>&1; then python3 -c 'import secrets; print(secrets.token_urlsafe(64))'
  elif command -v openssl >/dev/null 2>&1; then openssl rand -base64 64 | tr -d '\n=+/' | cut -c1-64
  else die "python3 of openssl is nodig om een geheime sleutel te genereren"; fi
}

parse_url() { # zet SCHEME, HOST (zonder poort), AUTHORITY; stopt bij ongeldige invoer
  local url="$1" rest
  case "$url" in
    https://*) SCHEME=https; rest="${url#https://}" ;;
    http://*) SCHEME=http; rest="${url#http://}" ;;
    *) die "URL moet met https:// beginnen (http:// alleen met --allow-http voor lokaal testen)" ;;
  esac
  rest="${rest%/}"
  [[ "$rest" =~ ^[A-Za-z0-9]([A-Za-z0-9-]*[A-Za-z0-9])?(\.[A-Za-z0-9]([A-Za-z0-9-]*[A-Za-z0-9])?)*(:[0-9]{1,5})?$ ]] \
    || die "ongeldige URL '$url': gebruik alleen een domeinnaam met optioneel poortnummer, geen pad, gebruikersnaam of query"
  AUTHORITY="$rest"
  HOST="${rest%%:*}"
  if [ "$AUTHORITY" != "$HOST" ]; then valid_port "${AUTHORITY#*:}" || die "ongeldig poortnummer in de URL"; fi
  if [ "$SCHEME" = http ]; then
    [ "$ALLOW_HTTP" = 1 ] || die "http:// is alleen voor lokaal testen; gebruik https:// of voeg --allow-http toe"
  else
    case "$HOST" in *.*) ;; *) die "een https-URL heeft een volledig domein nodig (bijv. typgeit.example.nl)";; esac
  fi
}

write_compose_env() {
  local bind="$1" port="$2" network="$3"
  mkdir -p "$(dirname "$COMPOSE_ENV")"
  (
    umask 077
    {
      printf '# Gegenereerd door deploy/setup.sh. Geen geheimen; alleen poort en netwerk voor Compose.\n'
      printf 'TYPGEIT_BIND=%s\nTYPGEIT_PORT=%s\nTYPGEIT_PROXY_NETWORK=%s\n' "$bind" "$port" "$network"
    } >"$COMPOSE_ENV.new"
  )
  mv "$COMPOSE_ENV.new" "$COMPOSE_ENV"
}

configure_network() {
  local bind port network old_bind old_port old_network
  old_bind="$(get_var "$COMPOSE_ENV" TYPGEIT_BIND)"; old_port="$(get_var "$COMPOSE_ENV" TYPGEIT_PORT)"
  old_network="$(get_var "$COMPOSE_ENV" TYPGEIT_PROXY_NETWORK)"
  if [ -z "$old_port" ]; then
    info "Let op: eerdere versies publiceerden standaard poort 8000. De standaard is nu $DEFAULT_PORT (intern blijft de container op 8000)."
    info "Een bestaande reverse proxy moet naar de nieuwe poort wijzen."
  fi
  info "Bind-adres: 127.0.0.1 (alleen deze host, veiligst), het LAN-IP van deze host, of 0.0.0.0 (alle interfaces)."
  info "Draait Nginx Proxy Manager in Docker op dezelfde host, gebruik dan een gedeeld Docker-netwerk (--proxy-network) of het LAN-IP; 127.0.0.1 vanuit de NPM-container is NIET deze app."
  prompt bind "Bind-adres" "${OPT_BIND:-${old_bind:-${TYPGEIT_BIND:-127.0.0.1}}}"
  prompt port "Poort op de host" "${OPT_PORT:-${old_port:-$DEFAULT_PORT}}"
  prompt network "Extern Docker-netwerk van je proxy (leeg = geen)" "${OPT_NETWORK:-$old_network}"
  valid_bind "$bind" || die "ongeldig bind-adres '$bind' (IPv4, bijv. 127.0.0.1)"
  valid_port "$port" || die "ongeldige poort '$port' (1-65535)"
  [ -z "$network" ] || valid_network "$network" || die "ongeldige netwerknaam '$network'"
  port="$((10#$port))"
  if [ "$bind" = "0.0.0.0" ]; then
    info "Waarschuwing: 0.0.0.0 maakt poort $port bereikbaar op alle interfaces. Beperk dit met een firewall tot je proxy-host en forward poort $port nooit op je router."
  fi
  if [ "$port" -lt 1024 ]; then info "Let op: poort $port is een bevoorrechte poort."; fi
  if [ -e "$COMPOSE_ENV" ]; then cp -p "$COMPOSE_ENV" "$COMPOSE_ENV.bak-$(date +%Y%m%d%H%M%S)"; fi
  write_compose_env "$bind" "$port" "$network"
  CH_BIND="$bind"; CH_PORT="$port"; CH_NETWORK="$network"
  info "Compose-waarden geschreven naar $COMPOSE_ENV (bind $bind, poort $port${network:+, netwerk $network})."
}

write_config() {
  local url from smtp_host smtp_port smtp_user smtp_pass="" secret old_secret old_pass="" use_smtp=1
  prompt url "Publieke URL van de site (bijv. https://typgeit.example.nl)" "$OPT_URL"
  [ -n "$url" ] || die "de publieke URL is verplicht (--url)"
  safe_value "$url"
  parse_url "$url"
  info "Productie hoort achter HTTPS: de reverse proxy (Nginx Proxy Manager) regelt certificaat en poort 443."
  old_secret="$(get_var "$CONFIG" TYPGEIT_SECRET_KEY)"
  old_pass="$(get_var "$CONFIG" TYPGEIT_EMAIL_PASSWORD)"
  secret=""
  if [ -n "$old_secret" ] && [ "$old_secret" != "<genereer-met-setup.sh>" ]; then
    if confirm "Er is al een geheime sleutel. Nieuwe genereren? Alle sessies worden dan ongeldig"; then secret=""; else secret="$old_secret"; fi
  fi
  [ -n "$secret" ] || secret="$(generate_secret)"

  if [ "$NO_SMTP" = 1 ]; then use_smtp=0; fi
  from=""; smtp_host=""; smtp_port=587; smtp_user=""
  if [ "$use_smtp" = 1 ]; then
    prompt from "Afzenderadres voor e-mail (bij Ziggo: je eigen volledige e-mailadres; leeg = geen e-mail instellen)" "${OPT_FROM:-$(get_var "$CONFIG" TYPGEIT_FROM_EMAIL)}"
    if [ -z "$from" ]; then
      use_smtp=0
    else
      valid_email "$from" || die "ongeldig afzenderadres"
      prompt smtp_host "SMTP-server" "$(get_var "$CONFIG" TYPGEIT_EMAIL_HOST)"
      [ -n "$smtp_host" ] || smtp_host="smtp.ziggo.nl"
      prompt smtp_port "SMTP-poort (STARTTLS)" "$(get_var "$CONFIG" TYPGEIT_EMAIL_PORT)"
      [ -n "$smtp_port" ] || smtp_port=587
      prompt smtp_user "SMTP-gebruikersnaam (volledig e-mailadres)" "$(get_var "$CONFIG" TYPGEIT_EMAIL_USER)"
      [ -n "$smtp_user" ] || smtp_user="$from"
      valid_port "$smtp_port" || die "SMTP-poort moet een getal tussen 1 en 65535 zijn"
      [[ "$smtp_host" =~ ^[A-Za-z0-9.-]+$ ]] || die "ongeldige SMTP-server"
      if interactive; then
        read -r -s -p "SMTP-wachtwoord (wordt niet getoond${old_pass:+; leeg = bestaande behouden}): " smtp_pass || true; printf '\n'
      fi
      [ -n "$smtp_pass" ] || smtp_pass="$old_pass"
      safe_value "$smtp_pass"; safe_value "$smtp_user"
      [ -n "$smtp_pass" ] || info "Let op: geen SMTP-wachtwoord ingevuld; bevestigingsmails zullen mislukken."
    fi
  fi
  [ "$use_smtp" = 1 ] || info "Let op: geen e-mail ingesteld; aanmelden met bevestiging werkt dan niet totdat je SMTP instelt."

  mkdir -p "$(dirname "$CONFIG")"
  (
    umask 077
    {
      printf '# Gegenereerd door deploy/setup.sh. Bevat geheimen: niet delen, niet in git.\n'
      printf 'TYPGEIT_SECRET_KEY=%s\n' "$secret"
      printf 'TYPGEIT_ALLOWED_HOSTS=%s\n' "$HOST"
      printf 'TYPGEIT_CSRF_TRUSTED_ORIGINS=%s://%s\n' "$SCHEME" "$AUTHORITY"
      if [ "$SCHEME" = https ]; then
        printf 'TYPGEIT_HTTPS=true\nTYPGEIT_SSL_REDIRECT=true\nTYPGEIT_HSTS_SECONDS=3600\n'
      else
        printf 'TYPGEIT_HTTPS=false\n'
      fi
      printf 'TYPGEIT_USE_X_FORWARDED_HOST=false\n'
      if [ "$use_smtp" = 1 ]; then
        printf 'TYPGEIT_EMAIL_HOST=%s\nTYPGEIT_EMAIL_PORT=%s\nTYPGEIT_EMAIL_STARTTLS=true\n' "$smtp_host" "$smtp_port"
        printf 'TYPGEIT_EMAIL_USER=%s\nTYPGEIT_EMAIL_PASSWORD=%s\nTYPGEIT_FROM_EMAIL=%s\n' "$smtp_user" "$smtp_pass" "$from"
      fi
    } >"$CONFIG.new"
  )
  mv "$CONFIG.new" "$CONFIG"
  chmod 600 "$CONFIG"
  info "Configuratie geschreven naar $CONFIG (rechten 600)."
}

ensure_config() {
  CH_BIND=""; CH_PORT=""; CH_NETWORK=""
  if [ -e "$CONFIG" ]; then
    info "Bestaande configuratie gevonden: $CONFIG (blijft ongewijzigd tenzij je opnieuw instelt)."
    if [ "$MODE" != "check" ]; then
      if [ "$RECONFIGURE" = 1 ] || confirm "Opnieuw instellen? De oude wordt bewaard als .bak"; then
        local bak="$CONFIG.bak-$(date +%Y%m%d%H%M%S)"
        cp -p "$CONFIG" "$bak"; chmod 600 "$bak"; info "Oude configuratie bewaard als $bak"
        configure_network
        write_config
      fi
    fi
  else
    [ "$MODE" = "check" ] && die "configuratiebestand $CONFIG bestaat niet; voer eerst setup zonder --check uit."
    configure_network
    write_config
  fi
  if [ -z "$CH_PORT" ] && [ ! -e "$COMPOSE_ENV" ] && [ "$MODE" != "check" ]; then
    configure_network
  fi
  local perms
  perms="$(stat -c '%a' "$CONFIG" 2>/dev/null || stat -f '%Lp' "$CONFIG")"
  [ "$perms" = "600" ] || { chmod 600 "$CONFIG"; info "Rechten van $CONFIG aangepast naar 600."; }
  validate_compose_env
}

validate_compose_env() {
  [ -f "$COMPOSE_ENV" ] || { info "Geen $COMPOSE_ENV: standaardwaarden (127.0.0.1:$DEFAULT_PORT)."; return 0; }
  local bind port network
  bind="$(get_var "$COMPOSE_ENV" TYPGEIT_BIND)"; port="$(get_var "$COMPOSE_ENV" TYPGEIT_PORT)"
  network="$(get_var "$COMPOSE_ENV" TYPGEIT_PROXY_NETWORK)"
  valid_bind "${bind:-127.0.0.1}" || die "ongeldig TYPGEIT_BIND in $COMPOSE_ENV"
  valid_port "${port:-$DEFAULT_PORT}" || die "ongeldige TYPGEIT_PORT in $COMPOSE_ENV"
  [ -z "$network" ] || valid_network "$network" || die "ongeldig TYPGEIT_PROXY_NETWORK in $COMPOSE_ENV"
}

compose() { TYPGEIT_ENV_FILE="$CONFIG" TYPGEIT_COMPOSE_ENV="$COMPOSE_ENV" "$ROOT/deploy/compose.sh" "$@"; }

run_checks() {
  local args=()
  [ "$SMTP_CONNECT" = 1 ] && args+=(--smtp-connect)
  [ -n "$TEST_MAIL" ] && args+=(--send-test-mail "$TEST_MAIL")
  info "Compose-configuratie controleren..."
  compose config --quiet
  info "Image bouwen en configuratie controleren..."
  compose build
  compose run --rm --no-deps typgeit python manage.py typgeit_check ${args[@]+"${args[@]}"}
}

print_proxy_help() {
  local bind port network host
  bind="$(get_var "$COMPOSE_ENV" TYPGEIT_BIND)"; bind="${bind:-127.0.0.1}"
  port="$(get_var "$COMPOSE_ENV" TYPGEIT_PORT)"; port="${port:-$DEFAULT_PORT}"
  network="$(get_var "$COMPOSE_ENV" TYPGEIT_PROXY_NETWORK)"
  host="$(get_var "$CONFIG" TYPGEIT_ALLOWED_HOSTS)"
  info ""
  info "Nginx Proxy Manager > Proxy Host (jij beheert die zelf; dit script raakt hem niet aan):"
  info "  Domain Names: ${host:-jouw-domein}   Scheme: http   Block Common Exploits: aan"
  if [ -n "$network" ]; then
    info "  Forward Hostname/IP: typgeit   Forward Port: 8000   (NPM moet op Docker-netwerk '$network' zitten)"
  elif [ "$bind" = "127.0.0.1" ]; then
    info "  Forward: alleen bereikbaar vanaf deze host. NPM draait bij voorkeur op deze host buiten Docker,"
    info "  dan: Forward Hostname/IP 127.0.0.1, Forward Port $port. Zit NPM in Docker? Gebruik --proxy-network of een LAN-bind."
  else
    info "  Forward Hostname/IP: $bind   Forward Port: $port"
  fi
  info "  SSL-tab: certificaat kiezen, Force SSL aan. Zet GEEN eigen X-Forwarded-Proto-header erbij."
  info "  Forward poort $port nooit op je router; alleen 80 en 443 naar NPM."
}

cd "$ROOT"
case "$MODE" in
  config-only) ensure_config; print_proxy_help ;;
  check) check_prerequisites; ensure_config; run_checks ;;
  setup)
    check_prerequisites
    ensure_config
    run_checks
    info "Starten (data in het Docker-volume blijft bij herstart en update behouden)..."
    compose up -d
    info "Klaar. Controleer: deploy/compose.sh ps  en  deploy/compose.sh logs -f typgeit"
    print_proxy_help
    ;;
esac
