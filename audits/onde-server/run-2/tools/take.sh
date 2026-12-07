#!/bin/bash
# Usage: take.sh <agent-name>  -- extract result from transcript (via wave*-agents.json) and consolidate.
set -e
cd /home/user/security-audit-skill/audits/onde-server/run-2
T=/tmp/claude-0/-home-user-security-audit-skill/f0efb7e6-c213-5fb2-9ffd-0d4a5b27b699/tasks
ID=$(python3 -c "import json,glob,sys;d={};[d.update(json.load(open(f))) for f in glob.glob('tools/*-agents.json')];print(d['$1'])")
python3 tools/extract_result.py $T/$ID.output $1
python3 tools/consolidate.py $1
node /home/user/security-audit-skill/skills/security-audit/validate-coverage-ledger.cjs coverage-ledger.json
