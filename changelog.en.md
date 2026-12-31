# Changelog

## 1.12.37.dev - 2026-12-31
- `Notifications / propagation`: added notifications for interfaces with band assessment, with a threshold from W3 to W5 (default W5). Another notification is possible after at least 30 minutes of continuous W2 assessment.
- `Map / stations and objects`: the message button uses color to indicate messaging capability and remains available when support is unconfirmed. The object owner from the packet is shown in the popup and details.

## 1.12.36.dev - 2026-12-31
- `Band conditions / charts`: the history range selector now also controls the frame cloud. Removed the explanatory text and simplified the legend; lines represent current thresholds and frames are limited by retention.

## 1.12.35.dev - 2026-12-31
- `Band conditions / chart`: replaced per-station points with a time-based cloud of received RF frames. Threshold lines remain visible, historical positions and missing distances are identified, and the expandable station list was removed.

## 1.12.34.dev - 2026-12-31
- `Band conditions / charts`: propagation history now defaults to seven days. A new adjacent station-distance chart shows the P90 baseline and far and very-far thresholds, with a station list and separate direct versus other positions.

## 1.12.33.dev - 2026-12-31
- `Band conditions / upgrade`: basic assessment remains available with direct RF reception even without a new position; the interface marks limited evidence, while W3–W5 still require confirmed positions.

## 1.12.32.dev - 2026-12-31
- `Band conditions`: stabilized distance thresholds using direct-reception history and daily smoothing. The 0,0 position is excluded, and W3–W5 require confirmed, rarely heard stations. Existing history is preserved; new direct positions are collected automatically after updating.


## 1.12.31.dev - 2026-12-31
- `SSH console`: added a simple read-only text console for root. It shows service status, recent messages, stations, and received packets without changing data. The installer and updater install it as `/opt/aprsbox/aprsboxcli`.

## 1.12.30.dev - 2026-12-01
- `Map / stations`: clicking a marker opens an APRSBoxlite-style information popup with station data, reception status, and message and details actions. Marker clustering and separation of overlapping markers remain available.

## 1.12.29.dev - 2026-10-17
- `Web / IPv6`: the HTTP and HTTPS web interface listens on IPv4 and IPv6 when IPv6 is available; otherwise it continues to use IPv4. This applies to systemd/OpenRC installations and the Docker container.
- `HTTPS / redirect`: the port 80 service accepts IPv4 and IPv6 connections and correctly preserves bracketed IPv6 addresses in the `Location` header.

## 1.12.28.dev - 2026-10-15
- `Notifications / Telegram`: added a `Use IPv4 only` checkbox for each transport. Disabled by default; when enabled, tests and notifications use IPv4 to avoid timeouts caused by broken HTTPS connectivity over IPv6. TLS certificate verification remains enabled.
- `Notifications / diagnostics`: connection errors now include the DNS/TLS reason or timeout instead of just `Request failed`; URLs and bot tokens are redacted from error details.
- `Configuration`: the IPv4 setting is stored in the database and configuration backups; existing database migrations and older backup imports retain the default protocol selection.

## 1.12.27.dev - 2026-10-11
- `APRS-IS / reconnect`: the client resumes after an unexpected runtime error, and a login write timeout prevents stalled sockets from blocking retries.

## 1.12.26.dev - 2026-09-16
- `Stations / last activity`: relative activity time now uses the active GUI language, including after automatic table refresh; the English interface now shows values such as `Just now` and `12 minutes ago` instead of Polish text.

## 1.12.25.dev - 2026-09-15
- `Packet Routing / APRS-IS → RF`: saving, enabling, deleting, or reordering a flow now immediately reloads the routing snapshot in the separate `aprsbox-core` process. Callsign and radius changes take effect without a service restart instead of continuing to use stale empty configuration.

## 1.12.24.dev - 2026-09-14
- `Band conditions`: the baseline includes all previous hours, while W4–W5 require confirmed direct reception so single frames and digipeated traffic no longer inflate the assessment.

## 1.12.23.dev - 2026-09-06
- `Objects`: added a compact list with collapsible folders, quick enable/disable actions, and an autocomplete group field.
- `Bulletins`: added matching folders and a separate `Folder` field; the protocol-level `APRS Group` retains its existing meaning.

## 1.12.21.dev - 2026-09-05
- `Dashboard / estimated APRS RF channel load`: added a separate channel-load chart based on estimated AX.25 airtime per RF interface. It uses the same time range, buckets, and zoom as activity charts, shows diagnostic `normal` (<20%), `busy` (20–<40%), and `congested` (≥40%) states, and clearly identifies the result as an estimate from decoded APRS traffic rather than physical DCD/channel utilization.
- `Interfaces / RF bitrate`: KISS serial and TCP interfaces use the fixed default RF modem bitrate of `1200 bit/s`, independent of UART baud rate. Airtime uses raw AX.25 length where available, includes FCS, flags, and a deterministic HDLC bit-stuffing approximation, while excluding KISS framing and unknown TX delay/preamble. The bitrate is intentionally not exposed in the interface form; incomplete history is shown as unavailable data rather than a false zero.
- `Statistics / performance`: airtime is calculated only by the existing closed-bucket aggregator; RX, DigiFlow, RF TX, and APRS-IS dispatch paths remain unchanged. Historical traffic is not backfilled automatically.

## 1.12.20.dev - 2026-09-04
- `Map / station labels`: at zoom `10` and below, the map hides callsigns beside station markers while retaining APRS icons and hover details. The threshold is a global setting, editable through a compact Global Settings field; the default is `10`.
- `Map / station tracks`: simultaneously visible tracks now receive distinct, high-contrast colors from a palette that avoids the dominant road, water, and vegetation colors of common map tiles. A track keeps its color while it is refreshed.

## 1.12.19.dev - 2026-09-04
- `Dashboard / installation health`: the APRSBox Performance tile now assesses the running installation rather than only recent DIGI transmissions. It works while radio interfaces are idle, using a five-minute P95 APRSBox response time, current queue pressure, and recent overflows or dropped frames. Thresholds are tuned for small hosts: 46 ms scores 4/5, while 132–191 ms scores 3/5.
- `Installer and updater`: `uvloop` and `httptools` are optional accelerators installed from prebuilt wheels only. A missing compatible wheel no longer blocks an installation or update; Uvicorn then uses standard `asyncio` and `h11` without compiling from source. When core system tools are missing, the updater installs them with `apt-get update` plus `apt-get install`, or `apk add`, without performing a whole-system upgrade.

## 1.12.17.dev - 2026-09-02
- `Packet Routing / RF TX / performance`: the DIGI RF worker now uses the existing modem-configuration snapshot instead of reading SQLite for every frame. After a successful send, traffic history is persisted asynchronously outside the critical TX path while retaining controlled-shutdown persistence and error handling. The DigiFlow frame-enqueue message is now `DEBUG`, and maintenance runs every 5 minutes rather than every 30 seconds, reducing SQLite contention on lower-powered CPUs.

## 1.12.15.dev - 2026-09-01
- `Stable release`: the RX, DigiFlow, and radar performance changes from the current development cycle have been promoted to the stable channel.
- `RX / performance`: heavy persistence and projection work was detached from the realtime DigiFlow path and moved to a bounded, ordered side-effect queue with controlled shutdown and metrics for latency, overflow, and individual processing stages.
- `Radar / performance`: radar now processes one already parsed position frame in a dedicated worker instead of rebuilding the full station list and reparsing TNC2 history. Exact/wildcard rules, distance checks, repeat-block state, and notifications are preserved, with bounded-queue and per-stage timing metrics added.
- `Docker / multiarch`: `uvloop` and `httptools` remain enabled for Linux `amd64` and `arm64` images, but are optional on legacy `arm/v7`; Uvicorn uses standard `asyncio` and `h11` there without building those packages from source. QEMU and Docker Build & Push actions were also updated.

## 1.12.13.dev - 2026-09-01
- `Packet Routing / diagnostics`: DigiFlow metrics are split by source and interface, cover worker phases and event-loop lag, and routing uses cached configuration, paths, and identities instead of per-frame SQLite reads.
- `APRS-IS / uvloop`: pending transport bytes after a successful `drain()` no longer fail TX; closed transports and genuine write/drain failures remain handled. Thanks to SQ5BUJ for the feedback.
- `Installer and updater`: `/opt/aprsbox/venv` installs `uvloop` and `httptools` from `requirements.txt` and verifies their imports; after a successful backup, the updater retains the newest four database backups by default.
- `Packet Routing / latency`: added lightweight in-memory timing and queue-depth aggregates. Regular RF DIGI now bypasses persistent `outbound_jobs` and uses ephemeral per-interface queues and workers, so one TNC's TX gap or slow transport cannot block another TNC.
- `APRS-IS / TX`: routing now hands frames to a bounded in-memory queue without blocking; a dedicated worker retains the existing socket, `drain()`, and reconnect behavior. Queue overflow immediately drops the frame with a warning and counter.
- `DigiFlow / trace`: per-step diagnostics are persisted outside the realtime path in batches of up to 50 events or every 75 ms using one transaction. History pruning was also moved out of frame processing.

## 1.12.11 - 2026-08-31
- `Stable release`: improved Packet Routing performance and rule handling, refined the Settings interface and color palettes, and now drops expired DIGI and APRS-IS frames instead of releasing them after a delay. The log records the age and limit of a dropped frame to help identify backend or TNC overload.

## 1.12.10.dev - 2026-08-31
- `Packet Routing / stale-frame protection`: the DIGI repeat queue preserves the original receive time and automatically drops frames older than 5 seconds before RF TX; the configured viscous delay is the only extension to that limit. The same `5 s + viscous delay` limit applies to APRS-IS uplink, including the final check immediately before the TCP write. A dropped job records a `WARNING` and a queue reason containing the frame age, limit, and receive time, making overloaded backend or TNC delays diagnosable.

## 1.12.9.dev - 2026-08-30
- `Packet Routing / performance`: the rule editor and history APIs now share one SQLite connection, avoid alert-maintenance writes during reads, and no longer fetch map configuration or initial history twice when opening the page.

## 1.12.8.dev - 2026-08-28
- `GUI / color palettes`: added 29 varied palettes with light and dark variants, including pastel, terrain, retro, and technical sets. Palette selection now uses a compact, scrollable swatch grid without changing how the setting is stored.
- `Settings / layout`: a compact right-hand column beside Global Settings now groups Application update, APRS device identification, and Configuration backup. Repeated local-cache availability and update-time details were removed from the identification panel, while the shortened unstable-channel warning was moved beside the selector.

## 1.12.7.dev - 2026-08-28
- `Objects and items / list`: removed dot artifacts displayed next to symbols and status icons. Narrow icon cells now use fitted padding and no longer apply the ellipsis intended for truncated text; header and other long-value truncation remains unchanged.

## 1.12.6.dev - 2026-08-28
- `Band conditions / assessment stability`: the hour-specific baseline is now phased in only after 7–14 matching samples instead of replacing the full history after just three hours. W4 evidence requirements were tightened, while low model confidence caps the highest reported level at W2, W3, or W4 so an immature baseline no longer reports a false strong opening.

## 1.12.4 - 2026-08-28
- `Stable release`: this release focuses on a strict, burst-resistant APRS-IS uplink and more reliable recovery of native KISS TCP connections after RX silence. Under poor connectivity APRSBox deliberately drops stale frames instead of releasing them later in bursts.
- `APRS-IS / strict freshness`: APRS-IS TX now fails closed under congestion or degraded connectivity. Frames older than 5 seconds are dropped immediately before the transport write, the shared routing queue is bounded to 256 frames, and a full queue drops new input instead of accumulating an unbounded backlog.
- `APRS-IS / TCP anti-burst`: Linux TCP connections now use a 3-second `TCP_USER_TIMEOUT` with aggressive keepalive settings. A non-empty asyncio transport buffer blocks the next frame and aborts the connection, a buffer remaining after `drain()` fails the write, and disconnects use an immediate transport abort so socket closure cannot deliberately flush retained bytes after connectivity returns.
- `Interfaces / RX silence`: the existing `RX Silence Reconnect Timeout (s)` now also covers native KISS TCP connections. The timeout is measured from any received bytes; when exceeded, the socket is closed and the existing loop reconnects it. `0` still disables the watchdog. The serial broker's local TCP connection does not start a second watchdog, so serial retains one shared mechanism on the physical port.
- `Interfaces / GUI`: the same RX timeout field is available for SERIALL and TCP without configuration or database changes.
- `Tests`: added regressions for APRS-IS stale-frame rejection, bounded queue fail-closed behavior, transport abort, and native KISS TCP silence reset by any received bytes.

## 1.12 - 2026-08-27
- `Stable release`: improved the station map and tracks with overlapping-marker spreading and immediate latest-frame updates. Reworked band-condition assessment and diagnostics, separated RF and APRS-IS groups, streamlined interface and help handling, and clarified APRS-IS best-effort transmission without frame buffering or retries.
- `Backend / performance`: removed N+1 queries and per-record I/O, batched settings and list-data reads, reduced SQLite connection churn, and added indexes verified with query plans.

