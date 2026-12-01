# Key-Based Login

A password has two problems on a server. People pick weak ones, and attackers on the internet try millions of them against every SSH server they find. A script also cannot type a password. SSH solves both with a key pair: a private key that stays on your machine and a public key that you copy to the server. This page creates a key pair and logs in to `server` without a password.

Start `bash` on `workstation`. Your `~/.ssh/known_hosts` already holds the host key of `server`.

## Create a key pair

The diagram shows where the two keys go.

![Diagram: ssh-keygen creates the private key id_ed25519 and the public key id_ed25519.pub on the workstation; ssh-copy-id copies the public key into authorized_keys of ops on the server, and sshd checks it at login](images/ssh-key-login.svg)

`ssh-keygen` creates the key pair. `-t ed25519` chooses the Ed25519 type, which is short, fast and the modern default:

```sh
ssh-keygen -t ed25519
```

`ssh-keygen` asks three questions. Press Enter at each one: the first keeps the default file name, and the other two set an empty passphrase. The output looks like this:

```text
Generating public/private ed25519 key pair.
Enter file in which to save the key (/home/student/.ssh/id_ed25519):
Enter passphrase (empty for no passphrase):
Enter same passphrase again:
Your identification has been saved in /home/student/.ssh/id_ed25519
Your public key has been saved in /home/student/.ssh/id_ed25519.pub
The key fingerprint is:
SHA256:08hOWX5hgDXSUuV4nuZ8idQRkUyn0nc5dg2/pKUGZpw student@workstation
```

The output is shortened: a box of characters, the "randomart image", follows. A passphrase encrypts the private key on the disk, so a stolen copy is useless without it. This page uses an empty passphrase to keep the steps short; for a key you use in real work, set a passphrase. The fingerprint differs on your machine.

## The two key files

`ls -l` shows the new files and their permissions:

```sh
ls -l ~/.ssh
```

```text
total 20
-rw------- 1 student student 113 Dec  1 12:03 authorized_keys
-rw------- 1 student student 411 Dec  1 12:41 id_ed25519
-rw-r--r-- 1 student student 101 Dec  1 12:41 id_ed25519.pub
-rw------- 1 student student 978 Dec  1 12:41 known_hosts
-rw------- 1 student student 142 Dec  1 12:41 known_hosts.old
```

`id_ed25519` is the private key. Its mode `-rw-------` lets only `student` read it, and `ssh` refuses a private key that others can read. `id_ed25519.pub` is the public key. Anyone may read it, because it cannot be used to log in on its own. The public key is one line of text:

```sh
cat ~/.ssh/id_ed25519.pub
```

```text
ssh-ed25519 AAAAC3NzaC1lZDI1NTE5AAAAIFdVnhU1blu91g84c08cCktRmsTBg80ec0qEQGmexREh student@workstation
```

The line has the key type, the key itself and a comment. The comment is `user@host` of the machine that made the key, and it helps you tell keys apart later.

## Copy the public key to the server

The server keeps the public keys that may log in as a user in `~/.ssh/authorized_keys` of that user, one key per line. `ssh-copy-id` logs in with your password one last time and adds your public key to that file:

```sh
ssh-copy-id ops@10.30.1.20
```

```text
/usr/bin/ssh-copy-id: INFO: Source of key(s) to be installed: "/home/student/.ssh/id_ed25519.pub"
/usr/bin/ssh-copy-id: INFO: attempting to log in with the new key(s), to filter out any that are already installed
/usr/bin/ssh-copy-id: INFO: 1 key(s) remain to be installed -- if you are prompted now it is to install the new keys
ops@10.30.1.20's password:

Number of key(s) added: 1

Now try logging into the machine, with:   "ssh 'ops@10.30.1.20'"
and check to make sure that only the key(s) you wanted were added.
```

Type the password `starport-ops` when it asks.

## Log in with the key

Run a command on `server` again:

```sh
ssh ops@10.30.1.20 hostname
```

```text
server
```

`ssh` asks for no password. It found the private key in its default place, and `sshd` checked that the key matches a line in `authorized_keys`. Look at that file on the server:

```sh
ssh ops@10.30.1.20 'cat ~/.ssh/authorized_keys'
```

```text
ssh-ed25519 AAAAC3NzaC1lZDI1NTE5AAAAIFdVnhU1blu91g84c08cCktRmsTBg80ec0qEQGmexREh student@workstation
```

The quotes make `~` mean the home folder of `ops` on `server`, not the home folder of `student` on `workstation`. The line is exactly your public key. The key and the dates differ on your machine. `ssh-copy-id` also created `~/.ssh` with mode `700` and `authorized_keys` with mode `600` there, so only `ops` can change them; `sshd` ignores the file when other users can write to it.

## Undo

To take the access away, delete your line from `authorized_keys` on the server. Log in with `ssh ops@10.30.1.20`, open the file with `nano ~/.ssh/authorized_keys`, delete the line that ends with `student@workstation`, save, and leave with `exit`. The next login asks for the password again. To remove the key pair itself, run `rm ~/.ssh/id_ed25519 ~/.ssh/id_ed25519.pub` on `workstation`. Keep both for now, because the next page uses them.

> [!NOTE]
> Fedora and RHEL use the same `ssh-keygen`, `ssh-copy-id` and `authorized_keys`. When SELinux is on, a hand-made `~/.ssh` folder can have the wrong security label; `restorecon -R ~/.ssh` fixes it. `ssh-copy-id` sets it right on its own.

> [!TIP]
> **Why this matters for cloud native:** Cloud virtual machines and Kubernetes nodes usually allow only key-based login. You give the cloud provider your public key when you create the machine, and it writes the key into `authorized_keys` at the first boot.

You can now create an Ed25519 key pair with `ssh-keygen`, tell the private and the public key apart, install the public key on a server with `ssh-copy-id`, and log in without a password.

## Common pitfalls

> [!WARNING]
> - Never copy the private key `id_ed25519` to a server or share it. Only the `.pub` file leaves your machine.
> - `ssh-keygen` asks before it overwrites an existing key. Answer `n`, or the old key, and every login it gives, is gone.
> - `sshd` ignores `authorized_keys` when the file or `~/.ssh` can be written by other users. Keep the folder at mode `700` and the file at mode `600`.
> - Paste a public key as one line. A key split over two lines does not work.
