# Simple Mobile Robot (ROS 2 + Gazebo + SLAM)

Repository này chứa mô phỏng robot di động vi sai (differential-drive) kèm luồng chạy SLAM.

## Tổng quan

Workspace có 2 package ROS 2 dạng Python:

- `mobile_robot`: model robot, launch spawn trong Gazebo, cấu hình bridge ROS<->Gazebo.
- `mobile_robot_bringup`: launch demo SLAM và node tự chạy quỹ đạo.

Luồng chạy chính:

1. Khởi động Gazebo và spawn robot (`mobile_robot`).
2. Bridge các topic `/cmd_vel`, `/odom`, `/scan`, `/tf`, `/clock` qua `ros_gz_bridge`.
3. Chạy `slam_toolbox` ở chế độ mapping.
4. Tuỳ chọn chạy `auto_demo_node` để phát lệnh di chuyển tự động.

## Cấu trúc thư mục

```text
.
├── maps/
│   ├── demo_map.pgm
│   └── demo_map.yaml
└── src/
    ├── mobile_robot/
    │   ├── launch/gazebo_model.launch.py
    │   ├── model/robot.xacro
    │   └── parameters/bridge_parameters.yaml
    └── mobile_robot_bringup/
        ├── launch/slam_demo.launch.py
        ├── config/slam_toolbox_sim.yaml
        └── mobile_robot_bringup/auto_demo_node.py
```

## Yêu cầu

Cần cài ROS 2 với bridge cho Gazebo và SLAM toolbox.

Các package runtime chính:

- `ros_gz_sim`, `ros_gz_bridge`
- `robot_state_publisher`, `joint_state_publisher`, `xacro`
- `slam_toolbox`, `rviz2`

Nếu môi trường ROS 2 đã sẵn sàng, cài dependency còn thiếu bằng:

```bash
rosdep install --from-paths src --ignore-src -r -y
```

## Build

Chạy từ thư mục gốc workspace:

```bash
colcon build --packages-select mobile_robot mobile_robot_bringup
source install/setup.bash
```

## Chạy demo SLAM

```bash
ros2 launch mobile_robot_bringup slam_demo.launch.py
```

Các launch argument:

- `rviz:=true|false` (mặc định: `true`)
- `auto_demo:=true|false` (mặc định: `false`)
- `use_sim_time:=true|false` (mặc định: `true`)
- `slam_params_file:=<path>`

Ví dụ chạy kèm tự di chuyển:

```bash
ros2 launch mobile_robot_bringup slam_demo.launch.py auto_demo:=true
```

## Điều khiển robot thủ công

Phát lệnh vận tốc trực tiếp:

```bash
ros2 topic pub /cmd_vel geometry_msgs/msg/Twist \
  '{linear: {x: 0.2}, angular: {z: 0.0}}' --rate 10
```

## Auto Demo Node

Khi `auto_demo:=true`, node `auto_demo_node` sẽ chạy với:

- service `/start_demo` (`std_srvs/srv/Trigger`)
- service `/stop_demo` (`std_srvs/srv/Trigger`)

Bắt đầu/dừng demo:

```bash
ros2 service call /start_demo std_srvs/srv/Trigger '{}'
ros2 service call /stop_demo std_srvs/srv/Trigger '{}'
```

Quỹ đạo lặp của node: tiến -> rẽ trái -> tiến -> rẽ phải.

## Kết quả map

Map mẫu nằm trong `maps/` (`demo_map.*`, `demo_map_after_stop.*`).

Lưu map mới (nếu đã cài công cụ map server của Nav2):

```bash
ros2 run nav2_map_server map_saver_cli -f maps/my_map
```

## Topic hữu ích

- `/scan` - dữ liệu lidar
- `/odom` - odometry
- `/tf` - transform
- `/cmd_vel` - lệnh vận tốc

## Ghi chú

- Cấu hình `slam_toolbox` nằm tại `src/mobile_robot_bringup/config/slam_toolbox_sim.yaml`.
- Trong `slam_demo.launch.py` có thêm static transform để đồng bộ frame lidar từ Gazebo với cây TF robot cho SLAM.