## 1.11.10.dev - 2026-08-26
- `Map / latest frame`: the widget now uses the same live traffic stream as the scroller, so it immediately shows the newest scroller entry instead of waiting for the periodic station-list refresh; QSY, distance, and comment data are enriched from the current station record.
- `Band conditions / service data`: added a diagnostic panel below the model data showing the learned reference baseline, fixed-station median and P90 reach, automatic distance thresholds, and counters for stations, confirmed distant receptions, geographic areas, and RF frames from the sample used by the visible assessment.

## 1.11.8.dev - 2026-08-26
- `APRS-IS / transmission`: the uplink now has an explicit best-effort contract with no frame buffering or retries. A packet is written only through the currently active transport; a missing connection, closing transport, write error, or timeout causes an immediate drop, while reconnect handles new frames only and never replays earlier ones. Routing logs now distinguish `sent` from `drop` instead of describing a direct write as queued.

## 1.11.7.dev - 2026-08-26
- `GUI / help`: help windows are non-modal, stay open while editing forms, and can be dragged across the screen.

## 1.11.6.dev - 2026-08-25
- `Band conditions / reach model`: rebuilt the W0–W5 assessment so that each receiver learns its normal reach from one representative distance per fixed station. Exceptional long-distance receptions are filtered with a robust median/MAD method, while far and very-far station thresholds are derived automatically from the local RF footprint instead of individual observations.
- `Band conditions / reliability`: third-party frames are no longer treated as physical RF observations, confirming a distant station now requires reception in at least three time segments, and W3–W5 require clearer, repeatable evidence. The reference baseline, confidence maturation, and model tuning parameters were also made more consistent.

## 1.11.5.dev - 2026-08-24
- `Messages / groups`: split the previous target groups into `RF groups` and `APRS-IS groups`; on first use, the APRS-IS list inherits the RF groups and can then be configured independently. APRS-IS groups are automatically combined with enabled alarm groups in the APRS-IS connection's `g/...` filter.
- `Map / sources and tracks`: station icons now use the latest chronological position frame from the currently visible sources, keeping each marker at the end of its matching track both with all sources enabled and after selecting a single interface. One visible point still positions the icon without drawing an artificial polyline, while repeated observations at the same position retain the newest source and timestamp.

## 1.11.3.dev - 2026-08-21
- `Interfaces / quick actions`: added a contextual enable or disable button to the interface list, matching the action used for routing rules; changing the status no longer requires opening the editor, updates only the interface activity state, and uses the shared progress modal with a localized result message and error handling.

## 1.11.2.dev - 2026-08-20
- `Map / marker spiderfy`: vendored `OverlappingMarkerSpiderfier` and added optional spreading of overlapping individual markers at high zoom while preserving APRS icons and tooltips. On desktop, hover spreads a group, clicking always opens the selected station's details, and leaving the group's padded area collapses it after a short delay; touch devices retain the safe first-tap-to-spread, second-tap-for-details flow. The threshold is calculated relative to `map.getMaxZoom()`, `Leaflet.markercluster` hands markers over at the same zoom, and spread geometry follows the selected icon-set size.
- `Settings / map`: Global Settings now include a marker-spreading switch, the number of levels before maximum zoom (default `2`), and the overlap distance in pixels (default `20`); values are validated, persisted through application settings, and included in configuration backup v2.

## 1.11 - 2026-08-20
- `Stable release`: consolidated changes from `1.10.7.dev–1.10.16.dev`, including a substantially faster map and station list backed by persistent station-state projection, a redesigned Dashboard with clearer station-readiness assessment, complete HTTPS support for systemd and OpenRC, safer updates, and consistent dialogs, help, and GUI icons. APRS message compatibility was extended, conversations were reorganized into a compact list with selection and bulk deletion, and optional clustering of overlapping map stations remains disabled by default.

## 1.10.16.dev - 2026-08-20
- `APRS messages / conversation list`: rebuilt the list as compact single-line records with fixed columns for selection, callsign, heard status, read state, and deletion; time since the last frame moved to the row tooltip, and status indicators now use a consistent set of Material Design icons.
- `APRS messages / bulk deletion`: added per-conversation checkboxes and a shared tri-state checkbox in the list header, aligned above the selection column; the delete-selected action sits above the trash-button column and removes the chosen conversations together with their messages after one confirmation.
- `Map / station clustering`: grouping overlapping symbols into blue count icons is now optional; a new global Settings switch is disabled by default, so the map normally renders individual APRS icons.

## 1.10.15.dev - 2026-08-16
- `Settings / HTTPS`: added a panel for managing `aprsbox.crt`, `aprsbox.key`, and the optional CA chain in `/opt/aprsbox/data/ssl`; the UI verifies the certificate/key pair, displays file status, supports upload and safe removal, and allows the CA chain to be downloaded. Local PKI generation and Root CA download remain disabled for now.
- `HTTPS / runtime`: the switch persists HTTPS state and restarts services; HTTP mode listens on port `8000`, while HTTPS mode disables that listener, starts Uvicorn with TLS on `443`, and runs a separate service that redirects port `80` to HTTPS with status `308`.
- `Installer / updater`: added redirect-service and Uvicorn-unit support for both systemd and OpenRC, replacing Gunicorn as the web and core service runner; fixed unit migration, explicit HTTPS-state handoff, `CAP_NET_BIND_SERVICE`, and subsequent GUI-driven updates.
- `HTTPS / reliability and help`: the final restart now runs outside the web service cgroup and reports completion, HTTP/HTTPS transitions wait for service recovery and clear stale job state, and the SSL directory is repaired to `aprsbox:aprsbox` mode `0750`; localized help covers mDNS, DNS SAN entries, and certificates issued for IP addresses.

## 1.10.14.dev - 2026-08-16
- `GUI / alerts`: the `Alerts` sidebar item is hidden when `Enable APRS alarms` is turned off.

## 1.10.12.dev - 2026-08-15
- `Settings / dialogs`: native browser `confirm` and `prompt` dialogs were replaced with the shared APRSBox modal for application updates, configuration import, database maintenance, service restart, and host operations; `REBOOT` and `POWER OFF` confirmations require the exact phrase, while the progress modal's close action appears only after the operation finishes.
- `Settings / map sources`: saving and editing a source, reordering, selecting the default source, deleting, and clearing the cache now use the same asynchronous spinner modal, localized result message, and error handling as other system actions; form validation still runs before submission.

