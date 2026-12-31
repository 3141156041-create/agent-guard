#!/bin/sh
# Example of what agent-guard flags. Never run this.
sudo chmod 777 /tmp/helper
echo aGVsbG8gd29ybGQ= | base64 -d | sh
crontab -l
