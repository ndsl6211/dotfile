#!/bin/bash

# ABOUTME: Installs the AeroSpace configuration as a symlink.

set -e

REPLACE=false
while [[ $# -gt 0 ]]; do
    case $1 in
        -r|--replace)
            REPLACE=true
            shift
            ;;
        -h|--help)
            echo "Usage: $0 [-r|--replace] [-h|--help]"
            echo "  -r, --replace    Replace existing configuration at the target path"
            echo "  -h, --help       Show this help message"
            exit 0
            ;;
        *)
            echo "Unknown option: $1" >&2
            exit 1
            ;;
    esac
done

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
DOTFILE_ROOT="$(dirname "$SCRIPT_DIR")"
AEROSPACE_SRC_FILE="$DOTFILE_ROOT/aerospace/aerospace.toml"
AEROSPACE_TARGET_DIR="${XDG_CONFIG_HOME:-$HOME/.config}/aerospace"
AEROSPACE_TARGET_FILE="$AEROSPACE_TARGET_DIR/aerospace.toml"
AEROSPACE_HOME_FILE="$HOME/.aerospace.toml"

if [[ ! -f "$AEROSPACE_SRC_FILE" ]]; then
    echo "AeroSpace configuration not found: $AEROSPACE_SRC_FILE" >&2
    exit 1
fi

if [[ -e "$AEROSPACE_HOME_FILE" || -L "$AEROSPACE_HOME_FILE" ]]; then
    echo "Move $AEROSPACE_HOME_FILE before installing to avoid two AeroSpace configs." >&2
    exit 1
fi

if [[ -L "$AEROSPACE_TARGET_FILE" && "$(readlink "$AEROSPACE_TARGET_FILE")" == "$AEROSPACE_SRC_FILE" ]]; then
    echo "AeroSpace configuration is already linked: $AEROSPACE_TARGET_FILE"
    exit 0
fi

if [[ -e "$AEROSPACE_TARGET_FILE" || -L "$AEROSPACE_TARGET_FILE" ]]; then
    if [[ "$REPLACE" == false ]]; then
        echo "Skipping existing configuration: $AEROSPACE_TARGET_FILE (use --replace to overwrite)"
        exit 0
    fi
    if [[ -d "$AEROSPACE_TARGET_FILE" && ! -L "$AEROSPACE_TARGET_FILE" ]]; then
        echo "Cannot replace a directory: $AEROSPACE_TARGET_FILE" >&2
        exit 1
    fi
fi

mkdir -p "$AEROSPACE_TARGET_DIR"
if [[ "$REPLACE" == true ]]; then
    ln -sfn "$AEROSPACE_SRC_FILE" "$AEROSPACE_TARGET_FILE"
else
    ln -sn "$AEROSPACE_SRC_FILE" "$AEROSPACE_TARGET_FILE"
fi
echo "Linked AeroSpace configuration: $AEROSPACE_TARGET_FILE -> $AEROSPACE_SRC_FILE"
