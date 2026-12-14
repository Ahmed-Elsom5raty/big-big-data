FROM apache/hadoop:3.4.1

USER root

RUN cat > /etc/yum.repos.d/CentOS-Base.repo <<'REPO'
[base]
name=CentOS-7.6.1810 - Base
baseurl=https://vault.centos.org/7.6.1810/os/$basearch/
enabled=1
gpgcheck=0

[updates]
name=CentOS-7.6.1810 - Updates
baseurl=https://vault.centos.org/7.6.1810/updates/$basearch/
enabled=1
gpgcheck=0

[extras]
name=CentOS-7.6.1810 - Extras
baseurl=https://vault.centos.org/7.6.1810/extras/$basearch/
enabled=1
gpgcheck=0
REPO

RUN cat > /etc/yum.repos.d/epel.repo <<'REPO'
[epel]
name=EPEL 7 Archive
baseurl=https://archives.fedoraproject.org/pub/archive/epel/7/$basearch/
enabled=1
gpgcheck=0
REPO

RUN yum clean all \
    && yum makecache fast \
    && yum install -y python34 \
    && yum clean all

RUN python3.4 --version
