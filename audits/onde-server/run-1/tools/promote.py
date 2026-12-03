#!/usr/bin/env python3
"""Trusted parent-side artifact promotion (SKILL.md Write isolation steps 1-11).
Usage: promote.py <agent-id> <rel-path> [<rel-path> ...]
Promotes each scratch-relative regular file to agents/<agent-id>/artifacts/<rel-path>.
Per-file limit 256 KiB, cumulative 1 MiB per invocation. Prints one line per file.
"""
import os, stat, sys, re

RUN = "/home/user/security-audit-skill/audits/onde-server/run-1"
PER_FILE = 256 * 1024
CUMULATIVE = 1024 * 1024
DIRF = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW | os.O_CLOEXEC


def components(rel):
    if not rel or rel.startswith("/"):
        raise ValueError("absolute or empty path")
    parts = rel.split("/")
    for p in parts:
        if p in ("", ".", ".."):
            raise ValueError("bad component %r" % p)
    return parts


def walk(root_fd, parts, create=False):
    fd = os.dup(root_fd)
    for p in parts:
        try:
            nfd = os.open(p, DIRF, dir_fd=fd)
        except FileNotFoundError:
            if not create:
                os.close(fd)
                raise
            os.mkdir(p, 0o755, dir_fd=fd)  # exclusive create
            nfd = os.open(p, DIRF, dir_fd=fd)
        st = os.fstat(nfd)
        if not stat.S_ISDIR(st.st_mode):
            os.close(nfd); os.close(fd)
            raise ValueError("non-directory component")
        os.close(fd)
        fd = nfd
    return fd


def main():
    agent = sys.argv[1]
    if not re.fullmatch(r"[a-z0-9][a-z0-9_-]{0,63}", agent) or agent in {"con", "prn", "aux", "nul"} or re.fullmatch(r"(com|lpt)[1-9]", agent):
        sys.exit("bad agent id")
    base = os.path.join(RUN, "agents", agent)
    scratch_fd = os.open(os.path.join(base, "scratch"), DIRF)
    art_fd = os.open(os.path.join(base, "artifacts"), DIRF)
    total = 0
    rc = 0
    for rel in sys.argv[2:]:
        try:
            parts = components(rel)
            sdir = walk(scratch_fd, parts[:-1])
            src = os.open(parts[-1], os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK | os.O_CLOEXEC, dir_fd=sdir)
            os.close(sdir)
            st = os.fstat(src)
            if not stat.S_ISREG(st.st_mode) or st.st_nlink != 1:
                raise ValueError("not a single-link regular file")
            if st.st_size > PER_FILE or total + st.st_size > CUMULATIVE:
                raise ValueError("size bound exceeded")
            data = b""
            while len(data) < st.st_size:
                chunk = os.read(src, min(65536, st.st_size - len(data)))
                if not chunk:
                    break
                data += chunk
                if len(data) > PER_FILE:
                    raise ValueError("size bound exceeded while reading")
            st2 = os.fstat(src)
            if (st2.st_ino, st2.st_dev, st2.st_mode, st2.st_nlink, st2.st_size) != (st.st_ino, st.st_dev, st.st_mode, st.st_nlink, st.st_size) or len(data) != st.st_size:
                raise ValueError("source changed during copy")
            os.close(src)
            ddir = walk(art_fd, parts[:-1], create=True)
            dst = os.open(parts[-1], os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW | os.O_CLOEXEC, 0o644, dir_fd=ddir)
            os.close(ddir)
            dst_st = os.fstat(dst)
            if not stat.S_ISREG(dst_st.st_mode) or dst_st.st_nlink != 1:
                raise ValueError("destination not a single-link regular file")
            os.write(dst, data)
            os.close(dst)
            total += len(data)
            print("PROMOTED agents/%s/artifacts/%s (%d bytes)" % (agent, rel, len(data)))
        except Exception as e:  # discard on any failure
            rc = 1
            print("REJECTED %s: %s" % (rel, e))
    sys.exit(rc)


if __name__ == "__main__":
    main()
