# SPDX-FileCopyrightText: 2026 Nanami Ishikawa
# SPDX-License-Identifier: BSD-3-Clause

import math

from geometry_msgs.msg import Twist
from nav_msgs.msg import Odometry
import rclpy
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node
from std_msgs.msg import Bool


class StuckDetector(Node):

    def __init__(self):
        super().__init__('stuck_detector')        # ノード名
        self.get_logger().info('started')

        self.cmd_linear = 0.0
        self.cmd_angular = 0.0
        self.odom_x = None
        self.odom_y = None

        self.create_subscription(Twist, '/cmd_vel', self.cmd_vel_callback, 10)
        self.create_subscription(Odometry, '/odom', self.odom_callback, 10)

        self.start_x = None
        self.start_y = None
        self.start_time = None

        self.pub = self.create_publisher(Bool, '/stuck', 10) #パブリッシャー
        self.create_timer(0.5, self.check) #タイマー       

    def cmd_vel_callback(self, msg):
        self.cmd_linear = msg.linear.x
        self.cmd_angular = msg.angular.z
        self.get_logger().info(f'cmd_vel: {self.cmd_linear}')

    def odom_callback(self, msg):
        self.odom_x = msg.pose.pose.position.x
        self.odom_y = msg.pose.pose.position.y
        self.get_logger().info(f'odom: {self.odom_x}, {self.odom_y}')

    def check(self):
        pass


def main():
    rclpy.init()
    node = StuckDetector()              # クラスからノードを作る
    try:
        rclpy.spin(node)
    except (KeyboardInterrupt, ExternalShutdownException):
        pass
    node.destroy_node()
    rclpy.try_shutdown()
