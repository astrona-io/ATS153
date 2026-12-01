# Starting Environment

The lab VM runs Ubuntu 24.04 with `apt` 2.8. The folder `/srv/lab-repo` is a local package repository: it holds the packages `starport-beacon` 1.2.0, `starport-chronometer` 2.1.0 and `starport-legacy` 0.9.0, and the index files `Packages` and `Release`. No file in `/etc/apt/sources.list.d/` names this repository yet. `starport-chronometer` and `starport-legacy` are installed; `starport-beacon` is not. The workspace `~/packages-153-010-01-01` is empty.

Add the repository, install and purge packages, and find the package that owns a file.
