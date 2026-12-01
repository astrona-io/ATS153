# Log In With An SSH Key

You work as `student` on the host `workstation` (`10.30.1.10`). The host `server` (`10.30.1.20`) has the user `ops` with the password `starport-ops`. The workspace `~/ssh-153-010-03-01` holds the file `flight-manifest.txt`.

1. Create an Ed25519 key pair for `student` in `~/.ssh/id_ed25519`, with an empty passphrase.
2. Install the public key for `ops` on `server`, so that `ssh ops@10.30.1.20` logs in without a password.
3. In `~/.ssh/config`, add the name `depot` that logs in as `ops` on `10.30.1.20`.
4. Copy `flight-manifest.txt` from the workspace into the home folder of `ops` on `server`.

You are done when `astrona submit --watch` shows every check passing. Do not change the password of `ops` or the file `~/.ssh/authorized_keys` on `workstation`.
