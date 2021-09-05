#!/usr/bin/env python3

import rospy
from std_msgs.msg import Float64

def teleopbot(wrb,wlb,wrf,wlf) :
    msg1= Float64()
    msg2= Float64()
    msg3= Float64()
    msg4= Float64()
    msg1.data = wrb  #wheel right back
    msg2.data = wlb  #wheel left back
    msg3.data = wrf  #wheel right front
    msg4.data = wlf  #wheel left front
    
    pub1.publish(msg1)
    pub2.publish(msg2)
    pub3.publish(msg3)
    pub4.publish(msg4)

import sys, termios, tty, os, time

def getch():
    fd = sys.stdin.fileno()
    old_settings = termios.tcgetattr(fd)
    try:
        tty.setraw(sys.stdin.fileno())
        ch = sys.stdin.read(1)

    finally:
        termios.tcsetattr(fd, termios.TCSADRAIN, old_settings)
    return ch

if __name__ == '__main__':  
    rospy.init_node('teleopsahayak', anonymous=True)
    pub1 = rospy.Publisher('/joint1_vel_controller/command', Float64, queue_size=10)
    pub2 = rospy.Publisher('/joint2_vel_controller/command', Float64, queue_size=10)
    pub3 = rospy.Publisher('/joint3_vel_controller/command', Float64, queue_size=10)
    pub4 = rospy.Publisher('/joint4_vel_controller/command', Float64, queue_size=10)

    try:
        #taking user input
        print("Enter the keys you will be using to teleoperate the bot")
        forward= input("key to move forward: ")
        backward= input("key to move backward: ")
        right= input("key to turn right: ")
        left= input("key to turn left: ")
        exit = input("Key to exit teleoperating your bot: ")
        print("--Now use the  keys to teleoperate the bot--") 
        while not rospy.is_shutdown(): 
              result= getch()
              if result == forward:
               teleopbot(2,-2,2,-2)
              elif result == backward:
                teleopbot(-2,2,-2,2)
              elif result == right:
                  teleopbot(-2,-2,-2,-2)
              elif result == left:
                teleopbot(2,2,2,2)
              elif result == exit:
                  break
    

    except rospy.ROSInterruptException:
        pass