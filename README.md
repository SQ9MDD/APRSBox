# APRSBox

APRSBox is a lightweight APRS operations application for Raspberry Pi and Linux systems with a native deployment model. The repository contains two FastAPI applications:

- `app.main`: the web GUI
- `app.core_main`: the APRS runtime process responsible for traffic monitoring, outbound queue processing, and periodic schedulers

The project is no longer "GUI only". It already includes a working SQLite-backed configuration model, authenticated GUI, APRS runtime services, Packet Routing flows, APRS-IS uplink runtime, and native installation scripts for OpenRC and systemd hosts.

<img width="1702" height="1147" alt="APRSBox" src="https://github.com/user-attachments/assets/cfa35f80-3db4-4601-af37-ad8fb9f1f4ce" />


## Run Docker Container

If you want to install APRSBox container just use this command:

```bash
docker run -d \
  --name aprsbox \
  --restart unless-stopped \
  -p 8000:8000 \
  -v aprsbox_data:/opt/aprsbox/data \
  -v aprsbox_logs:/opt/aprsbox/logs \
  sq9mddpl/aprsbox:1.8.25.dev
```
Open the web interface: http://127.0.0.1:8000

Docker installation detected. In-app system actions are disabled. Update APRSBox by pulling a newer Docker image and recreating the container with the same volumes. Restart or stop APRSBox using Docker commands.

Example update flow:

```bash
docker pull sq9mddpl/aprsbox:<new-tag>
docker stop aprsbox
docker rm aprsbox
docker run -d \
  --name aprsbox \
  --restart unless-stopped \
  -p 8000:8000 \
  -v aprsbox_data:/opt/aprsbox/data \
  -v aprsbox_logs:/opt/aprsbox/logs \
  sq9mddpl/aprsbox:<new-tag>
```


## Fast Install

If you want to install APRSBox on a target Linux machine, the fastest path is a single installer command.

- run one command
- the script installs packages, creates the Python environment, initializes the database, installs services, and starts the app

**Installer-supported targets**

- Alpine Linux
- Debian, Raspberry Pi OS / Raspbian, and Debian-like systems exposing `ID_LIKE=debian`

**Alpine Linux** (run as root):

```bash
curl -fsSL https://raw.githubusercontent.com/SQ9MDD/APRSBox/main/scripts/install.sh | \
  env APRSBOX_GIT_URL=https://github.com/SQ9MDD/APRSBox.git APRSBOX_GIT_BRANCH=main sh
```

The Alpine installer uses BusyBox user-management tools and Alpine's preferred `doas`, so it does not require the `shadow` or `sudo` packages.

**Raspberry Pi OS / Debian / Debian-like** (use `sudo`):

```bash
curl -fsSL https://raw.githubusercontent.com/SQ9MDD/APRSBox/main/scripts/install.sh | \
  sudo env APRSBOX_GIT_URL=https://github.com/SQ9MDD/APRSBox.git APRSBOX_GIT_BRANCH=main sh
```

**After installation**

- web GUI: `http://<host>:8000/login`
- login: `admin` (override with `APRSBOX_ADMIN_USER`)
- password: set `APRSBOX_ADMIN_PASSWORD` before running the installer/container, or use the random password generated and printed once during installation or first container start (also visible in the container log)

**Security defaults**

- The initial admin password is generated randomly unless `APRSBOX_ADMIN_PASSWORD` is set; `aprs` and other common defaults are refused.
- Session cookies are signed with a unique per-installation secret stored in `data/.session_secret` (permissions `0600`) or with `APRSBOX_SECRET_KEY` (minimum 32 characters). A plain `docker pull` + `docker run` generates a unique secret on first start.
- Outbound HTTP(S) requests made by map tile caching, WX sources and notification webhooks block loopback, private/LAN, link-local and cloud-metadata destinations by default.

