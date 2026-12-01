# Welcome To The Course

Welcome, and thank you for joining. This course shows three jobs that come up on every Linux server: installing and removing software with `apt`, adding a new disk with a partition, a file system and a mount, and working on another machine over the network with SSH. You will run every command yourself on a practice machine, and you will see the real output of each one.

This page tells you who the course is for, what you will be able to do, and how the course works. Read it once before you start. It takes about five minutes.

## Who this course is for

This course is for people who are new to Linux. You do not need to be a programmer or a system administrator. You only need to know how to use a web browser and a keyboard. The course explains every Linux term the first time it appears.

The course is part of the Linux Fundamentals track. At the end of the whole track, you can work in a Linux shell, manage files, users and permissions, read logs, control processes and services, install software and log in to other machines. These are the skills you need before you learn containers and Kubernetes.

## What you will be able to do

When you finish this course, you will be able to:

- Explain what a package and a repository are, and install, remove and purge packages with `apt`.
- Ask `dpkg` which packages are installed, which files a package installed and which package owns a file.
- Partition a new disk with `parted`, create an ext4 file system, mount it and mount it at every boot with `/etc/fstab`.
- Log in to another host with `ssh`, check its host key, log in with a key pair and copy files with `scp`.

## Words you will see

A few words come back on almost every page. The course uses the real Linux terms, because these are the words you meet in command output, in the manual pages and in other people's guides.

- **Package:** a file that holds a program, its settings and a list of the other packages it needs. On Ubuntu, packages end in `.deb`.
- **Repository:** a server or folder that offers packages, together with a list of what it holds.
- **File system:** the structure on a disk that records the names of files and folders, their owners and where their data lies.
- **SSH:** Secure Shell, a protocol that gives you an encrypted shell on another host over the network.

Each module defines the other terms it needs when they first appear.

## The examples

The examples use practice machines logged in as the user `student`. The packages, disks and hosts have short, made-up names such as `starport-beacon`, the disk `cargo-disk` and the server alias `depot`, and a second user, `ops`, lives on the SSH server. The names have no technical meaning. They are just easy to tell apart in a command or in its output.

In a lab, the work folder gets a number at the end, for example `packages-153-010-01-01`, so that each lab has its own folder.

## How the course is laid out

The course has one section with a short introduction and a few modules. Each module covers one topic. A module has four kinds of pages. The landing page lists the goals, what you should know first and the order of the parts. The parts do the real teaching, one idea per part. A graded lab comes right after the part it practises. The summary page closes the module and repeats the key ideas.

Each module comes with a playground. A playground is a private, ungraded practice machine that runs on your computer. It is a small Linux virtual machine (a complete computer simulated by a program on your real computer) running Ubuntu 24.04. You use it to follow the hands-on steps in the parts. Labs run in their own separate machine, so you can try things in the playground without any risk to your lab score.

## How to read a page

Each part reads like a short chapter of a book. It opens with the problem it solves, explains how Linux handles it, and then shows it on the playground. You run each command yourself and compare your output with the output on the page. Allow about 15 minutes per part, including the hands-on steps.

The commands on the pages are for Ubuntu, which belongs to the Debian family of distributions. Where Fedora or Red Hat Enterprise Linux (RHEL) work differently, a short note shows the command for them.

Each part ends with a "Common pitfalls" box. It lists the mistakes people make most often with that topic. Read it carefully, because the labs check exactly these details.

When you reach a lab, try to solve the task on your own first. The task says what you start with, what to do and how you know you are done. The platform checks your work when you submit. Open the solution only when you are done or truly stuck.

Ready? The next page shows you how to set up your machine for the course.
