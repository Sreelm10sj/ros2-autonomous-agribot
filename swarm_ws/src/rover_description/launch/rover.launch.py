import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import Command
from launch_ros.actions import Node

def generate_launch_description():
    # Package Name
    pkg_name = 'rover_description'
    
    # Path to the Xacro file
    pkg_share = get_package_share_directory(pkg_name)
    xacro_file = os.path.join(pkg_share, 'urdf', 'rover.urdf.xacro')
    
    # 1. Robot State Publisher Node
    # Converts the Xacro file to URDF and publishes the robot's state
    robot_state_publisher_node = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        parameters=[{
            'robot_description': Command(['xacro ', xacro_file]), 
            'use_sim_time': True # Tells ROS to use the Gazebo clock
        }],
        output='screen'
    )
    
    # 2. Start Gazebo
    # Includes the standard Gazebo launch file provided by gazebo_ros
    world_file = os.path.join(pkg_share, 'worlds', 'massive_farm.world')
    
    # 2.1 Start Gazebo with the custom farm world
    gazebo = IncludeLaunchDescription(
        PythonLaunchDescriptionSource([os.path.join(
            get_package_share_directory('gazebo_ros'), 'launch', 'gazebo.launch.py')]),
        launch_arguments={'world': world_file}.items()
    )	
    
    # 3. Spawn the Rover
    # Uses the spawn_entity script to inject the model into Gazebo
    # 3. Spawn the Rover
    # 3. Spawn the Rover
    spawn_entity = Node(
        package='gazebo_ros',
        executable='spawn_entity.py',
        # Centered in the aisle between the first two rows (y=0.75)
        arguments=['-topic', 'robot_description', '-entity', 'spot_rover', '-x', '-2.0', '-y', '0.75', '-z', '0.2'], 
        output='screen'
    )

    return LaunchDescription([
        robot_state_publisher_node,
        gazebo,
        spawn_entity
    ])
