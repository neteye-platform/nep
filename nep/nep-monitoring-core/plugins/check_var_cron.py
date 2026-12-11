#!/usr/bin/python3 -I
"""
NAME
  check_var_cron.py - Icinga/NetEye check for cron jobs whose output is mailed

SUMMARY
  cron mails whatever a job prints. On nodes where nobody reads that mail it
  piles up in the Postfix queue or in local mailboxes until /var is full.
  This check finds the cron jobs, and the scripts they run through
  run-parts, that can print to cron: a "clean" cron sends no mail at all.
  It reports which command of which line writes to cron, and how to fix it.

HOW IT WORKS
  The crontabs in /var/spool/cron are readable by root only, while Icinga
  runs as 'icinga'. Icinga runs the check as root through sudo, allowed by
  the rule /etc/sudoers.d/nep-monitoring-core-var-saturation:
    sudo -n /neteye/shared/monitoring/plugins/check_var_cron.py
  The rule cannot restrict the arguments: the check accepts only the
  thresholds, so whatever the arguments, it only reads the cron
  configuration. Run by a user other than root, it fails with UNKNOWN
  (permission denied).

WHAT CRON DOES WITH THE OUTPUT (cronie 1.5.2, RHEL 8)
  - Every job runs as `$SHELL -c "<command>"` with stdout AND stderr
    connected to the same pipe; whatever reaches it is mailed to MAILTO, or
    to the job owner when MAILTO is not set. MAILTO="" discards it.
  - The command ends at the first unescaped '%': the rest becomes the job's
    stdin ('\\%' is a literal '%'). `date +%F >/tmp/d 2>&1` runs `date +`
    without any redirection.
  - anacron (/etc/anacrontab) mails stdout+stderr too, but takes MAILTO
    literally: only `MAILTO=` (nothing after '=') disables mail,
    `MAILTO=""` does not.
  - run-parts (used by /etc/cron.d/0hourly and /etc/anacrontab) runs every
    script of a directory as `$i 2>&1 | sed ...`: whatever a script prints
    becomes output of the job that called run-parts, so it is mailed too.

WHICH FILES ARE ANALYSED
  - /etc/crontab, /etc/cron.d/*, /var/spool/cron/<user>, /etc/anacrontab, as
    cronie reads them: names starting with '.' or '#' or ending with '~',
    '.rpmsave', '.rpmorig', '.rpmnew' are skipped. Files cronie refuses
    (wrong mode or owner) are listed apart: their jobs never run.
  - The directories run by run-parts are taken from the jobs that call it
    (e.g. /etc/cron.hourly, /etc/cron.daily), only when that job's output
    reaches cron. In each directory the files run-parts would execute are
    analysed: executable files only; names starting with '.' or ending with
    '~', ',', '.cfsaved', '.rpmsave', '.rpmorig', '.rpmnew', '.swp', ',v'
    are skipped, as are files listed in jobs.deny or whitelist and files
    missing from jobs.allow (when it exists).
  - Files shipped by an RPM package and not modified locally (0hourly,
    raid-check, 0anacron, logrotate, the original /etc/crontab) are vendor
    configuration: their lines are not reported, but their run-parts calls
    are followed. Once modified locally they are analysed like the others.

HOW A JOB IS ANALYSED
  Each command is read the way the shell executes it and, for every
  command it runs, the check follows where stdout (fd 1) and stderr (fd 2)
  end up: redirections in order, pipes, ;, &&, ||, { }, ( ), if, for,
  while, case, functions, here-documents, `exec >file 2>&1` (redirects the
  rest of the code), /dev/stdout and /dev/stderr. A finding names the
  command and the stream, with the line number inside scripts.

    /opt/backup.sh                                 stdout+stderr of 'backup.sh'
    /opt/backup.sh >/dev/null                      stderr of 'backup.sh'
    /opt/backup.sh 2>/dev/null                     stdout of 'backup.sh'
    /opt/backup.sh 2>&1                            stdout+stderr (stderr joins stdout -> cron)
    /opt/backup.sh 2>&1 >/dev/null                 stderr (order matters)
    cd /opt/app && ./run.sh >/dev/null 2>&1        stdout+stderr of 'cd' (a failing cd)
    /opt/backup.sh >>/var/log/backup.log 2>&1      clean
    { cd /opt/app && ./run.sh; } >/dev/null 2>&1   clean (the group covers every command)
    /opt/backup.sh 2>&1 | logger -t backup         clean
    exec >>/var/log/job.log 2>&1; ./run.sh         clean

  Commands that print nothing in normal use (true, test/[, sleep, logger,
  systemd-cat, set, read, ...) are not reported. `set -x` and a `#!` line
  with -x are reported: the trace goes to stderr.
  Fail-safe: a job that is not valid shell is reported (the shell's error is
  mailed), as is a construct the analysis does not follow (coproc). Scripts
  in other languages (Python, Perl, ...) and binaries run by run-parts are
  reported as "not analysable": whatever they print is mailed and the check
  cannot prove they are silent. A script called directly from a cron line
  (/opt/backup.sh) is not opened: put the redirection in the cron line.

HOW TO FIX A FINDING
  Redirect the output of the whole job, e.g.
    */5 * * * * root /opt/backup.sh >>/var/log/backup.log 2>&1
    */5 * * * * root { cd /opt/app && ./run.sh; } >/dev/null 2>&1
  put `exec >>/var/log/<name>.log 2>&1` at the top of a run-parts script,
  escape '%' as '\\%' in cron lines, or set MAILTO="" before the jobs whose
  output must be discarded.

THRESHOLDS
  Applied to the number of findings (jobs and scripts):
  default warning 1, critical 10. Refused crontabs are listed but do not
  change the state.

OUTPUT AND PERFDATA
  WARNING - 2 cron jobs/scripts whose output is mailed by cron | cron_risky=2;1;10;0 cron_refused=0;;;0
  followed by one entry per finding:
    - /etc/cron.d/backup:3 (user: root) -> /opt/backup.sh 2>&1
        reaches cron: stdout+stderr of 'backup.sh'
    - /etc/cron.daily/cleanup (user: root) -> run by run-parts /etc/cron.daily (/etc/anacrontab:17)
        reaches cron: stdout+stderr of 'rm' (line 12)

EXIT CODES
  0 OK, 1 WARNING, 2 CRITICAL, 3 UNKNOWN (also invalid arguments)

FILES (installed by nep-monitoring-core on every NetEye node)
  /neteye/shared/monitoring/plugins/check_var_cron.py   this script (PluginContribDir)
  /etc/sudoers.d/nep-monitoring-core-var-saturation     lets icinga run it as root

EXAMPLES
  # as Icinga runs it
  runuser -u icinga -- sudo -n /neteye/shared/monitoring/plugins/check_var_cron.py
  runuser -u icinga -- sudo -n /neteye/shared/monitoring/plugins/check_var_cron.py -w 3 -c 20

TROUBLESHOOTING
  UNKNOWN - permission denied: ...       not run as root: is the sudoers rule installed?
                                         sudo -l -U icinga
  sudo: a password is required           the sudoers rule is missing or names another path
"""