See [Configuration and first-run setup](#configuration-and-first-run-setup) for `.env` usage, password/secret rotation, and allowing LAN integrations.

## Configuration and first-run setup

APRSBox works without any configuration file for a basic Docker or native installation.

- **Plain Docker (`docker pull` + `docker run`):** on first start the container creates the initial admin user and prints a one-time random password to the container log. It also generates a unique session-signing secret in `/opt/aprsbox/data/.session_secret` (persisted in the `aprsbox_data` volume). No shared or hardcoded session key is used.
- **Plain native install:** the installer generates the initial admin password and prints it at the end of installation.
- **Custom settings:** copy `.env.example` to `.env`, edit only the values you need, and pass it to Docker with `--env-file .env` (or export the same variables before running `scripts/install.sh`). Do not commit `.env`.

View the one-time Docker admin password with:

```bash
docker logs aprsbox | grep "Generated initial admin password"
```

The main settings are:

| Variable | Purpose | Default when unset |
| --- | --- | --- |
| `APRSBOX_ADMIN_USER` | Initial admin username | `admin` |
| `APRSBOX_ADMIN_PASSWORD` | Initial admin password (at least 8 characters; common defaults are refused) | generated and printed once |
| `APRSBOX_SECRET_KEY` | Session-signing key (at least 32 random characters, e.g. from `openssl rand -hex 32`) | generated in `data/.session_secret` |
| `APRSBOX_OUTBOUND_ALLOWED_HOSTS` | Comma-separated hostnames, IPs or CIDRs allowed for private/LAN outbound requests | empty (private destinations blocked) |
| `APRSBOX_OUTBOUND_ALLOW_PRIVATE` | Set to `1` to allow all private/LAN outbound destinations | `0` |

Good to know:

- Keep the `data` volume/directory. Docker stores `.session_secret` there, so sessions survive container restarts and image updates. Deleting the file generates a new secret and signs everyone out.
- Change the initial admin password after the first login. Setting `APRSBOX_ADMIN_PASSWORD` explicitly is optional.
- If you use a LAN service such as Home Assistant or a local notification webhook, add only that host to `APRSBOX_OUTBOUND_ALLOWED_HOSTS` (for example `homeassistant.local,192.168.1.50`). Prefer the allowlist over `APRSBOX_OUTBOUND_ALLOW_PRIVATE=1`. Cloud metadata addresses remain blocked either way.

## APRS Runtime Scope

Current APRS runtime behavior:

- RX:
  - connects to enabled TCP or serial KISS TNC interfaces
  - reads KISS frames
  - decodes AX.25 UI frames to TNC2 when possible
  - stores frames in SQLite
  - updates heard-station views, band condition processing, and APRS message ingestion
- TX:
  - queues outbound jobs in SQLite
  - processes jobs from the core worker
  - supports `beacon`, `status`, `object`, APRS messages (`direct`, `query`, `ack`), bulletins / announcements, WX, and DIGI TX jobs
  - builds TNC2 lines and wraps them into KISS frames
  - sends them via active monitor connection (with direct transport fallback)
- Packet Routing (DIGI Flows):
  - source is currently `receiver_rf`
  - supports filters (`dupe`, `path`, `strict`, `direct_only`, `digi`, `callsign`, `packet_type`, `icon`, `distance`)
  - supports targets `tx_rf`, `tx_aprsis`, `action_log`, `action_drop`
- APRS-IS uplink:
  - managed automatically from enabled Packet Routing flows with `tx_aprsis` target
  - includes strict guard for blocked path tokens and malformed third-party frames
  - provides runtime diagnostics and counters in GUI
- Scheduling:
  - station beacon scheduler
  - station APRS Status scheduler
  - object scheduler with jitter spacing between object transmissions
  - bulletin / announcement scheduler with jitter spacing between message transmissions
  - WX scheduler

Important current limitation:

- Runtime transport supports `TCP` modem definitions with `host:port` and `SERIALL` modem definitions with `device_path` plus `baud_rate`.
- Packet Routing source runtime is currently limited to `receiver_rf`.

---

# APRSBox PL

APRSBox to lekka aplikacja APRS dla Raspberry Pi i systemów Linux z natywnym modelem instalacji. Repozytorium zawiera dwie aplikacje FastAPI:

- `app.main`: web GUI
- `app.core_main`: proces runtime odpowiedzialny za monitoring ruchu, kolejkę outbound i schedulery okresowe

Projekt nie jest już wyłącznie szkieletem GUI. W repo są działające elementy runtime APRS: RX/TX KISS, kolejka outbound w SQLite, Packet Routing (DIGI Flows), uplink APRS-IS, wiadomości APRS oraz schedulery beacon/status/object/bulletin/WX.

## Szybka instalacja

Najprostszy przekaz dla mniej zaawansowanego użytkownika jest taki:

- uruchamiasz jedno polecenie
- skrypt robi resztę sam

To znaczy:

- instaluje wymagane pakiety systemowe
- tworzy virtualenv Pythona
- kopiuje aplikację do `/opt/aprsbox/app`
- inicjalizuje bazę SQLite
- zakłada konto admin
- instaluje serwisy `aprsbox-web` i `aprsbox-core`
- uruchamia aplikację i sprawdza health check

Alpine Linux:

```bash
curl -fsSL https://raw.githubusercontent.com/SQ9MDD/APRSBox/main/scripts/install.sh | \
  env APRSBOX_GIT_URL=https://github.com/SQ9MDD/APRSBox.git APRSBOX_GIT_BRANCH=main sh
```

Instalator dla Alpine używa narzędzi BusyBox do zarządzania użytkownikami oraz zalecanego w Alpine `doas`, dlatego nie wymaga pakietów `shadow` ani `sudo`.

Raspberry Pi OS / Debian:

```bash
curl -fsSL https://raw.githubusercontent.com/SQ9MDD/APRSBox/main/scripts/install.sh | \
  sudo env APRSBOX_GIT_URL=https://github.com/SQ9MDD/APRSBox.git APRSBOX_GIT_BRANCH=main sh
```

Po instalacji:

- panel WWW: `http://<host>:8000/login`
- login: `admin` (można zmienić przez `APRSBOX_ADMIN_USER`)
- hasło: ustaw `APRSBOX_ADMIN_PASSWORD` przed uruchomieniem instalatora/kontenera albo użyj losowego hasła wygenerowanego i wypisanego raz podczas instalacji lub pierwszego startu kontenera (jest też w logu kontenera)

**Domyślne ustawienia bezpieczeństwa**

- Początkowe hasło admina jest generowane losowo, chyba że ustawiono `APRSBOX_ADMIN_PASSWORD`; `aprs` i inne typowe domyślne hasła są odrzucane.
- Ciasteczka sesji są podpisywane unikalnym sekretem instalacji zapisanym w `data/.session_secret` (uprawnienia `0600`) albo wartością `APRSBOX_SECRET_KEY` (min. 32 znaki). Zwykły `docker pull` + `docker run` generuje unikalny sekret przy pierwszym starcie.
- Wychodzące zapytania HTTP(S) z proxy kafelków map, źródeł WX i webhooków powiadomień domyślnie blokują pętle zwrotne, adresy prywatne/LAN, link-local i metadane chmury.

Szczegóły `.env`, rotacji haseł/sekretów i zezwoleń LAN opisuje sekcja [Konfiguracja i pierwsze uruchomienie](#konfiguracja-i-pierwsze-uruchomienie).

## Konfiguracja i pierwsze uruchomienie

APRSBox działa bez pliku konfiguracyjnego przy podstawowej instalacji Docker lub natywnej.

- **Zwykły Docker (`docker pull` + `docker run`):** przy pierwszym starcie kontener zakłada początkowe konto admina i wypisuje jednorazowe losowe hasło w logu kontenera. Generuje też unikalny sekret sesji w `/opt/aprsbox/data/.session_secret` (zapisanym w wolumenie `aprsbox_data`). Żaden wspólny, stały klucz sesji nie jest używany.
- **Zwykła instalacja natywna:** instalator generuje początkowe hasło admina i wypisuje je na końcu instalacji.
- **Własne ustawienia:** skopiuj `.env.example` do `.env`, zmień tylko potrzebne wartości i przekaż plik do Dockera przez `--env-file .env` (albo wyeksportuj te same zmienne przed uruchomieniem `scripts/install.sh`). Nie commituj pliku `.env`.

Jednorazowe hasło admina w Dockerze zobaczysz przez:

```bash
docker logs aprsbox | grep "Generated initial admin password"
```

Najważniejsze zmienne:

| Zmienna | Znaczenie | Domyślnie, gdy nieustawiona |
| --- | --- | --- |
| `APRSBOX_ADMIN_USER` | Nazwa początkowego admina | `admin` |
| `APRSBOX_ADMIN_PASSWORD` | Początkowe hasło admina (min. 8 znaków; typowe domyślne hasła są odrzucane) | wygenerowane i wypisane raz |
| `APRSBOX_SECRET_KEY` | Klucz podpisywania sesji (min. 32 losowe znaki, np. z `openssl rand -hex 32`) | wygenerowany w `data/.session_secret` |
| `APRSBOX_OUTBOUND_ALLOWED_HOSTS` | Hosty, IP lub CIDR oddzielone przecinkami, którym wolno łączyć się z siecią prywatną/LAN | puste (cele prywatne zablokowane) |
| `APRSBOX_OUTBOUND_ALLOW_PRIVATE` | Ustaw `1`, aby zezwolić na wszystkie prywatne/LAN cele | `0` |

Warto wiedzieć:

- Zachowaj wolumen/katalog `data`. Docker trzyma tam `.session_secret`, więc sesje przetrwają restart kontenera i aktualizację obrazu. Usunięcie pliku wygeneruje nowy sekret i wyloguje wszystkich.
- Zmień początkowe hasło admina po pierwszym logowaniu. Ustawienie `APRSBOX_ADMIN_PASSWORD` jest opcjonalne.
- Jeśli używasz usługi w LAN, np. Home Assistant lub lokalnego webhooka powiadomień, dodaj do `APRSBOX_OUTBOUND_ALLOWED_HOSTS` tylko ten host (np. `homeassistant.local,192.168.1.50`). Preferuj listę dozwolonych hostów zamiast `APRSBOX_OUTBOUND_ALLOW_PRIVATE=1`. Adresy metadanych chmury pozostają zablokowane w obu przypadkach.
