#!/usr/bin/python3 -I
"""
NAME
  check_var_mail.py - Icinga/NetEye check for undelivered mail filling /var

SUMMARY
  Mail that cannot be delivered or that nobody reads accumulates in /var:
  in the Postfix queue (/var/spool/postfix) and in the local mailboxes
  (/var/spool/mail/<user>). Typical sources are cron jobs and ABRT
  notifications. This check measures both (--mode postfix-queue and
  --mode mailbox).

HOW IT WORKS
  The Postfix queue and the mailboxes are readable by root only (or by
  their owner), while Icinga runs as 'icinga'. Icinga runs the check as
  root through sudo, allowed by the rule
  /etc/sudoers.d/nep-monitoring-core-var-saturation:
    sudo -n /neteye/shared/monitoring/plugins/check_var_mail.py --mode mailbox --user nobody
  The rule cannot restrict the arguments: the check has no option naming a
  file or a directory, --user accepts only a user name, and the mailbox is
  read only when it is a regular file (never through a symlink). Run by a
  user other than root, the check fails with UNKNOWN (permission denied).

MODES
  postfix-queue   undelivered messages in the Postfix queue, summed over the
                  queues maildrop, incoming, active, deferred and hold.
                  Default thresholds: warning 100, critical 500.
                  All the queues are counted, not only 'deferred':
                   - on every delivery retry Postfix moves the messages from
                     deferred to active (for tens of seconds when DNS does not
                     answer): counting deferred only would give 0 exactly
                     while the queue is full;
                   - while Postfix is stopped, sendmail (used by cron) leaves
                     the messages in maildrop, where they pile up.
                  The perfdata also reports each queue and the disk space.
  mailbox         messages in the local mbox of --user (default 'nobody'),
                  in /var/spool/mail or /var/mail.
                  Default thresholds: warning 500, critical 2000.
                  Messages are counted by their 'From ' separator lines,
                  streaming the file (fast and light even on GB mailboxes).
                  A user without a mailbox has 0 messages.

  When /var/spool/postfix does not exist (Postfix not installed) the result
  is OK with value 0 and "(directory missing)". If a queue or a mailbox
  cannot be read, the check is UNKNOWN with the reason: it never reports a
  false OK with 0.

THRESHOLDS
  A value >= --critical is CRITICAL, a value >= --warning is WARNING.

OUTPUT AND PERFDATA
  WARNING - 120 undelivered messages in the Postfix queue, 0.5 MB (maildrop 0, incoming 0,
    active 0, deferred 120, hold 0) | postfix_queue=120;100;500;0 postfix_maildrop=0;;;0 ...
    postfix_queue_size_mb=0.47MB;;;0
  OK - 12 messages in the local mailbox of 'nobody' (0.1 MB) | mail_queue_nobody=12;500;2000;0
    mail_queue_nobody_size_mb=0.05MB;;;0

EXIT CODES
  0 OK, 1 WARNING, 2 CRITICAL, 3 UNKNOWN (also invalid arguments)

FILES (installed by nep-monitoring-core on every NetEye node)
  /neteye/shared/monitoring/plugins/check_var_mail.py   this script (PluginContribDir)
  /etc/sudoers.d/nep-monitoring-core-var-saturation     lets icinga run it as root

EXAMPLES
  # as Icinga runs it
  runuser -u icinga -- sudo -n /neteye/shared/monitoring/plugins/check_var_mail.py --mode postfix-queue
  runuser -u icinga -- sudo -n /neteye/shared/monitoring/plugins/check_var_mail.py --mode mailbox --user root -w 100 -c 1000

NOTES (NetEye 4.50, RHEL 8.10)
  - procmail cannot create /var/spool/mail/nobody: mail addressed to nobody
    stays deferred in the Postfix queue instead of reaching the mailbox,
    so it shows up in --mode postfix-queue.
  - Postfix is disabled by default: mail sent by cron stays in maildrop.

TROUBLESHOOTING
  UNKNOWN - permission denied: ...       not run as root: is the sudoers rule installed?
                                         sudo -l -U icinga
  sudo: a password is required           the sudoers rule is missing or names another path
"""

import argparse
import os
import re
import stat
import sys

OK, WARNING, CRITICAL, UNKNOWN = 0, 1, 2, 3
STATUS_LABEL = {OK: "OK", WARNING: "WARNING", CRITICAL: "CRITICAL", UNKNOWN: "UNKNOWN"}

POSTFIX_QUEUE_PATH = "/var/spool/postfix"
# queues holding messages not delivered yet (see "MODES" in the manual)
POSTFIX_QUEUES = ("maildrop", "incoming", "active", "deferred", "hold")
MAIL_DIRS = ("/var/spool/mail", "/var/mail")
DEFAULT_USER = "nobody"
# no '/' and no leading '.': the name cannot leave the mail directories
USER_RE = re.compile(r"[A-Za-z0-9_][A-Za-z0-9_.-]*")

DEFAULTS = {
    "postfix-queue": {"warning": 100, "critical": 500},
    "mailbox": {"warning": 500, "critical": 2000},
}


class CheckError(Exception):
    """Error that turns the result into UNKNOWN."""


def fmt(number):
    """Number for perfdata: integer when it has no decimals (50, not 50.0)."""
    if float(number).is_integer():
        return str(int(number))
    return "{:.2f}".format(number)


def evaluate(value, warning, critical):
    if value >= critical:
        return CRITICAL
    if value >= warning:
        return WARNING
    return OK


def describe_error(exc):
    if isinstance(exc, CheckError):
        return str(exc)
    if isinstance(exc, PermissionError):
        return "permission denied: {}".format(exc)
    return "{}: {}".format(type(exc).__name__, exc)


