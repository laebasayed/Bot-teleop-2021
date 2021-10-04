"""Message types used by the nodes."""


class Float64(object):
    _type = "std_msgs/Float64"

    def __init__(self, data=0.0):
        self.data = data

    def __repr__(self):
        return "Float64(data=%r)" % (self.data,)


class Header(object):
    def __init__(self):
        self.seq = 0
        self.stamp = None
        self.frame_id = ""
