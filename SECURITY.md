# Security and privacy
Please report vulnerabilities privately through GitHub's private vulnerability reporting
once the repository owner enables it. Do not put health information, access tokens,
backups, private dates, or notes in issues or screenshots.

The custom card sends data over the authenticated Home Assistant WebSocket connection.
Every read/write is scoped on the server to connection.user.id, not a supplied username.
Local storage is private but is not encrypted by the integration. Administrators with
server access and backups can read it. Never use a shared HA login for sensitive profiles.
Use HTTPS for remote access. No external API or telemetry is used. Automation events are
explicitly opt-in, contain a random profile identifier and estimated countdown, and may
be exposed or retained by Home Assistant. The integration does not define public entities.

Delete your own data in the card settings; historical backups are not erased. Removing the
integration does not automatically erase profiles; the server administrator can remove
the .storage/cycle_tracker.profiles file only with HA stopped and after considering all users.
