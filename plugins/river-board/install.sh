#!/bin/sh
# River Board has moved to https://github.com/roy651/river-board. This hands over to its installer there, with all options:
#
#   curl -fsSL https://raw.githubusercontent.com/roy651/river-board/main/install.sh | sh

set -eu

new=${RIVER_BOARD_INSTALLER:-https://raw.githubusercontent.com/roy651/river-board/main/install.sh}

main() {
  script=$(curl -fsSL --connect-timeout 15 --max-time 60 "$new") || {
    echo "River Board could not be fetched from $new. Check the connection, then run this line again." >&2
    exit 1
  }
  case $script in
    "#!/bin/sh"*) printf '%s\n' "$script" | sh -s -- "$@" ;;
    *)
      echo "What came from $new is not River Board's installer: a proxy or a sign-in page may stand in between. Try again later." >&2
      exit 1
      ;;
  esac
}

# A download that breaks off runs nothing: the shell reads to the closing brace first.
{ main "$@"; }
