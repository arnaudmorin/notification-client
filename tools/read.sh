#!/bin/bash
# Debug tool: poll a queue and handle its messages like the client does.
# Messages are JSON: {"open": url} opens a web link, {"text": text} notifies;
# anything else is a plain-text notification. Needs jq.

queue=${NOTIFICATION_QUEUE-irc}
server=${NOTIFICATION_SERVER-https://notifications.arnaudmorin.fr}
password=${NOTIFICATION_PASSWORD-changeme}

while true ; do
    sleep 1
    data=$(curl -k -X GET -H "Content-Type: application/json" -H "X-Auth-Token: ${password}" "${server}/queues-polling/${queue}" 2>/dev/null)
    date=$(date -R)
    [ -z "$data" ] && continue

    link=$(jq -r 'if type == "object" and (.open | type) == "string" then .open else empty end' <<<"$data" 2>/dev/null)
    text=$(jq -r 'if type == "object" and (.text | type) == "string" then .text else empty end' <<<"$data" 2>/dev/null)
    if [ -n "$link" ]; then
        # Web links only, never through a shell
        if [[ $link =~ ^https?://[^[:space:][:cntrl:]]+$ ]]; then
            echo "$date Link: $link"
            xdg-open "$link"
        else
            echo "$date Not opened, not a web link: $link"
        fi
        continue
    fi
    [ -n "$text" ] && data=$text

    echo "$date Message: $data"
    if [[ $data =~ ^Meeting ]]; then
        URGENCY='critical'
    elif [[ $data =~ ^! ]]; then
        URGENCY='critical'
        data="${data:1}"
    else
        URGENCY='normal'
    fi
    notify-send -u "$URGENCY" -- "$data"
    blink.sh &
    # blink_guirlande.sh &
done
