#!/bin/bash
# SPDX-FileCopyrightText: 2026 Nanami Ishikawa
# SPDX-License-Identifier: BSD-3-Clause

ng () {
    echo "${1}行目のテスト失敗"
    res=1
}

res=0

dir=~
[ "$1" != "" ] && dir="$1"

cd $dir/ros2_ws
source /opt/ros/jazzy/setup.bash
colcon build
source install/setup.bash

### 動いていない場合：スタックと判定されるはず ###
timeout -s INT 12 ros2 run stuck_detector stuck_detector > /tmp/stuck_detector.log 2>&1 &
sleep 2
timeout -s INT 8 ros2 topic pub -r 5 /odom nav_msgs/msg/Odometry "{pose: {pose: {position: {x: 0.0}}}}" > /dev/null &
timeout -s INT 8 ros2 topic pub -r 5 /cmd_vel geometry_msgs/msg/Twist "{linear: {x: 0.5}}" > /dev/null
wait
cat /tmp/stuck_detector.log
grep -q 'stuck:' /tmp/stuck_detector.log || ng "$LINENO"

### 止まれと指令した場合：スタックと判定されないはず ###
timeout -s INT 12 ros2 run stuck_detector stuck_detector > /tmp/stuck_detector.log 2>&1 &
sleep 2
timeout -s INT 8 ros2 topic pub -r 5 /odom nav_msgs/msg/Odometry "{pose: {pose: {position: {x: 0.0}}}}" > /dev/null &
timeout -s INT 8 ros2 topic pub -r 5 /cmd_vel geometry_msgs/msg/Twist "{linear: {x: 0.0}}" > /dev/null
wait
cat /tmp/stuck_detector.log
grep -q 'stuck:' /tmp/stuck_detector.log && ng "$LINENO"

[ "$res" = 0 ] && echo OK
exit $res