## 1.10.11.dev - 2026-08-15
- `GUI / help`: the shared modal used by every help document now has a visible thin scrollbar styled for the active theme; scrolling remains contained inside the dialog instead of propagating to the page behind it.
- `APRS / symbol selection`: symbol lists in `My Station`, `Objects / Items`, and the `Packet Flow` icon filter now show the official aprs.fi symbol-index description beside each icon and code; the description and preview follow the selected primary `/` or alternate `\` table.
- `APRS / modern icons`: fixed the broken `/!` (Police station), `\!` (Emergency), and `/q` and `\q` (grid-square variants) symbols by replacing incorrect files, including files containing an entire sprite sheet, with the proper tiles from the source icon sheets.

## 1.10.10.dev - 2026-08-14
- `Packet Routing / save`: enabling and disabling rules and saving in the editor now use the standard APRSBox dialog with a spinner, result message, and inline error handling without a page reload; after a successful save, the user returns to the appropriate list or edited rule.
- `GUI / help`: every help button now uses an icon enlarged by 50% with a consistent blue accent on the icon, border, and background, making help controls immediately recognizable across all views and color palettes.
- `Map / QTH grid`: reduced four-character locator label size at zoom level `6` to keep labels from dominating or overlapping in the dense grid view.

## 1.10.9.dev - 2026-08-14
- `APRS messages / compatibility`: incoming messages, `ack` acknowledgements, and `rej` rejections now accept alphanumeric identifiers from 1 to 5 characters long; a retransmitted numbered message from the same sender is not duplicated even if its conversation assignment changes, while it is still acknowledged again.

## 1.10.8.dev - 2026-08-14
- `Dashboard / station readiness`: rebuilt the assessment around the APRS-IS connection, the `Local TX → APRS-IS` flow, a defined beacon, and complete `RF → APRS-IS`, `APRS-IS → RF`, and `RF → RF` directions for active interfaces; states now use icons, while active-interface availability is green when complete, dark yellow when partial, and red at zero.
- `Dashboard / layout`: moved Station Readiness into the prominent area beside the chart, removed the recent-important-events card and the duplicated interfaces/RF-activity summary, and fitted the remaining content to the current viewport; the misleading aggregate readiness counter that excluded disabled interfaces was also removed.
- `Dashboard / configuration help`: replaced the readiness card's configuration link with the standard help icon embedded in the card and added an approachable four-language guide through `Interfaces → My Station → Packet Routing`, including the difference between the station's own `Local TX → APRS-IS` flow and the uplink of frames received over RF. Dashboard auto-refresh pauses while help is open and restarts with a full 30-second delay after it closes.
- `Settings / version check`: `Check version` now fetches the GitHub `VERSION` file directly over HTTPS, so it also works in the Docker image where the `git` executable is not installed; the existing Git mechanism remains as a fallback for other sources. Version comparison no longer offers to “update” a newer development build to an older stable release.

## 1.10.7.dev - 2026-08-14
- `Map / station backend`: added the durable `map_station_state` projection, updated while APRS frames are received or transmitted and rebuildable from history; map endpoints no longer reconstruct state by reparsing `traffic_frames` (measured `stations-lite` TTFB dropped from about `3.4 s` to about `63 ms`).
- `Stations / refresh`: the map and station list read the prepared projection, while revision-based polling fetches only changed records and removals; the RF summary no longer scans history either.
- `Dashboard / performance`: recently heard stations and the initial chart now reuse existing projections, traffic KPIs use one query, and heard-station keys are no longer reparsed from `traffic_frames` when the hourly buffer is available.

## 1.10.6 - 2026-08-13
- `Stable release`: merged changes from versions `1.10.2.dev–1.10.5.dev`, including safer configuration backup v2, standardized GUI actions and dialogs, scrolling and usability improvements, automatic APRS Device Identification refresh, the theme-aware Maidenhead/QTH grid with adaptive precision, corrected map world wrapping, and the standard application-update confirmation dialog.

## 1.10.5.dev - 2026-08-13
- `Settings / application update`: replaced the browser-native confirmation prompt shown before an update with the standard APRSBox dialog used by other actions and both color themes; it supports cancellation, Escape, backdrop clicks, and correct focus restoration.

## 1.10.4.dev - 2026-08-13
- `Map / Maidenhead QTH Locator`: added an optional locator-grid layer with a persisted visibility toggle; detail changes with zoom from 2-character fields through 4- and 6-character locators to 8-character extended squares.
- `Map / QTH grid / readability`: labels are centered within the actual Web Mercator cell boundaries, dynamically sized to fit each cell, and use dedicated high-contrast colors, halos, and grid lines for light and dark themes.
- `Map / world wrapping`: stored views and centering commands normalize longitude to `-180…180°`, while `worldCopyJump` prevents the map from remaining on an adjacent world copy without station markers, tracks, and coverage circles.

## 1.10.3.dev - 2026-08-09
- `GUI / actions and dialogs`: standardized save, send, and delete behavior across Interfaces, My Station, WX, Notifications, Objects, and Bulletins with shared confirmations, spinner dialogs, and result messages.
- `Notifications / Packet Routing`: forms retain the edited block position, while the flow editor keeps actions in the current-steps column, sizes the workspace to its contents, and scrolls the filter and rule catalog independently.
- `GUI / scrolling and map`: added subtle theme-aware scrollbars to the routing catalog, conversations, Traffic Monitor, and map scroller; clicking a station in the scroller now centers it on the map.
- `APRS Device Identification`: opening Settings silently refreshes the database in the background when it has never been updated or the last successful update is over 30 days old; failed attempts use a 24-hour retry delay.
- `Settings / ergonomics`: actions, map-source editing, and post-save reloads retain the active panel and scroll position instead of returning to the top of the page.

## 1.10.2.dev - 2026-08-08
- `Configuration backup v2`: expanded the exported configuration and added safe import without breaking runtime references; v1 files are not supported.

## 1.10 - 2026-08-06
- `Stable release`: merged changes from versions `1.9.1.dev–1.9.8.dev`, covering APRS and weather alerts, a new Dashboard, expanded band conditions, streamlined APRS-IS and GUI, extended help, station filters, and safer application updates and system job handling.

## 1.9.8.dev - 2026-08-05
- `Settings / system jobs`: application update, service restart, host reboot, and host power-off now pass the job ID and database path explicitly to their scripts across the privilege boundary, keeping status and progress attached to the same record even when `sudo` is used.
- `Settings / job recovery`: status monitoring detects orphaned update or restart jobs that remain stuck at startup after their process has stopped; it marks them as failed and advises verifying the installed version before trying again.

## 1.9.7.dev - 2026-08-04
- `Stations / filters`: added a compact, single-row card bar with icons and tooltips, including a `Directly heard` filter for stations received over RF without a consumed digipeater hop.
- `Settings / application update`: the modal now shows the actual stage and progress percentage, preserves tracking during the web restart, and completes only on a terminal process status instead of the health endpoint merely becoming available again.

## 1.9.6.dev - 2026-08-01
- `Settings / Help`: added dedicated Markdown help for 8 panels in EN/DE/PL/ES/TLH and simplified the interface by removing repeated descriptions.
- `Help / renderer`: added safe opening of external links from help documents.
- `Alerts / help`: added linked, source-backed CAWF and NWS-WARN guides in EN/DE/PL/ES/TLH covering frame formats, fragmentation, UGC, maps, lifecycle, thresholds, and trust limitations.

## 1.9.5.dev - 2026-07-31
- `Band Condition / GUI and runtime`: the tab is hidden and data collection and processing are disabled when no active RF interface has band assessment enabled; other radio statistics continue to work unchanged.
- `Alerts / formats`: added reception and handling of weather alerts in `CAWF` and `NWS-WARN` formats.
- `Alerts / Poland / administrative areas`: added Polish county (`powiat`) boundaries and warning-area identifier mapping so alerts can display their corresponding areas on the map.
- `Map / performance / initial load`: alert areas are loaded separately after the primary map data, while station icons and callsign labels appear progressively in prioritized batches, preventing tiles from remaining without markers for a long time and keeping the map responsive.

## 1.9.4.dev - 2026-07-29
- `GUI / copy`: reviewed all primary screens and removed redundant section descriptions, repeated instructions, and obvious hints while preserving state, format requirements, validation, and RF or administrative safety warnings.
- `Dashboard / station`: removed the reception description and last RF activity timestamp from the main station card, and reduced its height and spacing.

## 1.9.3.dev - 2026-07-29
- `Interfaces / APRS-IS`: removed the separate `iGATE settings` navigation item; server, port, login, passcode, filter, and connection diagnostics now live directly in the `APRS-IS (RX/TX)` interface form, while the legacy URL redirects to that interface.
- `Interfaces / form`: the editor now uses a stable common section and dedicated panels for SERIALL, TCP, OpenWebRX MQTT, and APRS-IS, preventing fields from unexpectedly changing columns or order when the connection type changes.
- `Interfaces / APRS-IS / GUI`: the APRS-IS connection is now correctly described as RX/TX; the `Enable APRS-IS connection` switch controls the whole shared transport, while the TX column shows the active `TX APRS-IS` flow instead of a misleading TNC lock.
- `Interfaces / APRS-IS / runtime`: disabling the connection now stops both APRS-IS reception and transmission; fields that apply only to physical TNCs are also hidden correctly.
- `Packet Routing / APRS-IS`: the APRS-IS source and target are available only after an APRSIS interface is defined, and backend validation blocks saving or re-enabling those flows after the interface is removed.
- `Packet Routing / Interfaces / GUI`: simplified the forms by removing descriptions and repeated labels already covered by the full help; safety messages, validation, and dynamic configuration values remain visible.
- `Help / I18N`: TNC help and PL/EN/ES/DE translations now document `Receiver RF → TX APRS-IS` and `Local TX → TX APRS-IS` transmission over the same connection.

## 1.9.2.dev - 2026-07-29
- `GUI / menu`: reorganized the sidebar item and section order, and simplified the user strip into compact, aligned icons.
- `GUI / beacon`: added a quick beacon-send button with a centered confirmation dialog and a 10-second resend cooldown indicated by a dimmed icon.

## 1.9.1.dev - 2026-07-29
- `APRS emergency alerts`: added a dedicated tab that consolidates frames by full source callsign, keeps related-frame history and counters, supports timed or indefinite muting, and safely deletes alerts without removing Traffic Monitor frames.
- `Alerts / GUI`: added a global alert modal, Traffic Monitor markers and links, alert list and details, a navigation badge, and modal refreshes for subsequent unmuted frames; the help explains the browser autoplay permission required for immediate sound.
- `Dashboard`: redesigned the home screen with clearer range-based KPIs, an RF activity chart, and compact configuration, service, and runtime summaries.
- `Band Condition / map`: propagation history now offers `24h / 7d / 30d / 365d` ranges and a current-hour point; the last map view and the global coverage-fill setting were also corrected.

## 1.9.0 - 2026-07-26
- `Stable release`: merged a large batch of changes from `1.8.45.dev–1.8.57.dev` into `main`, covering APRS-IS/iGate, messages, Band Condition, Traffic Monitor, map, GUI, performance, and the Alpine installer.

## 1.8.57.dev - 2026-07-25
- `Band Condition / interfaces`: propagation assessment is now optional per interface and disabled by default; the available monitored bands are `2 m` and `70 cm`, with no manual reference-station selection.
- `Band Condition / W0–W5 model`: added automatic learning of the usual fixed-station footprint separately for each interface. The first assessment appears after 24 hours, while opening detection considers station counts, typical reach, distances, distant stations, and newly heard geographic areas.
- `Band Condition / confidence and history`: added a conservative confidence index that improves as more data is collected and is capped at 30% after the first day, 55% after one week, and 90% after 30 days; the view also includes a simple W0–W5 indicator with a clear scale legend, an hourly chart covering the last 365 days, and a separate subtle model-data panel showing collected samples, learning stage, and progress toward initial and mature assessments.
- `Band Condition / performance`: moved analysis out of the frame-receive hot path and into the shared five-minute aggregator; frames are parsed once, and detailed observations and history use bounded retention.

## 1.8.56.dev - 2026-07-24
- `Messages / APRS-IS`: fixed ACKs and automatic replies to the local station; they return through `Local TX → APRS-IS` without RF transmission.
- `Traffic Monitor / colors`: added row highlighting by frame origin and direction, a modal legend, and high-visibility yellow `APRS-IS → RF` warnings with an `IS → RF` badge.
- `APRS-IS → RF`: added one-click callsign and radius clearing to restore message-only mode.

## 1.8.55.dev - 2026-07-23
- `iGate / messages`: the mandatory delivery rule now uses every active TX-enabled TNC automatically; eligible messages and the associated sender position bypass the callsign-and-radius rule, while empty rule fields enable message-only mode.
- `Routing / logs`: steps that do not apply to a packet or were bypassed are shown as `skipped` instead of `passed`.

## 1.8.54.dev - 2026-07-23
- `APRS-IS / routing`: added APRS-IS as an interface and safe `APRS-IS → RF` routing.
- `iGate / messages`: added bidirectional APRS message gating with local reachability checks and correct `qAR`/`qAO`.

## 1.8.53.dev - 2026-07-14
- `Messages / group conversations`: added threads for explicitly configured target groups with sender labels; other groups are ignored, while group messages are transmitted once without a message number, ACK, or retry.
- `Messages / settings / GUI`: added a default path, reception for any SSID of the local callsign, and a validated group list (`ALL`, `QST`, `CQ` on first use); the panel was simplified and multilingual help was expanded.

## 1.8.52.dev - 2026-07-08
- `GUI / layout / consistency`: normalized margins, spacing, and panel borders across screens; aligned `Map`, `Traffic Monitor`, `Statistics`, `My Station`, and settings forms with the shared style, and refined the collapsible sidebar.

## 1.8.50.dev - 2026-07-05
- `Help / GUI / I18N`: added complete local Markdown help files in `PL/EN/ES/DE` for `iGate settings`, `Notifications`, `Messages`, `WX`, `My Station`, and `TNC`, wired them to the contextual help icon, and normalized the icon placement across page headers.

## 1.8.49.dev - 2026-06-29
- `Performance / runtime / SQLite`: trimmed hot paths for low-end hardware: radar now checks `radar_enabled` before heavy evaluation, `traffic_frames` cleanup moved out of the RX hot path into batched maintenance cleanup, short caches were added for traffic/station snapshots, SQLite hot-path indexes were added for outbound/messages, the WX scheduler offloads blocking refresh work to a thread, and the `Messages` page no longer polls `unread-status` twice.
- `Map / first load / rendering`: first map entry now uses a lightweight marker payload (`stations-lite`), while station details and `mobile_tracks` are fetched separately after the first render; the frontend now updates markers, PHG coverage, and tracks incrementally instead of doing a full redraw, which shortens the wait for visible points and removes overlay flicker.

## 1.8.48.dev - 2026-06-25
- `Traffic Monitor / filters`: in response to GitHub `issue #53` (`Traffic monitor - filters`), the main toolbar now provides frontend-only quick filters for `RX`, `TX`, and remote-client `TX` frames, a grep-like text filter, and `Clear filters`; all filters are applied live to incoming SSE refreshes without backend changes.

## 1.8.47.dev - 2026-06-25
- `GUI / sidebar / scrolling`: in response to GitHub `issue #54` (`Menu panel independent scrolling`), the desktop sidebar now scrolls independently from the main content while keeping its scrollbar hidden.

## 1.8.46.dev - 2026-06-23
- `Settings / Global settings / Traffic frames`: added a global traffic history retention setting (`1h` to `6h` in `30 min` steps, plus `12h` and `24h`, default `1h`) that controls `traffic_frames` cleanup; map visibility for stations, objects, and tracks now follows this data-retention window directly.
- `Messages / TX / multi-TNC`: fixed outbound error handling for `Transmit on all active interfaces`; a single TNC failure no longer marks the whole message as `failed` while the same TX round is still running on other interfaces or one of them already transmitted successfully.
- `Messages / retry`: a message now moves to `failed` only after the whole send round for the same `scheduled_at` finishes without any `sent` job, restoring normal retry/ACK flow for `fail + success` multi-TNC cases.

## 1.8.45.dev - 2026-06-22
- `My Station / Beacon`: limited the station callsign in the beacon form to at most 6 printable ASCII characters, with backend validation as well.
- `My Station / Beacon`: the `callsign` and `Beacon Path` fields are now normalized to uppercase both in the form and on save.
- `My Station / Location`: blocked manual editing of `latitude` and `longitude`; coordinates are now set only through the `Get location` button.
- `Settings / Global settings`: moved the `Save Global Settings` button to the bottom of the block, and `Coverage fill opacity` now defaults to `10%` unless the user already saved a custom value.
- `Settings / Global settings / I18N`: added missing translations for the `Icon set` field, its option list, and the helper text below the select.

## 1.8.44 - 2026-06-22

### Stable release
- Stable promotion from the `dev` branch to `main`.

### Included development snapshots
- changes from `1.8.25.dev` to `1.8.43.dev`

### Highlights
- `Map / UX / diagnostics`: reworked the map and situational monitoring stack with a better viewport layout, the `Latest packet` / last digi scroller, per-TNC visibility filters, tooltip cleanup, and refined APRS icon rendering.
- `Routing / TX / APRS-IS`: added the logical `Local TX` source, the neutral `Internal TX` mode, hard guards for APRS-IS uplink and locally generated frames, and per-TNC pacing for TX queues.
- `DIGI / flow engine`: expanded `Path rule and DIGI guard`, activated the `Rate limit filter`, enforced a safe RF step order, and propagated TNC rename operations into flow references.
- `Objects / Bulletins / content`: added scheduled and recurring object transmission, minute-precision `Valid until`, object timestamp generation at real TX time, manual `Send now`, hidden `killed` objects, and local Markdown help for `Objects` and `Bulletins`.
- `Integrations / RX / parser`: added `OpenWebRX MQTT (RX only)` with `APRS/SONDE/ADSB` support, local deduplication, extended diagnostics, and improved Mic-E decoding and presentation.
- `Maintenance / GUI / I18N`: added Spanish and multilingual changelogs (`PL/EN/ES/DE`), Docker mode guards for host actions, SQLite runtime diagnostics with safe reset, Telegram/webhook notifications, the new sidebar logo, and local help files.

## 1.8.43.dev - 2026-06-21
- `Traffic Monitor / KISS RX`: empty KISS data frames (`0x00` with no payload) from TCP/IP TNCs are now ignored, so Traffic Monitor no longer shows `AX.25 decode failed (payload too short (0B))` noise between valid packets.
- `Changelog / I18N`: added a German changelog file and `DE` content selection based on the current GUI language.

## 1.8.42.dev - 2026-06-21
- `GUI / sidebar / branding`: replaced the old sidebar branding (icon + `APRSBox` + `Native APRS console`) with the new APRSBox logo rendered as inline SVG.
- `GUI / sidebar / logo`: wired logo colors into the existing theme and palette system through CSS variables, so the branding updates automatically when the user switches the GUI theme.
- `GUI / sidebar / layout`: kept the logo responsive inside the current sidebar width, without widening the sidebar or disturbing the menu layout.

## 1.8.41.dev - 2026-06-20
- `Help / Objects / Bulletins`: added local Markdown help files for the `Objects` and `Bulletins / Announcements` tabs in `PL/EN/ES`, together with basic document navigation and GUI form integration.

