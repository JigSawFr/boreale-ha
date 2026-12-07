#!/bin/sh
# Makes the users of the development broker, then starts Mosquitto.
# Local use only: the password of each one is `dev`.
set -e
for user in homeassistant playguard lantern-bridge; do
  mosquitto_passwd -b -c /tmp/passwd.new "$user" dev 2>/dev/null || true
  cat /tmp/passwd.new >> /tmp/passwd
  rm -f /tmp/passwd.new
done
chown mosquitto: /tmp/passwd
chmod 0600 /tmp/passwd
exec mosquitto -c /dev/mosquitto/mosquitto.conf
