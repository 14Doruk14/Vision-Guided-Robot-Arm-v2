import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, ExecuteProcess, TimerAction
from launch.conditions import IfCondition
from launch.substitutions import Command, LaunchConfiguration
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue

# sahte_stm32.py RobotKol2/pi'de: bu launch dosyasının gerçek yerinden 3 klasör yukarı, sonra pi
PI = os.path.normpath(os.path.join(os.path.dirname(os.path.realpath(__file__)), "..", "..", "..", "pi"))


def generate_launch_description():
    paylasim = get_package_share_directory("kol_ros")
    xacro_dosyasi = os.path.join(paylasim, "urdf", "kol.urdf.xacro")
    rviz_ayari = os.path.join(paylasim, "rviz", "kol.rviz")
    urdf = ParameterValue(Command(["xacro ", xacro_dosyasi]), value_type=str)
    sahte = LaunchConfiguration("sahte")
    port = LaunchConfiguration("port")

    return LaunchDescription([
        DeclareLaunchArgument("sahte", default_value="true"),
        DeclareLaunchArgument("port", default_value="/tmp/sahte_stm32"),
        ExecuteProcess(cmd=["python3", "-u", os.path.join(PI, "sahte_stm32.py")],
                       output="screen", condition=IfCondition(sahte)),
        Node(package="robot_state_publisher", executable="robot_state_publisher",
             parameters=[{"robot_description": urdf}]),
        TimerAction(period=1.0, actions=[
            Node(package="kol_ros", executable="kol_surucu", output="screen",
                 parameters=[{"port": port}]),
        ]),
        Node(package="rviz2", executable="rviz2", arguments=["-d", rviz_ayari]),
    ])