# m0n0 lab: Ubuntu 24.04 over SSH with the real m0n0-server package installed.
# Build with lab/run.sh, which builds the .deb first.
FROM ubuntu:24.04
ENV DEBIAN_FRONTEND=noninteractive
RUN apt-get update \
 && apt-get install -y --no-install-recommends openssh-server sudo git procps ca-certificates less nano \
 && mkdir -p /run/sshd \
 && useradd -m -s /bin/bash user \
 && echo 'user:m0n0' | chpasswd \
 && adduser user sudo \
 && sed -i 's/^#\?PrintLastLog.*/PrintLastLog no/' /etc/ssh/sshd_config
COPY m0n0-server.deb /tmp/
RUN apt-get install -y /tmp/m0n0-server.deb && rm /tmp/m0n0-server.deb
EXPOSE 22
CMD ["/usr/sbin/sshd","-D","-e"]