import argparse
import bisect
import collections
import os
import pwd
import re
import stat
import subprocess
import sys

OK, WARNING, CRITICAL, UNKNOWN = 0, 1, 2, 3
STATUS_LABEL = {OK: "OK", WARNING: "WARNING", CRITICAL: "CRITICAL", UNKNOWN: "UNKNOWN"}

DEFAULT_WARNING, DEFAULT_CRITICAL = 1, 10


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
    if isinstance(exc, FileNotFoundError):
        return "path not found: {}".format(exc)
    return "{}: {}".format(type(exc).__name__, exc)


# --------------------------------------------------------------------------
# Cron jobs
# --------------------------------------------------------------------------
# How cronie (RHEL 8: cronie 1.5.2) handles job output:
#  - every job runs as `$SHELL -c "<command>"` with stdout AND stderr
#    connected to the same pipe (do_command.c: dup2(STDOUT, STDERR));
#  - whatever reaches that pipe is mailed to MAILTO, or to the job owner
#    when MAILTO is not set; MAILTO="" discards it;
#  - the command ends at the first unescaped '%': the rest is fed to the
#    job's stdin ('\%' stands for a literal '%');
#  - files in /etc/cron.d and /var/spool/cron are skipped when their name
#    starts with '.' or '#' or ends with '~', '.rpmsave', '.rpmorig',
#    '.rpmnew' (database.c: not_a_crontab), and refused when their mode or
#    owner is wrong (database.c: check_open);
#  - anacron (/etc/anacrontab) also mails stdout+stderr, but takes MAILTO
#    literally: only an empty `MAILTO=` disables mail, `MAILTO=""` does not.
# run-parts (crontabs package, used by 0hourly and anacrontab) runs every
# executable file of a directory as `$i 2>&1 | sed ...`: stdout and stderr
# of each script become output of the job that called run-parts, so they
# are mailed as well. It skips names starting with '.' or ending with '~',
# ',', '.cfsaved', '.rpmsave', '.rpmorig', '.rpmnew', '.swp', ',v', files
# listed in jobs.deny or whitelist, files missing from jobs.allow (when it
# exists), directories and non-executable files.
# A job (or script) is "clean" when no command it runs can write to cron:
# both stdout and stderr of every command end up in a file, /dev/null or a
# pipe into another command whose output is in turn handled.

CRONTAB = "/etc/crontab"
CRON_D = "/etc/cron.d"
CRON_SPOOL = "/var/spool/cron"
ANACRONTAB = "/etc/anacrontab"
CRON_SPECIAL_SCHEDULES = {
    "@reboot",
    "@yearly",
    "@annually",
    "@monthly",
    "@weekly",
    "@daily",
    "@midnight",
    "@hourly",
}
CRON_FIELD_RE = re.compile(r"^[0-9A-Za-z*/,\-]+$")
# cron environment line: NAME = VALUE, name and value optionally quoted (env.c: load_env)
CRON_ENV_RE = re.compile(
    r"""^\s*(?:"([^"]*)"|'([^']*)'|([^\s='"]+))\s*=\s*(?:"([^"]*)"|'([^']*)'|(.*?))\s*$"""
)
# anacrontab environment line, value taken literally (readtab.c: parse_tab_line)
ANACRON_ENV_RE = re.compile(r"^[ \t]*([^ \t=]+)[ \t]*=(.*)$")
RUN_PARTS_SKIPPED_SUFFIXES = (
    "~",
    ",",
    ".cfsaved",
    ".rpmsave",
    ".rpmorig",
    ".rpmnew",
    ".swp",
    ",v",
)
SHELL_INTERPRETERS = frozenset(["sh", "bash", "dash", "ksh", "mksh", "zsh"])
MAX_SCRIPT_SIZE = 1024 * 1024
MAX_REPORTED_OUTPUTS = 10

