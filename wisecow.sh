#!/usr/bin/env bash

SRVPORT=4499
RSPFILE=response

rm -f "$RSPFILE"
mkfifo "$RSPFILE"

handleRequest() {
    # Read the request line.
    IFS= read -r request || return

    # Read the remaining headers until the empty line.
    while IFS= read -r header; do
        header=${header%$'\r'}
        [ -z "$header" ] && break
    done

    echo "$request"

    # Generate the HTML response.
    message=$(fortune | cowsay)
    body="<pre>$message</pre>"

    # Send HTTP headers and the response body.
    {
        printf 'HTTP/1.1 200 OK\r\n'
        printf 'Content-Type: text/html; charset=utf-8\r\n'
        printf 'Connection: close\r\n'
        printf '\r\n'
        printf '%s\n' "$body"
    } > "$RSPFILE"
}

echo "Wisdom served on port=$SRVPORT..."

while true; do
    cat "$RSPFILE" | nc -lN "$SRVPORT" | handleRequest
    sleep 0.01
done
