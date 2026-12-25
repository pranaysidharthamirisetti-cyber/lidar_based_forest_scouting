import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node


def generate_launch_description():
    world_arg = DeclareLaunchArgument(
        "world",
        default_value=os.path.expanduser(
            "~/forest_scouting_ws/src/forest_sim_assets/worlds/amazon_patch.sdf"
        ),
    )
    bridge_cfg = os.path.join(
        get_package_share_directory("forest_sim_bringup"),
        "config",
        "gz_bridge.yaml",
    )
    ros_gz_sim_share = get_package_share_directory("ros_gz_sim")

    gz_sim = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(ros_gz_sim_share, "launch", "gz_sim.launch.py")
        ),
        launch_arguments={"gz_args": ["-r ", LaunchConfiguration("world")]}.items(),
    )

    bridge = Node(
        package="ros_gz_bridge",
        executable="parameter_bridge",
        parameters=[{"config_file": bridge_cfg}],
        output="screen",
    )

    scorer = Node(
        package="forest_scouting_core",
        executable="sector_scorer_node",
        parameters=[{"use_sim_time": True}],
        output="screen",
    )

    return LaunchDescription([world_arg, gz_sim, bridge, scorer])
