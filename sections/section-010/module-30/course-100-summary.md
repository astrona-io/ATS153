# Summary

SSH (Secure Shell) gives you an encrypted shell on another host. The client `ssh` runs on your machine, and the server `sshd` listens on TCP port 22 of the remote host. `ssh user@host` logs in, and `ssh user@host command` runs one command and comes back.

Every SSH server has a host key. On the first connection, `ssh` shows its fingerprint and asks whether to trust it; you compare it with the fingerprint the administrator reads with `ssh-keygen -l`. After `yes`, the key is saved in `~/.ssh/known_hosts`, and `ssh` warns loudly when it ever changes. `ssh-keygen -F` finds the saved key of a host, and `ssh-keygen -R` removes it.

A key pair replaces the password. `ssh-keygen -t ed25519` creates a private key that never leaves your machine and a public key that may be shared. `ssh-copy-id` adds the public key to `~/.ssh/authorized_keys` of the remote user, and from then on `sshd` lets you in without a password. A passphrase protects the private key on the disk. `~/.ssh`, the private key and `authorized_keys` must not be readable or writable by other users.

`~/.ssh/config` gives hosts short names. A `Host` block sets `HostName`, `User` and other settings, and `ssh -G` shows the result. `scp` copies files over SSH in both directions, with remote paths written as `host:path`.

- `ssh user@host`, `exit`: log in and leave.
- `~/.ssh/known_hosts`, `ssh-keygen -F`, `ssh-keygen -R`: the saved host keys.
- `ssh-keygen -t ed25519`, `ssh-copy-id`: create a key pair and install the public key.
- `~/.ssh/authorized_keys`: the public keys that may log in as a user.
- `~/.ssh/config`, `ssh -G`, `scp`: short names, the settings in use, and file copies.

<!-- astrona:playground:destroy -->
