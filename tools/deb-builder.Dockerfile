# Build environment for m0n0's .deb packages.
FROM ubuntu:24.04
ENV DEBIAN_FRONTEND=noninteractive
RUN apt-get update \
 && apt-get install -y --no-install-recommends build-essential debhelper devscripts lintian fakeroot \
 && rm -rf /var/lib/apt/lists/*
WORKDIR /build
