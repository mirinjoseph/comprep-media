#!/bin/bash
# stdin: "outfile hf-suffix(without hf_20261224_ and .mp4)"
B=https://d8j0ntlcm91z4.cloudfront.net/user_3KQHbjSzuMmsc7Zt7A2HveC1Jcl
while read o n; do [ -n "$o" ] && curl -sf -o $o.mp4 $B/hf_20261224_$n.mp4 & done; wait
