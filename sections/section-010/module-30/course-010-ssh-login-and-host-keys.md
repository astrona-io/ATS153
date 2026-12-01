# SSH Login And Host Keys

To work on a server, you need a shell on it. You cannot sit in front of most servers, and many have no screen at all. SSH (Secure Shell) gives you a shell on another host over the network. It encrypts the connection, so nobody on the network can read your password or your commands. This page logs in to `server` with a password and explains the question that `ssh` asks the first time.

## Client and server

SSH has two programs. The client `ssh` runs on your machine and opens the connection. The server `sshd` (SSH daemon, a program that runs in the background) runs on the remote host and listens on TCP port 22. On Ubuntu, `sshd` belongs to the service `ssh`, and it runs on `server` already.

Start `bash` on `workstation` and look at your SSH folder. `~/.ssh` holds the keys and settings of the SSH client:

```sh
bash
ls -la ~/.ssh
```

```text
total 12
drwx------ 2 student student 4096 Dec  1 12:41 .
drwxr-x--- 6 student student 4096 Dec  1 12:39 ..
-rw------- 1 student student  113 Dec  1 12:03 authorized_keys
```

The folder has the mode `drwx------`: only `student` can read it. `authorized_keys` lets the playground itself open your terminal; leave it alone. The dates differ on your machine.

## Log in with a password

`ssh` takes the user and the host as `user@host`. Log in as `ops` on `server`:

```sh
ssh ops@10.30.1.20
```

```text
The authenticity of host '10.30.1.20 (10.30.1.20)' can't be established.
ED25519 key fingerprint is SHA256:GMxOdtMT2O25Rc+/g+yh8vxY8JFBm+zSvq05/WBbfEA.
This key is not known by any other names.
Are you sure you want to continue connecting (yes/no/[fingerprint])?
```

`ssh` stops and asks a question before it sends your password. The next section explains it. Type `yes` and press Enter. `ssh` then asks for the password of `ops`; type `starport-ops`, which does not show on the screen:

```text
Warning: Permanently added '10.30.1.20' (ED25519) to the list of known hosts.
ops@10.30.1.20's password:
Welcome to Ubuntu 24.04.5 LTS (GNU/Linux 6.8.0-149-generic aarch64)
ops@server:~$
```

The output is shortened: the welcome text of the server is longer. The prompt now shows `ops@server`. Every command you type runs on `server` until you leave. Check it, and then leave with `exit`:

```sh
hostname
exit
```

```text
server
logout
Connection to 10.30.1.20 closed.
```

You are back on `workstation`.

## The host key

Every SSH server has a key pair of its own, the host key. The diagram shows how the client uses it.

![Diagram: the server sends its public host key, the user compares the fingerprint and answers yes, and ssh saves the key in known_hosts for later logins](images/ssh-host-key.svg)

The fingerprint is a short checksum of the public host key. On the first connection, `ssh` cannot know whether `10.30.1.20` is really your server or another machine that pretends to be it. You check by comparing the fingerprint with the one the server administrator gives you. The administrator reads it on the server itself with `ssh-keygen -l`, which only reads the file. Try it: log in again with `ssh ops@10.30.1.20`, run this command on `server`, and then leave with `exit`:

```sh
ssh-keygen -l -f /etc/ssh/ssh_host_ed25519_key.pub
```

```text
256 SHA256:GMxOdtMT2O25Rc+/g+yh8vxY8JFBm+zSvq05/WBbfEA root@server (ED25519)
```

The fingerprint is the same as the one `ssh` showed, so the answer `yes` was safe. Every server creates its own host key, so the fingerprint differs on your machine.

## known_hosts

After `yes`, `ssh` saves the public host key in `~/.ssh/known_hosts`. On every later login it compares the key with that file, and it asks no question while the key stays the same. `ssh-keygen -F` finds the lines for a host:

```sh
ssh-keygen -F 10.30.1.20
```

```text
# Host 10.30.1.20 found: line 1 
|1|UrpTR2bAWc/mJFlfiZku2moJ5gw=|dth3YbaxVw7ekDU8ptmnjpSNhP8= ssh-ed25519 AAAAC3NzaC1lZDI1NTE5AAAAIK/fFHnoP1ke7Rv+XEKRSjBRP25d3j6CuXeQkf68Eeop
```

The output is shortened: the server also sent an RSA key and an ECDSA key, on lines 2 and 3. Ubuntu stores the host name as a hash (the part that starts with `|1|`), so the file does not list the hosts you visit.

`ssh` can also run one command on the server and come back at once. Put the command after the host:

```sh
ssh ops@10.30.1.20 hostname
```

```text
ops@10.30.1.20's password:
server
```

This time `ssh` asks no question about the host key, only for the password.

## Undo

`ssh-keygen -R` removes the saved keys of a host from `known_hosts` and keeps a copy of the old file:

```sh
ssh-keygen -R 10.30.1.20
```

```text
# Host 10.30.1.20 found: line 1
# Host 10.30.1.20 found: line 2
# Host 10.30.1.20 found: line 3
/home/student/.ssh/known_hosts updated.
Original contents retained as /home/student/.ssh/known_hosts.old
```

The next login asks the host key question again. Log in once more and answer `yes`, because the next page needs the saved key.

> [!NOTE]
> Fedora and RHEL use the same OpenSSH client and server. The service is called `sshd` there (`systemctl status sshd`), and the package of the server is `openssh-server`, which you install with `sudo dnf install openssh-server`.

> [!TIP]
> **Why this matters for Cloud Native:** You reach the nodes of a Kubernetes cluster with SSH when `kubectl` is not enough, for example to read the kubelet log with `journalctl`. Cloud providers show the host key fingerprint of a new virtual machine in its console output, so you can check it on the first login.

You now know that `ssh` is the client and `sshd` the server, how to log in with `ssh user@host` and run one command on a host, why `ssh` asks about the host key, and how `~/.ssh/known_hosts` remembers it.

## Common pitfalls

> [!WARNING]
> - Do not answer `yes` without a reason. Compare the fingerprint when the server matters.
> - `WARNING: REMOTE HOST IDENTIFICATION HAS CHANGED!` means the host key differs from the one in `known_hosts`. The server may have been rebuilt, or another machine answers. Ask the administrator before you remove the old key with `ssh-keygen -R`.
> - `ssh: connect to host 10.30.1.99 port 22: Connection timed out` means no host answered at that address. Check the address and the network.
> - `Permission denied (publickey,password).` means the login failed. Check the user name and the password.
