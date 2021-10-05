"""
A minimal stand-in for rospy, so the nodes can be executed without a ROS install.

Only the calls the teleoperation nodes make are implemented. Every publish is
appended to the JSON-lines file named by FAKE_ROS_LOG, which is what the harness
reads back to check the wheel velocities.
"""

import json
import os
import time

_LOG_PATH = os.environ.get("FAKE_ROS_LOG")

# Set by the harness to stop a node's main loop.
_STOP_FLAG = os.environ.get("FAKE_ROS_STOP_FILE")


class ROSInterruptException(Exception):
    pass


def _record(entry):
    if not _LOG_PATH:
        return
    with open(_LOG_PATH, "a") as handle:
        handle.write(json.dumps(entry) + "\n")


def _stop_requested():
    return bool(_STOP_FLAG) and os.path.exists(_STOP_FLAG)


def init_node(name, anonymous=False):
    _record({"event": "init_node", "name": name})


def is_shutdown():
    return _stop_requested()


def get_time():
    return Time()


class Time(object):
    def __init__(self):
        self.secs = int(time.time())

    def to_sec(self):
        return time.time()


class Duration(object):
    def __init__(self, secs=0.0):
        self.secs = float(secs)


def sleep(duration):
    time.sleep(getattr(duration, "secs", duration))


def Publisher(topic, msg_type=None, queue_size=10):
    return _Publisher(topic)


class _Publisher(object):
    def __init__(self, topic):
        self.topic = topic

    def publish(self, message):
        # A Twist command is recorded as (linear.x, angular.z); every other
        # message type used here carries a single scalar.
        if hasattr(message, "linear"):
            data = [message.linear.x, message.angular.z]
        else:
            data = getattr(message, "data", None)
        _record({
            "event": "publish",
            "topic": self.topic,
            "data": data,
        })

    def unregister(self):
        pass


def Subscriber(topic, msg_type=None, callback=None, queue_size=None):
    return _Subscriber(topic, msg_type, callback)


class _Subscriber(object):
    def __init__(self, topic, msg_type=None, callback=None):
        self.topic = topic
        self.msg_type = msg_type
        self.callback = callback

    def unregister(self):
        pass


def Rate(hz):
    return _Rate(hz)


class _Rate(object):
    def __init__(self, hz):
        self.hz = float(hz)

    def sleep(self):
        if self.hz > 0:
            time.sleep(1.0 / self.hz)


def loginfo(*args, **kwargs):
    pass


def logwarn(*args, **kwargs):
    pass


def on_shutdown(function):
    pass


def spin():
    while not is_shutdown():
        time.sleep(0.1)
