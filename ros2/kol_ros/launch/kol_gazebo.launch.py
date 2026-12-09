from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, ExecuteProcess
from launch.conditions import IfCondition, UnlessCondition
from launch.substitutions import LaunchConfiguration, PathJoinSubstitution
from launch_ros.actions import Node


def generate_launch_description():
    dunya = PathJoinSubstitution([get_package_share_directory("kol_ros"), "worlds", LaunchConfiguration("dunya")])
    arayuz = LaunchConfiguration("arayuz")

    return LaunchDescription([
        DeclareLaunchArgument("arayuz", default_value="true"),
        DeclareLaunchArgument("dunya", default_value="kol_dunya.sdf"),
        # arayüzlü: Gazebo penceresi açılır; arayüzsüz (-s): sadece sunucu, daha az bellek
        ExecuteProcess(cmd=["gz", "sim", "-r", dunya], output="screen", condition=IfCondition(arayuz)),
        ExecuteProcess(cmd=["gz", "sim", "-s", "-r", dunya], output="screen", condition=UnlessCondition(arayuz)),
        Node(package="ros_gz_bridge", executable="parameter_bridge", output="screen",
            arguments=["/clock@rosgraph_msgs/msg/Clock[gz.msgs.Clock",
                        "/kamera@sensor_msgs/msg/Image[gz.msgs.Image",
                        "/world/kol_dunya/set_pose@ros_gz_interfaces/srv/SetEntityPose"]),
        Node(package="rqt_image_view", executable="rqt_image_view", arguments=["/kamera"]),
    ])