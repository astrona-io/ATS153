# Log In With An SSH Key — Solution

You solve this lab with `ssh-keygen`, `ssh-copy-id`, `~/.ssh/config` and `scp`. Keep `astrona submit --watch` running in a second terminal: it grades the lab again and again while you work and records nothing. Each check passes as you finish its task.

## Step 1: look at the starting state

Start `bash` and move into the workspace:

```sh
bash
cd ~/ssh-153-010-03-01
```

Look at the file to copy and at your SSH folder:

```sh
cat flight-manifest.txt
ls -la ~/.ssh
```

```text
flight 12: 3 crates
flight 14: 5 crates
total 12
drwx------ 2 student student 4096 Dec  1 12:44 .
drwxr-x--- 7 student student 4096 Dec  1 12:44 ..
-rw------- 1 student student  113 Dec  1 12:03 authorized_keys
```

You have no key pair, no client configuration and no saved host keys yet. `authorized_keys` lets the lab open your terminal; leave it alone. The dates differ on your machine.

## Step 2: create the key pair (check `key-pair`)

```sh
ssh-keygen -t ed25519
```

Press Enter three times: once to keep the file name `/home/student/.ssh/id_ed25519`, and twice for an empty passphrase.

```text
Generating public/private ed25519 key pair.
Enter file in which to save the key (/home/student/.ssh/id_ed25519):
Enter passphrase (empty for no passphrase):
Enter same passphrase again:
Your identification has been saved in /home/student/.ssh/id_ed25519
Your public key has been saved in /home/student/.ssh/id_ed25519.pub
The key fingerprint is:
SHA256:ydwFIm9CZJbc7XFr7V4uQGSRRU3Ig4T8SbPb0Xa/Buo student@workstation
```

The output is shortened: the randomart image is left out. The fingerprint differs on your machine. Check the two files:

```sh
ls -l ~/.ssh
```

```text
total 12
-rw------- 1 student student 113 Dec  1 12:03 authorized_keys
-rw------- 1 student student 411 Dec  1 12:44 id_ed25519
-rw-r--r-- 1 student student 101 Dec  1 12:44 id_ed25519.pub
```

## Step 3: install the public key (check `key-login`)

`ssh-copy-id` logs in with the password and adds your public key to `~/.ssh/authorized_keys` of `ops`:

```sh
ssh-copy-id ops@10.30.1.20
```

Answer `yes` to the host key question, and type the password `starport-ops` when it asks:

```text
/usr/bin/ssh-copy-id: INFO: Source of key(s) to be installed: "/home/student/.ssh/id_ed25519.pub"
The authenticity of host '10.30.1.20 (10.30.1.20)' can't be established.
ED25519 key fingerprint is SHA256:GMxOdtMT2O25Rc+/g+yh8vxY8JFBm+zSvq05/WBbfEA.
This key is not known by any other names.
Are you sure you want to continue connecting (yes/no/[fingerprint])? yes
/usr/bin/ssh-copy-id: INFO: attempting to log in with the new key(s), to filter out any that are already installed
/usr/bin/ssh-copy-id: INFO: 1 key(s) remain to be installed -- if you are prompted now it is to install the new keys
ops@10.30.1.20's password:

Number of key(s) added: 1

Now try logging into the machine, with:   "ssh 'ops@10.30.1.20'"
and check to make sure that only the key(s) you wanted were added.
```

The host key fingerprint differs on your machine. Check that the key works; `ssh` must not ask for a password:

```sh
ssh ops@10.30.1.20 hostname
```

```text
server
```

## Step 4: add the name depot (check `ssh-config`)

Open `~/.ssh/config` in `nano` and add these lines:

```sh
nano ~/.ssh/config
```

```text
Host depot
    HostName 10.30.1.20
    User ops
```

Save with Ctrl+O and Enter, and leave with Ctrl+X. Give the file the mode `600`, and test the name:

```sh
chmod 600 ~/.ssh/config
ssh depot hostname
```

```text
server
```

## Step 5: copy the manifest (check `copy-file`)

`scp` copies the file into the home folder of `ops`, which an empty path after the colon means:

```sh
scp flight-manifest.txt depot:
```

```text
flight-manifest.txt                           100%   40   136.8KB/s   00:00
```

The output is shortened: `scp` first prints a progress line at 0%. Read the copy on the server:

```sh
ssh depot cat flight-manifest.txt
```

```text
flight 12: 3 crates
flight 14: 5 crates
```

## Step 6: submit

When `astrona submit --watch` shows every check passing, stop it with Ctrl+C and run `astrona submit`. This grades the lab for real, ends the attempt and removes the lab. To undo the work on your own machine, delete your line from `~/.ssh/authorized_keys` of `ops` on the server and the copy of the file there, then remove `~/.ssh/config` and the two key files with `rm`.

## Common pitfalls

> [!WARNING]
> - The check `key-pair` needs an empty passphrase. A key with a passphrase works for you, but the grader cannot use it; create the key again.
> - Copy the public key with `ssh-copy-id`, never the private key `id_ed25519`.
> - A remote target in `scp` needs the colon: `depot:`. Without it, `scp` makes a local copy named `depot`.
> - Keep `~/.ssh/config` at mode `600`. When other users can write to it, `ssh` stops with `Bad owner or permissions`.