# commands that print nothing in normal use (an error message would only
# come from a broken command line)
SILENT_COMMANDS = frozenset(
    [
        "true",
        "false",
        ":",
        "test",
        "[",
        "[[",
        "sleep",
        "logger",
        "systemd-cat",
        "exit",
        "export",
        "unset",
        "umask",
        "wait",
        "shift",
        "readonly",
        "local",
        "return",
        "break",
        "continue",
        "trap",
        "set",
        "shopt",
        "declare",
        "typeset",
        "let",
        "read",
        "getopts",
    ]
)
SHELL_ASSIGNMENT_RE = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*\+?=")
SHELL_OPERATORS = (
    ";;&",
    "&>>",
    "<<<",
    "<<-",
    "&&",
    "||",
    ";;",
    ";&",
    "|&",
    "&>",
    ">>",
    ">&",
    ">|",
    "<<",
    "<&",
    "<>",
    ">",
    "<",
    "|",
    "&",
    ";",
    "(",
    ")",
)
SHELL_REDIRECTIONS = frozenset(
    ["&>>", "&>", ">>", ">&", ">|", "<<<", "<<-", "<<", "<&", "<>", ">", "<"]
)
SHELL_RESERVED_CLOSERS = frozenset(
    ["then", "do", "done", "fi", "esac", "}", "elif", "else"]
)

# kind: "W" (word), "OP" (control operator, "\n" included), "R" (redirection)
Token = collections.namedtuple("Token", "kind value fd line")


class ShellParseError(Exception):
    """The code is not valid shell: the shell itself prints an error."""

    def __init__(self, message, line=None):
        Exception.__init__(self, message)
        self.line = line


class ShellUnsupported(Exception):
    """Valid shell construct that the analysis does not follow."""

    def __init__(self, message, line=None):
        Exception.__init__(self, message)
        self.line = line


def _skip_backticks(s, i):
    while i < len(s):
        if s[i] == "\\":
            i += 2
        elif s[i] == "`":
            return i + 1
        else:
            i += 1
    raise ShellParseError("unterminated `")


def _skip_double_quoted(s, i):
    while i < len(s):
        c = s[i]
        if c == "\\":
            i += 2
        elif c == '"':
            return i + 1
        elif c == "$" and i + 1 < len(s) and s[i + 1] in "({":
            i = _read_balanced(s, i + 2, s[i + 1])
        elif c == "`":
            i = _skip_backticks(s, i + 1)
        else:
            i += 1
    raise ShellParseError('unterminated "')


def _read_balanced(s, i, open_ch):
    """s[i] follows an opening '(' or '{': return the index after the
    matching closing character, honouring quotes."""
    close_ch = ")" if open_ch == "(" else "}"
    depth = 1
    case_depths = []  # depth at which each open 'case' started: its ')' end patterns
    while i < len(s):
        c = s[i]
        if c == "\\":
            i += 2
            continue
        if open_ch == "(" and s[i - 1] in " \t\n;(|&":
            word = re.match(r"(case|esac)(?=[\s;|&)]|$)", s[i : i + 5])
            if word and word.group(1) == "case":
                case_depths.append(depth)
            elif word and case_depths:
                case_depths.pop()
            if word:
                i += 4
                continue
        if c == ")" and case_depths and case_depths[-1] == depth:
            i += 1  # end of a case pattern, not of the substitution
            continue
        if c == "#" and open_ch == "(" and s[i - 1] in " \t\n;(|&":
            end = s.find("\n", i)  # comment inside $( ... ): may contain quotes
            i = len(s) if end < 0 else end
            continue
        if c == "'":
            end = s.find("'", i + 1)
            if end < 0:
                raise ShellParseError("unterminated '")
            i = end + 1
            continue
        if c == '"':
            i = _skip_double_quoted(s, i + 1)
            continue
        if c == "`":
            i = _skip_backticks(s, i + 1)
            continue
        if c == open_ch:
            depth += 1
        elif c == close_ch:
            depth -= 1
            if depth == 0:
                return i + 1
        i += 1
    raise ShellParseError("unbalanced {}".format(open_ch))


def _skip_heredoc_bodies(s, i, heredocs):
    """i is the start of the line after a command with here-documents:
    return the index after their bodies."""
    for delimiter, strip_tabs in heredocs:
        while i < len(s):
            end = s.find("\n", i)
            end = len(s) if end < 0 else end
            line = s[i:end]
            i = end + 1
            if (line.lstrip("\t") if strip_tabs else line) == delimiter:
                break
    return min(i, len(s))


