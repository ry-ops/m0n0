FROM ubuntu:24.04
ENV DEBIAN_FRONTEND=noninteractive
RUN apt-get update \
 && apt-get install -y --no-install-recommends openssh-server sudo git procps ca-certificates less nano \
 && rm -rf /var/lib/apt/lists/* \
 && mkdir -p /run/sshd \
 && useradd -m -s /bin/bash user \
 && echo 'user:m0n0' | chpasswd \
 && adduser user sudo \
 && sed -i 's/^#\?PrintLastLog.*/PrintLastLog no/' /etc/ssh/sshd_config
# Prototype only: silence stock MOTD parts. The real .deb will do this reversibly.
RUN chmod -x /etc/update-motd.d/00-header /etc/update-motd.d/10-help-text /etc/update-motd.d/50-motd-news /etc/update-motd.d/60-unminimize \
 && rm -f /etc/legal
COPY rootfs/ /
RUN mkdir -p /etc/m0n0 && chmod +x /etc/update-motd.d/05-m0n0 /usr/bin/m0n0-palette /usr/lib/m0n0/m0n0-refresh-updates \
 && echo '[ -r /etc/profile.d/m0n0-prompt.sh ] && . /etc/profile.d/m0n0-prompt.sh' >> /etc/bash.bashrc \
 && apt-get update -qq
EXPOSE 22
CMD ["/usr/sbin/sshd","-D","-e"]
