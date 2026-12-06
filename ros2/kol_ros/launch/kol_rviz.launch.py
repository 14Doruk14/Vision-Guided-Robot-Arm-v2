import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.substitutions import Command
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue


def generate_launch_description():
    paylasim = get_package_share_directory("kol_ros")
    xacro_dosyasi = os.path.join(paylasim, "urdf", "kol.urdf.xacro")
    rviz_ayari = os.path.join(paylasim, "rviz", "kol.rviz")
    urdf = ParameterValue(Command(["xacro ", xacro_dosyasi]), value_type=str)

    return LaunchDescription([
        Node(package="robot_state_publisher", executable="robot_state_publisher",
             parameters=[{"robot_description": urdf}]),
        Node(package="kol_ros", executable="eklem_yayinci", output="screen"),
        Node(package="rviz2", executable="rviz2", arguments=["-d", rviz_ayari]),
        Node(package="rqt_reconfigure", executable="rqt_reconfigure"),
    ])