def shell_tokenize(s):
    """Split shell code into tokens. Quotes, $(...), `...`, ${...}, $((...)),
    ((...)) and process substitutions stay inside their word; comments,
    line continuations and here-document bodies are dropped; newlines
    become "\\n" operators."""
    tokens = []
    newlines = [m.start() for m in re.finditer("\n", s)]
    heredocs = []
    state = {"start": None}  # start index of the word being read

    def line_of(pos):
        return bisect.bisect_left(newlines, pos) + 1

    def end_word(pos):
        start = state["start"]
        if start is None:
            return
        word = s[start:pos]
        tokens.append(Token("W", word, None, line_of(start)))
        if (
            len(tokens) >= 2
            and tokens[-2].kind == "R"
            and tokens[-2].value in ("<<", "<<-")
        ):
            heredocs.append((shell_unquote(word), tokens[-2].value == "<<-"))
        state["start"] = None

    def begin_word(pos):
        if state["start"] is None:
            state["start"] = pos

    i, n = 0, len(s)
    while i < n:
        c = s[i]
        try:
            if c == "\\" and i + 1 < n and s[i + 1] == "\n":
                i += 2  # line continuation
                continue
            if c == "\n":
                end_word(i)
                if not tokens or tokens[-1][:2] != ("OP", "\n"):
                    tokens.append(Token("OP", "\n", None, line_of(i)))
                i += 1
                if heredocs:
                    i = _skip_heredoc_bodies(s, i, heredocs)
                    del heredocs[:]
                continue
            if c in " \t\r":
                end_word(i)
                i += 1
                continue
            if c == "#" and state["start"] is None:
                end = s.find("\n", i)
                i = n if end < 0 else end  # comment until the end of the line
                continue
            if c == "\\":
                begin_word(i)
                i += 2
                continue
            if c == "'":
                begin_word(i)
                end = s.find("'", i + 1)
                if end < 0:
                    raise ShellParseError("unterminated '")
                i = end + 1
                continue
            if c == '"':
                begin_word(i)
                i = _skip_double_quoted(s, i + 1)
                continue
            if c == "`":
                begin_word(i)
                i = _skip_backticks(s, i + 1)
                continue
            if c == "$" and i + 1 < n and s[i + 1] in "({":
                begin_word(i)
                i = _read_balanced(s, i + 2, s[i + 1])
                continue
            if c in "<>" and i + 1 < n and s[i + 1] == "(" and state["start"] is None:
                begin_word(i)  # process substitution
                i = _read_balanced(s, i + 2, "(")
                continue
            if c == "(" and i + 1 < n and s[i + 1] == "(" and state["start"] is None:
                begin_word(i)  # arithmetic command ((...))
                i = _read_balanced(s, i + 1, "(")
                continue
            if (
                c == "("
                and state["start"] is not None
                and s[state["start"] : i].endswith("=")
            ):
                i = _read_balanced(s, i + 1, "(")  # array assignment: name=( ... )
                continue
        except ShellParseError as exc:
            raise ShellParseError(str(exc), line_of(i))
        op = next((o for o in SHELL_OPERATORS if s.startswith(o, i)), None)
        if op is not None:
            fd = None
            start = state["start"]
            if op in SHELL_REDIRECTIONS and start is not None and s[start:i].isdigit():
                fd = int(s[start:i])  # "2>": the digits are the fd, not a word
                state["start"] = None
            else:
                end_word(i)
            kind = "R" if op in SHELL_REDIRECTIONS else "OP"
            tokens.append(Token(kind, op, fd, line_of(i)))
            i += len(op)
            continue
        begin_word(i)
        i += 1
    end_word(n)
    return tokens


class _ShellParser:
    """Recursive descent parser for the shell grammar used by cron jobs and
    scripts. Produces ("list", [...]), ("pipeline", [(cmd, op)]) and the
    command nodes, all with 4 fields so that parse_command() always returns
    the same shape: ("group", list, redirections, line),
    ("funcdef", name, body, line) and ("simple", words, redirections, line)."""

    def __init__(self, tokens):
        self.tokens = tokens
        self.pos = 0

    def peek(self, offset=0):
        index = self.pos + offset
        return self.tokens[index] if index < len(self.tokens) else None

    def take(self):
        tok = self.peek()
        self.pos += 1
        return tok

    def at_word(self, *words):
        tok = self.peek()
        return tok is not None and tok.kind == "W" and tok.value in words

    def at_op(self, *ops):
        tok = self.peek()
        return tok is not None and tok.kind == "OP" and tok.value in ops

    def skip_newlines(self):
        while self.at_op("\n"):
            self.take()

    def unexpected(self):
        tok = self.peek()
        if tok is None:
            return ShellParseError("unexpected end of input")
        return ShellParseError(
            "unexpected '{}'".format("newline" if tok.value == "\n" else tok.value),
            tok.line,
        )

    def expect_word(self, word):
        if not self.at_word(word):
            if self.peek() is None:
                raise ShellParseError("missing '{}'".format(word))
            raise self.unexpected()
        self.take()

    def expect_op(self, op):
        if not self.at_op(op):
            if self.peek() is None:
                raise ShellParseError("missing '{}'".format(op))
            raise self.unexpected()
        self.take()

    def parse(self):
        tree = self.parse_list()
        if self.peek() is not None:
            raise self.unexpected()
        return tree

    def parse_list(self, end_words=(), end_ops=()):
        items = []
        while True:
            while self.at_op(";", "&", "\n"):
                self.take()
            if self.peek() is None or self.at_word(*end_words) or self.at_op(*end_ops):
                break
            items.append(self.parse_and_or())
            if not (
                self.peek() is None
                or self.at_op(";", "&", "\n")
                or self.at_word(*end_words)
                or self.at_op(*end_ops)
            ):
                raise self.unexpected()
        return ("list", items)

    def parse_and_or(self):
        items = [self.parse_pipeline()]
        while self.at_op("&&", "||"):
            self.take()
            self.skip_newlines()
            items.append(self.parse_pipeline())
        return ("list", items)

    def parse_pipeline(self):
        while self.at_word("!", "time"):
            self.take()
            while self.at_word("-p"):
                self.take()
        commands = []
        while True:
            command = self.parse_command()
            if self.at_op("|", "|&"):
                commands.append((command, self.take().value))
                self.skip_newlines()
            else:
                commands.append((command, None))
                return ("pipeline", commands)

    def parse_redirections(self):
        redirections = []
        while self.peek() is not None and self.peek().kind == "R":
            redirections.append(self.parse_redirection())
        return redirections

    def parse_redirection(self):
        tok = self.take()
        target = self.take()
        if target is None or target.kind != "W":
            raise ShellParseError(
                "missing target after '{}'".format(tok.value), tok.line
            )
        return (tok.fd, tok.value, target.value)

    def skip_until_word(self, word):
        while not self.at_word(word):
            if self.take() is None:
                raise ShellParseError("missing '{}'".format(word))

    def parse_function(self, name, line):
        self.skip_newlines()
        body = self.parse_command()
        if body[0] != "group":
            raise self.unexpected()
        return ("funcdef", name, body, line)

    def parse_command(self):
        tok = self.peek()
        if tok is None or (tok.kind == "OP" and tok.value == "\n"):
            raise ShellParseError("missing command", tok.line if tok else None)
        if tok.kind == "OP" and tok.value == "(":
            self.take()
            body = self.parse_list(end_ops=(")",))
            self.expect_op(")")
            return ("group", body, self.parse_redirections(), tok.line)
        if tok.kind == "OP":
            raise self.unexpected()
        if tok.kind == "W":
            word = tok.value
            if word == "{":
                self.take()
                body = self.parse_list(end_words=("}",))
                self.expect_word("}")
                return ("group", body, self.parse_redirections(), tok.line)
            if word == "if":
                self.take()
                parts = [self.parse_list(end_words=("then",))]
                self.expect_word("then")
                parts.append(self.parse_list(end_words=("elif", "else", "fi")))
                while self.at_word("elif"):
                    self.take()
                    parts.append(self.parse_list(end_words=("then",)))
                    self.expect_word("then")
                    parts.append(self.parse_list(end_words=("elif", "else", "fi")))
                if self.at_word("else"):
                    self.take()
                    parts.append(self.parse_list(end_words=("fi",)))
                self.expect_word("fi")
                return ("group", ("list", parts), self.parse_redirections(), tok.line)
            if word in ("while", "until"):
                self.take()
                condition = self.parse_list(end_words=("do",))
                self.expect_word("do")
                body = self.parse_list(end_words=("done",))
                self.expect_word("done")
                return (
                    "group",
                    ("list", [condition, body]),
                    self.parse_redirections(),
                    tok.line,
                )
            if word in ("for", "select"):
                self.take()
                self.skip_until_word("do")  # header: variable and word list
                self.take()
                body = self.parse_list(end_words=("done",))
                self.expect_word("done")
                return ("group", body, self.parse_redirections(), tok.line)
            if word == "case":
                self.take()
                self.skip_until_word("in")
                self.take()
                parts = []
                while True:
                    self.skip_newlines()
                    if self.at_word("esac"):
                        break
                    while not self.at_op(")"):  # pattern list
                        if self.take() is None:
                            raise ShellParseError("missing 'esac'")
                    self.take()
                    parts.append(
                        self.parse_list(
                            end_words=("esac",), end_ops=(";;", ";&", ";;&")
                        )
                    )
                    if self.at_op(";;", ";&", ";;&"):
                        self.take()
                self.take()
                return ("group", ("list", parts), self.parse_redirections(), tok.line)
            if word == "[[":
                self.skip_until_word("]]")
                self.take()
                return ("simple", ["[["], self.parse_redirections(), tok.line)
            if word == "function":
                self.take()
                name = self.take()
                if name is None or name.kind != "W":
                    raise ShellParseError("missing function name", tok.line)
                if self.at_op("("):
                    self.take()
                    self.expect_op(")")
                return self.parse_function(name.value, tok.line)
            nxt, nxt2 = self.peek(1), self.peek(2)
            if (
                nxt is not None
                and nxt2 is not None
                and nxt[:2] == ("OP", "(")
                and nxt2[:2] == ("OP", ")")
            ):
                self.take()
                self.take()
                self.take()
                return self.parse_function(word, tok.line)
            if word == "coproc":
                raise ShellUnsupported("coproc", tok.line)
            if word in SHELL_RESERVED_CLOSERS:
                raise self.unexpected()
        words, redirections = [], []
        while self.peek() is not None and self.peek().kind != "OP":
            if self.peek().kind == "R":
                redirections.append(self.parse_redirection())
            else:
                words.append(self.take().value)
        return ("simple", words, redirections, tok.line)


