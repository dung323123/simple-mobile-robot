import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription
from launch.conditions import IfCondition
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node


def generate_launch_description():
    use_sim_time = LaunchConfiguration('use_sim_time')
    start_rviz = LaunchConfiguration('rviz')
    auto_demo = LaunchConfiguration('auto_demo')
    slam_params_file = LaunchConfiguration('slam_params_file')

    default_slam_params = os.path.join(
        get_package_share_directory('mobile_robot_bringup'),
        'config',
        'slam_toolbox_sim.yaml',
    )

    mobile_robot_launch = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(
                get_package_share_directory('mobile_robot'),
                'launch',
                'gazebo_model.launch.py',
            )
        )
    )

    slam_launch = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(
                get_package_share_directory('slam_toolbox'),
                'launch',
                'online_async_launch.py',
            )
        ),
        launch_arguments={
            'use_sim_time': use_sim_time,
            'slam_params_file': slam_params_file,
        }.items(),
    )

    # Bridge scan frame from Gazebo to the robot TF tree so slam_toolbox can transform LaserScan.
    lidar_scan_frame_tf = Node(
        package='tf2_ros',
        executable='static_transform_publisher',
        output='screen',
        arguments=[
            '0', '0', '0.45',
            '0', '0', '0',
            'base_footprint',
            'differential_drive_robot/base_footprint/gpu_lidar',
        ],
    )

    rviz_node = Node(
        package='rviz2',
        executable='rviz2',
        output='screen',
        parameters=[{'use_sim_time': use_sim_time}],
        condition=IfCondition(start_rviz),
    )

    auto_demo_node = Node(
        package='mobile_robot_bringup',
        executable='auto_demo_node',
        output='screen',
        parameters=[{'use_sim_time': use_sim_time}],
        condition=IfCondition(auto_demo),
    )

    return LaunchDescription([
        DeclareLaunchArgument(
            'use_sim_time',
            default_value='true',
            description='Use simulation clock for all nodes',
        ),
        DeclareLaunchArgument(
            'rviz',
            default_value='true',
            description='Start rviz2',
        ),
        DeclareLaunchArgument(
            'auto_demo',
            default_value='false',
            description='Start cmd_vel auto demo node',
        ),
        DeclareLaunchArgument(
            'slam_params_file',
            default_value=default_slam_params,
            description='Parameter file for slam_toolbox',
        ),
        mobile_robot_launch,
        lidar_scan_frame_tf,
        slam_launch,
        auto_demo_node,
        rviz_node,
    ])
