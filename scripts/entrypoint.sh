#!/usr/bin/env bash

############################################################################
#
#    Agno Container Entrypoint
#
############################################################################

set -euo pipefail

# Colors
ORANGE='\033[38;5;208m'
DIM='\033[2m'
BOLD='\033[1m'
NC='\033[0m'

echo ""
echo -e "${ORANGE}"
cat << 'BANNER'
     █████╗  ██████╗ ███╗   ██╗ ██████╗
    ██╔══██╗██╔════╝ ████╗  ██║██╔═══██╗
    ███████║██║  ███╗██╔██╗ ██║██║   ██║
    ██╔══██║██║   ██║██║╚██╗██║██║   ██║
    ██║  ██║╚██████╔╝██║ ╚████║╚██████╔╝
    ╚═╝  ╚═╝ ╚═════╝ ╚═╝  ╚═══╝ ╚═════╝
BANNER
echo -e "${NC}"

if [[ "${WAIT_FOR_DB:-}" = true || "${WAIT_FOR_DB:-}" = True ]]; then
    echo -e "    ${DIM}Waiting for database at ${DB_HOST}:${DB_PORT}...${NC}"
    dockerize -wait "tcp://${DB_HOST}:${DB_PORT}" -timeout 300s
    echo -e "    ${BOLD}Database ready.${NC}"
    echo ""
fi

# `$*` for the echo, `"$@"` for the exec — the echo wants one display string,
# and only "$@" keeps an argument that contains spaces a single argument.
echo -e "    ${DIM}> $*${NC}"
echo ""
exec "$@"