def shell_unquote(word):
    out, quote, i = [], None, 0
    while i < len(word):
        c = word[i]
        if quote == "'":
            if c == "'":
                quote = None
            else:
                out.append(c)
        elif (
            c == "\\"
            and i + 1 < len(word)
            and (quote is None or word[i + 1] in '"\\$`')
        ):
            out.append(word[i + 1])
            i += 1
        elif c in "'\"" and quote is None:
            quote = c
        elif c == '"' and quote == '"':
            quote = None
        else:
            out.append(c)
        i += 1
    return "".join(out)


def _redirect_target(word, fds):
    target = shell_unquote(word)
    if target == "/dev/null":
        return "null"
    for fd in (1, 2):
        if target in ("/dev/fd/{}".format(fd), ("/dev/stdout", "/dev/stderr")[fd - 1]):
            return fds.get(fd, "cron")
    return "file"


def _apply_redirection(fds, redirection):
    """Update fds (fd number -> 'cron', 'null', 'file', 'pipe', 'closed')
    the way the shell does, in order."""
    fd, op, word = redirection
    if op in (">", ">|", ">>"):
        fds[1 if fd is None else fd] = _redirect_target(word, fds)
    elif op in ("&>", "&>>"):
        fds[1] = fds[2] = _redirect_target(word, fds)
    elif op in (">&", "<&"):
        target = shell_unquote(word)
        dest_fd = (1 if op == ">&" else 0) if fd is None else fd
        if target == "-":
            fds[dest_fd] = "closed"
        elif target.isdigit():
            fds[dest_fd] = fds.get(int(target), "cron")
        elif op == ">&" and fd is None:
            fds[1] = fds[2] = _redirect_target(word, fds)  # bash: >&file is &>file
        else:
            fds[dest_fd] = "cron"  # e.g. 2>&$fd: unknown, assume it reaches cron
    elif op == "<>" and fd is not None:
        fds[fd] = _redirect_target(word, fds)
    # other input redirections do not touch stdout/stderr


class _ShellEvaluation:
    def __init__(self):
        self.functions = {}
        self.leaks = []  # (command name, stream, line)
        self.run_parts = []  # (directory, output reaches cron, line)
        self.depth = 0


