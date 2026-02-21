from setuptools import find_packages, setup

package_name = 'rover_vision'

setup(
    name=package_name,
    version='0.0.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='sreelm10',
    maintainer_email='sreelm10@todo.todo',
    description='TODO: Package description',
    license='TODO: License declaration',
    extras_require={
        'test': [
            'pytest',
        ],
    },
    entry_points={
        'console_scripts': [
            'yolo_detector = rover_vision.yolo_detector:main',
            'data_collector = rover_vision.data_collector:main',
            'spot_and_treat = rover_vision.spot_and_treat:main'
        ],
    },
)
