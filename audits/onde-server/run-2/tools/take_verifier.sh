#!/bin/bash
# usage: take_verifier.sh <vid>  (looks up agent id in verifiers/agent-ids.json)
set -e
RUN=/home/user/security-audit-skill/audits/onde-server/run-2
cd $RUN
AID=$(python3 -c "import json,sys;print(json.load(open('verifiers/agent-ids.json'))[sys.argv[1]])" "$1")
python3 -I tools/extract_result.py /tmp/claude-0/-home-user-security-audit-skill/f0efb7e6-c213-5fb2-9ffd-0d4a5b27b699/tasks/$AID.output "$1"
python3 -I tools/consolidate_verifier.py "$1"
