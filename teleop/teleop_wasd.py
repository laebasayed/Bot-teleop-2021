#!/usr/bin/env python3
"""
Teleoperate the Sahayak bot with hard-coded W/A/S/D keys.

Reconstructed from the original 2021 PDF listing of this script
(`Teleoperate_Sahayak 2.pdf`). The listing split the wheel assignments across
lines; only that formatting damage has been repaired, the logic and velocities
are unchanged.
"""

import rospy
import sys, termios, tty, os, time
from std_msgs.msg import Float64
from rospy.timer import Rate

def getch():
    fd = sys.stdin.fileno()
    old_settings = termios.tcgetattr(fd)
    try:
        tty.setraw(sys.stdin.fileno())
        ch = sys.stdin.read(1)

    finally:
        termios.tcsetattr(fd, termios.TCSADRAIN, old_settings)
    return ch

def velocity():
    pub1 = rospy.Publisher('/joint1_vel_controller/command', Float64, queue_size=10)
    pub2 = rospy.Publisher('/joint2_vel_controller/command', Float64, queue_size=10)
    pub3 = rospy.Publisher('/joint3_vel_controller/command', Float64, queue_size=10)
    pub4 = rospy.Publisher('/joint4_vel_controller/command', Float64, queue_size=10)

    rospy.init_node('teleopsahayak', anonymous=True)

    rate = rospy.Rate(1)

    msg1= Float64()
    msg2= Float64()
    msg3= Float64()
    msg4= Float64()

    while not rospy.is_shutdown():
        key_value = getch()

        msg1.data= 0
        msg2.data= 0
        msg3.data= 0
        msg4.data= 0

        if key_value == 'w':
            msg1.data= 2
            msg2.data= -2
            msg3.data= 2
            msg4.data= -2
        elif key_value == 's':
            msg1.data= -2
            msg2.data= 2
            msg3.data= -2
            msg4.data= 2
        elif key_value == 'a':
            msg1.data= 5
            msg2.data= 5
            msg3.data= 5
            msg4.data= 5
        elif key_value == 'd':
            msg1.data= -5
            msg2.data= -5
            msg3.data= -5
            msg4.data= -5
        else:
            print("Invalid input")

        pub1.publish(msg1)
        pub2.publish(msg2)
        pub3.publish(msg3)
        pub4.publish(msg4)

        rate.sleep()

if __name__ == '__main__':
    try:
        velocity()
    except rospy.ROSInterruptException:
        pass
