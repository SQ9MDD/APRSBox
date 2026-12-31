# Band condition assessment

Band Condition is a heuristic comparison with the receiver's history, not a
verified measurement of propagation or the probability of an opening. It uses
RF observations separately for each enabled 2 m or 70 cm interface.

The distance baseline is built from the preceding 28 complete UTC days. Each
non-mobile station heard directly in at least two hours contributes one median
distance. Positions at 0°, 0°, invalid coordinates and non-finite distances
are excluded. The 90th and 97th percentiles are smoothed over up to seven
consecutive daily 28-day windows; they determine the far and very-far thresholds
with margins. Thresholds remain fixed for one UTC day. They can still change
when the underlying history or installation changes; they are not calibrated
physical propagation boundaries.

The model considers a station unusual when it has been directly heard in at
most 10% of available baseline hours. An opening requires directly received
positions in at least two five-minute segments and direct reception in at least
three segments during the assessed hour. W3 requires one rare far station, W4
two confirmed rare far stations, and W5 also requires three rare very-far
stations, multiple geographic cells and an increased reach. W4/W5 also require
six active time segments and sufficient data quality. Changes in the number
of stations heard through digipeaters alone cannot produce an opening.

The data-quality percentage describes the amount of available information; it
is not an estimated probability that the result is correct. With insufficient
history, fewer than eight reference stations, or no directly received stations
in an active hour, no assessment is inferred. If directly heard stations are
present but no valid position was received directly in that hour, W0–W2 remain
available with a limited-evidence warning and a reduced data-quality score;
W3–W5 cannot be inferred. Requiring more than one position can miss real short
openings or stations that transmit positions infrequently.

## Charts

Both charts share the same selectable time range and open at seven days.
The distance chart shows one point for each retained RF RX TNC2 frame and the
actual reception time on the horizontal axis. A frame's own valid station
position is preferred. Otherwise the most recent known position from earlier
frames or the preceding 24 hours is used and marked as an estimate. Frames
without a usable distance remain visible as crosses at the bottom, not as a
measured distance. Third-party and object positions are not attributed to the
transmitting station. Points show observed traffic, not necessarily qualifying
propagation evidence for the W score.

Horizontal lines show the current assessment's smoothed P90 baseline and its
far and very-far thresholds; historical thresholds are not stored and are not
implied by those lines. The distance axis is logarithmic; a measured zero is
drawn at 0.1 km. Raw traffic follows the configured retention period, so longer
ranges show only retained frames. Refreshing the page updates the assessment
and both charts together.

## Existing installations

The database upgrade adds nullable direct-position fields and a model version.
Existing station observations and saved W0–W5 history are not rewritten. Legacy
observations with a direct-reception mask and a valid position help seed the
baseline, but their position's packet provenance is unknown and they cannot
confirm a new opening. New direct-position evidence is collected automatically
as frames arrive. Previous-model results remain in the history chart; the
current display is evaluated with the new model. Opening detection remains
limited until new directly received positions become available.

The normal updater creates a database backup before migration. Rollback of the
application should use the project's normal rollback procedure and that backup
if the old version cannot read the upgraded schema; do not overwrite a live
database. The added columns do not delete legacy data. Back up the current
database again before any rollback to preserve observations gathered after the
upgrade.