def _shell_eval(node, fds, ev):
    if node[0] == "list":
        for item in node[1]:
            _shell_eval(item, fds, ev)  # fds is shared: 'exec >file' persists
    else:  # pipeline
        commands = node[1]
        for command, op in commands:
            command_fds = dict(fds)
            post = []
            if op is not None:  # stdout feeds the next command of the pipeline
                command_fds[1] = "pipe"
                if op == "|&":
                    post = [(2, ">&", "1")]
            persistent = fds if len(commands) == 1 else None
            _shell_eval_command(command, command_fds, post, ev, persistent)


def _record_run_parts(words, fds, line, ev):
    for k, word in enumerate(words):
        if os.path.basename(shell_unquote(word)) == "run-parts":
            args = [shell_unquote(w) for w in words[k + 1 :]]
            if "--list" in args or "--test" in args:
                return  # only prints the names, runs nothing
            dirs = [a for a in args if not a.startswith("-")]
            if dirs:
                ev.run_parts.append((dirs[-1], fds.get(1) == "cron", line))
            return


def _shell_eval_command(command, fds, post, ev, persistent):
    if command[0] == "funcdef":
        ev.functions[command[1]] = command[2]
        return
    for redirection in list(command[2]) + post:
        _apply_redirection(fds, redirection)
    if command[0] == "group":
        _shell_eval(command[1], fds, ev)
        return
    words, line = command[1], command[3]
    index = 0
    while index < len(words) and SHELL_ASSIGNMENT_RE.match(words[index]):
        index += 1  # VAR=value prefixes
    if index == len(words):
        return  # only assignments/redirections: nothing runs
    word = shell_unquote(words[index])
    name = os.path.basename(word) or word
    if name == "exec" and index == len(words) - 1:
        if persistent is not None:
            persistent.update(fds)  # 'exec >file 2>&1' redirects the rest of the code
        return
    if word in ev.functions:
        if ev.depth < 20:
            ev.depth += 1
            _shell_eval_command(ev.functions[word], dict(fds), [], ev, None)
            ev.depth -= 1
        return
    _record_run_parts(words[index:], fds, line, ev)
    if (
        name == "set"
        and fds.get(2) == "cron"
        and any(
            (a.startswith("-") and not a.startswith("--") and "x" in a) or a == "xtrace"
            for a in (shell_unquote(w) for w in words[index + 1 :])
        )
    ):
        ev.leaks.append(("set -x", "trace on stderr", line))
        return
    if name in SILENT_COMMANDS or name.startswith("(("):
        return
    for fd, stream in ((1, "stdout"), (2, "stderr")):
        if fds.get(fd) == "cron":
            ev.leaks.append((name, stream, line))


def analyze_shell(source, show_lines=False):
    """Analyse shell code run with stdout/stderr connected to cron.
    Returns (outputs, run_parts): outputs is the list of outputs reaching
    cron as human-readable strings ("stdout+stderr of 'cp' (line 12)"), []
    when the code is clean; run_parts lists the run-parts invocations as
    (directory, output reaches cron, line). Code that cannot be parsed is
    reported (fail-safe)."""

    def where(exc):
        return " at line {}".format(exc.line) if show_lines and exc.line else ""

    try:
        tree = _ShellParser(shell_tokenize(source)).parse()
    except ShellParseError as exc:
        return (
            [
                "shell syntax error ({}{}): the shell's error message is mailed".format(
                    exc, where(exc)
                )
            ],
            [],
        )
    except ShellUnsupported as exc:
        return (
            [
                "not analysable ({}{}): add an explicit redirection".format(
                    exc, where(exc)
                )
            ],
            [],
        )
    ev = _ShellEvaluation()
    _shell_eval(tree, {1: "cron", 2: "cron"}, ev)
    grouped = collections.OrderedDict()
    for name, stream, line in ev.leaks:
        key = (name, line if show_lines else None)
        grouped.setdefault(key, [])
        if stream not in grouped[key]:
            grouped[key].append(stream)
    outputs = [
        "{} of '{}'{}".format(
            "+".join(streams), name, " (line {})".format(line) if line else ""
        )
        for (name, line), streams in grouped.items()
    ]
    if len(outputs) > MAX_REPORTED_OUTPUTS:
        extra = len(outputs) - MAX_REPORTED_OUTPUTS
        outputs = outputs[:MAX_REPORTED_OUTPUTS] + ["... and {} more".format(extra)]
    return outputs, ev.run_parts


def cron_command_part(command):
    """Command part of a cron job: up to the first unescaped '%', with '\\%'
    turned into '%' (do_command.c)."""
    out, i = [], 0
    while i < len(command):
        c = command[i]
        if c == "\\" and i + 1 < len(command) and command[i + 1] == "%":
            out.append("%")
            i += 2
            continue
        if c == "%":
            break
        out.append(c)
        i += 1
    return "".join(out)


def cronie_ignores_name(name):
    """database.c: not_a_crontab()."""
    return (
        not name
        or name[0] in ".#"
        or len(name) >= 255
        or name.endswith(("~", ".rpmsave", ".rpmorig", ".rpmnew"))
    )


def cronie_refusal(path, user=None):
    """Reason why cronie refuses to load a crontab (database.c: check_open),
    None when it is accepted. user=None for system crontabs."""
    st = os.stat(path)
    if not stat.S_ISREG(st.st_mode):
        return "not a regular file"
    if (st.st_mode & 0o7533) != 0o400:
        return "bad file mode {:04o}".format(stat.S_IMODE(st.st_mode))
    if user is None:
        if st.st_uid != 0:
            return "wrong file owner (must be root)"
        return None
    try:
        pw = pwd.getpwnam(user)
    except KeyError:
        return "no passwd entry for user '{}'".format(user)
    if st.st_uid not in (0, pw.pw_uid):
        return "wrong file owner"
    if st.st_nlink != 1:
        return "bad link count"
    return None


