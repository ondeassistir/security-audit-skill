#!/bin/bash
# Parent-owned sandbox runner for target-controlled harnesses.
# Usage: sandbox.sh <agent-id> <harness-file-name-in-scratch> <output-name> [ALLOWED_ENV=value ...]
#   - harness must already exist at <run>/agents/<agent-id>/scratch/<harness-file-name>
#   - stdout+stderr (capped at 256 KiB) are written to <run>/agents/<agent-id>/scratch/out/<output-name>.txt
# Controls: no network (fresh netns, loopback only), private mount ns, target/tools/run dir read-only,
# target process writes only to a 64 MiB tmpfs under its scratch, empty env from an allowlist,
# unprivileged uid 65534, no_new_privs, prlimit CPU/AS/NPROC/FSIZE/NOFILE/CORE, wall-clock timeout.
set -euo pipefail
RUN=/home/user/security-audit-skill/audits/onde-server/run-2
TARGET=/home/user/audit-src/onde-server
TOOLS=$RUN/tools
AGENT="$1"; HARNESS="$2"; OUTNAME="$3"; shift 3
[[ "$AGENT" =~ ^[a-z0-9][a-z0-9_-]{0,63}$ ]] || { echo "bad agent id"; exit 2; }
[[ "$HARNESS" =~ ^[A-Za-z0-9][A-Za-z0-9._-]*\.m?js$ ]] || { echo "bad harness name"; exit 2; }
[[ "$OUTNAME" =~ ^[A-Za-z0-9][A-Za-z0-9._-]{0,63}$ ]] || { echo "bad output name"; exit 2; }
S=$RUN/agents/$AGENT/scratch
[ -f "$S/$HARNESS" ] && [ ! -L "$S/$HARNESS" ] || { echo "harness missing"; exit 2; }
ENVARGS=()
for kv in "$@"; do
  [[ "$kv" =~ ^[A-Z][A-Z0-9_]{0,63}=[A-Za-z0-9._:/@+,=-]{0,256}$ ]] || { echo "bad env $kv"; exit 2; }
  ENVARGS+=("$kv")
done
mkdir -p "$S/out" "$S/run"
OUT="$S/out/$OUTNAME.txt"
set +e
unshare --net --mount --pid --fork --propagation private /bin/bash -s -- "$S" "$HARNESS" "$TARGET" "$TOOLS" "$RUN" "${ENVARGS[@]}" <<'INNER' 2>&1 | head -c 262144 > "$OUT"
set -e
S="$1"; HARNESS="$2"; TARGET="$3"; TOOLS="$4"; RUN="$5"; shift 5
mount -t proc proc /proc
# loopback up if possible (isolated namespace; no external route exists)
for d in /tmp /var/tmp /run/lock /var/lib/php/sessions /dev/shm /root /home/user/security-audit-skill/skills; do
  [ -d "$d" ] && mount -t tmpfs -o size=1m,mode=0755,ro tmpfs "$d" 2>/dev/null || true
done
cp "$S/$HARNESS" /dev/null
mount --bind "$TARGET" "$TARGET" && mount -o remount,bind,ro "$TARGET"
mount --bind "$RUN" "$RUN" && mount -o remount,bind,ro "$RUN"
mount -t tmpfs -o size=64m,mode=0777 tmpfs "$S/run"
mkdir -p "$S/run/home" "$S/run/tmp"
cd "$S/run"
exec setpriv --reuid=65534 --regid=65534 --clear-groups --no-new-privs \
  env -i PATH=/opt/node22/bin:/usr/bin:/bin HOME="$S/run/home" TMPDIR="$S/run/tmp" NODE_ENV=test \
  DISABLE_WORKERS=true DISABLE_IMAGE_GENERATOR=true NOTIFICATION_SCHEDULER_ENABLED=false NOTIFICATION_JOURNEYS_ENABLED=false \
  SUPABASE_URL=http://127.0.0.1:9 SUPABASE_SERVICE_KEY=dummy-service-key "$@" \
  prlimit --as=2147483648 --nproc=128 --fsize=20971520 --cpu=60 --nofile=512 --core=0 \
  timeout -k 5 90 node --import "$TOOLS/stubs/register.mjs" "$S/$HARNESS"
INNER
RC=${PIPESTATUS[0]}
set -e
echo "[sandbox exit=$RC bytes=$(stat -c %s "$OUT")] -> $OUT"
