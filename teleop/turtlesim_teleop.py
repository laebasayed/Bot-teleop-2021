#!/usr/bin/env python3
"""
Teleoperate the ROS turtlesim from the keyboard.

turtlesim listens on `/turtle1/cmd_vel` for `geometry_msgs/Twist`, so this is the
turtlesim counterpart to the Sahayak teleoperation nodes: the same idea, a
different robot and a different message type. The Sahayak nodes push four
`std_msgs/Float64` wheel velocities; this one pushes one Twist.

    rosrun turtlesim turtlesim_node
    python3 turtlesim_teleop.py
"""

import sys
import termios
import tty

import rospy
from geometry_msgs.msg import Twist

LINEAR_SPEED = 2.0
ANGULAR_SPEED = 1.5


def getch():
    """Read a single keypress without waiting for Enter."""
    fd = sys.stdin.fileno()
    old_settings = termios.tcgetattr(fd)
    try:
        tty.setraw(fd)
        ch = sys.stdin.read(1)
    finally:
        termios.tcsetattr(fd, termios.TCSADRAIN, old_settings)
    return ch


def main():
    rospy.init_node('turtlesim_teleop', anonymous=True)
    pub = rospy.Publisher('/turtle1/cmd_vel', Twist, queue_size=10)
    rate = rospy.Rate(10)

    print("w/a/s/d to move, any other key to stop, q to quit")

    while not rospy.is_shutdown():
        key = getch()

        move = Twist()

        if key == 'w':
            move.linear.x = LINEAR_SPEED
        elif key == 's':
            move.linear.x = -LINEAR_SPEED
        elif key == 'a':
            move.angular.z = ANGULAR_SPEED
        elif key == 'd':
            move.angular.z = -ANGULAR_SPEED
        elif key == 'q':
            break

        pub.publish(move)
        rate.sleep()


if __name__ == '__main__':
    try:
        main()
    except rospy.ROSInterruptException:
        pass
