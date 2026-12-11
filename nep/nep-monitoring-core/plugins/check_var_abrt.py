#!/usr/bin/python3 -I
"""
NAME
  check_var_abrt.py - Icinga/NetEye check for ABRT crash reports filling /var

SUMMARY
  ABRT (Automatic Bug Reporting Tool) keeps one directory per crash in
  /var/spool/abrt, core dump included. A service that keeps crashing can
  fill /var with them. This check counts the reports (--mode count) and
  measures the disk space they use (--mode size).

HOW IT WORKS
  /var/spool/abrt is readable by root only, while Icinga runs as 'icinga'.
  Icinga runs the check as root through sudo, allowed by the rule
  /etc/sudoers.d/nep-monitoring-core-var-saturation:
    sudo -n /neteye/shared/monitoring/plugins/check_var_abrt.py --mode count
  The rule cannot restrict the arguments: the check has no option naming a
  file or a directory, so whatever the arguments, it only reads
  /var/spool/abrt. Run by a user other than root, it fails with UNKNOWN
  (permission denied).

MODES
  count   number of report directories in the spool.
          Default thresholds: warning 50, critical 200.
  size    disk space used by the reports, in MB.
          Default thresholds: warning 500, critical 2000.
          This is the space actually allocated on disk (st_blocks), not the
          apparent size: core dumps are often sparse files, a 5 GB core dump
          may use a few KB.

  When /var/spool/abrt does not exist (ABRT not installed on the node) the
  result is OK with value 0 and "(directory missing)": nothing can pile up.
  If the spool cannot be read, the check is UNKNOWN with the reason: it
  never reports a false OK with 0.

THRESHOLDS
  A value >= --critical is CRITICAL, a value >= --warning is WARNING.
  Decimal values are accepted (e.g. -w 750.5 for size).

OUTPUT AND PERFDATA
  OK - 3 ABRT reports in /var/spool/abrt | abrt_reports=3;50;200;0
  WARNING - 779.4 MB used by ABRT reports in /var/spool/abrt | abrt_size_mb=779.40MB;500;2000;0

EXIT CODES
  0 OK, 1 WARNING, 2 CRITICAL, 3 UNKNOWN (also invalid arguments)

FILES (installed by nep-monitoring-core on every NetEye node)
  /neteye/shared/monitoring/plugins/check_var_abrt.py   this script (PluginContribDir)
  /etc/sudoers.d/nep-monitoring-core-var-saturation     lets icinga run it as root

EXAMPLES
  # as Icinga runs it
  runuser -u icinga -- sudo -n /neteye/shared/monitoring/plugins/check_var_abrt.py --mode count
  runuser -u icinga -- sudo -n /neteye/shared/monitoring/plugins/check_var_abrt.py --mode size -w 1000 -c 4000

TROUBLESHOOTING
  UNKNOWN - permission denied: ...       not run as root: is the sudoers rule installed?
                                         sudo -l -U icinga
  sudo: a password is required           the sudoers rule is missing or names another path
"""

import argparse
import os
import sys

OK, WARNING, CRITICAL, UNKNOWN = 0, 1, 2, 3
STATUS_LABEL = {OK: "OK", WARNING: "WARNING", CRITICAL: "CRITICAL", UNKNOWN: "UNKNOWN"}

ABRT_PATH = "/var/spool/abrt"

DEFAULTS = {
    "count": {"warning": 50, "critical": 200},
    "size": {"warning": 500, "critical": 2000},
}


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
    if isinstance(exc, PermissionError):
        return "permission denied: {}".format(exc)
    return "{}: {}".format(type(exc).__name__, exc)


def _raise(exc):
    # By default os.walk ignores errors (e.g. PermissionError) and simply
    # returns no files: without this the check would report a false OK
    # when running without the required permissions.
    raise exc


def count_reports(path):
    return sum(1 for entry in os.scandir(path) if entry.is_dir(follow_symlinks=False))


def size_reports_mb(path):
    """Space actually used on disk (st_blocks), not the apparent size:
    core dumps are often sparse files."""
    total = 0
    for root, _dirs, files in os.walk(path, onerror=_raise):
        for name in files:
            try:
                total += os.lstat(os.path.join(root, name)).st_blocks * 512
            except FileNotFoundError:
                continue  # report removed during the scan
    return total / (1024 * 1024)


def check(mode, warning, critical):
    note = ""
    if not os.path.isdir(ABRT_PATH):
        value, note = (
            0,
            " (directory missing)",
        )  # ABRT not installed: nothing can pile up
    elif mode == "count":
        value = count_reports(ABRT_PATH)
    else:
        value = size_reports_mb(ABRT_PATH)
    if mode == "count":
        unit, label = "", "abrt_reports"
        message = "{} ABRT reports in {}{}".format(value, ABRT_PATH, note)
    else:
        unit, label = "MB", "abrt_size_mb"
        message = "{:.1f} MB used by ABRT reports in {}{}".format(
            value, ABRT_PATH, note
        )
    status = evaluate(value, warning, critical)
    perfdata = "{}={}{};{};{};0".format(
        label,
        fmt(value),
        unit,
        fmt(warning),
        fmt(critical),
    )
    return status, "{} - {} | {}".format(STATUS_LABEL[status], message, perfdata)


class PluginArgumentParser(argparse.ArgumentParser):
    """argparse exits with 2 on syntax errors, which Icinga reads as
    CRITICAL: a configuration error must be UNKNOWN (3)."""

    def error(self, message):
        self.print_usage(sys.stdout)
        print("UNKNOWN - invalid arguments: {} (see --help)".format(message))
        sys.exit(UNKNOWN)


def build_parser():
    parser = PluginArgumentParser(
        prog="check_var_abrt.py",
        description=(
            "Count the ABRT crash reports in /var/spool/abrt and measure the disk space they\n"
            "use. Icinga runs it as root through sudo."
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
        help="what to check: 'count' (reports) or 'size' (MB on disk)",
    )
    parser.add_argument(
        "-w",
        "--warning",
        type=float,
        metavar="N",
        help="WARNING threshold (default count 50, size 500)",
    )
    parser.add_argument(
        "-c",
        "--critical",
        type=float,
        metavar="N",
        help="CRITICAL threshold (default count 200, size 2000)",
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
        status, output = check(args.mode, warning, critical)
    except Exception as exc:
        print("UNKNOWN - {}".format(describe_error(exc)))
        return UNKNOWN
    print(output)
    return status


if __name__ == "__main__":
    sys.exit(main())
