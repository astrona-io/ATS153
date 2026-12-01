# Remote Access With SSH

Most servers have no screen and no keyboard. You work on them from your own computer over the network, and the standard tool for that is SSH (Secure Shell). SSH encrypts everything it sends, checks that you reach the right server, and lets you log in with a key instead of a password.

This module connects two virtual machines. You log in from one to the other with a password, check the host key of the server, create a key pair and log in with it, and then give the server a short name in the SSH client configuration and copy files with `scp`.

## What you will learn

After this module, you can:

- log in to another host with `ssh` and run one command on it;
- check the host key of a server and manage `~/.ssh/known_hosts`;
- create a key pair with `ssh-keygen` and install the public key with `ssh-copy-id`;
- give a host a short name in `~/.ssh/config`;
- copy files between hosts with `scp`.

## How the module is laid out

**SSH Login And Host Keys** logs in with a password and explains the host key check. **Key-Based Login** creates a key pair and logs in without a password. **SSH Client Configuration** adds a short name for the server and copies files with `scp`. A lab follows it, and a short summary and a knowledge check close the module.

## Before you start

You should be able to open a terminal, start `bash`, move between folders with `cd` and edit a file with `nano`. You should know that `~` is the home folder of the user, and that `ls -l` shows the owner and the permissions of a file.

## Your playground

Your playground has two Ubuntu 24.04 virtual machines on a private network. The terminal opens on `workstation` (address `10.30.1.10`), where you are logged in as the user `student`. The second machine is `server` (address `10.30.1.20`). It has the user `ops` with the password `starport-ops`, and its SSH server accepts passwords.

Start your playground now and keep it running while you read:

<!-- astrona:playground -->
