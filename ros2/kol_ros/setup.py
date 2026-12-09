from setuptools import find_packages, setup
import os
from glob import glob

package_name = 'kol_ros'

setup(
    name=package_name,
    version='0.0.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        (os.path.join('share', package_name, 'urdf'), glob('urdf/*.xacro')),
        (os.path.join('share', package_name, 'launch'), glob('launch/*.launch.py')),
        (os.path.join('share', package_name, 'rviz'), glob('rviz/*.rviz')),
        (os.path.join('share', package_name, 'meshes'), glob('meshes/*.stl')),
        (os.path.join('share', package_name, 'worlds'), glob('worlds/*.sdf')),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='user',
    maintainer_email='user@todo.todo',
    description='Robot Kol 2: URDF, eklem yayinci, RViz',
    license='MIT',
    extras_require={
        'test': [
            'pytest',
        ],
    },
    entry_points={
        'console_scripts': [
            'eklem_yayinci = kol_ros.eklem_yayinci:main',
            'kol_surucu = kol_ros.kol_surucu:main',
            'goruntu_kaydet = kol_ros.goruntu_kaydet:main',
            'gorev_dugumu = kol_ros.gorev_dugumu:main',
        ],
    },
)