def _raise(exc):
    # By default os.walk ignores errors (e.g. PermissionError) and simply
    # returns no files: without this the check would report a false OK
    # when running without the required permissions.
    raise exc


def postfix_queue_stats():
    """Messages per queue and disk space (MB) used by the Postfix queue."""
    queues, size = {}, 0
    for queue in POSTFIX_QUEUES:
        queue_path = os.path.join(POSTFIX_QUEUE_PATH, queue)
        count = 0
        if os.path.isdir(queue_path):
            for root, _dirs, files in os.walk(queue_path, onerror=_raise):
                count += len(files)
                for name in files:
                    try:
                        size += os.lstat(os.path.join(root, name)).st_blocks * 512
                    except FileNotFoundError:
                        continue  # message delivered/moved during the scan
        queues[queue] = count
    return queues, size / (1024 * 1024)


def mailbox_stats(user):
    """(messages, MB) of the mbox of user, (0, 0.0) when there is none.
    The name comes from an argument passed through sudo: the file is opened
    without following a symlink and read only when it is a regular file.
    Messages are counted by their 'From ' separator lines, streaming:
    mailbox.mbox would build the whole index in memory (slow and heavy
    exactly when the mailbox is several GB)."""
    for directory in MAIL_DIRS:
        path = os.path.join(directory, user)
        try:
            fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
        except FileNotFoundError:
            continue
        except OSError:
            if os.path.islink(path):
                raise CheckError("{} is a symlink: not read".format(path))
            raise
        st = os.fstat(fd)
        if not stat.S_ISREG(st.st_mode):
            os.close(fd)
            raise CheckError("{} is not a regular file: not read".format(path))
        with os.fdopen(fd, "rb") as fh:
            count = sum(1 for line in fh if line.startswith(b"From "))
        return count, st.st_size / (1024 * 1024)
    return 0, 0.0  # no mailbox for the user: no mail piled up


def check(mode, user, warning, critical):
    if mode == "postfix-queue":
        note = ""
        if os.path.isdir(POSTFIX_QUEUE_PATH):
            queues, size_mb = postfix_queue_stats()
        else:  # Postfix not installed
            queues, size_mb, note = (
                {q: 0 for q in POSTFIX_QUEUES},
                0.0,
                " (directory missing)",
            )
        value, label = sum(queues.values()), "postfix_queue"
        message = (
            "{} undelivered messages in the Postfix queue, {:.1f} MB ({}){}".format(
                value,
                size_mb,
                ", ".join("{} {}".format(q, queues[q]) for q in POSTFIX_QUEUES),
                note,
            )
        )
        extra = "".join(
            " postfix_{}={};;;0".format(q, queues[q]) for q in POSTFIX_QUEUES
        )
        extra += " postfix_queue_size_mb={}MB;;;0".format(fmt(size_mb))
    else:  # mailbox
        value, size_mb = mailbox_stats(user)
        label = "mail_queue_{}".format(user)  # USER_RE: already a valid perfdata label
        message = "{} messages in the local mailbox of '{}' ({:.1f} MB)".format(
            value,
            user,
            size_mb,
        )
        extra = " {}_size_mb={}MB;;;0".format(label, fmt(size_mb))
    status = evaluate(value, warning, critical)
    perfdata = "{}={};{};{};0{}".format(
        label,
        fmt(value),
        fmt(warning),
        fmt(critical),
        extra,
    )
    return status, "{} - {} | {}".format(STATUS_LABEL[status], message, perfdata)


def user_name(value):
    if not USER_RE.fullmatch(value):
        raise argparse.ArgumentTypeError("invalid user name '{}'".format(value))
    return value


class PluginArgumentParser(argparse.ArgumentParser):
    """argparse exits with 2 on syntax errors, which Icinga reads as
    CRITICAL: a configuration error must be UNKNOWN (3)."""

    def error(self, message):
        self.print_usage(sys.stdout)
        print("UNKNOWN - invalid arguments: {} (see --help)".format(message))
        sys.exit(UNKNOWN)


def build_parser():
    parser = PluginArgumentParser(
        prog="check_var_mail.py",
        description=(
            "Measure the undelivered mail in the Postfix queue and the messages piled up in\n"
            "a local mailbox. Icinga runs it as root through sudo."
        ),
        epilog=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument(
        "-m",
        "--mode",
        required=True,
        choices=sorted(DEFAULTS),
        metavar="MODE",
        help="what to check: 'postfix-queue' or 'mailbox'",
    )
    parser.add_argument(
        "-u",
        "--user",
        type=user_name,
        default=DEFAULT_USER,
        help="mailbox owner, --mode mailbox (default {})".format(DEFAULT_USER),
    )
    parser.add_argument(
        "-w",
        "--warning",
        type=float,
        metavar="N",
        help="WARNING threshold (default postfix-queue 100, mailbox 500)",
    )
    parser.add_argument(
        "-c",
        "--critical",
        type=float,
        metavar="N",
        help="CRITICAL threshold (default postfix-queue 500, mailbox 2000)",
    )
    return parser


def main(argv=None):
    args = build_parser().parse_args(argv)
    warning = (
        args.warning if args.warning is not None else DEFAULTS[args.mode]["warning"]
    )
    critical = (
        args.critical if args.critical is not None else DEFAULTS[args.mode]["critical"]
    )
    try:
        status, output = check(args.mode, args.user, warning, critical)
    except Exception as exc:
        print("UNKNOWN - {}".format(describe_error(exc)))
        return UNKNOWN
    print(output)
    return status


if __name__ == "__main__":
    sys.exit(main())