def package_state(path):
    """'unpackaged', 'pristine' or 'modified' according to rpm."""
    try:
        query = subprocess.run(
            ["rpm", "-qf", path],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            timeout=15,
        )
        if query.returncode != 0:
            return "unpackaged"
        verify = subprocess.run(
            ["rpm", "-Vf", path],
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL,
            timeout=60,
            universal_newlines=True,
        )
    except (OSError, subprocess.TimeoutExpired):
        return "unpackaged"  # cannot tell: analyse it
    for line in verify.stdout.splitlines():
        fields = line.split()
        if (
            fields
            and fields[-1] == path
            and ("5" in fields[0] or "S" in fields[0] or fields[0] == "missing")
        ):
            return "modified"
    return "pristine"


def find_cron_tables():
    """Crontabs read by cronie and anacron: [{"path", "kind", "user"}] plus
    the files cronie refuses: [{"file", "reason"}]."""
    tables, ignored = [], []

    def add(path, kind, user):
        if kind != "anacron":
            try:
                reason = cronie_refusal(path, user if kind == "user" else None)
            except OSError as exc:
                reason = describe_error(exc)
            if reason:
                ignored.append({"file": path, "reason": reason})
                return
        tables.append({"path": path, "kind": kind, "user": user})

    if os.path.isfile(CRONTAB):
        add(CRONTAB, "system", None)
    for directory, kind in ((CRON_D, "system"), (CRON_SPOOL, "user")):
        if not os.path.isdir(directory):
            continue
        for name in sorted(os.listdir(directory)):
            path = os.path.join(directory, name)
            if cronie_ignores_name(name) or os.path.isdir(path):
                continue
            add(path, kind, name if kind == "user" else None)
    if os.path.isfile(ANACRONTAB):
        add(ANACRONTAB, "anacron", "root")
    return tables, ignored


def parse_cron_job(line, kind):
    """Return (user_or_None, command) for a job line, None for an invalid
    line (cronie/anacron skip it, so it never runs)."""
    if kind == "anacron":
        parts = line.split(None, 3)  # period delay job-identifier command
        return (None, parts[3]) if len(parts) == 4 else None
    if line.startswith("-"):
        line = line[1:]  # '-': do not log the execution (entry.c)
    leading = 1 if line.startswith("@") else 5
    if kind == "system":
        leading += 1  # user field
    parts = line.split(None, leading)
    if len(parts) <= leading:
        return None
    schedule = parts[:1] if line.startswith("@") else parts[:5]
    if line.startswith("@"):
        if schedule[0] not in CRON_SPECIAL_SCHEDULES:
            return None
    elif not all(CRON_FIELD_RE.match(field) for field in schedule):
        return None
    user = parts[leading - 1] if kind == "system" else None
    return user, parts[leading]


def _read_name_list(path):
    try:
        with open(path, "r", errors="replace") as fh:
            return {line.rstrip("\n") for line in fh}
    except OSError:
        return None


def run_parts_scripts(directory):
    """Files that run-parts executes in directory (crontabs: /usr/bin/run-parts)."""
    deny = _read_name_list(os.path.join(directory, "jobs.deny"))
    allow = _read_name_list(os.path.join(directory, "jobs.allow"))
    whitelist = _read_name_list(
        os.path.join(directory, "whitelist")
    )  # skipped, despite the name
    scripts = []
    for name in sorted(os.listdir(directory)):
        path = os.path.join(directory, name)
        if (
            name.startswith(".")
            or name.endswith(RUN_PARTS_SKIPPED_SUFFIXES)
            or os.path.isdir(path)
        ):
            continue
        if (deny is not None and name in deny) or (
            allow is not None and name not in allow
        ):
            continue
        if not os.path.exists(path) or (whitelist is not None and name in whitelist):
            continue
        if os.access(path, os.X_OK):
            scripts.append(path)
    return scripts


def script_interpreter(path):
    """'binary', the interpreter name from the #! line, or 'sh' without
    one (run-parts starts it from bash, which runs it as a shell script)."""
    with open(path, "rb") as fh:
        head = fh.read(512)
    if head.startswith(b"\x7fELF"):
        return "binary"
    if not head.startswith(b"#!"):
        return "sh"
    words = head[2:].split(b"\n", 1)[0].decode("utf-8", "replace").split()
    if not words:
        return "sh"
    interpreter = os.path.basename(words[0])
    if interpreter == "env":
        args = [w for w in words[1:] if not w.startswith("-") and "=" not in w]
        interpreter = os.path.basename(args[0]) if args else "env"
    return interpreter


