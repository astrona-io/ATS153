# SSH Client Configuration

`ssh ops@10.30.1.20` is easy to type for one server. With ten servers, each with its own address and user, you need to remember every pair. The SSH client reads a configuration file, `~/.ssh/config`, where you give each server a short name and its settings. This page adds the name `depot` for `server` and then copies files to it and from it with `scp`.

Start `bash` on `workstation`. Your key pair already lets you log in as `ops` on `server` without a password.

## Write a Host block

A `Host` line starts a block of settings for the names that follow it. The lines below it apply when you connect to that name. Open `~/.ssh/config` in `nano` (the file does not exist yet, so `nano` creates it) and add these lines:

```sh
nano ~/.ssh/config
```

```text
Host depot
    HostName 10.30.1.20
    User ops
```

`HostName` is the real address and `User` is the user to log in as. The spaces at the start of the lines are only for reading. Save with Ctrl+O and Enter, and leave with Ctrl+X. The file must not be writable by other users, so set its mode to `600`; `chmod` prints nothing:

```sh
chmod 600 ~/.ssh/config
```

## Use the short name

Now `depot` works everywhere a host name works:

```sh
ssh depot hostname
```

```text
server
```

`ssh -G` prints the settings that `ssh` would use for a name, without connecting. It is the way to check what the file does:

```sh
ssh -G depot | grep -E '^(user|hostname|port) '
```

```text
user ops
hostname 10.30.1.20
port 22
```

`grep` keeps only three of the many lines. The port is the default, `22`; a `Port` line in the block would change it.

## Copy files with scp

`scp` (secure copy) copies files over SSH. It takes a source and a target, like `cp`, and a remote path has the form `host:path`. A path after the colon is relative to the home folder of the remote user, and an empty path means the home folder itself. Create a small file and copy it to `depot`:

```sh
echo 'flight 12: 3 crates' > flight-manifest.txt
scp flight-manifest.txt depot:
```

```text
flight-manifest.txt                           100%   20    55.2KB/s   00:00
```

The output is shortened: `scp` first prints a progress line at 0%. The last line shows the size in bytes, the speed and the time. Check that the file arrived in the home folder of `ops`:

```sh
ssh depot ls -l
```

```text
total 4
-rw-rw-r-- 1 ops ops 20 Dec  1 12:41 flight-manifest.txt
```

The copy belongs to `ops`, the user who logged in. To copy in the other direction, put the remote path first:

```sh
scp depot:flight-manifest.txt copy.txt
```

```text
flight-manifest.txt                           100%   20    27.2KB/s   00:00
```

The speed and the dates differ on your machine. `scp -r` copies a whole folder.

## Undo

Remove the copies on both machines. `ssh depot rm flight-manifest.txt` deletes the file on `server`, and `rm flight-manifest.txt copy.txt` deletes the two files on `workstation`. To remove the short name, delete the `Host` block from `~/.ssh/config` in `nano`, or delete the whole file with `rm ~/.ssh/config`.

> [!NOTE]
> Fedora and RHEL use the same `~/.ssh/config` and `scp`. Newer releases of OpenSSH, on Ubuntu too, send `scp` copies over the SFTP protocol, but the commands stay the same. `rsync -e ssh` is another common way to copy over SSH.

> [!TIP]
> **Why this matters for cloud native:** `kubectl cp` copies files into and out of a container in the same `source target` form as `scp`, and a `~/.ssh/config` with one `Host` block per cluster node keeps node access short.

You can now give a host a short name with a `Host` block in `~/.ssh/config`, check the result with `ssh -G`, and copy files in both directions with `scp`.

## Common pitfalls

> [!WARNING]
> - A typing mistake in the name gives `ssh: Could not resolve hostname depot1: Temporary failure in name resolution`. The name must match a `Host` line exactly.
> - `scp flight-manifest.txt depot` without the colon makes a local copy named `depot`. A remote target always has a colon.
> - Settings in `~/.ssh/config` apply to the first block that sets them. Put specific `Host` blocks before a general `Host *` block.
> - When other users can write to `~/.ssh/config`, `ssh` stops with `Bad owner or permissions on /home/student/.ssh/config`. Set the mode back with `chmod 600 ~/.ssh/config`.