## 1.8.40.dev.mice - 2026-06-17
- `Mic-E / Station Details`: expanded Mic-E diagnostics directly inside station details, without a separate section or empty labels; also fixed `message capable` priority so the raw type byte wins over device metadata.

## 1.8.39.dev - 2026-06-15
- `Map / modern icons`: centered the overlay on the icons and added a stronger shadow for readability.

## 1.8.38.dev - 2026-06-14
- `DIGI / Rate limit filter`: activated the existing `Rate limit filter` block for flows with `TX = tnc radio`; the filter keeps the last passed frame per instance, drops subsequent frames until the configured 5-60 s limit expires, and logs the block together with the active limit.
- `DIGI / Rate limit filter`: added a source-callsign mask with `*` wildcard support; the limit now applies to matching callsigns, and `*` covers all sources.
- `DIGI / Path rule`: for RF flows, the forced order remains in place so `Rate limit filter` is always placed directly before `Path rule and DIGI guard`.

## 1.8.37.dev - 2026-06-11
- `Objects / timestamp`: temporary objects now compute the APRS timestamp only at the moment of a real frame transmission (`DDHHMMz`), while permanent objects still use the fixed `111111z`.
- `DIGI / Path rule`: the `Paths (TRACE / traced)` field description now includes example paths `WIDE1-1`, `WIDE2-1` and `WIDE2-2`, and for flows with `TX = tnc radio` the order is enforced strictly: `Duplicate Filter (viscous-delay)` is always first and `Path rule and DIGI guard` is always last.
- `Map / scroller / objects`: fixed object rendering in the right map scroller so it uses the correct `display_callsign`.

## 1.8.36.dev - 2026-06-11
- `Outbound/TX queue`: fixed local-generated pacing so delayed frames are eventually transmitted instead of being rescheduled indefinitely.
- `DIGI / TNC rename`: renaming a TNC now propagates to DIGI flow source/target references and RF step configs, so routing keeps pointing at the same interface.

## 1.8.35.dev - 2026-06-11
- `Outbound/TX queue`: added per-TNC pacing for locally generated APRSBox frames so objects, bulletins, beacons, WX, status and manual TX are spaced out before physical transmission instead of being sent back-to-back.

## 1.8.34.dev - 2026-06-09
- `Objects / inbound-outbound`: killed objects no longer appear in the visible list/map, while outbound frames still use `_` for killed object packets.
- `Objects / manual TX`: added a `Send now` button in object edit mode to force a manual object transmission.
- `GUI / icons`: added a global APRS icon set selector (`legacy` / `modern`) and wired the local PNG symbol directory into the whole GUI.

## 1.8.33.dev - 2026-06-05
- `Map / station list`: fixed icon and color mixing in the right map scroller by removing base-callsign lookup; entries now use the exact `display_callsign`.

## 1.8.32.dev - 2026-06-03
- `Notifications / Telegram / webhooks`: implemented Telegram webhook notifications for messages and station radar.

## 1.8.30.dev - 2026-06-01

### Highlights
- `My Station / TX target`: added a new `Internal TX` option as a neutral mode without a physical RF transmitter.
- `Changelog / I18N`: added multilingual changelog files (`PL/EN/ES`) with automatic content selection based on the current GUI language.
- `UX / availability`: the `Internal TX` option is always visible in the transmitter interface list, regardless of flow configuration.
- `UX / messaging`: added a contextual message in `My Station` for `Internal TX` with active `Local TX -> APRS-IS` flow (frames may be forwarded to APRS-IS).
- `UX / messaging`: added a contextual message in `My Station` for `Internal TX` without an active flow (`Internal TX` behaves locally like a `black hole`).
- `Outbound/runtime`: for `Internal TX`, jobs are marked as `internal_tx_only`; they do not perform RF/TCP/serial transport, but still build a frame and pass it to the `Local TX` pipeline (routing decides what happens next, e.g. APRS-IS).
- `Logs and preview`: `Station TX Log` entries for this mode now show `Internal TX` instead of `Unknown interface`.
- `Tests`: added regressions for `Internal TX` without active APRS-IS flow, queueing without `interface_id`, and runtime path without RF transport attempts.

### Notes
- Older entries are still in Polish. They are included below until full translation is completed.

## 1.8.31.dev - 2026-06-02
- `Objects / Items`: added scheduled and recurring object transmission (`issue #31`, SQ2FRG).
- `I18N`: added Polish translations.

## 1.8.26.dev - 26.05.2026

### Najważniejsze zmiany
- `Map / layout`: usunięto stałe wyliczanie wysokości mapy (`clamp(...100vh...)`) i przełączono kartę mapy na układ flex-fill, żeby mapa wypełniała dostępne miejsce do dołu viewportu bez dokładania drugiego scrolla strony (desktop).
- `Map / kontenery`: dodano łańcuch `min-height: 0` dla `content -> map-panel -> panel-body -> map-page -> map-stage`, przy zachowaniu naturalnej wysokości toolbara oraz `height: 100%` dla elementu Leaflet względem wrappera.
- `Map / resize`: dodano obserwację rozmiaru kontenera mapy (`ResizeObserver`) i zdławione wywołanie `map.invalidateSize()`, bez zmian logiki APRS, warstw, tooltipów i SSE.
- `Map / scroller`: dodano widżet pod `Latest packet` (układ `ikonka | znak | ostatni digi`) z aktualizacją na żywo z tego samego strumienia ruchu (`/api/traffic/stream`) oraz przełącznikiem `show/hide` na toolbarze mapy.
- `Map / scroller / APRS`: kolumna `digi` pokazuje ostatni rzeczywisty digi, który powtórzył ramkę (z pominięciem aliasów typu `WIDE*/TRACE*` i `q*`) z obsługą monitorów oznaczających `*` tylko na ostatnim hopie; zachowano pełny znak digi z SSID (normalizacja tylko `-0`).
- `Map / scroller / oznaczenia`: przy znaku stacji dodano znaczniki `*` (direct RF), `#` (third-party iGate->RF), `@` (powtórzone przez lokalną stację); własne ramki lokalnej stacji są widoczne także dla `TX`.
- `Map / scroller / kolor`: kolor znaku stacji skaluje się wg odległości i bieżącej skali mapy (`czerwony -> żółty -> zielony`), a dla stacji bez pozycji używany jest kolor czarny.
- `Map / viewport`: domknięto desktopowy layout mapy do wysokości viewportu (bez wyciekania mapy pod dolną krawędź strony) oraz ukryto wizualny pasek scrolla sidebara na zakładce Map.

## 1.8.25.dev - 24.05.2026

### Najważniejsze zmiany
- `Docker mode / detekcja`: dodano centralną flagę `is_container_mode` opartą o `APRSBOX_CONTAINER=1`.
- `Settings -> Application update`: w trybie Docker ukryto akcję `Update application` i pozostawiono `Check version` wyłącznie jako operację informacyjną (bez sugerowania aktualizacji przez GUI).
- `Settings -> Danger zone`: w trybie Docker sekcję akcji systemowych zastąpiono komunikatem o wyłączeniu akcji hosta oraz instrukcją użycia komend Docker.
- `Backend/API / hard guard`: endpointy `POST /settings/update-application`, `POST /settings/restart-services`, `POST /settings/reboot-host` i `POST /settings/poweroff-host` odmawiają działania w Docker mode (`HTTP 409`, kontrolowany JSON, bez 500/tracebacków).
- `System scripts`: w Docker mode nie są uruchamiane skrypty `update.sh`, `restart-services.sh`, `reboot-host.sh`, `poweroff-host.sh`.
- `Settings -> Configuration backup`: backup/restore konfiguracji pozostają aktywne w Docker mode; komunikat po imporcie wskazuje restart/recreate kontenera komendami Docker.
- `Docker docs`: doprecyzowano `README` — aktualizacja kontenera przez pull nowego obrazu i recreate kontenera z tymi samymi wolumenami.
- `Testy`: rozszerzono testy regresyjne `Settings` o guardy Docker mode (UI + router) oraz asercję braku uruchamiania skryptów systemowych.

## 1.8.24 - 24.05.2026

### Stable release
- Migracja wydania z gałęzi `dev` do `main`.

### Included development snapshots
- zmiany od `1.8.21.dev` do `1.8.23.dev`

### Najważniejsze zmiany
- `I18N / języki GUI`: dodano pełne wsparcie języka hiszpańskiego (`es`) i rejestrację w `SUPPORTED_LANGUAGES`.
- `Mapa / tooltip stacji`: uproszczono tooltip (usunięto `Destination` i `Packet type`), dodano sekcję zdekodowanych danych w formie badge'y oraz poprawiono czytelność odstępami.
- `Mapa / filtry interfejsów`: dodano filtrowanie widoku mapy per interfejs TNC (`show/hide`) dla markerów stacji, pokrycia PHG i śladów oraz przeniesiono przełączniki do górnej belki mapy.
- `API mapy`: rozszerzono payload `/api/map/stations` o `stations[*].interface_id`, `mobile_tracks[*].points[*].interface_id` i listę `interfaces` dla filtrowania frontend.

## 1.8.23.dev - 24.05.2026

### Najważniejsze zmiany
- `Mapa / filtry interfejsów`: dodano filtrowanie widoku mapy per interfejs TNC (`show/hide`) dla markerów stacji, pokrycia PHG i śladów.
- `Mapa / toolbar`: przełączniki interfejsów przeniesiono do górnej belki z ikonami mapy (bez osobnego wiersza pod paskiem narzędzi).
- `API mapy`: payload `/api/map/stations` rozszerzono o `stations[*].interface_id`, `mobile_tracks[*].points[*].interface_id` oraz listę `interfaces` używaną przez filtr frontend.

## 1.8.22.dev - 23.05.2026

