"""
Run a teleoperation node without ROS.

The node is executed in a pseudo-terminal (it reads single raw keystrokes, so a
pipe is not enough), with `tests/fake_ros` placed ahead of the real packages on
PYTHONPATH. Every velocity the node publishes is captured to a JSON-lines file,
which is what lets the mapping be checked instead of assumed.

Usage:
    python3 tests/harness.py teleop/teleop_wasd.py w,s,a,d,x
"""

import json
import os
import pty
import select
import signal
import sys
import tempfile
import termios
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
FAKE_ROS = os.path.join(HERE, "fake_ros")


def wait_for_raw_mode(fd, timeout=8.0):
    """
    Block until the node has put its terminal into raw mode.

    The nodes call tty.setraw() inside getch(). Until that happens the pseudo
    terminal is in canonical mode, where typed characters are buffered until a
    newline and never reach read(1) - so keys sent too early are silently lost.
    """
    end = time.time() + timeout
    while time.time() < end:
        try:
            attrs = termios.tcgetattr(fd)
        except termios.error:
            break
        if not (attrs[3] & termios.ICANON):
            return True
        time.sleep(0.02)
    return False


def _log_size(path):
    try:
        with open(path) as handle:
            return sum(1 for _ in handle)
    except OSError:
        return 0


def run_node(script, keys, settle=1.5, timeout=25.0):
    """
    Run `script`, typing `keys` one at a time after a short pause.

    Returns the list of recorded events. `keys` are sent as lines first when
    they are longer than one character (the nodes that prompt for a mapping
    read with input(), which needs the newline).
    """
    log_path = tempfile.mktemp(prefix="fake_ros_", suffix=".jsonl")
    stop_path = tempfile.mktemp(prefix="fake_ros_stop_")

    env = os.environ.copy()
    env["PYTHONPATH"] = FAKE_ROS + os.pathsep + ROOT + os.pathsep + env.get("PYTHONPATH", "")
    env["FAKE_ROS_LOG"] = log_path
    env["FAKE_ROS_STOP_FILE"] = stop_path
    env["PYTHONUNBUFFERED"] = "1"

    pid, master = pty.fork()
    if pid == 0:
        os.chdir(ROOT)
        os.execvpe(sys.executable, [sys.executable, script], env)
        os._exit(127)

    started = time.time()
    try:
        for key in keys:
            # A line (ends with \n) is read with input() in canonical mode.
            # A single character is read by getch() in raw mode. The nodes
            # restore the terminal after every keystroke, so a character typed
            # outside that window can be swallowed by the line discipline.
            # Wait for raw mode, send, then confirm a publish happened before
            # moving on - resending if it was lost.
            if key.endswith("\n"):
                time.sleep(0.12)
                try:
                    os.write(master, key.encode())
                except OSError:
                    break
            else:
                for _attempt in range(4):
                    wait_for_raw_mode(master, timeout=5.0)
                    before = _log_size(log_path)
                    try:
                        os.write(master, key.encode())
                    except OSError:
                        break
                    deadline = time.time() + 2.5
                    while time.time() < deadline and _log_size(log_path) == before:
                        time.sleep(0.02)
                    if _log_size(log_path) > before:
                        break

            while select.select([master], [], [], 0)[0]:
                try:
                    if not os.read(master, 4096):
                        break
                except OSError:
                    break

        deadline = time.time() + settle
        while time.time() < deadline:
            if select.select([master], [], [], 0.05)[0]:
                try:
                    os.read(master, 4096)
                except OSError:
                    break

        open(stop_path, "w").close()
        end = time.time() + 3.0
        while time.time() < end:
            try:
                done, _ = os.waitpid(pid, os.WNOHANG)
            except ChildProcessError:
                done = pid
            if done:
                break
            time.sleep(0.05)
    finally:
        try:
            os.kill(pid, signal.SIGKILL)
        except OSError:
            pass
        try:
            os.close(master)
        except OSError:
            pass
        try:
            os.waitpid(pid, 0)
        except OSError:
            pass

    events = []
    if os.path.exists(log_path):
        with open(log_path) as handle:
            for line in handle:
                line = line.strip()
                if line:
                    events.append(json.loads(line))
        os.remove(log_path)
    if os.path.exists(stop_path):
        os.remove(stop_path)

    return events, time.time() - started


def groups(events, group_size=4):
    """Collect published velocities into one tuple per commanded motion."""
    values = [e["data"] for e in events if e.get("event") == "publish"]
    return [tuple(values[i:i + group_size])
            for i in range(0, len(values) - group_size + 1, group_size)]


def main(argv):
    if len(argv) < 2:
        print(__doc__)
        return 1
    script = argv[1]
    keys = (argv[2] if len(argv) > 2 else "w,s,a,d,x").split(",")
    settle = float(argv[3]) if len(argv) > 3 else 8.0

    events, elapsed = run_node(script, keys, settle=settle)
    print("script :", script)
    print("keys   :", keys)
    print("events :", len(events), "in %.1fs" % elapsed)
    for group in groups(events):
        print("  published", group)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
