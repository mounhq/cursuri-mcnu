#!/usr/bin/env bash
# One-time server setup for cursuri.mcnu.ro, run on vps-me with sudo (the files are uploaded to /tmp first).
set -euo pipefail
install -m 644 /tmp/cursuri-deploy/cursuri-check.service /tmp/cursuri-deploy/cursuri-check.timer /etc/systemd/system/
systemctl daemon-reload
systemctl enable --now cursuri-check.timer
systemctl start cursuri-check.service
certbot certificates 2>/dev/null | grep -q 'Domains: cursuri.mcnu.ro' || certbot --nginx -d cursuri.mcnu.ro --non-interactive --redirect
nginx -t && systemctl reload nginx