### Najważniejsze zmiany
- `Mapa / tooltip stacji`: usunięto z tooltipa pola `Destination` i `Packet type`.
- `Mapa / tooltip stacji`: dodano na końcu sekcję zdekodowanych danych w formie badge'y, analogicznie do kolumny `Data` w zakładce `Stacje`.
- `Mapa / tooltip stacji`: usunięto duplikację `Prędkość` i `Kurs` w części tekstowej tooltipa (pozostają wyłącznie w badge'ach danych).
- `UX`: dodano dodatkowy odstęp między podstawowymi polami tooltipa a sekcją zdekodowanych badge'y dla lepszej czytelności.

## 1.8.21.dev - 21.05.2026

### Najważniejsze zmiany
- `I18N / języki GUI`: dodano nową paczkę językową `es` (`Español`) i rejestrację języka w `SUPPORTED_LANGUAGES`, dzięki czemu hiszpański jest dostępny do wyboru w `Settings -> Global Settings`.
- `I18N / katalog tłumaczeń`: dodano pełny katalog `app/languages/es.json` (spójny kluczami z `en.json`) dla tłumaczeń interfejsu.
- `APRS/AX.25 terminology (ES)`: w tłumaczeniach hiszpańskich doprecyzowano słownictwo operatorskie (m.in. `baliza`, `trama`, `trayectoria`, `salto`, `indicativo`, `digipeater`/`digirrepetidor`, `APRS-IS`, `iGate`) dla lepszego odwzorowania realnych pojęć w pracy APRS.
- `Testy I18N`: rozszerzono testy o walidację zgodności kluczy katalogu `es` względem `en` oraz zaktualizowano asercję listy obsługiwanych języków.

## 1.8.20 - 21.05.2026

### Stable release
- Wydanie stabilne z linii `dev`.

### Included development snapshots
- zmiany od 1.8.1.dev do 1.8.19.dev

### Najważniejsze zmiany
- `OpenWebRX MQTT (RX only)`: dodano nowy interfejs RX z obsługą `APRS/SONDE/ADSB`, lokalną deduplikacją i rozszerzoną diagnostyką runtime.
- `Routing / APRS-IS`: dodano źródło `Local TX` z bezpiecznym routowaniem wyłącznie do `APRS-IS uplink` lub `Black Hole` oraz twardymi guardami strict-filter.
- `APRS parser`: rozszerzono obsługę pogodową o `Xxxx` (promieniowanie) oraz naprawiono dekodowanie Mic-E z ambiguity (`K/L/Z`) wraz z metadanymi niejednoznaczności pozycji.
- `Beacon / valid-until`: dodano tryb `Proportional Path` dla beaconu pozycji oraz rozszerzono `Ważne do (UTC)` dla obiektów/biuletynów o dokładność do minuty (`YYYY-MM-DD HH:MM`).
- `Traffic / Messages`: dodano lokalne filtry per interfejs TNC w `Traffic Monitor`, nowe zapytania `?APRSD` i `?DX` oraz guardy DIGI dla ramek `message/query`, `third-party` i już powtórzonych lokalnie.
- `Runtime / maintenance`: wzmocniono niezawodność warstwy `TNC SERIAL` (I/O, timeouty, init/close) oraz dodano diagnostykę konserwacji SQLite i bezpieczny reset danych runtime.

## 1.8.19.dev - 19.05.2026

### Najważniejsze zmiany
- `Objects / Bulletins`: pole `Ważne do (UTC)` obsługuje teraz datę i godzinę (`HH:MM`) w formularzu (`datetime-local`), zamiast samej daty.
- `Walidacja`: backend akceptuje formaty `YYYY-MM-DD` oraz `YYYY-MM-DD HH:MM` (także `YYYY-MM-DDTHH:MM` z formularza) i normalizuje zapis.
- `Wygaszanie`: schedulery i runtime wygaszają aktywność obiektu/biuletynu z dokładnością do minuty UTC; dla starych rekordów z samą datą zachowano kompatybilność (ważność do końca dnia UTC).
- `Testy`: zaktualizowano testy sekcji i flow outbound dla scenariuszy `valid_until_utc` z godziną.

## 1.8.18.dev - 17.05.2026

### Najważniejsze zmiany
- `Settings -> Database maintenance`: rozszerzono panel o diagnostykę kondycji SQLite (`DB/WAL/SHM size`, `page_count`, `freelist_count`, `quick_check`) oraz czytelną rekomendację, czy `VACUUM` jest potrzebny.
- `VACUUM / bezpieczeństwo`: rekomendacja `VACUUM` opiera się na odzyskiwalnej przestrzeni (próg rozmiaru + udział wolnych stron), a uruchomienie pozostaje blokowane, gdy jakikolwiek interfejs `TNC` jest aktywny.
- `Runtime maintenance`: dodano bezpieczną akcję `Reset runtime logs/data`, która czyści wyłącznie tabele operacyjne (logi/ramki/statystyki runtime) bez modyfikacji tabel konfiguracyjnych (`TNC`, `DIGI flows`, ustawienia stacji/WX, users itp.).
- `I18N (PL)`: uzupełniono tłumaczenia sekcji konserwacji bazy dla nowych etykiet, opisów, rekomendacji i komunikatów akcji, eliminując mieszanie języka polskiego i angielskiego w GUI.
- `Testy`: dodano/rozszerzono testy regresyjne dla snapshotu maintenance DB, bezpiecznego resetu runtime oraz nowych akcji/endpointów w `Settings`.

## 1.8.17.dev - 17.05.2026

### Najważniejsze zmiany
- `Routing / źródła`: dodano nowe logiczne źródło `Local TX`, które obejmuje wyłącznie ramki wygenerowane lokalnie przez APRSBox (beacon/status/WX/object/item/bulletin/message), bez mapowania na fizyczny `TNC TX`.
- `Routing / bezpieczeństwo`: dla `Local TX` dozwolone są tylko targety `APRS-IS uplink` i `Black Hole`; backend odrzuca konfiguracje `Local TX -> RF/TNC` i inne niedozwolone kombinacje.
- `APRS-IS strict filter`: dla `Local TX -> APRS-IS` utrzymano obowiązkowy strict filter (bez dublowania logiki), rozszerzony o twardy wymóg metadanych `origin=local_generated` + `local_generated=true` oraz blokadę ramek `third-party` i `q constructs`.
- `Outbound/runtime`: lokalnie generowane ramki otrzymują spójne metadane źródła (`local_generated`) i trafiają do istniejącego pipeline routingu, dzięki czemu uplink APRS-IS działa wyłącznie przez reguły flow (bez bocznego mechanizmu).
- `UI + I18N + testy`: edytor reguł pokazuje `Local TX` z opisem i zawęża listę targetów; dodano tłumaczenia `PL/EN` oraz testy walidacji i testy runtime dla scenariuszy `Local TX`.

## 1.8.16.dev - 17.05.2026

### Najważniejsze zmiany
- `APRS parser / Mic-E`: naprawiono dekodowanie `destination` z dozwolonym `ambiguity-space` (`K/L/Z`) zgodnie z regułami Mic-E, dzięki czemu poprawne ramki (np. `UQUQ1L`) nie są już odrzucane.
- `APRS parser / Mic-E`: dodano metadane pozycji przybliżonej (`position_ambiguity_digits`, `position_ambiguous`) oraz wyznaczanie współrzędnych jako reprezentacji pozycji nieprecyzyjnej zamiast fałszywej pełnej precyzji.
- `Stations/Map payload`: przekazano informacje o ambiguity do snapshotów stacji i payloadu mapy bez zmian w istniejącym renderowaniu warstw/markerów.
- `Testy`: dodano regresje dla poprawnej ramki Mic-E z ambiguity (`UQUQ1L`) oraz przypadek negatywny z niedozwolonym znakiem; utrzymano zielone testy parsera APRS i snapshot/map.

## 1.8.13.dev - 15.05.2026

### Najważniejsze zmiany
- `TNC SERIAL / close`: domyślnie wyłączono opuszczanie linii sterujących DTR/RTS przy zamknięciu portu (`drop_control_lines=False`), aby ograniczyć nieplanowane resety części urządzeń USB-serial.
- `TNC SERIAL / open`: dodano defensywne `O_CLOEXEC` (jeśli wspierane przez system) oraz doprecyzowano konfigurację portu do trybu raw `8N1` bez hardware/software flow control.
- `TNC SERIAL / flush`: zmieniono kolejność inicjalizacji portu: najpierw `tcsetattr`, potem opcjonalny `tcflush`, żeby czyścić bufory już po przełączeniu w docelowy tryb.
- `TNC SERIAL / IO`: `read_serial_chunk()` zwraca teraz `b""` po `InterruptedError` z `select`, a `write_serial_data()` używa jednego deadline dla całej operacji zapisu (z retry po `InterruptedError`), co stabilizuje timeouty pod obciążeniem.
- `Testy`: dodano testy niskopoziomowe modułu serial (`open/close/read/write`, `O_CLOEXEC`, `CRTSCTS`, semantyka timeoutów), bez wymogu fizycznego portu.

## 1.8.11.dev - 11.05.2026

### Najważniejsze zmiany
- `Messages / APRS queries`: dodano obsługę `?APRSD` z odpowiedzią `Directs= ...` (stacje słyszane bezpośrednio, bez zużytych hopów digi).
- `Messages / APRS queries`: dodano obsługę `?DX` z krótkim raportem `DX: D ... A ...` (najdalsza stacja direct oraz najdalsza stacja ogółem).
- `Messages / query list`: odpowiedź na `?APRS` została rozszerzona o nowe pozycje `?APRSD` i `?DX`.

## 1.8.10.dev - 11.05.2026

### Najważniejsze zmiany
- `Traffic Monitor / interfejsy`: dodano lokalny filtr widoczności ramek per interfejs TNC w GUI (`Pokaż/Ukryj` dla każdego aktywnego interfejsu), bez zmian w API i schemacie bazy.
- `Traffic Monitor / UX`: przełączniki filtrów interfejsów zmieniono na ikonowe (`eye` / `eye-off`) z zachowaniem `aria-label` i `title` dla dostępności.
- `Traffic Monitor / licznik`: licznik `entries` prezentuje teraz liczbę wpisów widocznych po aktywnych filtrach interfejsów.
- `Zakres zmian`: filtr działa wyłącznie po stronie frontend (stan sesyjny; po odświeżeniu strony wraca domyślny widok wszystkich interfejsów).

## 1.8.8.dev - 11.05.2026

### Najważniejsze zmiany
- `DIGI / Path rule`: obowiązkowy krok `Reguła ścieżki` rozszerzono o wbudowane guardy blokujące wejście ramki do kolejki DIGI/TX dla: `message/query` do lokalnych stacji (`My station`, `WX station`), ramek `third-party` (`}`) oraz ramek już powtórzonych przez lokalną stację (`CALL-SSID*` w path).
- `UI / nazewnictwo`: zmieniono nazwę kroku na `Reguła ścieżki i ochrona DIGI` (`Path rule and DIGI guard`) oraz dodano krótki opis i listę przypadków blokowanych przez guardy w edytorze reguł.
- `Diagnostyka`: dodano jednoznaczne kody przyczyny odrzucenia (`DIGI_GUARD_*`) w logu wykonania DIGI Flow.
- `Testy`: dodano regresyjne testy scenariuszy local `message/query`, `third-party`, `already repeated by local` oraz przypadków, które nie powinny być blokowane przez nowe guardy.

## 1.8.7.dev - 10.05.2026

### Najważniejsze zmiany
- `Nowy interfejs RX`: dodano typ `OpenWebRX MQTT (RX only)` z konfiguracją pełnym URL (`mqtt://`/`mqtts://`) i topiciem pobieranym ze ścieżki URL.
- `Bezpieczeństwo danych`: hasło w URL jest maskowane w UI i diagnostyce (`***`); pełny URL z hasłem nie trafia do logów/statusów błędów.
- `Runtime RX`: dodano odbiór ramek APRS z MQTT (JSON), akceptację `mode=APRS` (jeśli `mode` istnieje), odrzucanie invalid JSON z licznikiem oraz mapowanie do wspólnego pipeline TNC2.
- `OpenWebRX SONDE`: dodano obsługę `mode=SONDE` przez bezpieczne mapowanie do ramki `APRS Object` (źródło: lokalny `CALLSIGN-SSID` z `My Settings`), z zachowaniem danych telemetrycznych w komentarzu i symbolem balonu.
- `OpenWebRX ADSB`: dodano obsługę `mode=ADSB` przez bezpieczne mapowanie do ramki `APRS Object` (źródło: lokalny `CALLSIGN-SSID`), z ikoną samolotu i metadanymi lotu (`ICAO/flight/alt/speed/course/vspeed`) w komentarzu.
- `Deduplikacja wejściowa`: dla OpenWebRX MQTT dodano lokalne dedupe (okno 3 s) oraz licznik `duplicates_dropped` (`APRS`: `source+destination+path+raw+freq`, `SONDE/ADSB`: fingerprint telemetrii pozycyjnej/czasu).
- `Routing`: źródło `OpenWebRX MQTT` jest dostępne jako `source` w regułach DIGI, ale nie jest dostępne jako target TX (`tx_rf`); nie dodano auto-iGate, auto-DIGI ani TX przez MQTT.
- `Diagnostyka`: rozszerzono statusy/health runtime interfejsu o `connected`, `subscribed topic`, `broker host/port`, `last frame time`, `frames received`, `duplicates dropped`, `invalid JSON dropped`, `last error`.
- `Monitor ruchu / kolorowanie`: ujednolicono reguły kolorowania ramek tak, aby wszystkie ramki `TX` miały klasę koloru; `query (?)` i `telemetry` są traktowane jak kategoria wiadomości, a `object/item` jak kategoria pozycji/beacon.
- `Monitor ruchu / proxy`: ramki wysyłane przez udostępniony port TNC (`TX-PROXY`) mają własny kolor także wtedy, gdy źródłowy callsign jest lokalny.
- `Monitor ruchu / RX własne`: własne ramki odebrane (`RX`) zachowują ten sam podział kategorii co `TX`, z jaśniejszym wariantem kolorów.
- `Testy`: dodano testy regresyjne kolorowania dla `query`, `object` oraz `TX-PROXY`.

## 1.8.3.dev - 09.05.2026

### Najważniejsze zmiany
- `Beacon / Proportional Path`: dodano tryb `Proportional Path` w `My Settings -> Position Beacon`, aby promować prawidłową pracę RF (częste beacony lokalne, rzadsze szerokie ścieżki).
- `Beacon scheduler`: dla własnego beaconu pozycji dodano deterministyczny harmonogram efektywnej ścieżki (DIRECT / 1-hop / pełna), bez wysyłania kilku beaconów naraz w jednym ticku.
- `Health check konfiguracji`: dodano dynamiczną ocenę pary `Beacon co` + `Ścieżka beaconu` (`Zalecane`, `Do rozważenia`, `Niezalecane`) jako ostrzeżenie edukacyjne, bez twardej blokady zapisu.
- `UX bezpieczeństwa`: przy bardzo agresywnych ustawieniach dodano potwierdzenie przy zapisie konfiguracji; dla `Proportional Path` dodano tooltip z efektywnym harmonogramem zależnym od wybranej ścieżki.
- `Kompatybilność`: zachowano zgodność wsteczną istniejących konfiguracji interwału liczbowego (`fixed`), a nowy tryb działa jako rozszerzenie bez zmiany logiki DIGI/iGate/messages.

## 1.8.2.dev - 08.05.2026

### Najważniejsze zmiany
- `iGate RX-only / hot path`: przyspieszono tor `RF -> APRS-IS` przez wcześniejsze enqueue do runtime DIGI/APRS-IS (przed cięższymi efektami ubocznymi: DB/statystyki/band-condition/messages), aby ograniczyć opóźnienie względem innych iGate.
- `APRS-IS TX`: dodano krótki timeout `drain()` po stronie uplinku APRS-IS, żeby problemy sieciowe nie blokowały długo workera runtime.
- `Diagnostyka opóźnień`: dodano lekkie metryki czasu w logach debug (`rx_to_igate_enqueue_ms`, `igate_queue_wait_ms`, `rx_to_aprsis_write_ms`, `rx_to_db_commit_ms`) dla ramek RX.
- `Bezpieczeństwo routingu`: zachowano dotychczasową semantykę filtrów i guardów (`TCPIP/TCPXX`, `NOGATE/RFONLY`, third-party strict), bez zmian logiki DIGI RF TX i bez zmian formatu bazy.
- `Testy`: dodano test kolejności hot path (`enqueue` przed ciężkimi side-effectami) oraz test timeoutu `APRS-IS drain`; testy regresyjne modułów `traffic/aprsis/digi_flow_runtime` przechodzą.

## 1.8.1.dev - 08.05.2026

### Najważniejsze zmiany
- `APRS WX / parser`: dodano obsługę pola promieniowania `Xxxx` (nSv/h) zgodnie z `APRS-SPEC/weather-new.txt`; wartość nie trafia już do komentarza i jest prezentowana jako metryka `Promieniowanie` w szczegółach stacji.

## 1.8.0

### Stable release
- Wydanie stabilne z linii `dev`.

### Included development snapshots
- zmiany  od 1.7.37.dev do 1.7.47

## 1.7.47.dev - 07.05.2026

### Najważniejsze zmiany
- poprawki w statystykach, naprawa blednych wyliczeń TOP20 sprzet

## 1.7.47.dev - 06.05.2026

### Najważniejsze zmiany
- `Statystyki / zakresy`: utrzymano zakresy `1 godzina`, `1 dzień`, `7 dni`, `30 dni` (usunięto `rok` z selektora UI), z nawigacją okna `Wstecz/Dalej`.
- `Statystyki / agregacja`: dla `1 dzień` używany jest bucket `1h`, a dla dłuższych zakresów bucket `1d`; poprawiono wyliczanie granic bucketów dziennych (UTC), aby bieżący dzień był widoczny w widokach `7 dni` i `30 dni`.
- `Statystyki / TOP20 devices`: dodano numerację pozycji jako pierwszą kolumnę listy.
- `Statystyki / TOP20 devices`: poprawiono semantykę zliczania na `unikalne CALLSIGN-SSID per urządzenie` w wybranym oknie czasu (bez przypisywania stacji wyłącznie do jednego „dominującego” urządzenia), co eliminuje zaniżanie liczników dla urządzeń takich jak `TH-D75`.
- `Statystyki / TOP20 devices`: scalono duplikaty tego samego modelu wykryte przez różne identyfikatory (`TOCALL`/`Mic-E`) do jednej pozycji rankingu oraz ujednolicono `TOCALL APRS` jako `GENERIC APRS`, aby uniknąć równoległych pozycji `Unknown`/`Nieznany`.
- `Statystyki / TOP20 devices`: naprawiono podwójne zliczanie tej samej stacji w obrębie jednego modelu (np. kilka identyfikatorów `TH-D75` dla jednego `CALLSIGN-SSID`), więc licznik modelu odpowiada unikalnym stacjom.
- `Statystyki / TOP20 devices`: API zwraca teraz dodatkowe sumary (`unique_station_keys_total`, `unique_station_device_pairs_total`) do rozróżnienia „ile unikalnych stacji słyszano” vs „ile unikalnych wystąpień urządzeń (station-device) zliczono”.
- `Statystyki / TOP20 devices`: lista jest twardo ograniczona do 20 pozycji (nadmiar agregowany do `Inne`); tooltip pozycji zawiera `TOCALL`, `Identifier`, listę stacji dla wskazanego `TOCALL` oraz pełną listę stacji modelu, z której liczony jest ranking.
- `Statystyki / TOP20 users`: dodano nowy blok `TOP20 users` pod `TOP20 devices` (lista bez wykresu kołowego), z rankingiem `CALLSIGN-SSID` liczonym po liczbie ramek RX (`ramki (procent)`), numeracją pozycji i kolorowymi markerami.
- `Statystyki / API`: dodano endpoint `GET /api/statistics/users` z obsługą `range` i `shift`, spójny z istniejącym mechanizmem odświeżania danych statystyk.
- `I18N`: dodano/uzupełniono klucze tłumaczeń statystyk (`Back`, `Forward`, `aggregation`, `TOP20 users`) w `en/pl/tlh`.
- `Testy`: rozszerzono testy regresyjne `statistics` o API `users`, nawigację `shift` oraz poprawność agregacji i mapowania danych.

## 1.7.44.dev - 06.05.2026

### Najważniejsze zmiany
- `TNC (SERIAL/SERIALL)`: wewnętrznie zastąpiono direct-serial lokalnym brokerem `KISS SERIAL <-> KISS TCP (127.0.0.1)`, bez zmian w konfiguracji użytkownika.
- `Runtime/lifecycle`: dla każdego aktywnego TNC serial działa osobny broker z kontrolowanym start/stop/reconnect i pełnym zamykaniem uchwytów przy disable/shutdown.

## 1.7.40.dev - 05.05.2026

### Najważniejsze zmiany
- `Statystyki / layout`: przebudowano układ strony `Statistics` do kolumn `2/3 + 1/3` (główne wykresy czasowe po lewej, panel podsumowań po prawej) z zachowaniem responsywności i istniejącego stylu kart.
- `Statystyki / TOP20 devices`: dodano kartę donut `TOP20 devices` opartą o istniejący `Chart.js`, wraz z listą pozycji (`count`, `%`) i markerami kolorów zgodnymi z segmentami wykresu.
- `Statystyki / metryka`: TOP20 liczy udział domyślnie po unikalnych `CALLSIGN-SSID` (nie po liczbie ramek), z obsługą kategorii `Unknown`, `Mixed / Unknown` i `Other`.
- `Statystyki / TOCALL`: identyfikacja urządzeń używa istniejącego mechanizmu `aprs-deviceid`; nieznane `destination/TOCALL` są mapowane do `Unknown` zamiast surowych, mylących etykiet.
- `Statystyki / zakres czasu`: usunięto lokalny przełącznik `Window` z karty TOP20; wykres i lista korzystają z tego samego głównego `Range` oraz nawigacji `Back/Forward` co pozostałe wykresy statystyk.
- `Statystyki / bufor danych`: dodano bufor godzinowy `traffic_device_station_device_hourly` aktualizowany przy RX `TNC2`, aby TOP20 dla dłuższych zakresów nie zależał wyłącznie od retencji `traffic_frames`.
- `Statystyki / stabilność danych`: API TOP20 porównuje wariant z bufora i wariant z bieżących `traffic_frames` dla tego samego okna i wybiera bogatszy zbiór podczas dogrzewania bufora po wdrożeniu/restarcie.
- `Statystyki / tooltipy`: dodano `TOCALL` w tooltipie donuta oraz w hover tooltipie pozycji listy.
- `Statystyki / kolory`: poprawiono paletę donuta do ciągłego gradientu ciepłe->zimne bez resetu po 16. elemencie; segment `Other` ma stały szary kolor.
- `Testy`: zaktualizowano testy API/statystyk urządzeń do nowego modelu zakresów i bufora godzinowego oraz dodano asercje dla pola `tocall`.

## 1.7.39.dev - 05.05.2026

### Najważniejsze zmiany
- `Statystyki / routing`: dodano osobną stronę `Statystyki` w menu bocznym (`/statistics`) wraz z endpointem `GET /api/statistics/traffic` zwracającym gotowe buckety czasowe do wykresów.
- `Statystyki / wykresy`: dodano trzy karty wykresów (`Typy ramek APRS`, `Słyszane bezpośrednio vs wszystko`, `Akcje APRSBox`) oparte o istniejący `Chart.js` i bieżącą paletę kolorów `Traffic Log`.
- `Statystyki / semantyka`: usunięto serię `duplicate ignored`; seria `filtered_dropped` została opisana jako `Filtered / dropped to APRS-IS`, a kolor `gated to APRS-IS` przepięto na `--traffic-color-proxy-tx`.
- `Statystyki / zakresy`: uproszczono zakresy do `1 dzień`, `7 dni`, `30 dni`; dodano nawigację okna `Wstecz/Dalej` przesuwającą wykresy o pełny wybrany zakres.
- `Statystyki / agregacja`: ustawiono bucket `1h` dla `1 dzień` oraz `1d` dla zakresów dłuższych; naprawiono wyliczanie granic bucketa dziennego (UTC epoch flooring), aby bieżący dzień nie znikał z wykresów `7 dni`.
- `Statystyki / TOP users`: dodano tabelę `TOP20 users` pod `TOP20 devices` (bez wykresu kołowego), z rankingiem `CALLSIGN-SSID` wg liczby ramek i udziałem procentowym w całym zakresie.
- `I18N`: dodano/uzupełniono klucze tłumaczeń dla statystyk (`1 day`, `7 days`, `30 days`, `Back`, `Forward`, `aggregation`, `TOP20 users`) w `en/pl/tlh`.
- `Testy`: rozszerzono testy regresyjne API statystyk o bucketowanie `1h/1d`, nawigację `shift` i poprawność mapowania danych w zakresie dziennym.

## 1.7.38 - 05.05.2026

### Stable release
- Wydanie stabilne z linii `dev`.

### Included development snapshots
- zmiany  od 1.7.29.dev do 1.7.37.dev

## 1.7.37.dev - 05.05.2026

### Najważniejsze zmiany
- `TNC RX / KISS parser`: naprawiono parsowanie ramek rozdzielanych `FEND`, aby poprawnie obsługiwać `back-to-back FEND` i nie gubić poprawnych ramek danych.
- `Arduino TNC compatibility`: pseudo-ramki `C0 0D 0A C0` (CR/LF po ramce) są ignorowane jako `unsupported/non-data`, więc nie spamują już głównego `Traffic Log` wpisami `KISS command 0xD len=1`.
- `Diagnostyka`: dodano liczniki ignorowanych ramek KISS (`ignored_kiss_non_data`, `ignored_kiss_garbage`) oraz rate-limited debug hex dump do potwierdzania sekwencji śmieciowych bez zalewania logów. (tnx SP5QWJ)

## 1.7.36.dev - 04.05.2026

### Najważniejsze zmiany
- `Dashboard / Activity Charts`: dodano trwałe zapamiętywanie `Range` i zoomu wykresów w `localStorage` (zoom per zakres: `1h..365d`), z odtwarzaniem po odświeżeniu.
- `Dashboard / Chart visibility`: w trybie jasnym domyślna linia wykresu (`All frames` / `RX`) ma kolor czarny dla lepszej czytelności; kolory serii pozostają spójne z paletą `Traffic Log`.
- `Dashboard / Theme switch`: po zmianie motywu/palety kolory wykresów odświeżają się bez przeładowania strony.
- `Map / Topbar`: usunięto widoczną etykietę `Mask opacity` i skompaktowano topbar (mniejsze odstępy, padding i kontrolki), zachowując `aria-label` dla dostępności.

## 1.7.35.dev - 04.05.2026

### Najważniejsze zmiany
- `Radio activity aggregation`: dodano trwałą warstwę bucketów `5m` (`radio_activity_5m`) oraz tabelę stanu workera (`radio_activity_aggregator_state`) do historycznej analityki bez zmiany semantyki `traffic_frames`.
- `Radio activity worker`: dodano okresowy worker działający poza ścieżką RX/TX, który agreguje tylko zamknięte buckety UTC z `safety delay`, wspiera catch-up po restarcie i zapisuje `last_error` bez wywracania runtime.
- `Dashboard API`: dodano endpoint `GET /api/dashboard/radio-activity` oparty o `radio_activity_5m` z zakresami `1h/3h/6h/12h/24h/7d/30d/365d`.
- `Long-range charts`: dla zakresów powyżej `7d` dodano adaptacyjny downsampling (agregacja odczytu z limitem punktów), aby nie przeciążać wykresów i przeglądarki.
- `Dashboard UI`: wykresy aktywności zostały przepięte na nowy endpoint, dodano selector zakresu (domyślnie `24h`) oraz zoom myszą (`drag` do przybliżenia, `double click` do resetu).
- `Chart palette`: kolory datasetów wykresów są teraz oparte o tę samą paletę co `Traffic Log` (wspólne zmienne CSS), co ujednolica znaczenie kolorów między widokami.
- `Testy`: dodano testy agregatora i API (tworzenie tabel, bucketing UTC, upsert, pomijanie otwartego bucketu, zakresy i downsampling) oraz utrzymano zgodność istniejących testów dashboard/traffic.

## 1.7.32.dev - 04.05.2026

### Najważniejsze zmiany
- `Settings -> Global Settings`: dodano dwie niezależne opcje przezroczystości kół zasięgu: `Coverage fill opacity` i `Coverage outline opacity`.
- `Coverage opacity`: zakres `Coverage fill opacity` ograniczono do `0-20%` z gradacją co `1%`; `Coverage outline opacity` pozostawiono w dotychczasowym zakresie.
- `Map rendering`: przezroczystość wypełnienia i obwiedni PHG jest stosowana dynamicznie podczas renderu i zapisywana lokalnie (`localStorage`) per przeglądarka.

## 1.7.30.dev - 01.05.2026

### Najważniejsze zmiany
- `Settings -> Configuration backup`: uzupełniono brakujące klucze i18n, dzięki czemu nagłówek sekcji, etykiety akcji i komunikaty modala importu przechodzą przez tłumaczenia tak jak pozostałe elementy `Settings`.
- `Configuration backup import`: dodano tłumaczenia komunikatów walidacji/wyjątków backupu (`empty/size/json/format/version/table payload/FK`), aby błędy z endpointu importu były prezentowane spójnie w wybranym języku GUI.

## 1.7.29 - 01.05.2026

### Stable release
- Wydanie stabilne z linii `dev`.

### Included development snapshots
- 1.7.15.dev
- 1.7.16.dev
- 1.7.20.dev
- 1.7.21.dev
- 1.7.24.dev
- 1.7.26.dev
- 1.7.27.dev

### Najważniejsze zmiany
- `Settings -> Configuration backup`: dodano eksport/import snapshotu konfiguracji GUI (`JSON`) wraz z walidacją formatu/wersji, limitem rozmiaru i atomowym restore w transakcji.
- `Configuration backup restore`: import odtwarza wyłącznie dane konfiguracyjne, weryfikuje relacje (`foreign_key_check`) i obsługuje przenoszenie konfiguracji między instancjami.
- `Traffic Monitor SSE`: przebudowano strumień na wspólnego producera/broadcastera (mniejsze obciążenie CPU przy wielu klientach), z heartbeatem, limitem klientów i parametrami `ENV`.
- `TNC/Outbound (SERIALL/KISS)`: ustabilizowano ścieżkę TX/RX dla trybów multi-interface; usunięto ryzykowny bypass TX i doprecyzowano diagnostykę/logowanie runtime.
- `Beacon/WX schedulers`: dodano odzyskiwanie zaległych jobów `processing` po restarcie `core`, aby nie blokować kolejnych wysyłek.
- `TX scope`: dodano tryb `Transmit on all active interfaces` dla beaconów stacji i `WX` (GUI + runtime + walidacja + testy).
- `UI/Theming`: dodano paletę `Red Tactic`; `Map mask opacity` i style wiadomości `TX` korzystają z tokenów motywu zamiast sztywnych kolorów.
- `WX`: ujednolicono `WX TX Log` i zmieniono interwał odświeżania/wysyłki na listę minut zależną od `path` (z walidacją backendową).
- `Testy`: rozszerzono testy regresyjne dla backupu konfiguracji, SSE, TNC/outbound, schedulerów beacon/WX i nowych akcji w `Settings`.

## 1.7.27.dev - 01.05.2026

### Najważniejsze zmiany
- `Settings -> Configuration backup`: dodano nową sekcję do eksportu i importu snapshotu konfiguracji GUI.
- `Export konfiguracji`: dodano endpoint `GET /settings/config/export`, który generuje plik JSON z konfiguracją (`station`, `TNC`, `APRS-IS`, `WX`, `DIGI flows`, `objects/items/bulletins`, źródła map i wybrane ustawienia globalne).
- `Import konfiguracji`: dodano endpoint `POST /settings/config/import` z walidacją formatu/wersji backupu, limitem rozmiaru pliku (`5 MB`) i atomowym restore w transakcji SQLite.
- `Import konfiguracji`: naprawiono restore między instancjami z danymi runtime (zachowana spójność FK podczas podmiany tabel konfiguracyjnych).
- `Plik backupu`: nazwa eksportowanego pliku zawiera teraz `CALLSIGN-SSID` z `My Settings` (gdy SSID jest ustawione).
- `UX importu`: komunikaty błędów importu są prezentowane dłużej w modalu `Settings`, aby łatwiej odczytać szczegóły.
- `Integralność danych`: import odtwarza tylko tabele konfiguracyjne i whitelistę kluczy `app_settings`, a następnie wykonuje kontrolę relacji (`foreign_key_check`) przed zatwierdzeniem.
- `Testy`: dodano testy regresyjne backupu (`tests/test_config_backup.py`) oraz testy obecności nowych akcji w `Settings` (`tests/test_settings_maintenance.py`).

## 1.7.26.dev - 01.05.2026

### Najważniejsze zmiany
- `Traffic Monitor SSE`: zastąpiono pętlę per-klient jednym wspólnym producerem/broadcasterem snapshotów na proces.
- `SSE wydajność`: `get_traffic_snapshot()` wykonywane jest maksymalnie raz na tick (domyślnie `1s`) niezależnie od liczby klientów.
- `SSE payload`: zachowano kompatybilny format `data: <json>`; pełny event nie jest wysyłany, gdy payload się nie zmienił.
- `SSE heartbeat`: dodano lekki keepalive `: ping` (domyślnie co `25s`) dla stabilności połączeń za proxy.
- `SSE stabilność`: dodano limit klientów (`APRSBOX_TRAFFIC_STREAM_MAX_CLIENTS`, domyślnie `20`) z czytelnym logiem przy przekroczeniu.
- `SSE/NGINX`: endpoint zwraca nagłówki `text/event-stream`, `Cache-Control: no-cache`, `X-Accel-Buffering: no` oraz notatkę konfiguracyjną dot. `proxy_buffering/proxy_cache/proxy_read_timeout`.
- `Konfiguracja`: dodano parametry `APRSBOX_TRAFFIC_STREAM_TICK_SECONDS`, `APRSBOX_TRAFFIC_STREAM_HEARTBEAT_SECONDS`, `APRSBOX_TRAFFIC_STREAM_MAX_CLIENTS`.
- `Testy`: dodano testy jednostkowe broadcastera (fanout wielu klientów, brak emisji przy niezmienionym payloadzie, heartbeat, limit klientów, unsubscribe/cleanup).

## 1.7.24.dev - 01.05.2026

### Najważniejsze zmiany
- `TNC (SERIALL/KISS)`: usunięto ryzykowny bypass TX w trybie multi-interface; wysyłka serial przechodzi przez aktywny runtime monitora, co zapobiega kolizjom z pętlą RX.
- `Serial TX`: direct fallback przy aktywnym monitorze jest blokowany kontrolowanym błędem i czytelnym logiem (zamiast równoległego otwierania portu).
- `Serial port`: otwarcie używane przez direct TX nie czyści już bufora wejściowego (`flush_buffers=False`), aby TX nie kasował ramek RX.
- `Diagnostyka`: dodano logi start/stop readera RX, start/koniec TX z długością ramki oraz log błędu przetwarzania RX z wymuszonym reconnectem.
- `Testy`: rozszerzono testy regresyjne o KISS escape w TX, serializację równoległych TX, brak flush input buffer oraz scenariusz TX error -> reconnect -> dalszy RX.

## 1.7.21.dev - 30.04.2026

### Najważniejsze zmiany
- `WX TX Log`: ujednolicono widok z logiem TX stacji (status, błędy i podgląd ramki).
- `WX`: interwał odświeżania/wysyłki zmieniono na listę minut zależną od `path` (z walidacją po stronie backendu).

## 1.7.20.dev - 30.04.2026

### Najważniejsze zmiany
- Naprawiono problem, w którym po restarcie `core` beacony mogły przestać się planować z powodu zaległego joba `processing`.
- Dodano bezpieczne odblokowanie takiego joba przy starcie oraz log ostrzegawczy, że beacon nie został nadany.
- Zastosowano analogiczne zabezpieczenie dla `WX` (odzyskanie zaległego `processing` po restarcie i ostrzeżenie, że ramka nie została nadana).
- Uzupełniono diagnostykę `WX scheduler`, aby w logu było widać, który zaległy job blokuje kolejne enqueue.

## 1.7.16.dev - 28.04.2026

### Najważniejsze zmiany
- `My Settings` i `WX`: lista interfejsów nadajnika pokazuje tylko aktywne TNC i zawiera nową opcję `Transmit on all active interfaces`.
- Dodano tryb TX `single/all_active` dla konfiguracji stacji i WX (z migracją bazy: `station_settings.beacon_tx_scope`, `wx_config.beacon_tx_scope`).
- Outbound dla `beacon/status/object/message/WX` obsługuje `all_active` przez kolejkowanie osobnego joba na każdy aktywny interfejs.
- Schedulery `object` i `bulletin` uwzględniają nowy tryb targetu TX; dodano testy regresyjne dla trybu `all_active`.

## 1.7.15.dev - 27.04.2026

### Najważniejsze zmiany
- `Settings -> Global Settings`: dodano globalną paletę kolorów `Red Tactic` (obok istniejących motywów dzień/noc).
- `Messages`: styl bąbli wiadomości wychodzących (`TX`) został przepięty na tokeny motywu (bez sztywnego, lokalnie osadzonego zielonego RGBA).
- `Map` i `Station detail map`: sterowanie `Mask opacity` działa teraz przez nakładkę tintowaną kolorem aktywnego tematu/palety, zamiast globalnego przygaszania warstw kafli.

## 1.7.12 - 23.04.2026

### Stable release
- Wydanie stabilne z linii `dev`.

### Included development snapshots
- 1.7.1.dev
- 1.7.2.dev
- 1.7.4.dev
- 1.7.5.dev
- 1.7.7.dev
- 1.7.8.dev
- 1.7.11.dev

### Najważniejsze zmiany
- `WX / Domoticz`: poprawiono kompatybilność API, obsługę `base_url` (`z/bez /json.htm`), komunikaty błędów testu połączenia oraz stabilność testu/discovery/odczytu.
- `WX UI`: dopracowano przywracanie pozycji przewijania (`Edit`, `Save`, reload), uproszczono tabelę mapowania i ujednolicono szerokości kolumn `Required/Optional`.
- `Messages`: uszczelniono obsługę zapytań numerowanych i deduplikację `ACK`, utrzymując poprawne mapowanie numerów (`{1 -> ack1`).
- `TNC`: dodano `TX Min Gap` per interfejs oraz watchdog RX timeout dla `SERIALL` (z walidacją i wsparciem runtime).
- `My Settings`: dodano ręczny `Send status` wraz z endpointem i testami.
- `Map sources`: uproszczono widok listy źródeł i dopracowano kompaktowy układ tabel.
- Rozszerzono testy regresyjne dla obszarów `WX`, `Messages`, `TNC` i UI.

## 1.7.11.dev - 23.04.2026

### Najważniejsze zmiany
- `WX / Domoticz`: poprawiono kompatybilność API (`type=devices` dla testu połączenia, discovery i odczytu `rid`) oraz obsługę `base_url` z/bez końcówki `/json.htm`.
- `WX`: test połączenia zwraca teraz bardziej precyzyjny komunikat błędu z odpowiedzi źródła (zamiast wyłącznie ogólnego `Connection test failed.`).
- `WX`: dopracowano przywracanie pozycji przewijania dla `Edit source`, `Save source` i zwykłego reloadu strony (bez skoku na początek).
- `WX data mapping`: uproszczono widok tabeli (ukryto kolumny `Selector` i `Unit override` przy zachowaniu ich wartości w zapisie).
- `WX data mapping`: `Required parameters` i `Optional parameters` mają teraz identyczne szerokości kolumn dla spójnego, kompaktowego układu.
- Rozszerzono testy regresyjne `WX` o scenariusze integracji Domoticz (test połączenia, `base_url` z `/json.htm`, odczyt wartości).

## 1.7.8.dev - 20.04.2026

### Najważniejsze zmiany
- `Messages`: automatyczne `ACK` zachowuje teraz dokładny numer z odebranej ramki (`{1 -> ack1`, bez wymuszania `ack01`).
- Znormalizowany numer (`NN`) pozostaje używany wewnętrznie do deduplikacji i dopasowania historii wiadomości.
- Rozszerzono testy regresyjne dla przypadków jednocyfrowego numeru w `message/query` i generowania `ACK`.

## 1.7.7.dev - 20.04.2026

### Najważniejsze zmiany
- `TNC`: dodano per‑interfejs parametr `TX Min Gap (s)` (`0.2-1.2`, domyślnie `0.35`) w formularzu add/edit.
- Outbound respektuje `TX Min Gap` konkretnego TNC, co ogranicza kolizje ramek przy burstach (np. `ACK` vs `DIGI`).
- `Settings -> TNC`: usunięto pole `Notes`; dodano migrację i walidację `modems.tx_min_gap_seconds` oraz testy regresyjne.

## 1.7.5.dev - 19.04.2026

### Najważniejsze zmiany
- `Messages`: uszczelniono obsługę numerowanych zapytań APRS (w tym `?VER`) przy równoległym ruchu digi.
- Ograniczono lawinę `ack-duplicate` dla tej samej pary `sender + query_number` w krótkim oknie czasowym, aby nie przeciążać wspólnego kanału TX.
- Odpowiedź query (`query-version`) nie jest dublowana; pozostaje pojedyncza nawet przy wielu kopiach tej samej ramki po digi.
- Dodano test regresyjny dla burstu duplikatów query słyszanych przez różne zużyte hop-y (`*`) w path.

## 1.7.4.dev - 19.04.2026

### Najważniejsze zmiany
- `My Settings`: dodano ręczny przycisk `Send status` obok `Send beacon`.
- Dodano endpoint `POST /station/send-status` z analogicznym przepływem zapisu formularza i kolejkowania outbound (`status`).
- Uzupełniono tłumaczenia etykiety `Send status` (`en/pl/tlh`) oraz test szablonu `station`.
- `Settings -> Map sources`: usunięto kolumnę `Enabled` z listy źródeł.
- `Map sources`: dopracowano kompaktowy layout tabeli (szerokości kolumn, ikony akcji, spacing), żeby ograniczyć poziomy scroll.

## 1.7.2.dev - 19.04.2026

### Najważniejsze zmiany
- `TNC (SERIALL)`: dodano per‑interfejs ustawienie timeoutu watchdog RX (`0-600s`, krok `30s`).
- Wartość `0` wyłącza wymuszony reconnect po ciszy RX.
- Timeout jest stosowany przez runtime per TNC i respektowany po zmianie konfiguracji.

## 1.7.1.dev - 18.04.2026

### Najważniejsze zmiany
- `Messages`: opóźniony `ACK` (`ackNN`) może domknąć outbound oznaczony wcześniej jako `failed`.
- Po takim `ACK` status przechodzi na `acked`, ustawiany jest `acked_at`, a pola błędu są czyszczone.
- Dodano test regresyjny dla scenariusza późnego `ACK`.

## 1.7.0 - 18.04.2026

### Stable release
- Wydanie stabilne z linii `dev`.

### Included development snapshots
- 1.6.1.dev
- 1.6.2.dev
- 1.6.5.dev
- 1.6.6.dev

### Najważniejsze zmiany
- Dodano lokalny proxy/cache kafelków map (endpoint backendowy, przełącznik per źródło, statystyki i `Clear cache`).
- Rozszerzono parser APRS o pozycje `compressed` z `symbol overlay` oraz render overlayu w mapie i tabeli `Stations`.
- Wdrożono `Distance filter` w `DIGI Flow` (GUI + backend + runtime) wraz z walidacją i testami.

## 1.6.6.dev - 18.04.2026

### Najważniejsze zmiany
- Dodano `Distance filter` do `DIGI Flow` jako krok pipeline (1-3 strefy, logika OR).
- Wzmocniono walidację: poprawne zakresy `latitude/longitude`, `radius_km > 0`, pełne dane stref; filtr może wystąpić w flow tylko raz.
- Pakiety bez pozycji są traktowane jako `skipped/pass`.
- Dodano logi runtime i testy regresyjne; naprawiono `Add zone` w edytorze flow.

## 1.6.5.dev - 18.04.2026

### Najważniejsze zmiany
- Dodano pełną obsługę `symbol overlay` (`None`, `0-9`, `A-Z`) dla `Objects/Items` i `My Settings` (GUI, walidacja, zapis/odczyt, edycja, generowanie ramek).
- Overlay działa tylko dla tablicy `Alternate (\)`; dla `Primary (/)` jest automatycznie czyszczony.

## 1.6.2.dev - 17.04.2026

### Najważniejsze zmiany
- Parser APRS: obsługa `compressed` z overlayem (`0-9`, `A-Z`) oraz legacy `a-j -> 0-9`.
- Dodano defensyjną walidację `c/s/T` i doprecyzowano detekcję przypadków niejednoznacznych.
- Dodano render overlayu ikon APRS (mapa, szczegóły stacji, tabela `Stations`).
- Naprawiono odrzucanie legalnych ramek `compressed` z overlayem; dodano testy regresyjne.

## 1.6.1.dev - 17.04.2026

### Najważniejsze zmiany
- Dodano lokalny proxy/cache kafelków map z endpointem `GET /api/map/tiles/{source_id}/{z}/{x}/{y}`.
- `Settings -> Map sources`: przełącznik cache/proxy, statystyki per źródło i akcja `Clear cache`.
- Rozszerzono `map_sources` o pola cache oraz dodano migrację.
- Uporządkowano obsługę `root_path` dla widoków mapowych i pickerów.
- Wzmocniono bezpieczeństwo (upstream tylko z konfiguracji źródła) i wydajność statystyk (bez skanowania całego cache przy każdym renderze).
- Dodano testy regresyjne proxy/cache.

## 1.6.0 - 17.04.2026

### Stable release
- Wydanie stabilne z linii `dev`.

### Included development snapshots
- 1.5.1.dev
- 1.5.3.dev
- 1.5.4.dev
- 1.5.7.dev
- 1.5.8.dev

### Najważniejsze zmiany
- `Messages`: dopracowano obsługę `ACK/REJ` i ścieżek (`conversation path` / fallback `beacon_path`).
- Wzmocniono niezawodność runtime TNC (autorecovery, lepsza obsługa wyjątków, reconnect po błędach TX).
- `Stations`: dodano filtry, licznik stacji pogodowych i sortowanie.
- Dodano usprawnienia UX (m.in. przywracanie pozycji przewijania w `WX`) i rozszerzono testy regresyjne.

## 1.5.8.dev - 17.04.2026

### Najważniejsze zmiany
- Automatyczne `ACK` używa teraz ścieżki kontekstowo: ścieżka rozmowy, a gdy jej brak, fallback do `beacon_path`.
- `enqueue_ack_job` przyjmuje jawnie ścieżkę `ACK`.
- Naprawiono nadpisywanie ręcznie ustawionej ścieżki rozmowy przez ruch przychodzący i odpowiedzi automatyczne.
- Rozszerzono testy regresyjne dla wyboru ścieżki `ACK`.

## 1.5.7.dev - 17.04.2026

### Najważniejsze zmiany
- `Stations`: dodano kafelki filtrów (`All`, `Fixed`, `Mobile`, `Objects`, `Weather`) i licznik `Weather stations`.
- Dodano sortowanie tabeli (`Callsign`, `Last activity`, `Distance`) i domyślne sortowanie po najnowszej aktywności.
- Uporządkowano układ i responsywność panelu filtrów oraz zachowanie filtrów po odświeżeniu danych.
- Poprawiono klasyfikację stacji pogodowych w parserze APRS; dodano testy regresyjne UI/parsera.

## 1.5.4.dev - 16.04.2026

### Najważniejsze zmiany
- `WX`: automatyczne przywracanie pozycji przewijania po operacjach `POST`.
- `Messages`: doprecyzowano logowanie wadliwych ramek APRS (powód, `source`, fragment ramki).
- Wzmocniono odporność na błędy SQLite i defensywne logowanie, aby uniknąć `500` przy renderowaniu widoków.
- Naprawiono scenariusze z błędnym `source` powodujące wyjątki w runtime lub `Internal Server Error`.

## 1.5.3.dev - 16.04.2026

### Najważniejsze zmiany
- Dodano autorecovery runtime TNC po nieoczekiwanym zakończeniu tasku.
- Wzmocniono obsługę wyjątków i retry po `reconnect_delay`.
- Uporządkowano `stop/cleanup`, także po wcześniejszym wyjątku.
- Naprawiono przypadek błędu TX bez reconnectu; runtime zamyka teraz writer/FD, czyści bufory KISS i wymusza zdrowe odtworzenie połączenia.

## 1.5.1.dev - 16.04.2026

### Najważniejsze zmiany
- `Messages`: przychodzące APRS bez numeru (`{NN}`) są zapisywane i widoczne w rozmowach.
- Dla nienumerowanych wiadomości nie jest wysyłany `ACK` (zgodnie z protokołem).
- Dodano test regresyjny dla tego scenariusza.

## 1.5.0 - 16.04.2026

### Stable release
- Wydanie stabilne podsumowujące zmiany z gałęzi `dev`.

### Included development snapshots
- 1.4.70.DEV
- 1.4.71.DEV
- 1.4.72.DEV
- 1.4.73.DEV

### Najważniejsze zmiany
- Rozszerzono konfigurację map (`map_sources` w `Settings`, warstwa bazowa z DB).
- Dodano `Valid until (UTC)` dla obiektów i biuletynów z automatycznym wyłączaniem po wygaśnięciu.
- Wzmocniono niezawodność TNC serial (watchdog ciszy RX, `SERIAL/SERIALL`, fallback TX).
- Uporządkowano logowanie i czytelność GUI (`Logs`, dashboard `Gotowość stacji`, tytuły kart przeglądarki).

## 1.4.73.DEV - 16.04.2026

### Najważniejsze zmiany
- Dodano watchdog RX (150s ciszy) dla interfejsów serial TNC z wymuszonym reconnectem.
- Krytyczne zdarzenia TNC trafiają do głównego logu `system`.
- Rozszerzono kompatybilność typów modemu o `SERIAL` i `SERIALL` (runtime + GUI) oraz znormalizowano stare rekordy migracją.
- Usprawniono fallback TX i logowanie błędów wysyłki.
- Ujednolicono tytuły kart (`APRSBox: ZNAK-SSID`) i skompaktowano wybrane elementy dashboardu.

## 1.4.72.DEV - 15.04.2026

### Najważniejsze zmiany
- Dodano `Valid until (UTC)` dla `Objects` i `Bulletins/Announcements` (GUI + walidacja backendu + migracja `valid_until_utc`).
- Scheduler i runtime outbound respektują datę ważności i automatycznie wyłączają/pomijają rekordy po wygaśnięciu.
- Dodano sekcje `TX Log` dla obiektów i biuletynów.
- Główny widok `Logs` filtruje techniczne kategorie ruchu radiowego, pozostawiając log operacyjno-administracyjny.
- Uzupełniono tłumaczenia i testy regresyjne (log filtering).

## 1.4.71.DEV - 14.04.2026

### Najważniejsze zmiany
- `Settings`: dodano panel `Map sources` z modelem DB i operacjami CRUD + ustawianie domyślnego źródła i kolejności.
- Bazowa warstwa mapy jest pobierana z konfiguracji DB i używana spójnie w `Map`, `Station detail` i pickerach lokalizacji.
- Rozszerzono payload mapy o parametry zoom/subdomains.
- Uproszczono UI panelu `Map sources` i mechanikę kolejności źródeł.
- Zabezpieczono migrację do stanu z dokładnie jednym aktywnym źródłem domyślnym.

## 1.4.70.DEV - 14.04.2026

### Najważniejsze zmiany
- `Map`: dodano widget `Latest packet` z przełącznikiem `Show/Hide` i zapisem stanu w `localStorage`.
- Widget korzysta z istniejącego odświeżania mapy (bez dodatkowych requestów).
- Rozszerzono payload `/api/map/stations` o pola `QSY`.
- Ustabilizowano layout widgetu i dodano testy regresyjne (frontend + backend).

## 1.4.69 - 14.04.2026

### Stable release
- Wydanie stabilne zbierające wcześniejsze iteracje rozwojowe.

### Included development snapshots
- 1.4.67.DEV
- 1.4.68.DEV

### Najważniejsze zmiany
- Rozbudowano `Station Readiness` i ujednolicono statusy/badge.
- Dodano stronę `Changelog` i pozycję menu w sidebarze.
- Usprawniono konfigurację routingu pakietów (numeracja, kolejność, widok tabeli).
- Uzupełniono obsługę `REJ` w wiadomościach APRS.
- Poprawiono przekazywanie wybranego kanału aktualizacji do `update.sh` (`--git-branch`).

## 1.4.68.DEV - 14.04.2026

### Najważniejsze zmiany
- `Station Readiness`: dodano `WX callsign`, listę `Active interfaces` i sekcję `Enabled services` ze statusami.
- Dashboard i sidebar zostały skompaktowane; dodano przełączanie zegara `UTC/LT` z zapamiętaniem w `localStorage`.
- Uporządkowano etykiety i kolejność pozycji w checklistach statusowych.
- `Settings`: `Global Settings` i `Application update` w układzie 2-kolumnowym; `Danger zone` przeniesiono na dół.
- Zaktualizowano testy dashboardu i poprawiono przekazywanie kanału aktualizacji do `update.sh`.

## 1.4.67.DEV - 14.04.2026

### Najważniejsze zmiany
- `Packet Routing Flows`: dodano numerację reguł i zmianę kolejności (`góra/dół`) z zapisem do DB.
- Dodano pełną obsługę statusu `REJ` dla wiadomości APRS (`REJ` kończy proces wysyłki jak `ACK`).
- Dodano stronę `Changelog` i pozycję `Changelog` w sidebarze.
- Uproszczono widok tabeli routingu i poprawiono kilka zachowań UI (`Edit TNC`, `Global WX Configuration`).

## 1.4.66 - 12.04.2025

### Najważniejsze zmiany
- Dodano cardioide.
- Wprowadzono poprawki mapy.
