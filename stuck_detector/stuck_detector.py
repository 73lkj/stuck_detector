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

        self.pub = self.create_publisher(Bool, '/stuck', 10)  # パブリッシャー
        self.create_timer(0.5, self.check)  # タイマー
    def cmd_vel_callback(self, msg):
        self.cmd_linear = msg.linear.x
        self.cmd_angular = msg.angular.z
        self.get_logger().info(f'cmd_vel: {self.cmd_linear}')

    def odom_callback(self, msg):
        self.odom_x = msg.pose.pose.position.x
        self.odom_y = msg.pose.pose.position.y
        self.get_logger().info(f'odom: {self.odom_x}, {self.odom_y}')

    def check(self):
        msg = Bool()
        msg.data = False

        if self.odom_x is None:  # 目標位置に届いてないなら判定しない
            return

        if abs(self.cmd_linear) < 0.05:          # 止まれと言われているなら、スタックではない
            self.start_time = None
            self.pub.publish(msg)
            return

        now = self.get_clock().now()

        if self.start_time is None:  # 今の位置と時刻を覚える
            self.start_time = now
            self.start_x = self.odom_x
            self.start_y = self.odom_y
            return

        elapsed = (now - self.start_time).nanoseconds / 1e9
        if elapsed < 3.0:                                           # 3秒待つ
            return

        distance = math.hypot(self.odom_x - self.start_x, self.odom_y - self.start_y)  # 3秒間に進んだ距離と進んでいるはずの距離を比べる
        expected = abs(self.cmd_linear) * elapsed
        if distance < expected * 0.2:
            msg.data = True
            self.get_logger().warn(f'stuck: moved {distance:.2f} m in {elapsed:.1f} s')

        self.start_time = now  # 次の3秒の判定へ
        self.start_x = self.odom_x
        self.start_y = self.odom_y
        self.pub.publish(msg)


def main():
    rclpy.init()
    node = StuckDetector()              # クラスからノードを作る
    try:
        rclpy.spin(node)
    except (KeyboardInterrupt, ExternalShutdownException):
        pass
    node.destroy_node()
    rclpy.try_shutdown()