def analyze_script(path):
    """Outputs of an executable that reach cron when run by run-parts."""
    interpreter = script_interpreter(path)
    if interpreter == "binary":
        return ["not analysable (binary executable): whatever it prints is mailed"]
    if interpreter not in SHELL_INTERPRETERS:
        return [
            "not analysable ({} script): whatever it prints is mailed".format(
                interpreter
            )
        ]
    if os.path.getsize(path) > MAX_SCRIPT_SIZE:
        return ["not analysable (larger than {} KiB)".format(MAX_SCRIPT_SIZE // 1024)]
    with open(path, "r", errors="replace") as fh:
        source = fh.read()
    outputs = analyze_shell(source, show_lines=True)[0]
    with open(path, "rb") as fh:
        shebang = fh.readline().decode("utf-8", "replace")
    if shebang.startswith("#!") and any(
        w.startswith("-") and not w.startswith("--") and "x" in w
        for w in shebang.split()[1:]
    ):
        outputs.insert(0, "trace on stderr of '{}' (shebang -x)".format(interpreter))
    return outputs


def scan_cron_risks():
    """Cron jobs and run-parts scripts whose output reaches cron, which mails
    it (see the comment at the top of this section). Files shipped by an RPM
    package and not modified locally (e.g. 0hourly, raid-check, logrotate)
    are vendor configuration and are not reported, but their run-parts
    calls are followed; /etc/crontab and the others are analysed when edited."""
    problems = []
    run_parts = collections.OrderedDict()  # directory -> (user, "file:line")
    tables, ignored = find_cron_tables()
    for table in tables:
        path, kind = table["path"], table["kind"]
        pristine = kind != "user" and package_state(path) == "pristine"
        with open(path, "r", errors="replace") as fh:
            lines = fh.read().splitlines()
        mailto = None  # not set: mail goes to the job owner
        for lineno, raw in enumerate(lines, start=1):
            stripped = raw.strip()
            if not stripped or stripped.startswith("#"):
                continue
            if kind == "anacron":
                env = ANACRON_ENV_RE.match(raw)
                if env:
                    if env.group(1) == "MAILTO":
                        mailto = env.group(2)
                    continue
            else:
                env = CRON_ENV_RE.match(stripped)
                if env:
                    name = next(g for g in env.groups()[:3] if g is not None)
                    if name == "MAILTO":
                        mailto = next(
                            (g for g in env.groups()[3:] if g is not None), ""
                        )
                    continue
            job = parse_cron_job(stripped, kind)
            if job is None or mailto == "":
                continue  # invalid line (never runs) or output discarded
            user, original = job
            user = user or table["user"] or "root"
            command = original if kind == "anacron" else cron_command_part(original)
            outputs, invocations = analyze_shell(command)
            for directory, reaches_cron, _line in invocations:
                if reaches_cron and os.path.isabs(directory):
                    run_parts.setdefault(
                        os.path.normpath(directory),
                        (user, "{}:{}".format(path, lineno)),
                    )
            if outputs and not pristine:
                if kind != "anacron" and command != original.replace("\\%", "%"):
                    outputs.insert(
                        0,
                        "unescaped '%' ends the command, cron runs only '{}'".format(
                            command.strip()
                        ),
                    )
                problems.append(
                    {
                        "file": path,
                        "line": lineno,
                        "user": user,
                        "command": original.strip(),
                        "outputs": outputs,
                    }
                )
    for directory, (user, origin) in run_parts.items():
        if not os.path.isdir(directory):
            continue
        for script in run_parts_scripts(directory):
            if package_state(script) == "pristine":
                continue
            try:
                outputs = analyze_script(script)
            except OSError as exc:
                outputs = ["not analysable ({})".format(describe_error(exc))]
            if outputs:
                problems.append(
                    {
                        "file": script,
                        "line": None,
                        "user": user,
                        "command": "run by run-parts {} ({})".format(directory, origin),
                        "outputs": outputs,
                    }
                )
    return problems, ignored


# --------------------------------------------------------------------------
# Evaluation and output
# --------------------------------------------------------------------------


def render(problems, refused, warning, critical):
    status = evaluate(len(problems), warning, critical)
    perfdata = "cron_risky={};{};{};0 cron_refused={};;;0".format(
        len(problems),
        fmt(warning),
        fmt(critical),
        len(refused),
    )
    lines = [
        "{} - {} cron jobs/scripts whose output is mailed by cron | {}".format(
            STATUS_LABEL[status], len(problems), perfdata
        )
    ]
    if problems:
        lines.append("")
        lines.append("Cron jobs and run-parts scripts whose output is mailed by cron:")
        for p in problems:
            where = (
                p["file"] if p["line"] is None else "{}:{}".format(p["file"], p["line"])
            )
            lines.append(
                "  - {} (user: {}) -> {}".format(where, p["user"], p["command"])
            )
            lines.append("      reaches cron: {}".format(", ".join(p["outputs"])))
    if refused:
        lines.append("")
        lines.append("Crontabs refused by cronie (their jobs never run):")
        for r in refused:
            lines.append("  - {}: {}".format(r["file"], r["reason"]))
    return status, "\n".join(lines)


class PluginArgumentParser(argparse.ArgumentParser):
    """argparse exits with 2 on syntax errors, which Icinga reads as
    CRITICAL: a configuration error must be UNKNOWN (3)."""

    def error(self, message):
        self.print_usage(sys.stdout)
        print("UNKNOWN - invalid arguments: {} (see --help)".format(message))
        sys.exit(UNKNOWN)


def build_parser():
    parser = PluginArgumentParser(
        prog="check_var_cron.py",
        description=(
            "Find the cron jobs, and the scripts they run through run-parts, whose output\n"
            "reaches cron and is therefore mailed. Icinga runs it as root through sudo."
        ),
        epilog=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument(
        "-w",
        "--warning",
        type=float,
        default=DEFAULT_WARNING,
        metavar="N",
        help="WARNING threshold on the number of findings (default {})".format(
            DEFAULT_WARNING
        ),
    )
    parser.add_argument(
        "-c",
        "--critical",
        type=float,
        default=DEFAULT_CRITICAL,
        metavar="N",
        help="CRITICAL threshold on the number of findings (default {})".format(
            DEFAULT_CRITICAL
        ),
    )
    return parser


def main(argv=None):
    args = build_parser().parse_args(argv)
    try:
        problems, refused = scan_cron_risks()
    except Exception as exc:
        print("UNKNOWN - {}".format(describe_error(exc)))
        return UNKNOWN
    status, output = render(problems, refused, args.warning, args.critical)
    print(output)
    return status


if __name__ == "__main__":
    sys.exit(main())
