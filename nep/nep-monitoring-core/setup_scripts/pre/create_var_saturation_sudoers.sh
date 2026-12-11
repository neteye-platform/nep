#!/usr/bin/env bash

# Load and test arguments from command line
NEP_STAGE_DIR=/usr/share/neteye/nep/
SETUP_LIBRARY=${NEP_STAGE_DIR}/setup/library
. ${SETUP_LIBRARY}/setup_scripts/get_arguments_from_command_line.sh


##########################################
## Script main code: add your code here ##
##########################################
# The /var saturation checks (check_var_abrt.py, check_var_mail.py,
# check_var_cron.py) read files that only root can read: Icinga runs them
# as root through sudo. sudo is installed by create_monitoring_user.sh,
# which runs before this script (scripts run in alphabetical order).
SUDOERS_FILE=/etc/sudoers.d/nep-monitoring-core-var-saturation
PLUGIN_DIR=/neteye/shared/monitoring/plugins

function add_sudoers() {
    if ! command -v visudo >/dev/null; then
        echo "[!] sudo is not installed: cannot create ${SUDOERS_FILE}"
        exit 1
    fi

    # Rewritten at every install and update, so that changes reach the nodes
    tmp=$(mktemp)
    cat << EOF > "$tmp"
# Managed by nep-monitoring-core: local changes are overwritten at the next update.
# The scripts have no option naming a file: any argument is safe through sudo.
Cmnd_Alias NX_VAR_SATURATION = ${PLUGIN_DIR}/check_var_abrt.py, \\
                               ${PLUGIN_DIR}/check_var_mail.py, \\
                               ${PLUGIN_DIR}/check_var_cron.py
icinga ALL = (root) NOPASSWD: NX_VAR_SATURATION
EOF

    # A broken file in /etc/sudoers.d breaks sudo for everyone: validate first
    if ! visudo -cqf "$tmp"; then
        echo "[!] Invalid sudoers rule, ${SUDOERS_FILE} not changed"
        rm -f "$tmp"
        exit 1
    fi
    install -m 0440 -o root -g root "$tmp" "$SUDOERS_FILE"
    rm -f "$tmp"
    echo "Sudoers rule for the /var saturation checks written to ${SUDOERS_FILE}"
}

if [[ $neteye_deployment == 'single_node' ]]; then
    add_sudoers
    exit 0
fi
if [[ $neteye_deployment == 'cluster' ]]; then
    if [[ $neteye_node_type == 'node' ]]; then
        add_sudoers
        exit 0
    fi
    if [[ $neteye_node_type == 'elastic_only' ]]; then
        exit 0
    fi
    if [[ $neteye_node_type == 'voting_only' ]]; then
        add_sudoers
        exit 0
    fi
fi
if [[ $neteye_deployment == 'satellite' ]]; then
    add_sudoers
    exit 0
fi


# This point should never be reached!
# Ensure all possible execution branches are managed.
echo '[!] Fatal: You should not see me!'
exit 255
