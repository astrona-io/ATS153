# Summary

A package is one file that holds a program, its files and its control data: the name, the version, the architecture and the packages it needs. On Ubuntu, package files end in `.deb`. A repository is a collection of packages with an index. `dpkg` unpacks packages and keeps a database of their files, and `apt` is the package manager that finds packages in repositories and asks `dpkg` to install them.

`apt` reads its repositories from the files in `/etc/apt/sources.list.d/`. A one-line entry such as `deb [trusted=yes] file:/srv/lab-repo ./` names a repository. `apt update` downloads the index of every repository into the package lists; nothing new can be found before it runs. `apt search`, `apt show` and `apt policy` read those lists, and `apt policy` shows the installed version and the candidate that `apt install` would choose.

`sudo apt install` installs a package and everything it needs. `dpkg -l` shows the state of a package (`ii` means installed), `dpkg -L` lists its files and `dpkg -S` names the package that owns a file. `apt remove` removes the program and keeps the configuration files, which leaves the state `rc`. `apt purge` removes the configuration files too.

- `/etc/apt/sources.list.d/`: the list of repositories.
- `sudo apt update`: refresh the package lists.
- `sudo apt install`, `sudo apt remove`, `sudo apt purge`: change the installed packages.
- `dpkg -l`, `dpkg -L`, `dpkg -S`: ask about installed packages and their files.

<!-- astrona:playground:destroy -->
