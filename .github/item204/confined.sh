#!/bin/bash
# confined.sh [--open] [NAME=value ...] command...
# Runs a command with a short, fixed environment, confined to loopback.
# --open: the same environment without the confinement (for setup only).
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
java="${JAVA_HOME_17_arm64:-${JAVA_HOME_17_X64:-/usr}}"
wrap=(sandbox-exec -f "$here/loopback.sb")
if [[ ${1:-} == --open ]]; then wrap=(); shift; fi
flutter="$RUNNER_TEMP/flutter/bin"
exec env -i \
  HOME="$HOME" USER="$USER" LOGNAME="$USER" SHELL=/bin/bash TMPDIR="$TMPDIR" \
  LANG=en_US.UTF-8 CI=true RUNNER_TEMP="$RUNNER_TEMP" \
  ANDROID_HOME="${ANDROID_HOME:-}" JAVA_HOME="$java" \
  FLUTTER_SUPPRESS_ANALYTICS=true DART_SUPPRESS_ANALYTICS=true \
  PATH="$flutter/cache/dart-sdk/bin:$flutter:$java/bin:/opt/homebrew/bin:/usr/local/bin:/usr/bin:/bin:/usr/sbin:/sbin" \
  ${wrap[@]+"${wrap[@]}"} /usr/bin/env "$@"
