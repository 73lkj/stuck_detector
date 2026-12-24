# SPDX-FileCopyrightText: 2026 Nanami Ishikawa
# SPDX-License-Identifier: BSD-3-Clause

import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist
from nav_msgs.msg import Odometry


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


def main():
    rclpy.init()
    node = StuckDetector()              # クラスからノードを作る
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    node.destroy_node()
    rclpy.try_shutdown()
