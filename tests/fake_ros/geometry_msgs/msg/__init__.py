"""Message types used by the nodes."""


class Vector3(object):
    _type = "geometry_msgs/Vector3"

    def __init__(self, x=0.0, y=0.0, z=0.0):
        self.x = x
        self.y = y
        self.z = z

    def __repr__(self):
        return "Vector3(x=%r, y=%r, z=%r)" % (self.x, self.y, self.z)


class Twist(object):
    _type = "geometry_msgs/Twist"

    def __init__(self, linear=None, angular=None):
        self.linear = linear or Vector3()
        self.angular = angular or Vector3()

    def __repr__(self):
        return "Twist(linear=%r, angular=%r)" % (self.linear, self.angular)
