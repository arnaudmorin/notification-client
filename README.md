# notification-client
Connects to a notification-queue server and reads its queue (`NOTIFICATION_SERVER`, `NOTIFICATION_QUEUE`, `NOTIFICATION_PASSWORD`).

Messages are JSON:
- `{"text": "..."}` shows a desktop notification (`notify-send`; critical when the text starts with `!` or `Meeting`);
- `{"open": "https://..."}` opens a web link with `xdg-open`. Only `http`/`https` URLs are opened, never through a shell.

Anything else is shown as a plain-text notification: a text is never taken for a link, whatever it contains.
