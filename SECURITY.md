# Security and privacy
Please report vulnerabilities privately through GitHub's private vulnerability reporting
once the repository owner enables it. Do not put health information, access tokens,
backups, private dates, or notes in issues or screenshots.

The custom card sends data over the authenticated Home Assistant WebSocket connection.
Every full-profile read/write is scoped on the server to connection.user.id, not a supplied username.
Forecast sharing is opt-in and separate from automation sharing. Grants bind the owner's
forecast to a selected recipient's authenticated HA account ID, never to a bearer token.
The sole shared fields are owner display name, estimated date and countdown; no journal,
period history, settings, or writes are available to recipients. Revocation is enforced
on the server upon the next request; previously viewed or copied information remains
outside the integration's control. Grants are not included in exported profiles and
are cleared by imports, profile erasure and removal of all periods. Incompatible cached
frontend saves are rejected before changing the profile, revision or consent settings.
Local storage is private but is not encrypted by the integration. Administrators with
server access and backups can read it. Never use a shared HA login for sensitive profiles.
Use HTTPS for remote access. No external API or telemetry is used. Automation events are
explicitly opt-in, contain a random profile identifier and estimated countdown, and may
be exposed or retained by Home Assistant. The optional countdown sensor is off by default and publishes only a number of days under an opaque profile-specific entity ID. It is globally visible to HA users and automations. Revocation clears the live number, not previously retained recorder history, logs, backups or external copies. It is independent of private account grants.

Delete your own data in the card settings; historical backups are not erased. Removing the
integration does not automatically erase profiles; the server administrator can remove
the .storage/cycle_tracker.profiles file only with HA stopped and after considering all users.
