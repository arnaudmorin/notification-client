import json
import os
import re
import socketio
import subprocess
import requests
import sys

requests.packages.urllib3.disable_warnings()
http_session = requests.Session()
http_session.verify = False
sio = socketio.Client(http_session=http_session)


@sio.event
def connect():
    print("Connection established")
    sio.emit('read_queue', {'queue': os.environ['NOTIFICATION_QUEUE']})


# Only web links are opened: xdg-open would also run local files and the
# handlers of other schemes
URL_RE = re.compile(r'https?://[^\s\x00-\x1f\x7f]+')


def parse(data):
    """Return (url to open, text to notify) of a message from the queue.

    Senders post JSON: {"open": url} to open a link, {"text": text} to notify,
    so a text, whatever it contains, is never taken for a link. Anything else
    is a plain-text notification (never a link).
    """
    try:
        message = json.loads(data)
    except ValueError:
        return None, data
    if not isinstance(message, dict):
        return None, data
    if isinstance(message.get('open'), str):
        return message['open'], None
    if isinstance(message.get('text'), str):
        return None, message['text']
    return None, data


@sio.event
def new_message(data):
    print(f"New message received: {data}")

    url, text = parse(data)
    if url is not None:
        link(url)
        return

    if text.startswith("!") or text.startswith("Meeting"):
        urgency = 'critical'
    else:
        urgency = 'normal'
    notify(text, urgency)


@sio.event
def wait_message(queue):
    sio.emit('read_queue', {'queue': os.environ['NOTIFICATION_QUEUE']})


@sio.event
def disconnect():
    print("Disconnected from the WebSocket server")


def notify(message, urgency='normal'):
    # "--": a message starting with "-" is not an option
    subprocess.run(['notify-send', '-u', urgency, '--', os.environ['NOTIFICATION_QUEUE'], message])


def link(url):
    if not URL_RE.fullmatch(url):
        print(f"Not opened, not a web link: {url!r}")
        return
    subprocess.run(['xdg-open', url])


def main():
    if 'NOTIFICATION_PASSWORD' not in os.environ:
        print('Missing NOTIFICATION_PASSWORD env var')
        sys.exit(1)

    if 'NOTIFICATION_SERVER' not in os.environ:
        print('Missing NOTIFICATION_SERVER env var')
        sys.exit(1)

    if 'NOTIFICATION_QUEUE' not in os.environ:
        print('Missing NOTIFICATION_QUEUE env var')
        sys.exit(1)

    headers = {
        'X-Auth-Token': os.environ['NOTIFICATION_PASSWORD'],
    }

    # Connect to the server
    sio.connect(os.environ['NOTIFICATION_SERVER'], headers=headers)
    sio.wait()


if __name__ == "__main__":
    main()
