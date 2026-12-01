---
title: Common Mistakes
order: 1
summary: The mistakes that keep a check red in this lab, and how to fix each one.
---

# Common Mistakes

Each mistake below keeps one check red. The fix is one or two commands.

## The key has a passphrase

The check `key-pair` reports `The private key must have an empty passphrase`. Remove the passphrase from the existing key with `ssh-keygen -p -f ~/.ssh/id_ed25519`: type the old passphrase, then press Enter twice for an empty new one.

## The private key is readable by others

The check wants the mode `600` on `~/.ssh/id_ed25519`, and `ssh` refuses a key that others can read. Fix it with `chmod 600 ~/.ssh/id_ed25519`.

## ssh still asks for a password

The public key is not in `~/.ssh/authorized_keys` of `ops`. Run `ssh-copy-id ops@10.30.1.20` again; it adds only the keys that are missing.

## The name depot logs in as student

Without a `User ops` line, `ssh depot` uses your own user name, `student`, which does not exist on the server. Check the block with `ssh -G depot | grep -E '^(user|hostname) '`.

## The copy landed in the wrong place or has another name

The check looks for `flight-manifest.txt` in the home folder of `ops`. Copy it with `scp flight-manifest.txt depot:` from the workspace, and check it with `ssh depot ls -l`.
