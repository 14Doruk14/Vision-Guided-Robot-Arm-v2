import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch_ros.actions import Node


def generate_launch_description():
    klasor = os.path.join(get_package_share_directory("kol_ros"), "launch")

    def ekle(dosya, ayarlar):
        """Başka bir launch dosyasını verilen ayarlarla bu dosyaya kat."""
        kaynak = PythonLaunchDescriptionSource(os.path.join(klasor, dosya))
        return IncludeLaunchDescription(kaynak, launch_arguments=ayarlar.items())

    return LaunchDescription([
        ekle("kol_gazebo.launch.py", {"dunya": "kol_dunya_10c.sdf", "arayuz": "false"}),
        ekle("kol_rviz.launch.py", {"eklem_yayinci": "false"}),
        Node(package="kol_ros", executable="gorev_dugumu", output="screen"),
    ])